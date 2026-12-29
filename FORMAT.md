# Part format

One folder per part: `parts/<manufacturer>/<part-number>/` (lower case, only letters, digits, `.`, `_` and `-`). The manufacturer folder is the full company name (`texas-instruments`, `stmicroelectronics`, `diodes-incorporated`), never a short form.

| File | Content |
|---|---|
| `part.json` | The record below |
| `<part-number>.kicad_sym` | Symbol library with one symbol |
| `<package>.kicad_mod` | Footprint. Its pad numbers match the symbol pin numbers |
| `<package>.step` | 3D model (ISO 10303), where one exists. Made for this library or openly licensed. The part record points to it |

## part.json

- `manufacturer`, `part_number`, `description`, `category`
- `aliases`: orderable part numbers that share this symbol and footprint
- `package`: `name`, `distributor_strings` (package text as distributors write it), `body` (`{"length", "width", "height"}` in mm), `pitch`, `pins` (number of pads including the exposed pad), `exposed_pad` (true or false)
- `model_3d`: `{"type": "sot|soic|qfp|qfn|dip|module", "length", "width", "height"}`
- `class`, `characteristics`, `structure`: see STRUCTURE.md
- `design.rules[]`: `{"kind": "near|kelvin|matched|keep_out|track_width|other", "pins": [..], "value_mm": 3.0, "text": "one sentence", "page": 27}`; a `keep_out` adds `"area": [x1, y1, x2, y2]` in footprint coordinates
- `source`: `datasheet_url`, `revision`, `pages` (`{"pinout": [..], "package": [..], "application": [..]}`), `generator`
- `state`: `generated` or `checked`
- `notes`: a list of sentences about anything uncertain

`index.json` at the root is written by a tool from the part folders. Do not edit it by hand.

## Rules

- Every number and pin comes from a datasheet that was read for this part. Nothing from memory. If a value cannot be read, leave the part out and say why in the list.
- Footprints follow the manufacturer's recommended land pattern when the datasheet has one. Otherwise say in `notes` how the pads were calculated.
- Datasheet files are not stored here.
