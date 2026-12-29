# Espressif modules. Coordinates in mm, origin at the body centre, y down.
BASE = "https://www.espressif.com/sites/default/files/documentation/"


def cap(ident, role, value, pins_, why, page, farads):
    return {"id": ident, "role": role, "prefix": "C", "quantity": 1, "required": True,
            "requirement": {"class": "capacitor", "limits": {"capacitance": {"min": farads, "max": farads}}},
            "pins": pins_, "value": value, "rating": "", "why": why, "page": page, "candidates": []}


def res(ident, role, value, pins_, why, page, ohms):
    return {"id": ident, "role": role, "prefix": "R", "quantity": 1, "required": True,
            "requirement": {"class": "resistor", "limits": {"resistance": {"min": ohms, "max": ohms}}},
            "pins": pins_, "value": value, "rating": "", "why": why, "page": page, "candidates": []}


def circuit(page, bulk, pullups=()):
    out = [cap("c-bulk", "supply capacitor", bulk, ["3V3", "GND"], "supply decoupling", page, float(bulk[:-2]) * 1e-6),
           cap("c-hf", "supply capacitor", "0.1uF", ["3V3", "GND"], "supply decoupling", page, 1e-7),
           res("r-en", "enable pull-up", "10k", ["EN", "3V3"], "RC delay so the supply is stable before the chip starts", page, 10000),
           cap("c-en", "enable delay capacitor", "1uF", ["EN", "GND"], "RC delay so the supply is stable before the chip starts", page, 1e-6)]
    for pin in pullups:
        out.append(res("r-" + pin.lower(), "strapping pull-up", "10k", [pin, "3V3"],
                       "pull-up drawn in the peripheral schematic for this strapping pin", page, 10000))
    return out


def module(mpn, ds, rev, l, w, h, pitch, chip, protocols, pintext, count, pads, antenna,
           pages, bulk, pullups=(), aliases=(), notes=(), extra=()):
    rules = [{"kind": "keep_out", "pins": [], "text": "Keep copper and parts out of the antenna area of the module.",
              "page": pages["package"][-1], "area": [-w / 2, -l / 2, w / 2, round(-l / 2 + antenna, 3)]},
             {"kind": "near", "pins": ["3V3"], "text": "Place the supply capacitors next to the 3V3 pin.",
              "page": pages["application"][0]}]
    rules += list(extra)
    parts.append({
        "manufacturer": "Espressif", "part_number": mpn, "list_name": mpn,
        "description": f"{protocols} module with {chip}",
        "aliases": list(aliases),
        "package_name": f"{mpn} module",
        "distributor_strings": ["Module", "SMD Module", f"SMD,{w:g}x{l:g}mm"],
        "footprint": mpn.lower(),
        "body": {"length": l, "width": w, "height": h},
        "pitch": pitch, "exposed_pad": True, "model": "module",
        "class": "module.wireless",
        "values": {"supply_voltage_min": (3.0, pages["supply"]), "supply_voltage_max": (3.6, pages["supply"]),
                   "protocols": (protocols, 1)},
        "integral": [{"role": "system on chip", "class": "ic.microcontroller", "quantity": 1},
                     {"role": "flash", "class": "ic.memory", "quantity": 1},
                     {"role": "crystal", "class": "crystal", "quantity": 1}],
        "positions": circuit(pages["application"][0], bulk, pullups),
        "rules": rules,
        "url": BASE + ds, "revision": rev,
        "pages": {k: v for k, v in pages.items() if k != "supply"},
        "pins": pins(pintext), "expect_pins": count, "pads": pads,
        "notes": ["The enable resistor and capacitor values are the usual values given in the text; the datasheet says to tune them to the supply."] + list(notes),
    })


def castellated(w, l, pin1_y, left, bottom, right, pitch, bottom_x=None):
    """Pads of 1.5 x 0.9 mm on columns 0.25 mm inside the body edge."""
    x = w / 2 - 0.25
    y1 = -l / 2 + pin1_y
    out = row(1, -x, y1, left, pitch, 1.5, 0.9, "down")
    if bottom:
        out += row(left + 1, -w / 2 + bottom_x, l / 2 - 0.25, bottom, pitch, 0.9, 1.5, "right")
    out += row(left + bottom + 1, x, y1 + pitch * (right - 1), right, pitch, 1.5, 0.9, "up")
    return out


S3W_PINS = """1,40,41 GND P; 2 3V3 P; 3 EN I; 4 IO4 B; 5 IO5 B; 6 IO6 B; 7 IO7 B; 8 IO15 B; 9 IO16 B
10 IO17 B; 11 IO18 B; 12 IO8 B; 13 IO19 B; 14 IO20 B; 15 IO3 B; 16 IO46 B; 17 IO9 B; 18 IO10 B; 19 IO11 B
20 IO12 B; 21 IO13 B; 22 IO14 B; 23 IO21 B; 24 IO47 B; 25 IO48 B; 26 IO45 B; 27 IO0 B; 28 IO35 B; 29 IO36 B
30 IO37 B; 31 IO38 B; 32 IO39 B; 33 IO40 B; 34 IO41 B; 35 IO42 B; 36 RXD0 B; 37 TXD0 B; 38 IO2 B; 39 IO1 B"""
module("ESP32-S3-WROOM-1", "esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf", "v1.8", 25.5, 18, 3.1, 1.27,
       "ESP32-S3", "Wi-Fi 802.11 b/g/n and Bluetooth LE", S3W_PINS, 41,
       castellated(18, 25.5, 7.49, 14, 12, 14, 1.27, 2.015) + grid(41, -1.5, 25.5 / 2 - 10.29, 3, 3, 1.4, 1.4, 0.9),
       6, {"pinout": [10, 11, 12], "package": [42, 45], "application": [41], "supply": 2}, "22uF",
       aliases=["ESP32-S3-WROOM-1-" + s for s in "N4 N8 N16 H4 N4R2 N8R2 N16R2 N4R8 N8R8 N16R8 N16R16V".split()],
       notes=["IO35, IO36 and IO37 are not free on variants with octal PSRAM.",
              "IO47 and IO48 run at 1.8 V on the R16V variants."])

W32E_PINS = """1,15,38,39 GND P; 2 3V3 P; 3 EN I; 4 SENSOR_VP I; 5 SENSOR_VN I; 6 IO34 I; 7 IO35 I; 8 IO32 B
9 IO33 B; 10 IO25 B; 11 IO26 B; 12 IO27 B; 13 IO14 B; 14 IO12 B; 16 IO13 B; 17-22,32 NC N; 23 IO15 B
24 IO2 B; 25 IO0 B; 26 IO4 B; 27 IO16 B; 28 IO17 B; 29 IO5 B; 30 IO18 B; 31 IO19 B; 33 IO21 B
34 RXD0 B; 35 TXD0 B; 36 IO22 B; 37 IO23 B"""
module("ESP32-WROOM-32E", "esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf", "v2.1", 25.5, 18, 3.1, 1.27,
       "ESP32-D0WD-V3", "Wi-Fi 802.11 b/g/n and Bluetooth 4.2 BR/EDR and LE", W32E_PINS, 39,
       castellated(18, 25.5, 7.49, 14, 10, 14, 1.27, 3.285) + grid(39, -1.5, 25.5 / 2 - 10.29, 3, 3, 1.4, 1.4, 0.9),
       6.19, {"pinout": [10, 11, 12], "package": [40, 43], "application": [39], "supply": 2}, "22uF",
       aliases=["ESP32-WROOM-32E-" + s for s in "N4 N8 N16 H4 H8 N4R2 N8R2 N16R2".split()],
       notes=["IO16 is connected to the PSRAM on variants that have it."],
       extra=[{"kind": "other", "pins": ["IO12"], "text": "IO12 must be low while the module powers on.", "page": 39}])

C3W_PINS = """1 3V3 P; 2 EN I; 3 IO4 B; 4 IO5 B; 5 IO6 B; 6 IO7 B; 7 IO8 B; 8 IO9 B; 9,19 GND P; 10 IO10 B
11 RXD B; 12 TXD B; 13 IO18 B; 14 IO19 B; 15 IO3 B; 16 IO2 B; 17 IO1 B; 18 IO0 B"""
module("ESP32-C3-WROOM-02", "esp32-c3-wroom-02_datasheet_en.pdf", "v1.7", 20, 18, 3.2, 1.5,
       "ESP32-C3", "Wi-Fi 802.11 b/g/n and Bluetooth LE", C3W_PINS, 19,
       castellated(18, 20, 7.1, 9, 0, 9, 1.5) + grid(19, 0.96, 10 - 6.7, 3, 3, 1.1, 1.1, 0.7),
       6, {"pinout": [10, 11], "package": [34, 37], "application": [33], "supply": 3}, "10uF", ["IO2", "IO8"],
       aliases=["ESP32-C3-WROOM-02-" + s for s in "N4 N8 H4".split()])


def lga(body_w, body_l, edge, side, ends, corner, corner_size, pitch, row_pos, col_pos, cy, order):
    """Land grid: left, bottom, right, top rows counter clockwise, then corner pads."""
    half_side, half_end = pitch * (side - 1) / 2, pitch * (ends - 1) / 2
    out = row(1, -col_pos, cy - half_side, side, pitch, 0.8, edge, "down")
    out += row(side + 1, -half_end, cy + row_pos, ends, pitch, edge, 0.8, "right")
    out += row(side + ends + 1, col_pos, cy + half_side, side, pitch, 0.8, edge, "up")
    out += row(2 * side + ends + 1, half_end, cy - row_pos, ends, pitch, edge, 0.8, "left")
    spots = {"TL": (-corner, -corner), "TR": (corner, -corner), "BL": (-corner, corner), "BR": (corner, corner)}
    for number, where in order:
        x, y = spots[where]
        out.append((str(number), x, cy + y, corner_size, corner_size))
    return out


def lga_c(cy):
    return lga(13.2, 16.6, 0.4, 11, 13, 4.95, 0.7, 0.8, 4.9, 5.9, cy,
               [(50, "TR"), (51, "BR"), (52, "BL"), (53, "TL")])


def lga_c_full():
    # Corner pads are 11.9 mm apart across and 9.9 mm apart down.
    out = [p if int(p[0]) < 50 else (p[0], 5.95 if p[1] > 0 else -5.95, p[2], p[3], p[4]) for p in lga_c(2.7)]
    return out + grid(49, 0, 2.7, 3, 3, 1.975, 1.975, 1.45)


C3M_PINS = """1,2,11,14,36-53 GND P; 3 3V3 P; 4,7,9,10,15,17,24,25,28,29,32-35 NC N; 5 IO2 B; 6 IO3 B; 8 EN I
12 IO0 B; 13 IO1 B; 16 IO10 B; 18 IO4 B; 19 IO5 B; 20 IO6 B; 21 IO7 B; 22 IO8 B; 23 IO9 B
26 IO18 B; 27 IO19 B; 30 RXD0 B; 31 TXD0 B"""
EPAD_NOTE = "The corner chamfer of one exposed pad square is not drawn."
module("ESP32-C3-MINI-1", "esp32-c3-mini-1_datasheet_en.pdf", "v2.3", 16.6, 13.2, 2.4, 0.8,
       "ESP32-C3", "Wi-Fi 802.11 b/g/n and Bluetooth LE", C3M_PINS, 53, lga_c_full(),
       5.4, {"pinout": [10, 11], "package": [35, 38], "application": [34], "supply": 3}, "10uF", ["IO2", "IO8"],
       aliases=["ESP32-C3-MINI-1-" + s for s in "N4 H4 N4X H4X H8X".split()], notes=[EPAD_NOTE])

C6M_PINS = """1,2,11,14,36-53 GND P; 3 3V3 P; 4,7,21,32-35 NC N; 5 IO2 B; 6 IO3 B; 8 EN I; 9 IO4 B; 10 IO5 B
12 IO0 B; 13 IO1 B; 15 IO6 B; 16 IO7 B; 17 IO12 B; 18 IO13 B; 19 IO14 B; 20 IO15 B; 22 IO8 B; 23 IO9 B
24 IO18 B; 25 IO19 B; 26 IO20 B; 27 IO21 B; 28 IO22 B; 29 IO23 B; 30 RXD0 B; 31 TXD0 B"""
module("ESP32-C6-MINI-1", "esp32-c6-mini-1_mini-1u_datasheet_en.pdf", "v1.5", 16.6, 13.2, 2.4, 0.8,
       "ESP32-C6", "Wi-Fi 6, Bluetooth LE, Zigbee and Thread", C6M_PINS, 53, lga_c_full(),
       5.4, {"pinout": [10, 11], "package": [41, 44], "application": [40], "supply": 3}, "22uF", ["IO8"],
       aliases=["ESP32-C6-MINI-1-" + s for s in "N4 H4 H8".split()], notes=[EPAD_NOTE])

S3M_PINS = """1,2,42,43,46-65 GND P; 3 3V3 P; 4 IO0 B; 5 IO1 B; 6 IO2 B; 7 IO3 B; 8 IO4 B; 9 IO5 B; 10 IO6 B
11 IO7 B; 12 IO8 B; 13 IO9 B; 14 IO10 B; 15 IO11 B; 16 IO12 B; 17 IO13 B; 18 IO14 B; 19 IO15 B; 20 IO16 B
21 IO17 B; 22 IO18 B; 23 IO19 B; 24 IO20 B; 25 IO21 B; 26 IO26 B; 27 IO47 B; 28 IO33 B; 29 IO34 B
30 IO48 B; 31 IO35 B; 32 IO36 B; 33 IO37 B; 34 IO38 B; 35 IO39 B; 36 IO40 B; 37 IO41 B; 38 IO42 B
39 TXD0 B; 40 RXD0 B; 41 IO45 B; 44 IO46 B; 45 EN I"""
module("ESP32-S3-MINI-1", "esp32-s3-mini-1_mini-1u_datasheet_en.pdf", "v1.7", 20.5, 15.4, 2.4, 0.85,
       "ESP32-S3", "Wi-Fi 802.11 b/g/n and Bluetooth LE", S3M_PINS, 65,
       lga(15.4, 20.5, 0.4, 15, 15, 7.0, 0.8, 0.85, 7.0, 7.0, 2.55,
           [(62, "TL"), (63, "BL"), (64, "BR"), (65, "TR")]) + grid(61, 0, 2.55, 3, 3, 1.65, 1.65, 1.2),
       5.05, {"pinout": [10, 11, 12], "package": [42, 45], "application": [41], "supply": 2}, "22uF",
       aliases=["ESP32-S3-MINI-1-" + s for s in "N8 N4R2 H4R2".split()],
       notes=[EPAD_NOTE, "IO26 is connected to the PSRAM on variants ending in N4R2."])

C6W_PINS = """1,28,29 GND P; 2 3V3 P; 3 EN I; 4 IO4 B; 5 IO5 B; 6 IO6 B; 7 IO7 B; 8 IO0 B; 9 IO1 B; 10 IO8 B
11 IO10 B; 12 IO11 B; 13 IO12 B; 14 IO13 B; 15 IO9 B; 16 IO18 B; 17 IO19 B; 18 IO20 B; 19 IO21 B; 20 IO22 B
21 IO23 B; 22 NC N; 23 IO15 B; 24 RXD0 B; 25 TXD0 B; 26 IO3 B; 27 IO2 B"""
module("ESP32-C6-WROOM-1", "esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf", "v1.4", 25.5, 18, 3.1, 1.27,
       "ESP32-C6", "Wi-Fi 6, Bluetooth LE, Zigbee and Thread", C6W_PINS, 29,
       castellated(18, 25.5, 7.49, 14, 0, 14, 1.27) + grid(29, -1.505, 25.5 / 2 - 12.29, 3, 3, 1.25, 1.25, 0.8),
       6, {"pinout": [10, 11], "package": [41, 44], "application": [40], "supply": 3}, "22uF", ["IO8"],
       aliases=["ESP32-C6-WROOM-1-" + s for s in "N4 N8 N16 H4".split()])

WRV_PINS = """1,15,38,39 GND P; 2 3V3 P; 3 EN I; 4 SENSOR_VP I; 5 SENSOR_VN I; 6 IO34 I; 7 IO35 I; 8 IO32 B
9 IO33 B; 10 IO25 B; 11 IO26 B; 12 IO27 B; 13 IO14 B; 14 IO12 B; 16 IO13 B; 17-22,27,28,32 NC N; 23 IO15 B
24 IO2 B; 25 IO0 B; 26 IO4 B; 29 IO5 B; 30 IO18 B; 31 IO19 B; 33 IO21 B; 34 RXD0 B; 35 TXD0 B; 36 IO22 B
37 IO23 B"""
module("ESP32-WROVER-E", "esp32-wrover-e_esp32-wrover-ie_datasheet_en.pdf", "v2.4", 31.4, 18, 3.3, 1.27,
       "ESP32-D0WD-V3 and PSRAM", "Wi-Fi 802.11 b/g/n and Bluetooth 4.2 BR/EDR and LE", WRV_PINS, 39,
       castellated(18, 31.4, 7.44, 19, 0, 19, 1.27) + grid(39, -1.5, 31.4 / 2 - 16.16, 3, 3, 1.4, 1.4, 0.9),
       6.22, {"pinout": [11, 12], "package": [41, 45], "application": [40], "supply": 2}, "22uF",
       aliases=["ESP32-WROVER-E-" + s for s in "N4R2 N8R2 N16R2 N4R8 N8R8 N16R8".split()],
       extra=[{"kind": "other", "pins": ["IO12"], "text": "IO12 must be low while the module powers on.", "page": 40}])

H2M_PINS = """1,2,11,14,36-53 GND P; 3 3V3 P; 4,7,17,28,29,32-35 NC N; 5 IO2 B; 6 IO3 B; 8 EN I; 9 IO0 B; 10 IO1 B
12 IO13 B; 13 IO14 B; 15 VBAT P; 16 IO12 B; 18 IO4 B; 19 IO5 B; 20 IO10 B; 21 IO11 B; 22 IO8 B; 23 IO9 B
24 IO22 B; 25 IO25 B; 26 IO26 B; 27 IO27 B; 30 RXD0 B; 31 TXD0 B"""
module("ESP32-H2-MINI-1", "esp32-h2-mini-1_mini-1u_datasheet_en.pdf", "v1.6", 16.6, 13.2, 2.4, 0.8,
       "ESP32-H2", "Bluetooth LE, Zigbee and Thread", H2M_PINS, 53, lga_c_full(),
       5.4, {"pinout": [9, 10], "package": [35, 38], "application": [34], "supply": 10}, "10uF", ["IO8"],
       aliases=["ESP32-H2-MINI-1-H2S", "ESP32-H2-MINI-1-H4S"],
       notes=[EPAD_NOTE, "VBAT is connected to the module 3V3 supply by default."])

seq = lambda first, last, name: "".join(f"; {n} IO{name + n - first} B" for n in range(first, last + 1))

S2M_PINS = ("1,2,30,42,43,46-65 GND P; 3 3V3 P" + seq(4, 25, 0)
            + "; 26 IO26 B; 27 NC N; 28 IO33 B; 29 IO34 B" + seq(31, 38, 35)
            + "; 39 TXD0 B; 40 RXD0 B; 41 IO45 B; 44 IO46 I; 45 EN I")
module("ESP32-S2-MINI-1", "esp32-s2-mini-1_esp32-s2-mini-1u_datasheet_en.pdf", "v1.6", 20, 15.4, 2.4, 0.85,
       "ESP32-S2", "Wi-Fi 802.11 b/g/n", S2M_PINS, 65,
       lga(15.4, 20, 0.4, 15, 15, 7.0, 0.8, 0.85, 7.0, 7.0, 2.3,
           [(62, "TL"), (63, "BL"), (64, "BR"), (65, "TR")]) + grid(61, 0, 2.3, 3, 3, 1.65, 1.65, 1.2),
       4.5, {"pinout": [10, 11, 12], "package": [24, 25], "application": [23], "supply": 2}, "22uF",
       notes=[EPAD_NOTE, "Not recommended for new designs."])

S2W_PINS = ("1,26,42,43 GND P; 2 3V3 P" + seq(3, 24, 0) + "; 25 IO26 B" + seq(27, 36, 33)
            + "; 37 TXD0 B; 38 RXD0 B; 39 IO45 B; 40 IO46 I; 41 EN I")
module("ESP32-S2-WROOM", "esp32-s2-wroom_esp32-s2-wroom-i_datasheet_en.pdf", "v1.5", 31, 18, 3.3, 1.5,
       "ESP32-S2", "Wi-Fi 802.11 b/g/n", S2W_PINS, 43,
       castellated(18, 31, 7.5, 16, 10, 16, 1.5, 2.25) + grid(43, -1.19, 0.05, 3, 3, 1.5, 1.5, 1.0),
       6.22, {"pinout": [9, 10, 11], "package": [23, 25], "application": [22], "supply": 2}, "22uF",
       notes=["End of life."])

PICO_PINS = """1,2,11,14,36-53 GND P; 3 3V3 P; 4 I36 I; 5 I37 I; 6 I38 I; 7 I39 I; 8 EN I; 9 I34 I; 10 I35 I
12 IO32 B; 13 IO33 B; 15 IO25 B; 16 IO26 B; 17 IO27 B; 18 IO14 B; 19 IO12 B; 20 IO13 B; 21 IO15 B; 22 IO2 B
23 IO0 B; 24 IO4 B; 25,32 NC N; 26 IO20 B; 27 IO7 B; 28 IO8 B; 29 IO5 B; 30 RXD0 B; 31 TXD0 B; 33 IO19 B
34 IO22 B; 35 IO21 B"""
module("ESP32-PICO-MINI-02", "esp32-pico-mini-02_datasheet_en.pdf", "v1.8", 16.6, 13.2, 2.4, 0.8,
       "ESP32-PICO-V3-02", "Wi-Fi 802.11 b/g/n, Bluetooth and Bluetooth LE", PICO_PINS, 53, lga_c_full(),
       5.4, {"pinout": [10, 11, 12], "package": [42, 45], "application": [41], "supply": 2}, "22uF",
       notes=[EPAD_NOTE, "Not recommended for new designs.", "IO12 should be kept low while the module powers on."])
