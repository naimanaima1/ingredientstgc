"""Draft homepage built from the owner's brief. Built at /home-draft/ (noindex, outside the sitemap)
so it can be reviewed before it replaces /. Every count, label and function name comes from the
site's own data (B.labels, B.products, B.ing, ingredient 'category'); nothing is hard-coded.
"""
import glob, json
import build as B
import home as H

e = B.e
EXAMPLE_SLUG = 'seht-all-purpose-conditioner'
PICKS = ['Glycerin', 'Panthenol', 'Cetearyl Alcohol', 'Ceramide NP', 'Avocado Oil']


def quiz_band(R):
    return f'''<section class="hb-quiz" aria-label="Hair quiz"><div class="hb-quiz-in">
  <div><h2>Not sure what your hair needs right now?</h2><p>A few questions about how your hair has been behaving lately. You get a plan and the ingredients worth reading about.</p></div>
  <a class="btn" href="{B.utm(B.QUIZ_URL, 'home_quiz_band', 'hair_quiz')}">Take the 2-minute hair quiz</a>
</div></section>'''


def jara_band(R):
    u = B.utm('https://itsjara.com', 'home_banner')
    return f'''<aside class="hb-quiz hb-jara-band" aria-label="About JARA"><div class="hb-quiz-in">
  <a class="hb-jshot" href="{u}" tabindex="-1" aria-hidden="true"><img src="{R}assets/img/jara-promo.jpg" alt="" width="1000" height="1000" loading="lazy"></a>
  <div class="hb-jtxt"><span class="eyebrow">From the same team</span><h2>Found your ingredients? Track how your hair responds.</h2><p>JARA connects your wash days, products and monthly progress photos, so you can see which ingredients your hair actually likes.</p></div>
  <a class="btn" href="{u}">Try JARA free</a>
</div></aside>'''


def H2(html, R):
    """PREVIEW header: the network bar, sub-nav and quiz button fold into one layered Explore menu."""
    a = html.index('<div class="eco-bar">'); b = html.index('<main id="main"')
    quiz = B.utm(B.QUIZ_URL, 'nav_menu', 'hair_quiz')
    head = f'''<header class="hx" id="hx">
  <a href="{R}" class="hx-mark" aria-label="The Good Coil Library home"><span class="brand-symbol" aria-hidden="true">◎</span> the<span class="brand-amp">good</span>coil<span class="hx-sub">Library</span></a>
  <nav class="hx-links" aria-label="Main"><a href="{R}label-decoder/">Label Decoder</a><a href="{R}ingredients/">Ingredients</a><a href="{R}products/">Products</a><a href="{R}plans/">Hair Plans</a></nav>
  <button class="hx-btn" type="button" aria-expanded="false" aria-controls="hx-menu"><span class="hx-burger" aria-hidden="true"></span>Explore</button>
  <div class="hx-menu" id="hx-menu" hidden>
    <div class="hx-layer"><p class="hx-h">In the Library</p><ul>
      <li><a href="{R}label-decoder/"><b>Label Decoder</b><span>Paste or scan a label, see every ingredient</span></a></li>
      <li><a href="{R}ingredients/"><b>Ingredients</b><span>What each one does, from proteins to plant gels</span></a></li>
      <li><a href="{R}products/"><b>Products</b><span>Labels we have read, decoded</span></a></li>
      <li><a href="{R}plans/"><b>Hair Plans</b><span>Week-by-week routines</span></a></li></ul></div>
    <div class="hx-layer hx-sites"><p class="hx-h">Also from The Good Coil</p><ul>
      <li><a href="{quiz}"><b>Take the hair quiz</b><span>Two minutes, a plan for your hair</span></a></li>
      <li><a href="{B.utm('https://itsjara.com', 'nav_menu', 'jara_beta')}"><b>JARA hair journal</b><span>Track wash days and what works</span></a></li>
      <li><a href="{B.utm('https://thegoodcoil.com', 'nav_menu', 'ecosystem')}"><b>The Good Coil</b><span>The main site</span></a></li></ul></div>
  </div>
</header>
<script>(function(){{var b=document.querySelector('.hx-btn'),m=document.getElementById('hx-menu');function set(o){{m.hidden=!o;b.setAttribute('aria-expanded',String(o));}}
b.addEventListener('click',function(){{set(m.hidden);}});document.addEventListener('keydown',function(e){{if(e.key==='Escape'&&!m.hidden){{set(false);b.focus();}}}});
document.addEventListener('click',function(e){{if(!m.hidden&&!m.contains(e.target)&&!b.contains(e.target))set(false);}});}})();</script>
'''
    return html[:a] + head + html[b:]


def build(out='home-draft/', root='../', variant='', rot=False):
    R = root
    pair = next(((p, its) for p, its in B.labels if p['_slug'] == EXAMPLE_SLUG), None) or H.pick_example()
    p, items = pair
    name = B.product_full_name(p)
    n_labels, n_ing = len(B.labels), len(B.ing)
    n_products = len([x for x in B.products if (x.get('kind') or 'product') == 'product'])
    plans = [json.load(open(f, encoding='utf-8')) for f in glob.glob(B.os.path.join(B.ROOT, 'content', 'guide-*.json'))]
    plans = [g for g in plans if not g.get('hidden')]

    ex = {'n': name, 's': p['_slug'], 'i': items}
    scan = variant == 'scan'
    smart = variant == 'next'
    lead = ('Take a photo of the ingredient list on any bottle and see what is in it. No scores, no verdicts.' if scan
            else 'Type a product you use, or paste the ingredient list from the bottle, and see what is in it. No scores, no verdicts.' if smart
            else 'Find a product you use, or paste its ingredient list, and see what is in it. No scores, no verdicts.')
    tabs = ([('mt-scan', 'mp-scan', 'Scan a label')] if scan else []) + [('mt-find', 'mp-find', 'Find a product'), ('mt-paste', 't-form', 'Paste a list')]
    tabs_html = '' if smart else ('<div class="mini-tabs" role="tablist" aria-label="How to read a label">' + ''.join(
        f'<button type="button" role="tab" id="{t}" aria-selected="{str(k == 0).lower()}" aria-controls="{pn}" tabindex="{0 if k == 0 else -1}">{lb}</button>'
        for k, (t, pn, lb) in enumerate(tabs)) + '</div>')
    smart_form = f'''<form class="smart" id="smart" autocomplete="off">
        <label for="sf">Product name or ingredient list</label>
        <div class="smart-row"><textarea id="sf" rows="1" role="combobox" aria-expanded="false" aria-controls="sf-list" aria-describedby="sf-hint" placeholder="e.g. K18, or paste: Water, Glycerin, …"></textarea><button class="go" type="submit">Read it</button></div>
        <ul class="f-list t-list" id="sf-list" role="listbox" hidden></ul>
        <p class="smart-hint" id="sf-hint" role="status">Search {n_products} products, or paste a whole list. iPhone: tap the box, then <b>AutoFill</b> → <b>Scan Text</b>.</p>
      </form>'''
    scan_panel = ('' if not scan else f'''<div class="mini-scan" id="mp-scan" role="tabpanel" aria-labelledby="mt-scan">
        <label class="scan-btn"><input id="scan-in" type="file" accept="image/*" capture="environment"><span class="scan-ico" aria-hidden="true"></span><span><b>Scan the ingredient list</b><small>Opens your camera, or pick a photo</small></span></label>
        <p class="scan-status" id="scan-status" role="status" aria-live="polite"></p>
        <p class="scan-note">Fill the frame with just the ingredient list, in good light. Your photo is read on your phone and never uploaded.</p>
      </div>''')
    card = f'''<figure class="btl mini hb-card{(' v-' + variant) if variant else ''}" id="card" aria-labelledby="btl-name">
      <div class="btl-top"><span id="mini-tag">Example label</span><b id="btl-name"><a href="{R}products/{p['_slug']}/">{e(name)}</a></b><span class="hb-n">{len(items)} ingredients</span></div>
      <div class="mini-q" id="mini-q" role="group" aria-label="Quick checks"></div>
      <p class="mini-words" id="mini-words">{e(', '.join(items))}</p>
      <p class="mini-foot" id="mini-foot"></p>
      <div class="mini-links"><a id="mini-full" href="{R}products/{p['_slug']}/">See every ingredient explained &rarr;</a><a id="mini-cmp" href="{R}label-decoder/#compare">Compare with another product &rarr;</a></div>
    </figure>'''

    freq = {}
    for _, its in B.labels:
        for i in {id(x): x for x in (B.lookup(t) for t in its) if x}.values():
            freq[i['id']] = freq.get(i['id'], 0) + 1
    picks = [(n, B.lookup(n)) for n in PICKS]
    picks = [(n, i) for n, i in picks if i]
    pills = ''.join(f'<a href="{R}{i["_slug"]}/">{e(i["_title"])}</a>' for _, i in picks)
    proof = ''
    if picks:
        i = picks[min(1, len(picks) - 1)][1]
        proof = f'<p class="hb-proof"><a href="{R}{i["_slug"]}/">{e(i["_title"])}</a> is on {freq.get(i["id"], 0)} of the {n_labels} labels we&rsquo;ve read.</p>'

    ranked = sorted(B.ing, key=lambda i: (-freq.get(i['id'], 0), i['_title']))
    BASIC = {'base', 'safe', 'scent', 'help', 'ph', 'clean'}
    everyday = {'Glycerin', 'Cetearyl Alcohol', 'Cetyl Alcohol', 'Water', 'Aqua'}
    featured = [i for i in B.ing if (B.col(i, 'featured') or '').strip().lower() in ('yes', 'y', 'true', 'x', '1')][:6]
    if not featured:
        seen = set()
        for k in ['strength', 'water', 'slip', 'soft', 'hold', 'scalp']:
            pool = [i for i in ranked if k in H.groups_of(i) and not set(H.groups_of(i)) & BASIC and i['id'] not in seen and i['_title'] not in everyday]
            pool = [i for i in pool if not B.CLAIM_WORDS.search(' '.join(i.get(c, '') for c in ('what_it_does', 'buildup_sensitivity_notes', 'category')))]
            if pool:
                featured.append(pool[0]); seen.add(pool[0]['id'])
    def job(i):
        g = [x for x in H.groups_of(i) if x not in BASIC]
        return H.GNAME[g[0]] if g else ''
    labelled = [pp for pp, _ in B.labels][:4]

    stat_items = [(n_labels, 'labels read so far'), (n_products, 'products'), (n_ing, 'ingredients explained')]
    if rot:
        eyebrow = ('<p class="eyebrow hb-rot" id="hb-rot" aria-label="The Library so far"><span class="little-dot"></span>'
                   + ''.join(f'<span class="hb-rot-i{" is-on" if k == 0 else ""}"><b>{n}</b> {t}</span>' for k, (n, t) in enumerate(stat_items)) + '</p>')
        counts = ''
    else:
        eyebrow = '<span class="eyebrow"><span class="little-dot"></span>The Good Coil Library</span>'
        counts = ('<ul class="hb-counts" aria-label="The Library so far">' + ''.join(f'<li><b>{n}</b><span>{t}</span></li>' for n, t in stat_items) + '</ul>')
    body = f'''<section class="band" id="find">
  <div class="band-in">
    <div class="band-copy">
      {eyebrow}
      <h1>Read any <span class="nw">hair-care</span> label</h1>
      <p class="band-lead">{lead}</p>
      {tabs_html}
      {scan_panel}
      {smart_form if smart else ''}<form class="finder mini-find" id="mp-find" role="tabpanel" aria-labelledby="mt-find" autocomplete="off"{' hidden' if scan else ''}{' hidden data-off' if smart else ''}>
        <label class="sr" for="tf">Search products</label>
        <div class="hb-row"><input id="tf" type="text" role="combobox" aria-expanded="false" aria-controls="tf-list" placeholder="Search {n_products} products, e.g. &quot;K18&quot;"><button class="go" type="submit">Read it</button></div>
        <ul class="f-list t-list" id="tf-list" role="listbox" hidden></ul>
        <p class="hb-msg" id="hb-msg" role="status"></p>
      </form>
      <form class="paste mini-paste" id="t-form" role="tabpanel" aria-labelledby="mt-paste" hidden{' data-off' if smart else ''}>
        <p class="scan-review" id="scan-review" hidden></p>
        <label class="sr" for="tt">Ingredient list</label>
        <textarea id="tt" rows="4" placeholder="Paste the list from the back of the bottle"></textarea>
        <p class="hb-scan">On an iPhone? Tap the box, then <b>AutoFill</b> → <b>Scan Text</b>. On Android, copy the list from <b>Google Lens</b> and paste it here.</p>
        <button class="go" type="submit">Read it</button>
      </form>
      {counts}
      <p class="hb-small">Descriptions, not verdicts: every head of hair is different.</p>
    </div>
    <div class="band-card">{card}</div>
  </div>
</section>

{quiz_band(R)}

<div class="wrap home-rest"><section class="hb-doors" aria-labelledby="hb-doors-h">
  <span class="eyebrow">Inside the library</span><h2 id="hb-doors-h">Three ways to find your answer.</h2>
  <div class="doors2">
  <a class="door door-photo" href="{R}plans/"><span class="door-n">{len(plans)}</span><h2>My Hair Plans</h2><p>Personalized routines and educational plans: what is going on, what to do each week, and what to look for on a label.</p>
    <img src="{R}assets/img/ends.jpg" alt="A woman with long dark curls holds the ends of a curl between her fingers." width="799" height="1344" loading="lazy">
    <span class="door-go">See the plans →</span></a>
  <a class="door" href="{R}products/"><span class="door-n">{n_products}</span><h2>Product Finder</h2><p>Popular products, with {n_labels} labels read so far, each decoded ingredient by ingredient.</p>
    <ul>{''.join(f'<li>{e(B.product_full_name(x))}</li>' for x in labelled)}</ul><span class="door-go">Find a product →</span></a>
  <a class="door" href="{R}ingredients/"><span class="door-n">{n_ing}</span><h2>Ingredient Guide</h2><p>Look up any ingredient and what it does, from proteins to plant gels.</p>
    <ul class="door-feat">{''.join(f'<li><b>{e(i["_title"])}</b><span>{e(job(i))}</span></li>' for i in featured)}</ul><span class="door-go">Open the guide →</span></a>
  </div>
</section>

</div>
{jara_band(R)}
<div class="wrap home-rest hb-rest">


</div>

<script>window.HB_ROOT={json.dumps(R)};window.DX_ROOT={json.dumps(R)};window.MINI_EXAMPLE={json.dumps(ex, ensure_ascii=False)};window.HB_VARIANT={json.dumps(variant)};</script><script src="{R}assets/decoder.js" defer></script><script src="{R}assets/home-brief.js" defer></script>{f'<script src="{R}assets/scan.js" defer></script>' if scan else ''}'''
    html = B.shell(R, 'The Good Coil Library: read any hair-care label', 'Find a hair-care product or paste its ingredient list and see every ingredient explained by what it does.', body, out, 'home', cols=True)
    html = html.replace('</head>', '<meta name="robots" content="noindex">\n</head>')
    if smart:
        html = H2(html, R).replace('<main id="main" class="wrap">', '<main id="main" class="home">', 1)
    B.write(out + 'index.html', html)
    if not variant:
        build('home-draft/a/', '../../', 'tap')
        build('home-draft/next/', '../../', 'next')   # PREVIEW: one menu, one smart field, one accent
        build('home-draft/b/', '../../', 'few')
        build('home-draft/rotate/', '../../', 'tap', rot=True)
    B.shutil.copy(B.os.path.join(B.ROOT, 'src', 'home-brief.js'), B.os.path.join(B.OUT, 'assets', 'home-brief.js'))
    inner_drafts()


INNER = ['panthenol/', 'products/seht-all-purpose-conditioner/']


def inner_drafts():
    """Copies of one ingredient page and one product page under /home-draft/, wearing the new shared pieces:
    the footer in three columns, then the full-width quiz and JARA bands. Content is the live page's own."""
    import re
    for path in INNER:
        src = B.os.path.join(B.OUT, path, 'index.html')
        if not B.os.path.exists(src):
            continue
        h = open(src, encoding='utf-8').read()
        h = re.sub(r'(href|src|action|data-root)="\.\./', r'\1="../../', h)
        R = '../' * (path.count('/') + 2)
        h = re.sub(r'<nav class="footer-links".*?</nav>', lambda m: B.FOOT_COLS(R), h, flags=re.S)
        h = h.replace('<footer', quiz_band(R) + '\n' + jara_band(R) + '\n<footer', 1)
        h = h.replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
        B.write('home-draft/' + path + 'index.html', h)
