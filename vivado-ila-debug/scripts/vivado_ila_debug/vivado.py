"""Vivado discovery and Tcl execution helpers."""

from __future__ import annotations

import glob
import json
import os
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional


CONFIG_DIR = Path.home() / ".vivado-ila-debug"
CONFIG_FILE = CONFIG_DIR / "config.json"
TAG_PREFIXES = ("FPGA_ILA_", "WARNING:", "ERROR:", "CRITICAL:")


def _load_config() -> dict:
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    return {}


def _save_config(config: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config, indent=2), encoding="utf-8")


def find_vivado() -> str:
    """Return the resolved Vivado executable path."""
    config = _load_config()
    cached = config.get("vivado_path")
    if cached and Path(cached).exists():
        return cached

    path = _discover_vivado()
    config["vivado_path"] = path
    _save_config(config)
    return path


def _discover_vivado() -> str:
    is_windows = platform.system() == "Windows"

    explicit = os.environ.get("VIVADO_PATH")
    if explicit and Path(explicit).exists():
        return explicit

    xilinx_vivado = os.environ.get("XILINX_VIVADO")
    if xilinx_vivado:
        candidate = Path(xilinx_vivado) / "bin" / ("vivado.bat" if is_windows else "vivado")
        if candidate.exists():
            return str(candidate)

    patterns = (
        ["C:/Xilinx/Vivado/*/bin/vivado.bat", "D:/Xilinx/Vivado/*/bin/vivado.bat"]
        if is_windows
        else ["/opt/Xilinx/Vivado/*/bin/vivado", "/tools/Xilinx/Vivado/*/bin/vivado"]
    )

    candidates = []
    for pattern in patterns:
        candidates.extend(glob.glob(pattern))
    if candidates:
        candidates.sort(reverse=True)
        return candidates[0]

    found = shutil.which("vivado") or shutil.which("vivado.bat")
    if found:
        return found

    raise RuntimeError(
        "Vivado not found. Set VIVADO_PATH=/path/to/vivado(.bat) or XILINX_VIVADO=/path/to/Vivado/20XX.X."
    )


def run_tcl(
    tcl_script: str,
    timeout: int = 120,
    mock_output_path: Optional[str] = None,
) -> subprocess.CompletedProcess:
    """Run a Tcl script in Vivado, or replay a mock output file for tests."""
    if mock_output_path:
        mock_path = Path(mock_output_path)
        stdout = mock_path.read_text(encoding="utf-8")
        return subprocess.CompletedProcess(
            args=["mock-vivado", str(mock_path)],
            returncode=0,
            stdout=stdout,
            stderr="",
        )

    vivado = find_vivado()
    command = [vivado, "-mode", "tcl", "-source", tcl_script, "-nojournal", "-nolog"]
    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout,
        cwd=tempfile.gettempdir(),
        encoding="utf-8",
        errors="replace",
    )


def filter_vivado_output(raw: str) -> str:
    """Strip most Vivado banner noise while keeping actionable lines."""
    lines = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(TAG_PREFIXES):
            lines.append(stripped)
            continue
        if stripped.startswith(("INFO:", "//", "#")):
            continue
        lines.append(stripped)
    return "\n".join(lines)
