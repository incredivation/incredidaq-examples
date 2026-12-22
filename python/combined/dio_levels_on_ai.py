"""Measure the real output voltage of a digital line at several logic voltages.

Hardware: daq-100, pod
Wiring:   pod on its loopback side (DIO5 to AIN7, DIO0 to AIN6)
Features: digital-io, analog-in
Tasks:    self-test, match-logic-levels, measure-voltage

DIO0 is driven low as the reference and DIO5 is driven high, then low.  The
analog input measures AIN7 minus AIN6, which is DIO5 minus DIO0.

Expected output:
    logic   supply   high level   low level
    1.8 V   1.78 V     1.781 V    -0.004 V
    3.3 V   3.29 V     3.297 V    -0.004 V
    5.0 V   5.00 V     5.003 V    -0.004 V
"""
import time

import incredidaq as iq

with iq.open_daq() as daq:
    ai, dio = daq.ai, daq.dio
    ai.configure([(7, 6)], rate=20)           # AIN7 minus AIN6 = DIO5 minus DIO0
    dio.all_inputs()
    print("logic   supply   high level   low level")
    for vcc in (1.8, 3.3, 5.0):
        dio.set_vcc(vcc, bank=0)              # DIO0 and DIO5 are both in bank 0
        time.sleep(0.5)                       # the supply takes a moment to settle
        dio.write_line(0, False)
        dio.write_line(5, True)
        time.sleep(0.05)
        high = ai.read_voltage(7)
        dio.write_line(5, False)
        time.sleep(0.05)
        low = ai.read_voltage(7)
        print(f"{vcc:.1f} V   {dio.get_vcc()[0]:.2f} V   {high:7.3f} V   {low:7.3f} V")
    dio.all_inputs()
    dio.set_vcc(3.3)
