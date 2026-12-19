#!/usr/bin/env python3
"""Verify OpenCode, the Blender MCP server, and a live Blender connection."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import socket
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common  # noqa: E402

REQUIRED_TOOLS = (
    "execute_blender_code",
    "get_objects_summary",
    "get_screenshot_of_window_as_image",
    "get_python_api_docs",
)

BASELINE_CODE = """
import bpy
import hashlib

names = sorted(obj.name for obj in bpy.data.objects)
result = {
    "blender_version": bpy.app.version_string,
    "object_count": len(names),
    "objects_sha256": hashlib.sha256("\\n".join(names).encode("utf-8")).hexdigest(),
    "mesh_count": len(bpy.data.meshes),
    "filepath": bpy.data.filepath,
}
"""

SELF_TEST_CODE = """
import bpy

name = "__opencode_mcp_self_test__"
mesh = bpy.data.meshes.new(name + "_mesh")
created_obj = None
try:
    mesh.from_pydata(
        [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0)],
        [],
        [(0, 1, 2, 3)],
    )
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    created_obj = obj
    assert bpy.data.objects.get(obj.name) is obj
    assert obj.name in bpy.context.scene.objects
    assert len(mesh.vertices) == 4
    assert len(mesh.polygons) == 1
    result = {
        "created_object": obj.name,
        "vertex_count": len(mesh.vertices),
        "polygon_count": len(mesh.polygons),
        "blender_version": bpy.app.version_string,
    }
finally:
    if created_obj is not None:
        bpy.data.objects.remove(created_obj, do_unlink=True)
    if mesh.name in bpy.data.meshes:
        bpy.data.meshes.remove(mesh)
"""


class CheckFailed(Exception):
    pass


def step_start(number: int, title: str) -> None:
    print(f"[{number}/5] {title} ... ", end="", flush=True)


def step_pass(details: str = "") -> None:
    suffix = f" ({details})" if details else ""
    print(f"PASS{suffix}", flush=True)


def describe_exception(ex: BaseException) -> str:
    nested = getattr(ex, "exceptions", None)
    if nested:
        return "; ".join(describe_exception(item) for item in nested)
    message = str(ex).strip()
    return f"{type(ex).__name__}: {message}" if message else type(ex).__name__


def ensure_venv_runtime() -> None:
    python_exe = _common.venv_python()
    if not python_exe.is_file():
        raise CheckFailed(
            f"Installed environment not found at {_common.VENV_DIR}. "
            "Run 'python scripts/install.py' first."
        )
    try:
        already_using_venv = Path(sys.executable).resolve() == python_exe.resolve()
    except OSError:
        already_using_venv = False
    if not already_using_venv:
        result = subprocess.run(
            [str(python_exe), str(Path(__file__).resolve()), *sys.argv[1:]]
        )
        raise SystemExit(result.returncode)


def check_tcp(host: str, port: int) -> str:
    try:
        with socket.create_connection((host, port), timeout=3):
            pass
    except OSError as ex:
        raise CheckFailed(
            f"Cannot reach the Blender MCP bridge at {host}:{port} ({ex}). "
            "Open Blender, make sure the 'MCP' add-on is enabled and Online Access "
            "is allowed, then click 'Start MCP Bridge Server' (or enable Auto Start)."
        ) from ex
    return f"{host}:{port}"


def check_opencode_connection(opencode_arg: str | None) -> str:
    found = _common.find_opencode(opencode_arg)
    if found is None:
        raise CheckFailed(
            "No OpenCode V2+ CLI found. Put 'opencode' v2 or newer on PATH, "
            "pass --opencode <path>, or set OPENCODE_BIN."
        )
    opencode_exe, opencode_version = found
    connected, listing = _common.wait_blender_connected(opencode_exe, timeout=20)
    if not connected:
        if listing.strip():
            print(f"\n{listing.rstrip()}\n", flush=True)
            print(f"[2/5] OpenCode MCP registry ... ", end="", flush=True)
        raise CheckFailed(
            "OpenCode does not report the 'blender' server as connected. "
            "Run 'python scripts/install.py' and check the Troubleshooting section "
            "in README.md."
        )
    missing_assets = [
        str(path)
        for path in (_common.GLOBAL_COMMAND_PATH, _common.GLOBAL_SKILL_PATH)
        if not path.is_file()
    ]
    if missing_assets:
        raise CheckFailed(
            "The installed /blender command or Blender skill is missing: "
            + ", ".join(missing_assets)
            + ". Run 'python scripts/install.py' to reinstall them."
        )
    return f"{opencode_version}; /blender command and skill present"


def content_text(result: object) -> str | None:
    parts: list[str] = []
    for item in getattr(result, "content", []) or []:
        text = getattr(item, "text", None)
        if isinstance(text, str):
            parts.append(text)
    return "\n".join(parts) if parts else None


def unwrap_tool_response(result: object) -> dict[str, object]:
    if getattr(result, "isError", False):
        message = content_text(result) or "MCP tool returned an error."
        raise CheckFailed(message)

    payload = getattr(result, "structuredContent", None)
    if payload is None:
        raw = content_text(result)
        if raw is None:
            raise CheckFailed("Blender tool returned no content.")
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as ex:
            raise CheckFailed(f"Blender tool returned invalid JSON: {raw[:300]}") from ex

    while (
        isinstance(payload, dict)
        and set(payload.keys()) == {"result"}
        and isinstance(payload["result"], dict)
    ):
        payload = payload["result"]

    if not isinstance(payload, dict):
        raise CheckFailed(f"Unexpected Blender response: {payload!r}")
    if payload.get("status") != "ok":
        message = payload.get("message") or "Unknown Blender error"
        raise CheckFailed(f"Blender returned an error: {message}")
    data = payload.get("result")
    if not isinstance(data, dict):
        raise CheckFailed(f"Unexpected Blender result payload: {payload!r}")
    return data


async def call_blender_code(session: object, code: str) -> dict[str, object]:
    result = await session.call_tool("execute_blender_code", {"code": code})
    return unwrap_tool_response(result)


async def run_mcp_checks(host: str, port: int) -> None:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    env = dict(os.environ)
    env["BLENDER_MCP_HOST"] = host
    env["BLENDER_MCP_PORT"] = str(port)
    params = StdioServerParameters(
        command=str(_common.venv_python()),
        args=["-m", "blmcp"],
        env=env,
    )

    with open(os.devnull, "w", encoding="utf-8") as errlog:
        try:
            async with stdio_client(params, errlog=errlog) as (read, write):
                async with ClientSession(read, write) as session:
                    step_start(3, "MCP handshake and tool catalog")
                    init = await session.initialize()
                    tools_result = await session.list_tools()
                    tool_names = sorted(tool.name for tool in tools_result.tools)
                    missing = [name for name in REQUIRED_TOOLS if name not in tool_names]
                    if missing:
                        raise CheckFailed(
                            f"Required MCP tools are missing: {', '.join(missing)}"
                        )
                    server_name = init.serverInfo.name
                    server_version = init.serverInfo.version
                    step_pass(
                        f"{len(tool_names)} tools; {server_name} (MCP SDK {server_version})"
                    )

                    step_start(4, "Non-destructive modeling test in Blender")
                    before = await call_blender_code(session, BASELINE_CODE)
                    created = await call_blender_code(session, SELF_TEST_CODE)
                    if (
                        created.get("vertex_count") != 4
                        or created.get("polygon_count") != 1
                    ):
                        raise CheckFailed(
                            f"Blender created an unexpected mesh: {created!r}"
                        )
                    step_pass(
                        f"Blender {created.get('blender_version')}; "
                        "temporary mesh created and removed"
                    )

                    step_start(5, "Scene unchanged after test")
                    after = await call_blender_code(session, BASELINE_CODE)
                    if after != before:
                        raise CheckFailed(
                            "Scene state changed during the test. "
                            f"Before: {before!r}; after: {after!r}"
                        )
                    step_pass(
                        f"{after.get('object_count')} objects and "
                        f"{after.get('mesh_count')} mesh data-blocks unchanged"
                    )
        except CheckFailed:
            raise
        except Exception as ex:
            raise CheckFailed(describe_exception(ex)) from ex


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Run end-to-end checks for OpenCode, the Blender MCP server, and the "
            "running Blender instance. The modeling test creates and removes a "
            "temporary mesh without saving the .blend file."
        )
    )
    parser.add_argument(
        "--opencode",
        metavar="PATH",
        help="Path to an OpenCode V2+ CLI executable (overrides auto-detection).",
    )
    args = parser.parse_args()

    host = os.environ.get("BLENDER_MCP_HOST", _common.DEFAULT_HOST)
    port_raw = os.environ.get("BLENDER_MCP_PORT", str(_common.DEFAULT_PORT))
    try:
        port = int(port_raw)
    except ValueError:
        print(f"RESULT: FAIL - BLENDER_MCP_PORT must be an integer, got {port_raw!r}.")
        return 1

    try:
        ensure_venv_runtime()

        step_start(1, "Blender MCP bridge reachable")
        step_pass(check_tcp(host, port))

        step_start(2, "OpenCode connected, /blender command, and skill installed")
        step_pass(check_opencode_connection(args.opencode))

        asyncio.run(asyncio.wait_for(run_mcp_checks(host, port), timeout=120))
    except CheckFailed as ex:
        print("FAIL", flush=True)
        print(f"RESULT: FAIL - {ex}")
        return 1
    except asyncio.TimeoutError:
        print("FAIL", flush=True)
        print(
            "RESULT: FAIL - Timed out waiting for the MCP server or Blender. "
            "Check that Blender is responsive and retry."
        )
        return 1
    except KeyboardInterrupt:
        print("\nRESULT: ABORTED - Verification interrupted.")
        return 130
    except Exception as ex:
        print("FAIL", flush=True)
        print(f"RESULT: FAIL - {describe_exception(ex)}")
        return 1

    print()
    print(
        "RESULT: PASS - Blender MCP is connected to OpenCode and the live Blender "
        "test succeeded."
    )
    print("The test left no temporary objects behind and did not save the .blend file.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
