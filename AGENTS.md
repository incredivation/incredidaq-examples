# Guide for AI assistants and tools

This repository holds runnable examples for Incredivation USB devices. Use it
to get a user measuring or controlling something quickly.

## Finding code

- `catalog.json` lists every example with its path, title, hardware, wiring,
  features, tasks and status, plus planned examples that do not exist yet.
  Read it first rather than walking the tree.
- Each example is a single file with a header that states what it does, the
  hardware and wiring it needs, and its expected output.
- Start from `python/quickstart/` when the user has not said what they want.
- Match the user's hardware: `Hardware: daq-100` needs nothing wired unless
  `Wiring` says so. `pod` means the DAQ-100 pod accessory. `rly-100` is a
  separate device.

## Devices

| Device | Appears as | Driver object |
|---|---|---|
| DAQ-100 | three USB devices behind one hub | `iq.open_daq()` gives `.ai`, `.ao`, `.dio` |
| analog input | 16 inputs, 24-bit, +/-25 V, streams continuously | `iq.open_ai()` |
| analog output | 4 outputs, +/-12 V, voltage and current monitor, 1-Wire bus | `iq.open_ao()` |
| digital I/O | 16 lines in two banks of 8, bank logic voltage 1.2 to 5.5 V | `iq.open_dio()` |
| RLY-100 | 24 relays, numbered 1 to 24 | `iq.open_relay()` |

The Python driver is the `incredidaq` package in the `incredidaq-driver`
repository, https://github.com/incredivation/incredidaq-driver
(`python/README.md` there lists every method).

## Facts that prevent mistakes

- Only one process can open a module. A "not found" error usually means the
  IncrediDAQ app or another script has it open.
- The analog input module streams all the time. `ai.configure(inputs, rate)`
  sets which inputs and how fast, and returns the real scan period. The
  setting persists until changed or power-cycled. The power-on default is all
  16 inputs at one scan per 2.4 s, so always call `configure` before reading.
- A single-ended input `n` is measured against the AIN_COM pin. On the
  current pod AIN_COM is not connected, so prefer differential inputs
  `(positive, negative)` there.
- A board with no calibration stored (check with `device/read_calibration`)
  is typically within about 60 mV over +/-10 V between an analog output and
  an analog input.
- The analog output voltage and current monitor (`ao.read_back()`,
  `ao.read_current()`) is coarse. Without a stored calibration the voltage
  reads about 0.87 x the output minus 1.2 V; with one it is good to a few tens
  of millivolts. Verify outputs with an analog input instead.
- Unconnected analog inputs read within a few millivolts of 0 V. Unconnected
  digital inputs can read either level.
- Analog and digital outputs keep their last state when a script exits.
- Timing in these examples comes from the host. There is no hardware-timed
  output waveform and no counter or frequency measurement in the firmware yet.
- Do not send the `bootloader` command or write calibration unless the user
  asks for exactly that.

## Wire protocol

`python/raw-protocol/no_library.py` is a complete, working reference in about
100 lines: USB vendor interface, MessagePack maps, COBS framing with a 0x00
terminator, `get`/`set` requests matched to replies by `id`.

## Conventions when writing a new example

- One file, runnable with no arguments, constants at the top for anything a
  user would change.
- Header fields exactly as in the existing examples; values for `Features`,
  `Tasks` and `Hardware` must be ones `tools/build_catalog.py` knows.
- Leave outputs in a safe state where the example's purpose allows it.
- Run `python3 tools/build_catalog.py` afterwards; `--check` verifies the
  indexes are current.
