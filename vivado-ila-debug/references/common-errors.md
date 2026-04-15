# Common Errors

Use this reference when the helper script fails or when Vivado returns no useful data.

## `hw_server not reachable`

Likely causes:

- `hw_server` is not running
- wrong host or port
- USB-JTAG cable is disconnected

Suggested guidance:

- start `hw_server`
- verify the address
- confirm board power and USB connectivity

## No `.ltx` file found

Likely causes:

- implementation has not completed
- the `.xpr` path points to the wrong project
- the `.ltx` file lives outside the default implementation folders

Suggested guidance:

- run implementation or bitstream generation
- pass `--ltx` explicitly
- explain that signal names may be unavailable without the probe file

## No ILA cores found

Likely causes:

- bitstream does not include debug instrumentation
- the wrong device is selected
- probes were not loaded

Suggested guidance:

- confirm the programmed bitstream
- regenerate the design with an ILA core
- verify the `.ltx` matches the programmed bitstream

## Trigger timeout

Likely causes:

- configured condition never occurs
- firmware or stimulus is not running
- wrong ILA selected

Suggested guidance:

- retry with `--trigger immediate`
- shorten the debug loop by triggering on an earlier event
- confirm the event under test actually happens in hardware

## CSV parse failure

Likely causes:

- file is empty or truncated
- not a Vivado ILA CSV
- the path points to the wrong file

Suggested guidance:

- regenerate the capture
- confirm the CSV starts with `Sample in Buffer,TRIGGER,...`
- inspect whether Vivado exported multiple CSVs for different ILAs
