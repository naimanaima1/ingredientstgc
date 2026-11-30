"""DRAFT explainer at /fiber-draft/ (noindex, unlinked, outside the sitemap). Content: content/fiber-draft.json.
Article variant of the page standard: hero, a pick-your-concern panel, six accordions (what you might notice /
what helps), a start-with-one-or-two note with three plan cards, reading list. Pending confirmation with Acacia Hair."""
import json, os, html as H
import build as B
e = lambda s: H.escape(str(s))

def chips(r, names):
    out = ''
    for n in names:
        i = B.lookup(n)
        if i:   # only ingredients the Library holds, so every chip leads somewhere
            out += f'<li><a href="{r}{i["_slug"]}/">{e(n)}</a></li>'
    return f'<div class="fd-ing"><span class="pc-label">Ingredients to recognize</span><ul>{out}</ul></div>' if out else ''

def build():
    d = json.load(open(os.path.join(B.ROOT, 'content', 'fiber-draft.json'), encoding='utf-8'))
    r = '../'
    P = d['pillars']
    pill = ''.join(f'''<details class="fd-acc" id="p{i + 1}"><summary><small>{e(p['label'])}</small><b>{e(p['head'])}</b></summary>
<div class="fd-acc-in"><p class="fd-q">{e(p['n'])}: {e(p['q'])}</p>
<h3>What you might notice</h3><p>{e(p['see'])}</p>
<h3>What helps</h3><ul class="fd-steps">{''.join(f'<li>{e(s)}</li>' for s in p['steps'])}</ul>
{chips(r, p['ing'])}<p class="fd-tip"><b>Good Coil tip.</b> {e(p['tip'])}</p></div></details>''' for i, p in enumerate(P))
    start = ''.join(f'''<details class="fd-pick" name="fd-pick"><summary>{e(t)}</summary><div><p><b>Look at:</b> {' · '.join(f'<a href="#p{n}" data-open="p{n}">{e(P[n - 1]["label"])}</a>' for n in ns)}</p><p>{e(s)}</p></div></details>''' for t, ns, s in d['start'])
    plans = ''.join(f'<li><a href="{r}{u}"><b>{e(n)} →</b><span>{e(t)}</span></a></li>' for n, u, t in d['plans'])
    rd = ''.join(f'<li><a href="{e(u)}" rel="noopener">{e(t)}</a></li>' for t, u in d['reading'])
    body = f'''<div class="fd"><p class="fd-banner" role="note">{e(d['banner'])}</p>
<span class="eyebrow">{e(d['eyebrow'])}</span><h1>{e(d['title'])}</h1><p class="gd-lead">{e(d['lede'])}</p>
<a class="gd-go" href="#start">{e(d['hero_go'])} &darr;</a>
<nav class="gd-jump" aria-label="On this page"><a href="#start">What you're noticing</a><a href="#six">The six things</a><a href="#next">Plans</a></nav>
<section id="start"><h2 class="fd-h">{e(d['start_h'])}</h2><p class="fd-note">{e(d['start_note'])}</p><div class="fd-picks">{start}</div></section>
<section id="six"><h2 class="fd-h">The six things to look at</h2><div class="prose">{''.join(f'<p>{e(x)}</p>' for x in d['overlap'][:1])}</div>{pill}</section>
<section id="next"><h2 class="fd-h">Start with one or two</h2><p>{e(d['start_foot'])}</p><h3 class="fd-h3">{e(d['plans_h'])}</h3><ul class="fd-plans">{plans}</ul></section>
<p class="fd-credit">{e(d['credit'])}</p>
<h2 class="fd-h">{e(d['reading_h'])}</h2><ul class="fd-read">{rd}</ul>
<p class="fd-note">{e(d["foot"])}</p></div>
<script>(function(){{function open(id){{var t=document.getElementById(id);if(t&&t.tagName==='DETAILS'){{t.open=true;}}}}
document.addEventListener('click',function(ev){{var a=ev.target.closest('[data-open]');if(a)open(a.getAttribute('data-open'));}});
if(location.hash)open(location.hash.slice(1));window.addEventListener('hashchange',function(){{open(location.hash.slice(1));}});}})();</script>'''
    page = B.shell(r, d['title'] + ' · The Good Coil Library', d['lede'], body, 'fiber-draft/', '')
    page = page.replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write('fiber-draft/index.html', page)
