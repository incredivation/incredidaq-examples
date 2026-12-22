"""Blink digital line 0 five times at 3.3 V logic.

Hardware: daq-100
Wiring:   optional: an LED and resistor from DIO0 to ground
Features: digital-io
Tasks:    first-steps, control-digital

Expected output:
    line 0 high
    line 0 low
    ... (five times)
"""
import time

import incredidaq as iq

dio = iq.open_dio()
dio.set_vcc(3.3)                  # logic level for both banks
for _ in range(5):
    dio.write_line(0, True)       # makes line 0 an output and drives it high
    print("line 0 high")
    time.sleep(0.5)
    dio.write_line(0, False)
    print("line 0 low")
    time.sleep(0.5)
dio.set_input(0)                  # stop driving the line
dio.close()
