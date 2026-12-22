"""Read the output monitor: voltage at each output pin and current drawn from it.

Hardware: daq-100
Wiring:   optional: a load (for example 1 kOhm) from AO0 to ground to see current
Features: analog-out
Tasks:    generate-voltage, check-hardware

The monitor is a coarse built-in check, good to a few tens of millivolts once
the module holds a calibration for it.  With no calibration stored it reads
low (about 0.87 x the output minus 1.2 V).  With nothing connected the
current reading still shows the board's own draw of about 0.07 mA per volt.
Use an analog input for accurate voltage readings.

Expected output:
    AO0  monitor   x.xxx V   x.xx mA
    ... (4 lines)
"""
import time

import incredidaq as iq

with iq.open_ao() as ao:
    ao.write_all(5.0)
    time.sleep(0.2)                           # let the outputs and monitor settle
    for n, (volts, amps) in enumerate(zip(ao.read_back(), ao.read_current())):
        print(f"AO{n}  monitor {volts:7.3f} V  {amps * 1000:6.2f} mA")
    ao.write_all(0)
