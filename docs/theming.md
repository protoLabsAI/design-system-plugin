# Theming from a brand

Turn a brand (a website, some CSS, a few hex values) into a full dark and light theme that passes contrast checks. Ask in chat, for example "make a theme from acme.com"; the `theming-from-a-brand` skill runs the steps.

## How it works

`theme_extract` → `theme_generate` → `show_artifact` the preview → iterate → deliver. Pure logic
lives in `themegen.py` (stdlib + the in-repo `colorcore`; no new dependencies — the frozen desktop
host can't install wheels).

- **The var list is never hardcoded.** `theme_generate` reads the live `tokens.css` and covers
  every `--pl-color-*` it defines. Each var's role comes from its NAME (a role table: ground,
  surface, text tiers, on-accent, accent + states, focus, status, chart series, lines, scrims,
  brand marks) and its lightness structure from the DS's OWN default in each theme — so the
  elevation relation (dark: raised lighter than the ground; light: raised is the lightest) and the
  text tiers carry over by construction. A var the table doesn't know keeps its hue relation to the
  default accent, rotated onto the brand.
- **Accent per theme.** The brand if it clears 3:1 on the ground, takes an AA on-accent and sits
  in the DS's lightness band for that theme; otherwise the nearest `theme.scale` step that does
  (pure yellow → a deep olive on light), preferring the DS's own on-accent polarity.
- **Contrast is a gate, not a report.** Text 4.5:1, tertiary text / accent / focus / status /
  chart series 3:1, against every surface. A failing pair is repaired by nudging LCH lightness and
  every repair is listed (before → after → why). Borders are decorative and not gated. Status
  colors default to 3:1 because the DS intends them as hue marks; `generate(strict_status=True)`
  holds them to 4.5:1.
- **Output.** `<name>.theme.css` mirrors the DS's own build: `:root` (dark default) →
  `@media (prefers-color-scheme: light)` → `:root[data-theme="light"]` → `:root[data-theme="dark"]`,
  themed blocks carrying only what differs. Pass `scope='[data-brand="acme"]'` for a white-label
  scope. `<name>.theme.json`'s `dark`/`light` maps are `theme_apply`-ready. `<name>.preview.html`
  shows both themes side by side using the kit's `.pl-*` classes (zero-specificity fallbacks, so it
  is fully styled without the kit) plus the contrast table.
- **Fetching is hardened** (`fetch.py`, shared by any tool that fetches an operator-supplied URL):
  only globally-routable addresses (an allowlist: loopback, RFC1918, link-local, CGNAT/Tailscale
  `100.64/10`, ULA and v4-in-v6 forms are refused); the connection is pinned to the vetted IP
  (TLS still verifies the hostname), so DNS rebinding gets nothing; every redirect is re-vetted;
  one wall-clock deadline bounds the whole extract; decompressed bytes are capped as they stream.
- **Confidence is earned.** `high` needs a real score, at least two INDEPENDENT kinds of evidence
  (custom property, button fill, theme-color meta, links) and a 2× margin over the runner-up; a
  URL read that got no stylesheet is capped at `low`. Status/text-named props
  (`--brand-color-danger-fg`) never count as brand, and the page's ground and body-text colors
  are removed from the brand candidates.
- **Rendered sites.** A static read can't see CSS-in-JS or runtime themes. `theme_probe_script`
  returns a self-contained expression that samples visible elements' computed colors weighted by
  rendered area; run it with `browser_eval` and hand the JSON to `theme_extract`.

## Export a color theme

Pass the JSON returned by `theme_palette` to `theme_export`, or supply
`{"mode":"dark","overrides":{"--pl-color-bg":"#101010"}}`.
Both modes can be exported together as `{"dark":{...},"light":{...}}` maps.
The result is file content suitable for saving with the host's file tools.

- `format="dtcg"` uses [DTCG 2025.10 color objects](https://www.designtokens.org/tr/2025.10/color/)
  under dark/light groups. Each token carries mode and original CSS spelling in the vendor-namespaced
  `$extensions["studio.protolabs"]` object, as required by the final format.
- `format="style-dictionary"` uses legacy `value` / `type` color leaves with CSS strings.
- `format="css"` emits semantic `--pl-*` properties and palette families as
  `--pl-palette-<family>-<stop>`. A single mode becomes `:root`; two modes use
  dark at `:root` plus `[data-theme="light"]` overrides.

This export supports literal colors only. References, dimensions, fonts and malformed
input return an error; no entries are silently dropped. DTCG-aware importers must
support the 2025.10 color value shape; this does not claim compatibility with older
Tokens Studio draft importers. Functional colors are syntax-checked before export;
linear-sRGB inputs are converted to encoded sRGB for DTCG while CSS retains the
original literal. Export does not apply or persist a theme.
