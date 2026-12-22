# Wiring

## Signal names used in the examples

| Name | Meaning |
|---|---|
| AIN0 to AIN15 | analog inputs |
| AIN_COM | reference pin for single-ended analog inputs |
| AO0 to AO3 | analog outputs |
| DIO0 to DIO15 | digital lines; DIO0-7 are bank 0, DIO8-15 are bank 1 |

Limits: analog inputs +/-25 V, analog outputs +/-12 V, digital lines 1.2 V to
5.5 V logic set per bank.

## DAQ-100 pod, loopback side

The pod connects outputs back to inputs so a board can test itself.

| From | To |
|---|---|
| AO0 | AIN9 and AIN11 |
| AO1 | AIN8 and AIN10 |
| AO2 | AIN13 and AIN15 |
| AO3 | AIN12 and AIN14 |
| DIO0 | AIN6 |
| DIO5 | AIN7 |
| DIO6 | AIN5 |
| DIO11 | AIN4 |
| DIO12 | AIN2 |
| DIO13 | AIN3 |
| DIO14 | AIN1 |
| DIO15 | AIN0 |
| DIO1 | DIO2 |
| DIO3 | DIO4 |
| DIO7 | DIO8 |
| DIO9 | DIO10 |

The pod leaves AIN_COM unconnected, so single-ended readings share an unknown
offset. Measure differentially on the pod, for example `(9, 8)` for AO0 minus
AO1, or against a digital line driven low.

Every row of this table is exercised by `python/combined/self_test.py`.
The pod's ID chip is a DS2431 on the analog output module's 1-Wire bus.
