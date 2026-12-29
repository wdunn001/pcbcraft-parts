#!/usr/bin/env python3
"""Write index.json from the part folders. Run from anywhere: python3 tools/index.py

PCBCraft reads the index to find a part by part number, alias or package text.
A folder that does not follow FORMAT.md is left out and named, and the exit code is 1.
"""
import hashlib, json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
NAME = re.compile(r"[a-z0-9_][a-z0-9._-]*")


def only(folder, ending):
    files = sorted(folder.glob(f"*{ending}"))
    if len(files) != 1:
        raise ValueError(f"needs exactly one {ending} file, has {len(files)}")
    return files[0]


def texts(value, what):
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ValueError(f"{what} must be a list of texts")
    return value


def numbers(text, head):
    """Pin or pad numbers in a symbol or footprint file."""
    pattern = r'\(number\s+"([^"]*)"' if head == "pin" else r'\(pad\s+"([^"]+)"'
    return set(re.findall(pattern, text))


def row(folder, seen):
    record = json.loads((folder / "part.json").read_text(encoding="utf-8"))
    symbol, footprint = only(folder, ".kicad_sym"), only(folder, ".kicad_mod")
    for name in (folder.parent.name, folder.name):
        if not NAME.fullmatch(name):
            raise ValueError(f"{name}: use lower case letters, digits, '.', '_' and '-'")
    for name in (symbol.name, footprint.name):
        if not NAME.fullmatch(name.lower()):
            raise ValueError(f"{name}: use letters, digits, '.', '_' and '-'")
    pins = numbers(symbol.read_text(encoding="utf-8"), "pin")
    pads = numbers(footprint.read_text(encoding="utf-8"), "pad")
    if not pins or pins != pads:
        raise ValueError(f"pins and pads differ: {sorted(pins ^ pads)}")
    if record["state"] not in ("generated", "checked"):
        raise ValueError("state must be generated or checked")
    maker, number = record["manufacturer"], record["part_number"]
    aliases = texts(record.get("aliases", []), "aliases")
    package = record["package"]
    packages = [package["name"], *texts(package.get("distributor_strings", []), "distributor_strings")]
    # An alias may repeat the part number; two parts may not claim the same one.
    for name in {n.strip().upper() for n in (number, *aliases)}:
        key = (maker.lower(), name)
        if key in seen:
            raise ValueError(f"{name} is also in {seen[key]}")
        seen[key] = folder.name
    digest = hashlib.sha256()
    for file in (folder / "part.json", symbol, footprint):
        digest.update(file.read_bytes())
    return {
        "manufacturer": maker,
        "part_number": number,
        "aliases": aliases,
        "class": record.get("class", ""),
        "packages": list(dict.fromkeys(packages)),
        "pins": len(pads),
        "state": record["state"],
        "path": folder.relative_to(root).as_posix(),
        "symbol": symbol.name,
        "footprint": footprint.name,
        "sha256": digest.hexdigest(),
    }


def main():
    rows, refused, seen = [], [], {}
    for record in sorted(root.glob("parts/*/*/part.json")):
        folder = record.parent
        try:
            rows.append(row(folder, seen))
        except (KeyError, TypeError, ValueError, OSError) as why:
            reason = f"missing {why}" if isinstance(why, KeyError) else why
            refused.append(f"{folder.relative_to(root)}: {reason}")
    lines = ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in rows)
    text = '{"version": 1, "parts": [\n' + lines + "\n]}\n"
    (root / "index.json").write_text(text, encoding="utf-8")
    print(f"{len(rows)} parts in index.json, {len(refused)} left out")
    print("\n".join(refused), end="\n" if refused else "")
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
