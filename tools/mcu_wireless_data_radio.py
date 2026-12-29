# Radio transceiver chips.


def rpos(ident, role, prefix, cls, key, value, pins_, number, page=66):
    return {"id": ident, "role": role, "prefix": prefix, "quantity": 1, "required": True,
            "requirement": {"class": cls, "limits": {key: {"min": number, "max": number}}},
            "pins": pins_, "value": value, "rating": "", "why": "part of the application example", "page": page,
            "candidates": []}


def rcap(ident, value, pins_, farads):
    return rpos(ident, "capacitor", "C", "capacitor", "capacitance", value, pins_, farads)


def rind(ident, value, pins_, henries):
    return rpos(ident, "RF inductor", "L", "inductor", "inductance", value, pins_, henries)


def nrf_pads():
    half = 1.0
    return (row(1, -1.95, -half, 5, 0.5, 0.8, 0.28, "down") + row(6, -half, 1.95, 5, 0.5, 0.28, 0.8, "right")
            + row(11, 1.95, half, 5, 0.5, 0.8, 0.28, "up") + row(16, half, -1.95, 5, 0.5, 0.28, 0.8, "left")
            + [("21", 0, 0, 2.6, 2.6)])


parts.append({
    "manufacturer": "Nordic Semiconductor", "part_number": "NRF24L01P", "list_name": "NRF24L01P",
    "class": "ic", "description": "2.4 GHz radio transceiver with SPI interface, QFN-20",
    "aliases": ["nRF24L01+", "NRF24L01P-R", "NRF24L01P-R7"], "package_name": "QFN-20 4x4 mm",
    "distributor_strings": ["QFN-20", "QFN-20 (4x4)", "20-VFQFN Exposed Pad"],
    "footprint": "qfn-20-4x4-p0.5-ep2.6", "body": {"length": 4, "width": 4, "height": 0.95},
    "pitch": 0.5, "exposed_pad": True, "model": "qfn",
    "values": {"supply_voltage_min": (1.9, 1), "supply_voltage_max": (3.6, 1)},
    "integral": [],
    "positions": [
        rpos("y1", "crystal", "Y", "crystal", "frequency", "16 MHz, 12 pF load, 60 ppm", ["XC1", "XC2"], 16e6),
        rcap("c1", "22pF", ["XC1", "VSS"], 22e-12), rcap("c2", "22pF", ["XC2", "VSS"], 22e-12),
        rcap("c3", "2.2nF", ["VDD_PA", "VSS"], 2.2e-9), rcap("c4", "4.7pF", ["VDD_PA", "VSS"], 4.7e-12),
        rcap("c5", "1.5pF", ["#rf_a", "#antenna"], 1.5e-12), rcap("c6", "1.0pF", ["#antenna", "VSS"], 1.0e-12),
        rcap("c7", "33nF", ["DVDD", "VSS"], 33e-9), rcap("c8", "1nF", ["VDD", "VSS"], 1e-9),
        rcap("c9", "10nF", ["VDD", "VSS"], 10e-9),
        rind("l1", "8.2nH", ["ANT1", "ANT2"], 8.2e-9), rind("l2", "2.7nH", ["ANT1", "VDD_PA"], 2.7e-9),
        rind("l3", "3.9nH", ["ANT2", "#rf_a"], 3.9e-9),
        rpos("r2", "bias resistor", "R", "resistor", "resistance", "22k 1%", ["IREF", "VSS"], 22000),
    ],
    "rules": [{"kind": "near", "pins": ["VDD", "DVDD", "VDD_PA"],
               "text": "Keep supply capacitors and the matching parts as close to the chip as possible.", "page": 65}],
    "url": "https://cdn.sparkfun.com/assets/3/d/8/5/1/nRF24L01P_Product_Specification_1_0.pdf",
    "revision": "1.0", "pages": {"pinout": [10], "package": [72], "application": [65, 66, 67]},
    "pins": pins("1 CE I; 2 CSN I; 3 SCK I; 4 MOSI I; 5 MISO O; 6 IRQ O; 7,15,18 VDD P; 8,14,17,20 VSS P; 9 XC2 O; 10 XC1 I; 11 VDD_PA W; 12 ANT1 B; 13 ANT2 B; 16 IREF S; 19 DVDD W; 21 EP N"),
    "expect_pins": 21, "pads": nrf_pads(),
    "notes": ["The copy read is the manufacturer's product specification as hosted by a distributor.",
              "Pad 21 is the die attach pad; the specification recommends keeping it unconnected.",
              "The datasheet prints no land pattern. Pads are calculated from the package table."],
})


def side_pads(count, pitch, x, length, width):
    y = pitch * (count - 1) / 2
    return (row(1, -x, -y, count, pitch, length, width, "down")
            + row(count + 1, x, y, count, pitch, length, width, "up"))

parts.append({
    "manufacturer": "HopeRF", "part_number": "RFM95W", "list_name": "RFM95W",
    "class": "module.wireless", "description": "LoRa radio module for 868 and 915 MHz with SPI interface",
    "aliases": ["RFM95W-868S2", "RFM95W-915S2"], "package_name": "RFM95W module 16x16 mm",
    "distributor_strings": ["Module", "SMD Module", "SMD,16x16mm"],
    "footprint": "rfm95w", "body": {"length": 16, "width": 16, "height": 1.8},
    "pitch": 2.0, "exposed_pad": False, "model": "module",
    "values": {"supply_voltage_min": (1.8, 12), "supply_voltage_max": (3.7, 12), "protocols": ("LoRa, FSK", 10)},
    "integral": [],
    "positions": [{"id": "c-vcc", "role": "supply capacitor", "prefix": "C", "quantity": 1, "required": True,
                   "requirement": {"class": "capacitor", "limits": {"capacitance": {"min": 1e-7, "max": 1e-7}}},
                   "pins": ["3.3V", "GND"], "value": "100nF", "rating": "",
                   "why": "drawn on the supply in the reference schematic", "page": 121, "candidates": []}],
    "rules": [{"kind": "other", "pins": ["ANT"], "text": "Run the antenna pad to the antenna or connector as a 50 ohm trace.", "page": 11}],
    "url": "https://www.hoperf.com/uploads/RFM96W-V2.0_1695351477.pdf", "revision": "2.0",
    "pages": {"pinout": [10, 11], "package": [122], "application": [121]},
    "pins": pins("1,8,10 GND P; 2 MISO O; 3 MOSI I; 4 SCK I; 5 NSS I; 6 RESET I; 7 DIO5 B; 9 ANT B; 11 DIO3 B; 12 DIO4 B; 13 3.3V P; 14 DIO0 B; 15 DIO1 B; 16 DIO2 B"),
    "expect_pins": 16, "pads": side_pads(8, 2.0, 8.0, 2.0, 1.2),
    "notes": ["The datasheet prints no land pattern. Each pad is calculated as 2 mm by 1.2 mm centred on the castellation.",
              "Pads are numbered down the left side and up the right side, as in the pin diagram."],
})
