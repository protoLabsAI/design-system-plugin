# Requirements and install

## Requirements

- **protoAgent 0.202.0 or later.** Advice on Preview picks needs **0.274.1 or later**; older versions gave it in every project, whether or not the project used the design system.
- **Network access** to `api.github.com` and to the published Storybook.
- **A GitHub token is optional** for the default repo, which is public. Without one, GitHub limits you to a small number of reads per hour, so sign in if you use the plugin much. The plugin looks for `GITHUB_TOKEN`, then `GH_TOKEN`, then a signed-in `gh` CLI (`gh auth login`). A private design-system repo needs one of these.

Nothing else is needed: no Python packages, no Node.js and no build step.

## Install

```bash
python -m server plugin install https://github.com/protoLabsAI/design-system-plugin
```

Or in the console: **Settings → Plugins → Installed → Install from URL**, with the same URL.

It also comes with the **[Design System Engineer](https://github.com/protoLabsAI/design-system-archetype)**
archetype, an agent set up to look after a design system. Pick that in the new-agent picker if
that's the job. To *use* a design system while building an app, add this plugin to the agent you
already have.

## Enable

Installing from the console enables the plugin. The command line only downloads it, so turn it on
yourself in **Settings → Plugins → Installed**, or by hand:

```yaml
plugins:
  enabled: [design-system]
```

## Check that it works

Ask "What button variants do we have?" You should get a list with links. If you get a "could not
fetch" error instead, check the network, then sign in with `gh auth login` in case you've reached
GitHub's limit.

## Works better with

All optional. Without one of these, only that part is unavailable.

| Plugin | What it adds |
|---|---|
| `agent_browser` (ships with protoAgent) | Rendered audits of live sites, and themes from sites that style themselves with JavaScript |
| `artifact` (ships with protoAgent) | Prototypes and theme previews shown beside the chat |
| [`github`](https://github.com/protoLabsAI/github-plugin) | Filing the gaps an audit finds |
| `execute_code` (ships with protoAgent, off by default) | Site audits that don't pass the probe through the model ([details](auditing.md)) |
