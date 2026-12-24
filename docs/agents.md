# Subagents, skills and the drift watch

## `ds-explainer`

Answers a question about the design system from the LIVE system rather than from memory —
which component or token to use, what a variant is for, whether the system covers a case at
all. Every claim has to come from a `ds_*` call in the same turn. It is told to prefer what
already exists, and to say "the system has no X yet" rather than invent a plausible token or
variant; a reasonable extension is offered explicitly as a *proposal*.

Ask in chat, or `task("ds-explainer", …)`. Its allowlist is derived from the tool objects, so a
rename can't silently drop one.

> **If you ever drive a subagent from a plugin ROUTE:** it resolves its allowlist against the
> **lead agent's** bound tool map, which a route plays no part in building — the call degrades
> to `No tools available for subagent '<name>'` with nothing explaining why. Pass `extra_tools`
> explicitly (`graph.sdk.run_subagent`). Not needed here: these are chat-driven.

## `ds-designer`

Turns a design intent into a working HTML prototype built from the system's real classes and
tokens — a fragment, not a page. Grounded in `ds_kit_classes` specifically because a plausible
invention (`.pl-datepicker`) renders as an unstyled div: only classes the kit actually ships
will look like anything. Told to compose an existing component when one covers the case, and to name the gap when
none does — a named gap is a design-system finding, and worth more than a silent one-off.

It **renders with `show_artifact`** and self-checks with `check_artifact` — the artifact plugin
already gives sandboxed rendering, versioning, `update_artifact`/`rewrite_artifact` and a render
verdict, so this plugin doesn't reimplement any of it. Those two tools are named in its
allowlist rather than imported: plugins coordinate through the host, never by importing each
other (ADR 0039). An unresolved name is skipped, so with the artifact plugin off the designer
degrades to describing the prototype instead of failing. The designer names `update_artifact` in
its allowlist so it can revise an existing prototype in place (read it with `get_artifact`, then
make a targeted edit) — that's its one opt-in write tool: under protoAgent#4327, write tools are
opt-in per subagent spec and never inherited. `rewrite_artifact` is not granted.

It also reads the component APIs it composes (`ds_components`/`ds_component`) and checks the
color pairs it introduces (`theme_contrast`). Its other cross-plugin tools are read-only
context, each skipped when its plugin is off: `get_artifact`/`list_artifacts` (an existing
prototype), `github_get_issue`/`github_read_file` (the issue and the consuming code), and
`browser_open`/`browser_snapshot`/`browser_screenshot` (an existing live page; its own render is
checked with `check_artifact`). Apart from `update_artifact`, it has no write tools, and it has no
comment or merge tools. `tests/test_subagent_allowlists.py` pins every
subagent's allowlist exactly.

`task("ds-designer", …)` in chat, then `task("design-critic", …)` to review it.

## `design-critic`

The plugin also registers a **`design-critic`** subagent (ADR 0018) — an adversarial design +
accessibility reviewer. Hand it a UI prototype or component (JSX/TSX/HTML/CSS) + what it's for
via `task("design-critic", …)`; it reviews against the **live** design system (grounded through
the `ds_*` tools — tokens, rules, existing components) and WCAG a11y, and returns prioritized
**BLOCKER / SHOULD-FIX / NIT** findings + a `ship-ready | revise | blocked` verdict. It reviews,
it doesn't rewrite. Given an artifact id instead of source, it reads the prototype with
`get_artifact` (its one cross-plugin tool, read-only), and measures contrast findings with
`theme_contrast`. It is the QA half of "prototype → critique → PR" (text, not pixels). Pairs with a
`component-author` delegate (a strong coding model on the gateway) that turns an approved prototype
into a real `packages/ui` PR.

## Skills

`skills/auditing-a-repo/SKILL.md` carries the audit workflow (onboard → `ds_audit_repo` →
triage by lane → verify → file grouped issues, DS gaps in the established gap format).

`skills/theming-from-a-brand/SKILL.md` carries the brand → theme workflow (extract → confirm
seeds → generate → preview → iterate → deliver).

`skills/auditing-a-site/SKILL.md` carries the live-site workflow (probe in the browser →
`ds_audit_url` → `ds_component_gaps` → verify by screenshot → report → file gaps → hand off).

`skills/using-the-design-system/SKILL.md` auto-loads and carries the agent-facing contract:
*never name a component, variant, prop or token you have not read from a tool this turn*; search
before you build; say the system doesn't cover something rather than inventing a token; render
inventories with `show_component`; prototype → critique → PR. This is guidance, so it belongs in
a skill — it reaches the agent in chat, inside a `task()`, and on a scheduled turn alike.

## Drift watch

`register()` arms a **native recurring watch** (protoAgent scheduler — no external cron/service):
on the `watch_cron` cadence it fires a turn that calls `ds_drift` and, if the design system moved
(tokens changed, components added/removed), has the agent sync the docs + consuming surfaces (a PR
on protoContent) or hand the lead a tight finding. Blank `watch_cron` turns it off for that agent.
The watch is plugin-owned, so a disable/uninstall cancels it; it re-arms idempotently on reload.

## Events

`ds_drift` broadcasts **`design-system.drift-detected`** with the repo/ref, whether tokens moved,
and which components were added or removed. Declared in the manifest, so it's discoverable in
`/api/runtime/status` and a consumer doesn't have to reverse-engineer the payload. Broadcast
rather than wired: this plugin doesn't need to know who cares.
