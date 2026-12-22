"""Ramp analog output 0 from 0 V to 5 V and back in small steps.

Hardware: daq-100
Wiring:   optional: a voltmeter or oscilloscope on AO0
Features: analog-out
Tasks:    generate-voltage

Timing comes from the computer (time.sleep), so steps land within a few
milliseconds of where they should.  That is fine for slow sweeps; it is not
a waveform generator.

Expected output:
    Ramping AO0 0 V -> 5 V -> 0 V in 0.1 V steps
    Done, AO0 back at 0 V
"""
import time

import incredidaq as iq

STEP_VOLTS = 0.1
STEP_SECONDS = 0.02

with iq.open_ao() as ao:
    print(f"Ramping AO0 0 V -> 5 V -> 0 V in {STEP_VOLTS} V steps")
    steps = [i * STEP_VOLTS for i in range(51)]
    for volts in steps + steps[::-1]:
        ao.write(0, volts)
        time.sleep(STEP_SECONDS)
    print("Done, AO0 back at 0 V")
