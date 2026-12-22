"""One-command pass/fail test of a DAQ-100 using the pod.

Hardware: daq-100, pod
Wiring:   pod on its loopback side
Features: analog-in, analog-out, digital-io, accessories
Tasks:    self-test, check-hardware

Checks, in order: the pod's ID chip, module temperatures and supply rails,
every analog output against an analog input, every digital line that is
looped to another line, and every digital line that is looped to an analog
input.  Exits with status 1 if anything fails.  Outputs are returned to 0 V
and digital lines to inputs at the end.

Expected output:
    PASS  pod ID chip found (2d4f5e19560000b0)
    PASS  ai temperature 35.0 C
    ... (39 lines)
    All 39 checks passed
"""
import sys
import time

import incredidaq as iq

# Pod loopback wiring (see docs/wiring.md)
AO_TO_AIN = {0: 9, 1: 8, 2: 13, 3: 12}            # each output reaches this input
AO_REFERENCE = {0: 1, 1: 0, 2: 3, 3: 2}           # the output used as its 0 V reference
DIO_PAIRS = [(1, 2), (3, 4), (7, 8), (9, 10)]     # lines joined together
DIO_TO_AIN = {0: 6, 5: 7, 6: 5, 11: 4, 12: 2, 13: 3, 14: 1, 15: 0}
DIO_AIN_PAIRS = [(0, 5), (6, 11), (12, 13), (14, 15)]

AI_RAILS = {"+1v1": 1.1, "+1v25": 1.25, "+2v5": 2.8, "+5v": 5.0, "+15v": 15.0, "-2v5": -2.5, "-15v": -15.0}
AO_TOLERANCE = 0.15       # volts; wide enough for a board with no calibration stored
LOGIC_VOLTS = 3.3

failures = 0
checks = 0


def check(ok, text):
    global failures, checks
    checks += 1
    failures += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {text}")


with iq.open_daq() as daq:
    ai, ao, dio = daq.ai, daq.ao, daq.dio

    rom = ao.onewire_read_rom()
    check(rom is not None, f"pod ID chip found ({rom.hex()})" if rom else "pod ID chip not found: is the pod attached?")

    for module in daq.modules:
        temp = module.temperature()
        check(10 < temp < 70, f"{module.kind} temperature {temp:.1f} C")
    for name, volts in ai.rails().items():
        nominal = AI_RAILS[name]
        check(abs(volts - nominal) <= abs(nominal) * 0.05, f"ai rail {name} = {volts:.3f} V")

    # Analog outputs, each measured against its neighbour held at 0 V.
    dio.all_inputs()
    ao.write_all(0)
    ai.configure([(AO_TO_AIN[n], AO_TO_AIN[AO_REFERENCE[n]]) for n in (0, 2)] +
                 [(AO_TO_AIN[n], AO_TO_AIN[AO_REFERENCE[n]]) for n in (1, 3)], rate=20)
    for output in range(4):
        for volts in (-10.0, 0.0, 10.0):
            ao.write_all(0)
            ao.write(output, volts)
            time.sleep(0.1)
            measured = ai.read_voltage(AO_TO_AIN[output])
            check(abs(measured - volts) < AO_TOLERANCE, f"AO{output} set {volts:+.0f} V, measured {measured:+.3f} V")
    ao.write_all(0)

    # Digital lines joined in pairs: drive one, read both.
    dio.set_vcc(LOGIC_VOLTS)
    time.sleep(0.5)
    for a, b in DIO_PAIRS:
        for driver, listener in ((a, b), (b, a)):
            dio.write_line(driver, True)
            time.sleep(0.02)
            high = dio.read_line(listener)
            dio.write_line(driver, False)
            time.sleep(0.02)
            low = dio.read_line(listener)
            dio.set_input(driver)
            check(high and not low, f"DIO{driver} drives DIO{listener}")

    # Digital lines wired to analog inputs: one high, its neighbour low, measure the difference.
    ai.configure([(DIO_TO_AIN[a], DIO_TO_AIN[b]) for a, b in DIO_AIN_PAIRS], rate=20)
    for a, b in DIO_AIN_PAIRS:
        for high_line, low_line, sign in ((a, b, 1), (b, a, -1)):
            dio.write_line(low_line, False)
            dio.write_line(high_line, True)
            time.sleep(0.05)
            measured = sign * ai.read_voltage(DIO_TO_AIN[a])
            check(abs(measured - LOGIC_VOLTS) < 0.2, f"DIO{high_line} high = {measured:.3f} V")
        dio.set_input(a)
        dio.set_input(b)
    dio.all_inputs()

print(f"All {checks} checks passed" if not failures else f"{failures} of {checks} checks FAILED")
sys.exit(1 if failures else 0)
