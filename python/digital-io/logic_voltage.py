"""Set the logic voltage of each bank of digital lines.

Hardware: daq-100
Wiring:   none
Features: digital-io
Tasks:    control-digital, match-logic-levels

Bank 0 powers lines 0-7 and bank 1 powers lines 8-15.  Each can be anywhere
from 1.2 V to 5.5 V, so the DAQ can talk to 1.8 V, 3.3 V and 5 V logic
without level shifters.  Set the voltage before connecting to a device that
cannot tolerate more.

Expected output:
    Bank 0 (lines 0-7):  1.80 V
    Bank 1 (lines 8-15): 5.00 V
    Both banks: 3.29 V, 3.29 V
"""
import time

import incredidaq as iq

with iq.open_dio() as dio:
    dio.set_vcc(1.8, bank=0)
    dio.set_vcc(5.0, bank=1)
    time.sleep(0.5)                           # the supplies take a moment to settle
    bank0, bank1 = dio.get_vcc()
    print(f"Bank 0 (lines 0-7):  {bank0:.2f} V")
    print(f"Bank 1 (lines 8-15): {bank1:.2f} V")
    dio.set_vcc(3.3)                          # both banks
    time.sleep(0.5)
    bank0, bank1 = dio.get_vcc()
    print(f"Both banks: {bank0:.2f} V, {bank1:.2f} V")
