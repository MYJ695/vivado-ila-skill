# Example: Arty Z7-20 With AXI VDMA

This is the preserved example context from the upstream repository. Use it only when the user is working on a similar design.

## Context

- Board: Arty Z7-20
- Device family: Zynq-7000
- Example subsystem: HDMI overlay pipeline
- Relevant block: AXI VDMA MM2S and S2MM paths

## Signals Worth Capturing

- `m_axi_mm2s_*`
- `m_axi_s2mm_*`
- `s_axis_s2mm_*`
- `m_axis_mm2s_*`
- `overflow`
- `underflow`
- clock lock indicators such as `locked`

## Example Expectations

- `*_valid` and `*_ready` should handshake regularly once the pipeline is active.
- `underflow` and `overflow` should remain deasserted in the steady state.
- VDMA-side address and stream behavior should match the expected frame cadence.

Do not import these assumptions into unrelated projects. Treat them as one worked example only.
