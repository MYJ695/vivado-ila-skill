# Vivado ILA CSV Format

Use this reference when the user provides a CSV or when the helper script exported a capture.

## Layout

- Row 0: signal names
  - Column 0 is usually `Sample in Buffer`
  - Column 1 is usually `TRIGGER`
  - Column 2 and beyond are probe names
- Row 1: radix information such as `Hex`, `Binary`, `Unsigned`, or `Signed`
- Row 2 and beyond: sample data

## Practical Notes

- The trigger row is marked with `1` in the `TRIGGER` column.
- Sample numbers may not start at `0`.
- Hex values usually do not include the `0x` prefix.
- Binary values are shown MSB first.
- Vivado exports one CSV per ILA core capture.

## What To Pull Out

- Sample count
- Trigger sample index
- Signal list and rough widths
- Constant signals
- Transitions and first notable change after trigger
- Any obvious all-`X` or all-zero patterns
