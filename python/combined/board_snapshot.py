"""Open all three modules of one DAQ-100 together and print its whole state.

Hardware: daq-100
Wiring:   none
Features: analog-in, analog-out, digital-io
Tasks:    check-hardware, first-steps

open_daq() finds the analog input, analog output and digital I/O modules
that sit on the same board, which matters when several boards are attached.

Expected output:
    Analog inputs:   AIN0 -0.003  AIN1 -0.003 ... (16 values, volts)
    Analog outputs:  AO0 0.00  AO1 0.00  AO2 0.00  AO3 0.00  (monitor, volts)
    Digital lines:   1111111111111111  (line 15 on the left, line 0 on the right)
    Logic voltages:  3.29 V, 3.29 V
"""
import incredidaq as iq

with iq.open_daq() as daq:
    daq.ai.configure(list(range(16)), rate=5)
    volts = daq.ai.read_voltage()
    print("Analog inputs:  ", "  ".join(f"AIN{n} {v:.3f}" for n, v in volts.items()))
    print("Analog outputs: ", "  ".join(f"AO{n} {v:.2f}" for n, v in enumerate(daq.ao.read_back())), " (monitor, volts)")
    print(f"Digital lines:   {daq.dio.read():016b}  (line 15 on the left, line 0 on the right)")
    print("Logic voltages: ", ", ".join(f"{v:.2f} V" for v in daq.dio.get_vcc()))
