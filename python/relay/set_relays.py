"""Energize, release and query relays by number.

Hardware: rly-100
Wiring:   none
Features: relay
Tasks:    switch-signals
Status:   untested, no RLY-100 was available when this was written

Expected output:
    Energized 1, 2 and 24: state 0x800003
    Relay 2 energized? True
    Released 2: state 0x800001
    All released
"""
import incredidaq as iq

with iq.open_relay() as relay:
    relay.energize(1, 2, 24)                  # others keep their state
    print(f"Energized 1, 2 and 24: state 0x{relay.get_mask():06X}")
    print("Relay 2 energized?", relay.is_energized(2))
    relay.release(2)
    print(f"Released 2: state 0x{relay.get_mask():06X}")
    relay.release_all()
    print("All released")
