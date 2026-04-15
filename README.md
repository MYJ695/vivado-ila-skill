# vivado-ila-skill

[![CI](https://github.com/MYJ695/vivado-ila-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/MYJ695/vivado-ila-skill/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Vivado](https://img.shields.io/badge/vivado-2018.2%2B-orange)
![License](https://img.shields.io/badge/license-MIT-green)

`vivado-ila-skill` is a standalone Codex skill repository for Vivado ILA capture, CSV export, and waveform analysis.
The repository centers on the [`vivado-ila-debug`](vivado-ila-debug/SKILL.md) skill and the helper Python/Tcl resources that let Codex drive a repeatable hardware-debug workflow.

## What This Repository Contains

- A Codex skill with `SKILL.md` and `agents/openai.yaml`
- Helper commands for `connect`, `list-ilas`, `capture`, `summarize`, and `compare`
- Vivado batch Tcl scripts for hardware-manager actions
- Reference notes for CSV structure, AXI checks, stream analysis, FSM analysis, common errors, and optional board-specific context

The Python and Tcl files under `vivado-ila-debug/` are part of the skill package. They are not meant to be installed as a separate global tool.

## Workflow Overview

```mermaid
flowchart LR
    U[User request in Codex] --> S[Codex skill<br/>vivado-ila-debug]
    S --> P[Python helper CLI]
    P --> T[Vivado batch Tcl]
    T --> H[hw_server]
    H --> F[Programmed FPGA with ILA]
    F --> C[CSV capture]
    C --> P
    P --> S
    S --> R[Waveform analysis and next-step guidance]
```

- The skill chooses the next action: connectivity check, ILA discovery, capture, summarize, or compare.
- The helper CLI emits tagged output so the skill can parse results without brittle terminal scraping.
- The workflow stays board-agnostic by default and only uses board-specific references when they match the current design.

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/MYJ695/vivado-ila-skill.git
cd vivado-ila-skill
```

### 2. Expose the skill to Codex

Copy or symlink `vivado-ila-debug/` into your Codex skills directory.

```bash
# Linux/macOS
ln -s "$(pwd)/vivado-ila-debug" "${CODEX_HOME:-$HOME/.codex}/skills/vivado-ila-debug"

# Windows PowerShell
New-Item -ItemType SymbolicLink `
  -Path "$env:USERPROFILE\\.codex\\skills\\vivado-ila-debug" `
  -Target "$(Get-Location)\\vivado-ila-debug"
```

### 3. Prepare the hardware side

- Vivado 2018.2+
- Python 3.9+
- reachable `hw_server`
- programmed design with at least one ILA core
- matching `.ltx` file when probe names are needed

## Direct CLI Usage

You can call the helper entry point directly when you want to test the workflow outside Codex:

```bash
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py which-vivado
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py connect --server localhost:3121
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py list-ilas --project path/to/project.xpr
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py capture --project path/to/project.xpr --out captures/capture.csv
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py summarize captures/capture.csv
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py compare captures/golden.csv captures/failing.csv
```

## Tagged Output Protocol

The helper scripts emit tagged lines so the skill can consume structured results safely:

- `FPGA_ILA_JSON:{...}`
- `FPGA_ILA_RESULT:/path/to/file`
- `FPGA_ILA_CSV:/path/to/file.csv`
- `FPGA_ILA_ERROR:message`

## Repository Layout

```text
vivado-ila-debug/
  SKILL.md                  # main Codex skill behavior
  agents/openai.yaml        # Codex UI metadata
  scripts/
    vivado_ila_debug_cli.py # helper entry point
    vivado_ila_debug/       # Python helpers
    tcl/                    # Vivado batch Tcl
  references/               # analysis guides and troubleshooting notes
tests/                      # fixtures and automated checks
CHANGELOG.md                # release notes
CONTRIBUTING.md             # contributor workflow
```

## Development

The helper scripts use only standard-library Python modules. For development and verification:

```bash
python -m pip install -e ".[dev]"
python -m pytest -v
ruff check .
python /path/to/skill-creator/scripts/quick_validate.py vivado-ila-debug
```

## License

MIT. See [LICENSE](LICENSE).
