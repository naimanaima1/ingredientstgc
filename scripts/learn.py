"""Hair label guides at /learn/ and /learn/<slug>/ (in the sitemap). Content: content/learn.json.

Each guide answers one reader question from research/buyer-questions.json (its "row"), opens with the
direct answer, links every ingredient it names to its Library page (only ingredients the Library holds),
and ends with one next step: the Label Scanner (cta "scan") or the JARA free diary (cta "jara").
Inline markup in the content: **bold**, [text](/path/ or https://...), [[Ingredient Name]].
"""
import json, os, re, html as H
import build as B

e = lambda s: H.escape(str(s), quote=True)
SRC = os.path.join(B.ROOT, 'content', 'learn.json')


def inline(t, r):
    """Owner-written text: escape it, then turn the three marks into HTML."""
    t = e(t)
    def ing(m):
        name = H.unescape(m.group(1)); i = B.lookup(name)
        return f'<a href="{r}{i["_slug"]}/">{e(name)}</a>' if i else e(name)
    t = re.sub(r'\[\[(.+?)\]\]', ing, t)
    def link(m):
        text, url = m.group(1), H.unescape(m.group(2))
        if url.startswith('/'):
            return f'<a href="{r}{e(url[1:])}">{text}</a>'
        return f'<a href="{e(url)}" rel="noopener" target="_blank">{text}</a>'
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, t)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)


def block(b, r):
    if isinstance(b, str):
        return f'<p>{inline(b, r)}</p>'
    if 'list' in b:
        return '<ul>' + ''.join(f'<li>{inline(x, r)}</li>' for x in b['list']) + '</ul>'
    if 'steps' in b:
        return '<ol class="lg-steps">' + ''.join(f'<li>{inline(x, r)}</li>' for x in b['steps']) + '</ol>'
    if 'table' in b:
        t = b['table']
        head = ''.join(f'<th scope="col">{e(h)}</th>' for h in t['head'])
        rows = ''.join('<tr>' + ''.join(f'<td data-l="{e(t["head"][i])}">{inline(c, r)}</td>' for i, c in enumerate(row)) + '</tr>' for row in t['rows'])
        return f'<div class="lg-table"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
    raise ValueError(f'unknown block {list(b)}')


CSS = '''<style>
.lg{max-width:760px;margin:0 auto;padding:clamp(20px,4vw,48px) 0 56px;color:#432731}
.lg .crumbs{font-size:14px;margin-bottom:14px}.lg .crumbs a{color:#2548d7}
.lg h1{font-size:clamp(32px,5vw,48px);line-height:1.05;letter-spacing:-.035em;margin:0 0 18px;text-wrap:balance}
.lg h2{font-size:clamp(22px,3vw,28px);line-height:1.15;letter-spacing:-.02em;margin:40px 0 12px;text-wrap:balance}
.lg p,.lg li{font-size:17px;line-height:1.65}.lg p{margin:0 0 14px}
.lg .lede{font-size:clamp(18px,2.2vw,21px);line-height:1.55;border-left:4px solid #dcf473;padding-left:16px}
.lg a{color:#2548d7;text-underline-offset:3px}
.lg-go{display:inline-flex;align-items:center;min-height:50px;padding:0 22px;margin:6px 0 8px;border:2px solid #432731;background:#dcf473;color:#432731!important;font-weight:800;text-decoration:none;box-shadow:4px 4px 0 #432731}
.lg-table{overflow-x:auto;margin:10px 0 18px;border:1px solid #d7d1cf}
.lg table{border-collapse:collapse;width:100%;font-size:15px}.lg th,.lg td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid #e6e1de}
.lg th{background:#f3f0ea;font-weight:800}
.lg-steps{counter-reset:s;list-style:none;padding:0}.lg-steps li{counter-increment:s;position:relative;padding-left:44px;margin:0 0 12px}
.lg-steps li::before{content:counter(s);position:absolute;left:0;top:0;width:30px;height:30px;border-radius:50%;background:#2548d7;color:#fff;font-weight:800;display:grid;place-items:center;font-size:15px}
.lg-faq details{border-top:1px solid #d7d1cf}.lg-faq details:last-child{border-bottom:1px solid #d7d1cf}
.lg-faq summary{min-height:52px;display:flex;align-items:center;font-weight:800;font-size:17px;cursor:pointer;padding:8px 0}
.lg-cta{margin:40px 0 24px;padding:24px;background:#2548d7;color:#fff}.lg-cta h2{margin:0 0 8px;color:#fff}.lg-cta p{color:#e9edff}
.lg-more ul{padding-left:20px}.lg-src{font-size:14px;color:#6a5860}.lg-src a{color:#6a5860}
@media(max-width:600px){.lg thead{display:none}.lg tr{display:block;padding:8px 0;border-bottom:1px solid #e6e1de}.lg td{display:block;border:0;padding:3px 10px}.lg td::before{content:attr(data-l);display:block;font-size:12px;font-weight:800;color:#6a5860}}
</style>'''

CTA = {
    'scan': ('Check your own bottle', 'Snap the back of any hair product and see what\'s in it, ingredient by ingredient. Free, and the photo stays on your phone.', 'Snap a label'),
    'jara': ('Keep the record without trying', 'JARA is a free hair diary: log each wash day in under a minute and link every product to how your hair turned out. JARA Pro shows what your best wash days have in common.', 'Start your free hair diary'),
}


def cta(g, r):
    h, p, btn = CTA[g['cta']]
    url = r if g['cta'] == 'scan' else B.utm('https://itsjara.com', 'learn_guide', 'jara_beta', g['slug'])
    return f'<aside class="lg-cta"><h2>{e(h)}</h2><p>{e(p)}</p><a class="lg-go" href="{e(url)}">{e(btn)}</a></aside>'


def ld(g):
    url = f'{B.SITE}/learn/{g["slug"]}/'
    graph = [
        {'@type': 'Article', 'headline': g['title'], 'description': g['desc'], 'url': url, 'mainEntityOfPage': url,
         'inLanguage': 'en', 'publisher': {'@type': 'Organization', 'name': 'The Good Coil', 'url': 'https://thegoodcoil.com'}},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': f['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in g['faq']]},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Ingredient Library', 'item': f'{B.SITE}/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Hair label guides', 'item': f'{B.SITE}/learn/'},
            {'@type': 'ListItem', 'position': 3, 'name': g['title'], 'item': url}]},
    ]
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def page(g, guides):
    r = '../../'
    first = f'<a class="lg-go" href="{r}">Snap a label</a>' if g['cta'] == 'scan' else ''
    secs = ''.join(f'<section><h2>{e(s["h"])}</h2>' + ''.join(block(b, r) for b in s['blocks']) + '</section>' for s in g['sections'])
    faq = '<section class="lg-faq"><h2>Quick answers</h2>' + ''.join(f'<details><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>' for f in g['faq']) + '</section>'
    more = '<section class="lg-more"><h2>More hair label guides</h2><ul>' + ''.join(
        f'<li><a href="{r}learn/{o["slug"]}/">{e(o["title"])}</a></li>' for o in guides if o is not g) + '</ul></section>'
    src = '<p class="lg-src">Sources: ' + '; '.join(f'<a href="{e(s["u"])}" rel="noopener" target="_blank">{e(s["t"])}</a>' for s in g['sources']) + '. Ingredient descriptions come from the Library\'s own pages.</p>'
    body = (f'{CSS}<article class="lg"><nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Ingredient Library</a> / <a href="{r}learn/">Hair label guides</a></nav>'
            f'<h1>{e(g["title"])}</h1><p class="lede">{inline(g["lede"], r)}</p>{first}{secs}{cta(g, r)}{faq}{more}{src}</article>')
    html = B.shell(r, g['seo_title'], g['desc'], body, f'learn/{g["slug"]}/', 'learn')
    return html.replace('</head>', ld(g) + '\n</head>', 1)


def hub(d):
    r = '../'; h = d['hub']
    items = ''.join(f'<li><a href="{r}learn/{g["slug"]}/"><b>{e(g["title"])}</b></a><br>{e(g["desc"])}</li>' for g in d['guides'])
    body = (f'{CSS}<article class="lg"><nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Ingredient Library</a></nav>'
            f'<h1>{e(h["title"])}</h1><p class="lede">{e(h["lede"])}</p><ul class="lg-hub">{items}</ul>'
            f'<aside class="lg-cta"><h2>{e(CTA["scan"][0])}</h2><p>{e(CTA["scan"][1])}</p><a class="lg-go" href="{r}">Snap a label</a></aside></article>')
    return B.shell(r, h['seo_title'], h['desc'], body, 'learn/', 'learn')


_D = None
def guides():
    global _D
    if _D is None:
        _D = json.load(open(SRC, encoding='utf-8'))
    return _D['guides']


def for_tags(tags):
    """The guides for a page with these property tags: the ones tagged to them, else the '*' guide (reading a label)."""
    tags = {t.lower() for t in tags}
    hit = [g for g in guides() if tags & set(g['tags'])]
    return hit or [g for g in guides() if '*' in g['tags']]


def box(tags, r, heading='Guides for this'):
    """A short "read next" block for ingredient and property pages. Internal links only."""
    picks = for_tags(tags)
    if any('*' in g['tags'] for g in picks):
        heading = 'Read next'  # no guide for this topic yet: the general one
    items = ''.join(f'<li><a href="{r}learn/{g["slug"]}/">{e(g["title"])}</a></li>' for g in picks)
    return (f'<section class="section lg-next"><div class="intro"><span class="eyebrow">Hair label guides</span><h2>{e(heading)}</h2></div>'
            f'<div><ul class="lg-next-list">{items}</ul><p class="lg-next-all"><a href="{r}learn/">All hair label guides</a></p></div></section>')


def build():
    d = json.load(open(SRC, encoding='utf-8'))
    for g in d['guides']:  # every guide is reachable: its tags are '*' or a property that has a page
        for t in g['tags']:
            assert t == '*' or B.prop_slug(t) in B.PROP_PAGES, f'learn.json: guide {g["slug"]} tag {t!r} has no property page'
    assert any('*' in g['tags'] for g in d['guides']), "learn.json: one guide needs tag '*' for pages no other guide fits"
    B.write('learn/index.html', hub(d))
    for g in d['guides']:
        B.write(f'learn/{g["slug"]}/index.html', page(g, d['guides']))
    return ['learn/'] + [f'learn/{g["slug"]}/' for g in d['guides']]
