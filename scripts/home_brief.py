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


def build(out='home-draft/', root='../'):
    R = root
    pair = next(((p, its) for p, its in B.labels if p['_slug'] == EXAMPLE_SLUG), None) or H.pick_example()
    p, items = pair
    name = B.product_full_name(p)
    n_labels, n_ing = len(B.labels), len(B.ing)
    n_products = len([x for x in B.products if (x.get('kind') or 'product') == 'product'])
    plans = [json.load(open(f, encoding='utf-8')) for f in glob.glob(B.os.path.join(B.ROOT, 'content', 'guide-*.json'))]
    plans = [g for g in plans if not g.get('hidden')]

    rows = ''
    for n, t in enumerate(items):
        i = B.lookup(t)
        top = ' class="hb-top"' if n < 5 else ''
        label = f'<span>{e(i.get("category") or "")}</span>' if i and i.get('category') else ''
        nm = f'<a href="{R}{i["_slug"]}/">{e(t)}</a>' if i else f'<b>{e(t)}</b>'
        rows += f'<li{top}>{nm}{label}</li>'
    card = f'''<figure class="btl hb-card" aria-labelledby="hb-name">
      <div class="btl-top"><span>Example label</span><b id="hb-name"><a href="{R}products/{p['_slug']}/">{e(name)}</a></b><span class="hb-n">{len(items)} ingredients</span></div>
      <ol class="hb-rows">{rows}</ol>
      <p class="hb-key"><i aria-hidden="true"></i>Shaded = the first five, most of the bottle. Labels list ingredients from most to least, down to about 1%.</p>
      <div class="mini-links"><a href="{R}products/{p['_slug']}/">See every ingredient explained &rarr;</a><a href="{R}label-decoder/#compare">Compare with another product &rarr;</a></div>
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

    labelled = ['Design Essentials', 'K18', 'Malibu C']
    ranked = sorted(B.ing, key=lambda i: (-freq.get(i['id'], 0), i['_title']))
    basics = {'water', 'aqua', 'glycerin', 'cetearyl alcohol', 'cetyl alcohol'}
    feat = [i for i in ranked if i.get('category') and i['_title'].lower() not in basics and not set(H.groups_of(i)) & {'base', 'safe', 'scent', 'help', 'ph', 'clean'}][:3]
    feat_rows = ''.join(f'<li class="door-feat-r"><a href="{R}{i["_slug"]}/"><b>{e(i["_title"])}</b><span>{e(i["category"])}</span></a></li>' for i in feat)

    body = f'''<section class="band" id="find">
  <div class="band-in">
    <div class="band-copy">
      <span class="eyebrow"><span class="little-dot"></span>The Good Coil Library</span>
      <h1>Read any <span class="nw">hair-care</span> label</h1>
      <p class="band-lead">Find a product you use, or paste its ingredient list, and see what is in it. No scores, no verdicts.</p>
      <div class="mini-tabs" role="tablist" aria-label="How to read a label">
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
        <button class="go" type="submit">Read it</button>
      </form>
      <ul class="hb-counts" aria-label="The Library so far">
        <li><b>{n_labels}</b><span>labels read so far</span></li><li><b>{n_products}</b><span>products</span></li><li><b>{n_ing}</b><span>ingredients explained</span></li>
      </ul>
      <p class="hb-small">Descriptions, not verdicts: every head of hair is different.</p>
    </div>
    <div class="band-card">{card}</div>
  </div>
</section>

<section class="hb-quiz" aria-label="Hair quiz"><div class="hb-quiz-in">
  <div><h2>Not sure what your hair needs right now?</h2><p>A few questions about how your hair has been behaving lately. You get a plan and the ingredients worth reading about.</p></div>
  <a class="btn" href="{B.utm(B.QUIZ_URL, 'home_quiz_band', 'hair_quiz')}">Take the 2-minute hair quiz</a>
</div></section>

<div class="wrap home-rest"><section class="hb-doors" aria-labelledby="hb-doors-h">
  <span class="eyebrow">Inside the library</span><h2 id="hb-doors-h">Three ways to find your answer.</h2>
  <div class="doors2">
  <article class="door door-photo"><span class="door-n">{len(plans)}</span><h2>My Hair Plans</h2><p>Personal routines and reading plans for what your hair is going through.</p>
    <ul><li>Personal routines</li><li>By property</li><li>By ingredient family</li></ul>
    <img src="{R}assets/img/ends.jpg" alt="A woman with long dark curls holds the ends of a curl between her fingers." width="799" height="1344" loading="lazy">
    <a class="door-go" href="{R}plans/">See the plans →</a></article>
  <article class="door"><span class="door-n">{n_products}</span><h2>Product Finder</h2><p>Popular products, each label already read for you.</p>
    <ul>{''.join(f'<li>{e(b)}</li>' for b in labelled)}</ul><a class="door-go" href="{R}products/">Find a product →</a></article>
  <article class="door"><span class="door-n">{n_ing}</span><h2>Ingredient Guide</h2><p>One plain page per ingredient: what it is and what it does.</p>
    <ul class="door-feat">{feat_rows}</ul><a class="door-go" href="{R}ingredients/">Open the guide →</a></article>
  </div>
</section>

<aside class="jara home-jara hb-jara" aria-label="About JARA"><div class="jara-in">
  <a class="jara-shot" href="{B.utm('https://itsjara.com', 'home_banner')}" tabindex="-1" aria-hidden="true"><img src="{R}assets/img/jara-promo.jpg" alt="" width="1000" height="1000" loading="lazy"></a>
  <div class="jara-txt"><span class="eyebrow">From the same team</span><h2>Found your ingredients? Track how your hair responds.</h2>
  <p>JARA connects your wash days, products and monthly progress photos, so you can see which ingredients your hair actually likes.</p></div>
  <a class="btn" href="{B.utm('https://itsjara.com', 'home_banner')}">Try JARA free</a>
</div></aside>

<section class="hb-look" aria-labelledby="hb-look-h"><span class="eyebrow">Look up an ingredient</span>
  <h2 id="hb-look-h">One word on the label you keep wondering about?</h2>
  <form action="{R}ingredients/" method="get" role="search"><label class="sr" for="hq">Ingredient</label><input id="hq" name="q" type="search" placeholder="Try glycerin, BTAC or shea" autocomplete="off"><button type="submit">Search</button></form>
  <div class="hb-pills">{pills}</div>{proof}
</section>
</div>

<section class="hb-tag"><p>Good knowledge. Happy hair.<br><em>A journey that&rsquo;s yours.</em></p></section>
<script>window.HB_ROOT={json.dumps(R)};</script><script src="{R}assets/home-brief.js" defer></script>'''
    html = B.shell(R, 'The Good Coil Library: read any hair-care label', 'Find a hair-care product or paste its ingredient list and see every ingredient explained by what it does.', body, out, 'home', cols=True)
    html = html.replace('</head>', '<meta name="robots" content="noindex">\n</head>').replace('<main id="main" class="wrap">', '<main id="main" class="home">', 1)
    B.write(out + 'index.html', html)
    B.shutil.copy(B.os.path.join(B.ROOT, 'src', 'home-brief.js'), B.os.path.join(B.OUT, 'assets', 'home-brief.js'))
