"""Check every digital line by driving it and reading back itself and its looped partner.

Hardware: daq-100, pod
Wiring:   pod on its loopback side (DIO1-DIO2, DIO3-DIO4, DIO7-DIO8, DIO9-DIO10 joined)
Features: digital-io
Tasks:    self-test, control-digital, read-digital

Only one line is driven at a time, so joined lines never fight each other.
A line passes when it and its partner follow both a high and a low, and no
other line does.  Lines 7-8 cross from bank 0 to bank 1, which is why both
banks are set to the same logic voltage.

Expected output:
    DIO0   PASS
    DIO1   PASS  (DIO2 follows)
    ... (16 lines)
    16 of 16 lines passed
"""
import sys
import time

import incredidaq as iq

PARTNER = {1: 2, 2: 1, 3: 4, 4: 3, 7: 8, 8: 7, 9: 10, 10: 9}

with iq.open_dio() as dio:
    dio.set_vcc(3.3)
    dio.all_inputs()
    time.sleep(0.5)
    passed = 0
    for line in range(16):
        dio.write_line(line, True)
        time.sleep(0.02)
        when_high = dio.read()
        dio.write_line(line, False)
        time.sleep(0.02)
        when_low = dio.read()
        dio.set_input(line)
        followers = when_high & ~when_low & 0xFFFF      # lines that were high, then low
        expected = 1 << line | (1 << PARTNER[line] if line in PARTNER else 0)
        ok = followers == expected
        passed += ok
        note = f"  (DIO{PARTNER[line]} follows)" if line in PARTNER and ok else ""
        if not ok:
            note = f"  expected lines 0x{expected:04X} to follow, saw 0x{followers:04X}"
        print(f"DIO{line:<3} {'PASS' if ok else 'FAIL'}{note}")
    print(f"{passed} of 16 lines passed")
sys.exit(0 if passed == 16 else 1)
