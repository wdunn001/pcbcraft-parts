# Part format

One folder per part: `parts/<manufacturer>/<part-number>/` (lower case, only letters, digits, `.`, `_` and `-`).

| File | Content |
|---|---|
| `part.json` | The record below |
| `<part-number>.kicad_sym` | Symbol library with one symbol |
| `<package>.kicad_mod` | Footprint. Its pad numbers match the symbol pin numbers |

## part.json

- `manufacturer`, `part_number`, `description`, `category`
- `aliases`: orderable part numbers that share this symbol and footprint
- `package`: `name`, `distributor_strings` (package text as distributors write it), `body` (length, width, height in mm), `pitch`, `pins`, `exposed_pad`
- `model_3d`: shape type and its dimensions in mm
- `design`: `required_parts` (role, value, rating, which pins, why, datasheet page), `rules` (for example decoupling distance, keep-out, current-carrying track width, Kelvin sensing)
- `source`: `datasheet_url`, `revision`, `pages` used for pinout, package and application circuit, `generator`
- `state`: `generated` or `checked`
- `notes`: anything uncertain

## Rules

- Every number and pin comes from a datasheet that was read for this part. Nothing from memory. If a value cannot be read, leave the part out and say why in the list.
- Footprints follow the manufacturer's recommended land pattern when the datasheet has one. Otherwise say in `notes` how the pads were calculated.
- Datasheet files are not stored here.
