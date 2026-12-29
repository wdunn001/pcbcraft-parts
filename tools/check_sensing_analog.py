#!/usr/bin/env python3
"""Self-check for sensing and analog parts: files parse, pins match pads, classes and positions agree, sizes are plausible."""
import glob, json, os, re, sys

def parse(text):
    tok = re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()"]+', text)
    stack = [[]]
    for t in tok:
        if t == "(":
            stack.append([])
        elif t == ")":
            n = stack.pop()
            stack[-1].append(n)
        else:
            stack[-1].append(t.strip('"'))
    assert len(stack) == 1 and len(stack[0]) == 1, "unbalanced"
    return stack[0][0]

def find(node, key):
    if isinstance(node, list):
        if node and node[0] == key:
            yield node
        for c in node:
            yield from find(c, key)

def classkeys(root, name):
    keys = {}
    while name:
        j = json.load(open(f"{root}/classes/{name}.json"))
        keys.update({c["key"]: c for c in j.get("characteristics", [])})
        name = j.get("parent")
    return keys

def check(root, d):
    err = []
    r = json.load(open(d + "/part.json"))
    for k in "manufacturer part_number description category aliases package model_3d class characteristics structure design source state notes".split():
        if k not in r:
            return ["missing " + k]
    pn = os.path.basename(d)
    if pn != r["part_number"].lower() or not re.fullmatch(r"[a-z0-9._-]+", pn):
        err.append("folder name")
    if r["state"] != "generated":
        err.append("state")
    if not r["source"]["datasheet_url"].startswith("https://") or not r["source"]["pages"]["pinout"] or not r["source"]["pages"]["package"]:
        err.append("source")
    keys = classkeys(root, r["class"])
    for k, v in r["characteristics"].items():
        if k not in keys:
            err.append("unknown characteristic " + k)
        elif keys[k]["type"] in ("number", "integer") and not isinstance(v, (int, float)):
            err.append("characteristic type " + k)
        if k not in r["source"]["pages"]["characteristics"]:
            err.append("no page for " + k)
    sym = parse(open(f"{d}/{pn}.kicad_sym").read())
    mods = glob.glob(d + "/*.kicad_mod")
    if len(mods) != 1:
        return err + ["footprint count"]
    fp = parse(open(mods[0]).read())
    nums = [next(find(p, "number"))[1] for p in find(sym, "pin")]
    names = {next(find(p, "name"))[1] for p in find(sym, "pin")}
    for p in r["structure"]["positions"]:
        classkeys(root, p["requirement"]["class"])
        for n in p["pins"]:
            if not n.startswith("#") and n not in names:
                err.append(f"position {p['id']} unknown pin {n}")
        if not p["page"]:
            err.append("position without page " + p["id"])
    for rl in r["design"]["rules"]:
        for n in rl["pins"]:
            if n not in names:
                err.append("rule unknown pin " + n)
    if r["class"] == "ic.current_monitor" and not r["structure"]["integral"]:
        if not any(p["requirement"]["class"] == "resistor.shunt" for p in r["structure"]["positions"]):
            err.append("no shunt position")
        if not any(x["kind"] == "kelvin" for x in r["design"]["rules"]):
            err.append("no kelvin rule")
    pads = list(find(fp, "pad"))
    pnums = [p[1] for p in pads]
    if len(set(nums)) != len(nums):
        err.append("duplicate pin number")
    if set(nums) != set(pnums):
        err.append(f"pins {sorted(set(nums))} != pads {sorted(set(pnums))}")
    pk = r["package"]
    if len(set(nums)) != pk["pins"]:
        err.append(f"count {len(set(nums))} != {pk['pins']}")
    boxes = []
    for p in pads:
        at, size = next(find(p, "at")), next(find(p, "size"))
        x, y, w, h = float(at[1]), float(at[2]), float(size[1]), float(size[2])
        if not (0.1 <= w <= 30 and 0.1 <= h <= 30):
            err.append("pad size")
        boxes.append((p[1], x, y, w, h))
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a[0] != b[0] and abs(a[1]-b[1]) < (a[3]+b[3])/2 + 0.08 and abs(a[2]-b[2]) < (a[4]+b[4])/2 + 0.08:
                err.append(f"pads {a[0]} and {b[0]} closer than 0.08 mm")
    B = pk["body"]
    if not (0.5 <= B["length"] <= 60 and 0.5 <= B["width"] <= 60 and 0.2 <= B["height"] <= 30):
        err.append("body size")
    ex = max(abs(x) + w/2 for _, x, y, w, h in boxes)
    ey = max(abs(y) + h/2 for _, x, y, w, h in boxes)
    if ex > B["width"]/2 + 3 or ey > B["length"]/2 + 3 or max(ex*2 - B["width"], ey*2 - B["length"]) < -1.0:
        err.append(f"pads do not fit body: extent {2*ex:.2f}x{2*ey:.2f}")
    blob = "".join(open(f, encoding="utf-8").read() for f in glob.glob(d + "/*"))
    if re.search("\u2014|/tmp/|/home/", blob):
        err.append("forbidden text")
    return err

if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    n = bad = 0
    for f in sorted(glob.glob(root + "/parts/*/*/part.json")):
        if json.load(open(f))["source"].get("generator") != "pcbcraft-parts sensing-analog generator":
            continue
        n += 1
        e = check(root, os.path.dirname(f))
        if e:
            bad += 1
            print(os.path.relpath(os.path.dirname(f), root), "; ".join(dict.fromkeys(e)))
    print(f"checked {n}, failing {bad}")
    sys.exit(1 if bad else 0)
