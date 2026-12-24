# Tools

Every tool the plugin gives the agent. How to use them together: [auditing](auditing.md), [theming](theming.md), [using it in chat](usage.md).

| Tool | What it returns |
|---|---|
| `ds_tokens [section]` | the live token vocabulary — every `--pl-*` var with its dark and light value, read from the generated `tokens.css`; pass a section (`Color`, `Space`, …) to fetch one family |
| `ds_components` | the component inventory from `packages/ui/src` — every public export grouped by the module you import it from, plus the story files |
| `ds_component <name>` | one component's API by name — JSDoc + signature + props type read from the module that exports it (`MobileNav` → `@protolabsai/ui/app-shell`), a story usage excerpt; a partial name lists the closest exports (`Toast` → `ToastProvider`, `useToast`) |
| `ds_stories` | the published Storybook inventory: every component and every variant name |
| `ds_story <name>` | one component's variants, each with a **live render URL** you can show the user |
| `ds_rules` | the visual-identity rules (when to use what, what we don't do) |
| `ds_search <keyword>` | public exports, Storybook components/variants **and** tokens matching a keyword — the fastest "do we have a…" |
| `ds_kit_classes` | the `.pl-*` classes the DS's published kit stylesheet actually defines — the vocabulary a no-build prototype can use |
| `ds_check <code> [filename]` | lints a snippet with the audit engine ([every rule](auditing.md)) → the token / component to use instead, with ΔE for near-miss colors |
| `ds_audit_repo <path> [include] [exclude] [rules] [max_findings]` | audits a **local checkout** (or an onboarded `owner/repo`) for design-system adherence → a 0-100 score and a report split into **DS gaps** vs **consumer fixes**, written as `.md` + `.json` to the plugin data dir |
| `ds_site_probe_script [script_only]` | the in-page **probe** the agent runs with `browser_eval` on a live site (`browser_open` first) — returns ≤ 30 KB of JSON: computed style usage, text/ground pairs, `:root` vars, DS class usage, landmarks, forms and the page's **repeated UI patterns** |
| `ds_audit_url <url_or_probe> [rules]` | audits a **live site** — from the probe (rendered truth: colors → nearest token by ΔE, type/radius/spacing/shadow vs the scales, `--pl-*` adoption + token drift, WCAG contrast, unnamed controls) or, as a **static** fallback, from a URL (HTML + stylesheets through the CSS rules) → the same score / lanes / report as `ds_audit_repo` |
| `ds_component_gaps <probe>` | breaks a probed site into repeated patterns and classifies each **COVERED / VARIANT GAP / MISSING / UNCLASSIFIED** against the DS inventory — proposed name + props API, priority, and ready-to-file gap issues |
| `ds_drift` | what changed since the last check (tokens + components); updates a snapshot |
| `theme_export <source_json> [format]` | serialize palette results or color override maps to DTCG 2025.10, CSS, or legacy Style Dictionary; no theme mutation |
| `theme_scale` / `theme_contrast` / `theme_palette` / `theme_apply` | the LCH theme-designer engine: an 11-step scale, a WCAG check, a harmony palette, and persisting `{mode, overrides}` as this console's theme. Colors may be any CSS form a browser computes (hex, `rgb()`/`rgba()`, `hsl()`, `oklch()`, …); `theme_contrast` composites a translucent foreground and refuses a translucent background |
| `theme_extract <source>` | brand signals from a **URL** (static HTML + same-site/CDN stylesheets, no JS), raw **CSS**, a rendered **probe JSON**, or a **hex list** → ranked brand candidates with evidence, ground/text, fonts, radius, and suggested seeds with a confidence |
| `theme_probe_script` | the in-page probe (`PROBE_JS`) — run it with `browser_eval` on a JS-rendered site and pass its JSON to `theme_extract` |
| `theme_generate <primary> [secondary] [neutral] [name] [scope] [font_family] [radius]` | a full **dark + light** theme for every `--pl-color-*` the LIVE `tokens.css` defines, AA-checked and repaired. Returns a compact preview to hand `show_artifact` verbatim, ready `theme_apply` maps, and the URL of the full preview (`/plugins/design-system/themes/<name>/preview`); writes `<name>.theme.css` (the DS's 4-block shape, scope-able for white-label), `<name>.theme.json` and `<name>.preview.html` to the plugin's instance data dir |
