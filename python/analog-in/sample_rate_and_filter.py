"""See how sample rate and filter choice trade speed against noise.

Hardware: daq-100
Wiring:   optional: a steady voltage on AIN0 (an unconnected input also works)
Features: analog-in
Tasks:    measure-voltage, tune-measurement

The module offers fixed rate steps.  configure(rate=...) picks the slowest
step that reaches the rate you ask for and returns the real scan period.
Slower rates average more and give quieter readings.  "sinc3" rejects mains
hum better than "sinc5" at low rates.

Expected output:
    filter  asked    actual    noise (std dev)
    sinc5      10      10.0      5.2 uV
    sinc5     100     100.0     10.5 uV
    ... (8 lines)
"""
import statistics

import incredidaq as iq

with iq.open_ai() as ai:
    print("filter  asked    actual    noise (std dev)")
    for filt in ("sinc5", "sinc3"):
        for rate in (10, 100, 1000, 10000):
            period = ai.configure([0], rate=rate, filter=filt)
            values = [scan.volts[0] for scan in ai.read(50)]
            noise = statistics.stdev(values)
            print(f"{filt}  {rate:>6}  {1 / period:>8.1f}  {noise * 1e6:>7.1f} uV")
