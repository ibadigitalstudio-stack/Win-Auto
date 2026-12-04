# -*- coding: utf-8 -*-
# Товари kyivparts.com для моделей сайту → tools/kyivparts.json (окремо від прайсу постачальника).
# Запуск з папки win-auto:  python3 tools/build_kyivparts.py <listing.jsonl>
# listing.jsonl — картки з розділів моделей (по рядку JSON: pid, url, n, img, code, stock, prices, src).
# Відповідність розділів kyivparts моделям сайту — tools/kyivparts_map.json. Після збирання запустіть merge_kyivparts.py.
import json, os, re, sys, collections

here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
SRC = sys.argv[1]
MAP = json.load(open(os.path.join(here, 'kyivparts_map.json'), encoding='utf-8'))
slug_cars = collections.defaultdict(list)            # розділ kyivparts → [[марка, модель сайту]]
for b, ms in MAP.items():
    for m, slugs in ms.items():
        for s in slugs: slug_cars[s].append([b, m])

# правила категорій ті самі, що й для прайсу (import_price.py)
src = open(os.path.join(here, 'import_price.py'), encoding='utf-8').read()
ns = {'re': re}
exec(src[src.index('# ---------- категорії'):src.index('def sentence')], ns)
category = ns['category']
# якщо за назвою категорію не визначено — беремо з розділу kyivparts
BY_SECTION = {'fari-i-lihtari': 'c8', 'avtosklo': 'c12', 'dzerkala': 'c12', 'sistema-oholodzhennya': 'c13',
              'pidkrilki-i-zahisti': 'c3', 'remchastini': 'c6', 'detali-kuzova': 'c6', 'pidviska-i-khodova-chastyna': 'c14'}
MAKERS = ['Signeda', 'Depo', 'TYC', 'Valeo', 'Hella', 'Magneti Marelli', 'Ulo', 'Van Wezel', 'Polcar', 'Nissens', 'Koyorad',
          'Starline', 'Abakus', 'Blic', 'Klokkerholm', 'Pilkington', 'Saint-Gobain', 'XYG', 'Fuyao', 'Benson', 'AGC', 'NRF',
          'Thermotec', 'Asam', 'Rezaw-Plast', 'Tempest', 'View Max', 'Mahle', 'Denso', 'Valeo', 'FPS', 'Elit', 'Polaris', 'Starglass', 'Sekurit', 'Lamex', 'Soft']
COUNTRIES = ['Тайвань', 'Китай', 'Польща', 'Туреччина', 'Корея', 'Японія', 'Німеччина', 'Оригінал']
OE = re.compile(r'\b(?=[A-Z0-9-]*\d)(?=[A-Z0-9-]*[A-Z])[A-Z0-9][A-Z0-9-]{5,}\b|\b\d{8,}\b')

def oe_numbers(name):
    out = []
    for t in OE.findall(name.upper()):
        if re.fullmatch(r'\d{2,4}-\d{2,4}', t) or t in out: continue
        out.append(t)
    return out

items = collections.OrderedDict()
for line in open(SRC, encoding='utf-8'):
    r = json.loads(line)
    section, slug = r['src'].split('/')[3], r['src'].rstrip('/').split('/')[-1][6:]
    it = items.get(r['pid'])
    if not it:
        if not r['prices']: continue
        name = r['n']
        g, sg = category(name)
        if g == 'c11': g, sg = BY_SECTION.get(section, 'c11'), ''
        # «Бампер передній …» — цілий бампер, а не його елемент
        if sg == 'Елементи бампера' and re.match(r'Бампер (передній|задній)(?! (нижн|верхн))', name): sg = 'Бампери'
        a = [['Виробник', m] for m in MAKERS if re.search(r'\b' + re.escape(m) + r'\b', name, re.I)][:1]
        a += [['Країна виробництва', c] for c in COUNTRIES if c.lower() in name.lower()][:1]
        # s: false — на kyivparts немає в наявності, на сайті показується «Під замовлення»
        it = items[r['pid']] = {
            'id': 'KYP' + r['pid'], 'n': name, 'd': '', 'p': min(r['prices']), 's': r['stock'].startswith('В наявн'),
            'img': r['img'].replace('-228x228.', '-500x500.') if r['img'].startswith('http') else '', 'a': a, 'oe': oe_numbers(name), 'o': 0, 'cars': [], 'g': g, 'sg': sg, 'src': r['url']}
    for car in slug_cars.get(slug, []):
        if car not in it['cars']: it['cars'].append(car)

out = [p for p in items.values() if p['cars']]
json.dump(out, open(os.path.join(here, 'kyivparts.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('Товарів:', len(out), '| в наявності:', sum(p['s'] for p in out))
print('Категорії:', collections.Counter(p['g'] for p in out).most_common())
