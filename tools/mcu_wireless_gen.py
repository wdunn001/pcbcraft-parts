#!/usr/bin/env python3
"""Write the microcontroller and wireless module parts from the data files.

Usage: python3 tools/mcu_wireless_gen.py [part-number ...]
The data files are tools/mcu_wireless_data_*.py. Every value in them was
transcribed from the datasheet named beside it.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERATOR = "tools/mcu_wireless_gen.py, values transcribed from the datasheet"
TYPES = {"P": "power_in", "W": "power_out", "I": "input", "O": "output",
         "B": "bidirectional", "N": "no_connect", "S": "passive",
         "D": "open_collector"}


def slug(text):
    return re.sub(r"[^a-z0-9._-]+", "-", text.lower()).strip("-")


def numbers(spec):
    out = []
    for item in spec.split(","):
        if re.fullmatch(r"\d+-\d+", item):
            a, b = map(int, item.split("-"))
            out += [str(n) for n in range(a, b + 1)]
        else:
            out.append(item)
    return out


def pins(text):
    """One 'numbers name type' entry per line or per ';'."""
    out = []
    for entry in re.split(r"[;\n]", text):
        entry = entry.strip()
        if entry:
            nums, name, kind = entry.split()
            out += [(n, name, TYPES[kind]) for n in numbers(nums)]
    return sorted(out, key=lambda p: (len(p[0]), p[0]))


def row(first, x, y, count, pitch, w, h, direction):
    """A line of pads starting at (x, y). direction: down, up, right, left."""
    dx, dy = {"down": (0, 1), "up": (0, -1), "right": (1, 0), "left": (-1, 0)}[direction]
    return [(str(first + i), x + dx * pitch * i, y + dy * pitch * i, w, h)
            for i in range(count)]


def grid(number, cx, cy, nx, ny, px, py, size_x, size_y=None):
    size_y = size_y or size_x
    return [(str(number), cx + (i - (nx - 1) / 2) * px, cy + (j - (ny - 1) / 2) * py,
             size_x, size_y) for i in range(nx) for j in range(ny)]


def num(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def footprint(p):
    name = p["footprint"]
    body_w, body_l = p["body"]["width"], p["body"]["length"]
    out = [f'(footprint "{name}" (version 20240108) (generator "pcbcraft_parts") (layer "F.Cu")',
           f'  (descr "{p["package_name"]}, {p["manufacturer"]}")',
           f'  (attr {"through_hole" if p.get("drill") else "smd"})']
    bx, by = body_w / 2, body_l / 2
    xs = [-bx, bx] + [x + s * w / 2 for _, x, y, w, h in p["pads"] for s in (-1, 1)]
    ys = [-by, by] + [y + s * h / 2 for _, x, y, w, h in p["pads"] for s in (-1, 1)]
    x1, x2 = min(xs) - 0.25, max(xs) + 0.25
    y1, y2 = min(ys) - 0.25, max(ys) + 0.25
    out.append(f'  (fp_text reference "REF**" (at 0 {num(y1 - 1)}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))')
    out.append(f'  (fp_text value "{name}" (at 0 {num(y2 + 1)}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')

    def box(a, b, c, d, width, layer):
        pts = [(a, b), (c, b), (c, d), (a, d), (a, b)]
        for s, e in zip(pts, pts[1:]):
            out.append(f'  (fp_line (start {num(s[0])} {num(s[1])}) (end {num(e[0])} {num(e[1])}) (stroke (width {width}) (type solid)) (layer "{layer}"))')

    box(-bx, -by, bx, by, 0.1, "F.Fab")
    box(x1, y1, x2, y2, 0.05, "F.CrtYd")
    first = p["pads"][0]
    mx = x1 - 0.2 if first[1] <= 0 else x2 + 0.2
    out.append(f'  (fp_circle (center {num(mx)} {num(first[2])}) (end {num(mx + 0.1)} {num(first[2])}) (stroke (width 0.12) (type solid)) (fill solid) (layer "F.SilkS"))')
    for n, x, y, w, h in p["pads"]:
        if p.get("drill"):
            shape = "rect" if n == "1" else ("oval" if w != h else "circle")
            out.append(f'  (pad "{n}" thru_hole {shape} (at {num(x)} {num(y)}) (size {num(w)} {num(h)}) (drill {num(p["drill"])}) (layers "*.Cu" "*.Mask"))')
        else:
            out.append(f'  (pad "{n}" smd roundrect (at {num(x)} {num(y)}) (size {num(w)} {num(h)}) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.0833))')
    out.append(")")
    return "\n".join(out) + "\n"


def symbol(p):
    name = p["part_number"]
    pl = p["pins"]
    half = (len(pl) + 1) // 2
    left, right = pl[:half], pl[half:][::-1]
    longest = max(len(n) for _, n, _ in pl)
    hw = max(7.62, 2.54 * int((longest * 1.1 + 2.54) / 2.54 + 1))
    top = 2.54 * ((half - 1) // 2 + 1)
    bottom = top - 2.54 * (half + 1)
    f = "(effects (font (size 1.27 1.27)))"
    hid = "(effects (font (size 1.27 1.27)) hide)"
    out = ['(kicad_symbol_lib (version 20231120) (generator "pcbcraft_parts")',
           f'  (symbol "{name}" (in_bom yes) (on_board yes)',
           f'    (property "Reference" "U" (at {num(-hw)} {num(top + 1.27)} 0) {f})',
           f'    (property "Value" "{name}" (at {num(-hw)} {num(bottom - 1.27)} 0) {f})',
           f'    (property "Footprint" "{p["footprint"]}" (at 0 0 0) {hid})',
           f'    (property "Datasheet" "{p["url"]}" (at 0 0 0) {hid})',
           f'    (property "Description" "{p["description"]}" (at 0 0 0) {hid})',
           f'    (symbol "{name}_0_1" (rectangle (start {num(-hw)} {num(top)}) (end {num(hw)} {num(bottom)}) (stroke (width 0.254) (type default)) (fill (type background))))',
           f'    (symbol "{name}_1_1"']
    for side, x, angle in ((left, -hw - 2.54, 0), (right, hw + 2.54, 180)):
        offset = 0 if angle == 0 else half - len(side)
        for i, (n, label, kind) in enumerate(side):
            y = top - 2.54 * (i + 1 + offset)
            out.append(f'      (pin {kind} line (at {num(x)} {num(y)} {angle}) (length 2.54) (name "{label}" {f}) (number "{n}" {f}))')
    out += ["    )", "  )", ")"]
    return "\n".join(out) + "\n"


def record(p):
    numbers_used = {n for n, _, _ in p["pins"]}
    body = p["body"]
    d = {
        "manufacturer": p["manufacturer"],
        "part_number": p["part_number"],
        "description": p["description"],
        "category": p.get("category", "mcu-wireless"),
        "aliases": p.get("aliases", []),
        "package": {
            "name": p["package_name"],
            "distributor_strings": p["distributor_strings"],
            "body": body,
            "pitch": p["pitch"],
            "pins": len(numbers_used),
            "exposed_pad": p["exposed_pad"],
        },
        "model_3d": dict(type=p["model"], **body),
        "class": p["class"],
        "characteristics": {k: v[0] for k, v in p.get("values", {}).items()},
        "structure": {"integral": p.get("integral", []), "positions": p.get("positions", [])},
        "design": {"rules": p.get("rules", [])},
        "source": {
            "datasheet_url": p["url"],
            "revision": p["revision"],
            "pages": p["pages"],
            "characteristic_pages": {k: v[1] for k, v in p.get("values", {}).items()},
            "generator": GENERATOR,
        },
        "state": "generated",
        "notes": p.get("notes", []),
    }
    return d


def load():
    parts = []
    env = {"pins": pins, "row": row, "grid": grid, "parts": parts}
    for path in sorted(glob.glob(os.path.join(ROOT, "tools", "mcu_wireless_data_*.py"))):
        with open(path) as fh:
            exec(compile(fh.read(), path, "exec"), dict(env))
    return parts


def folder(p):
    return os.path.join(ROOT, "parts", slug(p["manufacturer"]), slug(p["part_number"]))


def main(only):
    for p in load():
        if only and p["part_number"] not in only:
            continue
        out = folder(p)
        os.makedirs(out, exist_ok=True)
        files = {"part.json": json.dumps(record(p), indent=1) + "\n",
                 slug(p["part_number"]) + ".kicad_sym": symbol(p),
                 p["footprint"] + ".kicad_mod": footprint(p)}
        for name, text in files.items():
            with open(os.path.join(out, name), "w") as fh:
                fh.write(text)
    mark_list()


def mark_list():
    done = {(p["manufacturer"], p.get("list_name", p["part_number"])) for p in load()}
    path = os.path.join(ROOT, "lists", "mcu-wireless.md")
    lines = open(path).read().split("\n")
    for i, line in enumerate(lines):
        cells = [c.strip() for c in line.split("|")]
        if len(cells) == 6 and (cells[1], cells[2]) in done:
            cells[4] = "done"
            lines[i] = "| " + " | ".join(cells[1:5]) + " |"
    open(path, "w").write("\n".join(lines))


if __name__ == "__main__":
    main(set(sys.argv[1:]))
