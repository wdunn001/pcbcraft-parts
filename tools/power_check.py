#!/usr/bin/env python3
"""Self check for parts in the power category: pin and pad numbers, counts, sizes, parsing."""
import json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
MODELS = {"sot", "soic", "qfp", "qfn", "dip", "module"}
KINDS = {"near", "kelvin", "matched", "keep_out", "track_width", "other"}


def class_keys(name):
    keys = {}
    while name:
        data = json.loads((root / "classes" / f"{name}.json").read_text())
        keys.update({c["key"]: c for c in data["characteristics"]})
        name = data.get("parent")
    return keys


def typed(spec, value):
    kind = spec["type"]
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "boolean":
        return isinstance(value, bool)
    if kind == "enum":
        return value in spec["values"]
    return isinstance(value, str)


def sexpr(text):
    stack, top = [], []
    cur = top
    for tok in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+', text):
        if tok == "(":
            new = []
            cur.append(new)
            stack.append(cur)
            cur = new
        elif tok == ")":
            cur = stack.pop()  # IndexError on unbalanced input
        else:
            cur.append(tok.strip('"'))
    if stack or len(top) != 1:
        raise ValueError("unbalanced")
    return top[0]


def walk(node, head):
    if isinstance(node, list):
        if node and node[0] == head:
            yield node
        for child in node:
            yield from walk(child, head)


def get(node, head):
    return next(c for c in node if isinstance(c, list) and c[0] == head)


def check(folder):
    errs = []
    rec = json.loads((folder / "part.json").read_text())
    syms = list(folder.glob("*.kicad_sym"))
    mods = list(folder.glob("*.kicad_mod"))
    if len(syms) != 1 or len(mods) != 1:
        return ["expected one symbol and one footprint"]
    sym = sexpr(syms[0].read_text())
    mod = sexpr(mods[0].read_text())
    pins = [get(p, "number")[1] for p in walk(sym, "pin")]
    if len(pins) != len(set(pins)):
        errs.append("duplicate pin number")
    pads = []
    for p in walk(mod, "pad"):
        at, size = get(p, "at"), get(p, "size")
        pads.append((p[1], float(at[1]), float(at[2]), float(size[1]), float(size[2])))
    nums = {p[0] for p in pads}
    if set(pins) != nums:
        errs.append(f"pins {sorted(set(pins) - nums)} / pads {sorted(nums - set(pins))} unmatched")
    pkg = rec["package"]
    want = pkg["pins"]
    if len(nums) != want or sorted(map(int, nums)) != list(range(1, want + 1)):
        errs.append(f"expected pads 1..{want}, got {len(nums)}")
    if not isinstance(pkg["exposed_pad"], bool):
        errs.append("exposed_pad must be true or false")
    body = pkg["body"]
    for key, hi in (("length", 30), ("width", 30), ("height", 20)):
        if not 0.3 <= body[key] <= hi:
            errs.append(f"body {key} {body[key]} implausible")
    for i, a in enumerate(pads):
        if not (0.15 <= a[3] <= 15 and 0.15 <= a[4] <= 15):
            errs.append(f"pad {a[0]} size implausible")
        for b in pads[i + 1:]:
            gx = abs(a[1] - b[1]) - (a[3] + b[3]) / 2
            gy = abs(a[2] - b[2]) - (a[4] + b[4]) / 2
            if a[0] != b[0] and max(gx, gy) < 0.09:
                errs.append(f"pads {a[0]} and {b[0]} closer than 0.09 mm")
    model = rec["model_3d"]
    if set(model) != {"type", "length", "width", "height"} or model["type"] not in MODELS:
        errs.append("model_3d keys or type")
    keys = class_keys(rec["class"])
    for key, value in rec["characteristics"].items():
        spec = keys.get(key)
        if spec is None:
            errs.append(f"characteristic {key} not in class")
        elif not typed(spec, value):
            errs.append(f"characteristic {key} has wrong type or value {value!r}")
    names = {get(p, "name")[1] for p in walk(sym, "pin")}

    def known(pin):
        return pin in names or pin.startswith("#")

    ids = [p["id"] for p in rec["structure"]["positions"]]
    if len(ids) != len(set(ids)):
        errs.append("duplicate position id")
    for pos in rec["structure"]["positions"]:
        if not isinstance(pos["page"], int) or pos["page"] < 1:
            errs.append(f"position {pos['id']} without page")
        for pin in pos["pins"]:
            if not known(pin):
                errs.append(f"position {pos['id']} names unknown pin {pin}")
        req = pos["requirement"]
        allowed = class_keys(req["class"])
        for key in req.get("limits", {}):
            if key not in allowed:
                errs.append(f"position {pos['id']} limit {key} not in class {req['class']}")
    for rule in rec["design"]["rules"]:
        if rule["kind"] not in KINDS or not rule.get("page") or not all(map(known, rule["pins"])):
            errs.append(f"bad rule: {rule['text']}")
    src = rec["source"]
    if not src["datasheet_url"].startswith(("https://", "http://")) or not src["pages"]:
        errs.append("source incomplete")
    if rec["state"] != "generated":
        errs.append("state must be generated")
    for f in folder.iterdir():
        if "\u2014" in f.read_text():
            errs.append(f"long dash in {f.name}")
        if not re.fullmatch(r"[a-z0-9._-]+", f.name):
            errs.append(f"file name {f.name}")
    return errs


bad = count = 0
for pj in sorted(root.glob("parts/*/*/part.json")):
    if json.loads(pj.read_text()).get("category") != "power":
        continue
    count += 1
    try:
        errors = check(pj.parent)
    except Exception as exc:  # report a parse failure and keep going
        errors = [f"{type(exc).__name__}: {exc}"]
    for e in errors:
        bad += 1
        print(f"{pj.parent.relative_to(root)}: {e}")
print(f"{count} power parts checked, {bad} problems")
sys.exit(1 if bad else 0)
