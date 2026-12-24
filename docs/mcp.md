# Using it from Claude Code or Cursor (MCP)

The design system is reachable from any MCP client **without this plugin shipping an MCP
server** — protoAgent's operator MCP surface already exposes plugin tools (ADR 0075). Name the
ones you want in the host config:

```yaml
operator_mcp_tools:
  - ds_search        # components, variants and tokens by keyword
  - ds_stories       # the published inventory
  - ds_story         # one component's variants + live preview URLs
  - ds_component     # a component's API from source (props, usage) — any public export
  - ds_tokens        # the --pl-* vocabulary (takes a section)
  - ds_kit_classes   # the no-build class vocabulary
  - ds_rules         # the visual-identity rules
  - ds_check         # lint a snippet against the tokens
  - ds_audit_repo    # audit a local checkout (reads only under the allowed roots)
  - ds_audit_url     # audit a site (a probe JSON, or a static fetch of a public URL)
  - ds_component_gaps  # decompose a probed site into covered / variant-gap / missing components
```

The allowlist is **deny-by-default**, so a foreign client gets only what you name (`"*"` exposes
everything). All of the read tools are MCP-safe — none are on the HITL incompatible list. The
tool docstrings are what the client sees as tool descriptions, which is why they read as
instructions rather than summaries.

This is deliberately not a `register_mcp_server` call: **that seam is for a server the agent
*connects to*, not one it exposes.** The outward direction is already solved by the host, so
shipping one here would be both the wrong seam and a duplicate.
