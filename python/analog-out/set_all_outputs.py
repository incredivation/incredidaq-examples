"""Set all four analog outputs, each to its own voltage, at the same instant.

Hardware: daq-100
Wiring:   optional: a voltmeter on AO0 to AO3
Features: analog-out
Tasks:    generate-voltage

Outputs stay where they are set after the script ends.

Expected output:
    AO0 = 1.0 V, AO1 = -1.0 V, AO2 = 5.0 V, AO3 = -5.0 V
"""
import incredidaq as iq

with iq.open_ao() as ao:
    ao.write({0: 1.0, 1: -1.0, 2: 5.0, 3: -5.0})    # {output: volts}
    print("AO0 = 1.0 V, AO1 = -1.0 V, AO2 = 5.0 V, AO3 = -5.0 V")
    # ao.write_all(0) returns every output to 0 V
