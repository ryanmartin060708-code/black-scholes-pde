"""Exercise the same entry point used by someone following the README."""
from pathlib import Path
import subprocess
import sys

import pytest


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "main.py", *args],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True, text=True, timeout=60,
    )


def test_default_benchmark():
    run = run_cli()
    assert run.returncode == 0, run.stderr
    rows = {line.split()[0]: line.split()[1:] for line in run.stdout.splitlines() if line}
    assert rows["kind"] == ["call", "put"]
    assert list(map(float, rows["pde"])) == pytest.approx([10.450851, 5.574031], abs=1e-6)
    assert max(map(float, rows["pde_error"])) < .001


@pytest.mark.parametrize("args", [("--paths", "3"), ("--sigma", "-1"), ("--cells", "1")])
def test_invalid_arguments(args):
    run = run_cli(*args)
    assert run.returncode == 2
    assert "error:" in run.stderr and "Traceback" not in run.stderr
