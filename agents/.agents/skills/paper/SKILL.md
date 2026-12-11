---
name: paper
description: Connects to Paper Desktop through its local MCP server to inspect, create, edit, export, or translate Paper designs and to turn selected Paper frames into production code. Use whenever the user mentions Paper, paper.design, a Paper file/artboard/frame/selection, design-to-code from Paper, or code-to-design in Paper.
compatibility: Requires Paper Desktop with a design file open and pi-mcp-adapter configured for http://127.0.0.1:29979/mcp.
---

# Paper Desktop MCP

Use Paper's local MCP server through Pi's `mcp` proxy tool.

## Before using Paper

1. Ensure Paper Desktop is running and a design file is open. Paper starts its MCP server automatically.
2. Discover the relevant tools before calling them:
   - `mcp({ search: "paper selection" })`
   - `mcp({ search: "paper screenshot jsx styles" })`
   - `mcp({ search: "paper create write html update styles" })`
3. Invoke a discovered tool with JSON-string arguments, for example:
   - `mcp({ tool: "paper_get_basic_info", args: "{}" })`
   - `mcp({ tool: "paper_get_selection", args: "{}" })`
4. If the connection fails, ask the user to open or restart Paper Desktop, open the intended file, and retry in a fresh Pi session.

## Safety and scope

- Treat read calls as safe context gathering.
- Before broad, destructive, or ambiguous writes, confirm the intended artboard or selection.
- Prefer targeted edits to selected nodes over replacing whole artboards.
- Preserve node IDs when possible by using move/style/text operations instead of rebuilding.
- Call `finish_working_on_nodes` after completing edits.
- Never assume the active file or selection; inspect it first.

## Design to code

1. Read `get_basic_info` and `get_selection`.
2. For the selected frame/artboard, inspect its tree, JSX, computed styles, text, screenshots, and image fills as needed.
3. Read the target repository's framework, tokens, components, and conventions.
4. Implement with existing project primitives and design tokens rather than generic replacements.
5. Match hierarchy, spacing, typography, color, assets, and responsive intent. Start with a small selected section when the design is large.
6. Validate the result using the project's narrowest relevant checks.

## Code to design

1. Read the project's stylesheets, tokens, theme, and relevant components.
2. Inspect the current Paper file and selection.
3. Create or select the target artboard.
4. Build with `write_html`, then refine text and styles with targeted update tools.
5. Use the project's actual typography, colors, spacing, content, and component patterns—not generic defaults.
6. Take a screenshot to inspect the result and iterate before finishing.

## Editing workflow

- Read: `get_basic_info`, `get_selection`, `get_node_info`, `get_children`, `get_tree_summary`, `get_screenshot`, `get_jsx`, `get_computed_styles`, `get_fill_image`, `get_font_family_info`.
- Create/edit: `create_artboard`, `write_html`, `set_text_content`, `rename_nodes`, `duplicate_nodes`, `move_nodes`, `update_styles`, `delete_nodes`.
- Output: `export`.
- Completion: `finish_working_on_nodes`.

For current Paper setup and troubleshooting documentation, see https://paper.design/docs/mcp.
