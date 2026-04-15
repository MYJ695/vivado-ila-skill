# Changelog

All notable changes to this project are documented here.

The format is based on Keep a Changelog and this project follows Semantic Versioning.

## [0.2.0] - 2026-04-15

### Changed

- Reorganized the repository around the standalone `vivado-ila-debug/` Codex skill.
- Consolidated helper scripts, Tcl resources, and references under the skill directory.
- Standardized the tagged output protocol as `FPGA_ILA_*`.
- Simplified the command-line helper flow for direct use from Codex or the terminal.

### Added

- Reference docs for CSV structure, AXI analysis, stream analysis, FSM analysis, common errors, and a board-specific Arty Z7 VDMA note.
- Comparison and summary helpers for exported ILA CSV files.
- Fixture-based tests for tagged output parsing, `.ltx` discovery, waveform analysis, helper CLI behavior, and skill coverage.

## [0.1.0] - 2026-03-30

### Added

- Initial release of the Vivado ILA helper scripts, Tcl automation, and analysis workflow.
