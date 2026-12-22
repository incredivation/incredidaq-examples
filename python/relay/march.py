"""Energize each of the 24 relays in turn, one at a time.

Hardware: rly-100
Wiring:   none (listen for 24 clicks)
Features: relay
Tasks:    switch-signals, check-hardware
Status:   untested, no RLY-100 was available when this was written

set_mask() switches all 24 relays in one step, so the previous relay
releases at the same moment the next one energizes.

Expected output:
    Relay  1
    Relay  2
    ... (24 lines)
    All released
"""
import time

import incredidaq as iq

with iq.open_relay() as relay:
    for n in range(1, 25):
        relay.set_mask(1 << (n - 1))          # bit 0 is relay 1
        print(f"Relay {n:2d}")
        time.sleep(0.25)
    relay.release_all()
    print("All released")
