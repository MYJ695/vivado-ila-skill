from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "vivado-ila-debug" / "scripts" / "vivado_ila_debug_cli.py"
FIXTURES = ROOT / "tests" / "fixtures"


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_connect_with_mock_output() -> None:
    result = run_cli(
        "connect",
        "--mock-vivado-output",
        str(FIXTURES / "mock_outputs" / "connect_success.txt"),
    )
    assert result.returncode == 0
    assert "FPGA_ILA_JSON:" in result.stdout
    assert "xc7z020clg400-1" in result.stdout


def test_capture_with_mock_output() -> None:
    result = run_cli(
        "capture",
        "--out",
        "captures/mock.csv",
        "--mock-vivado-output",
        str(FIXTURES / "mock_outputs" / "capture_success.txt"),
    )
    assert result.returncode == 0
    assert "Capture complete:" in result.stdout
    assert "FPGA_ILA_CSV:tests/fixtures/captures/normal_capture.csv" in result.stdout


def test_capture_timeout_exits_nonzero() -> None:
    result = run_cli(
        "capture",
        "--mock-vivado-output",
        str(FIXTURES / "mock_outputs" / "capture_timeout.txt"),
    )
    assert result.returncode == 1
    assert "FPGA_ILA_ERROR:Timeout waiting for ILA trigger" in result.stderr


def test_summarize_outputs_json() -> None:
    result = run_cli("summarize", str(FIXTURES / "captures" / "stall_capture.csv"))
    assert result.returncode == 0
    assert "VALID/READY pairs:" in result.stdout
    assert "FPGA_ILA_JSON:" in result.stdout


def test_compare_outputs_changed_signal() -> None:
    result = run_cli(
        "compare",
        str(FIXTURES / "captures" / "normal_capture.csv"),
        str(FIXTURES / "captures" / "changed_capture.csv"),
    )
    assert result.returncode == 0
    assert "Changed signals:" in result.stdout
    assert "state" in result.stdout
