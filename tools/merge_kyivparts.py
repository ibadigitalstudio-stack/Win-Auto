# -*- coding: utf-8 -*-
# Додає товари з tools/kyivparts.json у файли сайту (data/<марка>.js) і перераховує лічильники в products.js.
# Запуск з папки win-auto:  python3 tools/merge_kyivparts.py
# Можна запускати повторно: попередні товари kyivparts (id з «KYP») спершу прибираються. import_price.py викликає його сам.
import json, os, re, collections

here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
src = os.path.join(here, 'kyivparts.json')
extra = json.load(open(src, encoding='utf-8')) if os.path.exists(src) else []
slug = lambda b: re.sub(r'[^a-z0-9]+', '-', b.lower()).strip('-') or 'universal'
dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))

core_path = os.path.join(root, 'products.js')
core = open(core_path, encoding='utf-8').read()
BRANDS = json.loads(re.search(r'window\.BRANDS=(\[.*?\]);\n', core, re.S).group(1))
data_dir = os.path.join(root, 'data')

def load(b):
    f = os.path.join(data_dir, slug(b) + '.js')
    if not os.path.exists(f): return []
    s = open(f, encoding='utf-8').read()
    return json.loads(s[s.index(']=') + 2:].rstrip().rstrip(';'))

by_brand = {b: [p for p in load(b) if not str(p['id']).startswith('KYP')] for b, _ in BRANDS}
added = collections.Counter()
for p in extra:
    p = {k: v for k, v in p.items() if k != 'src'}
    for b in {c[0] for c in p['cars']}:
        if b in by_brand: by_brand[b].append(p); added[b] += 1

counts = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for b, arr in by_brand.items():
    with open(os.path.join(data_dir, slug(b) + '.js'), 'w', encoding='utf-8') as f:
        f.write('(window.PRODUCTS_BY=window.PRODUCTS_BY||{})[' + dump(b) + ']=' + dump(arr) + ';')
    for p in arr:
        for c in p['cars']:
            if c[0] == b: counts[b][c[1]][p['g']] += 1

core = re.sub(r'window\.COUNTS=.*?;\n', lambda m: 'window.COUNTS=' + dump(counts) + ';\n', core, count=1, flags=re.S)
core = re.sub(r'window\.DATA_V=\d+;', lambda m: 'window.DATA_V=%d;' % int(__import__('time').time()), core, count=1)
open(core_path, 'w', encoding='utf-8').write(core)
print('Товарів kyivparts:', len(extra), '| додано по марках:', dict(added))
