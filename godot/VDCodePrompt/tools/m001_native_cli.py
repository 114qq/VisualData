#!/usr/bin/env python3
"""Clean command-line entry point for the experimental native GDScript M001 codec.

Godot prints an engine banner around script output. This thin launcher captures
that diagnostic stream, exposes only the bridge-compatible JSON result, and
preserves the caller's working directory when --path changes Godot's CWD.
The codec work itself remains in GDScript.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parents[1]
USAGE = """Usage:
  python tools/m001_native_cli.py encode --input PATH --output PATH
  python tools/m001_native_cli.py decode --image PATH --output PATH

Paths are resolved relative to the directory where this launcher is called.
Set VDCODE_GODOT to choose a Godot executable; otherwise 'godot' is used.
"""


def _find_result(*streams: str) -> dict[str, Any] | None:
    for stream in streams:
        for line in reversed(stream.splitlines()):
            candidate = line.strip()
            if not candidate.startswith("{"):
                continue
            try:
                value = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if isinstance(value, dict) and value.get("status") in {"verified", "failure"}:
                return value
    return None


def main(argv: list[str]) -> int:
    if not argv or argv in (["--help"], ["-h"]):
        print(USAGE, end="")
        return 0

    godot = os.environ.get("VDCODE_GODOT", "godot")
    environment = os.environ.copy()
    environment["VDCODE_CALLER_CWD"] = os.getcwd()
    command = [
        godot,
        "--headless",
        "--path",
        str(PROJECT_DIR),
        "--script",
        "res://scripts/m001_native_cli.gd",
        "--",
        *argv,
    ]
    try:
        process = subprocess.run(
            command,
            cwd=PROJECT_DIR,
            env=environment,
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        print(json.dumps({"status": "failure", "reason": str(exc)}), file=sys.stderr)
        return 127

    result = _find_result(process.stdout, process.stderr)
    if result is None:
        diagnostics = (process.stderr or process.stdout).strip()
        result = {
            "status": "failure",
            "reason": diagnostics[-2000:] if diagnostics else "Godot native CLI returned no JSON result",
        }

    rendered = json.dumps(result, ensure_ascii=True, separators=(",", ":"))
    if process.returncode == 0 and result.get("status") == "verified":
        print(rendered)
        return 0

    print(rendered, file=sys.stderr)
    return process.returncode if process.returncode != 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
