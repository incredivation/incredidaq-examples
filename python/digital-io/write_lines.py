"""Drive several digital lines at once and leave the others untouched.

Hardware: daq-100
Wiring:   optional: LEDs or a logic probe on DIO0 to DIO7
Features: digital-io
Tasks:    control-digital

write(levels, mask) changes only the lines whose bit is set in mask, and
makes those lines outputs.  Lines 8 to 15 are not touched here.

Expected output:
    Lines 0-7 driven to 0b10100101, read back 0b10100101
    Lines 0-3 changed to 0b1111, lines 0-7 now 0b10101111
    All lines are inputs again
"""
import incredidaq as iq

with iq.open_dio() as dio:
    dio.set_vcc(3.3)
    dio.write(0b10100101, mask=0x00FF)        # lines 0-7
    print(f"Lines 0-7 driven to 0b10100101, read back 0b{dio.read() & 0xFF:08b}")
    dio.write(0b1111, mask=0x000F)            # only lines 0-3; 4-7 keep their levels
    print(f"Lines 0-3 changed to 0b1111, lines 0-7 now 0b{dio.read() & 0xFF:08b}")
    dio.all_inputs()
    print("All lines are inputs again")
