# How the library is organized

The model is the equipment model used in enterprise asset management: a material master, classes with typed characteristics, and reference structures with named positions that other parts fill.

| Concept | Here | Where |
|---|---|---|
| Material master | A part that can be bought | `parts/<manufacturer>/<part-number>/` |
| Class and characteristics | What kind of thing it is and its typed values | `classes/*.json` |
| Reference structure | A template with named positions | `structure` in a part, or `assemblies/<name>/` |
| Position | One slot, with a requirement on what may fill it | an entry in `structure.positions` |
| Installed part | A real component in a real design | in the design project, never in this library |

## Rules

1. A part's identity does not depend on where it is used. It is stored once and referred to by manufacturer and part number.
2. Folders never encode the category. The class is data, so reclassifying a part moves no files.
3. A position states what it needs (a class and limits on characteristics). Candidate parts are suggestions that must meet it.
4. A position may be filled by a part that has its own structure. Nesting has no depth limit; cycles are not allowed.
5. **Integral** content is already inside the purchased part (the chip inside a module). It is never added to a bill of materials.
   **Required** positions must be added by the designer (the shunt of a current monitor). Counting one as the other buys a part twice or leaves it off.

## Classes

Each file in `classes/` declares one class:

```json
{ "class": "resistor.shunt", "parent": "resistor",
  "characteristics": [ { "key": "resistance", "type": "number", "unit": "ohm", "label": "Resistance" } ] }
```

`type` is `number`, `integer`, `string`, `boolean` or `enum` (with `values`). A class inherits its parent's characteristics. No characteristic is required, because datasheets differ; an unknown value is left out, never guessed. Add a key to the class before using it in a part. Values are stored in the declared unit.

## In part.json

```json
"class": "ic.current_monitor",
"characteristics": { "supply_voltage_max": 5.5 },
"structure": {
  "integral": [ { "role": "die", "class": "ic", "quantity": 1 } ],
  "positions": [
    { "id": "shunt", "role": "current shunt", "prefix": "R", "quantity": 1, "required": true,
      "requirement": { "class": "resistor.shunt", "limits": { "terminals": { "min": 4 } } },
      "pins": ["IN+", "IN-"],
      "value": "", "rating": "",
      "why": "the monitor measures the voltage across it",
      "page": 0,
      "candidates": [] }
  ]
}
```

A pin is a pin name of the symbol; an end that is not on the chip is `#name`. `structure.positions` replaces `design.required_parts`. `design.rules` stays for rules about the whole part.

## Assemblies

A circuit that no single part owns (for example a USB-C power input) is `assemblies/<name>/assembly.json`, with `name`, `description`, `ports` (the nets it exposes), `positions` as above, `rules`, `source` and `state`. An assembly may fill a position of another assembly.

## Open standards

| What | Standard | State |
|---|---|---|
| Part record for exchange (electrical, package, thermal, assembly, supply) | JEDEC JEP30 PartModel | Target. Not generated yet |
| 3D models | STEP (ISO 10303), one file per package, referred to by the part record | Accepted. Simple shapes are also described by parameters |
| Symbol and footprint | `.kicad_sym`, `.kicad_mod` open text formats | In use |

`part.json` is the working record. Companion circuits, positions and layout rules are this library's own additions.
