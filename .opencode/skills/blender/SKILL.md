---
name: Blender
description: Inspect, model, edit, material, and render the user's live Blender scene through the connected Blender MCP server (`blender`). Use for 3D modeling, scene inspection, dimensions, materials, thumbnails, or any request to build or change something in Blender.
---

# Blender MCP Modeling Workflow

Work in the user's live, interactive Blender session through the MCP server named `blender`. Never launch headless Blender, use a standalone Python Blender install, or generate `.blend` files outside MCP as a substitute. Never claim a scene change unless the Blender tool call succeeded and you verified the result.

## If the server is unavailable

- Check the connected MCP tools first. If the `blender` server is missing or a tool call reports that it cannot connect, stop and tell the user to run `/mcps` and `opencode mcp list`, ensure Blender is open with the official MCP add-on bridge running, and run `scripts/verify.py` from the BlenderOpenCodeMCP repository if the connection needs repair.
- Do not silently switch to running Blender from the shell. The live Blender session is the target.

## Start from the current scene

1. If the user gave no concrete task (for example, an empty `/blender`), inspect the scene read-only, give a short summary, and ask what they want to model or change. Do not modify anything yet.
2. Before modeling, inspect the existing scene. Prefer read-only tools such as `get_blendfile_summary_datablocks`, `get_objects_summary`, `get_object_detail_summary`, and `get_screenshot_of_window_as_json` when they answer the question. Use `execute_blender_code` to read scene units, collection hierarchy, object names/types, modifiers, materials, active object, selection, and current mode when needed.
3. Preserve existing names, objects, materials, and collections unless the user asks to change them. If a request is ambiguous about which object to edit or implies destructive work, ask first; otherwise proceed with a sensible non-destructive interpretation.
4. Plan the model in scene units before building: real-world sizes, placement, part names, and target collection. Blender defaults to meters; check `scene.unit_settings` rather than assuming.
5. Return structured data in `result` from `execute_blender_code` instead of relying on printed output. Never put Blender ID objects directly in `result`; convert them to names, numbers, lists, or dicts.

## Modeling rules

- Build in stages: blockout first, then measure, then add detail, materials, and verification renders. Fix known geometry defects before adding polish.
- Put a new standalone model in a dedicated collection named after it unless the user names an existing collection or asks to add to one. Name parts clearly (`Table_Top`, `Chair_Back`, `Wheel_FL`, and so on) rather than leaving generic names.
- Prefer non-destructive modifiers over destructive mesh edits when they can express the result. Apply transforms when geometry-dependent operations such as booleans need them. Keep existing objects untouched.
- Blender operators depend on mode, active object, and selection. Set them explicitly before each operator call, and restore the user's previous mode, active object, and selection when practical. Use `bmesh` for edit-mode mesh work and flush changes back.
- Update the dependency graph before reading evaluated geometry, world matrices, or modifier results. Measure bounding boxes, dimensions, gaps, overlaps, and alignment after every major stage and compare them with the plan.
- Reuse suitable existing materials when appropriate; otherwise create new ones with clear names. Use physically plausible Principled BSDF values (base color, metallic, roughness) and avoid baked lighting or external textures unless requested.
- Do not delete unrelated objects, data-blocks, or collections. Clean up only temporary helper objects and data created by your own script, including when an error interrupts the script (`try`/`finally`).
- Consult `get_python_api_docs`, `search_api_docs`, and `search_manual_docs` when unsure about a Blender 5.x API, operator signature, or enum value instead of guessing.

## Visual verification

- After building or editing something visible, render a thumbnail with `render_thumbnail_to_path` or take a screenshot and inspect the result. Use a temporary path or a path the user requested; do not overwrite an existing file unless the user asked for that path.
- Judge the result against the request from useful views (front, side, top, or three-quarter as relevant). Fix clear proportion, placement, clipping, or naming problems before finishing.
- Do not claim the result was visually checked unless a render or screenshot call actually succeeded.

## Saving and reporting

- Do not save the `.blend` file unless the user explicitly asks to save it. Rendering a thumbnail or changing geometry alone does not save the scene.
- Finish with a concise report: what was created or changed, object and collection names, key dimensions in scene units, materials used, any render path produced, and anything the user still needs to decide or fix.
- If a tool call failed, report the actual error and what remains unchanged. Never present a failed or unverified change as complete.
