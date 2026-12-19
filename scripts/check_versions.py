#!/usr/bin/env python3
"""Report installed versions, compatibility, and the latest official MCP tag."""

from __future__ import annotations

import argparse
import json
import os
import re
import socket
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common  # noqa: E402


def print_line(label: str, value: str, ok: bool | None = None) -> None:
    suffix = ""
    if ok is True:
        suffix = " [OK]"
    elif ok is False:
        suffix = " [FAIL]"
    print(f"{label:<24}{value}{suffix}")


def check_python_and_server() -> bool:
    compatible = True
    python_version = sys.version.split()[0]
    python_ok = sys.version_info[:3] >= _common.MIN_PYTHON_VERSION
    print_line(
        "Python (system):",
        f"{python_version} (requires >=3.10)",
        python_ok,
    )
    compatible = compatible and python_ok

    venv_python = _common.venv_python()
    if not venv_python.is_file():
        print_line(
            "Server environment:",
            f"missing virtual environment at {_common.VENV_DIR}; run scripts/install.py",
            False,
        )
        return False

    result = _common.run_capture(
        [
            str(venv_python),
            "-c",
            (
                "import sys, importlib.metadata as m; "
                "print(sys.version.split()[0]); "
                "print(m.version('blender-mcp'))"
            ),
        ],
        timeout=60,
    )
    if result.returncode != 0:
        print_line(
            "Server environment:",
            "could not inspect virtual environment; run scripts/install.py",
            False,
        )
        return False

    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    venv_version = lines[0] if lines else "unknown"
    installed_server = lines[1] if len(lines) > 1 else "not installed"
    venv_parsed = _common.parse_version(venv_version)
    venv_ok = bool(venv_parsed and venv_parsed >= _common.MIN_PYTHON_VERSION)
    print_line(
        "Python (venv):",
        f"{venv_version} (requires >=3.10)",
        venv_ok,
    )
    server_ok = installed_server == _common.BLENDER_MCP_VERSION
    print_line(
        "Blender MCP server:",
        (
            f"installed {installed_server}; repo pins {_common.BLENDER_MCP_VERSION} "
            "(latest official release tag)"
        ),
        server_ok,
    )
    return compatible and venv_ok and server_ok


def check_opencode(explicit: str | None) -> bool:
    found = _common.find_opencode(explicit)
    if found is None:
        print_line(
            "OpenCode:",
            "no V2+ CLI found; update OpenCode or pass --opencode PATH",
            False,
        )
        return False
    path, version = found
    print_line("OpenCode:", f"{version} ({path})", True)
    return True


def query_live_blender(host: str, port: int) -> dict[str, object]:
    request = (
        json.dumps(
            {
                "type": "execute",
                "code": _common.ADDON_INFO_CODE,
                "strict_json": True,
            }
        )
        + "\0"
    )
    with socket.create_connection((host, port), timeout=3) as sock:
        sock.settimeout(10)
        sock.sendall(request.encode("utf-8"))
        buffer = bytearray()
        while b"\0" not in buffer:
            chunk = sock.recv(65536)
            if not chunk:
                break
            buffer.extend(chunk)
    if not buffer:
        raise OSError("Empty response from Blender")
    line, _sep, _rest = buffer.partition(b"\0")
    response = json.loads(line.decode("utf-8"))
    if not isinstance(response, dict) or response.get("status") != "ok":
        message = response.get("message") if isinstance(response, dict) else response
        raise OSError(str(message or "Blender returned an error"))
    result = response.get("result")
    if not isinstance(result, dict):
        raise OSError(f"Unexpected Blender response: {result!r}")
    return result


def check_blender(host: str, port: int) -> tuple[bool, str | None]:
    try:
        info = query_live_blender(host, port)
    except (OSError, ValueError, json.JSONDecodeError) as ex:
        print_line(
            "Blender live:",
            f"not reachable at {host}:{port} ({ex}); open Blender with the MCP add-on bridge running",
            False,
        )
        return False, None

    blender_version = str(info.get("blender_version") or "")
    addon_version = info.get("addon_version")
    min_blender = info.get("addon_blender_version_min")
    compatible = True

    print_line("Blender live:", blender_version or "unknown", bool(blender_version))

    if not isinstance(addon_version, str) or not addon_version:
        detail = info.get("addon_lookup_error") or info
        print_line("MCP add-on:", f"version unknown ({detail})", False)
        return False, None

    if not isinstance(min_blender, str) or not min_blender:
        print_line("MCP add-on:", f"{addon_version}; manifest minimum unknown", False)
        return False, addon_version

    print_line(
        "MCP add-on:",
        f"{addon_version} (manifest minimum Blender {min_blender})",
        True,
    )

    blender_parsed = _common.parse_version(blender_version)
    min_parsed = _common.parse_version(min_blender)
    if blender_parsed is None or min_parsed is None:
        print_line("Blender compatibility:", "could not parse version strings", False)
        compatible = False
    else:
        blender_ok = blender_parsed >= min_parsed
        print_line(
            "Blender compatibility:",
            f"Blender {blender_version} >= add-on minimum {min_blender}",
            blender_ok,
        )
        compatible = compatible and blender_ok

    addon_ok = addon_version == _common.BLENDER_MCP_VERSION
    print_line(
        "Add-on/server match:",
        (
            f"add-on {addon_version} == server {_common.BLENDER_MCP_VERSION}"
            if addon_ok
            else f"add-on {addon_version} != repo/server {_common.BLENDER_MCP_VERSION}"
        ),
        addon_ok,
    )
    compatible = compatible and addon_ok
    return compatible, addon_version


def latest_official_tag() -> str | None:
    result = _common.run_capture(
        ["git", "ls-remote", "--tags", _common.BLENDER_MCP_GIT_URL],
        timeout=45,
    )
    if result.returncode != 0:
        return None
    versions: list[tuple[tuple[int, int, int], str]] = []
    for line in result.stdout.splitlines():
        match = re.search(r"refs/tags/(v(\d+)\.(\d+)\.(\d+))$", line.strip())
        if not match:
            continue
        version = (int(match.group(2)), int(match.group(3)), int(match.group(4)))
        versions.append((version, match.group(1)))
    if not versions:
        return None
    return max(versions)[1]


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Report local Python, OpenCode, installed Blender MCP server, live Blender "
            "and add-on versions, compatibility, and whether a newer official release exists."
        )
    )
    parser.add_argument(
        "--opencode",
        metavar="PATH",
        help="Path to an OpenCode V2+ CLI executable (overrides auto-detection).",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip checking the latest official release tag.",
    )
    args = parser.parse_args()

    host = os.environ.get("BLENDER_MCP_HOST", _common.DEFAULT_HOST)
    port_raw = os.environ.get("BLENDER_MCP_PORT", str(_common.DEFAULT_PORT))
    try:
        port = int(port_raw)
    except ValueError:
        print(f"RESULT: FAIL - BLENDER_MCP_PORT must be an integer, got {port_raw!r}.")
        return 1

    print("BlenderOpenCodeMCP version check")
    print_line("Repository pin:", f"official blender-mcp {_common.BLENDER_MCP_VERSION}")
    print()

    compatible = check_python_and_server()
    compatible = check_opencode(args.opencode) and compatible
    blender_ok, _addon_version = check_blender(host, port)
    compatible = blender_ok and compatible

    print()
    latest_tag: str | None = None
    if args.offline:
        print_line("Latest release:", "skipped (--offline)", None)
    else:
        try:
            latest_tag = latest_official_tag()
        except Exception as ex:
            print_line("Latest release:", f"check failed ({ex})", None)
        if latest_tag is None:
            print_line(
                "Latest release:",
                f"could not query {_common.BLENDER_MCP_GIT_URL}; use --offline to skip",
                None,
            )
        elif latest_tag == _common.BLENDER_MCP_TAG:
            print_line(
                "Latest release:",
                f"{latest_tag} (repository already pins the latest official release)",
                True,
            )
        else:
            print_line(
                "Latest release:",
                f"{latest_tag} is available (repository pins {_common.BLENDER_MCP_TAG})",
                None,
            )
            print("  UPDATE AVAILABLE: update the add-on, repository pin, and server together.")
            print("  Follow the update runbook in AGENTS.md before changing any side.")

    print()
    if compatible:
        print(
            "RESULT: COMPATIBLE - Python, OpenCode, installed server, repository pin, "
            "live Blender, and MCP add-on are compatible."
        )
        if latest_tag and latest_tag != _common.BLENDER_MCP_TAG:
            print(
                f"Update available: official Blender MCP {latest_tag}. "
                "Use the update runbook in AGENTS.md to upgrade everything together."
            )
        return 0
    print(
        "RESULT: INCOMPATIBLE - fix the [FAIL] items above so all versions match "
        "before using Blender MCP."
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
