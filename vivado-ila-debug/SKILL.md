---
name: vivado-ila-debug
description: Capture, analyze, and compare Vivado ILA waveforms from `.xpr` projects, `.ltx` probe files, `hw_server` connections, and exported CSV captures. Use when Codex needs to help with Vivado ILA setup, trigger debugging, waveform capture, CSV protocol analysis, compare two captures, or troubleshoot missing `.ltx`, missing ILA cores, and trigger timeouts.
---

# Vivado ILA Debug

Use this skill to drive a repeatable Vivado ILA debug workflow without assuming a specific board, subsystem, or signal naming scheme.

## Workflow

Before running any helper script, confirm the missing inputs that materially affect the action:

- Vivado version
- Operating system
- `hw_server` address
- `.xpr` path or explicit `.ltx` path
- ILA name, or whether auto-select is acceptable
- capture output path
- trigger mode and timeout
- what the user expects to see in the capture

If one or more of these inputs are missing and they change the action, ask first. Do not assume a board, a project layout, or a signal set from prior examples.

## Choose The Action

Resolve helper paths relative to the skill directory.

### Check connectivity

Use this when the user needs to confirm that `hw_server` is reachable or that JTAG devices are visible.

```bash
python <skill-dir>/scripts/vivado_ila_debug_cli.py connect --server localhost:3121
```

### Enumerate ILAs and probes

Use this when the user has a programmed design and wants to inspect the available ILA cores or probe names.

```bash
python <skill-dir>/scripts/vivado_ila_debug_cli.py list-ilas --project path/to/project.xpr
python <skill-dir>/scripts/vivado_ila_debug_cli.py list-ilas --ltx path/to/debug.ltx
```

If `.ltx` auto-discovery fails, explain that probe names may be missing and use `references/common-errors.md`.

### Capture a waveform

Use this when the user wants to arm a trigger, wait for a capture, and export a CSV.

```bash
python <skill-dir>/scripts/vivado_ila_debug_cli.py capture \
  --project path/to/project.xpr \
  --ila auto \
  --trigger immediate \
  --out captures/capture.csv
```

Use `--trigger basic` only when the user has already configured trigger conditions in Vivado. If the capture times out, explain the likely cause and suggest a more targeted next capture.

### Analyze an existing CSV

Use this when the user already has a capture file.

```bash
python <skill-dir>/scripts/vivado_ila_debug_cli.py summarize captures/capture.csv
```

After the helper script prints a summary, read the CSV and apply the right reference:

- CSV structure: `./references/csv-format.md`
- AXI and handshake checks: `./references/analysis-axi.md`
- AXI-Stream or video-like traffic: `./references/analysis-stream.md`
- FSM, reset, and state-like signals: `./references/analysis-fsm.md`

### Compare two captures

Use this when the user wants to compare a known-good capture against a failing or changed capture.

```bash
python <skill-dir>/scripts/vivado_ila_debug_cli.py compare golden.csv failing.csv
```

Call out missing signals, first mismatches, changed constant signals, and handshake differences.

## Interpretation Rules

- State clearly whether the data looks normal before diving into anomalies.
- For handshake-heavy captures, quantify stalls instead of saying a bus "looks slow".
- Distinguish between runtime trigger changes and instrumentation changes that require a new bitstream.
- If the helper output includes `FPGA_ILA_JSON:`, prefer that structured data over guessing.
- If the user describes a specific subsystem, ask for the expected signal behavior before asserting root cause.

## References

- `./references/csv-format.md`
- `./references/analysis-axi.md`
- `./references/analysis-stream.md`
- `./references/analysis-fsm.md`
- `./references/common-errors.md`
- `./references/example-arty-z7-vdma.md`
