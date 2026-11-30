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

def tagged(r, tags):
    out = ''
    for t in tags:
        hits = [p for p in B.products if t in [x.strip().lower() for x in (p.get('properties') or '').split(',')]]
        if not hits: continue
        show = hits[:4]
        links = ''.join(f'<li><a href="{r}products/{p["_slug"]}/">{e((p.get("brand") or "").strip())} {e(p["name"].strip())}</a></li>' for p in show)
        more = f'<li class="fd-more"><a href="{r}products/">and {len(hits) - len(show)} more in the Library</a></li>' if len(hits) > len(show) else ''
        out += f'<div class="fd-prod"><span class="pc-label">In the Library: tagged {e(t)} ({len(hits)})</span><ul>{links}{more}</ul></div>'
    return out + ('<p class="fd-fine">Tags come from the ingredient lists and what each brand says it does. They describe a product, not a result.</p>' if out else '')

def build():
    d = json.load(open(os.path.join(B.ROOT, 'content', 'fiber-draft.json'), encoding='utf-8'))
    r = '../'
    P = d['pillars']
    pill = ''.join(f'''<details class="fd-acc" id="p{i + 1}"><summary><small>{e(p['label'])}</small><b>{e(p['head'])}</b></summary>
<div class="fd-acc-in"><p class="fd-q">{e(p['n'])}: {e(p['q'])}</p>
<h3>What you might notice</h3><p>{e(p['see'])}</p>
<h3>What helps</h3><ul class="fd-steps">{''.join(f'<li>{e(s)}</li>' for s in p['steps'])}</ul>
{chips(r, p['ing'])}{tagged(r, p.get('tags', []))}{''.join(f'<p class="fd-fine"><a href="{r}properties/{sl}/">Browse {e(lb)} in the Ingredient Library →</a></p>' for sl, lb in p.get('prop', []))}<p class="fd-tip"><b>Good Coil tip.</b> {e(p['tip'])}</p></div></details>''' for i, p in enumerate(P))
    start = ''.join(f'<label class="fd-opt"><input type="checkbox" value="{i}" data-p="{",".join(map(str, ns))}" data-s="{e(sn)}"><span>{e(t)}</span></label>' for i, (t, ns, sn) in enumerate(d['start']))
    names = json.dumps([[p['label'], p['head']] for p in P])
    plans = ''.join(f'<li><a href="{r}{u}"><b>{e(n)} →</b><span>{e(t)}</span></a></li>' for n, u, t in d['plans'])
    rd = ''.join(f'<li><a href="{e(u)}" rel="noopener">{e(t)}</a></li>' for t, u in d['reading'])
    body = f'''<div class="fd"><p class="fd-banner" role="note">{e(d['banner'])}</p>
<span class="eyebrow">{e(d['eyebrow'])}</span><h1>{e(d['title'])}</h1><p class="gd-lead">{e(d['lede'])}</p>
<a class="gd-go" href="#start">{e(d['hero_go'])} &darr;</a>
<nav class="gd-jump" aria-label="On this page"><a href="#start">What you're noticing</a><a href="#six">The six things</a><a href="#next">Plans</a></nav>
<section id="start"><h2 class="fd-h">{e(d['start_h'])}</h2><p class="fd-note">{e(d['start_note'])}</p><fieldset class="fd-picks"><legend class="sr">Tap everything you notice</legend>{start}</fieldset><div class="fd-result" id="fd-result" aria-live="polite"><p class="fd-note">Pick one or more to see where to look first.</p></div><button type="button" class="fd-clear" id="fd-clear" hidden>Start over</button></section>
<section id="six"><h2 class="fd-h">The six things to look at</h2><div class="prose">{''.join(f'<p>{e(x)}</p>' for x in d['overlap'][:1])}</div>{pill}</section>
<section id="next"><h2 class="fd-h">Start with one or two</h2><p>{e(d['start_foot'])}</p><h3 class="fd-h3">{e(d['plans_h'])}</h3><ul class="fd-plans">{plans}</ul></section>
<p class="fd-credit">{e(d['credit'])}</p>
<h2 class="fd-h">{e(d['reading_h'])}</h2><ul class="fd-read">{rd}</ul>
<p class="fd-note">{e(d["foot"])}</p></div>
<script>(function(){{var N={names};var box=document.querySelectorAll('.fd-opt input'),res=document.getElementById('fd-result'),clr=document.getElementById('fd-clear');
function upd(){{var c={{}},tips=[],n=0;box.forEach(function(b){{if(b.checked){{n++;b.parentNode.classList.add('on');tips.push(b.getAttribute('data-s'));b.getAttribute('data-p').split(',').forEach(function(k){{c[k]=(c[k]||0)+1;}});}}else b.parentNode.classList.remove('on');}});
clr.hidden=!n;if(!n){{res.innerHTML='<p class="fd-note">Pick one or more to see where to look first.</p>';return;}}
var ks=Object.keys(c).sort(function(a,b){{return c[b]-c[a]||a-b;}}),h='<h3>Look at these first</h3><ol class="fd-look">';
ks.slice(0,3).forEach(function(k){{h+='<li><a href="#p'+k+'" data-open="p'+k+'"><b>'+N[k-1][0]+'</b> <span>'+N[k-1][1]+'</span></a></li>';}});
h+='</ol>';if(ks.length>3)h+='<p class="fd-note">Also possible: '+ks.slice(3).map(function(k){{return '<a href="#p'+k+'" data-open="p'+k+'">'+N[k-1][0]+'</a>';}}).join(', ')+'.</p>';
if(n>1)h+='<p class="fd-note">Your picks overlap, which is common. Start with the first one or two and give a change six to eight weeks.</p>';
h+='<ul class="fd-tips">'+tips.slice(0,3).map(function(t){{return '<li>'+t+'</li>';}}).join('')+'</ul>';res.innerHTML=h;}}
box.forEach(function(b){{b.addEventListener('change',upd);}});clr.addEventListener('click',function(){{box.forEach(function(b){{b.checked=false;}});upd();}});
function open(id){{var t=document.getElementById(id);if(t&&t.tagName==='DETAILS'){{t.open=true;}}}}
document.addEventListener('click',function(ev){{var a=ev.target.closest('[data-open]');if(a)open(a.getAttribute('data-open'));}});
if(location.hash)open(location.hash.slice(1));window.addEventListener('hashchange',function(){{open(location.hash.slice(1));}});}})();</script>'''
    page = B.shell(r, d['title'] + ' · The Good Coil Library', d['lede'], body, 'fiber-draft/', '')
    page = page.replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write('fiber-draft/index.html', page)
