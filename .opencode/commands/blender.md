---
description: Inspect, model, or edit the live Blender scene through Blender MCP
---

Handle the following request in the user's live Blender session using the connected Blender MCP server named `blender`.

Before acting, load the `blender` skill (skill ID `blender`) and follow its workflow, mandatory quality gate, visual validation rules, Full HD screenshot limit, and safety rules. Use the `blender` MCP tools directly. Do not use shell commands, headless Blender, or standalone `.blend` generation scripts as a substitute for the MCP server. Do not report a model as complete until it has been live-debugged and visually validated with bounded (Full HD or smaller) validation images.

If the `blender` MCP server is unavailable or a tool call fails to connect, stop and tell the user to check `/mcps` and `opencode mcp list`, then run the verification script from the BlenderOpenCodeMCP repository if needed. Do not pretend to have used Blender.

Request:
$ARGUMENTS
