"""Show the calibration stored in each module.

Hardware: daq-100 or rly-100
Wiring:   none
Features: device
Tasks:    calibrate, check-hardware

Each module holds three calibration layers, applied one after another:
factory, cert_lab (an accredited lab) and user.  The module applies them
itself, so readings and outputs are already corrected.  A layer that has
never been written shows as "none" and changes nothing.

Expected output:
    ai (30ac4511179f625b)
        factory   none
        cert_lab  none
        user      none
    ...
"""
import incredidaq as iq

for dev in iq.find():
    print(f"{dev.kind} ({dev.serial})")
    cal = dev.calibration()
    for layer in ("factory", "cert_lab", "user"):
        print(f"    {layer:<9} {cal[layer] if cal[layer] is not None else 'none'}")
    dev.close()
