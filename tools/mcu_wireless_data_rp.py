# Raspberry Pi microcontrollers. Coordinates in mm, origin at the body centre, y down.


def pos(ident, role, prefix, cls, key, value, pins_, why, page, number=None, quantity=1, required=True,
        rating="", candidates=()):
    limits = {key: {"min": number, "max": number}} if number is not None else {}
    return {"id": ident, "role": role, "prefix": prefix, "quantity": quantity, "required": required,
            "requirement": {"class": cls, "limits": limits}, "pins": pins_, "value": value,
            "rating": rating, "why": why, "page": page, "candidates": list(candidates)}


def clock_and_usb(pages):
    xtal, flash, usb = pages
    return [
        pos("y1", "crystal", "Y", "crystal", "frequency", "12 MHz, 10 pF load", ["XIN", "#xout"],
            "clock source; the USB bootloader needs 12 MHz", xtal, 12e6, rating="50 ohm ESR at most",
            candidates=["ABM8-272-T3"]),
        pos("c-xin", "crystal load capacitor", "C", "capacitor", "capacitance", "15pF", ["XIN", "GND"],
            "crystal load", xtal, 15e-12),
        pos("c-xout", "crystal load capacitor", "C", "capacitor", "capacitance", "15pF", ["#xout", "GND"],
            "crystal load", xtal, 15e-12),
        pos("r-xout", "crystal series resistor", "R", "resistor", "resistance", "1k", ["XOUT", "#xout"],
            "keeps the crystal from being over-driven at 3.3 V", xtal, 1000),
        pos("u-flash", "program flash", "U", "ic.memory", "capacity", "QSPI NOR flash, up to 16 MB",
            ["QSPI_SCLK", "QSPI_SD0", "QSPI_SD1", "QSPI_SD2", "QSPI_SD3"],
            "the chip has no program flash of its own", flash, candidates=["W25Q128JVS"]),
        pos("r-bootsel", "boot select resistor", "R", "resistor", "resistance", "1k", ["#bootsel", "#button"],
            "lets a button pull the flash chip select low to enter the USB bootloader", flash, 1000, required=False),
        pos("r-usb-dp", "USB series resistor", "R", "resistor", "resistance", "27", ["USB_DP", "#usb_dp"],
            "USB series termination, placed close to the chip", usb, 27, required=False),
        pos("r-usb-dm", "USB series resistor", "R", "resistor", "resistance", "27", ["USB_DM", "#usb_dm"],
            "USB series termination, placed close to the chip", usb, 27, required=False),
    ]


def qfn(per_side, pitch, centre, length, width, ep_number, ep):
    half = pitch * (per_side - 1) / 2
    out = row(1, -centre, -half, per_side, pitch, length, width, "down")
    out += row(per_side + 1, -half, centre, per_side, pitch, width, length, "right")
    out += row(2 * per_side + 1, centre, half, per_side, pitch, length, width, "up")
    out += row(3 * per_side + 1, half, -centre, per_side, pitch, width, length, "left")
    out.append((str(ep_number), 0, 0, ep, ep))
    return out


def gpio(numbers_, first):
    return "".join(f"; {n} GPIO{first + i} B" for i, n in enumerate(numbers_))


def chip(mpn, **kw):
    base = {"manufacturer": "Raspberry Pi", "part_number": mpn, "list_name": mpn, "exposed_pad": True,
            "model": "qfn", "class": "ic.microcontroller", "pitch": 0.4}
    base.update(kw)
    parts.append(base)


NEAR = {"kind": "near", "text": "Place each supply capacitor close to its supply pin."}
PAIR = {"kind": "matched", "pins": ["USB_DP", "USB_DM"],
        "text": "Route the USB pair with about 90 ohm differential impedance."}

# RP2040
p40 = ("1,10,22,33,42,49 IOVDD P; 19 TESTEN I; 20 XIN I; 21 XOUT O; 23,50 DVDD P; 24 SWCLK I; 25 SWD B; 26 RUN I"
       + gpio(range(2, 10), 0) + gpio(range(11, 19), 8) + gpio(range(27, 33), 16) + gpio(range(34, 38), 22)
       + "; 38 GPIO26/ADC0 B; 39 GPIO27/ADC1 B; 40 GPIO28/ADC2 B; 41 GPIO29/ADC3 B; 43 ADC_AVDD P; 44 VREG_VIN P"
         "; 45 VREG_VOUT W; 46 USB_DM B; 47 USB_DP B; 48 USB_VDD P; 51 QSPI_SD3 B; 52 QSPI_SCLK O; 53 QSPI_SD0 B"
         "; 54 QSPI_SD2 B; 55 QSPI_SD1 B; 56 QSPI_CSn B; 57 GND P")
HW40 = "https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf"
chip("RP2040", description="Dual Cortex-M0+ microcontroller, 133 MHz, 264 KB SRAM, QFN-56",
     package_name="QFN-56 7x7 mm", distributor_strings=["QFN-56", "QFN56", "56-QFN", "LQFN-56", "56-VFQFN"],
     footprint="qfn-56-7x7-p0.4-ep3.2", body={"length": 7, "width": 7, "height": 0.9},
     url="https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf",
     revision="RP2040 datasheet as published at the address above",
     pages={"pinout": [588, 589, 590], "package": [583, 584], "application": [6, 7, 8, 9, 10, 11],
            "characteristics": [577]},
     values={"ram": (264 * 1024, 516), "clock_max": (133e6, 577)},
     pins=pins(p40), expect_pins=57, pads=qfn(14, 0.4, 3.4375, 0.875, 0.2, 57, 3.2),
     integral=[],
     positions=[
         pos("c-iovdd", "supply capacitor", "C", "capacitor", "capacitance", "100nF", ["IOVDD", "GND"],
             "one for each IOVDD pin; pins 48 and 49 may share one", 7, 1e-7, quantity=6),
         pos("c-adc", "supply capacitor", "C", "capacitor", "capacitance", "100nF", ["ADC_AVDD", "GND"],
             "decoupling of the ADC supply", 7, 1e-7),
         pos("c-dvdd", "supply capacitor", "C", "capacitor", "capacitance", "100nF", ["DVDD", "GND"],
             "one for each DVDD pin", 7, 1e-7, quantity=2),
         pos("c-vin", "regulator input capacitor", "C", "capacitor", "capacitance", "1uF", ["VREG_VIN", "GND"],
             "the internal regulator needs it for stability", 8, 1e-6),
         pos("c-vout", "regulator output capacitor", "C", "capacitor", "capacitance", "1uF", ["VREG_VOUT", "GND"],
             "the internal regulator needs it for stability", 8, 1e-6),
     ] + clock_and_usb((11, 10, 12)),
     rules=[dict(NEAR, pins=["IOVDD", "DVDD", "VREG_VIN", "VREG_VOUT"], page=7),
            {"kind": "other", "pins": ["TESTEN"], "text": "Tie TESTEN to ground.", "page": 590},
            {"kind": "other", "pins": ["VREG_VOUT", "DVDD"], "text": "Connect VREG_VOUT to the DVDD pins.", "page": 8},
            dict(PAIR, page=12)],
     notes=["Application page numbers and the position pages refer to " + HW40 + ".",
            "Height is the maximum from the package table."])

# RP2350A and RP2350B
HW50 = "https://datasheets.raspberrypi.com/rp2350/hardware-design-with-rp2350.pdf"


def rp2350(mpn, io_count, text, iovdd, dvdd, per_side, centre, length, width, body, fp, package, strings,
           pin_page, package_pages, aliases, notes):
    total = 4 * per_side + 1
    decoupled = len(iovdd.split(","))
    chip(mpn, description=f"Dual Cortex-M33 or RISC-V microcontroller, 150 MHz, 520 KB SRAM, {io_count} GPIO, {package}",
         aliases=aliases, package_name=f"{package} {body}x{body} mm", distributor_strings=strings, footprint=fp,
         body={"length": body, "width": body, "height": 0.85},
         url="https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf",
         revision="RP2350 datasheet as published at the address above",
         pages={"pinout": pin_page, "package": package_pages, "application": [5, 6, 7, 8, 9, 10, 11],
                "characteristics": [797]},
         values={"ram": (520 * 1024, 798), "clock_max": (150e6, 797)},
         pins=pins(text), expect_pins=total, pads=qfn(per_side, 0.4, centre, length, width, total, 3.4),
         positions=[
             pos("c-iovdd", "supply capacitor", "C", "capacitor", "capacitance", "100nF", ["IOVDD", "GND"],
                 "one for each IOVDD pin", 9, 1e-7, quantity=decoupled),
             pos("c-dvdd", "supply capacitor", "C", "capacitor", "capacitance", "100nF", ["DVDD", "GND"],
                 "one for each DVDD pin", 9, 1e-7, quantity=3),
             pos("c-qspi", "supply capacitor", "C", "capacitor", "capacitance", "100nF",
                 ["QSPI_IOVDD", "USB_OTP_VDD", "GND"], "shared by the two neighbouring supply pins", 9, 1e-7),
             pos("c-adc", "supply capacitor", "C", "capacitor", "capacitance", "100nF", ["ADC_AVDD", "GND"],
                 "decoupling of the ADC supply", 9, 1e-7),
             pos("l-vreg", "regulator inductor", "L", "inductor", "inductance", "3.3uH", ["VREG_LX", "DVDD"],
                 "switching regulator for the core supply; mount it in the marked direction", 8, 3.3e-6,
                 candidates=["AOTA-B201610S3R3-101-T"]),
             pos("c-vin", "regulator input capacitor", "C", "capacitor", "capacitance", "4.7uF",
                 ["VREG_VIN", "VREG_PGND"], "input of the switching regulator", 8, 4.7e-6),
             pos("c-vout", "regulator output capacitor", "C", "capacitor", "capacitance", "4.7uF",
                 ["DVDD", "VREG_PGND"], "output of the switching regulator", 8, 4.7e-6),
             pos("r-avdd", "regulator supply filter resistor", "R", "resistor", "resistance", "33",
                 ["#3v3", "VREG_AVDD"], "RC filter for the sensitive regulator supply", 8, 33),
             pos("c-avdd", "regulator supply filter capacitor", "C", "capacitor", "capacitance", "4.7uF",
                 ["VREG_AVDD", "GND"], "RC filter for the sensitive regulator supply", 8, 4.7e-6),
         ] + clock_and_usb((13, 11, 14)),
         rules=[dict(NEAR, pins=["IOVDD", "DVDD"], page=9),
                {"kind": "other", "pins": ["VREG_LX", "VREG_PGND", "VREG_VIN", "VREG_FB"],
                 "text": "Copy the regulator layout of the minimal board; keep its switching currents out of the ground.",
                 "page": 7},
                {"kind": "other", "pins": ["VREG_FB", "DVDD"], "text": "VREG_FB senses the 1.1 V output and DVDD.", "page": 5},
                dict(PAIR, page=14)],
         notes=["Application page numbers and the position pages refer to " + HW50 + "."] + notes)


common = "; {a} VREG_AVDD P; {b} VREG_PGND P; {c} VREG_LX W; {d} VREG_VIN P; {e} VREG_FB I; {f} USB_DM B; {g} USB_DP B; {h} USB_OTP_VDD P"
qspi = "; {0} QSPI_SD3 B; {1} QSPI_SCLK O; {2} QSPI_SD0 B; {3} QSPI_SD2 B; {4} QSPI_SD1 B; {5} QSPI_SS B"

a = ("1,11,20,30,38,45 IOVDD P; 6,23,39 DVDD P; 21 XIN I; 22 XOUT O; 24 SWCLK I; 25 SWDIO B; 26 RUN I; 61 GND P"
     + gpio([2, 3, 4, 5, 7, 8, 9, 10], 0) + gpio(range(12, 20), 8) + gpio([27, 28, 29, 31, 32, 33], 16)
     + gpio([34, 35, 36, 37], 22)
     + "; 40 GPIO26/ADC0 B; 41 GPIO27/ADC1 B; 42 GPIO28/ADC2 B; 43 GPIO29/ADC3 B; 44 ADC_AVDD P"
     + common.format(a=46, b=47, c=48, d=49, e=50, f=51, g=52, h=53) + "; 54 QSPI_IOVDD P"
     + qspi.format(55, 56, 57, 58, 59, 60))
rp2350("RP2350A", 30, a, "1,11,20,30,38,45", "6,23,39", 15, 3.4375, 0.875, 0.2, 7, "qfn-60-7x7-p0.4-ep3.4",
       "QFN-60", ["QFN-60", "QFN60", "60-QFN", "QFN-60-EP"], [16, 1332, 1333, 1334], [1324, 1325], [],
       ["The pin table leaves pin 1 out of its IOVDD row; the pinout figure shows pin 1 as IOVDD."])

io80 = {0: [77, 78, 79, 80, 1, 2, 3, 4], 8: [6, 7, 8, 9, 11, 12, 13, 14], 16: [16, 17, 18, 19, 20, 21, 22, 23],
        24: [25, 26, 27, 28, 36, 37, 38, 39], 32: [40, 42, 43, 44, 45, 46, 47, 48]}
b = ("5,15,24,29,41,50,60,76 IOVDD P; 10,32,51 DVDD P; 30 XIN I; 31 XOUT O; 33 SWCLK I; 34 SWDIO B; 35 RUN I; 81 GND P"
     + "".join(gpio(v, k) for k, v in io80.items())
     + "".join(f"; {n} GPIO{40 + i}/ADC{i} B" for i, n in enumerate([49, 52, 53, 54, 55, 56, 57, 58]))
     + "; 59 ADC_AVDD P" + common.format(a=61, b=62, c=63, d=64, e=65, f=66, g=67, h=68) + "; 69 QSPI_IOVDD P"
     + qspi.format(70, 71, 72, 73, 74, 75))
rp2350("RP2350B", 48, b, "5,15,24,29,41,50,60,76", "10,32,51", 20, 4.8965, 0.78, 0.22, 10,
       "qfn-80-10x10-p0.4-ep3.4", "QFN-80", ["QFN-80", "QFN80", "80-QFN", "QFN-80-EP"],
       [17, 1332, 1333, 1334], [1326, 1327], [], [])

# Pico boards, placed as surface mount modules. Pins 1 to 40 only.
PICO_PINS = ("1 GP0 B; 2 GP1 B; 3,8,13,18,23,28,38 GND P; 4 GP2 B; 5 GP3 B; 6 GP4 B; 7 GP5 B; 9 GP6 B; 10 GP7 B"
             "; 11 GP8 B; 12 GP9 B; 14 GP10 B; 15 GP11 B; 16 GP12 B; 17 GP13 B; 19 GP14 B; 20 GP15 B; 21 GP16 B"
             "; 22 GP17 B; 24 GP18 B; 25 GP19 B; 26 GP20 B; 27 GP21 B; 29 GP22 B; 30 RUN I; 31 GP26 B; 32 GP27 B"
             "; 33 AGND P; 34 GP28 B; 35 ADC_VREF P; 36 3V3 W; 37 3V3_EN I; 39 VSYS P; 40 VBUS W")
PICO_PADS = (row(1, -9.69, -24.13, 20, 2.54, 3.2, 1.6, "down")
             + row(21, 9.69, 24.13, 20, 2.54, 3.2, 1.6, "up"))


def pico(mpn, listed, title, url, chipname, flash, rf, pages, aliases, extra_rules=(), extra_notes=()):
    values = {"supply_voltage_min": (1.8, pages["values"]), "supply_voltage_max": (5.5, pages["values"]),
              }
    if rf:
        values["protocols"] = (rf, pages["values"])
        values["flash"] = (flash * 1024 * 1024, pages["flash"])
    parts.append({
        "manufacturer": "Raspberry Pi", "part_number": mpn, "list_name": listed,
        "description": f"{title} board with {chipname}, {flash} MB flash, castellated",
        "aliases": aliases, "package_name": "Pico board 21x51 mm",
        "distributor_strings": ["Module", "Castellated Board", "21mm x 51mm"],
        "footprint": "pico-board-21x51-smt", "body": {"length": 51, "width": 21, "height": 1.0},
        "pitch": 2.54, "exposed_pad": False, "model": "module",
        "class": "module.wireless" if rf else "module", "values": values,
        "integral": [{"role": "microcontroller", "class": "ic.microcontroller", "quantity": 1},
                     {"role": "flash", "class": "ic.memory", "quantity": 1},
                     {"role": "crystal", "class": "crystal", "quantity": 1}],
        "positions": [], "rules": list(extra_rules), "url": url,
        "revision": "datasheet as published at the address above",
        "pages": {"pinout": pages["pinout"], "package": pages["package"], "application": []},
        "pins": pins(PICO_PINS), "expect_pins": 40, "pads": PICO_PADS,
        "notes": ["The debug pads, the test points and the connector shell pads of the recommended footprint are not included.",
                  "The height is the board thickness only; the datasheet gives no overall height."] + list(extra_notes),
    })


pico("SC0915", "SC0915 (Pico)", "Raspberry Pi Pico", "https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf",
     "RP2040", 2, "", {"pinout": [5, 7], "package": [7, 10], "values": 5, "flash": 4}, ["SC0916"])
pico("SC1631", "SC1631 (Pico 2)", "Raspberry Pi Pico 2", "https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf",
     "RP2350A", 4, "", {"pinout": [5, 8], "package": [8, 11], "values": 5, "flash": 4}, [])
pico("PICO-W", "Pico W", "Raspberry Pi Pico W", "https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf",
     "RP2040 and CYW43439", 2, "2.4 GHz wireless (CYW43439)",
     {"pinout": [5, 9], "package": [9, 10], "values": 5, "flash": 4}, [],
     extra_rules=[{"kind": "keep_out", "pins": [], "page": 11, "area": [-7, 16.5, 7, 25.5],
                   "text": "Keep a 14 mm by 9 mm cutout under the antenna free of copper, metal and parts."}],
     extra_notes=["The datasheet read here gives no order code for this board, so it is listed by name."])
