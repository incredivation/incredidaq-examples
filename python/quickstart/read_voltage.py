"""Read one voltage from analog input 0.

Hardware: daq-100
Wiring:   optional: a voltage between -25 V and +25 V on AIN0, its ground on AIN_COM
Features: analog-in
Tasks:    first-steps, measure-voltage

Expected output:
    Input 0: -0.0029 V
"""
import incredidaq as iq

ai = iq.open_ai()
ai.configure([0])                 # measure input 0 against AIN_COM
print(f"Input 0: {ai.read_voltage(0):.4f} V")
ai.close()
