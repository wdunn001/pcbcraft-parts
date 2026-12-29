#!/usr/bin/env python3
"""Check the parts written by tools/mcu_wireless_gen.py."""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import mcu_wireless_gen as gen  # noqa: E402


def parse(text):
    tokens = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text)
    stack = [[]]
    for t in tokens:
        if t == "(":
            stack.append([])
        elif t == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(t.strip('"'))
    assert len(stack) == 1 and len(stack[0]) == 1, "unbalanced"
    return stack[0][0]


def nodes(tree, head):
    if isinstance(tree, list):
        if tree and tree[0] == head:
            yield tree
        for child in tree:
            yield from nodes(child, head)


def child(node, head):
    return next(c for c in node if isinstance(c, list) and c[0] == head)


def class_keys(name):
    keys = set()
    while name:
        data = json.load(open(os.path.join(ROOT, "classes", name + ".json")))
        keys |= {c["key"] for c in data["characteristics"]}
        name = data.get("parent")
    return keys


def check(p):
    errors = []
    out = gen.folder(p)
    rec = json.load(open(os.path.join(out, "part.json")))
    sym = parse(open(os.path.join(out, gen.slug(p["part_number"]) + ".kicad_sym")).read())
    fp = parse(open(os.path.join(out, p["footprint"] + ".kicad_mod")).read())
    pin_list = [child(n, "number")[1] for n in nodes(sym, "pin")]
    names = {child(n, "name")[1] for n in nodes(sym, "pin")}
    pads = []
    for n in nodes(fp, "pad"):
        at, size = child(n, "at"), child(n, "size")
        pads.append((n[1], float(at[1]), float(at[2]), float(size[1]), float(size[2])))
    if len(pin_list) != len(set(pin_list)):
        errors.append("duplicate symbol pin number")
    if set(pin_list) != {q[0] for q in pads}:
        errors.append(f"pins and pads differ: {sorted(set(pin_list) ^ {q[0] for q in pads})}")
    if sorted(int(n) for n in pin_list) != list(range(1, len(pin_list) + 1)):
        errors.append("pin numbers are not 1..n")
    if rec["package"]["pins"] != len(pin_list):
        errors.append("pin count")
    if len(pin_list) != p["expect_pins"]:
        errors.append(f"expected {p['expect_pins']} pins, got {len(pin_list)}")
    for i, a in enumerate(pads):
        for b in pads[i + 1:]:
            gap_x = abs(a[1] - b[1]) - (a[3] + b[3]) / 2
            gap_y = abs(a[2] - b[2]) - (a[4] + b[4]) / 2
            if a[0] != b[0] and max(gap_x, gap_y) < 0.08:
                errors.append(f"pads {a[0]} and {b[0]} closer than 0.08 mm")
    body = rec["package"]["body"]
    if not (1 < body["width"] < 60 and 1 < body["length"] < 70 and 0.3 < body["height"] < 12):
        errors.append("body size")
    for n, x, y, w, h in pads:
        if abs(x) - w / 2 > body["width"] / 2 + 2 or abs(y) - h / 2 > body["length"] / 2 + 2:
            errors.append(f"pad {n} far from body")
        if min(w, h) < 0.15:
            errors.append(f"pad {n} too small")
    keys = class_keys(rec["class"])
    if set(rec["characteristics"]) - keys:
        errors.append(f"unknown characteristic {set(rec['characteristics']) - keys}")
    for part in rec["structure"]["integral"]:
        class_keys(part["class"])
    for pos in rec["structure"]["positions"]:
        for pin in pos["pins"]:
            if not pin.startswith("#") and pin not in names:
                errors.append(f"position {pos['id']} names unknown pin {pin}")
        limits = set(pos["requirement"].get("limits", {}))
        if limits - class_keys(pos["requirement"]["class"]):
            errors.append(f"position {pos['id']} limits {limits}")
    ids = [pos["id"] for pos in rec["structure"]["positions"]]
    if len(ids) != len(set(ids)):
        errors.append("duplicate position id")
    for rule in rec["design"]["rules"]:
        for pin in rule.get("pins", []):
            if pin not in names:
                errors.append(f"rule names unknown pin {pin}")
    text = json.dumps(rec)
    if "\u2014" in text or "/home/" in text or "/tmp/" in text:
        errors.append("forbidden text")
    return errors


if __name__ == "__main__":
    parts = gen.load()
    seen = [p["part_number"] for p in parts]
    bad = len(seen) != len(set(seen))
    for p in parts:
        for e in check(p):
            bad = True
            print(p["part_number"], e)
    print(f"{len(parts)} parts checked, {'FAILED' if bad else 'all passed'}")
    sys.exit(1 if bad else 0)
