# Using the design system

You ask in chat. The `using-the-design-system` skill teaches the agent which tool to reach for,
and one rule matters most: it never names a component, variant, prop or token it hasn't read from
a tool in that turn. If the system doesn't cover something, it says so.

## Everyday questions

| You ask | What it uses |
|---|---|
| "Do we have a toast?" | `ds_search`, across components, variants and tokens |
| "How do I use MobileNav?" | `ds_component`: the props and an example, from the source |
| "Show me the button variants" | `ds_story`, with a live link for each |
| "What spacing tokens are there?" | `ds_tokens` with a section |
| "When should I use the accent color?" | `ds_rules` |
| "What changed in the design system?" | `ds_drift`, since the last check |
| "Is this contrast OK?" | `theme_contrast` |

Every tool is in the [tools reference](tools.md).

## Checking code

Paste a snippet and ask for a check. `ds_check` reports hardcoded colors and sizes with the token
to use instead, and hand-built controls the system already has. For a whole project, use an
[audit](auditing.md).

## Picks in the Preview

With protoAgent's Engineer workspace, picking an element in the Preview can attach the nearest
design tokens for it.

- **You only get this in projects that use the design system.** The project's `package.json` must
  depend on one of the packages in the [`packages` setting](configuration.md#packages).
- **It's a hint, not a verdict.** It compares the final colors and sizes on the page, so it can
  name a token the code already uses. The agent is told to read the source before changing anything.
- **It never slows a pick down.** If the check isn't ready in 150 ms, the pick goes ahead without it.

This needs protoAgent 0.274.1 and version 0.17.0 of this plugin. See
[Build and change UI with Engineer](https://github.com/protoLabsAI/protoAgent/blob/main/docs/guides/engineer-workspace.md).

## Designing something new

1. **Prototype.** Ask for a design. `ds-designer` builds it from the system's real classes and tokens and shows it beside the chat.
2. **Review.** Ask for a critique. `design-critic` checks it against the live system and for accessibility, and says whether it's ready to ship.
3. **Build.** Hand the approved prototype to whichever agent writes your code.

When nothing in the system fits, the designer names the gap instead of inventing a component.
That gap is worth filing. More in [subagents](agents.md).
