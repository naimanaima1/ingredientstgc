"""Hair plans: guide-shaped pages at /plans/<slug>/, plus the /plans/ index.

One section per question, in a single column, plain language. Content files are
content/guide-*.json; every section except the hero is optional, so a plan that has
no "causes" or no weekly schedule simply leaves that key out.
"""
import json, re, os, glob
import build as B

e = B.e
LABELS = {'established': 'Established', 'promising': 'Promising', 'emerging': 'Emerging', 'cosmetic': 'Cosmetic support'}

def links(r, ls):
    out = []
    for label, target in ls:
        if target.startswith('properties/') or target.startswith('groups/'):
            out.append(f'<a href="{r}{target}">{e(label)}</a>')
        else:
            i = B.lookup(target)
            if i:
                out.append(f'<a href="{r}{i["_slug"]}/">{e(label)}</a>')
    return ' · '.join(out)

JARA_URL = 'https://itsjara.com'

JARA_DEFAULT = {
    'track': ('Save this plan to JARA',
              'Stop screenshotting routines. Track your wash days, products, and monthly growth photos in one place.'),
    'end': ('Found your ingredients? Track how your hair responds.',
            "JARA connects your wash days, products, and monthly progress photos, so you can see what your routine is really doing."),
}
SLUG = ['']


def jara_card(r, head, text, cls='', btn=None, steps=''):
    btn = btn or 'Try JARA free'
    """One quiet prompt: small app picture, a short line, one button."""
    return f'''<aside class="jara {cls}" aria-label="About JARA"><div class="jara-in">
    <a class="jara-shot" href="{B.utm(JARA_URL, 'plan_cta', content=SLUG[0])}" tabindex="-1" aria-hidden="true"><img src="{r}assets/img/jara-promo.jpg" alt="" width="1000" height="1000" loading="lazy"></a>
    <div class="jara-txt"><h2>{e(head)}</h2><p>{e(text)}</p>{steps}</div>
    <a class="btn" href="{B.utm(JARA_URL, 'plan_cta', content=SLUG[0])}">{btn}</a>
  </div></aside>'''


def jara(where, r='../../', over=None):
    """A prompt to carry the plan into JARA. Two per guide: one where the plan
    first asks you to write things down, one at the end. A plan can word its own
    in its json under "jara": {"track": [head, text], "end": [head, text]}."""
    head, text = (over or {}).get(where) or JARA_DEFAULT[where]
    if where == 'track':
        steps = (f'<ol class="jara-next" aria-label="What to do next"><li>Follow the plan</li>'
                 f'<li><a href="{r}products/">Explore products</a></li><li>Track it in JARA</li></ol>')
        return jara_card(r, head, text, 'jara-save', 'Try JARA free', steps)
    return track_choice(r)


# How to keep going after reading a plan: the matching care plan in JARA (when there is one)
# and a free printable to do it by hand. Printables live on itsjara.com behind a short email
# form; plans without their own printable get the wash day toolkit.
TRACK = {
    'winter-arc-lock-in': ('Winter Moisture & Softness', ('Winter Arc Lock-In', '/winter-arc-lock-in',
        'A free 19-page guide: the five habits in depth, a label cheat sheet, a 12-week tracker and photo check-ins.')),
    'mega-growth-and-retention': ('Length Retention', ('Length Check Challenge', '/length-check-challenge',
        'A free 4-page printable: five check-ins, back-view landmarks and a chart of the length you kept.')),
    'moisture-and-protein': ('Damage Recovery & Strengthening', None),
}
# Plans whose printable can be requested right here: the form posts to JARA's sign-up endpoint,
# which adds the address to the JARA email list and emails the PDF (same list and email as itsjara.com).
LEAD_FORMS = {
    'winter-arc-lock-in': {'printable': 'winter-arc-lock-in', 'pdf': '/jara-winter-arc-lock-in.pdf',
                           'button': 'Email me the free guide', 'cover': 'winter-arc-lock-in-guide-cover.jpg',
                           'title': 'Get the free Winter Arc Lock-In guide',
                           'blurb': '19 pages to keep this winter: every habit in more depth than fits here, plus the tools to actually do it.',
                           'inside': ['The five habits, each with the science behind it',
                                      'A label cheat sheet to take shopping',
                                      'A before-your-appointment worksheet for your doctor',
                                      'A morning and night checklist for your mirror',
                                      'A 12-week tracker and four photo check-ins']},
}
LEAD_ENDPOINT = JARA_URL + '/api/printable-signup'

def lead_form(slug, name, fid='get-guide', button=None, short=False):
    f = LEAD_FORMS.get(slug)
    if not f:
        return ''
    pdf = B.utm(JARA_URL + f['pdf'], 'plan_end', 'printables', f'{slug}_form')
    legal = ('By signing up, you join the <b>JARA email list</b>.' if short else
             f'By signing up, you join the <b>JARA email list</b>. JARA is the hair journal app from The Good Coil. '
             f"You'll get the {e(name)} PDF and occasional JARA emails, and you can unsubscribe anytime. "
             f'<a href="{JARA_URL}/privacy">Privacy</a>')
    return f'''<form class="lead-form" id="{fid}" data-endpoint="{LEAD_ENDPOINT}" data-printable="{e(f['printable'])}" data-slug="{e(slug)}" data-where="{fid}" data-no-nudge data-fallback="{B.utm(JARA_URL + TRACK[slug][1][1], 'plan_end', 'printables', f'{slug}_print')}" novalidate>
        <label for="{fid}-email">Your email</label>
        <div class="lead-row"><input id="{fid}-email" name="email" type="email" autocomplete="email" required placeholder="you@email.com">
        <button type="submit" class="btn">{e(button or f['button'])}</button></div>
        <input class="lead-hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        <p class="lead-legal">{legal}</p>
        <p class="lead-msg" role="status" aria-live="polite" hidden></p>
        <p class="lead-ok" hidden>Check your inbox. Can't wait? <a href="{pdf}" download>Download it now &rarr;</a></p>
        <noscript><p><a href="{B.utm(JARA_URL + TRACK[slug][1][1], 'plan_end', 'printables', f'{slug}_print')}">Get it on itsjara.com &rarr;</a></p></noscript>
      </form>'''

def guide_section(slug, name):
    """The closing download: cover, what's inside, the form. Replaces the 'next plan' links."""
    f = LEAD_FORMS[slug]
    inside = ''.join(f'<li>{e(x)}</li>' for x in f['inside'])
    return f'''<div class="gdl">
    <figure class="gdl-cover"><img src="../../assets/img/{e(f['cover'])}" alt="The JARA Winter Arc Lock-In guide cover" width="1100" height="850" loading="lazy"><span>Free · 19 pages</span></figure>
    <div class="gdl-txt"><span class="eyebrow">Free guide</span><h2>{e(f['title'])}</h2><p>{e(f['blurb'])}</p>
      <ul class="ticks">{inside}</ul>{lead_form(slug, name, 'get-guide')}</div>
  </div>'''

TOOLKIT = ('wash day toolkit', '/free-hair-tracker',
           'A free printable wash log, length chart and trim tracker. Print it and fill it in after each wash.')


def track_choice(r):
    slug = SLUG[0]
    plan, sheet = TRACK.get(slug, (None, None))
    name, path, blurb = sheet or TOOLKIT
    if plan:
        app = (f'Choose the <b>{e(plan)}</b> care plan in JARA (Me → Reminders) and it reminds you when '
               'treatments are due. Log each wash in seconds and see which days went best.')
    else:
        app = ('Log each wash day with your products and a photo, set reminders for this plan\'s steps, '
               'and JARA shows you which routine gives you your best days.')
    go = B.utm(JARA_URL + '/try', 'plan_end', content=f'{slug}_app')
    dl = B.utm(JARA_URL + path, 'plan_end', 'printables', f'{slug}_print')
    return f'''<aside class="jara track" id="track" aria-label="Track this plan"><div class="track-in">
    <h2>Track this plan <em>your way</em></h2>
    <div class="track-opts">
      <div class="track-opt track-app"><span class="eyebrow">In the app</span><h3>{'Save this plan in JARA' if (STD[0] and plan) else 'Track it in JARA'}</h3><p>{app}</p><a class="btn" href="{go}">Try JARA free</a></div>
      <div class="track-opt track-hand"><span class="eyebrow">On paper</span><h3>Track it by hand</h3><p>{e(blurb)}</p>{lead_form(slug, name) or f'<a class="btn btn-line" href="{dl}">Get the free {e(name)}</a>'}</div>
    </div>
  </div></aside>'''


def explainer(d, key, id_, cls=''):
    c = d.get(key)
    if not c:
        return None
    items = ''.join(
        f'<li><h3>{e(i[0])}</h3><p>{e(i[1])}</p>' + (f'<p class="gd-why">{e(i[2])}</p>' if len(i) > 2 and i[2] else '') + '</li>'
        for i in c['items'])
    return section(id_, c['title'], c.get('intro'), f'<ul class="gd-causes">{items}</ul>', cls), (id_, c.get('jump', c['title']))

def shortlist(r, rows):
    """Name + purpose rows. A name links to its product page when the catalog has it
    (so rows light up after a later catalog pull), and stays plain text until then."""
    def norm(x): return re.sub(r'[^a-z0-9]', '', x.lower().replace('é', 'e'))
    idx = {norm(B.product_full_name(p)): p for p in B.products}
    li = []
    for name, purpose in rows:
        p = idx.get(norm(name)) or next((q for k, q in idx.items() if norm(name) in k or k in norm(name)), None)
        nm = f'<a href="{r}products/{p["_slug"]}/">{e(name)}</a>' if p else e(name)
        li.append(f'<li><b>{nm}</b><span>{e(purpose)}</span></li>')
    return f'<ul class="gd-short">{"".join(li)}</ul>'


SYNTH = ('carbomer', 'pvp', 'vp/va', 'vp copolymer', 'acrylates', 'polyquaternium')

def _norm(x):
    return re.sub(r'[^a-z0-9]', '', x.lower().replace('é', 'e').replace("'", ''))

def find_product(ref):
    """A catalog id (TGC-046) or a name, matched loosely. None if we do not have it yet."""
    if re.match(r'TGC-\d+$', ref or ''):
        return next((p for p in B.products if p.get('id') == ref), None)
    idx = {_norm(B.product_full_name(p)): p for p in B.products}
    n = _norm(ref)
    return idx.get(n) or next((q for k, q in idx.items() if n in k or k in n), None)

def prod_card(r, entry, screen=False):
    """[id or name, tag, note]. Links when we have the product; plain text until then."""
    ref, tag, note = (list(entry) + ['', ''])[:3]
    p = find_product(ref)
    label = B.product_full_name(p) if p else ref
    if re.match(r'TGC-\d+$', ref or '') and not p:
        return ''
    name = f'<a href="{r}products/{p["_slug"]}/">{e(label)}</a>' if p else e(label)
    flag = ''
    if screen and p:
        inci = (p.get('full ingredient list') or '').lower()
        hit = [w for w in SYNTH if w in inci]
        if hit:
            flag = f'<span class="pc-flag">Has {e(hit[0])} in its list</span>'
    return (f'<li class="pc">{f"<span class=pc-tag>{e(tag)}</span>" if tag else ""}'
            f'<b>{name}</b>{f"<small>{e(note)}</small>" if note else ""}{flag}</li>')

def prod_strip(r, entries, screen=False, label='What to use'):
    cards = ''.join(prod_card(r, x, screen) for x in entries)
    if not cards:
        return ''
    return f'<div class="pc-wrap"><span class="pc-label">{e(label)}</span><ul class="pc-strip">{cards}</ul></div>'

GZ_TONES = ['cobalt', 'citrus', 'mist', 'ink']

def gz_image(d, wi, n, extra):
    """Step picture slot. Uses src/img/<slug>-w<wash>-s<step>.jpg (or extra['image']) when it exists;
    otherwise a designed colour panel, so the layout already reads as finished and a photo can drop in."""
    fn = extra.get('image') or f"{d['slug']}-w{wi}-s{n}.jpg"
    path = os.path.join(B.ROOT, 'src', 'img', fn)
    if os.path.exists(path):
        alt = extra.get('image_alt', '')
        w, h = 1200, 1200
        try:
            from PIL import Image
            with Image.open(path) as im:
                w, h = im.size
        except Exception:
            pass
        tall = ' gz-tall' if h > w * 1.15 else ''
        pos = f' style="object-position:{e(extra["image_pos"])}"' if extra.get('image_pos') else ''
        return f'<figure class="gz-img{tall}"><img src="../../assets/img/{e(fn)}" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy"{pos}></figure>'
    return '<figure class="gz-img gz-ph" aria-hidden="true"><i></i><i></i><i></i></figure>'

def _ing_link(r, name):
    """Link an ingredient name to its library page when we have it."""
    i = B.lookup(name) if hasattr(B, 'lookup') else None
    return f'<a href="{r}{i["_slug"]}/">{e(name)}</a>' if i else e(name)

def gz_blocks(r, extra):
    """The deeper layer of a guided step: subhead, more paragraphs, swipe cards, folds,
    a myth callout, a this-vs-that pair and the lock-in. All plain HTML, no script needed."""
    out = ''
    for x in extra.get('more', []):
        out += f'<p>{e(x)}</p>'
    for b in extra.get('blocks', []):
        t = b.get('type')
        if t == 'h':
            out += f'<h4 class="gz-sub">{e(b["text"])}</h4>'
        elif t == 'quote':
            out += f'<blockquote class="gz-quote"><p>{e(b["text"])}</p></blockquote>'
        elif t == 'p':
            out += f'<p>{e(b["text"])}</p>'
        elif t == 'myth':
            out += (f'<aside class="gz-myth"><span class="gz-kicker">{e(b.get("kicker", "Myth"))}</span>'
                    f'<b>{e(b["title"])}</b>' + ''.join(f'<p>{e(x)}</p>' for x in b.get('paras', [])) + '</aside>')
        elif t == 'chips':
            chips = ''.join(f'<li>{_ing_link(r, c) if b.get("link_ing") else e(c)}</li>' for c in b['items'])
            out += f'<div class="gz-chips"><span class="pc-label">{e(b["title"])}</span><ul>{chips}</ul>' + (f'<p class="gz-note">{e(b["note"])}</p>' if b.get('note') else '') + '</div>'
        elif t == 'cards':
            cards = ''
            for n, it in enumerate(b['items'], 1):
                head, body = it[0], it[1]
                tag = it[2] if len(it) > 2 else ''
                hl = _ing_link(r, head) if b.get('link_ing') else e(head)
                cards += ('<li>' + ('' if STD[0] else f'<span class="gz-card-n">{n:02d}</span>') + (f'<span class="gz-card-tag">{e(tag)}</span>' if tag else '')
                          + f'<b>{hl}</b><p>{e(body)}</p></li>')
            grid = STD[0] and (b.get('grid') or len(b['items']) <= 4)
            swipe = '' if grid else (f'<span class="gz-swipe" aria-hidden="true">Swipe for {e(b["title"].lower())} &rarr;</span>' if STD[0] else '<span class="gz-swipe" aria-hidden="true">More &rarr;</span>')
            out += (f'<div class="gz-cards{" gz-cards-grid" if grid else ""}"><div class="gz-cards-head"><span class="pc-label">{e(b["title"])}</span>'
                    f'{swipe}</div>'
                    f'<ul aria-label="{e(b["title"])}">{cards}</ul></div>')
        elif t == 'vs':
            cols = ''.join(f'<div><span class="gz-kicker">{e(a)}</span><p>{e(c)}</p></div>' for a, c in b['items'])
            out += f'<div class="gz-vs">{cols}</div>' + (f'<p class="gz-note">{e(b["note"])}</p>' if b.get('note') else '')
        elif t == 'fold':
            inner = ''.join(f'<p>{e(x)}</p>' for x in b.get('paras', []))
            if b.get('list'):
                inner += '<ul class="gz-dl">' + ''.join(f'<li><b>{_ing_link(r, a) if b.get("link_ing") else e(a)}</b> {e(c)}</li>' for a, c in b['list']) + '</ul>'
            if b.get('steps'):
                inner += '<ol class="gz-how">' + ''.join(f'<li>{e(x)}</li>' for x in b['steps']) + '</ol>'
            for x in b.get('after', []):
                inner += f'<p>{e(x)}</p>'
            out += (f'<details class="gz-fold"><summary>{e(b["title"])}' + (f'<small>{e(b["sub"])}</small>' if b.get('sub') else '')
                    + f'</summary><div class="gz-fold-in">{inner}</div></details>')
        elif t == 'edit':
            strip = prod_strip(r, b['use'], False, b.get('label', 'What to use'))
            cls = 'pc-grid' if b.get('grid') else ('pc-grid pc-stack' if (STD[0] and len(b['use']) <= 3) else '')
            out += strip.replace('class="pc-wrap"', f'class="pc-wrap {cls}"', 1) if cls else strip
        elif t == 'ladder':
            # Ingredients ranked by the strength of the evidence: one vertical list, no side scrolling.
            tiers, total = '', len(b['tiers'])
            for n, tr in enumerate(b['tiers']):
                meter = ''.join(f'<i class="{"on" if k < total - n else ""}"></i>' for k in range(total))
                rows = ''.join(
                    f'<li><b>{_ing_link(r, it[0]) if b.get("link_ing", True) else e(it[0])}</b><p>{e(it[1])}</p>'
                    + (f'<p class="gz-caveat">{e(it[2])}</p>' if len(it) > 2 and it[2] else '') + '</li>'
                    for it in tr['items'])
                tiers += (f'<li class="gz-tier"><div class="gz-tier-h"><span class="gz-meter" aria-hidden="true">{meter}</span>'
                          f'<b>{e(tr["label"])}</b>' + (f'<small>{e(tr["note"])}</small>' if tr.get('note') else '')
                          + f'</div><ul>{rows}</ul></li>')
            out += (f'<div class="gz-ladder"><span class="pc-label">{e(b["title"])}</span>'
                    + (f'<p class="gz-ladder-key">{e(b["key"])}</p>' if b.get('key') else '') + f'<ol>{tiers}</ol></div>')
        elif t == 'rows':
            items = ''.join(f'<li><b>{e(a)}</b><span>{e(c)}</span></li>' for a, c in b['items'])
            out += (f'<div class="gz-rows"><span class="pc-label">{e(b["title"])}</span><ul>{items}</ul></div>')
        elif t == 'list':
            items = ''.join(f'<li><b>{_ing_link(r, a) if b.get("link_ing") else e(a)}</b>'
                            + (f'<span class="gz-card-tag">{e(tag)}</span>' if tag else '') + f'<p>{e(c)}</p></li>'
                            for a, c, tag in ((list(x) + [''])[:3] for x in b['items']))
            out += f'<div class="gz-list"><span class="pc-label">{e(b["title"])}</span><ul>{items}</ul></div>'
    return out

STD = [False]   # page standard on (preview pages only): see content notes in the hair plans doc

def gz_lockin(extra, n=None):
    label = 'Lock-in' if STD[0] else (f'Lock-in #{n:02d}' if n else 'The lock-in')
    return (f'<p class="gz-lock"><span class="gz-kicker">{label}</span>{e(extra["lockin"])}</p>' if extra.get('lockin') else '')

def hero_cta(d):
    """Email-first pages: the guide form, with a quiet way into the content. Otherwise the buttons."""
    slug = d.get('track_as', d['slug'])
    if d.get('email_first') and slug in LEAD_FORMS:
        name = TRACK[slug][1][0]
        return (lead_form(slug, name, 'hero-guide', d.get('hero_button'), short=True)
                + f'<a class="gd-skip" href="#routine">{e(d.get("go_link", "Read the article"))} &darr;</a>')
    return f'<a class="gd-go" href="#routine">{e(d.get("go", "Start with the routine"))} {"&darr;" if STD[0] else "→"}</a>{hero_print(d)}'

def hero_print(d):
    """A second hero button to the plan's free printable, when the page asks for one."""
    if not d.get('hero_print'):
        return ''
    sheet = TRACK.get(d.get('track_as', d['slug']), (None, None))[1]
    if not sheet:
        return ''
    url = '#get-guide' if d.get('track_as', d['slug']) in LEAD_FORMS else B.utm(JARA_URL + sheet[1], 'plan_hero', 'printables', f"{d['slug']}_print")
    return f'<a class="gd-go gd-go-line" href="{url}">{e(d["hero_print"])}</a>'

def section(id_, title, intro, inner, cls=''):
    return f'''<section class="gd-sec {cls}" id="{id_}"><div class="tp-in">
  <h2>{e(title)}</h2>
  {f'<p class="gd-lead">{e(intro)}</p>' if intro else ''}
  {inner}
</div></section>'''

def page(d):
    r = '../../'
    SLUG[0] = d.get('track_as', d['slug'])
    STD[0] = bool(d.get('std'))
    def save():
        if d.get('email_first') or d.get('std'):   # standard: one conversion block, at the end
            return
        if not any('jara-save' in x for x in out):
            out.append(jara('track', r, d.get('jara')))
    cat = {c.get('id'): c for c in B.cat}
    out = []
    jump = []

    # 1. why
    if d.get('causes'):
        c = d['causes']
        items = ''.join(f'<li><h3>{e(t)}</h3><p>{e(what)}</p><p class="gd-why">{e(why)}</p></li>' for t, what, why in c['items'])
        bk = '<span class="gz-book" aria-hidden="true">00</span>' if (d.get('openers') and not d.get('std')) else ''
        out.append(section('why', c['title'], c.get('intro'), bk and f'{bk}<ul class="gd-causes">{items}</ul>' or f'<ul class="gd-causes">{items}</ul>', 'gz-bk' if bk else ''))
        jump.append(('why', c.get('jump', c['title'])))

    # 2. before you start
    if d.get('stock'):
        s = d['stock']
        items = ''.join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in s['items'])
        out.append(section('stock', s['title'], s.get('intro'), f'<ul class="gd-stock">{items}</ul>', 'gd-paper'))
        jump.append(('stock', s.get('jump', s['title'])))

    # 2b. are you ready? swipeable yes / not yet cards, and the optional prep
    if d.get('ready'):
        rd = d['ready']
        cards = ''.join(
            f'<li class="rd-card" data-i="{n}"><span class="rd-n">{n + 1} of {len(rd["items"])}</span><b>{e(a)}</b><p>{e(b)}</p>'
            f'<div class="rd-btns" role="group" aria-label="{e(a)}"><button type="button" data-v="1">Yep</button><button type="button" data-v="0">Not yet</button></div></li>'
            for n, (a, b) in enumerate(rd['items']))
        v = rd['verdict']
        prep = ''
        if rd.get('prep'):
            pr = rd['prep']
            rows = ''.join(f'<li><span class="ro-n">{e(n)}</span><b>{e(t)}</b><p>{e(w)}</p></li>' for n, t, w in pr['items'])
            pn = f'<p class="ro-note">{e(pr["note"])}</p>' if pr.get('note') else ''
            prep = (f'<details class="gd-fold rd-prep" id="prep"><summary>{e(pr["title"])}<small>{e(pr["sub"])}</small></summary>'
                    f'<p class="gd-lead">{e(pr["intro"])}</p><ol class="ro-weeks">{rows}</ol>{pn}</details>')
        inner = f'''<div class="rd" data-total="{len(rd['items'])}">
  <ul class="rd-cards" aria-label="Readiness cards, swipe to see more">{cards}</ul>
  <p class="rd-hint" aria-hidden="true">Swipe for the next one &rarr;</p>
  <div class="rd-out" role="status" aria-live="polite" hidden
       data-all="{e(v['all'])}" data-four="{e(v['four'])}" data-few="{e(v['few'])}"
       data-wait="{e(v['wait'])}"><p class="rd-msg"></p><a class="rd-go" href="#routine">Go to the routine &rarr;</a></div>
</div>{prep}'''
        out.append(section('ready', rd['title'], rd.get('intro'), inner, 'gd-paper'))
        jump.append(('ready', rd.get('jump', rd['title'])))

    # 3. routine: wash day open, between wash days folded
    if d.get('routine'):
        ro = d['routine']
        def one(n, st):
            t, x = st[0], st[1]
            extra = st[2] if len(st) > 2 else {}
            note = f'<p class="gd-stepnote">{e(extra["note"])}</p>' if extra.get('note') else ''
            if extra.get('link'):
                note += f'<p class="gd-stepnote"><a class="gd-link" href="{r}{extra["link"][1]}">{e(extra["link"][0])} &rarr;</a></p>'
            strip = prod_strip(r, extra['use'], extra.get('screen', False), extra.get('label', 'What to use')) if extra.get('use') else ''
            return f'<li><span>{n}</span><div><b>{e(t)}</b><p>{e(x)}</p>{note}{strip}</div></li>'
        bits = ''
        if d.get('layout') == 'guided':
            gz, k = '', 0
            for wi, w in enumerate(ro.get('washes') or [ro['wash']], 1):
                gz += f'<div class="gz-band"><span class="eyebrow">{e(w["sub"])}</span><h3>{e(w["title"])}</h3></div>'
                for n, st in enumerate(w['steps'], 1):
                    t, x = st[0], st[1]
                    extra = st[2] if len(st) > 2 else {}
                    note = f'<p class="gz-note">{e(extra["note"])}</p>' if extra.get('note') else ''
                    if extra.get('link'):
                        note += f'<p class="gz-note"><a class="gd-link" href="{r}{extra["link"][1]}">{e(extra["link"][0])} &rarr;</a></p>'
                    strip = prod_strip(r, extra['use'], extra.get('screen', False), extra.get('label', 'What to use')) if extra.get('use') else ''
                    tone = GZ_TONES[k % 4]
                    flip = ' gz-flip' if k % 2 else ''
                    rich = gz_blocks(r, extra)
                    if extra.get('deeper'):
                        dp = extra['deeper']
                        if d.get('unfold'):  # the lesson shown openly, under its own heading
                            deeper = (f'<div class="gz-lesson"><h4 class="gz-lesson-h">{e(dp.get("title", "Go deeper"))}</h4>'
                                      f'{gz_blocks(r, dp)}</div>')
                        else:
                          deeper = (f'<details class="gz-fold gz-deeper" data-track="{e(dp.get("title", "Go deeper"))}" data-habit="{k + 1}"><summary>{e(dp.get("title", "Go deeper"))}'
                                  + (f'<small>{e(dp["sub"])}</small>' if dp.get('sub') else '')
                                  + f'</summary><div class="gz-fold-in">{gz_blocks(r, dp)}</div></details>')
                    else:
                        deeper = ''
                    long_ = ' gz-long' if (rich or deeper) else ''
                    dek = f'<p class="gz-dek"><em>{e(extra["dek"])}</em></p>' if extra.get('dek') else ''
                    # a rich step reads: lead, deeper layer, products, lock-in, then the small print
                    body_ = (f'<p>{e(x)}</p>{rich}{strip}{deeper}{gz_lockin(extra)}{note}' if (rich or deeper) else f'<p>{e(x)}</p>{note}{strip}{gz_lockin(extra)}')
                    rich = rich or deeper
                    if d.get('openers'):
                        fn = extra.get('image') or f"{d['slug']}-w{wi}-s{n}.jpg"
                        img = (f'<img src="../../assets/img/{e(fn)}" alt="{e(extra.get("image_alt", ""))}" loading="lazy"'
                               + (f' style="object-position:{e(extra["image_pos"])}"' if extra.get('image_pos') else '') + '>') if os.path.exists(os.path.join(B.ROOT, 'src', 'img', fn)) else ''
                        quote = f'<blockquote class="gz-quote"><p>{e(extra["quote"])}</p><cite>The Good Coil</cite></blockquote>' if (extra.get('quote') and not d.get('std')) else ''
                        body2 = f'<p class="gz-lead">{e(x)}</p>{quote}{rich}{strip}{deeper}{gz_lockin(extra, k + 1)}{note}'
                        gz += (f'<section class="gz-open" id="step-{k + 1}"><figure class="gz-open-img">{img}</figure>'
                               f'<div class="gz-open-txt">{"" if d.get("std") else f"<span class=gz-open-n aria-hidden=true>{k + 1:02d}</span>"}'
                               f'<span class="gz-kicker">{e(ro.get("chapter", "Step"))} {f"{k + 1} of {len(w["steps"])}" if d.get("std") else f"{k + 1:02d}"}</span><h3>{e(t)}</h3>{dek}</div></section>'
                               f'<section class="gz-step gz-col" data-tone="{tone}"><div class="gz-txt gz-colin">{body2}</div></section>')
                        k += 1
                        continue
                    gz += (f'<section class="gz-step{flip}{long_}" data-tone="{tone}" id="step-{k + 1}"><div class="gz-grid">'
                           f'<div class="gz-txt"><span class="gz-n" aria-hidden="true">{k + 1:02d}</span>{f'<span class="gz-kicker gz-chapter">{e(ro["chapter"])} {k + 1:02d}</span>' if ro.get('chapter') else ''}<h3>{e(t)}</h3>{dek}{body_}</div>'
                           f'{gz_image(d, wi, n, extra)}</div></section>')
                    k += 1
            bits = f'<div class="gz-steps">{gz}</div>'
            if ro.get('between'):
                bt = ro['between']
                groups = ''.join(f'<div><h4>{e(kk)}</h4><ul class="ticks">' + ''.join(f'<li>{e(x)}</li>' for x in v) + '</ul></div>' for kk, v in bt['groups'])
                bits += f'<div class="gz-after"><details class="gd-fold"{" open" if d.get("unfold") else ""}><summary>{e(bt["title"])}<small>{e(bt["sub"])}</small></summary><div class="gd-between">{groups}</div></details></div>'
            out.append(f'<section class="gz-sec" id="routine"><div class="tp-in gz-head"><h2>{e(ro["title"])}</h2>' + (f'<p class="gd-lead">{e(ro["intro"])}</p>' if ro.get('intro') else '') + f'</div>{bits}</section>')
            jump.append(('routine', ro.get('jump', ro['title'])))
            save()
            ro = None
    if d.get('routine') and ro is not None:
        for w in (ro.get('washes') or [ro['wash']]):
            steps = ''.join(one(n, st) for n, st in enumerate(w['steps'], 1))
            bits += f'''<div class="gd-washday"><h3>{e(w['title'])}<small>{e(w['sub'])}</small></h3><ol class="gd-steps">{steps}</ol></div>'''
        if ro.get('between'):
            bt = ro['between']
            groups = ''.join(f'<div><h4>{e(k)}</h4><ul class="ticks">' + ''.join(f'<li>{e(x)}</li>' for x in v) + '</ul></div>' for k, v in bt['groups'])
            bits += f'''<details class="gd-fold"><summary>{e(bt['title'])}<small>{e(bt['sub'])}</small></summary><div class="gd-between">{groups}</div></details>'''
        out.append(section('routine', ro['title'], ro.get('intro'), bits, 'gd-mist'))
        jump.append(('routine', ro.get('jump', ro['title'])))
        save()
    # 4a. a winding week-by-week timeline: one idea at a time on a phone
    if d.get('timeline'):
        tl = d['timeline']
        kit = ''
        if tl.get('kit'):
            kit = f'<div class="tl-kit">{prod_strip(r, tl["kit"]["use"], False, tl["kit"]["label"])}</div>'
        lis, dots = '', ''
        for n, it in enumerate(tl['items'], 1):
            notes = ''.join(f'<p class="tl-note"><b>{e(a)}</b> {e(b)}</p>' for a, b in it.get('notes', []))
            use = prod_strip(r, it['use'], False, it.get('label', 'What to use')) if it.get('use') else ''
            lis += (f'<li class="tl-item" id="week-{n}"><span class="tl-dot" aria-hidden="true">{n}</span>'
                    f'<div class="tl-card"><span class="tl-tag">Week {n} &middot; {e(it["tag"])}</span>'
                    f'<h3>{e(it["title"])}</h3><p>{e(it["text"])}</p>{use}{notes}'
                    + (f'<p class="tl-lock"><b>Lock-in.</b> {e(it["lockin"])}</p>' if it.get('lockin') else '') + '</div></li>')
            dots += f'<button type="button" data-i="{n - 1}" aria-label="Week {n}: {e(it["title"])}"{" aria-current=true" if n == 1 else ""}>{n}</button>'
        inner = (kit + f'<nav class="tl-path" aria-label="Weeks">{dots}</nav>'
                 f'<ol class="tl-list">{lis}</ol><p class="rd-hint tl-hint" aria-hidden="true">Swipe for the next week &rarr;</p>')
        out.append(section('weeks', tl['title'], tl.get('intro'), inner, 'gd-paper tl-sec'))
        jump.append(('weeks', tl.get('jump', tl['title'])))
        save()

    # 4. a card per week (styles, or what each week does)
    if d.get('weeks'):
        wk = d['weeks']
        # one grid, every style the same size. A style without a photo gets a
        # drawn tile rather than being hidden behind a hover.
        cards = ''
        for n, it in enumerate(wk['items']):
            t, x = it[0], it[1]
            if len(it) > 2:
                top = (f'<img src="{r}assets/img/{e(it[2])}" alt="{e(it[3])}" '
                       f'width="799" height="1344" loading="lazy">')
                cls = 'has-photo'
            else:
                top = f'<span class="gd-tile" aria-hidden="true"><em>{e(t)}</em></span>'
                cls = f'no-photo tint-{n % 3}'
            cards += f'<li class="{cls}">{top}<b>{e(t)}</b><p>{e(x)}</p></li>'
        out.append(section('weeks', wk['title'], wk.get('intro'),
                           f'<ul class="gd-styles2">{cards}</ul>'))
        jump.append(('weeks', wk.get('jump', wk['title'])))

    x = explainer(d, 'techniques', 'tech')
    if x:
        out.append(x[0]); jump.append(x[1])

    # 4b. a twelve-week treatment rotation (glass hair)
    if d.get('rota'):
        ro = d['rota']
        ph = ''.join(
            f'<li><span class="eyebrow">{e(a)}</span><b>{e(b)}</b><p>{e(c)}</p></li>'
            for a, b, c in ro.get('phases', []))
        rows = ''.join(
            f'<li><span class="ro-n">{e(n)}</span><b>{e(t)}</b><p>{e(w)}</p></li>'
            for n, t, w in ro['items'])
        inner = (f'<ol class="ro-phases">{ph}</ol>' if ph else '') + f'<ol class="ro-weeks">{rows}</ol>'
        if ro.get('note'):
            inner += f'<p class="ro-note">{e(ro["note"])}</p>'
        out.append(section('rota', ro['title'], ro.get('intro'), inner))
        jump.append(('rota', ro.get('jump', ro['title'])))

    # 5. what to use
    if d.get('use'):
        u = d['use']
        rows = ''
        for name, job, how, ids in u['items']:
            picks = [cat[i] for i in ids if i in cat]
            names = ', '.join(f'<a href="{r}products/{p["_slug"]}/">{e(B.product_full_name(p))}</a>' for p in picks)
            rows += f'''<li><div class="gd-job"><b>{e(name)}</b><span class="pill">{e(how)}</span></div>
          <p>{e(job)}</p>
          {f'<p class="gd-picks">From our catalog: {names}</p>' if names else '<p class="gd-picks gd-none">Nothing in our catalog yet.</p>'}</li>'''
        out.append(section('use', u['title'], u.get('intro'), f'<ul class="gd-use">{rows}</ul>', 'gd-paper'))
        jump.append(('use', u.get('jump', u['title'])))

    x = explainer(d, 'strength', 'strength', 'gd-paper')
    if x:
        out.append(x[0]); jump.append(x[1])

    # 6. how many at once
    if d.get('choose'):
        ch = d['choose']
        paras = ''.join(f'<div class="gd-choice"><h3>{e(t)}</h3><p>{e(x)}</p></div>' for t, x in ch['items'])
        lead = f'<p class="gd-lead">{e(ch["intro"])}</p>' if ch.get('intro') else ''
        out.append(f'''<section class="gd-sec" id="choose"><div class="tp-in">
  <h2>{e(ch['title'])}</h2>{lead}
  <div class="gd-choices">{paras}</div>
  {(f'<h3 class="gd-short-h">{e(ch["shortlist"]["title"])}</h3>' + shortlist(r, ch["shortlist"]["items"]) + f'<p class="gd-short-n">{e(ch["shortlist"]["note"])}</p>') if ch.get("shortlist") else ''}
</div></section>''')
        jump.append(('choose', ch.get('jump', ch['title'])))

    # 7. what to look for on a label
    if d.get('ing'):
        g = d['ing']
        items = ''.join(f'''<li><div class="gd-job"><b>{e(n)}</b><span class="ev ev-{k}">{e(LABELS[k])}</span></div><p>{e(t)}</p><p class="tp-links">{links(r, ls)}</p></li>''' for n, t, k, ls in g['items'])
        out.append(section('label', g['title'], g.get('intro'), f'<ul class="gd-ing">{items}</ul>', 'gd-mist'))
        jump.append(('label', g.get('jump', g['title'])))

    x = explainer(d, 'climate', 'climate')
    if x:
        out.append(x[0]); jump.append(x[1])

    # 8. troubleshooting
    if d.get('trouble'):
        tr = d['trouble']
        items = ''.join(f'<div><h4>{e(a)}</h4><p>{e(b)}</p></div>' for a, b in tr['items'])
        out.append(section('help', tr['title'], tr.get('intro'), f'<div class="gd-trouble">{items}</div>'))
        jump.append(('help', tr.get('jump', tr['title'])))

    if d.get('book') and d['book'].get('url'):
        bkd = d['book']
        out.append(f'''<aside class="book" aria-label="A guide to go with this plan"><div class="book-in">
    <div class="book-txt"><span class="eyebrow">{e(bkd.get('eyebrow', 'Go deeper'))}</span><h2>{e(bkd['title'])}</h2><p>{e(bkd['text'])}</p></div>
    <a class="btn" href="{e(B.utm(bkd['url'], 'plan_resource', 'ebook', d['slug']))}">{e(bkd.get('button', 'Get the guide'))}</a>
  </div></aside>''')

    # 9. closing band
    if d.get('end'):
        en = d['end']
        lst = ''.join(f'<li>{e(x)}</li>' for x in en.get('list', []))
        nxt = ''.join(f'<a href="{r}{u}"><small>{e(why)}</small><b>{e(n)} →</b></a>' for n, why, u in en.get('next', []))
        if d.get('email_first'):
            nxt = ''
        right = (f'<ul>{lst}</ul>' if lst else '') + (f'<div class="tp-next">{nxt}</div>' if nxt else '')
        src = f'<p class="tp-ref">Source: {e(en["source"])}</p>' if en.get('source') else ''
        if en.get('sources'):
            src += '<p class="tp-ref gz-sources"><b>Sources</b> ' + ' · '.join(f'<a href="{e(u)}" rel="noopener">{e(t)}</a>' for t, u in en['sources']) + '</p>'
        notes = ''.join(f'<p>{e(x)}</p>' for x in en.get('notes', []))
        out.append(f'''<section class="gd-sec gd-ink" id="end"><div class="tp-in">
  <div class="gd-derm"><div>{'<span class="gz-book" aria-hidden="true">06</span>' if (d.get('openers') and not d.get('std')) else ''}<h2>{e(en['title'])}</h2>{notes}{src}</div><div>{right}</div></div>
  {guide_section(d.get('track_as', d['slug']), TRACK[d.get('track_as', d['slug'])][1][0]) if d.get('email_first') else ''}
</div></section>''')
        if d.get('email_first'):
            plan = TRACK.get(d.get('track_as', d['slug']), (None, None))[0]
            out.append(jara_card(r, 'Rather track it in the app?',
                                 f'JARA is the hair journal from The Good Coil. Choose the {plan} care plan and it reminds you on the right days, logs each wash in seconds, and shows you which wash days went best.' if plan else
                                 'JARA is the hair journal from The Good Coil. Log each wash in seconds and see which routine gives you your best days.',
                                 'jara-end', 'Try JARA free'))
        else:
            out.append(jara('end', r, d.get('jara')))

    if d.get('std') and 'id="track"' in ''.join(out):
        jump.append(('track', d.get('track_jump', 'Track it')))
    jump = [j for j in jump if j[0] not in d.get('jump_skip', [])]
    jump_html = ''.join(f'<a href="#{a}">{e(b)}</a>' for a, b in jump)
    hero_cls = 'gd-hero gz-hero' if d.get('layout') == 'guided' else 'gd-hero'
    body = f'''<section class="{hero_cls}">
  <div class="gd-copy">
    <span class="eyebrow">{e(d['eyebrow'])}</span>
    <h1>{e(d['name'])}</h1>
    <p class="gd-tag"><em>{e(d['tagline'])}</em></p>
    <p class="gd-intro">{e(d['intro'])}</p>
    {hero_cta(d)}
  </div>
  <div class="tp-photo"><img src="{r}assets/img/{e(d['image'])}" alt="{e(d['image_alt'])}" width="848" height="1424"{f' style="object-position:{e(d["image_pos"])}"' if d.get('image_pos') else ''}></div>
</section>
{f'<p class="fd-banner" role="note">{e(d["preview_note"])}</p>' if d.get('preview_note') else ''}<nav class="gd-jump" aria-label="On this page">{jump_html}</nav>
{''.join(out)}
<script src="{r}assets/guide.js" defer></script>
<p class="source tp-in tp-source"><span>The Good Coil hair plan · Ref {e(d['id'])}</span><a href="{r}plans/">All hair plans</a><a href="{r}about/">How we write these</a></p>'''
    outp = d.get('_out', f"plans/{d['slug']}/")
    html = B.shell(r, f"{d['name']} · The Good Coil", d.get('description', d['tagline']), body, outp, 'plans')
    html = html.replace('<main id="main" class="wrap">', '<main id="main" class="gd">', 1)
    if d.get('hidden') or d.get('_out'):  # preview versions: reachable by link, never indexed or listed
        html = html.replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write(outp + 'index.html', html)
    return d

def index_page(guides):
    cfg = json.load(open(os.path.join(B.ROOT, 'content', 'plans-index.json'), encoding='utf-8'))
    by = {g['slug']: g for g in guides}
    feat = [by[x] for x in cfg['featured'] if x in by]
    others = [g for g in guides if g['slug'] not in cfg['featured']]
    cs = cfg.get('devotional')
    cards = ''.join(f'''<li><a href="{g['slug']}/"><img src="../assets/img/{e(g['image'])}" alt="" width="848" height="1424" loading="lazy"><span class="eyebrow">{e(g['eyebrow'].split(' · ')[-1])}</span><h2>{e(g['name'])}</h2><p><em>{e(g['tagline'])}</em></p></a></li>''' for g in feat)
    if cs:
        cards += f'''<li><a href="{cs['slug']}/"><img src="../assets/img/{e(cs['image'])}" alt="" width="{cs['w']}" height="{cs['h']}" loading="lazy"><span class="eyebrow">{e(cs['eyebrow'])}</span><h2>{e(cs['name'])}</h2><p><em>{e(cs['blurb'])}</em></p></a></li>'''
    rest = ''.join(f'<li><a href="{g["slug"]}/"><b>{e(g["name"])}</b><span>{e(g["tagline"])}</span></a></li>' for g in others)
    body = f'''  <section class="page-head"><span class="eyebrow"><span class="little-dot"></span>The Good Coil</span><h1>Hair plans</h1>
  <p>{len(guides)+1} guides: what is going on, what to do each week, and what to look for on a label. Steps are jobs, not brands, so you can follow them with what you already own.</p></section>
  <h2 class="plans-h">Featured</h2>
  <ul class="plan-cards">{cards}</ul>
  <h2 class="plans-h">{e(cfg.get('others_title', 'More plans'))}</h2>
  <ul class="plan-list">{rest}</ul>
  <p class="fine">These are guides to cosmetic hair care, not medical advice. For hair loss, scalp conditions or allergies, talk to a dermatologist or doctor.</p>'''
    B.write('plans/index.html', B.shell('../', 'Hair plans · The Good Coil', f'{len(guides)} hair-care guides from The Good Coil: edges, length retention, moisture, shine, wash and goes and winter care.', body, 'plans/', 'plans'))

REDIRECTS = {'healthy-edges': 'edge-growth-plan', 'deep-moisture-protein-balance': 'moisture-and-protein', 'mega-growth-retention': 'mega-growth-and-retention', 'winter-arc-lock-in-v2': 'winter-arc-lock-in'}

def build():
    out = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(B.ROOT, 'content', 'guide-*.json')))]
    out.sort(key=lambda g: g.get('order', 99))
    for g in out:
        page(g)
    index_page([g for g in out if not g.get('hidden')])
    live = {g['slug'] for g in out}
    for old, new in REDIRECTS.items():  # the plan pages these replaced
        if new in live:
            B.write(f'plans/{old}/index.html', f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{B.SITE}/plans/{new}/">
<meta http-equiv="refresh" content="0; url=../{new}/"><meta name="robots" content="noindex"></head>
<body><p>This plan is now at <a href="../{new}/">/plans/{new}/</a>.</p></body></html>
''')
    return out
