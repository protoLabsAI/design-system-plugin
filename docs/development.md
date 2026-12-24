# Development

## Layout

| Path | What |
|---|---|
| `__init__.py` | `register()`, the tools, the subagents and the routes |
| `vocab.py` | the token vocabulary: names, values per theme, nearest color and length |
| `tokens.py` | parses the generated `tokens.css` |
| `audit.py` | the audit rules, the repo walker and the reports |
| `components.py` | the component index, from the package's exports |
| `storybook.py` | reads the published Storybook's index |
| `siteprobe.py` | analyzes what the in-page probe returns, treating it as untrusted |
| `siteprobe_js.py` | the in-page probe, readable and minified |
| `fetch.py` | the one guarded fetcher for URLs a person or agent supplies |
| `theme.py` | color scales, contrast and palettes |
| `themegen.py` | reads a brand and generates a full theme |
| `themeexport.py` | DTCG, CSS and Style Dictionary export |
| `colorcore.py` | color math |
| `previews.py` | stores the chat preview cards |
| `preview_card.html` | the chat preview card |
| `view.html` | the console view |
| `skills/` | the agent skills |
| `scripts/build_probe.py` | rebuilds the minified probe |

## HTTP routes

Pages are public because a frame can't send a token, and they hold no private data. Data is
behind the operator's token.

| Method | Path | What |
|---|---|---|
| `GET` | `/plugins/design-system/view` | the console view |
| `GET` | `/plugins/design-system/themes/{name}/preview` | a generated theme's preview |
| `GET` | `/plugins/design-system/preview-card` | the chat preview card |
| `GET` | `/api/plugins/design-system/catalog` | everything the console view shows |
| `GET` | `/api/plugins/design-system/previews/{preview_id}` | one saved chat preview |
| `POST` | `/api/plugins/design-system/refresh` | forget cached reads, so a new release shows at once |

## Tests

```bash
pip install pytest langchain-core fastapi pyyaml httpx
python -m pytest tests/ -q
```

They need neither protoAgent nor the network. If you change the probe's readable source, rebuild
it with `python scripts/build_probe.py <path to esbuild>`; a test fails until you do.

When you add a tool, a setting or a route, add it to [tools.md](tools.md),
[configuration.md](configuration.md) or the table above. `tests/test_docs_reference.py` fails
otherwise.

## Releasing

Bump `version` in `protoagent.plugin.yaml` in the pull request that ships the change. A commit to
`main` titled `chore: release vX.Y.Z`, or running the **Release** workflow by hand, tags it and
publishes the notes.
