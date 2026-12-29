# Espressif chips. Application values come from the hardware design guidelines for each chip.
DOC = "https://www.espressif.com/sites/default/files/documentation/"
GUIDE = "https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/"


def epos(ident, role, prefix, cls, key, value, pins_, why, page, number=None, required=True, rating=""):
    limits = {key: {"min": number, "max": number}} if number is not None else {}
    return {"id": ident, "role": role, "prefix": prefix, "quantity": 1, "required": required,
            "requirement": {"class": cls, "limits": limits}, "pins": pins_, "value": value,
            "rating": rating, "why": why, "page": page, "candidates": []}


def ecap(ident, value, farads, pins_, why, page):
    return epos(ident, "capacitor", "C", "capacitor", "capacitance", value, pins_, why, page, farads)


def common(pg, en, xp, xn, rf, txd):
    """Positions every ESP32 chip shares: enable RC, crystal, antenna match and UART resistor."""
    sch, rc, xtal, match, uart = pg
    xtal_text = "value depends on the crystal load capacitance"
    return [
        epos("r-en", "enable pull-up", "R", "resistor", "resistance", "10k", [en, "#vdd33"],
             "delays enable until the supply is stable", rc, 10000),
        ecap("c-en", "1uF", 1e-6, [en, "GND"], "delays enable until the supply is stable", rc),
        epos("y1", "crystal", "Y", "crystal", "frequency", "40 MHz, 10 ppm", [xp, xn],
             "main clock; the firmware needs 40 MHz", xtal, 40e6, rating="+-10 ppm"),
        epos("l-xtal", "crystal series inductor", "L", "inductor", "inductance", "24nH", [xp, "#xtal_in"],
             "reduces crystal harmonics in the radio; tune on the board", xtal, 24e-9),
        ecap("c-xin", xtal_text, None, ["#xtal_in", "GND"], "crystal load", xtal),
        ecap("c-xout", xtal_text, None, [xn, "GND"], "crystal load", xtal),
        epos("l-rf", "antenna match inductor", "L", "inductor", "inductance", "tune on the board", [rf, "#antenna"],
             "matches the radio to a 50 ohm antenna", match),
        ecap("c-rf-chip", "tune on the board", None, [rf, "GND"], "antenna match, chip side", match),
        ecap("c-rf-ant", "tune on the board", None, ["#antenna", "GND"], "antenna match, antenna side", match),
        epos("r-txd", "UART series resistor", "R", "resistor", "resistance", "499", [txd, "#uart_tx"],
             "suppresses harmonics on the serial output", uart, 499, required=False),
    ]


def flash(pins_, page, note):
    return epos("u-flash", "program flash", "U", "ic.memory", "capacity", "3.3 V SPI NOR flash", pins_, note, page)


def qfn_pads(per_side, pitch, centre, length, width, number, ep):
    half = pitch * (per_side - 1) / 2
    out = row(1, -centre, -half, per_side, pitch, length, width, "down")
    out += row(per_side + 1, -half, centre, per_side, pitch, width, length, "right")
    out += row(2 * per_side + 1, centre, half, per_side, pitch, length, width, "up")
    out += row(3 * per_side + 1, half, -centre, per_side, pitch, width, length, "left")
    return out + [(str(number), 0, 0, ep, ep)]


def esp(mpn, ds, rev, guide, ram, clock, value_pages, qfn_name, side, pitch, ep, pad_width, pads, pintext,
        positions, pages, gpages, aliases=(), notes=()):
    p_ram, p_clock, p_supply = value_pages
    count = 4 * pads + 1
    parts.append({
        "manufacturer": "Espressif", "part_number": mpn, "list_name": mpn, "class": "ic.microcontroller",
        "description": f"Wireless microcontroller, {qfn_name}", "aliases": list(aliases),
        "package_name": f"{qfn_name} {side}x{side} mm",
        "distributor_strings": [qfn_name, f"{qfn_name} ({side}x{side})", f"{count - 1}-VFQFN Exposed Pad"],
        "footprint": f"{qfn_name.lower()}-{side}x{side}-p{pitch}-ep{ep}",
        "body": {"length": side, "width": side, "height": 0.9}, "pitch": pitch, "exposed_pad": True, "model": "qfn",
        "values": {"ram": (ram, p_ram), "clock_max": (clock, p_clock),
                   "supply_voltage_min": (3.0, p_supply), "supply_voltage_max": (3.6, p_supply)},
        "integral": [], "positions": positions,
        "rules": [{"kind": "near", "pins": [], "text": "Place each supply capacitor next to its pin, and the antenna match next to the chip.",
                   "page": gpages[0]}],
        "url": DOC + ds, "revision": rev, "pages": pages, "pins": pins(pintext), "expect_pins": count,
        "pads": qfn_pads(pads, pitch, side / 2 - 0.05, 0.8, pad_width, count, ep),
        "notes": [f"Companion parts and their page numbers come from the hardware design guidelines: {GUIDE}{guide}",
                  "The datasheet prints no land pattern dimensions. Pads are calculated from the package drawing: 0.8 mm long, ending 0.35 mm outside the body.",
                  "Values marked to be tuned have no limits because Espressif gives none for a new board."] + list(notes)})


RF_SCH = 7
esp("ESP32-C3", "esp32-c3_datasheet_en.pdf", "v2.5", "esp32c3/index.html", 409600, 160e6, (4, 3, 55),
    "QFN-32", 5, 0.5, 3.7, 0.25, 8,
    "1 LNA_IN B; 2,3 VDD3P3 P; 4 XTAL_32K_P B; 5 XTAL_32K_N B; 6 GPIO2 B; 7 CHIP_EN I; 8 GPIO3 B; 9 MTMS B; 10 MTDI B; 11 VDD3P3_RTC P; 12 MTCK B; 13 MTDO B; 14 GPIO8 B; 15 GPIO9 B; 16 GPIO10 B; 17 VDD3P3_CPU P; 18 VDD_SPI W; 19 SPIHD B; 20 SPIWP B; 21 SPICS0 B; 22 SPICLK B; 23 SPID B; 24 SPIQ B; 25 GPIO18 B; 26 GPIO19 B; 27 U0RXD B; 28 U0TXD B; 29 XTAL_N O; 30 XTAL_P I; 31,32 VDDA P; 33 GND P",
    common((RF_SCH, 10, 11, 12, 14), "CHIP_EN", "XTAL_P", "XTAL_N", "LNA_IN", "U0TXD") + [
        ecap("c-vdda", "1uF", 1e-6, ["VDDA", "GND"], "analog supply", RF_SCH),
        ecap("c-vdda-hf", "10nF", 1e-8, ["VDDA", "GND"], "analog supply", RF_SCH),
        epos("l-pa", "radio supply filter inductor", "L", "inductor", "inductance", "2.0nH", ["#vdd33", "VDD3P3"],
             "filters the radio supply", RF_SCH, 2e-9),
        ecap("c-pa-bulk", "10uF", 1e-5, ["#vdd33", "GND"], "supply for transmit current peaks", RF_SCH),
        ecap("c-pa-in", "0.1uF", 1e-7, ["#vdd33", "GND"], "radio supply filter input", RF_SCH),
        ecap("c-pa-out", "1uF", 1e-6, ["VDD3P3", "GND"], "radio supply filter output", RF_SCH),
        ecap("c-cpu", "0.1uF", 1e-7, ["VDD3P3_CPU", "GND"], "digital supply", RF_SCH),
        ecap("c-spi", "1uF", 1e-6, ["VDD_SPI", "GND"], "flash supply output", RF_SCH),
        ecap("c-rtc", "0.1uF", 1e-7, ["VDD3P3_RTC", "GND"], "RTC supply", RF_SCH),
        flash(["SPICS0", "SPICLK", "SPID", "SPIQ", "SPIWP", "SPIHD"], RF_SCH,
              "needed unless the chip variant has flash in the package"),
    ], {"pinout": [14], "package": [67], "application": [RF_SCH]}, (RF_SCH,),
    aliases=["ESP32-C3FH4", "ESP32-C3FH4X"], notes=["Variants with flash in the package need no external flash."])

s3_pins = ("1 LNA_IN B; 2,3 VDD3P3 P; 4 CHIP_PU I" + "".join(f"; {n} GPIO{n - 5} B" for n in range(5, 20))
           + "; 20 VDD3P3_RTC P; 21 XTAL_32K_P B; 22 XTAL_32K_N B; 23 GPIO17 B; 24 GPIO18 B; 25 GPIO19 B; 26 GPIO20 B; 27 GPIO21 B; 28 SPICS1 B; 29 VDD_SPI W; 30 SPIHD B; 31 SPIWP B; 32 SPICS0 B; 33 SPICLK B; 34 SPIQ B; 35 SPID B; 36 SPICLK_N B; 37 SPICLK_P B; 38 GPIO33 B; 39 GPIO34 B; 40 GPIO35 B; 41 GPIO36 B; 42 GPIO37 B; 43 GPIO38 B; 44 MTCK B; 45 MTDO B; 46 VDD3P3_CPU P; 47 MTDI B; 48 MTMS B; 49 U0TXD B; 50 U0RXD B; 51 GPIO45 B; 52 GPIO46 B; 53 XTAL_N O; 54 XTAL_P I; 55,56 VDDA P; 57 GND P")


def radio_supply(page, vdda, pa):
    return [
        ecap("c-vdda", "1uF", 1e-6, [vdda, "GND"], "analog supply", page),
        ecap("c-vdda-hf", "10nF", 1e-8, [vdda, "GND"], "analog supply", page),
        epos("l-pa", "radio supply filter inductor", "L", "inductor", "inductance", "2.0nH", ["#vdd33", pa],
             "filters the radio supply", page, 2e-9, rating="500 mA"),
        ecap("c-pa-bulk", "10uF", 1e-5, ["#vdd33", "GND"], "supply for transmit current peaks", page),
        ecap("c-pa-in", "1uF", 1e-6, ["#vdd33", "GND"], "radio supply filter input", page),
        ecap("c-pa-in-hf", "0.1uF", 1e-7, ["#vdd33", "GND"], "radio supply filter input", page),
        ecap("c-pa-out", "0.1uF", 1e-7, [pa, "GND"], "radio supply filter output", page),
        ecap("c-entry", "10uF", 1e-5, ["#vdd33", "GND"], "where power enters the board", page),
    ]


esp("ESP32-S3", "esp32-s3_datasheet_en.pdf", "v2.2", "esp32s3/index.html", 524288, 240e6, (4, 3, 64),
    "QFN-56", 7, 0.4, 4.0, 0.2, 14, s3_pins,
    common((8, 11, 13, 15, 17), "CHIP_PU", "XTAL_P", "XTAL_N", "LNA_IN", "U0TXD") + radio_supply(8, "VDDA", "VDD3P3") + [
        ecap("c-cpu", "0.1uF", 1e-7, ["VDD3P3_CPU", "GND"], "digital supply", 8),
        ecap("c-rtc", "0.1uF", 1e-7, ["VDD3P3_RTC", "GND"], "RTC supply", 8),
        ecap("c-spi", "0.1uF", 1e-7, ["VDD_SPI", "GND"], "flash supply output", 8),
        ecap("c-spi-bulk", "1uF", 1e-6, ["VDD_SPI", "GND"], "flash supply output", 8),
        flash(["SPICS0", "SPICLK", "SPID", "SPIQ", "SPIWP", "SPIHD"], 8,
              "needed unless the chip variant has flash in the package"),
    ], {"pinout": [15], "package": [77], "application": [8]}, (8,),
    notes=["ESP32-S3FH4R2 has a larger exposed pad than this footprint.", "Variants with flash in the package need no external flash."])

c6_pins = ("1 ANT B; 2,3 VDDA3P3 P; 4 CHIP_PU I; 5 VDDPST1 P; 6 XTAL_32K_P B; 7 XTAL_32K_N B; 8 GPIO2 B; 9 GPIO3 B; 10 MTMS B; 11 MTDI B; 12 MTCK B; 13 MTDO B; 14 GPIO8 B; 15 GPIO9 B; 16 GPIO10 B; 17 GPIO11 B; 18 GPIO12 B; 19 GPIO13 B; 20 SPICS0 B; 21 SPIQ B; 22 SPIWP B; 23 VDD_SPI W; 24 SPIHD B; 25 SPICLK B; 26 SPID B; 27 GPIO15 B; 28 VDDPST2 P; 29 U0TXD B; 30 U0RXD B; 31 SDIO_CMD B; 32 SDIO_CLK B; 33 SDIO_DATA0 B; 34 SDIO_DATA1 B; 35 SDIO_DATA2 B; 36 SDIO_DATA3 B; 37 VDDA1 P; 38 XTAL_N O; 39 XTAL_P I; 40 VDDA2 P; 41 GND P")
esp("ESP32-C6", "esp32-c6_datasheet_en.pdf", "v1.6", "esp32c6/index.html", 524288, 160e6, (4, 3, 64),
    "QFN-40", 5, 0.4, 3.3, 0.2, 10, c6_pins,
    common((7, 10, 11, 13, 15), "CHIP_PU", "XTAL_P", "XTAL_N", "ANT", "U0TXD") + radio_supply(7, "VDDA1", "VDDA3P3") + [
        ecap("c-pst1", "0.1uF", 1e-7, ["VDDPST1", "GND"], "digital supply", 7),
        ecap("c-pst2", "0.1uF", 1e-7, ["VDDPST2", "GND"], "digital supply", 7),
        ecap("c-spi", "0.1uF", 1e-7, ["VDD_SPI", "GND"], "flash supply output", 7),
        ecap("c-spi-bulk", "1uF", 1e-6, ["VDD_SPI", "GND"], "flash supply output", 7),
        flash(["SPICS0", "SPICLK", "SPID", "SPIQ", "SPIWP", "SPIHD"], 7, "the QFN-40 chip has no flash of its own"),
    ], {"pinout": [14], "package": [78], "application": [7]}, (7,))
