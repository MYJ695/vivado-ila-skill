# vivado-ila-skill

![vivado-ila-skill banner](docs/assets/repo-banner.png)

[![CI](https://github.com/MYJ695/vivado-ila-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/MYJ695/vivado-ila-skill/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Vivado](https://img.shields.io/badge/vivado-2018.2%2B-orange)
![Skill](https://img.shields.io/badge/codex-skill--first-1f6feb)
![License](https://img.shields.io/badge/license-MIT-green)

`vivado-ila-skill` is a Codex skill and helper toolkit for Vivado ILA debugging.
It keeps the original hardware-debug loop intact, but moves the repetitive work into a standard Codex skill:

- connect to `hw_server`
- discover ILA cores and probes
- arm a capture and export CSV
- summarize one waveform or compare two captures
- turn raw waveform data into a protocol-aware debugging conversation

The main deliverable is the standard skill in [vivado-ila-debug](vivado-ila-debug/SKILL.md). The Python and Tcl files under that folder are helper resources for the skill, not a separate product that needs to be installed globally.

## Why This Repo Exists

Vivado Hardware Manager is fine when you need to inspect a waveform manually. It is slow when your loop is:

1. trigger an ILA
2. export CSV
3. inspect a few expected handshakes or states
4. decide whether the run looked normal

That loop is mechanical enough that Codex can help. This repository gives Codex a standard skill, deterministic helper scripts, and protocol-specific references so it can stay in the editor while still driving a real Vivado ILA workflow.

## What You Get

- A **standard Codex skill** with `SKILL.md` and `agents/openai.yaml`
- **Helper scripts** for `connect`, `list-ilas`, `capture`, `summarize`, and `compare`
- **Vivado Tcl scripts** for the batch-mode hardware actions
- **Reference docs** for AXI, stream/video, FSM/reset, CSV format, and common failures
- A preserved **Arty Z7 + VDMA example** as a concrete worked scenario

## How It Works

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

### Data Flow Notes

- The skill decides which action is needed: connectivity check, ILA discovery, capture, summarize, or compare.
- The helper CLI emits tagged machine-readable output so the skill can parse results safely.
- The skill does not assume a board, subsystem, or signal naming scheme. It asks for missing context first.

## Demo

The repository still includes the original capture demo:

![MM2S capture demo](docs/assets/demo.gif)

That demo came from an Arty Z7-20 HDMI overlay pipeline with AXI VDMA instrumentation. The example remains available, but it is no longer the default assumption of the skill.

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

### 3. Make sure your hardware side is ready

- Vivado 2018.2+
- Python 3.9+
- reachable `hw_server`
- programmed design with at least one ILA core
- matching `.ltx` file when you want probe names

### 4. Run the helper scripts directly when needed

```bash
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py which-vivado
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py connect --server localhost:3121
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py list-ilas --project path/to/project.xpr
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py capture --project path/to/project.xpr --out captures/capture.csv
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py summarize captures/capture.csv
python vivado-ila-debug/scripts/vivado_ila_debug_cli.py compare captures/golden.csv captures/failing.csv
```

## Typical Debug Session

Use the skill when you want Codex to drive this loop:

1. Confirm the Vivado version, OS, `hw_server`, `.xpr` or `.ltx`, ILA name, trigger mode, output path, and expected behavior.
2. Check connectivity with `connect`.
3. Discover available ILA cores with `list-ilas`.
4. Capture a waveform with `capture`.
5. Summarize or compare CSV captures.
6. Use the protocol references to decide whether the behavior looks normal or what to capture next.

## Tagged Output Protocol

The helper scripts emit tagged lines so the skill can consume structured results without screen-scraping random terminal text:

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
examples/                   # preserved board-specific examples
docs/assets/                # banner and demo images
```

## Example Material

- [examples/arty_z7](examples/arty_z7/README.md): preserved example flow from the upstream repository
- [example-arty-z7-vdma.md](vivado-ila-debug/references/example-arty-z7-vdma.md): example expectations and signal hints

Treat those as examples, not as hidden defaults baked into the skill.

## Development

The helper scripts use only standard-library Python modules. For development and verification:

```bash
python -m pip install -e ".[dev]"
python -m pytest -v
python -m ruff check .
python /path/to/skill-creator/scripts/quick_validate.py vivado-ila-debug
```

## License

MIT. See [LICENSE](LICENSE).
