#!/usr/bin/env python3
"""Check the parts listed as done in lists/connectors-basics.md.

Usage: python3 tools/connectors_basics_check.py  (from anywhere)
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
errors = []


def slug(s):
    return re.sub(r"[^a-z0-9._-]+", "-", s.lower()).strip("-")


def sexpr(text):
    """Parse an s-expression file; raise on unbalanced input."""
    stack = [[]]
    for tok in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+', text):
        if tok == "(":
            stack.append([])
        elif tok == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(tok.strip('"'))
    if len(stack) != 1 or len(stack[0]) != 1:
        raise ValueError("unbalanced")
    return stack[0][0]


def nodes(tree, head):
    if isinstance(tree, list):
        if tree and tree[0] == head:
            yield tree
        for child in tree:
            yield from nodes(child, head)


def class_keys(name):
    keys = set()
    while name:
        path = os.path.join(ROOT, "classes", name + ".json")
        if not os.path.exists(path):
            raise ValueError("unknown class " + name)
        data = json.load(open(path))
        keys |= {c["key"] for c in data["characteristics"]}
        name = data.get("parent")
    return keys


def check(folder, maker, number):
    def bad(msg):
        errors.append("%s/%s: %s" % (maker, number, msg))

    part = json.load(open(os.path.join(folder, "part.json")))
    if part["manufacturer"] != maker or part["part_number"] != number:
        bad("manufacturer or part number does not match the list")
    extra = set(part["characteristics"]) - class_keys(part["class"])
    if extra:
        bad("characteristics not in class: %s" % sorted(extra))
    sym = sexpr(open(os.path.join(folder, slug(number) + ".kicad_sym")).read())
    mods = glob.glob(os.path.join(folder, "*.kicad_mod"))
    if len(mods) != 1:
        return bad("expected one footprint")
    mod = sexpr(open(mods[0]).read())
    pins = [next(nodes(p, "number"))[1] for p in nodes(sym, "pin")]
    if len(pins) != len(set(pins)):
        bad("duplicate pin number")
    pads = [p for p in nodes(mod, "pad") if p[1]]
    padnums = {p[1] for p in pads}
    if set(pins) != padnums:
        bad("pins and pads differ: %s" % sorted(set(pins) ^ padnums))
    if part["package"]["pins"] != len(padnums):
        bad("package.pins differs from pad count")
    seen = {}
    boxes = []
    for p in nodes(mod, "pad"):
        x, y = map(float, next(nodes(p, "at"))[1:3])
        w, h = map(float, next(nodes(p, "size"))[1:3])
        if not (0.15 <= w <= 8 and 0.15 <= h <= 8 and abs(x) < 80 and abs(y) < 80):
            bad("implausible pad %s" % p[1])
        for d in nodes(p, "drill"):
            dw, dh = (map(float, d[2:4]) if d[1] == "oval" else (float(d[1]), float(d[1])))
            if p[2] == "thru_hole" and (dw >= w or dh >= h):
                bad("drill does not leave copper on pad %s" % p[1])
        if (x, y) in seen and p[1]:
            continue
        seen[(x, y)] = p[1]
        boxes.append((p[1], x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[0] != b[0] and a[1] < b[3] - 1e-6 and b[1] < a[3] - 1e-6 and a[2] < b[4] - 1e-6 and b[2] < a[4] - 1e-6:
                bad("pads %r and %r overlap" % (a[0], b[0]))
    body = part["package"]["body"]
    if not all(0.2 <= body[k] <= 120 for k in ("length", "width", "height")):
        bad("implausible body")
    if part["model_3d"]["type"] not in ("sot", "soic", "qfp", "qfn", "dip", "module"):
        bad("unknown model type")
    for pos in part["structure"]["positions"]:
        names = {next(nodes(p, "name"))[1] for p in nodes(sym, "pin")}
        if any(n not in names and not n.startswith("#") for n in pos["pins"]):
            bad("position %s names an unknown pin" % pos["id"])
    if part["state"] != "generated" or not part["source"]["datasheet_url"].startswith("https://"):
        bad("state or datasheet address")


count = 0
for line in open(os.path.join(ROOT, "lists", "connectors-basics.md")):
    cells = [c.strip() for c in line.split("|")]
    if len(cells) == 6 and cells[4] == "done":
        maker, number = cells[1], cells[2]
        folder = os.path.join(ROOT, "parts", slug(maker), slug(number))
        try:
            check(folder, maker, number)
        except (OSError, ValueError, KeyError, StopIteration) as exc:
            errors.append("%s/%s: %r" % (maker, number, exc))
        count += 1
print("\n".join(errors))
print("%d parts checked, %d problems" % (count, len(errors)))
sys.exit(1 if errors else 0)
