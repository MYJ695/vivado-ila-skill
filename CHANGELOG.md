# Changelog

All notable changes to this project are documented here.

The format is based on Keep a Changelog and this project follows Semantic Versioning.

## [0.2.0] - 2026-04-15

### Changed

- Reworked the repository into a standard Codex skill layout.
- Added the canonical `vivado-ila-debug/` skill with `SKILL.md`, `agents/openai.yaml`, helper scripts, and references.
- Replaced Claude-specific command files with Codex-oriented workflow instructions.
- Moved Vivado Tcl helpers under the skill and renamed the tagged output protocol to `FPGA_ILA_*`.
- Replaced the Click-based CLI with standard-library helper scripts intended to be called by the skill.

### Added

- Reference docs for CSV structure, AXI analysis, stream analysis, FSM analysis, common errors, and the preserved Arty Z7 VDMA example.
- Comparison and summary helpers for exported ILA CSV files.
- Fixture-based tests for tagged output parsing, `.ltx` discovery, waveform analysis, helper CLI behavior, and skill coverage.

### Removed

- Claude slash-command files as the primary distribution format.
- The old `fpga_claude` package and top-level `tcl/` directory from the published workflow.

## [0.1.0] - 2026-03-30

### Added

- Initial `fpga-claude` CLI, Tcl helpers, and Claude Code command files.
