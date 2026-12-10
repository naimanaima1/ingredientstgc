"""Tool 2, "What can my stash do?": the style engine.

Every catalog product gets a small style profile, read from its label with the Label Decoder's own
categories (similar.classify, so the decoder, Similar labels and this tool always agree). A shopper
picks the products she owns; each style family is a set of slots (leave-in, gel, cream...), and the
tool shows which styles she can do now, which are one product away, and in what order to layer.

Plain descriptions only: what a formula does, never a verdict, never a growth or treatment claim.
Labels give no percentages or pH, so every level is a label-based estimate.

TEST page at /stash/ (noindex, not linked from the menu), built from src/stash.html.
Also writes /data/stash.json (every product's profile and role) and lists products worth a check in the
build summary. Run on its own (python3 scripts/stash.py) to get stash-review.csv for the owner.
"""
import csv, json, os, re
import build as B
import similar as S

LEAD = S.LEAD  # first 6 ingredients lead the label, same as Similar labels

HEAVY_OIL = re.compile(r'ricinus|castor|cocos nucifera|coconut|olea europaea|olive|persea|avocado')
ANIONIC_GEL = re.compile(r'carbomer|acrylates c10 30 alkyl acrylate crosspolymer|sodium polyacrylate')
SOFT_HOLD = re.compile(r'linum|flax|xanthan|sclerotium|guar gum|cyamopsis|cellulose gum|carboxymethyl|pectin|\bagar\b|'
                       r'carrageenan|abelmoschus|okra|althaea|marshmallow|tara gum|caesalpinia|hydroxyethylcellulose|chia|salvia hispanica')

EXTRA_FILM = re.compile(r'polyquaternium 68|aloe vera gel|aloe barbadensis gel')  # not in the decoder's film list
HOLD_WORDS = re.compile(r'\b(gel|jelly|custard|mousse|foam|glaze|gelee|gelée|curl definer|setting|edge|hold)\b', re.I)
CREAM_WORDS = re.compile(r'\b(cream|creme|crème|butter|pudding|smoothie|souffle|soufflé|twist|lotion|parfait|whip)\b', re.I)
SPRAY_WORDS = re.compile(r'\b(spray|mist|milk|refresher)\b', re.I)


def weight(i):
    return 1.0 if i < LEAD else 0.5 if i < 12 else 0.25


def level(x, cuts=(0.25, 1.0, 2.0)):
    """0 none, 1 low, 2 medium, 3 high."""
    return sum(x >= c for c in cuts)


def read(p):
    """Score one product's label."""
    items = B.split_names(B.col(p, 'full ingredient list', 'ingredients'))
    sc = dict.fromkeys(['slip', 'moist', 'hold', 'soft', 'butter', 'heavy', 'light', 'protein', 'harsh', 'mild'], 0.0)
    lead_butter = cationic = anionic = False
    unread = []
    for i, t in enumerate(items):
        c, n, w = S.classify(t), B.norm(t), weight(i)
        if not c:
            unread.append(t)
        if c & {'quat'}:
            cationic = True
        if c & {'quat', 'cond'}:
            sc['slip'] += w
        if c & {'fatty', 'silicone', 'sil-amino', 'sil-light', 'sil-water'}:
            sc['slip'] += 0.5 * w
        if 'humectant' in c:
            sc['moist'] += w
        if 'film' in c or EXTRA_FILM.search(n):
            sc['hold'] += w
        if 'thick' in c and SOFT_HOLD.search(n) or 'film' in c and SOFT_HOLD.search(n):
            sc['soft'] += w
        if ANIONIC_GEL.search(n):
            anionic = True
        if c & {'butter', 'wax', 'mineral'}:
            sc['butter'] += w
            lead_butter |= i < 5 and 'butter' in c
        if 'oil' in c:
            sc['heavy' if HEAVY_OIL.search(n) else 'light'] += w
        if 'ester' in c:
            sc['light'] += w
        if c & {'protein'}:
            sc['protein'] += w
        if c & {'sulfate', 'strong'}:
            sc['harsh'] += w
        if c & {'mild', 'cosurf'}:
            sc['mild'] += w
    prof = {
        'slip': level(sc['slip']), 'moist': level(sc['moist']),
        'hold': level(sc['hold']), 'soft': level(sc['soft']),
        'weight': level(sc['butter'] + 0.7 * sc['heavy'] + 0.3 * sc['light']),
        'light': level(sc['light']), 'protein': level(sc['protein']),
        'clean': 2 if sc['harsh'] >= 0.5 else 1 if sc['mild'] >= 0.5 else 0,
        'cationic': cationic, 'anionic': anionic, 'butterLed': lead_butter,
    }
    return prof, items, unread


def role(p, prof):
    """The slot a product can fill, from the catalog step first, then its name, then its label."""
    step, name = (p.get('step') or '').strip().lower(), f"{p.get('name', '')} {p.get('subline', '')}"
    if step == 'cleanse':
        return 'cleanser'
    if step in ('condition',):
        return 'treatment' if re.search(r'\b(mask|masque|deep|hair food)\b', name, re.I) else 'conditioner'
    if step in ('treatment', 'treat'):
        return 'treatment'
    if step == 'seal':
        return 'sealant'
    if step == 'leave-in':
        return 'leave_in'
    if step == 'style':
        if HOLD_WORDS.search(name):
            return 'hold'
        if CREAM_WORDS.search(name):
            return 'cream'
        if prof['hold'] >= 2 or prof['soft'] >= 2:
            return 'hold'
        return 'cream'
    return 'other'


def profiles():
    out, review = [], []
    for k, p in enumerate(B.cat):
        if not (p.get('name') or '').strip():
            continue
        prof, items, unread = read(p)
        r = role(p, prof)
        pid = (p.get('id') or p.get('_id') or f'row-{k + 2}').strip()
        rec = {'id': pid, 'brand': (p.get('brand') or '').strip(), 'name': p['name'].strip(), 'slug': p.get('_slug', ''),
               'step': (p.get('step') or '').strip(), 'role': r, 'p': prof, 'n': len(items),
               'spray': bool(SPRAY_WORDS.search(p['name']))}
        out.append(rec)
        why = []
        if not items:
            why.append('no label in the catalog')
        elif len(items) < S.MIN_ITEMS and r != 'sealant':  # pure oils often have 2-4 ingredients
            why.append(f'short label ({len(items)} ingredients): check it is complete')
        if items and len(unread) / len(items) > 0.25:
            why.append(f'{len(unread)} of {len(items)} label words not recognised: ' + '; '.join(unread[:6]))
        if rec['step'] == 'tool':
            continue
        if r == 'other':
            why.append(f'step "{rec["step"]}" not one of cleanse/condition/treatment/leave-in/style/seal')
        if r == 'hold' and prof['hold'] == 0 and prof['soft'] < 2:
            why.append('named like a gel but no film-former or gum found on the label')
        if why:
            review.append([pid, rec['brand'], rec['name'], rec['step'], r, ' | '.join(why)])
    return out, review


# --- Style families: slots, what fits, how candidates rank, what to look for ------------------------

def _w(x): return x['p']

STYLES = [
    {'id': 'wash-and-go', 'name': 'Wash & go', 'when': 'on soaking-wet hair', 'slots': [
        {'id': 'slip', 'label': 'Leave-in for slip', 'req': True,
         'fits': lambda x: x['role'] in ('leave_in', 'conditioner') and _w(x)['slip'] >= 2,
         'rank': lambda x: 2 * _w(x)['slip'] + _w(x)['moist'] - max(0, _w(x)['weight'] - 1) + (1 if x['role'] == 'leave_in' else 0),
         'look': 'a leave-in with conditioning agents near the top of the label (behentrimonium, cetrimonium, a polyquaternium) for slip and clumping'},
        {'id': 'hold', 'label': 'Gel for hold', 'req': True,
         'fits': lambda x: x['role'] == 'hold' and (_w(x)['hold'] >= 1 or _w(x)['soft'] >= 2),
         'rank': lambda x: 2 * _w(x)['hold'] + _w(x)['soft'],
         'look': 'a gel with film-formers near the top (PVP, VP/VA copolymer, polyquaternium-11 or -69) for firm hold, or flaxseed and gums for a softer hold'},
    ], 'checks': [
        lambda c, s: 'Your leave-in has conditioning agents with a positive charge and your gel is carbomer-based. Some pairs like this flake, so try them together on one section first.'
        if c.get('slip') and c.get('hold') and _w(c['slip'])['cationic'] and _w(c['hold'])['anionic'] else None,
        lambda c, s: 'Your leave-in is on the rich side (butters or heavy oils near the top). A small amount keeps it from loosening your definition.'
        if c.get('slip') and _w(c['slip'])['weight'] >= 2 else None,
        lambda c, s: 'Your gel gets its hold from natural gums, so expect a softer hold that may need refreshing sooner.'
        if c.get('hold') and _w(c['hold'])['hold'] == 0 else None,
    ]},
    {'id': 'twist-out', 'name': 'Twist-out or braid-out', 'when': 'on damp, not soaking, hair', 'slots': [
        {'id': 'cream', 'label': 'Cream or butter', 'req': True,
         'fits': lambda x: x['role'] in ('cream', 'leave_in') and _w(x)['weight'] >= 1 and _w(x)['slip'] >= 1,
         'rank': lambda x: _w(x)['weight'] + _w(x)['slip'] + (2 if x['role'] == 'cream' else 0),
         'look': 'a twisting or curl cream with butters or oils plus fatty alcohols (cetearyl alcohol) for a smooth, clumped set'},
        {'id': 'set', 'label': 'Light hold (foam, custard or soft gel)', 'req': False,
         'fits': lambda x: x['role'] == 'hold',
         'rank': lambda x: 2 * _w(x)['soft'] + _w(x)['hold'],
         'look': 'a foam, mousse or custard with light film-formers, so the set lasts longer'},
        {'id': 'finish', 'label': 'Light oil for separating', 'req': False,
         'fits': lambda x: x['role'] == 'sealant' and _w(x)['light'] >= 1,
         'rank': lambda x: 2 * _w(x)['light'] - _w(x)['weight'],
         'look': 'a lightweight oil (jojoba, grapeseed, argan) to rub on your fingers when separating'},
    ], 'checks': [
        lambda c, s: 'Your cream is built on butter. That gives a well-defined set on thicker strands but can feel heavy on fine strands, so use a little less if yours are fine.'
        if c.get('cream') and _w(c['cream'])['butterLed'] else None,
    ]},
    {'id': 'braids-twists', 'name': 'Braids and twists (protective)', 'when': 'for upkeep while the style is in', 'slots': [
        {'id': 'spray', 'label': 'Light leave-in or spray', 'req': True,
         'fits': lambda x: x['role'] == 'leave_in' and _w(x)['weight'] <= 1 and (_w(x)['moist'] >= 1 or _w(x)['slip'] >= 1),
         'rank': lambda x: 2 * _w(x)['moist'] + _w(x)['slip'] - 2 * _w(x)['weight'] + (2 if x['spray'] else 0),
         'look': 'a water-based leave-in spray with water binders (glycerin, aloe) and little or no butter, so it does not build up along the braids'},
        {'id': 'scalp', 'label': 'Scalp cleanser', 'req': True,
         'fits': lambda x: x['role'] == 'cleanser',
         'rank': lambda x: 2 if _w(x)['clean'] == 1 else 1,
         'look': 'a gentle cleanser (betaine or glucoside-based) you can dilute and apply between braids'},
        {'id': 'oil', 'label': 'Light oil', 'req': False,
         'fits': lambda x: x['role'] == 'sealant' and _w(x)['light'] >= 1,
         'rank': lambda x: 2 * _w(x)['light'] - _w(x)['weight'],
         'look': 'a light oil for the length of the braids'},
    ], 'checks': [
        lambda c, s: ('These are built on butter: ' + ', '.join(x['name'] for x in s if _w(x)['butterLed'])
                      + '. Use them sparingly while in braids, since butters can build up at the base.')
        if any(_w(x)['butterLed'] for x in s) else None,
    ]},
]


def run(stash):
    """stash: list of product records from profiles(). Returns one result per style."""
    res = []
    for st in STYLES:
        combo, alts, missing = {}, {}, []
        for sl in st['slots']:
            cands = sorted((x for x in stash if sl['fits'](x)), key=sl['rank'], reverse=True)
            if cands:
                combo[sl['id']], alts[sl['id']] = cands[0], [c['name'] for c in cands[1:]]
            elif sl['req']:
                missing.append(sl)
        status = ['Ready', 'One product away', 'Not yet'][min(len(missing), 2)]
        res.append({
            'style': st['name'], 'status': status, 'when': st['when'],
            'combo': [(sl['label'], f"{combo[sl['id']]['brand']} {combo[sl['id']]['name']}".strip(), alts[sl['id']])
                      for sl in st['slots'] if sl['id'] in combo],
            'missing': [(sl['label'], sl['look']) for sl in missing],
            'extras': [(sl['label'], sl['look']) for sl in st['slots'] if not sl['req'] and sl['id'] not in combo],
            'notes': [m for m in (ck(combo, stash) for ck in st['checks']) if m],
        })
    return res


def render(res):
    out = []
    for r in res:
        out.append(f"\n{r['style']}: {r['status']} ({r['when']})")
        for i, (lbl, name, alt) in enumerate(r['combo'], 1):
            out.append(f"  {i}. {lbl}: {name}" + (f"  (or {', '.join(alt)})" if alt else ''))
        out += [f"  Missing: {l}. Look for {k}." for l, k in r['missing']]
        out += [f"  Would help: {l}. Look for {k}." for l, k in r['extras']]
        out += [f"  Note: {n}" for n in r['notes']]
    return '\n'.join(out)


def usable(recs):
    """Products the tool can use: a real step and a label (pure oils may be short)."""
    return [r for r in recs if r['role'] != 'other' and r['step'] != 'tool'
            and (r['n'] >= S.MIN_ITEMS or (r['role'] == 'sealant' and r['n'] >= 1))]


def build():
    recs, review = profiles()
    use = usable(recs)
    B.write('data/stash.json', json.dumps({'source': 'The Good Coil product catalog', 'products': recs}, ensure_ascii=False))
    compact = [[r['id'], r['brand'], r['name'], r['role'], {k: v for k, v in r['p'].items() if v},
                1 if r['spray'] else 0, f"{r['slug']}/"] for r in use]
    data = json.dumps(compact, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    with open(os.path.join(B.ROOT, 'src', 'stash.html'), encoding='utf-8') as fh:
        page = fh.read().replace('__DATA__', data)
    B.write('stash/index.html', page)
    text = (f'### Stash tool (/stash/, test)\n{len(use)} of {len(recs)} products usable; '
            f'{len(review)} worth a check (run scripts/stash.py for the list).\n')
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as fh:
            fh.write(text)


if __name__ == '__main__':
    recs, review = profiles()
    with open(os.path.join(B.ROOT, 'stash-review.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['id', 'brand', 'name', 'step', 'role given', 'why to check'])
        w.writerows(review)
    roles = {}
    for r in recs:
        roles[r['role']] = roles.get(r['role'], 0) + 1
    print(f'{len(recs)} products profiled; roles: {roles}; {len(review)} flagged for review')
