"""Print temperature and internal supply voltages of every attached module.

Hardware: daq-100 or rly-100
Wiring:   none
Features: device
Tasks:    check-hardware

Expected output:
    ai (30ac4511179f625b): 32.7 C
        +15v    14.813 V
        ... (7 rails)
    ao (bba7a5cc1a95ba82): 49.5 C
    dio (ff01b374ac73c46b): 32.2 C
"""
import incredidaq as iq

for dev in iq.find():
    print(f"{dev.kind} ({dev.serial}): {dev.temperature():.1f} C")
    for name, volts in dev.rails().items():
        print(f"    {name:<6} {volts:7.3f} V")
    dev.close()
