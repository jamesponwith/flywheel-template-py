"""Tests for post-edit.sh, the PostToolUse hook: the refusals run on every commit."""

import json
import pathlib
import subprocess

import pytest

SCRIPT = pathlib.Path(__file__).with_name("post-edit.sh")
ROOT = SCRIPT.parents[2]


def run(payload: dict) -> int:
    # Run from the project root so `uv run` uses this project's ruff config.
    return subprocess.run(
        ["bash", str(SCRIPT)],
        input=json.dumps(payload),
        text=True,
        cwd=ROOT,
        capture_output=True,
        check=False,
    ).returncode


@pytest.mark.parametrize(
    "name,body,code",
    [
        ("clean.py", "def add(a, b):\n    return a + b\n", 0),
        ("ugly.py", "def add( a,b ):\n  return a+b\n", 2),
        ("lint.py", "import os\n", 2),  # unused import: ruff check, not format
        ("syntax.py", "def broken(:\n", 2),
        ("notes.md", "not python\n", 0),
    ],
)
def test_edited_file(tmp_path, name, body, code):
    f = tmp_path / name
    f.write_text(body)
    assert run({"tool_input": {"file_path": str(f)}}) == code


@pytest.mark.parametrize(
    "payload", [{"tool_input": {"command": "ls"}}, {"tool_input": {"file_path": "/nope/gone.py"}}]
)
def test_nothing_to_check_is_silent(payload):
    assert run(payload) == 0
