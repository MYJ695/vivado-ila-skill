# FSM, Reset, And State Analysis Guide

Use this reference when the capture contains state-like signals, reset lines, or clocks.

## Minimum Checks

- List all observed state values.
- Note states that appear once, remain constant, or never change after reset deasserts.
- Measure how long reset stays asserted.
- Flag unexpected toggles on state or reset lines.

## Heuristics

- A state signal that never leaves one value may indicate a stuck FSM or a missing enable.
- A state signal that changes every cycle may be encoded data rather than an FSM.
- If reset is active for the whole capture, protocol findings are probably secondary symptoms.
- If the trigger occurs during reset, ask whether that is intentional before diagnosing downstream logic.

## Follow-Up Suggestions

- Add enable, done, error, and timeout flags for the relevant controller.
- Trigger on the state transition that should precede the failure.
- Compare two captures around reset release if boot sequencing is suspect.
