"""Identify the accessory plugged into the DAQ-100 by its 1-Wire ID chip.

Hardware: daq-100
Wiring:   optional: an accessory with an ID chip (for example the pod)
Features: accessories, analog-out
Tasks:    identify-accessory

Accessories carry a 1-Wire chip with a unique 64-bit ID.  The bus belongs to
the analog output module.  Byte 0 of the ID is the chip family (0x2D is a
DS2431 EEPROM) and byte 7 is a checksum.

Expected output (nothing attached):
    No accessory found

Expected output (accessory attached):
    Accessory ID: 2d001122334455c7  family 0x2D  checksum ok
"""
import incredidaq as iq


def crc8(data):
    """Dallas/Maxim 1-Wire CRC-8."""
    crc = 0
    for byte in data:
        for _ in range(8):
            mix = (crc ^ byte) & 1
            crc >>= 1
            if mix:
                crc ^= 0x8C
            byte >>= 1
    return crc


with iq.open_ao() as ao:
    rom = ao.onewire_read_rom()
    if rom is None:
        print("No accessory found")
    else:
        ok = "ok" if crc8(rom[:7]) == rom[7] else "BAD"
        print(f"Accessory ID: {rom.hex()}  family 0x{rom[0]:02X}  checksum {ok}")
