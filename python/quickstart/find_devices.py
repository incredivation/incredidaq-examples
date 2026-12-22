"""List every Incredivation device that is plugged in.

Hardware: daq-100 or rly-100
Wiring:   none
Features: device
Tasks:    first-steps, check-hardware

Expected output:
    ai     serial 30ac4511179f625b  firmware 3  USB 16-3.4.1.2
    ao     serial bba7a5cc1a95ba82  firmware 3  USB 16-3.4.1.1
    dio    serial ff01b374ac73c46b  firmware 3  USB 16-3.4.1.3
"""
import incredidaq as iq

devices = iq.find()
if not devices:
    print("No devices found. Check the USB cable and that no other program has them open.")
for dev in devices:
    info = dev.info()
    print(f"{dev.kind:<6} serial {info['serial']}  firmware {info['firmware_version']}  USB {dev.location}")
    dev.close()
