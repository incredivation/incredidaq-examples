"""Read the EEPROM of the ID chip in a plugged-in accessory.

Hardware: daq-100, pod
Wiring:   an accessory with a DS2431 ID chip, such as the pod
Features: accessories, analog-out
Tasks:    identify-accessory

A DS2431 holds 128 bytes that an accessory can use to describe itself
(type, revision, serial number, calibration).  This reads them; it does not
write.  0xCC addresses the only chip on the bus (Skip ROM) and 0xF0 reads
memory from the two-byte address that follows.

Expected output:
    Accessory ID: 2d4f5e19560000b0 (DS2431)
    00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
    ... (8 lines; the loopback pod holds the text "Loop back" at 0x50)
"""
import incredidaq as iq

with iq.open_ao() as ao:
    rom = ao.onewire_read_rom()
    if rom is None:
        raise SystemExit("No accessory found")
    kind = "DS2431" if rom[0] == 0x2D else f"family 0x{rom[0]:02X}, not a DS2431"
    print(f"Accessory ID: {rom.hex()} ({kind})")
    if rom[0] == 0x2D:
        present, memory = ao.onewire(bytes([0xCC, 0xF0, 0x00, 0x00]), rx_len=128)
        for offset in range(0, len(memory), 16):
            print(f"{offset:02x}: {memory[offset:offset + 16].hex(' ')}")
