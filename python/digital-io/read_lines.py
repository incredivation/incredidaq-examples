"""Read all 16 digital lines and show which are inputs and which are outputs.

Hardware: daq-100
Wiring:   optional: logic signals on any DIO pins
Features: digital-io
Tasks:    read-digital

An unconnected input can read either level.

Expected output:
    DIO0   input   high
    DIO1   input   high
    ... (16 lines)
"""
import incredidaq as iq

with iq.open_dio() as dio:
    levels = dio.read()              # bit n = level on line n
    outputs = dio.directions()       # bit n set = line n is an output
    for line in range(16):
        direction = "output" if outputs >> line & 1 else "input "
        level = "high" if levels >> line & 1 else "low"
        print(f"DIO{line:<3} {direction}  {level}")
