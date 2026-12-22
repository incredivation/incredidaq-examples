"""Record analog inputs to a CSV file for a fixed time.

Hardware: daq-100
Wiring:   optional: voltages on AIN0 and AIN1, their ground on AIN_COM
Features: analog-in
Tasks:    log-data, measure-voltage

Change INPUTS, RATE and SECONDS below.  Open the file in any spreadsheet.

Expected output:
    Recording inputs [0, 1] at 100.0 scans/s for 5 s
    Wrote 500 rows to voltages.csv
"""
import csv

import incredidaq as iq

INPUTS = [0, 1]
RATE = 100          # scans per second wanted; the module picks the nearest step at or above
SECONDS = 5
FILENAME = "voltages.csv"

with iq.open_ai() as ai:
    period = ai.configure(INPUTS, rate=RATE)
    print(f"Recording inputs {INPUTS} at {1 / period:.1f} scans/s for {SECONDS} s")
    rows = 0
    with open(FILENAME, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["seconds"] + [f"AIN{i}" for i in INPUTS])
        for scan in ai.stream():
            if scan.time >= SECONDS:
                break
            out.writerow([f"{scan.time:.5f}"] + [f"{scan.volts[i]:.6f}" for i in INPUTS])
            rows += 1
    print(f"Wrote {rows} rows to {FILENAME}")
