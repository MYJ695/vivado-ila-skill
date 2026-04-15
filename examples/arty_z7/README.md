# Arty Z7-20 Example

This example preserves the original demo context from the upstream repository: an Arty Z7-20 design using an ILA around an AXI VDMA path in an HDMI overlay pipeline.

The example is no longer the default product workflow. It exists as a concrete reference for adapting the general-purpose `vivado-ila-debug` skill to a real board and subsystem.

## Suggested Flow

1. Install the skill from the repository root as described in the main [README](../../README.md).
2. Program the FPGA and make sure `hw_server` is running.
3. Use the helper script to inspect available ILAs:

```bash
python ../../vivado-ila-debug/scripts/vivado_ila_debug_cli.py list-ilas --project ./MyProject.xpr
```

4. Capture a waveform:

```bash
python ../../vivado-ila-debug/scripts/vivado_ila_debug_cli.py capture --project ./MyProject.xpr --out ./captures/mm2s.csv
```

5. Analyze or compare captures:

```bash
python ../../vivado-ila-debug/scripts/vivado_ila_debug_cli.py summarize ./captures/mm2s.csv
python ../../vivado-ila-debug/scripts/vivado_ila_debug_cli.py compare ./captures/golden.csv ./captures/mm2s.csv
```

## Arty-Specific Notes

- The PS and PL are separate. ILA captures PL-side signals only.
- When using `.xpr`, the helper script will try to auto-discover the `.ltx` file under the implementation outputs.
- The board-specific signal naming and expectations should be supplied to Codex in the prompt; they are not built into the skill.
