# AXI Analysis Guide

Use this reference when signal names include patterns like `awvalid`, `awready`, `wvalid`, `wready`, `arvalid`, `arready`, `rvalid`, `rready`, `bvalid`, or `bready`.

## Minimum Checks

- Find each `VALID/READY` pair and count stall cycles where `VALID=1` and `READY=0`.
- Call out the longest continuous stall, not just the total stall count.
- If response signals are present, check whether `BRESP` and `RRESP` stay at OKAY.
- If address signals are present, look for suspicious alignment or unexpected jumps.

## Useful Questions

- Does backpressure appear only before trigger, only after trigger, or throughout the capture?
- Is `VALID` asserted without data movement for multiple cycles?
- Does a write address handshake happen without a corresponding write data handshake?
- Does a read response appear without the expected address phase?

## Follow-Up Suggestions

- Trigger on `*_valid && !*_ready` when isolating backpressure.
- Trigger on `bresp != OKAY` or `rresp != OKAY` when response errors are suspected.
- Add related address, length, and state signals in the next bitstream if the current capture is inconclusive.
