"""Shared constants and helpers for the BlenderOpenCodeMCP scripts."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import time
from pathlib import Path

SERVER_NAME = "blender"
BLENDER_MCP_VERSION = "1.0.3"
BLENDER_MCP_TAG = f"v{BLENDER_MCP_VERSION}"
BLENDER_MCP_GIT_URL = "https://projects.blender.org/lab/blender_mcp.git"
BLENDER_MCP_SPEC = f"git+{BLENDER_MCP_GIT_URL}@{BLENDER_MCP_TAG}#subdirectory=mcp"

REPO_ROOT = Path(__file__).resolve().parent.parent
OPENCODE_CONFIG_DIR = Path.home() / ".config" / "opencode"
INSTALL_DIR = OPENCODE_CONFIG_DIR / "blender-mcp"
VENV_DIR = INSTALL_DIR / ".venv"

COMMAND_SOURCE = REPO_ROOT / ".opencode" / "commands" / "blender.md"
SKILL_SOURCE = REPO_ROOT / ".opencode" / "skills" / "blender" / "SKILL.md"
LEARNING_LOG_SOURCE = REPO_ROOT / ".opencode" / "skills" / "blender" / "learning-log.json"
GLOBAL_COMMAND_PATH = OPENCODE_CONFIG_DIR / "commands" / "blender.md"
GLOBAL_SKILL_PATH = OPENCODE_CONFIG_DIR / "skills" / "blender" / "SKILL.md"
GLOBAL_LEARNING_LOG_PATH = OPENCODE_CONFIG_DIR / "skills" / "blender" / "learning-log.json"

DEFAULT_HOST = "localhost"
DEFAULT_PORT = 9876
MIN_PYTHON_VERSION = (3, 10)

ADDON_INFO_CODE = r"""
import bpy
import os
import re
import sys


def _find_mcp_addon():
    for module_name, module in sys.modules.items():
        filepath = getattr(module, "__file__", None)
        if not isinstance(filepath, str):
            continue
        normalized = filepath.replace(os.sep, "/")
        if module_name.endswith(".mcp") and "lab_blender_org" in normalized:
            return module_name, filepath
    return None, None


module_name, filepath = _find_mcp_addon()
result = {"blender_version": bpy.app.version_string}
if filepath:
    result["addon_module"] = module_name
    manifest = os.path.join(os.path.dirname(filepath), "blender_manifest.toml")
    result["addon_manifest"] = manifest
    try:
        with open(manifest, encoding="utf-8") as handle:
            text = handle.read()

        def _manifest_value(key):
            pattern = r'(?m)^\s*' + re.escape(key) + r'\s*=\s*"([^"]+)"'
            match = re.search(pattern, text)
            return match.group(1) if match else None

        result["addon_version"] = _manifest_value("version")
        result["addon_blender_version_min"] = _manifest_value("blender_version_min")
    except OSError as ex:
        result["addon_lookup_error"] = str(ex)
else:
    result["addon_lookup_error"] = (
        "Could not locate the official Blender Lab MCP add-on in Blender's loaded modules"
    )
"""

_ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_VERSION_RE = re.compile(r"v?(\d+)\.(\d+)(?:\.(\d+))?")


def venv_python() -> Path:
    if os.name == "nt":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def executable_prefix(executable: str | os.PathLike[str]) -> list[str]:
    """Return argv prefix needed to launch an executable on this platform."""
    exe = str(executable)
    if os.name == "nt" and Path(exe).suffix.lower() in {".cmd", ".bat"}:
        return [os.environ.get("COMSPEC", "cmd.exe"), "/c", exe]
    return [exe]


def run_capture(
    cmd: list[str],
    *,
    timeout: float = 60,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env,
        check=False,
    )


def strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text)


def parse_version(text: str) -> tuple[int, int, int] | None:
    match = _VERSION_RE.search(text)
    if not match:
        return None
    return int(match.group(1)), int(match.group(2)), int(match.group(3) or 0)


def _opencode_candidates(explicit: str | None) -> list[Path]:
    if explicit:
        return [Path(explicit).expanduser()]

    raw: list[str] = []
    env_bin = os.environ.get("OPENCODE_BIN")
    if env_bin:
        raw.append(env_bin)

    which = shutil.which("opencode")
    if which:
        raw.append(which)

    if os.name == "nt":
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            raw.append(
                str(
                    Path(local_app_data)
                    / "Programs"
                    / "@opencode-aidesktop"
                    / "opencode-cli.exe"
                )
            )

    candidates: list[Path] = []
    seen: set[str] = set()
    for item in raw:
        path = Path(item).expanduser()
        try:
            key = os.path.normcase(str(path.resolve()))
        except OSError:
            key = os.path.normcase(str(path))
        if key in seen or not path.is_file():
            continue
        seen.add(key)
        candidates.append(path)
    return candidates


def find_opencode(explicit: str | None = None) -> tuple[Path, str] | None:
    """Find an OpenCode V2+ CLI executable and return (path, version output)."""
    for path in _opencode_candidates(explicit):
        try:
            result = run_capture(
                [*executable_prefix(path), "--version"],
                timeout=15,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        if result.returncode != 0:
            continue
        output = (result.stdout + "\n" + result.stderr).strip()
        version = parse_version(output)
        if version is None or version[0] < 2:
            continue
        first_line = next((line.strip() for line in output.splitlines() if line.strip()), "")
        return path, first_line
    return None


def is_blender_connected(output: str) -> bool:
    for line in strip_ansi(output).splitlines():
        lowered = line.lower()
        if re.search(r"\bblender\b", lowered) and "connected" in lowered:
            return True
    return False


def wait_blender_connected(
    opencode_exe: Path,
    *,
    timeout: float = 30,
    poll_interval: float = 1.0,
) -> tuple[bool, str]:
    """Poll 'opencode mcp list' until 'blender' is connected or timeout expires."""
    deadline = time.monotonic() + timeout
    last_output = ""
    while True:
        try:
            result = run_capture(
                [*executable_prefix(opencode_exe), "mcp", "list"],
                timeout=60,
            )
            last_output = result.stdout + result.stderr
        except (OSError, subprocess.TimeoutExpired) as ex:
            last_output = f"Could not run 'opencode mcp list': {ex}"
        if is_blender_connected(last_output):
            return True, strip_ansi(last_output)
        if time.monotonic() >= deadline:
            return False, strip_ansi(last_output)
        time.sleep(poll_interval)
