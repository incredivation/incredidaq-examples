"""Talk to a module with no driver: just pyusb and msgpack.

Hardware: daq-100 or rly-100
Wiring:   none
Features: raw-protocol, device
Tasks:    understand-protocol, port-to-another-language

Use this as the reference when writing a driver for another language.
The whole protocol is:

  1. Open the USB device with vendor ID 0x2E8A, product ID 0x1077 and claim
     its vendor-class interface (one bulk OUT and one bulk IN endpoint).
  2. A message is a MessagePack map.  COBS-encode it and append a 0x00 byte.
  3. Requests are {"get": [names...], "id": n} or {"set": {name: value}, "id": n}.
  4. The reply carries the same "id".  Its map keys are small integers
     (token numbers) instead of names; TOKENS below lists the ones used here.
  5. The serial number arrives as a 64-bit integer; print it as 16 hex digits.
  6. Packets with no "id" are unsolicited, such as analog input samples.

Needs: pip install pyusb msgpack libusb-package

Expected output:
    hwType 0x10002  firmware 3  serial bba7a5cc1a95ba82
    hwType 0x10001  firmware 3  serial 30ac4511179f625b
    hwType 0x10003  firmware 3  serial ff01b374ac73c46b
"""
import time

import msgpack
import usb.core
import usb.util

try:                                  # libusb bundled for macOS and Windows
    import libusb_package
    BACKEND = libusb_package.get_libusb1_backend()
except ImportError:
    BACKEND = None

# Token numbers used in replies (the full table is in the firmware's tokens.h).
TOKENS = {0: "get", 1: "set", 2: "id", 4: "swVersion", 6: "hwType", 8: "serialNumber"}


def cobs_encode(data):
    out = bytearray()
    for block in data.split(b"\x00"):
        while len(block) >= 254:
            out += b"\xff" + block[:254]
            block = block[254:]
        out.append(len(block) + 1)
        out += block
    return bytes(out)


def cobs_decode(frame):
    out, i = bytearray(), 0
    while i < len(frame):
        code = frame[i]
        out += frame[i + 1:i + code]
        i += code
        if code < 0xFF and i < len(frame):
            out.append(0)
    return bytes(out)


def names(obj):
    """Replace integer token keys with their names, recursively."""
    if isinstance(obj, dict):
        return {TOKENS.get(k, k): names(v) for k, v in obj.items()}
    return obj


def request(ep_out, ep_in, message, timeout=2.0):
    """Send one request and return the reply that carries the same id."""
    ep_out.write(cobs_encode(msgpack.packb(message, use_single_float=True)) + b"\x00")
    buffer = bytearray()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            buffer += ep_in.read(16384, timeout=100).tobytes()
        except usb.core.USBTimeoutError:
            continue
        *frames, rest = bytes(buffer).split(b"\x00")
        buffer = bytearray(rest)
        for frame in frames:
            try:
                reply = names(msgpack.unpackb(cobs_decode(frame), strict_map_key=False))
            except Exception:
                continue                  # a partial frame from before we started reading
            if isinstance(reply, dict) and reply.get("id") == message["id"]:
                return reply
    raise TimeoutError("no reply")


for dev in usb.core.find(find_all=True, idVendor=0x2E8A, idProduct=0x1077, backend=BACKEND):
    # Do not call dev.set_configuration(): the OS has already configured it.
    config = dev.get_active_configuration()
    interface = next(i for i in config if i.bInterfaceClass == 0xFF)
    usb.util.claim_interface(dev, interface.bInterfaceNumber)
    ep_out = next(e for e in interface if usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_OUT)
    ep_in = next(e for e in interface if usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_IN)

    reply = request(ep_out, ep_in, {"get": ["hwType", "swVersion", "serialNumber"], "id": 1})["get"]
    print(f"hwType 0x{reply['hwType']:X}  firmware {reply['swVersion']}  serial {reply['serialNumber']:016x}")
    usb.util.dispose_resources(dev)
