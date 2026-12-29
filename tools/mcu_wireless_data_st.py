# STMicroelectronics STM32. Coordinates in mm, origin at the body centre, y down.
ST = "https://www.st.com/resource/en/datasheet/"


def cap(ident, value, farads, pins_, why, page, quantity=1, required=True, role="supply capacitor"):
    return {"id": ident, "role": role, "prefix": "C", "quantity": quantity, "required": required,
            "requirement": {"class": "capacitor", "limits": {"capacitance": {"min": farads, "max": farads}}},
            "pins": pins_, "value": value, "rating": "", "why": why, "page": page, "candidates": []}


def two_rows(per_side, pitch, centre, length, width):
    y = pitch * (per_side - 1) / 2
    return (row(1, -centre, -y, per_side, pitch, length, width, "down")
            + row(per_side + 1, centre, y, per_side, pitch, length, width, "up"))


def quad(per_side, pitch, centre, length, width):
    half = pitch * (per_side - 1) / 2
    return (row(1, -centre, -half, per_side, pitch, length, width, "down")
            + row(per_side + 1, -half, centre, per_side, pitch, width, length, "right")
            + row(2 * per_side + 1, centre, half, per_side, pitch, length, width, "up")
            + row(3 * per_side + 1, half, -centre, per_side, pitch, width, length, "left"))


def chip(mpn, ds, rev, kind, core, flash, ram, clock, vmin, vmax, pintext, positions, pinout, package, power,
         nrst_page, nrst_pin="NRST", aliases=(), notes=()):
    k = KINDS[kind]
    positions = positions + [cap("c-nrst", "100nF", 1e-7, [nrst_pin, k_gnd(pintext)],
                                 "protects the reset pin against noise", nrst_page, required=False,
                                 role="reset capacitor")]
    rules = [{"kind": "near", "pins": [], "text": "Place each supply capacitor close to its supply pin.", "page": power}]
    parts.append({
        "manufacturer": "STMicroelectronics", "part_number": mpn, "list_name": mpn,
        "description": f"Arm {core} microcontroller, {flash} KB flash, {ram} KB SRAM, {k['name']}",
        "aliases": [mpn + "TR"] + list(aliases), "package_name": k["name"] + " " + k["size"],
        "distributor_strings": k["strings"], "footprint": k["footprint"], "body": k["body"],
        "pitch": k["pitch"], "exposed_pad": "ep" in k, "model": k["model"], "class": "ic.microcontroller",
        "values": {"flash": (flash * 1024, 1), "ram": (ram * 1024, 1), "clock_max": (clock * 1e6, 1),
                   "supply_voltage_min": (vmin, 1), "supply_voltage_max": (vmax, 1)},
        "positions": positions, "rules": rules, "url": ST + ds, "revision": rev,
        "pages": {"pinout": [pinout], "package": list(package), "application": [power, nrst_page]},
        "pins": pins(pintext), "expect_pins": k["count"], "pads": k["pads"],
        "notes": ["Height is the maximum from the package table."] + list(notes),
    })


def k_gnd(text):
    return "VSS/VSSA" if "VSS/VSSA" in text else "VSS"


KINDS = {
    "lqfp48": {"name": "LQFP-48", "size": "7x7 mm", "footprint": "lqfp-48-7x7-p0.5", "pitch": 0.5, "model": "qfp",
               "strings": ["LQFP-48", "48-LQFP", "LQFP48", "48-LQFP (7x7)"], "count": 48,
               "body": {"length": 7, "width": 7, "height": 1.6}, "pads": quad(12, 0.5, 4.25, 1.2, 0.3)},
    "lqfp32": {"name": "LQFP-32", "size": "7x7 mm", "footprint": "lqfp-32-7x7-p0.8", "pitch": 0.8, "model": "qfp",
               "strings": ["LQFP-32", "32-LQFP", "LQFP32", "32-LQFP (7x7)"], "count": 32,
               "body": {"length": 7, "width": 7, "height": 1.6}, "pads": quad(8, 0.8, 4.3, 1.2, 0.45)},
    "tssop20": {"name": "TSSOP-20", "size": "6.5x4.4 mm", "footprint": "tssop-20-4.4x6.5-p0.65", "pitch": 0.65,
                "model": "soic", "strings": ["TSSOP-20", "20-TSSOP", "TSSOP20", "20-TSSOP (0.173\", 4.40mm Width)"],
                "count": 20, "body": {"length": 6.5, "width": 4.4, "height": 1.2},
                "pads": two_rows(10, 0.65, 2.875, 1.35, 0.4)},
    "so8": {"name": "SO8N", "size": "4.9x3.9 mm", "footprint": "so-8-3.9x4.9-p1.27", "pitch": 1.27, "model": "soic",
            "strings": ["SOIC-8", "8-SOIC (0.154\", 3.90mm Width)", "SO-8", "SO8N"], "count": 8,
            "body": {"length": 4.9, "width": 3.9, "height": 1.75}, "pads": two_rows(4, 1.27, 2.65, 1.4, 0.6)},
    "ufqfpn48": {"name": "UFQFPN-48", "size": "7x7 mm", "footprint": "ufqfpn-48-7x7-p0.5-ep5.6", "pitch": 0.5,
                 "model": "qfn", "ep": True, "count": 49,
                 "strings": ["UFQFPN-48", "48-UFQFN Exposed Pad", "UFQFPN48", "48-UFQFPN (7x7)"],
                 "body": {"length": 7, "width": 7, "height": 0.6},
                 "pads": quad(12, 0.5, 3.375, 0.55, 0.3) + [("49", 0, 0, 5.6, 5.6)]},
}

# STM32F103
F103 = ("1 VBAT P; 2 PC13 B; 3 PC14/OSC32_IN B; 4 PC15/OSC32_OUT B; 5 PD0/OSC_IN B; 6 PD1/OSC_OUT B; 7 NRST B"
        "; 8 VSSA P; 9 VDDA P; 10 PA0 B; 11 PA1 B; 12 PA2 B; 13 PA3 B; 14 PA4 B; 15 PA5 B; 16 PA6 B; 17 PA7 B"
        "; 18 PB0 B; 19 PB1 B; 20 PB2 B; 21 PB10 B; 22 PB11 B; 23,35,47 VSS P; 24,36,48 VDD P; 25 PB12 B; 26 PB13 B"
        "; 27 PB14 B; 28 PB15 B; 29 PA8 B; 30 PA9 B; 31 PA10 B; 32 PA11 B; 33 PA12 B; 34 PA13 B; 37 PA14 B; 38 PA15 B"
        "; 39 PB3 B; 40 PB4 B; 41 PB5 B; 42 PB6 B; 43 PB7 B; 44 BOOT0 I; 45 PB8 B; 46 PB9 B")
f103_caps = [
    cap("c-vdd", "100nF", 1e-7, ["VDD", "VSS"], "one for each VDD pin", 36, quantity=3),
    cap("c-bulk", "4.7uF", 4.7e-6, ["VDD", "VSS"], "bulk capacitor, connected at the pin 48 supply", 36),
    cap("c-vdda-hf", "10nF", 1e-8, ["VDDA", "VSSA"], "analog supply decoupling", 36),
    cap("c-vdda", "1uF", 1e-6, ["VDDA", "VSSA"], "analog supply decoupling", 36),
]
for mpn, flash in (("STM32F103C8T6", 64), ("STM32F103CBT6", 128)):
    chip(mpn, "stm32f103c8.pdf", "DS5319 Rev 20", "lqfp48", "Cortex-M3", flash, 20, 72, 2.0, 3.6, F103, f103_caps,
         26, [100], 36, 67)

# STM32F411
F411 = F103.replace("5 PD0/OSC_IN B; 6 PD1/OSC_OUT B", "5 PH0/OSC_IN B; 6 PH1/OSC_OUT B") \
    .replace("22 PB11 B; 23,35,47 VSS P", "22 VCAP_1 S; 23,35,47,49 VSS P")
chip("STM32F411CEU6", "stm32f411ce.pdf", "DS10314 Rev 8", "ufqfpn48", "Cortex-M4F", 512, 128, 100, 1.7, 3.6, F411,
     [cap("c-vdd", "100nF", 1e-7, ["VDD", "VSS"], "one for each VDD pin", 60, quantity=3),
      cap("c-bulk", "4.7uF", 4.7e-6, ["VDD", "VSS"], "bulk capacitor on one VDD pin", 60),
      cap("c-vcap", "4.7uF", 4.7e-6, ["VCAP_1", "VSS"], "output capacitor of the internal regulator", 60,
          role="regulator capacitor"),
      cap("c-vdda-hf", "100nF", 1e-7, ["VDDA", "VSSA"], "analog supply decoupling", 60),
      cap("c-vdda", "1uF", 1e-6, ["VDDA", "VSSA"], "analog supply decoupling", 60)],
     35, [130], 60, 104, notes=["The exposed pad is recommended to be soldered to ground."])

# STM32F030
F030F4 = ("1 BOOT0 I; 2 PF0/OSC_IN B; 3 PF1/OSC_OUT B; 4 NRST B; 5 VDDA P; 6 PA0 B; 7 PA1 B; 8 PA2 B; 9 PA3 B"
          "; 10 PA4 B; 11 PA5 B; 12 PA6 B; 13 PA7 B; 14 PB1 B; 15 VSS P; 16 VDD P; 17 PA9 B; 18 PA10 B; 19 PA13 B; 20 PA14 B")
chip("STM32F030F4P6", "stm32f030f4.pdf", "DS9773 Rev 5", "tssop20", "Cortex-M0", 16, 4, 48, 2.4, 3.6, F030F4,
     [cap("c-vdd", "100nF", 1e-7, ["VDD", "VSS"], "supply decoupling", 42),
      cap("c-bulk", "4.7uF", 4.7e-6, ["VDD", "VSS"], "bulk capacitor", 42),
      cap("c-vdda-hf", "10nF", 1e-8, ["VDDA", "VSS"], "analog supply decoupling", 42),
      cap("c-vdda", "1uF", 1e-6, ["VDDA", "VSS"], "analog supply decoupling", 42)],
     27, [86], 42, 67)
F030C8 = F103.replace("1 VBAT P", "1 VDD P").replace("5 PD0/OSC_IN B; 6 PD1/OSC_OUT B", "5 PF0/OSC_IN B; 6 PF1/OSC_OUT B") \
    .replace("23,35,47 VSS P; 24,36,48 VDD P", "23,47 VSS P; 24,48 VDD P; 35 PF6 B; 36 PF7 B")
chip("STM32F030C8T6", "stm32f030f4.pdf", "DS9773 Rev 5", "lqfp48", "Cortex-M0", 64, 8, 48, 2.4, 3.6, F030C8,
     [cap("c-vdd", "100nF", 1e-7, ["VDD", "VSS"], "one for each VDD supply pair", 42, quantity=2),
      cap("c-bulk", "4.7uF", 4.7e-6, ["VDD", "VSS"], "bulk capacitor", 42),
      cap("c-vdda-hf", "10nF", 1e-8, ["VDDA", "VSSA"], "analog supply decoupling", 42),
      cap("c-vdda", "1uF", 1e-6, ["VDDA", "VSSA"], "analog supply decoupling", 42)],
     26, [80], 42, 67, notes=["Pin 1 is drawn as VDD on this part, not VBAT."])


def g_caps(page, supply="VDD/VDDA", ground="VSS/VSSA"):
    return [cap("c-vdd", "100nF", 1e-7, [supply, ground], "supply decoupling", page),
            cap("c-bulk", "4.7uF", 4.7e-6, [supply, ground], "bulk capacitor", page)]


def tssop_g(reset):
    return ("1 PB7/PB8 B; 2 PB9/PC14/OSC32_IN B; 3 PC15/OSC32_OUT B; 4 VDD/VDDA P; 5 VSS/VSSA P; 6 " + reset + " B"
            "; 7 PA0 B; 8 PA1 B; 9 PA2 B; 10 PA3 B; 11 PA4 B; 12 PA5 B; 13 PA6 B; 14 PA7 B; 15 PB0/PB1/PB2/PA8 B"
            "; 16 PA11/PA9 B; 17 PA12/PA10 B; 18 PA13 B; 19 PA15/PA14-BOOT0 B; 20 PB3/PB4/PB5/PB6 B")


def lqfp32_g(reset):
    return ("1 PB9 B; 2 PC14/OSC32_IN B; 3 PC15/OSC32_OUT B; 4 VDD/VDDA P; 5 VSS/VSSA P; 6 " + reset + " B; 7 PA0 B"
            "; 8 PA1 B; 9 PA2 B; 10 PA3 B; 11 PA4 B; 12 PA5 B; 13 PA6 B; 14 PA7 B; 15 PB0 B; 16 PB1 B; 17 PB2 B"
            "; 18 PA8 B; 19 PA9 B; 20 PC6 B; 21 PA10 B; 22 PA11/PA9 B; 23 PA12/PA10 B; 24 PA13 B; 25 PA14-BOOT0 B"
            "; 26 PA15 B; 27 PB3 B; 28 PB4 B; 29 PB5 B; 30 PB6 B; 31 PB7 B; 32 PB8 B")


G031 = ("stm32g031f6.pdf", "DS12992 Rev 4", )
chip("STM32G031F6P6", *G031, "tssop20", "Cortex-M0+", 32, 8, 64, 1.7, 3.6, tssop_g("PF2-NRST"), g_caps(44),
     32, [103], 44, 77, nrst_pin="PF2-NRST")
chip("STM32G031K8T6", *G031, "lqfp32", "Cortex-M0+", 64, 8, 64, 1.7, 3.6, lqfp32_g("PF2-NRST"), g_caps(44),
     33, [109], 44, 77, nrst_pin="PF2-NRST")
SO8 = ("1 PB7/PB8/PB9/PC14 B; 2 VDD/VDDA P; 3 VSS/VSSA P; 4 PA0/PA1/PA2/PF2-NRST B; 5 PA8/PA11/PB0/PB1 B"
       "; 6 PA12/PA10 B; 7 PA13 B; 8 PB5/PB6/PA14-BOOT0/PA15 B")
chip("STM32G031J6M6", *G031, "so8", "Cortex-M0+", 32, 8, 64, 1.7, 3.6, SO8, g_caps(44), 32, [98], 44, 77,
     nrst_pin="PA0/PA1/PA2/PF2-NRST", notes=["Several port pins share each package pin."])
G030 = ("stm32g030f6.pdf", "DS12991 Rev 6")
chip("STM32G030F6P6", *G030, "tssop20", "Cortex-M0+", 32, 8, 64, 2.0, 3.6, tssop_g("NRST"), g_caps(39),
     29, [87], 39, 67)
chip("STM32G030K6T6", *G030, "lqfp32", "Cortex-M0+", 32, 8, 64, 2.0, 3.6, lqfp32_g("NRST"), g_caps(39),
     29, [91], 39, 67)

# STM32C011
C011 = ("1 PB7 B; 2 PC14/OSCX_IN B; 3 PC15/OSCX_OUT B; 4 VDD/VDDA P; 5 VSS/VSSA P; 6 PF2-NRST B; 7 PA0 B; 8 PA1 B"
        "; 9 PA2 B; 10 PA3 B; 11 PA4 B; 12 PA5 B; 13 PA6 B; 14 PA7 B; 15 PA8 B; 16 PA11/PA9 B; 17 PA12/PA10 B"
        "; 18 PA13 B; 19 PA14-BOOT0 B; 20 PB6 B")
chip("STM32C011F6P6", "stm32c011f6.pdf", "DS13866 Rev 5", "tssop20", "Cortex-M0+", 32, 6, 48, 2.0, 3.6, C011,
     g_caps(35), 28, [88], 35, 65, nrst_pin="PF2-NRST")

# STM32F042
F042 = ("1 PB8-BOOT0 B; 2 PF0/OSC_IN B; 3 PF1/OSC_OUT B; 4 NRST B; 5 VDDA P; 6 PA0 B; 7 PA1 B; 8 PA2 B; 9 PA3 B"
        "; 10 PA4 B; 11 PA5 B; 12 PA6 B; 13 PA7 B; 14 PB1 B; 15 VSS P; 16 VDD P; 17 PA9/PA11 B; 18 PA10/PA12 B"
        "; 19 PA13 B; 20 PA14 B")
chip("STM32F042F6P6", "stm32f042f6.pdf", "DocID025832 Rev 5", "tssop20", "Cortex-M0", 32, 6, 48, 2.0, 3.6, F042,
     [cap("c-vdd", "100nF", 1e-7, ["VDD", "VSS"], "supply decoupling", 43),
      cap("c-bulk", "4.7uF", 4.7e-6, ["VDD", "VSS"], "bulk capacitor", 43),
      cap("c-vdda-hf", "10nF", 1e-8, ["VDDA", "VSS"], "analog supply decoupling", 43),
      cap("c-vdda", "1uF", 1e-6, ["VDDA", "VSS"], "analog supply decoupling", 43)],
     31, [109], 43, 78)

# STM32F072
F072 = F103.replace("5 PD0/OSC_IN B; 6 PD1/OSC_OUT B", "5 PF0/OSC_IN B; 6 PF1/OSC_OUT B") \
    .replace("23,35,47 VSS P; 24,36,48 VDD P", "23,35,47 VSS P; 24,48 VDD P; 36 VDDIO2 P")
chip("STM32F072CBT6", "stm32f072cb.pdf", "DS9826 Rev 6", "lqfp48", "Cortex-M0", 128, 16, 48, 2.0, 3.6, F072,
     [cap("c-vdd", "100nF", 1e-7, ["VDD", "VSS"], "one for each VDD pin", 49, quantity=2),
      cap("c-bulk", "4.7uF", 4.7e-6, ["VDD", "VSS"], "bulk capacitor", 49),
      cap("c-io2-hf", "100nF", 1e-7, ["VDDIO2", "VSS"], "second I/O supply decoupling", 49),
      cap("c-io2", "4.7uF", 4.7e-6, ["VDDIO2", "VSS"], "second I/O supply bulk capacitor", 49),
      cap("c-vdda-hf", "10nF", 1e-8, ["VDDA", "VSSA"], "analog supply decoupling", 49),
      cap("c-vdda", "1uF", 1e-6, ["VDDA", "VSSA"], "analog supply decoupling", 49)],
     34, [116], 49, 84)

# STM32F401
chip("STM32F401CCU6", "stm32f401cc.pdf", "DS9716 Rev 11", "ufqfpn48", "Cortex-M4F", 256, 64, 84, 1.7, 3.6, F411,
     [cap("c-vdd", "100nF", 1e-7, ["VDD", "VSS"], "one for each VDD pin", 56, quantity=3),
      cap("c-bulk", "4.7uF", 4.7e-6, ["VDD", "VSS"], "bulk capacitor on one VDD pin", 56),
      cap("c-vcap", "4.7uF", 4.7e-6, ["VCAP_1", "VSS"], "output capacitor of the internal regulator", 56,
          role="regulator capacitor"),
      cap("c-vdda-hf", "100nF", 1e-7, ["VDDA", "VSSA"], "analog supply decoupling", 56),
      cap("c-vdda", "1uF", 1e-6, ["VDDA", "VSSA"], "analog supply decoupling", 56)],
     33, [118], 56, 95, notes=["The exposed pad is taken to be ground, as on the other parts of this package."])

# STM32G431
G431 = ("1 VBAT P; 2 PC13 B; 3 PC14/OSC32_IN B; 4 PC15/OSC32_OUT B; 5 PF0/OSC_IN B; 6 PF1/OSC_OUT B; 7 PG10-NRST B"
        "; 8 PA0 B; 9 PA1 B; 10 PA2 B; 11 PA3 B; 12 PA4 B; 13 PA5 B; 14 PA6 B; 15 PA7 B; 16 PC4 B; 17 PB0 B; 18 PB1 B"
        "; 19 PB2 B; 20 VREF+ P; 21 VDDA P; 22 PB10 B; 23,35,48 VDD P; 24 PB11 B; 25 PB12 B; 26 PB13 B; 27 PB14 B"
        "; 28 PB15 B; 29 PC6 B; 30 PA8 B; 31 PA9 B; 32 PA10 B; 33 PA11 B; 34 PA12 B; 36 PA13 B; 37 PA14 B; 38 PA15 B"
        "; 39 PC10 B; 40 PC11 B; 41 PB3 B; 42 PB4 B; 43 PB5 B; 44 PB6 B; 45 PB7 B; 46 PB8-BOOT0 B; 47 PB9 B; 49 VSS P")
chip("STM32G431CBU6", "stm32g431cb.pdf", "DS12589 Rev 6", "ufqfpn48", "Cortex-M4F", 128, 32, 170, 1.71, 3.6, G431,
     [cap("c-vdd", "100nF", 1e-7, ["VDD", "VSS"], "one for each VDD pin", 68, quantity=3),
      cap("c-bulk", "4.7uF", 4.7e-6, ["VDD", "VSS"], "bulk capacitor", 68),
      cap("c-vdda-hf", "10nF", 1e-8, ["VDDA", "VSS"], "analog supply decoupling", 68),
      cap("c-vdda", "1uF", 1e-6, ["VDDA", "VSS"], "analog supply decoupling", 68),
      cap("c-vref-hf", "100nF", 1e-7, ["VREF+", "VSS"], "voltage reference decoupling", 68),
      cap("c-vref", "1uF", 1e-6, ["VREF+", "VSS"], "voltage reference decoupling", 68)],
     45, [168], 68, 117, nrst_pin="PG10-NRST", notes=["The SRAM figure includes the core coupled memory."])


# More parts: F405, F303, G0B1, L031, L432
def numbered(names):
    """Pin text from a list of names in pin order: ground and supply names are power pins."""
    power = ("VSS", "VDD", "VBAT", "VREF")
    out = []
    for number, name in enumerate(names.split(), 1):
        kind = "P" if name.startswith(power) else "W" if name.startswith("VCAP") else "I" if name == "BOOT0" else "B"
        out.append(f"{number} {name} {kind}")
    return "; ".join(out)


def vdd_caps(page, count, bulk, bulk_farads, vdda=None, vdda_name="VDDA", ground="VSS"):
    out = [cap("c-vdd", "100nF", 1e-7, ["VDD", ground], "one next to each VDD pin", page, quantity=count),
           cap("c-bulk", bulk, bulk_farads, ["VDD", ground], "bulk capacitor for the supply", page)]
    for ident, value, farads in vdda or ():
        out.append(cap(ident, value, farads, [vdda_name, ground], "analog supply", page))
    return out


KINDS["lqfp64"] = {"name": "LQFP-64", "size": "10x10 mm", "footprint": "lqfp-64-10x10-p0.5", "pitch": 0.5,
                   "model": "qfp", "strings": ["LQFP-64", "64-LQFP", "LQFP64", "64-LQFP (10x10)"], "count": 64,
                   "body": {"length": 10, "width": 10, "height": 1.6}, "pads": quad(16, 0.5, 5.75, 1.2, 0.3)}
KINDS["lqfp32l"] = dict(KINDS["lqfp32"], footprint="lqfp-32-7x7-p0.8-wide", pads=quad(8, 0.8, 4.25, 1.2, 0.5))
KINDS["ufqfpn32"] = {"name": "UFQFPN-32", "size": "5x5 mm", "footprint": "ufqfpn-32-5x5-p0.5-ep3.45", "pitch": 0.5,
                     "model": "qfn", "ep": True, "count": 33,
                     "strings": ["UFQFPN-32", "32-UFQFN Exposed Pad", "UFQFPN32", "32-UFQFPN (5x5)"],
                     "body": {"length": 5, "width": 5, "height": 0.6},
                     "pads": quad(8, 0.5, 2.35, 0.6, 0.3) + [("33", 0, 0, 3.45, 3.45)]}

chip("STM32F405RGT6", "stm32f405rg.pdf", "DS8626 Rev 12", "lqfp64", "Cortex-M4", 1024, 192, 168, 1.8, 3.6,
     numbered("VBAT PC13 PC14 PC15 PH0 PH1 NRST PC0 PC1 PC2 PC3 VSSA VDDA PA0 PA1 PA2 PA3 VSS VDD PA4 PA5 PA6 PA7 PC4 PC5 PB0 PB1 PB2 PB10 PB11 VCAP_1 VDD PB12 PB13 PB14 PB15 PC6 PC7 PC8 PC9 PA8 PA9 PA10 PA11 PA12 PA13 VCAP_2 VDD PA14 PA15 PC10 PC11 PC12 PD2 PB3 PB4 PB5 PB6 PB7 BOOT0 PB8 PB9 VSS VDD"),
     vdd_caps(79, 4, "4.7uF", 4.7e-6, [("c-vdda", "100nF", 1e-7), ("c-vdda-bulk", "1uF", 1e-6)]) + [
         cap("c-vcap1", "2.2uF", 2.2e-6, ["VCAP_1", "VSS"], "internal regulator output", 79),
         cap("c-vcap2", "2.2uF", 2.2e-6, ["VCAP_2", "VSS"], "internal regulator output", 79)],
     43, (169, 170), 79, 121,
     notes=["The datasheet prints no LQFP-64 footprint. Pads are calculated from the package table: 0.35 mm past the lead span, 0.1 mm inside the heel span."])

chip("STM32F303CCT6", "stm32f303cc.pdf", "DS9118 Rev 14", "lqfp48", "Cortex-M4", 256, 48, 72, 2.0, 3.6,
     numbered("VBAT PC13 PC14 PC15 PF0 PF1 NRST VSSA/VREF- VDDA PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0 PB1 PB2 PB10 PB11 VSS VDD PB12 PB13 PB14 PB15 PA8 PA9 PA10 PA11 PA12 PA13 VSS VDD PA14 PA15 PB3 PB4 PB5 PB6 PB7 BOOT0 PB8 PB9 VSS VDD"),
     vdd_caps(57, 3, "4.7uF", 4.7e-6, [("c-vdda", "10nF", 1e-8), ("c-vdda-bulk", "1uF", 1e-6)]),
     32, (132, 133), 57, 93, notes=["RAM is 40 KB of SRAM plus 8 KB of core coupled memory."])

chip("STM32G0B1CBT6", "stm32g0b1cb.pdf", "DS13560 Rev 6", "lqfp48", "Cortex-M0+", 128, 144, 64, 1.7, 3.6,
     numbered("PC13 PC14 PC15 VBAT VREF+ VDD/VDDA VSS/VSSA PF0 PF1 PF2-NRST PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0 PB1 PB2 PB10 PB11 PB12 PB13 PB14 PB15 PA8 PA9 PC6 PC7 PA10 PA11 PA12 PA13 PA14-BOOT0 PA15 PD0 PD1 PD2 PD3 PB3 PB4 PB5 PB6 PB7 PB8 PB9").replace("VDD/VDDA B", "VDD/VDDA P"),
     [cap("c-vdd", "100nF", 1e-7, ["VDD/VDDA", "VSS/VSSA"], "supply decoupling", 65),
      cap("c-bulk", "4.7uF", 4.7e-6, ["VDD/VDDA", "VSS/VSSA"], "supply decoupling", 65),
      cap("c-vref", "100nF", 1e-7, ["VREF+", "VSS/VSSA"], "only when the internal voltage reference is used", 65, required=False),
      cap("c-vref-bulk", "1uF", 1e-6, ["VREF+", "VSS/VSSA"], "only when the internal voltage reference is used", 65, required=False)],
     38, (134, 135, 136), 65, 99, nrst_pin="PF2-NRST", notes=["This is the standard pinout, without the separate VDDIO2 pin."])

chip("STM32L031K6T6", "stm32l031k6.pdf", "DS10668 Rev 6", "lqfp32l", "Cortex-M0+", 32, 8, 32, 1.65, 3.6,
     numbered("VDD PC14 PC15 NRST VDDA PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0 PB1 VSS VDD PA8 PA9 PA10 PA11 PA12 PA13 PA14 PA15 PB3 PB4 PB5 PB6 PB7 BOOT0 VSS"),
     vdd_caps(49, 2, "10uF", 1e-5, [("c-vdda", "100nF", 1e-7), ("c-vdda-bulk", "1uF", 1e-6)]),
     35, (104, 105), 49, 85)

chip("STM32L432KCU6", "stm32l432kc.pdf", "DS11451 Rev 4", "ufqfpn32", "Cortex-M4", 256, 64, 80, 1.71, 3.6,
     numbered("VDD PC14 PC15 NRST VDDA/VREF+ PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0 PB1 VSS VDD PA8 PA9 PA10 PA11 PA12 PA13 PA14 PA15 PB3 PB4 PB5 PB6 PB7 PH3-BOOT0 VSS") + "; 33 VSS P",
     vdd_caps(64, 2, "4.7uF", 4.7e-6, [("c-vdda", "10nF", 1e-8), ("c-vdda-bulk", "1uF", 1e-6)], "VDDA/VREF+"),
     51, (149, 150), 64, 113, notes=["The exposed pad is to be connected and soldered to ground."])
