"""Set analog output 0 to 2.5 V.

Hardware: daq-100
Wiring:   optional: a voltmeter between AO0 and ground
Features: analog-out
Tasks:    first-steps, generate-voltage

The output stays at 2.5 V after the script ends.  Run it again with a
different number, or power-cycle the board, to change it.

Expected output:
    Output 0 set to 2.5 V
"""
import incredidaq as iq

ao = iq.open_ao()
ao.write(0, 2.5)                  # output number, volts (-12 to +12)
print("Output 0 set to 2.5 V")
ao.close()
