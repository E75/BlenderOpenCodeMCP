# Agent Runbook: Install and Verify Blender MCP for OpenCode

## When to use this runbook

Use this runbook when the user asks any variant of:

- "Go to this repo and install Blender MCP for OpenCode."
- "Connect Blender to OpenCode" or "set up the official Blender MCP add-on with OpenCode."
- "Repair", "update", or "verify" the Blender MCP connection for OpenCode.
- Run the autorun prompt from `README.md`.

This is an installation, registration, and verification task. Use the scripts in this repository. Do not rebuild or replace the official Blender Lab server.

## Required outcome

1. Official Blender Lab `blender-mcp` `1.0.3` is installed in the isolated environment at `~/.config/opencode/blender-mcp/.venv`.
2. OpenCode V2+ knows a global local MCP server named `blender` and reports it as `connected`.
3. The global `/blender` command (`~/.config/opencode/commands/blender.md`) and `blender` skill (`~/.config/opencode/skills/blender/SKILL.md`) are installed, so users can run `/blender create a 3d detailed car model for me` from any OpenCode project.
4. `scripts/verify.py` passes all five checks against the user's already-running interactive Blender instance.
5. The user receives a concise report with the actual verification result and how to start using Blender from OpenCode via `/blender` or normal language.

## Hard rules

1. **Official server only.** Install from `https://projects.blender.org/lab/blender_mcp` at the pinned tag `v1.0.3` through `scripts/install.py`. Never run `pip install blender-mcp` from PyPI and never install `mcp-for-blender`; those are a renamed community project, not the official Blender Lab server that matches the official add-on's socket protocol.
2. **Do not damage the user's Blender work.** Do not modify or delete existing objects, collections, materials, scene settings, or save the `.blend` file unless the user explicitly requested a scene change. The only scene change allowed during installation verification is the temporary mesh inside `scripts/verify.py`, which creates and removes itself in one `execute_blender_code` call.
3. **Test against live interactive Blender.** Run verification against the running Blender instance listening on `localhost:9876`. Do not launch headless/background Blender as a substitute for the user's session. Do not claim success from a TCP check or `opencode mcp list` alone; checks 4 and 5 must pass.
4. **Use an OpenCode V2+ CLI.** Let `install.py` auto-detect the CLI; on Windows it checks the CLI bundled with OpenCode Desktop when `PATH` only has an old V1 binary. If no V2+ CLI is found, pass `--opencode <path>` or set `OPENCODE_BIN`. Do not hand-edit the global OpenCode config unless the CLI approach fails and the user approves; the CLI preserves unrelated settings.
5. **Stay in scope.** Do not commit, push, delete repositories, edit unrelated config, print secrets from config files, or install global Python packages. Work from the repository root and change only what is needed for Blender MCP.
6. **Never fake success.** If a prerequisite needs the user (for example, Blender is closed or the add-on bridge is stopped), ask the user to start it and wait. Report failures honestly with the actual error.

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

- Confirm `scripts/install.py`, `scripts/verify.py`, and `AGENTS.md` exist.
- Python must be 3.10 or newer. Do not continue with an older interpreter; ask the user to install Python 3.10+.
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

- Creates or reuses `~/.config/opencode/blender-mcp/.venv`.
- Installs official `blender-mcp` `1.0.3` from the pinned Git tag if needed.
- Registers `blender` globally with `opencode mcp add blender --global -- <venv-python> -m blmcp`.
- Copies `.opencode/commands/blender.md` to `~/.config/opencode/commands/blender.md` and `.opencode/skills/blender/SKILL.md` to `~/.config/opencode/skills/blender/SKILL.md`, making `/blender` and the modeling skill available globally.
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
[3/5] MCP handshake and tool catalog ... PASS (...)
[4/5] Non-destructive modeling test in Blender ... PASS (...)
[5/5] Scene unchanged after test ... PASS (...)
RESULT: PASS - ...
```

Checks 4 and 5 call `execute_blender_code` through the real MCP server. The test creates a temporary 4-vertex, 1-face mesh named `__opencode_mcp_self_test__`, verifies it inside Blender, removes it with its mesh data-block, and compares scene counts and object-name hash before and after. It does not save the file or touch existing objects.

If verification fails:

- Read the `RESULT: FAIL - ...` line.
- For a missing bridge or a stopped add-on: ask the user to start it in Blender, wait, then rerun.
- For OpenCode registry or connection failures: rerun `install.py` (use `--reinstall` to repair the environment), then rerun `verify.py`.
- For MCP handshake failures: run `"<venv-python>" -c "import blmcp"` and inspect the installer output. Do not mark the task complete with a failing check.
- For script-level Blender tracebacks during generated modeling code, fix the code; do not reinstall the MCP server unless the tool itself cannot be called.

### Step 5: Report to the user

Keep the final message short and factual. Include:

- Official Blender Lab server version installed and that the environment is isolated under `~/.config/opencode/blender-mcp`.
- That OpenCode lists `blender` as `connected` globally for both CLI and Desktop, and that the global `/blender` command and Blender skill are installed.
- Actual verification result: `RESULT: PASS`, Blender version reported by the test if shown, and that the temporary test mesh was removed with no scene changes.
- How to use it: open OpenCode, run `/mcps` or `/reload` if the tools or command are not visible yet, then invoke:
  ```text
  /blender create a 3d detailed car model for me
  ```
  Normal-language Blender requests also work because the `blender` skill is advertised automatically. Example: "Inspect my scene, then add a low-poly wooden table in a new collection without changing existing objects and render a thumbnail."

Never claim completion when any of the five checks failed.

## Optional: handling modeling requests after installation

When the user asks for 3D modeling after the server is connected, they can use the slash command directly, for example:

```text
/blender create a 3d detailed car model for me
```

- `/blender` is a global command that loads the `blender` skill and forwards the rest of the line to the `blender` MCP server. With no text, it inspects the scene read-only and asks what to build. Normal-language requests also trigger the auto-advertised `blender` skill.
- Load/read `.opencode/skills/blender/SKILL.md` when working on this repository or when the user asks how the skill behaves. It defines the inspect → plan → blockout → measure → detail/materials → render/check → report workflow.
- Use the `blender` MCP namespace and its tools. `execute_blender_code` runs `bpy` code in the live scene; read-only tools such as `get_objects_summary`, `get_object_detail_summary`, and documentation/screenshot tools are preferable when they answer the question.
- Follow the official server's tool instructions: inspect the scene first, never assume context or mode, set active object and selection explicitly, update the depsgraph before reading evaluated data, and prefer non-destructive modifiers.
- Preserve existing names and objects unless the user asks to change or delete them. Confirm destructive actions first.
- Build in stages: blockout, measure bounding boxes and gaps, render/check with a thumbnail or screenshot, then add detail and materials. Do not save the `.blend` file unless the user asks.
