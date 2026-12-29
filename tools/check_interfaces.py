#!/usr/bin/env python3
"""Check the interface part folders: files parse, pins match pads, classes and dimensions are plausible."""
import glob, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def parse(text):
    tokens = re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()"]+', text)
    stack = [[]]
    for t in tokens:
        if t == '(':
            stack.append([])
        elif t == ')':
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
    if len(stack) != 1 or len(stack[0]) != 1:
        raise ValueError('unbalanced expression')
    return stack[0][0]

def walk(node, head):
    if isinstance(node, list):
        if node and node[0] == head:
            yield node
        for item in node:
            yield from walk(item, head)

def child(node, head):
    return next(c for c in node if isinstance(c, list) and c[0] == head)

def class_keys(name):
    keys = {}
    while name:
        path = os.path.join(ROOT, 'classes', name + '.json')
        data = json.load(open(path))
        for item in data['characteristics']:
            keys[item['key']] = item['type']
        name = data.get('parent')
    return keys

TYPES = {'number': (int, float), 'integer': int, 'string': str, 'boolean': bool, 'enum': str}

def check(folder, part):
    errors = []
    for key in ('manufacturer', 'part_number', 'description', 'category', 'aliases', 'package', 'model_3d',
                'class', 'characteristics', 'structure', 'design', 'source', 'state', 'notes'):
        if key not in part:
            errors.append('missing ' + key)
    keys = class_keys(part['class'])
    for key, value in part['characteristics'].items():
        if key not in keys:
            errors.append('class has no characteristic ' + key)
        elif not isinstance(value, TYPES[keys[key]]):
            errors.append('wrong type for ' + key)
    low = part['characteristics'].get('supply_voltage_min')
    high = part['characteristics'].get('supply_voltage_max')
    if low is not None and high is not None and not 0 < low <= high <= 80:
        errors.append('supply range is not plausible')
    symbols = glob.glob(os.path.join(folder, '*.kicad_sym'))
    footprints = glob.glob(os.path.join(folder, '*.kicad_mod'))
    if len(symbols) != 1 or len(footprints) != 1:
        return errors + ['needs one symbol and one footprint']
    symbol = parse(open(symbols[0]).read())
    footprint = parse(open(footprints[0]).read())
    pins = list(walk(symbol, 'pin'))
    numbers = [child(p, 'number')[1] for p in pins]
    names = {child(p, 'name')[1] for p in pins}
    pads = list(walk(footprint, 'pad'))
    pad_numbers = [p[1] for p in pads]
    if len(set(numbers)) != len(numbers):
        errors.append('repeated pin number')
    if set(numbers) != set(pad_numbers):
        errors.append('pins and pads differ')
    if part['package']['pins'] != len(set(pad_numbers)):
        errors.append('package.pins is not the pad count')
    boxes = []
    for p in pads:
        x, y = map(float, child(p, 'at')[1:3])
        w, h = map(float, child(p, 'size')[1:3])
        if not (0.15 <= w <= 6 and 0.15 <= h <= 6):
            errors.append('pad %s has an odd size' % p[1])
        boxes.append((p[1], x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            gap = max(b[1] - a[3], a[1] - b[3], b[2] - a[4], a[2] - b[4])
            if a[0] != b[0] and gap < 0.09:
                errors.append('pads %s and %s are closer than 0.09 mm' % (a[0], b[0]))
    body = part['package']['body']
    if not (0.5 <= body['length'] <= 30 and 0.5 <= body['width'] <= 30 and 0.2 <= body['height'] <= 8):
        errors.append('body dimensions out of range')
    span = max(b[3] for b in boxes) - min(b[1] for b in boxes)
    if not body['width'] * 0.8 <= span <= body['width'] + 5:
        errors.append('pad span does not suit the body width')
    centres = [((b[1] + b[3]) / 2, (b[2] + b[4]) / 2) for b in boxes]
    nearest = min(math.dist(a, b) for i, a in enumerate(centres) for b in centres[i + 1:])
    if nearest < part['package']['pitch'] * 0.7:
        errors.append('pads are closer than the pitch')
    if part['model_3d']['type'] not in ('sot', 'soic', 'qfp', 'qfn', 'dip', 'module'):
        errors.append('unknown model type')
    for position in part['structure']['positions']:
        for key in ('id', 'role', 'prefix', 'quantity', 'required', 'requirement', 'pins', 'value', 'why', 'page'):
            if key not in position:
                errors.append('position misses ' + key)
        class_keys(position['requirement']['class'])
        for pin in position['pins']:
            if not pin.startswith('#') and pin not in names:
                errors.append('position %s names unknown pin %s' % (position['id'], pin))
    ids = [p['id'] for p in part['structure']['positions']]
    if len(ids) != len(set(ids)):
        errors.append('repeated position id')
    for item in part['design']['rules']:
        for pin in item['pins']:
            if not pin.startswith('#') and pin not in names:
                errors.append('rule names unknown pin ' + pin)
    pages = part['source']['pages']
    if not pages.get('pinout') or not pages.get('package'):
        errors.append('source pages missing')
    if not part['source']['datasheet_url'].startswith('https://') or not part['source']['revision']:
        errors.append('datasheet address or revision missing')
    return errors

def main():
    bad = count = 0
    for path in sorted(glob.glob(os.path.join(ROOT, 'parts', '*', '*', 'part.json'))):
        folder = os.path.dirname(path)
        try:
            part = json.load(open(path))
            if part.get('category') != 'interfaces':
                continue
            count += 1
            errors = check(folder, part)
        except Exception as error:
            errors = ['does not parse: %r' % error]
        if errors:
            bad += 1
            print(os.path.relpath(folder, ROOT), '; '.join(errors))
    print('checked %d interface parts, %d with errors' % (count, bad))
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
