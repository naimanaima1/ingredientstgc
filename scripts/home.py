"""Homepage: a working label decoder with a guided walk-through of one real label, then three doors
(ingredients, products, hair plans). The example label and its groups are rendered in the HTML, so
the page reads fine without JavaScript; assets/library.js adds the walk-through and decoding.
"""
import json, re
import build as B

e = B.e

# Friendly groups, in the order a label is read. key, name, one-line explanation.
GROUPS = [
    ('base', 'The base', 'Water comes first', 'Most conditioners and leave-ins are mostly water. Everything else is dissolved or mixed into it.'),
    ('clean', 'Cleansers', 'Surfactants', 'They lift oil and buildup so it rinses away.'),
    ('slip', 'Slip', 'Conditioners and fatty alcohols', 'They coat the strand so it slides instead of snagging. Fatty alcohols are not drying alcohols.'),
    ('water', 'Water binders', 'Humectants', 'They draw water in and hold on to it, which is why they sit high on moisture-focused labels.'),
    ('soft', 'Softness', 'Oils and butters', 'They soften and coat the outside of the hair.'),
    ('strength', 'Strength and repair', 'Proteins, ceramides and bond builders', 'They work on the hair fibre itself.'),
    ('hold', 'Hold', 'Film-formers', 'They leave a flexible film as hair dries, for definition and hold.'),
    ('ph', 'pH and minerals', 'Acids and chelators', 'Acids set the product\'s pH; chelators bind minerals from hard water.'),
    ('scalp', 'Scalp care', 'Scalp ingredients', 'Ingredients made for the scalp, often found in serums.'),
    ('safe', 'Keeps it safe', 'Preservatives', 'Anything made with water needs them, usually under 1% and near the end of the list.'),
    ('scent', 'Scent', 'Fragrance and its allergens', 'Listed last; allergens are named one by one so sensitive scalps can spot them.'),
    ('help', 'Helpers', 'Stabilisers and antioxidants', 'They keep the formula stable in the bottle.'),
]
GNAME = {k: n for k, n, _, _ in GROUPS}

def groups_of(i):
    tags, cat, g = set(i['_tags']), (i.get('category') or '').lower(), []
    if 'solvent' in cat or 'base' in cat: g.append('base')
    if 'surfactant' in cat or 'cleanser' in cat: g.append('clean')
    if 'slip/detangler' in tags: g.append('slip')
    if 'humectant' in tags: g.append('water')
    if 'butter/oil' in tags: g.append('soft')
    if tags & {'protein', 'bond repair', 'ceramides'}: g.append('strength')
    if 'film-former' in tags: g.append('hold')
    if 'chelating' in tags: g.append('ph')
    if 'scalp active' in tags: g.append('scalp')
    if 'preserv' in cat: g.append('safe')
    if 'fragrance' in cat: g.append('scent')
    return g or ['help']

EXAMPLE = 'seht'   # words in brand + name of the homepage example label; short labels read best there

def pick_example():
    want = B.norm(EXAMPLE)
    hits = [(p, items) for p, items in B.labels if want in B.norm(B.product_full_name(p))]
    if hits:  # the shortest matching label, e.g. the shampoo rather than a longer conditioner
        return min(hits, key=lambda pi: len(pi[1]))
    short = [pi for pi in B.labels if len(pi[1]) <= 15] or B.labels
    return max(short, key=lambda pi: (sum(1 for t in pi[1] if B.lookup(t)) / len(pi[1]), -len(pi[1])))

# The homepage. Built three times: the live one at / with the Label Scanner as the hero (scanner=True,
# since Dec 4), the one before it at /home-classic/ (the quiet answer card), and the first version at
# /previous-home/ (the full label card). The last two are noindex and kept for comparison.


def library_js(R=''):
    keys = {k: [v['_slug'], v['_title'], groups_of(v), B.groups_for(v['inci_name'], v)] for k, v in B.keys.items()}
    data = {'root': R, 'keys': keys, 'groups': [[k, n, h, c] for k, n, h, c in GROUPS], 'checks': [[k, n, d] for k, n, d in B.CHECK_GROUPS], 'watch': __import__('watchlist').js_rules()}
    js = 'window.LIB=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n' + open(B.os.path.join(B.ROOT, 'src', 'library.js'), encoding='utf-8').read()
    B.write('assets/library.js', js)

def find_json():
    out = []
    for p, items in B.labels:
        out.append({'s': p['_slug'], 'n': B.product_full_name(p), 'b': (p.get('brand') or '').strip(), 'i': items})
    out.sort(key=lambda x: x['n'].lower())
    B.write('data/find.json', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    return len(out)


def build(out='', root='', quiet=True, scanner=False):
    OUT_PATH, R = out, root
    library_js(root)
    n_found = find_json()
    p, items = pick_example()
    found = [(t, B.lookup(t)) for t in items]
    def c(t, i):
        g = B.groups_for(t, i)
        return f' data-c="{" ".join(g)}"' if g else ''
    words = ', '.join(
        (f'<a href="{i["_slug"]}/" data-g="{" ".join(groups_of(i))}"{c(t, i)}>{e(t)}</a>'
         if i else f'<span{c(t, None)}>{e(t)}</span>') for t, i in found)
    present = []
    for k, *_ in GROUPS:
        members = []
        for t, i in found:
            if i and k in groups_of(i) and i not in members:
                members.append(i)
        if members:
            present.append((k, members))
    first = next((g for g in GROUPS if g[0] == present[0][0]), GROUPS[0]) if present else GROUPS[0]
    def links(m):
        return ', '.join(f'<a href="{i["_slug"]}/">{e(i["_title"])}</a>' for i in m)
    group_rows = ''.join(f'<li data-k="{k}"><b>{e(GNAME[k])}</b><span>{links(m)}</span></li>' for k, m in present)
    dots = ''.join(f'<button type="button" class="dot2" data-k="{k}" aria-label="{e(GNAME[k])}"></button>' for k, _ in present)
    known = len({id(i) for _, i in found if i})
    name = B.product_full_name(p)

    # doors: most common label ingredients, products with labels, plans
    freq = {}
    for _, its in B.labels:
        for i in {id(x): x for x in (B.lookup(t) for t in its) if x}.values():
            freq[i['id']] = (freq.get(i['id'], (i, 0))[0], freq.get(i['id'], (i, 0))[1] + 1)
    ranked = [i for i, n in sorted(freq.values(), key=lambda v: (-v[1], v[0]['_title']))]
    BASIC = {'base', 'safe', 'scent', 'help', 'ph', 'clean'}
    # The basics: the everyday ingredients on almost every label.
    basics = [i for i in ranked if set(groups_of(i)) & BASIC][:8]
    # Featured: the owner's picks (a "featured" column set to yes), otherwise one standout per job.
    featured = [i for i in B.ing if (B.col(i, 'featured') or '').strip().lower() in ('yes', 'y', 'true', 'x', '1')][:6]
    if not featured:
        seen = set()
        everyday = {'Glycerin', 'Cetearyl Alcohol', 'Cetyl Alcohol', 'Water', 'Aqua'}
        def claimy(i):
            return B.CLAIM_WORDS.search(' '.join(i.get(c, '') for c in ('what_it_does', 'buildup_sensitivity_notes', 'category')))
        for k in ['strength', 'water', 'slip', 'soft', 'hold', 'scalp', 'strength', 'water']:
            if len(featured) >= 6:
                break
            pool = [i for i in ranked if k in groups_of(i) and not set(groups_of(i)) & BASIC and i['id'] not in seen and i['_title'] not in everyday]
            pool += [i for i in B.ing if k in groups_of(i) and not set(groups_of(i)) & BASIC and i['id'] not in seen and i['_title'] not in everyday and i not in pool]
            pool = [i for i in pool if not claimy(i)]
            if pool:
                featured.append(pool[0]); seen.add(pool[0]['id'])
    def job(i):
        g = [x for x in groups_of(i) if x not in BASIC]
        return GNAME[g[0]] if g else ''
    labelled = [pp for pp, _ in B.labels][:4]
    n_products = len([x for x in B.products if (x.get('kind') or 'product') == 'product'])
    import glob
    plans = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(B.os.path.join(B.ROOT, 'content', 'guide-*.json')))]
    plans.sort(key=lambda g: g.get('order', 99))

    if quiet:
        lead = ('Find a product you use, or paste its ingredient list, and see what is in it. '
                'No scores, no verdicts.')
        controls = f'''<div class="mini-tabs" role="tablist" aria-label="How to read a label">
        <button type="button" role="tab" id="mt-find" aria-selected="true" aria-controls="mp-find" tabindex="0">Find a product</button><button type="button" role="tab" id="mt-paste" aria-selected="false" aria-controls="t-form" tabindex="-1">Paste a list</button>
      </div>
      <form class="finder mini-find" id="mp-find" role="tabpanel" aria-labelledby="mt-find" autocomplete="off">
        <label class="sr" for="tf">Search products</label>
        <div class="hb-row"><input id="tf" type="text" role="combobox" aria-expanded="false" aria-controls="tf-list" placeholder="Search {n_products} products, e.g. &quot;K18&quot;"><button class="go" type="submit">Read it</button></div>
        <ul class="f-list t-list" id="tf-list" role="listbox" hidden></ul>
        <p class="hb-msg" id="hb-msg" role="status"></p>
      </form>
      <form class="paste mini-paste" id="t-form" role="tabpanel" aria-labelledby="mt-paste" hidden>
        <label class="sr" for="tt">Ingredient list</label>
        <textarea id="tt" rows="4" placeholder="Paste the list from the back of the bottle"></textarea>
        <p class="hb-scan">On an iPhone? Tap the box, then <b>AutoFill</b> → <b>Scan Text</b>. On Android, copy the list from <b>Google Lens</b> and paste it here.</p>
        <button class="go" type="submit">Read it</button>
      </form>
      <ul class="hb-counts" aria-label="The Library so far">
        <li><b>{len(B.labels)}</b><span>labels read so far</span></li><li><b>{n_products}</b><span>products</span></li><li><b>{len(B.ing)}</b><span>ingredients explained</span></li>
      </ul>
      <p class="hb-small">Descriptions, not verdicts: every head of hair is different.</p>'''
    else:
        lead = ('Paste the ingredient list from a bottle or a product page. Every ingredient in '
                'our library is explained by what it does. No scores, no verdicts.')
        controls = '''<form class="paste" id="paste">
        <label for="t">Ingredient list</label>
        <textarea id="t" rows="4" placeholder="Water, Glycerin, Cetearyl Alcohol, …"></textarea>
        <div class="paste-row"><button class="go" type="submit">Explain this label</button><button class="link-btn" type="button" id="reset" hidden>Back to the example</button></div>
      </form>
      <p class="home-full"><a href="../label-decoder/">See the full breakdown, or compare two labels &rarr;</a></p>'''
    if quiet:
        ex = {'n': name, 's': p['_slug'], 'i': items}
        card = f'''<figure class="btl mini" id="card">
      <div class="btl-top"><span id="mini-tag">Example</span><b id="btl-name"><a href="{R}products/{p['_slug']}/">{e(name)}</a></b></div>
      <div class="mini-q" id="mini-q" role="group" aria-label="Quick checks"></div>
      <p class="mini-words" id="mini-words">{e(', '.join(items))}</p>
      <p class="mini-foot" id="mini-foot"></p>
      <div class="mini-links"><a id="mini-full" href="{R}label-decoder/#p={p['_slug']}">See every ingredient explained &rarr;</a><a id="mini-cmp" href="{R}label-decoder/#compare=p%3A{p['_slug']}">Compare with another product &rarr;</a></div>
    </figure>'''
        script = (f'<script>window.DX_ROOT={json.dumps(R)};window.MINI_EXAMPLE={json.dumps(ex, ensure_ascii=False)};</script>'
                  f'<script>window.HB_ROOT={json.dumps(R)};</script><script src="{R}assets/decoder.js" defer></script><script src="{R}assets/home-brief.js" defer></script>')
    else:
        card = f'''<figure class="btl" id="card" aria-labelledby="btl-name">
      <div class="cap" id="cap" aria-live="polite"><small>{e(first[1])}</small><b>{e(first[2])}</b><p>{e(first[3])}</p></div>
      <div class="dots2" id="dots" role="group" aria-label="Step through the groups">{dots}</div>
      <div class="btl-top"><span>Ingredients · as printed</span><b id="btl-name"><a href="{R}products/{p['_slug']}/">{e(name)}</a></b></div>
      <p class="btl-words" id="words">{words}.</p>
      <div class="btl-foot" id="foot"><b>{known} of {len(items)}</b> in our library · grey words aren't in it yet</div>
      <div class="chk-wrap" id="chk"><h3 class="chk-h">Does it have…</h3>{B.check_strip(items, js=False)}</div>
      <ul class="btl-groups" id="groups">{group_rows}</ul>
    </figure>'''
        script = f'<script src="{R}assets/library.js" defer></script>'
    hero = f'''<section class="band" id="find">
  <div class="band-in">
    <div class="band-copy">
      <h1>Read any <span class="nw">hair-care</span> label</h1>
      <p class="band-lead">{lead}</p>
      {controls}
    </div>
    <div class="band-card">{card}
    <p class="bridge"><span>Not sure what your hair needs right now?</span> <a href="{B.utm(B.QUIZ_URL, 'label_decoder', 'hair_quiz')}">Take the 2-minute hair quiz &rarr;</a></p></div>
  </div>
</section>'''
    faq = ''
    if scanner:  # the Label Scanner as the hero (scripts/scan.py); same doors below
        import scan
        quiz = B.utm(B.QUIZ_URL, 'label_scanner', 'hair_quiz')
        faq = scan.embed_faq()  # "Good to know" answers below the doors, for people and AI answers
        hero = scan.embed(f'<p class="bridge">Not sure what your hair needs right now? <a href="{e(quiz)}">Take the 2-minute hair quiz &rarr;</a></p>')
        script = ''
    body = hero + f'''

<div class="wrap home-rest"><section class="doors2" aria-label="Where to go next">
  <a class="door door-photo" href="{R}plans/"><span class="door-n">{len(plans)+1}</span><h2>My Hair Plans</h2><p>Personalized routines and educational plans: what is going on, what to do each week, and what to look for on a label.</p>
    <img src="{R}assets/img/ends.jpg" alt="A woman with long dark curls holds the ends of a curl between her fingers." width="799" height="1344" loading="lazy">
    <span class="door-go">See the plans →</span></a>
  <a class="door" href="{R}products/"><span class="door-n">{n_products}</span><h2>Product Finder</h2><p>Popular products, with {len(B.labels)} labels read so far, each decoded ingredient by ingredient.</p>
    <ul>{''.join(f'<li>{e(B.product_full_name(x))}</li>' for x in labelled)}</ul><span class="door-go">Find a product →</span></a>
  <a class="door" href="{R}ingredients/"><span class="door-n">{len(B.ing)}</span><h2>Ingredient Guide</h2><p>Look up any ingredient and what it does, from proteins to plant gels.</p>
    <ul class="door-feat">{''.join(f'<li><b>{e(i["_title"])}</b><span>{e(job(i))}</span></li>' for i in featured)}</ul><span class="door-go">Open the guide →</span></a>
</section>

<aside class="jara home-jara" aria-label="About JARA"><div class="jara-in">
  <a class="jara-shot" href="{B.utm('https://itsjara.com', 'home_banner')}" tabindex="-1" aria-hidden="true"><img src="{R}assets/img/jara-promo.jpg" alt="" width="1000" height="1000" loading="lazy"></a>
  <div class="jara-txt"><h2>Found your ingredients? Track how your hair responds.</h2>
  <p>JARA connects your wash days, products, and monthly progress photos.</p></div>
  <a class="btn" href="{B.utm('https://itsjara.com', 'home_banner')}">Try JARA free</a>
</div></aside>
<aside class="jara home-jara home-dv" aria-label="Free devotional"><div class="jara-in">
  <a class="jara-shot" href="{R}plans/wear-your-god-given-hair/" tabindex="-1" aria-hidden="true"><img src="{R}assets/img/devotional-cover.jpg" alt="" width="636" height="900" loading="lazy"></a>
  <div class="jara-txt"><h2>Wear your God-given hair.</h2>
  <p>A free 11-day devotional: scripture, reflection, and room to write.</p></div>
  <a class="btn" href="{R}plans/wear-your-god-given-hair/">See the devotional</a>
</div></aside>
</div>
{faq}{script}'''
    desc = ('Find a hair-care product or paste its ingredient list and see what is in it: water binders, '
            'oils and butters, protein, silicones, cleansers and fragrance, with every ingredient explained.' if quiet
            else 'Paste a hair-care ingredient list and see every ingredient explained by what it does.')
    title = 'The Good Coil Library: read any hair-care label'
    if scanner:  # search and AI answers: lead with what people type, keep the brand last
        import scan
        title = 'Free Hair Ingredient Checker: Scan Any Label | The Good Coil'
        desc = ('Snap or paste any shampoo or conditioner label. Free hair ingredient checker for protein, silicones, '
                'sulfates, humectants and Curly Girl Method ingredients.')
    html = B.shell(R, title, desc, body, OUT_PATH, 'home')
    if scanner:
        html = html.replace('</head>', scan.structured_data() + '\n</head>', 1)
    if OUT_PATH:  # every copy that isn't the real homepage stays out of search
        html = html.replace('</head>', '<meta name="robots" content="noindex">\n</head>')
    html = html.replace('<main id="main" class="wrap">', '<main id="main" class="home">', 1)
    B.write(OUT_PATH + 'index.html', html)
