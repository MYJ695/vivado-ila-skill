"""ILA capture orchestration helpers."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Dict, Optional

from .vivado import filter_vivado_output, run_tcl


TCL_DIR = Path(__file__).resolve().parents[1] / "tcl"


def parse_tagged_output(raw: str) -> Dict[str, object]:
    """Extract structured lines from helper or Vivado output."""
    result: Dict[str, object] = {
        "info": [],
        "warnings": [],
        "errors": [],
        "json": None,
        "result_path": None,
        "csv_path": None,
    }

    for line in raw.splitlines():
        stripped = line.strip()
        if stripped.startswith("FPGA_ILA_INFO:"):
            result["info"].append(stripped[len("FPGA_ILA_INFO:") :])
        elif stripped.startswith("FPGA_ILA_WARNING:"):
            result["warnings"].append(stripped[len("FPGA_ILA_WARNING:") :])
        elif stripped.startswith("FPGA_ILA_ERROR:"):
            result["errors"].append(stripped[len("FPGA_ILA_ERROR:") :])
        elif stripped.startswith("FPGA_ILA_JSON:"):
            payload = stripped[len("FPGA_ILA_JSON:") :]
            try:
                result["json"] = json.loads(payload)
            except json.JSONDecodeError:
                result["errors"].append(f"Failed to parse JSON payload: {payload}")
        elif stripped.startswith("FPGA_ILA_RESULT:"):
            result["result_path"] = stripped[len("FPGA_ILA_RESULT:") :]
        elif stripped.startswith("FPGA_ILA_CSV:"):
            result["csv_path"] = stripped[len("FPGA_ILA_CSV:") :]
        elif stripped.startswith("WARNING:"):
            result["warnings"].append(stripped)
    return result


def _tcl_path(path: str) -> str:
    return path.replace("\\", "/")


def _run_script(arguments: list[str], script_name: str, timeout: int, mock_output_path: Optional[str]) -> str:
    script = _tcl_path(str(TCL_DIR / script_name))
    with tempfile.NamedTemporaryFile(mode="w", suffix=".tcl", delete=False, encoding="utf-8") as handle:
        argv = " ".join(f'"{_tcl_path(argument)}"' for argument in arguments)
        handle.write(f"set argv {{{argv}}}\n")
        handle.write(f"source {{{script}}}\n")
        temp_script = handle.name

    try:
        result = run_tcl(temp_script, timeout=timeout, mock_output_path=mock_output_path)
    finally:
        os.unlink(temp_script)

    return result.stdout + result.stderr


def connect(hw_server: str = "localhost:3121", mock_output_path: Optional[str] = None) -> dict:
    raw = _run_script([hw_server], "connect_hw.tcl", timeout=30, mock_output_path=mock_output_path)
    parsed = parse_tagged_output(raw)
    if parsed["errors"]:
        raise RuntimeError("\n".join(parsed["errors"]))
    if parsed["json"] is None:
        raise RuntimeError("No structured output from Vivado.\n" + filter_vivado_output(raw))
    return parsed["json"]  # type: ignore[return-value]


def list_ilas(
    hw_server: str = "localhost:3121",
    ltx_file: str = "none",
    mock_output_path: Optional[str] = None,
) -> dict:
    resolved_ltx = _tcl_path(ltx_file) if ltx_file != "none" else "none"
    raw = _run_script(
        [hw_server, resolved_ltx],
        "list_ilas.tcl",
        timeout=60,
        mock_output_path=mock_output_path,
    )
    parsed = parse_tagged_output(raw)
    if parsed["errors"]:
        raise RuntimeError("\n".join(parsed["errors"]))
    if parsed["json"] is None:
        raise RuntimeError("No ILA data returned.\n" + filter_vivado_output(raw))
    return parsed["json"]  # type: ignore[return-value]


def capture(
    hw_server: str = "localhost:3121",
    ltx_file: str = "none",
    ila_name: str = "auto",
    out_csv: str = "capture.csv",
    trigger_mode: str = "immediate",
    timeout_ms: int = 30000,
    mock_output_path: Optional[str] = None,
) -> str:
    resolved_ltx = _tcl_path(ltx_file) if ltx_file != "none" else "none"
    resolved_csv = _tcl_path(str(Path(out_csv).resolve()))
    raw = _run_script(
        [hw_server, resolved_ltx, ila_name, resolved_csv, trigger_mode, str(timeout_ms)],
        "arm_and_capture.tcl",
        timeout=timeout_ms // 1000 + 60,
        mock_output_path=mock_output_path,
    )
    parsed = parse_tagged_output(raw)
    if parsed["errors"]:
        raise RuntimeError("\n".join(parsed["errors"]))
    if parsed["result_path"] is None:
        raise RuntimeError("Capture did not produce a CSV file.\n" + filter_vivado_output(raw))
    return str(parsed["result_path"])
