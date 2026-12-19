#!/usr/bin/env python3
"""Install the official Blender Lab MCP server and connect it to OpenCode."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import venv
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common  # noqa: E402


def fail(message: str) -> int:
    print(f"ERROR: {message}", file=sys.stderr)
    return 1


def installed_version(python_exe: Path) -> str | None:
    result = _common.run_capture(
        [
            str(python_exe),
            "-c",
            "import importlib.metadata as m; print(m.version('blender-mcp'))",
        ],
        timeout=60,
    )
    if result.returncode != 0:
        return None
    version = result.stdout.strip()
    return version or None


def venv_python_usable(python_exe: Path) -> bool:
    if not python_exe.is_file():
        return False
    try:
        result = _common.run_capture(
            [
                str(python_exe),
                "-c",
                "import sys; print(sys.version_info[0], sys.version_info[1])",
            ],
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    if result.returncode != 0:
        return False
    parts = result.stdout.strip().split()
    if len(parts) != 2 or not all(part.isdigit() for part in parts):
        return False
    return (int(parts[0]), int(parts[1])) >= _common.MIN_PYTHON_VERSION


def install_opencode_assets() -> tuple[Path, Path, Path, bool]:
    pairs = (
        (_common.COMMAND_SOURCE, _common.GLOBAL_COMMAND_PATH),
        (_common.SKILL_SOURCE, _common.GLOBAL_SKILL_PATH),
    )
    for source, _dest in pairs:
        if not source.is_file():
            raise FileNotFoundError(f"Repository asset is missing: {source}")
    if not _common.LEARNING_LOG_SOURCE.is_file():
        raise FileNotFoundError(
            f"Repository asset is missing: {_common.LEARNING_LOG_SOURCE}"
        )
    for source, dest in pairs:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)

    log_path = _common.GLOBAL_LEARNING_LOG_PATH
    log_initialized = False
    if not log_path.is_file():
        log_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(_common.LEARNING_LOG_SOURCE, log_path)
        log_initialized = True
    return (
        _common.GLOBAL_COMMAND_PATH,
        _common.GLOBAL_SKILL_PATH,
        log_path,
        log_initialized,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Install the official Blender Lab MCP server into an isolated Python "
            "environment and register it globally with OpenCode."
        )
    )
    parser.add_argument(
        "--opencode",
        metavar="PATH",
        help="Path to an OpenCode V2+ CLI executable (overrides auto-detection).",
    )
    parser.add_argument(
        "--reinstall",
        action="store_true",
        help="Reinstall the pinned Blender MCP server even if it is already installed.",
    )
    args = parser.parse_args()

    if sys.version_info < (3, 10):
        return fail(
            f"Python 3.10 or newer is required (found {sys.version.split()[0]})."
        )

    print("[1/5] Checking prerequisites")
    print(f"  Python {sys.version.split()[0]} ... OK")

    if shutil.which("git") is None:
        return fail(
            "Git was not found on PATH. Install Git, reopen the terminal, and try again."
        )
    print("  Git ... OK")

    found = _common.find_opencode(args.opencode)
    if found is None:
        if args.opencode:
            return fail(
                f"'{args.opencode}' is not a working OpenCode V2+ CLI executable."
            )
        return fail(
            "No OpenCode V2+ CLI found. Update OpenCode, put 'opencode' v2 or newer "
            "on PATH, or pass --opencode <path> (or set OPENCODE_BIN). On Windows, "
            "OpenCode Desktop normally bundles it at "
            r"%LOCALAPPDATA%\Programs\@opencode-aidesktop\opencode-cli.exe."
        )
    opencode_exe, opencode_version = found
    print(f"  OpenCode ... OK ({opencode_version}; {opencode_exe})")

    print("[2/5] Preparing isolated Python environment")
    try:
        _common.INSTALL_DIR.mkdir(parents=True, exist_ok=True)
        python_exe = _common.venv_python()
        if _common.VENV_DIR.exists() and not venv_python_usable(python_exe):
            print("  Existing environment is broken or uses unsupported Python; recreating.")
            shutil.rmtree(_common.VENV_DIR)
        if not python_exe.is_file():
            venv.EnvBuilder(with_pip=True).create(_common.VENV_DIR)
            print(f"  Created {_common.VENV_DIR}")
        else:
            print(f"  Reusing {_common.VENV_DIR}")
    except Exception as ex:
        return fail(
            f"Could not prepare virtual environment at {_common.VENV_DIR}: {ex}"
        )
    if not python_exe.is_file():
        return fail(
            f"Virtual environment is missing its Python interpreter: {python_exe}"
        )

    print(
        f"[3/5] Installing official Blender Lab MCP server "
        f"{_common.BLENDER_MCP_VERSION}"
    )
    installed = installed_version(python_exe)
    needs_install = args.reinstall or installed != _common.BLENDER_MCP_VERSION
    if installed == _common.BLENDER_MCP_VERSION and not args.reinstall:
        print(f"  Version {installed} already installed.")
    if needs_install:
        cmd = [
            str(python_exe),
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "--upgrade",
        ]
        if args.reinstall:
            cmd.append("--force-reinstall")
        cmd.append(_common.BLENDER_MCP_SPEC)
        print(f"  Source: {_common.BLENDER_MCP_SPEC}")
        try:
            result = subprocess.run(cmd)
        except OSError as ex:
            return fail(f"Could not run pip: {ex}")
        if result.returncode != 0:
            return fail(f"pip install failed with exit code {result.returncode}.")
        installed = installed_version(python_exe)
        if installed != _common.BLENDER_MCP_VERSION:
            return fail(
                f"Expected blender-mcp {_common.BLENDER_MCP_VERSION}, but found "
                f"{installed or 'not installed'}."
            )

    import_check = _common.run_capture(
        [str(python_exe), "-c", "import blmcp"],
        timeout=60,
    )
    if import_check.returncode != 0:
        output = (import_check.stdout + import_check.stderr).strip()
        return fail(f"The installed 'blmcp' package cannot be imported:\n{output}")
    print(f"  blender-mcp {installed} ... OK")

    print("[4/5] Registering MCP server and installing /blender command + skill")
    register_cmd = [
        *_common.executable_prefix(opencode_exe),
        "mcp",
        "add",
        _common.SERVER_NAME,
        "--global",
        "--",
        str(python_exe),
        "-m",
        "blmcp",
    ]
    try:
        result = _common.run_capture(register_cmd, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as ex:
        return fail(f"Could not run OpenCode CLI: {ex}")
    register_output = (result.stdout + result.stderr).strip()
    if result.returncode != 0:
        return fail(
            "OpenCode could not register the MCP server."
            + (f"\n{register_output}" if register_output else "")
        )
    if register_output:
        print("  " + register_output.replace("\n", "\n  "))
    print(f"  Command: {python_exe} -m blmcp")

    try:
        command_path, skill_path, log_path, log_initialized = install_opencode_assets()
    except OSError as ex:
        return fail(f"Could not install the /blender command or skill: {ex}")
    print(f"  Installed /blender command: {command_path}")
    print(f"  Installed blender skill:    {skill_path}")
    if log_initialized:
        print(f"  Initialized learning log:   {log_path}")
    else:
        print(f"  Keeping existing learning log: {log_path}")

    print("[5/5] Checking OpenCode connection")
    connected, listing = _common.wait_blender_connected(opencode_exe, timeout=30)
    if not connected:
        if listing.strip():
            print(listing.rstrip())
        return fail(
            "OpenCode registered 'blender', but it did not report 'connected'. "
            "See the Troubleshooting section in README.md."
        )
    print("  OpenCode reports 'blender' as connected ... OK")

    print()
    print("Installation complete.")
    print(
        f"  Server:  official Blender Lab blender-mcp {_common.BLENDER_MCP_VERSION}"
    )
    print(f"  Install: {_common.INSTALL_DIR}")
    print("  Next:    keep Blender open with the MCP add-on server running, then run:")
    print("           python scripts/verify.py")
    print("  Check:   python scripts/check_versions.py")
    print("  Usage:   type /blender <request> in OpenCode, or just ask in normal language.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
