# Microchip AVR microcontrollers. Coordinates in mm, origin at the body centre, y down.


def pos(ident, role, prefix, cls, key, value, pins_, why, page, lo=None, hi=None, quantity=1,
        required=True, rating="", candidates=()):
    limits = {key: {"min": lo, "max": lo if hi is None else hi}} if lo is not None else {}
    return {"id": ident, "role": role, "prefix": prefix, "quantity": quantity, "required": required,
            "requirement": {"class": cls, "limits": limits}, "pins": pins_, "value": value,
            "rating": rating, "why": why, "page": page, "candidates": list(candidates)}


def two_rows(per_side, pitch, centre, length, width):
    """Pins down the left side and up the right side."""
    y = pitch * (per_side - 1) / 2
    return (row(1, -centre, -y, per_side, pitch, length, width, "down")
            + row(per_side + 1, centre, y, per_side, pitch, length, width, "up"))


def quad(per_side, pitch, centre, length, width):
    half = pitch * (per_side - 1) / 2
    return (row(1, -centre, -half, per_side, pitch, length, width, "down")
            + row(per_side + 1, -half, centre, per_side, pitch, width, length, "right")
            + row(2 * per_side + 1, centre, half, per_side, pitch, length, width, "up")
            + row(3 * per_side + 1, half, -centre, per_side, pitch, width, length, "left"))


def chip(mpn, flash, ram, clock, vmin, vmax, pages_of_values, **kw):
    p_flash, p_ram, p_clock, p_supply = pages_of_values
    base = {"manufacturer": "Microchip", "part_number": mpn, "list_name": mpn, "exposed_pad": False,
            "class": "ic.microcontroller",
            "values": {"flash": (flash, p_flash), "ram": (ram, p_ram), "clock_max": (clock, p_clock),
                       "supply_voltage_min": (vmin, p_supply), "supply_voltage_max": (vmax, p_supply)}}
    base.update(kw)
    parts.append(base)


def nodecouple(*extra):
    return ["The datasheet read for this part gives no supply decoupling value, so no supply capacitor position is listed."] + list(extra)


# ATmega328P
M328 = dict(url="https://ww1.microchip.com/downloads/en/DeviceDoc/ATmega48A-PA-88A-PA-168A-PA-328-P-DS-DS40002061B.pdf",
            revision="DS40002061B")
m328_positions = [
    pos("l-avcc", "analog supply filter inductor", "L", "inductor", "inductance", "10uH", ["VCC", "AVCC"],
        "filters the ADC supply", 254, 10e-6, required=False),
    pos("c-avcc", "analog supply capacitor", "C", "capacitor", "capacitance", "100nF", ["AVCC", "GND"],
        "filters the ADC supply", 254, 1e-7, required=False),
    pos("y1", "crystal", "Y", "crystal", "frequency", "up to 20 MHz", ["PB6", "PB7"],
        "needed only when the internal oscillator is not used", 39, required=False),
    pos("c-xtal", "crystal load capacitor", "C", "capacitor", "capacitance", "12 to 22 pF", ["PB6", "PB7", "GND"],
        "one from each crystal pin to ground", 39, 12e-12, 22e-12, quantity=2, required=False),
]
m328_rules = [{"kind": "other", "pins": ["AVCC", "VCC"], "text": "AVCC must stay within 0.3 V of VCC.", "page": 303}]

tq = ("1 PD3 B; 2 PD4 B; 3,5,21 GND P; 4,6 VCC P; 7 PB6 B; 8 PB7 B; 9 PD5 B; 10 PD6 B; 11 PD7 B; 12 PB0 B"
      "; 13 PB1 B; 14 PB2 B; 15 PB3 B; 16 PB4 B; 17 PB5 B; 18 AVCC P; 19 ADC6 I; 20 AREF P; 22 ADC7 I"
      "; 23 PC0 B; 24 PC1 B; 25 PC2 B; 26 PC3 B; 27 PC4 B; 28 PC5 B; 29 PC6/RESET B; 30 PD0 B; 31 PD1 B; 32 PD2 B")
m328_kw = dict(M328, positions=m328_positions, rules=m328_rules)
values = (32768, 2048, 20e6, 1.8, 5.5, (801, 801, 20, 72))
chip("ATMEGA328P-AU", *values, description="8-bit AVR microcontroller, 32 KB flash, TQFP-32",
     aliases=["ATMEGA328P-AUR", "ATMEGA328P-AN", "ATMEGA328P-ANR"], package_name="TQFP-32 7x7 mm",
     distributor_strings=["TQFP-32", "32-TQFP", "TQFP32", "32-TQFP (7x7)"], footprint="tqfp-32-7x7-p0.8",
     body={"length": 7, "width": 7, "height": 1.2}, pitch=0.8, model="qfp", expect_pins=32,
     pads=quad(8, 0.8, 4.25, 1.6, 0.55), pins=pins(tq), pages={"pinout": [12], "package": [636, 637], "application": [39, 254]},
     notes=nodecouple("Height is the maximum from the package table."), **m328_kw)
chip("ATMEGA328P-MU", *values, description="8-bit AVR microcontroller, 32 KB flash, 32-pad QFN",
     aliases=["ATMEGA328P-MUR", "ATMEGA328P-MN", "ATMEGA328P-MNR"], package_name="VQFN-32 5x5 mm",
     distributor_strings=["VQFN-32", "QFN-32", "32-VQFN", "MLF-32", "32-VFQFN Exposed Pad"],
     footprint="vqfn-32-5x5-p0.5-ep3.25", body={"length": 5, "width": 5, "height": 1.0}, pitch=0.5, model="qfn",
     expect_pins=33, pads=quad(8, 0.5, 2.45, 0.85, 0.3) + [("33", 0, 0, 3.25, 3.25)], pins=pins(tq + "; 33 GND P"),
     pages={"pinout": [12, 635], "package": [641, 642, 643], "application": [39, 254]},
     notes=nodecouple("Height is the maximum from the package table."), **dict(m328_kw, exposed_pad=True))

dip = ("1 PC6/RESET B; 2 PD0 B; 3 PD1 B; 4 PD2 B; 5 PD3 B; 6 PD4 B; 7 VCC P; 8,22 GND P; 9 PB6 B; 10 PB7 B"
       "; 11 PD5 B; 12 PD6 B; 13 PD7 B; 14 PB0 B; 15 PB1 B; 16 PB2 B; 17 PB3 B; 18 PB4 B; 19 PB5 B; 20 AVCC P"
       "; 21 AREF P; 23 PC0 B; 24 PC1 B; 25 PC2 B; 26 PC3 B; 27 PC4 B; 28 PC5 B")
chip("ATMEGA328P-PU", *values, description="8-bit AVR microcontroller, 32 KB flash, 300 mil DIP-28",
     aliases=["ATMEGA328P-PN"], package_name="SPDIP-28 300 mil",
     distributor_strings=["PDIP-28", "28-DIP (0.300\", 7.62mm)", "SPDIP-28", "DIP-28"],
     footprint="dip-28-w7.62", body={"length": 34.67, "width": 7.24, "height": 5.08}, pitch=2.54, model="dip",
     drill=0.9, expect_pins=28, pads=two_rows(14, 2.54, 3.81, 1.6, 1.6), pins=pins(dip),
     pages={"pinout": [12], "package": [644], "application": [39, 254]},
     notes=nodecouple("The datasheet has no hole pattern; 0.9 mm holes and 1.6 mm pads are calculated from the lead size."),
     **m328_kw)

# ATtiny85
T85 = dict(url="https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-2586-AVR-8-bit-Microcontroller-ATtiny25-ATtiny45-ATtiny85_Datasheet.pdf",
           revision="2586Q-AVR-08/2013")
t85_pins = "1 PB5/RESET B; 2 PB3 B; 3 PB4 B; 4 GND P; 5 PB0 B; 6 PB1 B; 7 PB2 B; 8 VCC P"
t85_values = (8192, 512, 20e6, 2.7, 5.5, (13, 17, 47, 44))
chip("ATTINY85-20SU", *t85_values, description="8-bit AVR microcontroller, 8 KB flash, 208 mil SOIC-8",
     aliases=["ATTINY85-20SUR"], package_name="SOIC-8 208 mil (8S2)",
     distributor_strings=["SOIC-8", "8-SOIC (0.209\", 5.30mm Width)", "SOIC-8-208mil", "SOIJ-8", "8S2"],
     footprint="soic-8-208mil", body={"length": 5.24, "width": 5.29, "height": 2.16}, pitch=1.27, model="soic",
     expect_pins=8, pads=two_rows(4, 1.27, 3.69, 1.58, 0.6), pins=pins(t85_pins),
     pages={"pinout": [2], "package": [208], "application": []},
     notes=nodecouple("The datasheet has no land pattern. Pads are calculated from the package table: 0.35 mm past the widest lead span (8.26 mm), 0.1 mm inside the smallest heel span (6.0 mm), 0.6 mm wide."),
     **T85)
chip("ATTINY85-20PU", *t85_values, description="8-bit AVR microcontroller, 8 KB flash, DIP-8",
     package_name="PDIP-8 300 mil (8P3)",
     distributor_strings=["PDIP-8", "8-DIP (0.300\", 7.62mm)", "DIP-8", "8P3"],
     footprint="dip-8-w7.62", body={"length": 9.27, "width": 6.35, "height": 5.33}, pitch=2.54, model="dip",
     drill=0.9, expect_pins=8, pads=two_rows(4, 2.54, 3.81, 1.6, 1.6), pins=pins(t85_pins),
     pages={"pinout": [2], "package": [207], "application": []},
     notes=nodecouple("The datasheet has no hole pattern; 0.9 mm holes and 1.6 mm pads are calculated from the lead size."),
     **T85)

# tinyAVR 1-series
chip("ATTINY412-SSNR", 4096, 256, 20e6, 1.8, 5.5, (490, 1007, 19, 91),
     description="8-bit AVR microcontroller, 4 KB flash, UPDI, SOIC-8", aliases=["ATTINY412-SSN"],
     package_name="SOIC-8 3.9 mm", distributor_strings=["SOIC-8", "8-SOIC (0.154\", 3.90mm Width)", "SOIC-8-150mil"],
     footprint="soic-8-3.9x4.9-p1.27", body={"length": 4.9, "width": 3.9, "height": 1.75}, pitch=1.27, model="soic",
     expect_pins=8, pads=two_rows(4, 1.27, 2.7, 1.55, 0.6),
     pins=pins("1 VDD P; 2 PA6 B; 3 PA7 B; 4 PA1 B; 5 PA2 B; 6 PA0/RESET/UPDI B; 7 PA3 B; 8 GND P"),
     url="https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny212-214-412-414-416-DataSheet-DS40002287A.pdf",
     revision="DS40002287A", pages={"pinout": [14], "package": [557, 558, 559], "application": []},
     notes=nodecouple("Height is the maximum from the package table."))
chip("ATTINY1614-SSNR", 16384, 2048, 20e6, 1.8, 5.5, (26, 28, 21, 99),
     description="8-bit AVR microcontroller, 16 KB flash, UPDI, SOIC-14", aliases=["ATTINY1614-SSN"],
     package_name="SOIC-14 3.9 mm", distributor_strings=["SOIC-14", "14-SOIC (0.154\", 3.90mm Width)", "SOIC-14-150mil"],
     footprint="soic-14-3.9x8.65-p1.27", body={"length": 8.65, "width": 3.9, "height": 1.75}, pitch=1.27, model="soic",
     expect_pins=14, pads=two_rows(7, 1.27, 2.7, 1.55, 0.6),
     pins=pins("1 VDD P; 2 PA4 B; 3 PA5 B; 4 PA6 B; 5 PA7 B; 6 PB3 B; 7 PB2 B; 8 PB1 B; 9 PB0 B; 10 PA0/RESET/UPDI B; 11 PA1 B; 12 PA2 B; 13 PA3 B; 14 GND P"),
     url="https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny1614-16-17-DataSheet-DS40002204A.pdf",
     revision="DS40002204A", pages={"pinout": [14], "package": [568, 569, 570], "application": []},
     notes=nodecouple("Height is the maximum from the package table."))
