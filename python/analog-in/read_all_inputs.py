"""Read all 16 analog inputs once and print a table.

Hardware: daq-100
Wiring:   optional: voltages on any AIN pins, their ground on AIN_COM
Features: analog-in
Tasks:    measure-voltage

Expected output:
    AIN0   -0.0027 V
    AIN1   -0.0029 V
    ... (16 lines)
"""
import incredidaq as iq

with iq.open_ai() as ai:
    ai.configure(list(range(16)), rate=5)     # all inputs, at least 5 scans per second
    for pin, volts in ai.read_voltage().items():
        print(f"AIN{pin:<3} {volts:8.4f} V")
