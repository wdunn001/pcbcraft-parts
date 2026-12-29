# Discrete, drivers and memory

Most used parts first within each group. Status is `wanted`, `done` or `blocked` with the reason.

## MOSFETs

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| alpha-omega | AO3400A | SOT-23 | done |
| alpha-omega | AO3401A | SOT-23 | done |
| onsemi | 2N7002 | SOT-23 | done |
| onsemi | BSS138 | SOT-23 | done |
| onsemi | BSS84 | SOT-23 | done |
| diodes | 2N7002K | SOT-23 | done |
| diodes | DMG2305UX | SOT-23 | done |
| diodes | DMG3415U | SOT-23 | done |
| diodes | DMN2041L | SOT-23 | done |
| vishay | SI2302CDS | SOT-23 | done |
| vishay | SI2301CDS | SOT-23 | blocked: datasheet download failed |
| vishay | SI2309CDS | SOT-23 | done |
| infineon | IRLML6402 | SOT-23 | done |
| infineon | IRLML2502 | SOT-23 | done |
| infineon | IRLML6344 | SOT-23 | done |
| infineon | IRLZ44N | TO-220 | done |
| infineon | IRF540N | TO-220 | done |
| alpha-omega | AO4407A | SOIC-8 | done |
| alpha-omega | AO3407A | SOT-23 | done |
| nexperia | PMV16XN | SOT-23 | blocked: datasheet download failed |

## BJTs

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| onsemi | MMBT3904 | SOT-23 | done |
| onsemi | MMBT3906 | SOT-23 | done |
| onsemi | MMBT2222A | SOT-23 | done |
| onsemi | BC847B | SOT-23 | done |
| nexperia | BC857B | SOT-23 | blocked: datasheet download failed; onsemi BC857BLT1G is listed instead |
| onsemi | BC857BLT1G | SOT-23 | done |
| nexperia | BC817-40 | SOT-23 | blocked: datasheet download failed; onsemi BC817-40LT1G is listed instead |
| onsemi | BC817-40LT1G | SOT-23 | done |
| nexperia | BC807-40 | SOT-23 | blocked: datasheet download failed; onsemi BC807-40LT1G is listed instead |
| onsemi | BC807-40LT1G | SOT-23 | done |
| onsemi | PZT2222A | SOT-223 | done |
| onsemi | BCP56 | SOT-223 | done |
| nexperia | BCP53 | SOT-223 | blocked: datasheet download failed; onsemi BCP53-16T1G is listed instead |
| onsemi | BCP53-16T1G | SOT-223 | done |
| diodes | FZT751 | SOT-223 | done |
| diodes | MMDT3904 | SOT-363 | done |

## Diodes and Schottky

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| diodes | 1N4148W | SOD-123 | done |
| diodes | BAT54 | SOT-23 | done |
| diodes | BAT54S | SOT-23 | done |
| diodes | BAT54C | SOT-23 | done |
| diodes | BAV99 | SOT-23 | done |
| diodes | B5819W | SOD-123 | blocked: datasheet download failed |
| diodes | 1N5819HW | SOD-123 | done |
| diodes | B340A | SMA | done |
| vishay | SS14 | SMA | done |
| vishay | SS34 | SMC | done |
| diodes | S1M | SMA | done |
| onsemi | MBR0520L | SOD-123 | done |
| diodes | BZT52C3V3 | SOD-123 | done |
| diodes | BZT52C5V1 | SOD-123 | done |

## TVS and ESD protection

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| littelfuse | SMBJ5.0A | SMB | blocked: datasheet download failed; the Vishay SMBJ5.0A is listed instead |
| vishay | SMBJ5.0A | SMB | done |
| littelfuse | SMBJ24A | SMB | blocked: datasheet download failed; the Vishay SMBJ24A is listed instead |
| vishay | SMBJ24A | SMB | done |
| littelfuse | SMAJ5.0A | SMA | blocked: datasheet download failed; the Vishay SMAJ5.0A is listed instead |
| vishay | SMAJ5.0A | SMA | done |
| littelfuse | SMAJ12A | SMA | blocked: datasheet download failed; the Vishay SMAJ12A is listed instead |
| vishay | SMAJ12A | SMA | done |
| littelfuse | SMCJ24A | SMC | blocked: datasheet download failed; the Vishay SMCJ24A is listed instead |
| vishay | SMCJ24A | SMC | done |
| st | USBLC6-2SC6 | SOT-23-6 | blocked: already derived in parts/stmicroelectronics/usblc6-2sc6 |
| ti | TPD2E001 | SOT-5X3 | blocked: already derived under the interfaces list |
| ti | TPD4E05U06 | USON-10 | blocked: already derived under the power and interfaces lists |
| nexperia | PESD5V0S1BA | SOD-323 | blocked: datasheet download failed |
| littelfuse | SP0503BAHT | SOT-143 | blocked: datasheet download failed |
| semtech | SRV05-4 | SOT-23-6 | blocked: datasheet download failed |

## Gate drivers

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| ti | UCC27517 | SOT-23-5 | done |
| ti | UCC27524 | SOIC-8 | done |
| microchip | TC4427A | SOIC-8 | done |
| microchip | TC4420 | SOIC-8 | done |
| infineon | IR2104S | SOIC-8 | done |
| infineon | IR2110S | SOIC-16W | done |
| infineon | IR2184S | SOIC-8 | blocked: datasheet download failed |
| ti | UCC21520 | SOIC-16W | done |
| ti | DRV8300DRGER | VQFN-24 | done |
| ti | LM5109B | SOIC-8 | done |

## Motor and stepper drivers

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| adi-trinamic | TMC2209-LA | QFN-28 EP | blocked: datasheet download failed |
| adi-trinamic | TMC2130-LA | QFN-36 EP | wanted |
| adi-trinamic | TMC5160A-TA | TQFP-48 EP | wanted |
| allegro | A4988SETTR-T | QFN-28 EP | done |
| ti | DRV8825 | HTSSOP-28 EP | done |
| ti | DRV8833 | HTSSOP-16 EP | done |
| ti | DRV8871 | HSOP-8 EP | done |
| ti | DRV8837 | WSON-8 EP | done |
| ti | DRV8301 | HTSSOP-56 EP | done |
| ti | DRV8313 | HTSSOP-28 EP | done |
| ti | DRV8876 | HTSSOP-16 EP | done |
| st | L298P | PowerSO-20 | wanted |
| st | L293DD | SOIC-20W | done |
| st | L6234PD | PowerSO-20 | wanted |
| toshiba | TB6612FNG | SSOP-24 | blocked: datasheet download failed |
| allegro | A4950ELJTR-T | SOIC-8 EP | done |
| ti | ULN2003A | SOIC-16 | done |
| ti | ULN2803A | SOIC-18W | blocked: datasheet download failed; ULN2803C is listed instead |
| ti | ULN2803C | SOIC-20W | done |

## Logic and level shifting

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| ti | SN74LVC1G00 | SOT-23-5 | done |
| ti | SN74LVC1G04 | SOT-23-5 | done |
| ti | SN74LVC1G08 | SOT-23-5 | done |
| ti | SN74LVC1G14 | SOT-23-5 | done |
| ti | SN74LVC1G17 | SOT-23-5 | done |
| ti | SN74LVC1G32 | SOT-23-5 | done |
| ti | SN74LVC1T45 | SOT-23-6 | blocked: already derived in parts/texas-instruments/sn74lvc1t45dbvr |
| ti | SN74LVC2T45 | VSSOP-8 | done |
| ti | SN74LVC245A | TSSOP-20 | blocked: already derived in parts/texas-instruments/sn74lvc245apwr |
| ti | SN74HC595 | SOIC-16 | done |
| ti | SN74HC165 | SOIC-16 | done |
| ti | SN74HC14 | SOIC-14 | done |
| ti | SN74HC04 | SOIC-14 | done |
| ti | SN74AHCT125 | SOIC-14 | done |
| ti | SN74HCT245 | SOIC-20W | done |
| ti | CD4051B | SOIC-16 | done |
| ti | CD74HC4067M96 | SOIC-24W | done |
| ti | TXS0108E | TSSOP-20 | blocked: already derived in parts/texas-instruments/txs0108epwr |
| ti | TXB0104 | TSSOP-14 | blocked: already derived in parts/texas-instruments/txb0104pwr |

## SPI flash

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| winbond | W25Q128JVSIQ | SOIC-8 208 mil | done |
| winbond | W25Q64JVSSIQ | SOIC-8 208 mil | done |
| winbond | W25Q32JVSSIQ | SOIC-8 208 mil | done |
| winbond | W25Q16JVSSIQ | SOIC-8 208 mil | done |
| winbond | W25Q80DVSSIG | SOIC-8 208 mil | done |
| winbond | W25Q128JVPIQ | WSON-8 6x5 EP | done |
| winbond | W25Q256JVEIQ | WSON-8 8x6 EP | blocked: datasheet download failed |
| winbond | W25Q128JVFIQ | SOIC-16 300 mil | done |
| gigadevice | GD25Q32C | SOIC-8 208 mil | blocked: datasheet download failed |
| gigadevice | GD25Q128E | SOIC-8 208 mil | blocked: datasheet download failed |
| macronix | MX25L12833F | SOIC-8 208 mil | blocked: datasheet download failed |
| puya | P25Q16SH | SOIC-8 | wanted |
| issi | IS25LP128 | SOIC-8 208 mil | wanted |

## PSRAM

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| apmemory | APS6404L-3SQR | SOIC-8 | blocked: datasheet download failed |
| espressif | ESP-PSRAM64H | SOIC-8 | blocked: datasheet download failed |
| issi | IS66WVS4M8BLL | SOIC-8 | wanted |

## EEPROM

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| microchip | 24LC256 | SOIC-8 | done |
| microchip | 24AA02E48 | SOIC-8 | done |
| microchip | 24LC02B | SOT-23-5 | done |
| microchip | AT24C32E | SOIC-8 | blocked: datasheet download failed |
| st | M24C02 | SOIC-8 | done |
| st | M24C64 | SOIC-8 | done |
| st | M95256 | SOIC-8 | done |
| onsemi | CAT24C32 | SOIC-8 | done |
| microchip | 93LC46B | SOIC-8 | done |
| microchip | 25LC256 | SOIC-8 | blocked: datasheet download failed |

## FRAM

| Manufacturer | Part number | Package | Status |
|---|---|---|---|
| infineon | FM24CL64B | SOIC-8 | done |
| infineon | FM24CL16B | SOIC-8 | done |
| infineon | FM25V10 | SOIC-8 | blocked: datasheet download failed |
| infineon | FM25CL64B | SOIC-8 | done |
| ramxeed | MB85RC256V | SOIC-8 | blocked: datasheet download failed |
