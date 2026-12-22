# incredidaq-examples

Short, runnable programs for the DAQ-100 (analog input, analog output,
digital I/O) and the RLY-100 (24 relays). Every example is one file you can
run as it is and then change.

## Start in one minute (Python)

```bash
git clone https://github.com/incredivation/incredidaq-examples
```

```bash
cd incredidaq-examples
```

```bash
python3 -m pip install "incredidaq @ git+https://github.com/incredivation/incredidaq-driver#subdirectory=python"
```

```bash
python3 python/quickstart/find_devices.py
```

```bash
python3 python/quickstart/read_voltage.py
```

On macOS and Linux the commands are `python3` and `python3 -m pip`. If the
install fails, upgrade pip first (the one that ships with macOS is old):

```bash
python3 -m pip install --upgrade pip
```

On Windows use `python` in place of `python3`.

Close the IncrediDAQ app first: only one program can have a module open.

## Find an example

| I know... | Look in |
|---|---|
| which function I want (analog in, relays, ...) | [python/README.md](python/README.md), or browse the folders |
| what I want to get done | [by-task.md](by-task.md) |
| what hardware I have plugged in | [by-hardware.md](by-hardware.md) |
| I am a program or an AI assistant | [catalog.json](catalog.json) and [AGENTS.md](AGENTS.md) |

Each example lives in exactly one folder. The other pages are indexes that
point to it, so there are no copies to keep in step.

## Layout

```
python/            one folder per language (Python first; others to follow)
  quickstart/      the shortest possible script for each kind of I/O
  analog-in/       measure voltages
  analog-out/      generate voltages
  digital-io/      read and drive logic lines
  relay/           switch and route signals
  device/          identity, health, calibration
  accessories/     1-Wire ID chips and plug-in pods
  combined/        several functions working together
  raw-protocol/    talk to a module without a driver
docs/wiring.md     connector and pod wiring
tools/             the script that builds the indexes
```

Other languages will use the same folders and the same example names, so
`python/analog-in/stream_to_csv.py` and `go/analog-in/stream_to_csv/` do the
same thing.

## Adding an example

1. Copy the nearest existing example into the folder for its main function.
2. Fill in the header: title, `Hardware`, `Wiring`, `Features`, `Tasks`, and
   the expected output.
3. Run `python3 tools/build_catalog.py` to rebuild the indexes.

An example that is planned but cannot be written yet goes in
`tools/planned.json`, so empty folders never appear.

## License

Not open source. Free to use, modify and include in your own software,
including open-source software under permissive licenses, for use with
Incredivation hardware only. See [LICENSE](LICENSE).
