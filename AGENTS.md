# Agent Runbook: Install, Update, and Verify Blender MCP for OpenCode

## When to use this runbook

Use the [install procedure](#procedure) when the user asks any variant of:

- "Go to this repo and install Blender MCP for OpenCode."
- "Connect Blender to OpenCode" or "set up the official Blender MCP add-on with OpenCode."
- "Repair" or "verify" the Blender MCP connection for OpenCode.
- Run the install prompt from `README.md`.

Use the [update runbook](#update-runbook-latest-mutually-compatible-versions) when the user asks to update Blender, the MCP add-on, Python, OpenCode, or the repository pin to the latest compatible versions. For those requests, do not blindly reinstall first: collect the version matrix, then update matched pieces together.

This is an installation, version-management, registration, and verification task. Use the scripts in this repository. Do not rebuild or replace the official Blender Lab server.

## Required outcome

1. Official Blender Lab `blender-mcp` at the repository pin (currently `1.0.3`) is installed in the isolated environment at `~/.config/opencode/blender-mcp/.venv`.
2. OpenCode V2+ knows a global local MCP server named `blender` and reports it as `connected`.
3. The global `/blender` command (`~/.config/opencode/commands/blender.md`), `blender` skill (`~/.config/opencode/skills/blender/SKILL.md`), and persistent learning log (`~/.config/opencode/skills/blender/learning-log.json`) are installed, so users can run `/blender create a 3d detailed car model for me` from any OpenCode project with the open-source reference and harness-learning workflow active.
4. Versions are compatible: the official Blender Lab MCP add-on and `blender-mcp` server come from the same official release, Blender is at least the add-on manifest's `blender_version_min`, Python satisfies `>=3.10`, and OpenCode is V2+.
5. `scripts/verify.py` passes all five checks against the user's already-running interactive Blender instance.
6. The user receives a concise report with the actual version matrix, verification result, and how to start using Blender from OpenCode via `/blender` or normal language.

## Hard rules

1. **Official server only.** Install from `https://projects.blender.org/lab/blender_mcp` at the pinned official release tag through `scripts/install.py`. Never run `pip install blender-mcp` from PyPI and never install `mcp-for-blender`; those are a renamed community project, not the official Blender Lab server that matches the official add-on's socket protocol.
2. **Keep versions mutually compatible.** Never pair a newer server with an older add-on or the reverse. The add-on and server must match the same official release; Blender must meet the add-on manifest's `blender_version_min`; Python must be `>=3.10`; OpenCode must be V2+. If the add-on is newer than the repository pin, update the pin and server together only after confirming the official tag exists. If the add-on or Blender is older, update the older side instead of bypassing checks.
3. **Do not damage the user's Blender work.** Do not modify or delete existing objects, collections, materials, scene settings, or save the `.blend` file unless the user explicitly requested a scene change. The only scene change allowed during installation verification is the temporary mesh inside `scripts/verify.py`, which creates and removes itself in one `execute_blender_code` call.
4. **Test against live interactive Blender.** Run verification against the running Blender instance listening on `localhost:9876`. Do not launch headless/background Blender as a substitute for the user's session. Do not claim success from a TCP check or `opencode mcp list` alone; checks 3, 4, and 5 must pass.
5. **Use an OpenCode V2+ CLI.** Let `install.py` auto-detect the CLI; on Windows it checks the CLI bundled with OpenCode Desktop when `PATH` only has an old V1 binary. If no V2+ CLI is found, pass `--opencode <path>` or set `OPENCODE_BIN`. Do not hand-edit the global OpenCode config unless the CLI approach fails and the user approves; the CLI preserves unrelated settings.
6. **Stay in scope.** Do not commit, push, delete repositories, edit unrelated config, print secrets from config files, or install global Python packages. Work from the repository root and change only what is needed for Blender MCP. Follow the user's Git instructions before any commit or push.
7. **Never fake success.** If a prerequisite needs the user (for example, Blender is closed, the add-on bridge is stopped, or an extension/Python/OpenCode update must be done by the user), ask the user to do it and wait. Report failures honestly with the actual error. Never claim a model is complete without the quality gate and validation required by the `blender` skill.

## Procedure

### Step 1: Check prerequisites

Run from the repository root. Use `python` on Windows and `python3` on macOS/Linux, or the working Python 3.10+ interpreter on the machine.

```powershell
# Windows PowerShell
Get-ChildItem
python --version
git --version
opencode --version
```

```bash
# macOS/Linux
ls
python3 --version
git --version
opencode --version
```

- Confirm `scripts/install.py`, `scripts/verify.py`, `scripts/check_versions.py`, and `AGENTS.md` exist.
- Python must be 3.10 or newer. Do not continue with an older interpreter; ask the user to install the latest stable Python 3.10+.
- Git must be available on `PATH`.
- `opencode --version` may show an old V1 binary even when OpenCode Desktop V2 is installed. Continue: the installer automatically prefers a V2+ CLI and falls back to the Windows OpenCode Desktop CLI at `%LOCALAPPDATA%\Programs\@opencode-aidesktop\opencode-cli.exe`.
- If there is no OpenCode installation, stop and ask the user to install OpenCode CLI or Desktop first.

### Step 2: Install and register the server

```powershell
# Windows PowerShell
python scripts\install.py
```

```bash
# macOS/Linux
python3 scripts/install.py
```

If the installer reports `No OpenCode V2+ CLI found`, rerun with an explicit V2+ executable:

```powershell
python scripts\install.py --opencode "C:\path\to\opencode-cli.exe"
```

What a successful run does:

- Creates or reuses `~/.config/opencode/blender-mcp/.venv` using the repository's pinned virtual environment. If an existing environment cannot run or uses an unsupported Python, the installer recreates it.
- Installs official `blender-mcp` from the pinned Git tag if needed.
- Registers `blender` globally with `opencode mcp add blender --global -- <venv-python> -m blmcp`.
- Copies `.opencode/commands/blender.md` to `~/.config/opencode/commands/blender.md` and `.opencode/skills/blender/SKILL.md` to `~/.config/opencode/skills/blender/SKILL.md`, making `/blender` and the modeling skill (learning-log loop, open-source reference gate, live debugging, mandatory quality gate, Full HD screenshot limit) available globally.
- Seeds `.opencode/skills/blender/learning-log.json` to `~/.config/opencode/skills/blender/learning-log.json` **only if missing**; an existing learning log is kept untouched so accumulated lessons survive updates.
- Exits with code `0` and prints `Installation complete.` after `opencode mcp list` reports `blender` as connected.

The script is idempotent. Re-running it with the same version skips the download. Use `--reinstall` only to repair a broken environment.

If installation fails, show the relevant error line to the user and consult the Troubleshooting table in `README.md`. Do not install a different package as a workaround.

### Step 3: Make sure the Blender side is running

The user needs interactive Blender open with the official Blender Lab **MCP** add-on enabled. Inside Blender's add-on preferences:

- **Host:** `localhost`
- **Port:** `9876`
- **Auto Start:** enabled, or the user has clicked **Start MCP Bridge Server**
- Online Access is allowed for Blender, and the preferences show that the server is running.

`scripts/verify.py` checks the TCP endpoint itself. If it fails with `Cannot reach the Blender MCP bridge at localhost:9876`:

1. Ask the user to open Blender, enable the **MCP** add-on, allow Online Access, and click **Start MCP Bridge Server** (or enable **Auto Start**).
2. If the user configured a different host or port, use the matching environment variables for verification (`BLENDER_MCP_HOST`, `BLENDER_MCP_PORT`) and explain that the OpenCode `blender` server entry also needs those variables.
3. Wait for the user to confirm Blender is running, then rerun verification. Do not start Blender in background/headless mode as a replacement.

### Step 4: Run the live verification test

```powershell
# Windows PowerShell
python scripts\verify.py
```

```bash
# macOS/Linux
python3 scripts/verify.py
```

The script switches itself to the installed virtual environment's Python and must print five `PASS` lines followed by `RESULT: PASS`:

```text
[1/5] Blender MCP bridge reachable ... PASS (...)
[2/5] OpenCode connected, /blender command, and skill installed ... PASS (...)
[3/5] MCP handshake, tool catalog, and version compatibility ... PASS (...)
[4/5] Non-destructive modeling test in Blender ... PASS (...)
[5/5] Scene unchanged after test ... PASS (...)
RESULT: PASS - ...
```

Check 2 also requires `~/.config/opencode/skills/blender/learning-log.json` to exist, parse as valid JSON, contain keys `schema_version`, `harness`, `quality_checks`, `lessons`, `reference_sources`, `reference_studies`, and `runs`, and ensure every `reference_sources` entry has explicit non-empty `url`, `license_url`, and `allowed_use`. If it is missing, rerun `install.py`; if it is corrupt, repair it or remove only that log and rerun `install.py` to reseed the template.

Check 3 reads the live official add-on manifest and fails if the add-on version differs from the pinned server version or if the running Blender version is below the add-on's `blender_version_min`.

Checks 4 and 5 call `execute_blender_code` through the real MCP server. The test creates a temporary 4-vertex, 1-face mesh named `__opencode_mcp_self_test__`, verifies it inside Blender, removes it with its mesh data-block, and compares scene counts and object-name hash before and after. It does not save the file or touch existing objects.

If verification fails:

- Read the `RESULT: FAIL - ...` line.
- For a missing bridge or a stopped add-on: ask the user to start it in Blender, wait, then rerun.
- For an add-on/server version mismatch: use the update runbook below to bring the add-on, pin, and server to the same official release; do not bypass the check.
- For `Blender ... is older than the MCP add-on ... minimum`: ask the user to update Blender to the latest stable release first, then update/reinstall the add-on if needed and rerun.
- For OpenCode registry or connection failures: rerun `install.py` (use `--reinstall` to repair the environment), then rerun `verify.py`.
- For MCP handshake failures: run `"<venv-python>" -c "import blmcp"` and inspect the installer output. Do not mark the task complete with a failing check.
- For script-level Blender tracebacks during generated modeling code, fix the code; do not reinstall the MCP server unless the tool itself cannot be called.

### Step 5: Report to the user

Keep the final message short and factual. Include:

- Official Blender Lab server version installed and that the environment is isolated under `~/.config/opencode/blender-mcp`.
- That OpenCode lists `blender` as `connected` globally for both CLI and Desktop, and that the global `/blender` command and Blender skill are installed.
- Version compatibility confirmed by verification and/or `check_versions.py`: server/add-on version, Blender version versus add-on minimum, Python requirement, OpenCode version.
- Actual verification result: `RESULT: PASS`, Blender version reported by the test if shown, and that the temporary test mesh was removed with no scene changes.
- How to use it: open OpenCode, run `/mcps` or `/reload` if the tools or command are not visible yet, then invoke:
  ```text
  /blender create a 3d detailed car model for me
  ```
  Normal-language Blender requests also work because the `blender` skill is advertised automatically. Models are live-debugged and visually validated with bounded (Full HD or smaller) images before they are reported complete.

Never claim completion when any of the five checks failed.

## Update runbook: latest mutually compatible versions

Use this section when the user asks to update everything to the latest versions or when a version mismatch is found. The repository pin is the source of truth for the server version, and the installed Blender add-on must match it.

### Step U1: Collect the version matrix

Run from the repository root with the user's Blender open and its MCP bridge running:

```powershell
# Windows PowerShell
python scripts\check_versions.py
```

```bash
# macOS/Linux
python3 scripts\check_versions.py
```

The script reports the repository pin, system and venv Python versions, installed server version, selected OpenCode CLI, live Blender version, official add-on version and manifest minimum, compatibility results, and the newest official `vX.Y.Z` release tag from `projects.blender.org/lab/blender_mcp`. Exit code `1` means at least one compatibility check failed. If Blender is not reachable, ask the user to open it and start the MCP bridge, then rerun.

### Step U2: Decide what must be updated

- **Add-on older than repository pin or latest official tag:** ask the user to update the official **MCP** add-on inside Blender (**Preferences > Get Extensions**, refresh the Blender Lab repository at `https://lab.blender.org/`, update **MCP**). Do not downgrade the repository pin to keep an older add-on unless the user explicitly chooses to stay on that release.
- **Repository pin older than the installed add-on and an official release tag exists for it:** update `BLENDER_MCP_VERSION` in `scripts/_common.py` to that exact `X.Y.Z` version so the tag becomes `vX.Y.Z`. Confirm the tag exists with `git ls-remote --tags https://projects.blender.org/lab/blender_mcp.git`. Never point the pin at a community package, a branch, or an unofficial package.
- **Blender older than the add-on minimum:** ask the user to update Blender to the latest stable release that supports the add-on. Do not tell them to ignore the minimum or install an add-on that requires a newer Blender than they run.
- **Python too old:** Python `3.10` or newer is required by the official server; tell the user to install the latest stable Python, reopen the terminal, and rerun the installer. The installer recreates an existing virtual environment automatically if its Python is unsupported or broken.
- **OpenCode missing or older than V2:** ask the user to update OpenCode CLI/Desktop, or point the scripts at the V2+ CLI with `--opencode <path>` / `OPENCODE_BIN`.
- **Everything matches the latest official tag:** no changes are needed; report that the setup is already current and compatible.

### Step U3: Apply compatible updates together

1. Update any user-managed prerequisites first (Blender, official add-on in Blender's extension UI, Python, OpenCode). Wait for the user to confirm completion where their action is required.
2. If advancing the repository pin, edit only `BLENDER_MCP_VERSION` in `scripts/_common.py`; the Git tag and package spec are derived from it.
3. Reinstall the server and refresh global integration files:
   ```powershell
   python scripts\install.py
   ```
   Use `--reinstall` only if the environment needs a clean repair.
4. Rerun live verification and the version check:
   ```powershell
   python scripts\verify.py
   python scripts\check_versions.py
   ```
   All five verification checks must pass, the add-on/server match line must be `[OK]`, the Blender compatibility line must be `[OK]`, and the latest-release line must show the expected current official tag.

### Step U4: Report the update

Report the before/after versions the user cares about (Blender, add-on, server/pin, Python, OpenCode), whether a newer official tag was installed, the final `RESULT: COMPATIBLE` output, and the `RESULT: PASS` verification summary. If a user-managed update is still pending, say so clearly and do not claim the setup is updated or compatible until the checks pass.

## Optional: handling modeling requests after installation

When the user asks for 3D modeling after the server is connected, they can use the slash command directly, for example:

```text
/blender create a 3d detailed car model for me
```

- `/blender` is a global command that loads the `blender` skill and forwards the rest of the line to the `blender` MCP server. With no text, it inspects the scene read-only and asks what to build. Normal-language requests also trigger the auto-advertised `blender` skill.
- Load/read `.opencode/skills/blender/SKILL.md` when working on this repository or when the user asks how the skill behaves. It defines the inspect -> plan -> blockout -> live debug/measure -> detail/materials -> visual validation -> report workflow plus the learning-log loop, open-source reference gate, mandatory quality gate, and screenshot limits.
- **Harness memory and reference-first behavior:** read `~/.config/opencode/skills/blender/learning-log.json` before work and apply its active `quality_checks` and relevant `lessons`. For every non-trivial object/edit, automatically consult `reference_sources` before blockout and study the best matching licensed reference or its public structure/spec/catalog metadata; record what was learned in `reference_studies` and apply it to the plan. Do not ask permission just to read public metadata; skip only for trivial primitives or no matching source, with a brief note.
  - **General-purpose:** `ToxSam/open-source-3D-assets` — JSON registry of 991+ GLB models for props, characters, and environments; registry license is reported as `other`, root `LICENSE` covers JSON metadata under `data/`, and CC0 must be verified per asset in `data/projects.json` and `data/assets/*.json`.
  - **PBR, cars, rigs, animation:** `KhronosGroup/glTF-Sample-Assets` — per-model licenses in root `REUSE.toml`: `ToyCar` and `ClearCoatCarPaint` are CC0-1.0, `CarConcept` is CC-BY-4.0 with Khronos/DGG trademark terms; use `ClearCoatCarPaint` for automotive paint/clearcoat PBR study and check each model's `REUSE.toml` annotation plus folder metadata.
  - **Cars:** user-approved CC0 `kayquer/rally-cars-low-poly-3d-models` — 89 fictional low-poly rally/street cars, 7 classes, 9 body types in meters/Y-up/+Z-front, GLB plus specs and `catalog.json`; hierarchy includes `Body`, hinge-pivoted `Door_L/R/RL/RR`/`Hood`/`Tailgate`, lights, `Interior`, independent `Wheel_FL/FR/RL/RR`, and `Shadow`; 2,844-4,506 triangles, 256x256 body and 128x64 wheel textures.
  - **Modular kits:** Kenney's official packs at `kenney.nl/assets` are CC0 1.0 (not hosted on GitHub itself); the `KenneyNL` GitHub starter kits have MIT code with CC0 models/sounds per README.
  - **Other domain sources:** Babylon.js Assets (CC-BY-4.0 unless noted), Microsoft Rocketbox rigged avatars (MIT), Godot demo projects (MIT, full scenes), Polyfork catalog (CC-BY mesh files/free-model terms), NASA 3D Resources (public-domain-like with NASA guidelines).
  - **Read-only comparison only:** `elithril/blender-kiln` (MIT) is a Claude Code plugin for Blender. Read its public README/docs to compare sourcing, cleanup, texturing, optimization, validation, and export techniques with our harness. Do **not** install it, add it as a dependency, run its installer, or copy its code into the setup.
- **Open-source-only gate:** only download, import, edit, or redistribute external models with explicit per-asset open-source terms (CC0/public domain, CC-BY, CC-BY-SA, or equivalent allowing reuse, modification, and redistribution including commercial use). For every source read `url`, `license_url`, and `allowed_use` in `reference_sources`; if the terms do not explicitly allow the intended use, do not use the asset. Verify the asset folder's license/metadata/terms even when the root repo is permissive; record URL, license URL, allowed use, author, attribution, and evidence in `reference_studies`. Reject paid, login-gated, unclear, personal-use, non-commercial, no-derivatives, trademark-restricted, or access-blocked listings; never bypass logins/paywalls/403. The Free3D "Car Base FR Layout Variant 3" listing is recorded with `license_url: null` and `allowed_use: NOT ALLOWED` for being paid ($2), login-gated, HTTP 403, with no explicit open-source license; build original geometry from generic requirements instead.
- **Close the learning loop:** after each modeling run or reference excursion, append compact entries to `runs`/`reference_studies`, add any reusable `lessons` or missing active `quality_checks`, increment `harness.iteration`, and keep the JSON valid. Apply new checks on future runs and promote broadly reusable lessons into `.opencode/skills/blender/SKILL.md` and the template `.opencode/skills/blender/learning-log.json`; never overwrite an existing user's accumulated learning log during installation.
- **Improve on every reference; never copy its defects:** when studying a model or legacy `.blend` (see the logged Jay-Artist Golf Mk4 CC-BY 4.0 study), record what works (part taxonomy, layered glass/lamp optics, wheel assembly separation, modifier strategy) and what must be fixed (rootless flat hierarchy, merged left/right parts, non-pivot origins, inconsistent/generic names, wrong scale, clay-only materials, missing/unpacked textures, excessive triangle counts, missing collision proxies, old-format warnings). Carry the good patterns forward into modern Blender 5.x geometry, materials, pivots, and validation. Inspect legacy files read-only in an isolated process; never import them directly into the live scene or save over the original; verify source/license/attribution before use.
- Use the `blender` MCP namespace and its tools. `execute_blender_code` runs `bpy` code in the live scene; read-only tools such as `get_objects_summary`, `get_object_detail_summary`, and documentation/screenshot tools are preferable when they answer the question.
- Follow the official server's tool instructions: inspect the scene first, never assume context or mode, set active object and selection explicitly, update the depsgraph before reading evaluated data, and prefer non-destructive modifiers.
- Preserve existing names and objects unless the user asks to change or delete them. Confirm destructive actions first.
- **Modular parts are required:** keep every functional, moving, light-emitting, damageable, or collision-relevant part as a separate named mesh with its own data/material(s), origin at the real hinge/axle/mount/button center, and parent under a model root (`Car_Root`, `Asset_Root`). Do not join them into the main body. For vehicles separate `Body`/chassis, each door (`Door_FL/FR/RL/RR` at hinge), hood/trunk/tailgate, each window/glass panel, every lamp (head/tail/indicator lenses with switchable emissive material and optional light-source child), each wheel (`Wheel_FL/FR/RL/RR` at axle, spin/steer), front/rear bumpers, left/right mirrors at mount, grille, plates, wipers, exhaust, spoiler/trim, and visible/interactive interior/seats/steering wheel/dashboard as applicable; keep entry/exit openings clear. For other objects separate cabinet doors/drawers/handles, lids/caps/valves, glass panes, wheels/casters, lamp shades/bulbs/lenses, buttons/switches/screens, levers/arms, cushions, shelves, and removable panels. Optionally add simple hidden low-poly `COL_*` collision proxies parented to root/part; do not use one giant concave hull or replace visuals. Validate separate object data, role-based names, pivots, parents, materials/emission/glass, openings/clearance, test representative pivots then reset them, and report modular results. Default to modular parts; a single merged mesh is only for a strictly static prop without interactive/light/damage/collision-separation needs when requirements or the user make that clear. Full rules: `.opencode/skills/blender/SKILL.md`.
- **Live debugging is mandatory.** After every stage, query the actual Blender state through MCP (evaluated dimensions and bounding boxes, gaps/overlaps, modifier results, mesh health, materials, leftover helpers). If code raises, read the traceback, fix it, and recheck. Do not assume a script succeeded just because no exception appeared.
- **Mandatory quality gate before reporting completion.** Validate structure and naming, measured dimensions and geometry, materials/appearance, visual quality from useful views, and final cleanup/context restore. If a check fails, fix the issue and rerun the checks and validation image; never call an unvalidated model finished.
- **Screenshot budget — Full HD maximum, never 4K.** Every validation screenshot or render created or opened must be at most `1920x1080` landscape or `1080x1920` portrait (longest side <= 1920 px, total <= 2,073,600 pixels). Never request, capture, open, or keep 4K/UHD or larger images (`3840x2160`, `2560x1440`, `4096` px wide, 5K, 8K, etc.). Prefer `960x540` or `1280x720` for iteration and use `1920x1080` only for a final check when needed.
- **Safe validation tools:** `render_thumbnail_to_path` is fixed at 320 px longest side and is the cheapest repeated check. For `get_screenshot_of_window_as_image` / `get_screenshot_of_area_as_image`, always pass an explicit `size_limit_in_bytes` of at most `600000` (prefer `350000`-`450000` during iteration), never `0`/default, and prefer a single area such as `VIEW_3D`. Because byte limits do not guarantee pixel dimensions, do not use native window screenshots when the display/window can exceed `1920x1080` (QHD, 4K, ultrawide, HiDPI); use a bounded temporary render at `1280x720` or at most `1920x1080` via `execute_blender_code`, restore render settings and file path in `try`/`finally`, inspect the temporary PNG, and delete it when done. If an image exceeds the cap, do not open it: regenerate within the cap and delete the oversized file.
- Do not save the `.blend` file unless the user asks.
