# Auditing a repo or a live site

Two audits share one rule engine and one report format. A repo audit reads what the code *says*. A site audit reads what the browser *renders*.

- **A repo:** ask "audit this repo against the design system". The `auditing-a-repo` skill onboards it, audits, sorts the findings and files grouped issues.
- **A live site:** ask "audit example.com against the design system". The `auditing-a-site` skill probes a few pages in the agent's browser, then reports.

## A repo: `ds_audit_repo`

The same rule engine that powers `ds_check` walks a local checkout and reports how well it
upholds the design system. Two pure modules do the work, so a URL auditor can reuse them on
fetched CSS and computed styles:

- **`vocab.py`** — the token vocabulary built from the DS's `tokens.css` (themes resolved
  structurally by `tokens.parse_css`): every var name, per-theme values, value → var reverse
  maps, `nearest_color` by **CIEDE2000** (the DS's `oklch()` tokens included), and the
  length scales (space / radius / font-size / shadow) with `nearest_length`. A scale needs
  ≥ 2 distinct tokens; a DS with one radius token has a *value*, not a scale, and the auditor
  says so once instead of flagging every radius.
- **`audit.py`** — the rules, the repo walker and the report renderers.
- **`components.py`** — the component index behind `ds_component` / `ds_search` / the
  shadow-component inventory: the package's `exports` map says which modules are public, each
  module's `export` statements say what it ships (re-exports followed), and the API is read
  from the source.

| Rule | Lane | What it catches |
|---|---|---|
| `raw-color` | consumer | literal colors (hex / rgb / hsl / oklch / named) instead of `var(--pl-*)` — exact token, near token (ΔE), token-at-alpha (`color-mix`), or no close token |
| `stale-fallback` | consumer | `var(--pl-x, <fallback>)` whose fallback matches the token in **no** theme |
| `unknown-token` | consumer | `var(--pl-foo)` the DS doesn't define (typo / removed) |
| `off-scale-length` | consumer | hardcoded font-size / radius / gap-margin-padding / box-shadow where a token scale exists |
| `ds-class-override` | consumer | app CSS whose selector **subject** is a DS class (`.x .pl-dialog__body {}`) — forking the component |
| `legacy-alias` | consumer | app custom properties (`--brand-indigo: #6366f1`, or `var(--brand-indigo, #6366f1)`) duplicating a token's value |
| `hand-rolled-control` | consumer | raw `<button>`/`<input>`/`<select>`/`<textarea>`/`<dialog>` in JSX when the DS ships the component (a composite `<button>` — a class **and** ≥2 element children, e.g. icon + label + meta — is exempt per protoContent#551) |
| `shadow-component` | consumer | a local component that re-implements a DS one: the same name (`StatusDot`, or with a generic affix: `CustomCard`) without importing it, or a `*Surface`/`*Card` that hand-writes the DS root class (`pl-surface`) instead of rendering it. A component that imports or renders the DS component it's named after (`ChatSurface`, `MetricGrid`) is composition, never flagged |
| `foreign-ui-lib` | consumer | imports of MUI, Chakra, antd, shadcn `@/components/ui`, raw `@radix-ui/*`, Bootstrap, … |
| `namespace-squat` | consumer | the app defines `--pl-*` names the DS doesn't ship (silences `unknown-token`, collides later) |
| `missing-scale` | **ds** | the DS has no scale for a property the app sets by hand — ONE finding with the value histogram |
| `scale-gap` | **ds** | a DS scale lacks a step the app uses ≥ 10× or in ≥ 3 files (`gap: 6px` ×141) |
| `palette-gap` | **ds** | a color with no close token, used ≥ 3× across ≥ 2 files |
| `override-hotspot` | **ds** | a DS class overridden in ≥ 3 blocks across ≥ 2 files — the component needs a variant/prop |

**Lanes** are the point: `ds` findings get filed on the design-system repo ("add a type
scale"), `consumer` findings on the audited repo ("use `var(--pl-color-accent)`").

**Adherence score** = `100 × good / (good + penalty)`, where *good* = valid `var(--pl-*)`
references + names imported from the DS packages, and *penalty* = the sum over consumer
finding **groups** of `min(10, Σ weights)` with error 3 · warn 1 · info 0.25 — off-scale info
weighs 0 (it's the DS's `scale-gap`), and 141 copies of one value are one decision, not 141.
DS-lane findings don't lower it — they aren't the consumer's to fix. The markdown report
opens with a **Fix first** block (broken tokens, stale fallbacks, forks) before the rule table.

A color literal is called *exact* only when it equals the token in **every** theme; matching
one theme of a themed token (`#fff` = a light-mode surface) is reported as info, because
swapping it in changes what the other theme renders.

**Path safety.** `ds_audit_repo` reads only under the host's project-onboarding root, a
registered project / work folder (ADR 0095 / 0007), or this plugin's `audit_roots` setting —
the path is `resolve()`d first, so `..` and symlinks can't escape. Given an `owner/repo` that
isn't checked out it tells the agent to run `onboard_project` first; it never clones.

**Low false positives by construction:** comments are masked (positions preserved), `url()` /
`data:` URIs are skipped, a bare `#123`/`#add` in TS is an issue ref or anchor unless it sits
in a color context, `<button>` inside a JS string is text, SVG presentation colors are `info`.
The walker never reads dot-dirs, `node_modules`, `dist`, `build`, `out`, vendored code,
coverage, test dirs (`tests`, `__tests__`, `e2e`, `fixtures`, …), stories, snapshots,
minified files or the token file (`public/` is scanned). It reads **regular files only** —
symlinks and FIFOs/devices are skipped, reads are bounded (1.5 MB) and never trust `st_size` —
and the whole audit has a 60 s budget, after which it stops and says so. Suppress a
deliberate line with a `ds-audit-ignore` comment (optionally `ds-audit-ignore raw-color`),
`ds-audit-ignore-next-line`, or a whole file with `ds-audit-ignore-file`.

The workflow — onboard → audit → triage by lane → verify → file grouped issues — is the
`auditing-a-repo` skill.

## A live site: `ds_site_probe_script`, then `ds_audit_url` and `ds_component_gaps`

A repo audit reads what the code *says*; a site audit reads what the browser *renders*. This
plugin never drives a browser (plugins don't import each other): the **agent** composes core's
agent_browser tools with ours —

```
browser_open(url) → browser_eval(<ds_site_probe_script>) → ds_audit_url(<probe>) + ds_component_gaps(<probe>)
```

- **`siteprobe_js.py`** — `SITE_PROBE_SOURCE` (readable) and `SITE_PROBE_JS`, its minified build
  (`python scripts/build_probe.py <esbuild>` regenerates it; a test fails when the recorded source
  hash is stale). The minified form ships because `browser_eval` passes the script on the
  `agent-browser` command line and Windows caps a whole command line at 32,767 characters: the
  script stays ≤ 24 KiB quoted, leaving ≥ 6,000 characters for the exe path and runtime flags
  (tested). One self-contained expression; it walks ≤ 5,000
  visible elements (≤ 3.5 s), and returns a JSON string hard-capped at 30 KB (it trims itself in
  stages and says what it trimmed): computed colors per property with counts, rendered-area
  weight and example selectors; font families/sizes/weights/line-heights; radii; padding/margin/
  gap; shadows; z-indices; transitions; text-vs-effective-background pairs (the worst-contrast
  ones kept even when small); `:root` custom properties (`--pl-*` first); `.pl-*` class counts;
  landmarks; forms and their controls; and up to 40 **clusters** — visible elements grouped by a
  structural signature (inferred kind + tag + role + normalized class stems — utility classes,
  CSS-module hashes and state classes stripped — + child shape), each with a count, a trimmed
  whitelisted-attribute `outerHTML` (≤ 600 chars), size stats, observed states (`aria-*`,
  `disabled`, `data-state`), variant features (backgrounds, heights, font sizes, radii, BEM
  modifiers) and the accessible name.
- **`siteprobe.py`** — the pure analyzer. The probe runs in the PAGE's realm, so its output is
  untrusted: `parse_probe` rebuilds every probe from a fixed schema (typed containers, finite
  numbers within ranges, length-capped strings, known kinds, ≤ 10 pages, ≤ 60 clusters/page,
  1.5 MB input) and relays a `browser_eval` error instead of guessing. Every report and issue
  draft quotes page content inertly — `@mentions`, `#123` refs and closing keywords are
  neutralized, links/HTML escaped, fences longer than any backtick run inside them, and evidence
  sits under an "untrusted page content" note. Then: `audit_probe` (findings in `audit.py`'s shape, rendered
  through the same `render_markdown`), `component_gaps` (kind → DS component table, variant checks
  against the DS's published Storybook story names, proposed APIs from the observed variation,
  priority = frequency × prominence), `merge_probes` (several pages → one), and `static_audit`.
- **`fetch.py`** — the ONE guarded fetcher (shared with `theme_extract`):
  `fetch_text(url, *, max_bytes, deadline, allow_offsite_hosts=True)` with an ABSOLUTE
  `time.monotonic()` deadline. `is_global` addresses only after unwrapping v4-in-v6 forms
  (mapped, compatible, 6to4, Teredo, NAT64) — no loopback, RFC 1918, link-local or
  CGNAT/Tailscale `100.64/10`; the socket **pinned** to the address that was checked (no
  DNS-rebinding window; TLS still verifies the host name); every redirect re-checked, https→http
  refused; a watchdog that shuts the socket at the deadline, so a byte-drip in the TLS handshake,
  status line, headers, chunk sizes or body can't outlive it; a cap on the *decompressed* body
  (gzip incl. multi-member, zlib and raw deflate); and nothing but `FetchError` escapes.

URL-mode rules: `no-ds-adoption`, `token-value-drift`, `unknown-token`, `off-token-color`,
`off-scale-length`, `low-contrast`, `unnamed-control`, `non-semantic-control`, and the ds-lane
`missing-scale` / `palette-gap`. Static mode runs the repo rules over the fetched CSS; on a site
that doesn't reference the DS's custom properties it skips `legacy-alias`, `ds-class-override`
and the DS-lane aggregates (a shared `.pl-` prefix — GitHub's Primer `.pl-c1` — is not adoption).

**The preferred path is one `execute_code` script** — the ~24 KB probe script and its ≤ 30 KB result
never pass through the model's context:

```python
js = tools.ds_site_probe_script(script_only=True)
probes = []
for u in urls:
    tools.browser_open(url=u)
    probes.append(tools.browser_eval(expression=js))
import json; p = json.dumps(probes)
print(tools.ds_audit_url(url_or_probe=p)[:2500]); print(tools.ds_component_gaps(probe=p)[:3500])
```

`execute_code` ships disabled and its default bridge allowlist is read-only core tools, so the
operator enables it and adds `browser_open, browser_eval, ds_site_probe_script, ds_audit_url,
ds_component_gaps` to its `tools` setting. Without it the agent calls the tools one by one,
passing the probe script to `browser_eval` and its result to ours verbatim (~10 K tokens each way).

The workflow — probe 3-5 representative pages → audit → decompose → screenshot and verify →
report with `show_artifact` → file deduplicated gap issues → hand implementation to a coding agent — is the `auditing-a-site` skill.
