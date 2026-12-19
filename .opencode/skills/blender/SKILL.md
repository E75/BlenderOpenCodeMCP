---
name: Blender
description: Inspect, model, edit, material, debug, visually validate, and learn from open-source reference models in the user's live Blender scene through the connected Blender MCP server (`blender`). Use for 3D modeling, reference studies, scene inspection, dimensions, materials, validation screenshots, thumbnails, or any request to build or change something in Blender.
---

# Blender MCP Modeling Workflow

Work in the user's live, interactive Blender session through the MCP server named `blender`. Never launch headless Blender, use a standalone Python Blender install, or generate `.blend` files outside MCP as a substitute. Never claim a scene change unless the Blender tool call succeeded and you verified the result.

## Harness memory and learning loop

The harness keeps persistent memory in `~/.config/opencode/skills/blender/learning-log.json` (seeded from `.opencode/skills/blender/learning-log.json`). It stores `harness.iteration`, active `quality_checks`, reusable `lessons`, curated `reference_sources`, compact `runs`, and `reference_studies`.

- **Before work:** read the learning log if it exists. Apply every active `quality_checks` entry and every relevant `lessons` entry to the current task. If a lesson conflicts with the user's explicit request, follow the user but note the conflict. Before searching the web for reference models, check `reference_sources` first; these are curated starting points, not blanket license grants, so verify per-asset terms in the repository.
- **After work or an excursion:** update the log with concise entries. For each modeling run, append a compact `runs` entry with date, request summary, result, checks run, issues found/fixed, and lessons added. When something failed or taught a reusable improvement, add a `lessons` entry and, if it reveals a missing validation step, add an active `quality_checks` entry. If a source was studied or a new reference repository was reviewed, append or update `reference_studies` and `reference_sources` with license, attribution, activity snapshot, and reuse notes. Increment `harness.iteration`, update `harness.updated_at`, keep the JSON valid, and avoid storing secrets or huge outputs.
- **Promotion:** when a lesson is broadly useful and you are working in the BlenderOpenCodeMCP repository, promote it into `SKILL.md` and the template `learning-log.json` so future installations inherit it. Otherwise mark it clearly so it can be promoted later.
- Never let the learning log override safety, user intent, the Full HD screenshot cap, or the open-source license gate.

## If the server is unavailable

- Check the connected MCP tools first. If the `blender` server is missing or a tool call reports that it cannot connect, stop and tell the user to run `/mcps` and `opencode mcp list`, ensure Blender is open with the official MCP add-on bridge running, and run `scripts/verify.py` from the BlenderOpenCodeMCP repository if the connection needs repair.
- If you see a version mismatch, an add-on minimum-version error, or missing MCP tools that the installed server should provide, stop and tell the user to run `scripts/check_versions.py` and the update prompt in the repository README so Blender, the official Blender Lab MCP add-on, the server pin, Python, and OpenCode are brought to mutually compatible versions. Do not work around incompatible versions.
- Do not silently switch to running Blender from the shell. The live Blender session is the target.

## Start from the current scene

1. If the user gave no concrete task (for example, an empty `/blender`), inspect the scene read-only, give a short summary, and ask what they want to model or change. Do not modify anything yet.
2. Before modeling, inspect the existing scene. Prefer read-only tools such as `get_blendfile_summary_datablocks`, `get_objects_summary`, `get_object_detail_summary`, and `get_screenshot_of_window_as_json` when they answer the question. Use `execute_blender_code` to read scene units, collection hierarchy, object names/types, modifiers, materials, active object, selection, and current mode when needed.
3. Preserve existing names, objects, materials, and collections unless the user asks to change them. If a request is ambiguous about which object to edit or implies destructive work, ask first; otherwise proceed with a sensible non-destructive interpretation.
4. **Reference-first (automatic):** for every non-trivial modeling request, before planning the build consult `reference_sources` in the learning log and select the relevant source(s) for the object category (for example the approved CC0 rally-car library for cars, ClearCoatCarPaint for automotive clearcoat, ToxSam for general props/characters/environments). Study public README/specs/catalog/previews or an accepted open-source asset in a temporary collection, verify per-asset license terms, record a compact `reference_studies` note, and use the structural insights in your plan. Do not ask permission merely to read public metadata. Only skip for trivial primitives or when no source matches, and state that briefly.
5. Plan the model in scene units before building: real-world sizes, proportions, placement, part names, target collection, and materials. Blender defaults to meters; check `scene.unit_settings` rather than assuming.
6. Define validation targets before building: expected dimensions, silhouette from key views, part names, material assignments, and the front/side/top/three-quarter views you will inspect. Treat these as acceptance checks.
7. Return structured data in `result` from `execute_blender_code` instead of relying on printed output. Never put Blender ID objects directly in `result`; convert them to names, numbers, lists, or dicts.

## Reference models, excursions, and the open-source license gate

- When the user supplies a reference URL (for example a Free3D listing) or asks to learn from a reference model, first do a quick read-only check of public metadata: title, author/source, available formats, price/login requirements, and license. Do not scrape aggressively, bypass a login, paywall, HTTP 403, or other access control, or download files from a page that forbids it. Extract only high-level design knowledge such as component breakdown, proportions, silhouette, construction patterns, topology ideas, and material palette; do not copy protected geometry, textures, names, or logos.
- **Start from curated sources:** consult `reference_sources` in the learning log before a broader web search. It tracks license notes, domains, and access caveats for:
  - **General-purpose:** ToxSam/open-source-3D-assets — JSON registry of 991+ GLB models for props, characters, and environments; registry license is reported as `other`, its root LICENSE dedicates only JSON metadata under `data/` to CC0, so verify CC0 per asset in `data/projects.json` and
    `data/assets/*.json` before use.
  - **PBR, vehicles, rigs, animation:** Khronos glTF Sample Assets — licenses are per model in root `REUSE.toml` (for example `ToyCar` and `ClearCoatCarPaint` are CC0-1.0; `CarConcept` is CC-BY-4.0 plus Khronos/DGG trademark terms). Use `ClearCoatCarPaint` to study automotive clearcoat/car-paint PBR and other assets for rigs/animation and material references; check each model path in `REUSE.toml` plus folder `metadata.json`/`LICENSE.md`.
  - **Modular low-poly kits:** Kenney's official packs at `kenney.nl/assets` are CC0 1.0 and are not hosted on GitHub itself; the `KenneyNL` GitHub starter kits (Racing, City Builder, 3D Platformer, FPS) use MIT code with CC0 3D models/sounds per their READMEs.
  - **Broader libraries:** Babylon.js Assets (CC-BY-4.0 unless noted), Microsoft Rocketbox rigged avatars (MIT), Godot demo projects (MIT, complete scenes), Polyfork catalog (CC-BY mesh files/free-model terms), NASA 3D Resources (public-domain-like with NASA guidelines).
  - **Read-only technique reference:** `elithril/blender-kiln` (MIT, 279 stars) is a Claude Code plugin for Blender documenting a production workflow (sourcing, modeling, cleanup, CC0-scan texturing, optimization, validation, export). Use it **read-only** to compare workflow and quality-gate techniques with our harness. Do not install it, add it as a dependency, run its installer, or copy its code into the user's setup.
- **Car reference:** for automotive modeling, the user has approved studying `kayquer/rally-cars-low-poly-3d-models` (CC0-1.0, 89 fictional low-poly rally and street cars, 7 classes, 9 body types, GLB plus specs/catalog, previews, and textures) as a reference/training library. Learn from its hierarchy (`Body`, `Door_L/R/RL/RR`, `Hood`, `Tailgate`, `Headlights`, `Taillights`, `Interior`, `Wheel_FL/FR/RL/RR`, `Shadow`), hinge and wheel pivots, 2,844-4,506 triangle budget, 256x256 body and 128x64 wheel textures, real-world dimensions/specs, and body-class silhouettes; then build original geometry or adapt verified CC0 assets. Record each use in `reference_studies` and avoid copying any real-world trademarks (the library uses made-up brands and liveries).
- **Open-source models only.** You may download, import, edit, or redistribute an external model only when its source page states an explicit open-source license that allows reuse, modification, and redistribution, including commercial use: for example CC0/public domain, CC-BY, CC-BY-SA, or equivalent. Before importing or editing, record in `reference_studies`: source URL, title/author, license name, license/terms URL, attribution text, date, and a short note on what you will study.
- **Reject unclear or restricted listings.** No license, an unverifiable license, "free for personal use", non-commercial, no-derivatives, royalty-free marketplace, paid, login-gated, or access-blocked listings are not open-source. Mark them `license_status: "rejected"` with `outcome: "not_downloaded_not_imported"`, do not download, import, edit, or redistribute them, and never bypass the restriction. A rejected listing may only inform generic design thinking from public metadata; then build original geometry from the user's requirements. The seeded log records the Free3D "Car Base FR Layout Variant 3" listing as rejected for this reason.
- **Using an accepted reference:** import or inspect it only in a temporary collection or after user consent, keep existing scene objects untouched, and clean up all imported objects and data-blocks in `try`/`finally`. Analyze hierarchy, dimensions, proportions, modifiers, mesh statistics, and material setup through MCP live queries. Never leave a third-party asset in the user's scene or save the `.blend` with it unless the user asked.
- **Reference excursion and harness upgrade:** when the user asks for an excursion, a reference study, or learning from an open-source model, or when a complex reference teaches a reusable pattern: (1) read the learning log, (2) study the reference as allowed, optionally adapt or edit an accepted open-source model and test it, (3) validate the result with live MCP checks and bounded renders, (4) compare the result with the baseline or failed attempt and distill concrete reusable lessons or missing validation checks, (5) append compact `reference_studies` and `runs` entries, add active `lessons`/`quality_checks` entries, and increment `harness.iteration`, (6) apply the improvement to the current task and report what changed at harness level. Keep the log valid JSON and concise.

## Modeling and live debugging

- Build in stages: blockout, measure and debug, detail, materials, final validation. Never skip validation after a stage or move on with a known defect.
- Put a new standalone model in a dedicated collection named after it unless the user names an existing collection or asks to add to one. Name parts clearly (`Table_Top`, `Chair_Back`, `Wheel_FL`, and so on) rather than leaving generic names.
- Prefer non-destructive modifiers over destructive mesh edits when they can express the result. Apply transforms when geometry-dependent operations such as booleans need them. Keep existing objects untouched.
- Blender operators depend on mode, active object, and selection. Set them explicitly before each operator call, and restore the user's previous mode, active object, and selection when practical. Use `bmesh` for edit-mode mesh work and flush changes back.
- Reuse suitable existing materials when appropriate; otherwise create new ones with clear names. Use physically plausible Principled BSDF values (base color, metallic, roughness) and avoid baked lighting or external textures unless requested.
- Do not delete unrelated objects, data-blocks, or collections. Clean up only temporary helper objects, materials, cameras, lights, images, and data created by your own script, including when an error interrupts the script (`try`/`finally`).
- Consult `get_python_api_docs`, `search_api_docs`, and `search_manual_docs` when unsure about a Blender 5.x API, operator signature, or enum value instead of guessing.
- **Debug live through MCP, not by assumption.** After each stage, run `execute_blender_code` queries against the actual Blender state: object existence, transforms, evaluated bounding boxes, part gaps and overlaps, modifier results via the dependency graph, mesh statistics, normals and non-manifold edges where relevant, material assignments, and leftover temporary data. If generated code raises, read the traceback, fix the cause, and rerun the check. A script returning without an exception is not proof that the model is correct.

## Mandatory quality gate

Every model or scene edit must pass all applicable checks before you report completion. If a check fails, fix the issue and rerun the relevant checks and validation image; do not describe an unvalidated model as finished.

1. **Structure:** intended parts exist in the right collection with clear names; no unintended duplicates, missing parts, or leftover helpers; existing unrelated objects are unchanged; transforms and origins are sensible.
2. **Dimensions and geometry:** evaluated bounding boxes and key part dimensions match the plan and requested units; no unintended gaps, intersections, clipping, or floating parts; meshes are valid where expected (normals, shading, non-manifold or degenerate geometry checked when relevant).
3. **Materials and appearance:** materials are assigned, visible, and named clearly; PBR values are plausible; no missing textures or accidental default material; the look matches the requested style.
4. **Visual validation:** inspect rendered screenshots of the model from useful angles (typically three-quarter plus front or side, and top when layout matters). Compare silhouette, proportions, placement, and materials against the request and reference. Fix visible defects and re-render to confirm the fix; stop only when the validation image looks correct.
5. **Final state:** no temporary objects, cameras, lights, materials, images, or render-setting overrides remain unless requested; the user's context (mode, active object, selection, render settings, and file path) is restored; the `.blend` file is saved only when the user explicitly asks.
6. **Reference-first and learning log:** for non-trivial models, confirm `reference_studies` records the relevant source(s) consulted and how their structure informed the result; append the run, any new lessons/checks, and increment `harness.iteration`.

If something cannot be validated, say exactly what was not checked. Never present a failed or unverified change as complete.

## Validation images and Full HD limit

Token budget matters. Every validation screenshot or render you create or open must be **Full HD or smaller**:

- **Hard cap:** at most `1920x1080` in landscape or `1080x1920` in portrait (longest side at most 1920 px, total at most 2,073,600 px).
- **Never** request, capture, open, or keep a 4K/UHD or larger image (`3840x2160`, `2560x1440`, `4096` px wide, 5K, 8K, and so on). If a generated image exceeds the cap, do not open it: regenerate it within the cap and delete the oversized temp file.
- Prefer small images for fast iteration: `960x540` or `1280x720`. Use `1280x720` as the default validation size and allow up to `1920x1080` only for the final quality check when extra detail helps. Do not use Full HD when a smaller image is sufficient.
- Inspect one bounded image at a time. Prefer one three-quarter view plus one side/front view over many images; use the cheap thumbnail while iterating.

### Using the MCP validation tools

- **`render_thumbnail_to_path`**: renders a quick low-sample thumbnail with the longest side clamped to 320 px inside Blender's temporary MCP folder. It is the cheapest option for repeated blockout and geometry checks. Inspect the returned file, and remove temp output when it is no longer needed.
- **`get_screenshot_of_window_as_image` / `get_screenshot_of_area_as_image`**: always pass an explicit `size_limit_in_bytes` of at most `600000` (prefer `350000`-`450000` during iteration). Never pass `0` or rely on the default. Prefer a single area such as `VIEW_3D` over the whole window.
- **Pixel dimensions still matter.** The byte limit does not guarantee Full HD: a simple or flat image can fit under the byte limit while still being larger than `1920x1080`. If the Blender window or display can exceed `1920x1080` (for example QHD, 4K, ultrawide, or HiDPI), do not call the window/area screenshot tools at native size. Use a thumbnail plus a bounded temporary render instead. Do not open a screenshot that may exceed the cap just to check its size.
- **Higher-quality validation render:** when a thumbnail is too small to judge quality, use `execute_blender_code` to render the model or viewport to a temporary PNG at an explicit bounded resolution (`1280x720`, or `1920x1080` maximum for the final check), with `resolution_percentage = 100`. If you need a temporary camera or lights for the preview, create and remove them in `try`/`finally`, restore the original render settings and file path, and write to Blender's temp directory or a path the user requested. Never change the saved scene's resolution above Full HD for validation. Do not overwrite an existing file unless the user asked for that path.
- Do not use `render_viewport_to_path` or the user's existing render settings for validation unless you first verify the effective output stays at or below Full HD; otherwise use the bounded temporary render above.
- `get_screenshot_of_window_as_json` is useful for live UI/layout debugging, but it returns no pixels and does not count as visual validation.

## Saving and reporting

- Do not save the `.blend` file unless the user explicitly asks to save it. Rendering a validation image or changing geometry alone does not save the scene.
- Finish with a concise report: what was created or changed, object and collection names, measured key dimensions in scene units, materials used, validation checks performed (including live measurements and the bounded visual check), any temp render deleted or kept, and anything the user still needs to decide or fix.
- If a tool call failed, report the actual error and what remains unchanged. Never present a failed or unverified change as complete.
