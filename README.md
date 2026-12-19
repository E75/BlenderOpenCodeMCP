# Blender MCP for OpenCode

One-command installer, AI runbook, live verification test, and version-compatibility/update tooling for connecting the **official Blender Lab MCP add-on** to **OpenCode CLI and OpenCode Desktop**. It also installs a global **`/blender` command** and an auto-invoked **Blender modeling skill** with live debugging, mandatory quality validation, a Full HD screenshot cap, an open-source-only reference workflow, and a persistent JSON learning log so the harness improves with every excursion.

- Official Blender MCP documentation: <https://www.blender.org/lab/mcp-server/>
- Official MCP server source: <https://projects.blender.org/lab/blender_mcp> (pinned to latest official release tag `v1.0.3`)
- Tested with Blender `5.3.1`, official add-on `1.0.3`, OpenCode `v2.6.3`, and Python `3.15.3`

## How it works

OpenCode speaks MCP natively, so no custom OpenCode plugin code is required. This repository installs the official Blender Lab MCP server into an isolated Python environment, registers it globally with OpenCode as the local MCP server `blender`, and verifies the complete chain against a live Blender session.

```text
OpenCode (CLI or Desktop)
        |  MCP over stdio
        v
Official Blender Lab MCP server  (blender-mcp, installed by this repo)
        |  TCP on localhost:9876, NUL-delimited JSON
        v
Blender + official MCP add-on    (already enabled inside Blender)
```

> **Do not install `blender-mcp` from PyPI.** The PyPI name belongs to a renamed community project (`mcp-for-blender`), not the official Blender Lab server. This repository always installs the official package from `projects.blender.org/lab/blender_mcp` at the pinned tag.

## One-prompt install (for you or an AI agent)

Give OpenCode this prompt:

```text
Go to https://github.com/E75/BlenderOpenCodeMCP and install Blender MCP for OpenCode.
Follow AGENTS.md exactly, register the MCP server globally, then run the non-destructive
verification test in my running Blender instance and report the result.
```

If you already have a local clone, point OpenCode at that folder instead.

OpenCode automatically reads [`AGENTS.md`](AGENTS.md) from the repository root. That file contains the complete runbook an AI agent needs: prerequisites, safe installation commands, how to handle a stopped Blender bridge, verification requirements, and the final report format.

The same procedure in two commands is:

```powershell
python scripts\install.py
python scripts\verify.py
```

On macOS/Linux use `python3` instead of `python`.

## Requirements

| Requirement | Details |
| --- | --- |
| Blender | Latest stable Blender, at least `5.1.0` for official MCP add-on `1.0.3` (`blender_version_min = 5.1.0` in the add-on manifest). Tested with `5.3.1`. |
| Blender MCP add-on | Official **MCP** add-on by Blender Lab, installed and enabled, on the same release version as the server (`1.0.3` when this repo is pinned to `v1.0.3`). See [Set up the Blender add-on](#set-up-the-blender-add-on). |
| Python | Latest stable Python `3.10` or newer on `PATH` (official `blender-mcp` requires `>=3.10`; tested with `3.15.3`). Used to create the isolated server environment. |
| Git | Required by `pip` to fetch the pinned official server tag and by `check_versions.py` to check the latest release tag. |
| OpenCode | Latest stable OpenCode V2 or newer, either the CLI or Desktop app. Tested with `v2.6.3`. The installer finds `opencode` on `PATH` and, on Windows, the CLI bundled with OpenCode Desktop. |
| Network | Access to `projects.blender.org` and PyPI during installation and version checks. |
| Running Blender | Needed for `verify.py` and `check_versions.py`, not for `install.py`. |

An OpenCode V1 CLI is ignored because it does not support the V2 MCP registration command used here. If you have both an old `opencode` on `PATH` and a V2 desktop app, the installer automatically selects the V2 executable. You can also force one:

```powershell
python scripts\install.py --opencode "C:\path\to\opencode-cli.exe"
# or set the OPENCODE_BIN environment variable
```

### Version compatibility policy

- **Matching releases:** the Blender MCP add-on and the `blender-mcp` server must come from the same official Blender Lab release. This repo currently pins `v1.0.3`, which is the latest `vX.Y.Z` release tag in the official repository. `verify.py` fails if the live add-on version differs from the pinned server version.
- **Blender minimum:** the add-on's `blender_manifest.toml` defines `blender_version_min`; for add-on `1.0.3` that is `5.1.0`. Use the latest stable Blender that meets the minimum. `verify.py` fails if the live Blender version is older than the add-on's minimum.
- **Python and SDK constraints:** the official server declares `requires-python >=3.10` and `mcp[cli]>=1.2.0,<2`; the installer resolves compatible dependencies inside its private virtual environment. Do not install a newer MCP SDK major into that environment manually.
- **Never mix incompatible versions.** When a newer official release appears, update the add-on, repository pin, and server together. Use the [update prompt](#one-prompt-update-for-you-or-an-ai-agent) or run `python scripts\check_versions.py` to inspect the current matrix before changing anything.

## Set up the Blender add-on

The installer does not install Blender extensions. Do this once inside Blender on every machine:

1. Open Blender and enable **Online Access** when prompted (required by the official add-on to start its local bridge).
2. Open **Preferences > Get Extensions**. Add the Blender Lab repository if needed: <https://lab.blender.org/>.
3. Find the **MCP** add-on (maintainer: Blender Lab) and install or update it to the newest release available for your Blender version. Enable it. Keep the add-on version matched with this repo's pinned server version (`1.0.3` currently).
4. Open the add-on preferences and check:
   - **Host:** `localhost`
   - **Port:** `9876`
   - **Auto Start:** enabled (recommended), or click **Start MCP Bridge Server** manually.
5. Confirm the preferences show **Server is running**. Keep Blender open while using OpenCode.

Only one process can listen on port `9876`. If you use a different host or port, see [Custom host or port](#custom-host-or-port).

## Manual installation

```powershell
git clone https://github.com/E75/BlenderOpenCodeMCP.git BlenderOpenCodeMCP
Set-Location BlenderOpenCodeMCP
python scripts\install.py
python scripts\verify.py
python scripts\check_versions.py
```

macOS/Linux:

```bash
git clone https://github.com/E75/BlenderOpenCodeMCP.git BlenderOpenCodeMCP
cd BlenderOpenCodeMCP
python3 scripts/install.py
python3 scripts/verify.py
python3 scripts/check_versions.py
```

If `python` is missing or older than 3.10 on Windows, try `py -3`. Reopen the terminal after installing Python or Git.

### What `install.py` changes

The installer is idempotent and only manages its own files and the `blender` MCP entry:

1. Checks Python, Git, and locates an OpenCode V2+ CLI.
2. Creates an isolated virtual environment at `~/.config/opencode/blender-mcp/.venv`.
3. Installs official `blender-mcp` `1.0.3` from `git+https://projects.blender.org/lab/blender_mcp.git@v1.0.3#subdirectory=mcp` unless that exact version is already installed.
4. Registers the server globally with:
   ```text
   opencode mcp add blender --global -- <venv-python> -m blmcp
   ```
   OpenCode writes the `blender` entry to its global config (`~/.config/opencode/opencode.json` or `.jsonc`). Other MCP servers and settings are preserved.
5. Waits until `opencode mcp list` reports `blender` as `connected`.

Options:

| Flag | Purpose |
| --- | --- |
| `--opencode PATH` | Use a specific OpenCode V2+ CLI executable. |
| `--reinstall` | Force a clean reinstall of the pinned official server version. |

The virtual environment lives outside this repository, so updating or deleting the clone does not break the registered server.

Installer step 4 also copies the OpenCode integration assets from this repository into your global OpenCode config:

| Source in this repo | Global destination | Purpose |
| --- | --- | --- |
| `.opencode/commands/blender.md` | `~/.config/opencode/commands/blender.md` | Registers `/blender` in every OpenCode project. |
| `.opencode/skills/blender/SKILL.md` | `~/.config/opencode/skills/blender/SKILL.md` | Gives agents the Blender MCP modeling workflow, learning-log loop, open-source-only reference rules, live debugging, mandatory quality gate, Full HD screenshot policy, and safety rules; advertised automatically for Blender tasks. |
| `.opencode/skills/blender/learning-log.json` | `~/.config/opencode/skills/blender/learning-log.json` | Persistent harness memory with active quality checks, lessons, curated reference sources, reference studies, and run history. Seeded **only if missing**; an existing log is kept across updates so accumulated learnings survive. |

## Verification test

```powershell
python scripts\verify.py
```

`verify.py` automatically runs itself with the installed virtual environment's Python and performs five end-to-end checks:

1. **Bridge reachable** — opens a TCP connection to `localhost:9876`.
2. **OpenCode registry and `/blender` integration** — runs `opencode mcp list` and requires `blender` to be `connected`, then checks that the global `/blender` command, `blender` skill, and learning-log JSON are installed, that the learning log is valid JSON with the required keys, and that every `reference_sources` entry includes `url`, `license_url`, and `allowed_use`.
3. **MCP handshake, tool catalog, and version compatibility** — launches the official server directly over MCP stdio, initializes the session, verifies expected tools such as `execute_blender_code`, `get_objects_summary`, `get_screenshot_of_window_as_image`, and `get_python_api_docs`, reads the live add-on manifest, requires the add-on version to match the pinned server version, and requires Blender to meet the add-on's `blender_version_min`.
4. **Non-destructive modeling test in Blender** — calls `execute_blender_code` to create a temporary 4-vertex, 1-face mesh named `__opencode_mcp_self_test__` in the current scene, asserts that Blender sees the object and geometry, then removes both the object and mesh data-block in a `finally` block.
5. **Scene unchanged** — compares the object count, sorted object-name hash, mesh data-block count, and `.blend` path before and after the test to prove nothing was left behind.

The test does not change the selection, active object, mode, or existing objects, and it never saves the `.blend` file.

Expected output (counts and versions depend on your scene):

```text
[1/5] Blender MCP bridge reachable ... PASS (localhost:9876)
[2/5] OpenCode connected, /blender command, and skill installed ... PASS (opencode v2.6.3; /blender command, skill, and learning log present)
[3/5] MCP handshake, tool catalog, and version compatibility ... PASS (26 tools; add-on 1.0.3 matches server 1.0.3; Blender 5.3.1 >= 5.1.0)
[4/5] Non-destructive modeling test in Blender ... PASS (Blender 5.3.1; temporary mesh created and removed)
[5/5] Scene unchanged after test ... PASS (25 objects and 24 mesh data-blocks unchanged)

RESULT: PASS - Blender MCP is connected to OpenCode and the live Blender test succeeded.
The test left no temporary objects behind and did not save the .blend file.
```

The script exits with code `0` only when all five checks pass. On failure it prints `RESULT: FAIL - ...` with a concrete cause and remediation hint, and exits with code `1`.

## Using Blender from OpenCode

After installation, check that OpenCode sees the server:

```powershell
opencode mcp list
```

You should see `blender` listed as `connected`. In an OpenCode session, `/mcps` shows the same status. If a session was already open, run `/reload` or open `/mcps`; config changes are normally picked up live without restarting OpenCode.

The server registers 26 tools under the `blender` namespace. The main tool for modeling is `execute_blender_code`, which runs Python with full access to Blender's `bpy` API. OpenCode also gets the server's own instructions for inspecting scenes, using operators and context correctly, and returning structured data.

The fastest way to start modeling is the global slash command, which uses Blender MCP and loads the Blender skill automatically:

```text
/blender create a 3d detailed car model for me
```

You can also ask for Blender work without the slash command. Example prompts:

```text
Inspect the current Blender scene. Summarize the collections, object types, active object,
units, and render engine. Do not modify anything.
```

```text
Create a simple low-poly wooden table (1.4 m x 0.7 m x 0.75 m) in a new collection called
"Props" near the 3D cursor. Leave all existing objects unchanged, verify its dimensions,
and render a thumbnail so I can inspect it.
```

```text
The selected chair is too tall. Fix its proportions without renaming it or changing its
materials. Check the result from the front and side, then show me the measurements.
```

A reliable modeling workflow is: inspect first, plan proportions, build with named parts, measure bounding boxes, render a thumbnail, fix issues, and save only when you explicitly ask.

## The `/blender` command and skill

The installer makes two complementary OpenCode features globally available to every project:

- **`/blender` command** (`~/.config/opencode/commands/blender.md`) — an explicit slash command. Everything after `/blender` is forwarded as the modeling request. The template tells the agent to load the `blender` skill and use the connected `blender` MCP server, follow the mandatory quality gate and Full HD screenshot limit, and never report a model as complete before live debugging and visual validation. It must not silently fall back to shell commands or headless Blender.
- **`blender` skill** (`~/.config/opencode/skills/blender/SKILL.md`) — the reusable modeling workflow, live debugging, quality gate, screenshot budget, and safety rules. OpenCode advertises it automatically for Blender-related requests, and `/blender` loads it explicitly. It covers inspecting the scene first, planning in scene units, non-destructive modeling, live MCP state checks, mandatory validation before declaring a model finished, bounded validation screenshots and thumbnails, restoring operator context, and saving only when asked.

### Mandatory validation and screenshot budget

Every model or scene edit must pass the skill's quality gate before the agent reports completion:

- **Live debugging through MCP:** after each stage, inspect the actual Blender state (object existence, transforms, evaluated bounding boxes, gaps/overlaps, modifier results, mesh health, materials, leftover helpers). Script-level success without measured checks is not enough.
- **Quality gate:** verify structure, dimensions/geometry, materials, visual appearance, and cleanup/context restore. If a check fails, fix the issue and re-render/re-measure instead of calling the model finished.
- **Visual validation:** inspect rendered views of the model (typically three-quarter plus front/side, top when needed) and compare silhouette, proportions, placement, and materials against the request. Fix visible defects and re-check.
- **Full HD cap, never 4K:** every validation screenshot or render created or opened must be at most `1920x1080` landscape or `1080x1920` portrait (longest side <= 1920 px, total <= 2,073,600 px). Never request, capture, open, or keep 4K/UHD or larger images (`3840x2160`, `2560x1440`, `4096` px wide, 5K, 8K, etc.).
- **Token-saving defaults:** prefer `960x540` or `1280x720` for iteration and keep `1920x1080` for a final check when extra detail helps.
- **Tool limits:** `render_thumbnail_to_path` is fixed at 320 px longest side and is the cheapest option for repeated checks. For `get_screenshot_of_window_as_image` and `get_screenshot_of_area_as_image`, always pass an explicit `size_limit_in_bytes` of at most `600000` (prefer `350000`-`450000` during iteration), never `0`/default, and prefer a single area such as `VIEW_3D` over the whole window. Because a byte limit does not guarantee pixel dimensions, avoid native window screenshots when the display or window can exceed `1920x1080` (QHD, 4K, ultrawide, HiDPI); use a bounded temporary Blender render instead.
- **Higher-quality checks:** when a 320 px thumbnail is not enough, use `execute_blender_code` to temporarily render to a PNG at `1280x720` or at most `1920x1080`, restore render settings and file path in `try`/`finally`, inspect the temporary file, and delete it when done.

### Modular parts: doors, windows, lights, wheels, bumpers, mirrors, and more

The skill requires every functional, moving, light-emitting, damageable, or collision-relevant piece to be a **separate named mesh object**, not loose geometry joined into the main body. Each part gets its own data and material(s), an origin at its real hinge/axle/mount/button center, and a clear parent under a model root (for example `Car_Root` or `Asset_Root`) so the model moves as one hierarchy while parts can open, spin, light up, break, or be replaced independently.

- **Vehicles (as applicable):** keep `Body`/chassis as its own mesh; separate every door (`Door_FL`, `Door_FR`, `Door_RL`, `Door_RR`, origin at hinge), `Hood`, `Trunk`/`Tailgate`, `FuelFlap`; separate window/glass objects (`Window_Windshield`, `Window_Rear`, `Window_FL/FR/RL/RR`) with a glass material; separate each lamp (`Light_Head_L/R`, `Light_Tail_L/R`, `Light_Indicator_FL/FR/RL/RR`, reverse/fog/brake lights) with its own lens, switchable Principled emission/color material, and optional light-source child so lights can appear, change, or fail independently; separate each wheel (`Wheel_FL/FR/RL/RR`, origin at axle for spin/steer; tire/rim may be child meshes); separate `Bumper_Front`, `Bumper_Rear`, `Mirror_L`, `Mirror_R` (origin at mount), `Grille`, plates, wipers, exhaust, spoiler/wing, and trim; separate visible/interactive `Interior`, seats, `SteeringWheel`, `Dashboard`, gear lever, and door handles. Keep door/window openings clear for entering and exiting.
- **Other objects:** separate cabinet doors/drawers/handles, lids/caps/valves, appliance doors, glass panes, wheels/casters, lamp shades/bulbs/lenses/emissive panels, buttons/switches/screens, levers/arms, cushions, shelves/removable panels, and similar pieces. Keep the static main shell/body as its own mesh.
- **Pivots and hierarchy:** origins sit at hinges, axles, slide axes, mounts, or button centers; rotation/scale are applied with predictable local axes; parent relationships and `matrix_parent_inverse` make the root move all children and child rotations/slides behave correctly.
- **Collision readiness:** keep functional modules separate and optionally add simple low-poly hidden collision proxies prefixed `COL_` (for example `COL_Body`, `COL_Door_FL`, `COL_Wheel_FL`, `COL_Bumper_Front`) using convex/box-like shapes parented to the root or matching part. Do not use one giant concave hull for everything and do not replace visual parts with proxies.
- **Validation:** live MCP checks confirm separate object data, role-based names, materials/emission/glass, parent hierarchy, and pivot origins; test representative door/hood/wheel/drawer/mirror pivots and light/glass switching, verify openings/clearance, then reset all test transforms and report the results. Join into one mesh only for a strictly static prop with no interactive, light, damage, or collision-separation needs and when requirements or the user make that clear.

Examples:

```text
/blender create a 3d detailed car model for me
```

```text
/blender
```

```text
/blender Make a low-poly wooden table (1.4 m x 0.7 m x 0.75 m) in a new collection called
"Props" near the 3D cursor. Leave existing objects unchanged, verify dimensions, and
render a thumbnail.
```

```text
/blender Inspect the scene and tell me what is wrong with the chair proportions. Do not
change anything yet.
```

- `/blender` with no extra text inspects the current scene read-only, summarizes it, and asks what you want to build or change.
- `/blender <request>` performs the full inspect → build → measure → render → report workflow through Blender MCP.
- You can also skip the slash command and ask for Blender work in normal language; the auto-invoked `blender` skill provides the same workflow.

Both files are read from `.opencode/` inside this repository and copied globally by `install.py`, so `/blender` works in every project, not only inside the clone. If `/blender` does not appear in the slash-command list immediately after installation, run `/reload` or check that both global files exist and rerun the installer.

### Open-source reference models, curated GitHub sources, and learning log

Reference study works like a short excursion: legally study high-quality open-source models, learn how they are built, apply those lessons to the current task, validate the result, and write reusable lessons back into a JSON harness memory.

#### Open-source license gate

- **Allowed:** assets with explicit open-source terms that permit reuse, modification, and redistribution, such as CC0/public domain, CC-BY, CC-BY-SA, or equivalent terms including commercial use. Record source URL, author, license, terms URL, and attribution in `reference_studies` **before** importing or editing.
- **Rejected:** missing or unverifiable license, "free for personal use", non-commercial, no-derivatives, paid, login-gated, access-blocked (HTTP 403), royalty-free marketplace, or trademark-restricted assets. Never bypass a login, paywall, or access control, and never download, import, edit, or redistribute rejected files.
- **A root repository license is not a blanket license.** Read the asset folder's `LICENSE`, metadata, or terms, prefer CC0/CC-BY assets, and skip anything with unclear or restricted conditions. Every `reference_sources` entry in `learning-log.json` stores `url`, `license_url`, and `allowed_use`; `verify.py` fails if those fields are missing. The skill's `qc-open-source-license` and `qc-per-asset-license` checks enforce this.
- **Recorded example:** the Free3D listing "Car Base FR Layout Variant 3" (`free3d.com/3d-model/car-base-fr-layout-variant-3-8998.html`) is marked `license_status: rejected` with `license_url: null` in the seeded log: it is a paid ($2), login-gated listing, the direct page returned HTTP 403, and no explicit open-source license was found. Its `allowed_use` explicitly forbids downloading, importing, editing, or redistributing files; only public metadata for generic design thinking may be used, then original geometry is built from the user's requirements.
- **Recorded accepted study — Jay-Artist Golf Mk4 (CC-BY 4.0):** the logged read-only study of a legacy Blender 2.59 `Golf-Mk4-Jay-Hardy.blend` (BlendSwap `blend/3976`, author Jay-Artist/Jay Hardy; earlier 1.4 Petrol release `blend/3469` is CC0 1.0) found useful patterns to keep: 71 separate car meshes split into body/trim panels and four wheel assemblies, layered lamp optics (casing, glass, bulbs, indicators, rear lights), split glass pieces, and non-destructive Subsurf/Mirror/Solidify modifiers. It also listed legacy shortcomings to fix instead of copy: flat rootless hierarchy, combined left/right parts, origins at one global point, roughly 2.3x real-world scale, typo/generic names, only two clay materials, missing unpacked textures, ~115.5k base triangles, no collision proxies, and old-version conversion warnings. The study records license/attribution and the `improve on reference` check; the local file was never imported or modified.

#### Curated open-source reference sources

These are seeded in `reference_sources` in the learning log (popularity/activity snapshot: **2026-12-19**; refresh before relying on them). Check each asset's own license and metadata before use.

| Source | Snapshot | License gate | Best for |
| --- | --- | --- | --- |
| [`ToxSam/open-source-3D-assets`](https://github.com/ToxSam/open-source-3D-assets) | 183 stars, active; **general-purpose** | Registry license reported as `other`; root `LICENSE` dedicates JSON metadata under `data/` to CC0; CC0 must be verified per asset in `data/projects.json` and `data/assets/*.json` | General JSON register of **991+ GLB models** for props, characters, and environments (medieval props, vaporwave rooms, Egyptian temples, neon streets, park/architecture/sci-fi kits). Read the exact asset license and source URL first. |
| [`KhronosGroup/glTF-Sample-Assets`](https://github.com/KhronosGroup/glTF-Sample-Assets) | 1,211 stars, active | Per model in root `REUSE.toml`: `ToyCar` and `ClearCoatCarPaint` are CC0-1.0; `CarConcept` is CC-BY-4.0 plus Khronos/DGG trademark terms; also check folder `LICENSE.md`/`metadata.json` | PBR materials and automotive paint/clearcoat (`ClearCoatCarPaint`), rigs and animation references, vehicles, props, furniture, plants/food, glTF showcases (30 showcase models out of 157). |
| [`kayquer/rally-cars-low-poly-3d-models`](https://github.com/kayquer/rally-cars-low-poly-3d-models) | New repo (0 stars at review), active; **user-approved car reference** | CC0-1.0 `LICENSE`; all brands, names, and liveries are fictional | **Car modeling reference/training:** 89 low-poly rally/street cars, 7 classes, 9 body types, meters/Y-up/+Z-front, GLB plus specs, `catalog.json`, previews, textures. Study `Body`, hinge-pivoted `Door_L/R/RL/RR`/`Hood`/`Tailgate`, lights, `Interior`, independent `Wheel_FL/FR/RL/RR`, and `Shadow`; 2,844-4,506 triangles, 256x256 body and 128x64 wheel textures. |
| [`elithril/blender-kiln`](https://github.com/elithril/blender-kiln) | 279 stars, active | MIT; **read-only technique reference — do not install**, no new dependency | Compare production workflow ideas (sourcing, modeling, cleanup, CC0-scan texturing, optimization, validation, export checks) with our skill and reference workflow. Inspect README/docs only; never install/run its plugin or copy its code into the setup. |
| [Kenney (kenney.nl)](https://kenney.nl/assets) | Official asset site, not GitHub; its own repo snapshot | CC0 1.0 asset packs; verify the license note on each pack page | **Modular low-poly kits** for game-ready vehicles, characters, city/nature pieces, props, and UI; clean silhouettes and consistent palettes. |
| [`KenneyNL` Starter Kits](https://github.com/orgs/KenneyNL/repositories?q=Starter-Kit) | City Builder 1,540, 3D Platformer 1,295, FPS 1,036, Racing 489, Basic Scene 474 stars | MIT code; READMEs state 3D models/sprites/sounds are CC0 | Game-ready Godot starter kits with CC0 modular low-poly assets: racing vehicles and track tiles, city buildings/roads, FPS weapons/enemies, platformer pieces. Great for scales, palettes, vehicle part separation, and modular consistency. |
| [`BabylonJS/Assets`](https://github.com/BabylonJS/Assets) | 166 stars, active | CC-BY-4.0 unless the asset folder says otherwise; multi-GB repository | Broad meshes, environments, skyboxes, materials, textures, particles, splats, and Mixamo assets. Fetch only the files you need and preserve attribution. |
| [`microsoft/Microsoft-Rocketbox`](https://github.com/microsoft/Microsoft-Rocketbox) | 665 stars; archived 2022 | MIT | 115 high-quality rigged human avatars: body proportions, clothing/texture layout, skeleton and weight-painting study. Large repo; fetch only needed avatars. |
| [`godotengine/godot-demo-projects`](https://github.com/godotengine/godot-demo-projects) | 9,992 stars, active | MIT root; some folders include third-party notices | Official complete 3D demo scenes: scene graph, camera/lighting/environment setup, physics, racing/platformer compositions, engine-ready import conventions. Check folder notices before reusing assets. |
| [`lucas-martinic/polyfork-catalog`](https://github.com/lucas-martinic/polyfork-catalog) | 1,173 stars, active | Mesh files (GLB/FBX/USD/OBJ) are CC-BY-4.0 with each model's credit line; free-model terms also apply; `.mjs` sources and HD editions are **not** CC-BY; read `polyfork.dev/licensing` | 4,308 low-poly models and 41 themed kits: palette/scale consistency, modular kit design, vehicles, buildings, props, UI, environments. |
| [`nasa/NASA-3D-Resources`](https://github.com/nasa/NASA-3D-Resources) | 3,915 stars, active | README says free and without copyright, with NASA usage guidelines; no SPDX file. Logos/insignia and implied endorsement are restricted. | Spacecraft, rovers, aircraft, telescopes, planets, and science hardware: complex hard-surface layout, authentic aerospace proportions, panel/greeble organization. |

**ToxSam is the best general-purpose starting point** because its registry spans props, characters, environments, architecture, kits, and creatures; verify CC0 per asset because the registry itself is `other`/metadata-CC0, not a blanket asset license. Pair it with specialist sources: Khronos/Babylon for PBR and engine-ready references (including `ClearCoatCarPaint` for automotive clearcoat), Kenney/Polyfork for modular low-poly kits, Rocketbox for characters, Godot demos for complete scene composition, NASA for hard-surface aerospace, and the approved CC0 rally-car library for automotive studies. `elithril/blender-kiln` is strictly **read-only** technique comparison; do not install it or add it as a dependency.

##### License URLs and allowed use

Each source URL in `learning-log.json` is paired with an explicit `license_url` and `allowed_use`; if the terms do not clearly allow the intended use, do not use the asset.

- **CC0 1.0** — <https://creativecommons.org/publicdomain/zero/1.0/>: use, modify, redistribute, including commercially, without attribution. Applies to `kayquer/rally-cars-low-poly-3d-models` (verified repo `LICENSE`), Kenney official packs (`kenney.nl/assets`, verify the pack page), `KenneyNL` starter kit models/sounds, and Khronos models whose `REUSE.toml` entry is CC0 (`ToyCar`, `ClearCoatCarPaint`). For ToxSam, only use assets explicitly marked CC0 in their per-asset JSON.
- **CC-BY 4.0** — <https://creativecommons.org/licenses/by/4.0/>: use, modify, redistribute, including commercially, with attribution. Applies to `BabylonJS/Assets` unless a folder says otherwise, `CarConcept` (also subject to Khronos/DGG trademark terms), and Polyfork mesh files when shared/re-hosted (each model's credit line; `.mjs` and HD editions are not CC-BY).
- **MIT** — <https://opensource.org/license/mit>: use, modify, redistribute, including commercially, with copyright/license notice. Applies to `godotengine/godot-demo-projects` code/demos, `KenneyNL` starter kit code, and `microsoft/Microsoft-Rocketbox`; for `elithril/blender-kiln` the MIT code license allows reuse, but our harness policy is stricter: **read-only comparison, do not install or add as dependency**.
- **Per-model / per-asset terms:**
  - Khronos per-model licenses: <https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/REUSE.toml>
  - ToxSam registry data/license: <https://github.com/ToxSam/open-source-3D-assets/blob/main/LICENSE> and per-asset check <https://github.com/ToxSam/open-source-3D-assets/blob/main/data/projects.json> (registry license reported as `other`; verify CC0 per asset)
  - Polyfork full terms: <https://polyfork.dev/licensing>
  - NASA usage guidelines: <https://www.nasa.gov/nasa-brand-center/images-and-media>
  - Kenney Starter Kit code license: <https://github.com/KenneyNL/Starter-Kit-City-Builder/blob/main/LICENSE.md> (asset models/sounds CC0 per README)
- **Rejected / not open-source:** Free3D "Car Base FR Layout Variant 3" — paid ($2), login-gated, HTTP 403, no verified open-source license URL (`license_url: null`). Do not download, import, edit, or redistribute; use only generic design ideas and build original geometry.

#### Persistent learning log and harness upgrades

The template lives at `.opencode/skills/blender/learning-log.json` and is seeded to `~/.config/opencode/skills/blender/learning-log.json` only when missing. Existing logs are never overwritten by updates, so personal learnings persist. Validation step 2 checks that it exists and parses with the required keys.

The JSON stores `harness.iteration` plus:

- `quality_checks` - active validation rules that every future run must apply (live debugging, structure, dimensions/geometry, materials, visual validation, Full HD max, final state, open-source license, per-asset license, **reference-first**, **modular parts**, and **improve on reference**).
- `lessons` - reusable insights, triggers, evidence, and confidence (for example the open-source gate, GitHub source triage, automatic reference-first behavior, car hierarchy/pivot/triangle-budget patterns, separate functional meshes for doors/windows/lights/wheels/bumpers/mirrors, and the Golf Mk4 legacy-reference taxonomy/upgrade lessons).
- `reference_sources` - curated sources with `url`, `license_url`, `allowed_use`, license notes, domains, read-only/install restrictions, access caveats, and snapshot stars/activity.
- `reference_studies` - each studied, approved, read-only, or rejected reference with URL, author, license URL/allowed use, status, outcome, what was learned, shortcomings to improve, and validation evidence. It records the rejected Free3D listing, the accepted CC0 rally-car library, the read-only `elithril/blender-kiln` technique review, and the accepted read-only CC-BY 4.0 Jay-Artist Golf Mk4 legacy `.blend` study.
- `runs` — compact history of modeling runs and outcomes.

On every `/blender` task the skill reads this log, applies active checks and relevant lessons, and **automatically performs the reference-first step**: before planning a non-trivial object it consults `reference_sources`, studies the best matching licensed reference or its structure/spec metadata, records what it learned, and applies those insights to the build. Trivial primitives or a no-match search are skipped with a brief note. After a modeling run or reference excursion the skill records what happened, adds any new lesson or missing check, and increments `harness.iteration`, so the harness gets stricter and more capable over time. Broadly reusable lessons are promoted into this repository's `SKILL.md` and template `learning-log.json`.

## Custom host or port

The defaults `localhost` and `9876` require no extra configuration. If you change the host or port in the Blender add-on preferences, update the `blender` entry in your OpenCode global config to pass matching environment variables:

```jsonc
{
  "mcp": {
    "servers": {
      "blender": {
        "type": "local",
        "command": [
          "C:\\Users\\<you>\\.config\\opencode\\blender-mcp\\.venv\\Scripts\\python.exe",
          "-m",
          "blmcp"
        ],
        "environment": {
          "BLENDER_MCP_HOST": "localhost",
          "BLENDER_MCP_PORT": "9876"
        }
      }
    }
  }
}
```

On macOS/Linux the virtual environment interpreter is `~/.config/opencode/blender-mcp/.venv/bin/python`. Keep the actual path that OpenCode wrote to your config.

For verification against a non-default endpoint, set the same variables before running the test:

```powershell
$env:BLENDER_MCP_HOST = "localhost"
$env:BLENDER_MCP_PORT = "9876"
python scripts\verify.py
```

```bash
BLENDER_MCP_HOST=localhost BLENDER_MCP_PORT=9876 python3 scripts/verify.py
```

## Updating and keeping versions compatible

The server version is pinned in `scripts/_common.py` as `BLENDER_MCP_VERSION`, and updates must keep the official add-on, the repository pin, and the installed server on the **same compatible release**.

### One-prompt update for you or an AI agent

Give OpenCode this prompt when you want the whole setup checked and updated to the latest mutually compatible versions:

```text
Go to https://github.com/E75/BlenderOpenCodeMCP and update my Blender MCP setup for OpenCode
to the latest mutually compatible versions. Follow the update runbook in AGENTS.md: run
scripts/check_versions.py, check my installed Blender, official MCP add-on, OpenCode, Python,
and the repository pin, update what is safe and compatible, update the repo pin if a newer
official Blender Lab MCP release exists, then run scripts/verify.py and report the version
matrix and test result.
```

The update runbook in [`AGENTS.md`](AGENTS.md) tells the agent to compare:

- Installed Blender version against the add-on manifest's `blender_version_min`.
- Installed official MCP add-on version against the repository pin / installed server version.
- Installed `blender-mcp` server version against the pinned tag.
- Python version against the server's `>=3.10` requirement and OpenCode version against V2+.
- The latest official `vX.Y.Z` release tag from `projects.blender.org/lab/blender_mcp` against the repo pin.

It must update mismatched pieces together rather than silently pairing an old add-on with a newer server, and finish with a passing `scripts/verify.py`.

### Manual version check

Run with Blender open and its MCP bridge running:

```powershell
python scripts\check_versions.py
```

macOS/Linux use `python3`. The check prints the system and venv Python versions, installed server version, repository pin, OpenCode version, live Blender version, official add-on version and minimum Blender version, add-on/server match, and whether a newer official release tag exists. It exits `0` only when the local pieces are compatible, and `1` if any `[FAIL]` item needs attention. Use `--offline` to skip the latest-release tag lookup, or `--opencode PATH` to choose a specific V2+ CLI.

The output has one aligned line per check, each ending in `[OK]` or `[FAIL]`: Python system/venv versions, installed server vs repo pin, OpenCode version, live Blender version, official add-on version and manifest minimum, Blender compatibility, add-on/server match, latest official release tag, and a final `RESULT: COMPATIBLE` or `RESULT: INCOMPATIBLE` line.

### Manual update steps

1. **Update Blender** to the latest stable release when the current version is below the add-on's `blender_version_min`, or when you want the newest supported Blender. Never update the MCP add-on to a release that requires a newer Blender than the one you run.
2. **Update the official MCP add-on** inside Blender: **Preferences > Get Extensions**, enable/refresh the Blender Lab repository (`https://lab.blender.org/`), and install or update **MCP** to the newest compatible release. Keep the bridge server running after the update.
3. **Advance the repository pin** when a newer official `vX.Y.Z` release exists: set `BLENDER_MCP_VERSION` in `scripts/_common.py` to that exact version (the tag becomes `vX.Y.Z`). Never point it at a community package or unpinned `main`.
4. **Reinstall and verify:**
   ```powershell
   python scripts\install.py
   python scripts\verify.py
   python scripts\check_versions.py
   ```
   `install.py` reinstalls only when the installed server version differs from the pin; it also refreshes the global `/blender` command and skill from this repository. Use `python scripts\install.py --reinstall` to repair a broken environment or force the same version to reinstall.
5. **Update Python** to the latest stable release if it is missing or below `3.10`; reopen the terminal and rerun the installer so the virtual environment is created with the supported interpreter. Update OpenCode CLI/Desktop when it is missing or below V2.

If a newer official release exists but you have not updated the Blender add-on yet, keep the server at the version matching your installed add-on. Do not update only one side.

## Uninstalling

1. Remove the `blender` entry from `mcp.servers` (or from `mcp` in a legacy V1 config) in `~/.config/opencode/opencode.json` or `opencode.jsonc`. Leave other servers untouched.
2. Delete the isolated environment and server files:
   - Windows: `Remove-Item -Recurse -Force "$HOME\.config\opencode\blender-mcp"`
   - macOS/Linux: `rm -rf ~/.config/opencode/blender-mcp`
3. Optional: remove the global `/blender` command and skill if you no longer want them:
   - Windows: `Remove-Item "$HOME\.config\opencode\commands\blender.md" -ErrorAction SilentlyContinue` and `Remove-Item -Recurse -Force "$HOME\.config\opencode\skills\blender" -ErrorAction SilentlyContinue`
   - macOS/Linux: `rm -f ~/.config/opencode/commands/blender.md && rm -rf ~/.config/opencode/skills/blender`
4. Optionally run `/reload` in OpenCode and disable or uninstall the MCP add-on inside Blender.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `Cannot reach the Blender MCP bridge at localhost:9876` | Blender is closed, the MCP add-on is disabled, the bridge server is stopped, Online Access is blocked, or a custom port is configured. Open Blender, enable the add-on, allow Online Access, click **Start MCP Bridge Server** (or enable **Auto Start**), and rerun `verify.py`. |
| `No OpenCode V2+ CLI found` | Update OpenCode, put a V2+ `opencode` on `PATH`, or pass `--opencode <path>` / set `OPENCODE_BIN`. On Windows, OpenCode Desktop usually bundles `opencode-cli.exe` under `%LOCALAPPDATA%\Programs\@opencode-aidesktop\`. |
| `OpenCode does not report 'blender' as connected` | Run `opencode mcp list` and inspect the state. Rerun `python scripts\install.py --reinstall` to repair the environment. Make sure the CLI you inspect is V2+ (`opencode --version`); an old V1 binary on `PATH` uses the old config and command set. |
| `Git was not found on PATH` | Install Git, reopen the terminal, and rerun the installer. |
| `Python 3.10 or newer is required` | Install a current Python release, reopen the terminal, and use `python` or `py -3`. |
| `pip install failed` or Git clone errors | Check network, proxy, VPN, or firewall access to `projects.blender.org` and PyPI, then rerun. `--reinstall` retries from a clean install. |
| `blender` stays `pending` in `opencode mcp list` | Run the installer again and inspect its step 5 output. Confirm the configured command path exists and `"<venv-python>" -c "import blmcp"` succeeds. |
| `Version mismatch: OpenCode uses official blender-mcp X, but the Blender MCP add-on is Y` | The add-on and server must come from the same official Blender Lab release. Update the older side to match the newer one (or advance the repo pin and server together after updating the add-on), then rerun `install.py` and `verify.py`. Follow the [update prompt](#one-prompt-update-for-you-or-an-ai-agent). |
| `Blender ... is older than the MCP add-on ... minimum` | Update Blender to the latest stable version that meets the add-on manifest's `blender_version_min`, or install an older matched add-on/server pair. Then restart Blender, enable the MCP bridge, and rerun `verify.py`. |
| `check_versions.py` reports `UPDATE AVAILABLE` or a newer official tag | Do not mix releases. Use the [update prompt](#one-prompt-update-for-you-or-an-ai-agent) or manual steps: update Blender if needed, update the official add-on in Blender, bump `BLENDER_MCP_VERSION` to the matching `vX.Y.Z` tag, then run `install.py`, `verify.py`, and `check_versions.py`. |
| `check_versions.py` says the latest release could not be queried | Offline, proxy, or firewall issue reaching `projects.blender.org`. Fix network access and rerun, or use `python scripts\check_versions.py --offline` for local compatibility only. |
| OpenCode session does not show Blender tools | Run `/reload` or open `/mcps` and confirm `blender` is connected. Start a new prompt after the server appears. |
| `/blender` does not appear in the slash-command list | Run `/reload`, or rerun `python scripts\install.py` to restore `~/.config/opencode/commands/blender.md` and `~/.config/opencode/skills/blender/SKILL.md`. Verify with `python scripts\verify.py`; step 2 checks both files. |
| `/blender` runs but the agent does not use Blender MCP | Confirm `blender` is connected in `/mcps`, then retry. The command explicitly forbids substituting shell or headless Blender; if the server is unavailable it should stop and report that instead of faking a result. |
| Tool calls fail with a Python traceback from Blender | The MCP connection works, but generated `bpy` code raised an error (often wrong mode, context, or missing active object). Share the traceback with the agent; it can inspect the scene or use `get_python_api_docs` to correct the code. Do not reinstall for script-level errors. |
| Two Blender windows | Only one process can bind port `9876`. Keep one Blender window running the bridge, or configure different host/port values for each setup. |

Manual registration command if you need to debug the OpenCode step:

```powershell
# Windows
opencode mcp add blender --global -- "$HOME\.config\opencode\blender-mcp\.venv\Scripts\python.exe" -m blmcp
```

```bash
# macOS/Linux
opencode mcp add blender --global -- "$HOME/.config/opencode/blender-mcp/.venv/bin/python" -m blmcp
```

## Repository layout

```text
BlenderOpenCodeMCP/
├── .opencode/
│   ├── commands/
│   │   └── blender.md     # /blender slash command with quality-gate enforcement (copied globally)
│   └── skills/
│       └── blender/
│           ├── SKILL.md         # Auto-invoked modeling skill: learning loop, open-source gate, live debug, quality gate, Full HD cap
│           └── learning-log.json # Persistent harness memory: checks, lessons, curated sources, studies, runs
├── AGENTS.md              # Install, update, reference-learning, and verification runbooks for AI agents and OpenCode
├── README.md              # This guide
├── .gitignore
└── scripts/
    ├── _common.py         # Pinned version, compatibility info, OpenCode detection, shared helpers
    ├── check_versions.py  # Reports local versions, compatibility, and latest official MCP tag
    ├── install.py         # Installs server, /blender command, skill, and seeds learning log; registers globally
    └── verify.py          # Five-step live verification incl. version match, learning-log check, and Blender modeling test
```

## Security

The official Blender Lab MCP server executes LLM-generated Python code inside your running Blender session. It can inspect and modify scene data and, through Blender's Python environment, can access files or network resources available to your user account.

- Save or back up important `.blend` files before letting an agent make broad or destructive changes.
- Use trusted prompts and models. Treat text, scripts, web pages, and files the agent reads as untrusted input that should not redirect it to delete data or exfiltrate information.
- This repository's `verify.py` only creates and removes a temporary test mesh and does not save your file. It is intended for validation, not as a security sandbox.
- Use a virtual machine or restricted account if you need to run untrusted code against the server.

The Blender add-on and official `blender-mcp` server are published by Blender Lab under GPL-3.0-or-later. This repository only provides installation, documentation, and verification scripts for those official components.
