<p align="center">
  <img src="docs/assets/hero.svg" alt="Design System — color swatches, a button, a card and an audit score, read live from the source repo" width="100%">
</p>

<p align="center">
  <a href="https://github.com/protoLabsAI/design-system-plugin/actions/workflows/test.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/protoLabsAI/design-system-plugin/test.yml?branch=main&label=tests"></a>
  <a href="https://github.com/protoLabsAI/design-system-plugin/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/protoLabsAI/design-system-plugin?label=release"></a>
  <a href="https://github.com/protoLabsAI/protoAgent"><img alt="protoAgent 0.202+" src="https://img.shields.io/badge/protoAgent-%E2%89%A5%200.202-7c5cff"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776ab">
</p>

# Design System

A **protoAgent plugin** that gives an agent a live view of a design system. It reads the tokens,
components and rules straight from the design system's repo each time, so the agent works from
what the system says today and not from a copy that has gone stale.

It comes set up for protoLabs' own system,
[protoContent](https://github.com/protoLabsAI/protoContent). Point it at another repo in
[Configuration](docs/configuration.md).

## What you get

- **Answers from the source.** "Do we have a date picker?" is looked up in the live components, stories and tokens, never remembered.
- **Audits with a score.** Check a repo or a live site for hardcoded colors, off-scale sizes, re-built components and contrast problems. The report separates what the *app* should fix from what the *design system* is missing.
- **Themes from a brand.** Turn a website or a hex value into a full dark and light theme, contrast-checked and repaired.
- **A gallery you can browse.** A console view of the tokens and the system's own published Storybook, with live controls.
- **Design help in chat.** One subagent explains the system, one builds prototypes from it, and one reviews them.
- **Advice on what you pick.** In protoAgent's Preview, a picked element comes with the nearest tokens, only in projects that use this design system.

## Quick start

```bash
python -m server plugin install https://github.com/protoLabsAI/design-system-plugin
```

Then turn it on in **Settings → Plugins → Installed**. The defaults work as they are; there's
nothing else to set up.

Then ask:

> What button variants do we have?

The agent answers from the live system and links each variant. More in
[Requirements and install](docs/install.md).

## Using it

| To | Ask, or do this |
|---|---|
| Find a component or token | "Do we have a…?", or open the **Design System** view (also in ⌘K) |
| See something in chat | "Show me the brand palette" ([inline previews](docs/previews.md)) |
| Check a snippet | "Check this against the design system" (`ds_check`) |
| Audit a repo | "Audit this repo against the design system" (the `auditing-a-repo` skill) |
| Audit a live site | "Audit example.com" (the `auditing-a-site` skill; needs the browser plugin) |
| Make a theme from a brand | "Make a theme from acme.com" (the `theming-from-a-brand` skill) |
| Prototype and review a design | "Design a settings panel, then review it" (`ds-designer`, then `design-critic`) |

More in [Using the design system](docs/usage.md).

## Documentation

| Doc | What's in it |
|---|---|
| [Requirements and install](docs/install.md) | What you need, install, enable, what's optional |
| [Using the design system](docs/usage.md) | Everyday questions, Preview picks, when to use which tool |
| [Auditing a repo or a live site](docs/auditing.md) | The rules, the score, the two kinds of finding, silencing a line |
| [Theming from a brand](docs/theming.md) | Extract, generate, contrast repair, exporting |
| [The Design System view](docs/explorer.md) | Foundations, Components and Playground |
| [Inline previews in chat](docs/previews.md) | Palette, contrast and component cards |
| [Subagents, skills and the drift watch](docs/agents.md) | The three subagents, the skills, the daily change check |
| [Configuration](docs/configuration.md) | Every setting, its default, and pointing it at another design system |
| [Tools](docs/tools.md) | Every agent tool |
| [Claude Code and Cursor (MCP)](docs/mcp.md) | Using these tools from another agent |
| [Development](docs/development.md) | Layout, routes, tests, releasing |
