"""Energize relay 1 for one second, then release it.

Hardware: rly-100
Wiring:   none (you will hear the relay click)
Features: relay
Tasks:    first-steps, switch-signals
Status:   untested, no RLY-100 was available when this was written

Expected output:
    Relay 1 energized
    Relay 1 released
"""
import time

import incredidaq as iq

relay = iq.open_relay()
relay.energize(1)                 # relays are numbered 1 to 24
print("Relay 1 energized")
time.sleep(1)
relay.release(1)
print("Relay 1 released")
relay.close()
