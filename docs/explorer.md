# The Design System view

The plugin serves one console view (**Design System** in the right rail, also reachable from
⌘K) with three panes:

- **Foundations** — the live token vocabulary as swatches, type specimens, spacing rules and
  motion values. Themed tokens render as a split chip showing the dark and light face together,
  because the *pair* is what you judge; click any token to copy its `var()`.
- **Components** — the gallery, one card per variant.
- **Playground** — one story at full size, with controls generated from its **own `argTypes`**
  (Storybook hands those over its channel), a width picker and a theme override. Editing a
  control drives the live component via `updateStoryArgs` — the message Storybook's own manager
  sends — and the panel shows the resulting JSX to copy.

**The gallery renders the design system's own published Storybook**, not a replica. The
inventory comes from `index.json` and each card is an `<iframe>` onto that Storybook's
`/iframe?id=<story>`. A plugin whose purpose is preventing drift has no business maintaining a
second copy of the components — and the sidebar taxonomy is then the design system's *own*
(Foundations, Primitives, Layout, Navigation…), inherited rather than imposed.

Story frames render in the operator's current console theme, so the gallery never sits in dark
while the console is in light — which is how a contrast regression stays invisible.

Point `storybook_url` at any published Storybook. Leave it blank and the gallery turns off; the
token, rules and lint tools keep working.

## What this view leaves out on purpose

It has no chat box and no prototype preview frame. protoAgent already ships a chat system and
an **artifact plugin**; a second question box means a second markdown renderer, a second escape
path and a second loading state, and a second preview frame means reimplementing sandboxing,
versioning and render verification that `show_artifact` already does properly.

So the agent's half lives in **tools, subagents and a skill** — you ask in chat, and prototypes
render in the Artifact panel. A view earns its place only for what chat can't do: browsing.
(This is also where Storybook's own MCP server landed — a pure tool surface, with interaction
happening in the agent's existing chat.)
