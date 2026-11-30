"""DRAFT explainer at /fiber-draft/ (noindex, unlinked, outside the sitemap). Content: content/fiber-draft.json.
Plain-language article on six things that shape how hair behaves, pending confirmation with Acacia Hair."""
import json, os, html as H
import build as B
e = lambda s: H.escape(str(s))

def build():
    d = json.load(open(os.path.join(B.ROOT, 'content', 'fiber-draft.json'), encoding='utf-8'))
    r = '../'
    pill = ''.join(f'''<section class="fd-p" aria-labelledby="fd{i}"><h2 id="fd{i}"><span>{i + 1}</span>{e(p['n'])}</h2>
<p class="fd-q">{e(p['q'])}</p><p><b>What you might notice.</b> {e(p['see'])}</p><p><b>What helps.</b> {e(p['does'])}</p></section>''' for i, p in enumerate(d['pillars']))
    rows = ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in d['table'])
    plans = ''.join(f'<li><a href="{r}{u}">{e(n)}</a> <span>{e(t)}</span></li>' for n, u, t in d['plans'])
    rd = ''.join(f'<li><a href="{e(u)}" rel="noopener">{e(t)}</a></li>' for t, u in d['reading'])
    body = f'''<div class="fd"><p class="fd-banner" role="note">{e(d['banner'])}</p>
<h1>{e(d['title'])}</h1><p class="gd-lead">{e(d['lede'])}</p>
<div class="prose">{''.join(f'<p>{e(x)}</p>' for x in d['intro'])}</div>
{pill}
<div class="prose">{''.join(f'<p>{e(x)}</p>' for x in d['overlap'])}</div>
<h2 class="fd-h">{e(d['table_h'])}</h2><p class="fd-note">{e(d['table_note'])}</p>
<table class="fd-t"><thead><tr><th scope="col">You notice</th><th scope="col">Look at</th></tr></thead><tbody>{rows}</tbody></table>
<h2 class="fd-h">{e(d['plans_h'])}</h2><ul class="fd-plans">{plans}</ul>
<p class="fd-credit">{e(d['credit'])}</p>
<h2 class="fd-h">{e(d['reading_h'])}</h2><ul class="fd-read">{rd}</ul>
<p class="fd-note">{e(d["foot"])}</p></div>'''
    out = H.unescape if False else None
    page = B.shell(r, d['title'] + ' · The Good Coil Library', d['lede'], body, 'fiber-draft/', '')
    page = page.replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write('fiber-draft/index.html', page)
