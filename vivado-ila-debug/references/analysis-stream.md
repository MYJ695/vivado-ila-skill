# Stream And Video Analysis Guide

Use this reference when the capture includes `tvalid`, `tready`, `tlast`, `tuser`, frame counters, line counters, or video timing flags.

## Minimum Checks

- Count `tvalid/tready` stalls.
- Check whether `tlast` appears at a regular cadence.
- Check whether `tuser` or start-of-frame markers align with the expected frame boundary.
- Look for underflow, overflow, or dropped-packet flags.

## Common Failure Patterns

- `tvalid` stays high while `tready` stays low for many cycles: downstream backpressure.
- `tlast` never appears: line or packet boundary is missing.
- `tuser` appears in the wrong place: frame alignment issue.
- Data toggles but control does not: control path bug or probe selection issue.

## Follow-Up Suggestions

- Add source-side and sink-side stream interfaces in the same capture.
- Trigger on error flags or on the first assertion of `tuser`.
- Compare a known-good frame capture against the failing run to isolate where cadence changes.
