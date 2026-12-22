"""Measure the voltage between two input pins (differential).

Hardware: daq-100
Wiring:   signal + on AIN0, signal - on AIN1 (unconnected pins give meaningless readings)
Features: analog-in
Tasks:    measure-voltage

A differential input reads pin A minus pin B and ignores what both pins have
in common, so it needs no connection to AIN_COM.  Use it for sensors with two
output wires, for measuring across a shunt resistor, and whenever the signal
ground is not the same as the DAQ ground.  Each pin must still stay within
+/-25 V of the DAQ ground.

A differential input is reported under its positive pin number.

Expected output:
    AIN0 - AIN1: 1.50012 V
    AIN2 - AIN3: 0.00008 V
(with a 1.5 V cell across AIN0 and AIN1, and AIN2 shorted to AIN3)
"""
import incredidaq as iq

with iq.open_ai() as ai:
    ai.configure([(0, 1), (2, 3)], rate=10)   # (positive pin, negative pin)
    volts = ai.read_voltage()
    print(f"AIN0 - AIN1: {volts[0]:.5f} V")
    print(f"AIN2 - AIN3: {volts[2]:.5f} V")
