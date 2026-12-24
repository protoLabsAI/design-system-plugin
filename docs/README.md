# Documentation

Start with the [README](../README.md) for the short version. This directory has the rest.

| Doc | What's in it |
|---|---|
| [install.md](install.md) | Requirements, install, enable, optional plugins |
| [usage.md](usage.md) | Everyday questions, Preview picks, which tool for which job |
| [auditing.md](auditing.md) | Repo and live-site audits: rules, score, lanes, path safety |
| [theming.md](theming.md) | From a brand to a dark and light theme, and exporting it |
| [explorer.md](explorer.md) | The console view |
| [previews.md](previews.md) | Palette, contrast and component cards in chat |
| [agents.md](agents.md) | Subagents, skills, the drift watch and its event |
| [configuration.md](configuration.md) | Every setting and its default; using another design system |
| [tools.md](tools.md) | Every agent tool |
| [mcp.md](mcp.md) | Using the tools from Claude Code or Cursor |
| [development.md](development.md) | Layout, HTTP routes, tests, releasing |

`tests/test_docs_reference.py` fails when a tool, a config key or a route is added, renamed or
removed without its page changing, when a page links to something that isn't there, or when a page
isn't listed here. It checks that the lists are complete, not that the descriptions are right.

ADR numbers in these pages are protoAgent's, in
[its `docs/adr/`](https://github.com/protoLabsAI/protoAgent/tree/main/docs/adr).
