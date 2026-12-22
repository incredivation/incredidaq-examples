"""Sweep an analog output and measure it with an analog input.

Hardware: daq-100, pod
Wiring:   pod on its loopback side (AO0 to AIN9, AO1 to AIN8)
Features: analog-out, analog-in
Tasks:    self-test, generate-voltage, measure-voltage

AO1 is held at 0 V and used as the reference, and the input is measured
differentially (AIN9 minus AIN8), because the pod does not connect AIN_COM.
Without a pod, wire AO0 to AIN9 and AO1 to AIN8 for the same result.

Expected output:
      set    measured     error
    -10.0   -10.0591   -59.1 mV
     -8.0    -8.0493   -49.3 mV
    ... (11 lines)
    Largest error: 59.1 mV
(from a board with no calibration stored; a calibrated board reads closer)
"""
import time

import incredidaq as iq

VOLTAGES = [-10, -8, -6, -4, -2, 0, 2, 4, 6, 8, 10]

with iq.open_daq() as daq:
    daq.ai.configure([(9, 8)], rate=20)       # AIN9 minus AIN8 = AO0 minus AO1
    daq.ao.write_all(0)
    worst = 0.0
    print("  set    measured     error")
    for volts in VOLTAGES:
        daq.ao.write(0, volts)
        time.sleep(0.1)                       # let the output settle
        measured = daq.ai.read_voltage(9)
        error = measured - volts
        worst = max(worst, abs(error))
        print(f"{volts:5.1f}  {measured:9.4f}  {error * 1000:6.1f} mV")
    daq.ao.write_all(0)
    print(f"Largest error: {worst * 1000:.1f} mV")
