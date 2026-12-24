# Item efficiency page (claude.ai artifact https://claude.ai/artifact/2a4j4XQ7ZtjzWPeZ32qUD4): writes items_page.json + icons.png to .scratch/dawngate-items-page, then upload both to the artifact.
"""Every Dawngate item (patch 37.1) as rows for the item-efficiency page.
Reads the research repo's data/items.json + data/shapers_*.json. Writes items_page.json = {rows, meta}."""
import json, os, collections
ROOT = 'C:/Users/Muzzy/Documents/dev/research/dawngate'
items = json.load(open(f'{ROOT}/data/items.json', encoding='utf-8'))
by = {i['name']: i for i in items}
shapers = []
for f in ('shapers_A-K.json', 'shapers_L-Z.json'):
    shapers += json.load(open(f'{ROOT}/data/{f}', encoding='utf-8'))
GROUP = {'Mage': 'Mage', 'Burst mage': 'Mage', 'Sustain mage': 'Mage', 'Control mage': 'Mage',
         'Bruiser': 'Bruiser', 'Ability bruiser': 'Bruiser', 'Tank': 'Tank', 'Assassin': 'Assassin',
         'Ranged carry': 'Carry (ADC)', 'Carry': 'Carry (ADC)', 'Support': 'Support'}
cls = {}
for s in shapers:
    g = sorted({GROUP[t] for t in (s.get('class_tags_opendawngate') or []) if t in GROUP})
    cls[s['name']] = g
COL = {'Power': 'power', 'Haste': 'haste', 'Mastery': 'mastery', 'Defense Penetration': 'pen',
       'Movement Speed (%)': 'move_pct', 'Lifedrain (%)': 'lifedrain_pct', 'Health': 'health',
       'Health Regen per 5 Seconds': 'regen', 'Armor': 'armor', 'Magic Resistance': 'mr'}

def roots(name):
    it = by[name]
    if it['tier'] == 'basic':
        return [name]
    out = []
    for f in it['builds_from']:
        out += roots(f)
    return out

rows = []
for it in items:
    if it['tier'] == 'consumable':
        continue
    r = {'name': it['name'], 'tier': it['tier'].capitalize(), 'price': it['cost_total']}
    for c in COL.values():
        r[c] = 0
    for s, v in it['stats'].items():
        r[COL[s]] = v
    rt = sorted(set(roots(it['name'])))
    r['roots'] = ' + '.join(rt) if rt else '-'
    r['builds_from'] = ', '.join(it['builds_from']) or '-'
    r['passives'] = ', '.join(p['name'] for p in it['passives']) or '-'
    r['shop_tags'] = ', '.join(t.split('/')[1] for t in it['shop_filters']) or '-'
    recs = [n for n in (it.get('recommended_for_approx') or []) if n in cls]
    cnt = collections.Counter(g for n in recs for g in cls[n])
    tagged = sum(1 for n in recs if cls[n])
    r['recommended_n'] = len(recs) if len(recs) < 35 else 0   # potions-style "everyone" lists say nothing
    lean = [g for g, k in cnt.most_common() if tagged >= 2 and k / tagged >= 0.4]
    r['leans'] = ', '.join(lean) if lean and r['recommended_n'] else '-'
    r['recommended_by_class'] = ', '.join(f'{g} {k}' for g, k in cnt.most_common()) if r['recommended_n'] else '-'
    # Stat profile: where the item's stat Vim goes, at the working rates (items_economy.md). A rule, not the game's word.
    off = r['power'] * 30 + r['pen'] * 40 + r['mastery'] * 60 + r['lifedrain_pct'] * 45
    dfn = r['health'] * 2 + r['armor'] * 15 + r['mr'] * 10 + r['regen'] * 18
    utl = r['haste'] * 30 + r['move_pct'] * 60
    tot = off + dfn + utl or 1
    if 'Aura' in r['shop_tags']:
        prof = 'Support (aura)'
    elif off / tot >= 0.6:
        prof = 'Damage'
    elif dfn / tot >= 0.6:
        prof = 'Tank'
    elif off / tot >= 0.25 and dfn / tot >= 0.25:
        prof = 'Bruiser'
    elif utl / tot >= 0.4:
        prof = 'Haste / caster'
    else:
        prof = 'Mixed'
    r['profile'] = prof
    # What it does, in the game's words: stats, then each passive / active with its text.
    r['stats_text'] = ', '.join(f'+{v} {s}' for s, v in it['stats'].items()) or '-'
    r['effects'] = ' | '.join(f"{p['name']} ({p.get('type', '')}): {p.get('text', '')}" for p in it['passives'] + it['actives']) or '-'
    # Icon: cell number in icons.png (a sprite sheet of the guide site's item art, 64 px cells, 10 a row).
    r['icon_file'] = it['name'].lower().replace(' ', '_').replace("'", '') + '.png'
    r['icon_i'] = len(rows)
    rows.append(r)
# Per-shaper worth (Sim 2.0 step g, results/coach_worth.json, made by tools/coach_tables.py from results/vim_values_g.json:
# today's sim, his own curve): under his BASIC goal (duel 1 / gank 1 / reach 0.25).
#   value_<shaper> = (stats at vim rates + measured passive worth) / price ("Worth to <shaper>", the vim curve)
#   worth_<shaper> = passive worth / passive price (None when the passive is priced under 100 vim)
#   goals_<shaper> = the same efficiency under each of his goals {goal key: efficiency} (worth is per goal, never one number)
# Legendaries only, all 6 junglers. (Before step g: 4 shapers from results/vim_values.md, 2026-12-22.)
SHAPERS_VV = ('basko', 'petrus', 'salous', 'freia', 'desecrator', 'viridian')
CW = json.load(open(f'{ROOT}/results/coach_worth.json', encoding='utf-8'))['shapers']
for sh in SHAPERS_VV:
    got = {x['item']: x for x in CW[sh]['items']}
    for r in rows:
        x = got.get(r['name'])
        g = x['goals'][f'{sh}_basic'] if x else None
        r[f'worth_{sh}'] = g['passive_ratio'] if g else None
        r[f'value_{sh}'] = g['efficiency'] if g else None
        r[f'goals_{sh}'] = {k: v['efficiency'] for k, v in x['goals'].items()} if x else None
        r[f'pool_{sh}'] = x['in_basic_pool'] if x else None
print('per-shaper rows', sum(1 for r in rows if r['worth_basko'] is not None))
# Item type tags from what the passives do (step g, data/item_types.json, tools/item_types.py).
TY = json.load(open(f'{ROOT}/data/item_types.json', encoding='utf-8'))
for r in rows:
    t = TY['items'].get(r['name'])
    r['type_tags'] = ', '.join(t['tags']) if t and t['tags'] else '-'

meta = [
    {'label': 'make_items.py', 'value': open(__file__, encoding='utf-8').read(), 'type': 'code', 'lang': 'python'},
    {'label': 'Input', 'value': 'data/items.json + data/shapers_A-K.json + data/shapers_L-Z.json (game files, patch 37.1)'},
]
json.dump({'rows': rows, 'meta': meta}, open(os.path.join('C:/Users/Muzzy/Documents/dev/.scratch/dawngate-items-page', 'items_page.json'), 'w', encoding='utf-8'), indent=0)
print(len(rows), 'items')
print(collections.Counter(r['tier'] for r in rows))
print(collections.Counter(r['leans'] for r in rows))
print([ (r['name'], r['roots']) for r in rows][:6], [ (r['name'], r['roots']) for r in rows if r['tier']=='Legendary'][:4])

# Sprite sheet: every row's icon at 64 px, 10 a row, in row order (icon_i).
from PIL import Image
ICONS = f'{ROOT}/site/public/img/items'
C, PER = 64, 10
sheet = Image.new('RGBA', (C * PER, C * ((len(rows) + PER - 1) // PER)), (0, 0, 0, 0))
for r in rows:
    im = Image.open(os.path.join(ICONS, r['icon_file'])).convert('RGBA').resize((C, C), Image.LANCZOS)
    sheet.paste(im, ((r['icon_i'] % PER) * C, (r['icon_i'] // PER) * C))
sheet.save(os.path.join('C:/Users/Muzzy/Documents/dev/.scratch/dawngate-items-page', 'icons.png'), optimize=True)
print('icons.png', sheet.size)
