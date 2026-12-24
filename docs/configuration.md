# Configuration

Settings marked *console* are in **Settings → Plugins → Design System**. Everything can be set in
`langgraph-config.yaml` under `design-system:`.

| Key | Default | What it does | Where |
|---|---|---|---|
| `repo` | `protoLabsAI/protoContent` | The GitHub repo (`owner/name`) the design system lives in | console |
| `ref` | `main` | Branch, tag or commit to read | console |
| `storybook_url` | `https://protocontent-storybook.pages.dev` | The published Storybook. Blank turns off the gallery and the story tools; the rest keeps working | console |
| `watch_cron` | `0 14 * * *` | When the daily change check runs (UTC). Blank turns it off | console |
| `audit_roots` | `[]` | Extra folders `ds_audit_repo` may read. The onboarding folder and registered projects are always allowed | console |
| `packages` | see [below](#packages) | The npm packages this design system ships | console |
| `tokens_css_path` | `packages/design-system/dist/tokens.css` | The built CSS variables, and the main source of token names | YAML |
| `tokens_path` | `packages/design-system/dist/tokens.json` | The built token values, used when there's no CSS file | YAML |
| `components_path` | `packages/ui/src` | Component and story source files | YAML |
| `kit_css_path` | `packages/ui/dist/plugin-kit.css` | The ready-made classes a prototype can use without a build. Blank turns `ds_kit_classes` off | YAML |
| `rules_path` | `docs/reference/visual-identity.md` | The written rules for when to use what | YAML |

GitHub access is covered in [install](install.md#requirements). The plugin has no secrets of its own.

## `packages`

This decides which projects get design advice on Preview picks. protoAgent only runs the check when
the project's `package.json` depends on one of these packages, so an unrelated app is never
compared with your tokens.

- **You set a list:** that list is used, whatever `repo` is.
- **Blank, with the default repo:** protoLabs' packages: `@protolabsai/ui`, `@protolabsai/ui-css`, `@protolabsai/design` and `@protolabsai/vitepress-theme`.
- **Blank, with another repo:** none, so picks get no advice until you list that system's own packages.

It doesn't affect audits, or `ds_check` when you ask for it.

## Using your own design system

```yaml
design-system:
  repo: acme/design
  ref: main
  tokens_css_path: dist/tokens.css
  components_path: src/components
  rules_path: docs/rules.md
  storybook_url: https://storybook.acme.com
  packages: ["@acme/ui"]
```

What to expect from a system that isn't protoLabs':

| Works with any system | Needs protoLabs' naming |
|---|---|
| Browsing and searching tokens, components and rules | `theme_generate` and `theme_apply`, which fill in variables named `--pl-color-*` |
| Checking snippets (`ds_check`) and auditing repos and sites, against your variable names | `ds_kit_classes`, which lists classes named `.pl-*` |
| The drift watch | Token families in `ds_tokens`; other names are listed together under "Other" |

Tokens must be CSS variables in the file `tokens_css_path` names. Components are read from the
folder's exports and `*.stories.tsx` files. The gallery needs a published Storybook that allows
itself to be shown in a frame.

## Why the CSS file comes first

People write `var(--pl-color-brand-lavender)`, and that name is made by the design system's own
build. Working the name out again from the JSON would be a second copy of that rule, and a token
name the system doesn't publish is worse than none. The JSON is only used when there is no built CSS.
