# Blender MCP for OpenCode

One-command installer, AI runbook, and live verification test for connecting the **official Blender Lab MCP add-on** to **OpenCode CLI and OpenCode Desktop**. It also installs a global **`/blender` command** and an auto-invoked **Blender modeling skill** so you can start modeling immediately.

- Official Blender MCP documentation: <https://www.blender.org/lab/mcp-server/>
- Official MCP server source: <https://projects.blender.org/lab/blender_mcp> (pinned to tag `v1.0.3`)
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

Give OpenCode this prompt, replacing the repository reference with this folder or your clone URL:

```text
Go to this repository and install Blender MCP for OpenCode. Follow AGENTS.md exactly,
register the MCP server globally, then run the non-destructive verification test in my
running Blender instance and report the result.
```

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
| Blender | Blender 5.1 or newer. Tested with 5.3.1. |
| Blender MCP add-on | Official **MCP** add-on by Blender Lab, installed and enabled. See [Set up the Blender add-on](#set-up-the-blender-add-on). |
| Python | Python 3.10 or newer on `PATH` (used to create the isolated server environment). |
| Git | Required by `pip` to fetch the pinned official server tag. |
| OpenCode | OpenCode V2 or newer, either the CLI or Desktop app. The installer finds `opencode` on `PATH` and, on Windows, the CLI bundled with OpenCode Desktop. |
| Network | Access to `projects.blender.org` and PyPI during installation. |
| Running Blender | Needed for `verify.py`, not for `install.py`. |

An OpenCode V1 CLI is ignored because it does not support the V2 MCP registration command used here. If you have both an old `opencode` on `PATH` and a V2 desktop app, the installer automatically selects the V2 executable. You can also force one:

```powershell
python scripts\install.py --opencode "C:\path\to\opencode-cli.exe"
# or set the OPENCODE_BIN environment variable
```

## Set up the Blender add-on

The installer does not install Blender extensions. Do this once inside Blender on every machine:

1. Open Blender and enable **Online Access** when prompted (required by the official add-on to start its local bridge).
2. Open **Preferences > Get Extensions**. Add the Blender Lab repository if needed: <https://lab.blender.org/>.
3. Find the **MCP** add-on (maintainer: Blender Lab) and install it if it is not installed yet. Enable it.
4. Open the add-on preferences and check:
   - **Host:** `localhost`
   - **Port:** `9876`
   - **Auto Start:** enabled (recommended), or click **Start MCP Bridge Server** manually.
5. Confirm the preferences show **Server is running**. Keep Blender open while using OpenCode.

Only one process can listen on port `9876`. If you use a different host or port, see [Custom host or port](#custom-host-or-port).

## Manual installation

```powershell
git clone <repository-url> BlenderOpenCodeMCP
Set-Location BlenderOpenCodeMCP
python scripts\install.py
python scripts\verify.py
```

macOS/Linux:

```bash
git clone <repository-url> BlenderOpenCodeMCP
cd BlenderOpenCodeMCP
python3 scripts/install.py
python3 scripts/verify.py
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
| `.opencode/skills/blender/SKILL.md` | `~/.config/opencode/skills/blender/SKILL.md` | Gives agents the Blender MCP modeling workflow and safety rules; advertised automatically for Blender tasks. |

## Verification test

```powershell
python scripts\verify.py
```

`verify.py` automatically runs itself with the installed virtual environment's Python and performs five end-to-end checks:

1. **Bridge reachable** — opens a TCP connection to `localhost:9876`.
2. **OpenCode registry and `/blender` integration** — runs `opencode mcp list` and requires `blender` to be `connected`, then checks that the global `/blender` command and `blender` skill files are installed.
3. **MCP handshake and tool catalog** — launches the official server directly over MCP stdio, initializes the session, and verifies expected tools such as `execute_blender_code`, `get_objects_summary`, `get_screenshot_of_window_as_image`, and `get_python_api_docs` are present.
4. **Non-destructive modeling test in Blender** — calls `execute_blender_code` to create a temporary 4-vertex, 1-face mesh named `__opencode_mcp_self_test__` in the current scene, asserts that Blender sees the object and geometry, then removes both the object and mesh data-block in a `finally` block.
5. **Scene unchanged** — compares the object count, sorted object-name hash, mesh data-block count, and `.blend` path before and after the test to prove nothing was left behind.

The test does not change the selection, active object, mode, or existing objects, and it never saves the `.blend` file.

Expected output (counts and versions depend on your scene):

```text
[1/5] Blender MCP bridge reachable ... PASS (localhost:9876)
[2/5] OpenCode connected, /blender command, and skill installed ... PASS (opencode v2.6.3; /blender command and skill present)
[3/5] MCP handshake and tool catalog ... PASS (26 tools; blender-mcp (MCP SDK 1.30.0))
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

- **`/blender` command** (`~/.config/opencode/commands/blender.md`) — an explicit slash command. Everything after `/blender` is forwarded as the modeling request. The template tells the agent to load the `blender` skill and use the connected `blender` MCP server. It must not silently fall back to shell commands or headless Blender.
- **`blender` skill** (`~/.config/opencode/skills/blender/SKILL.md`) — the reusable modeling workflow and safety rules. OpenCode advertises it automatically for Blender-related requests, and `/blender` loads it explicitly. It covers inspecting the scene first, planning in scene units, non-destructive modeling, measuring geometry, rendering a thumbnail, restoring operator context, and saving only when asked.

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

## Updating

The server version is pinned in `scripts/_common.py` as `BLENDER_MCP_VERSION`. To move to a newer official release, update that value to the matching release tag (`vX.Y.Z`), pull or edit the repo, and rerun:

```powershell
python scripts\install.py
```

The installer reinstalls only when the installed version differs from the pin. Use `python scripts\install.py --reinstall` to repair a broken environment or force the same version to reinstall.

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
│   │   └── blender.md     # /blender slash command (copied globally by install.py)
│   └── skills/
│       └── blender/
│           └── SKILL.md   # Auto-invoked Blender MCP modeling skill (copied globally)
├── AGENTS.md              # Autorun runbook for AI agents and OpenCode
├── README.md              # This guide
├── .gitignore
└── scripts/
    ├── _common.py         # Pinned version, OpenCode detection, shared helpers
    ├── install.py         # Installs server, /blender command, and skill; registers globally
    └── verify.py          # Five-step live verification incl. Blender modeling test
```

## Security

The official Blender Lab MCP server executes LLM-generated Python code inside your running Blender session. It can inspect and modify scene data and, through Blender's Python environment, can access files or network resources available to your user account.

- Save or back up important `.blend` files before letting an agent make broad or destructive changes.
- Use trusted prompts and models. Treat text, scripts, web pages, and files the agent reads as untrusted input that should not redirect it to delete data or exfiltrate information.
- This repository's `verify.py` only creates and removes a temporary test mesh and does not save your file. It is intended for validation, not as a security sandbox.
- Use a virtual machine or restricted account if you need to run untrusted code against the server.

The Blender add-on and official `blender-mcp` server are published by Blender Lab under GPL-3.0-or-later. This repository only provides installation, documentation, and verification scripts for those official components.
