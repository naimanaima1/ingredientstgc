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


SIX_TILES = lambda P: ''.join(f'<li><a href="#p{i + 1}" data-open="p{i + 1}"><small>{e(p["label"])}</small><b>{e(p["head"])}</b></a></li>' for i, p in enumerate(P))

def sections_html(r, P):
    return ''.join(f'''<details class="fd-acc" id="p{i + 1}" data-n="{i + 1}"><summary><small>{e(p['label'])}</small><b>{e(p['head'])}</b></summary>
<div class="fd-acc-in"><p class="fd-q">{e(p['n'])}: {e(p['q'])}</p>
<h3>What you might notice</h3><p>{e(p['see'])}</p>
<h3>What helps</h3><ul class="fd-steps">{''.join(f'<li>{e(s)}</li>' for s in p['steps'])}</ul>
{chips(r, p['ing'])}{tagged(r, p.get('tags', []))}{''.join(f'<p class="fd-fine"><a href="{r}properties/{sl}/">Browse {e(lb)} in the Ingredient Library →</a></p>' for sl, lb in p.get('prop', []))}<p class="fd-tip"><b>Good Coil tip.</b> {e(p['tip'])}</p></div></details>''' for i, p in enumerate(P))

def sec(id_, title, inner, cls='', lead=None):
    return f'<section class="gd-sec {cls}" id="{id_}"><div class="tp-in"><h2>{e(title)}</h2>{f"<p class=gd-lead>{e(lead)}</p>" if lead else ""}{inner}</div></section>'

SCRIPT_OPEN = """<script>(function(){function open(id){var t=document.getElementById(id);if(t&&t.tagName==='DETAILS'){t.open=true;}}
document.addEventListener('click',function(ev){var a=ev.target.closest('[data-open]');if(a)open(a.getAttribute('data-open'));});
if(location.hash)open(location.hash.slice(1));window.addEventListener('hashchange',function(){open(location.hash.slice(1));});})();</script>"""

def hero(d, P, quiz):
    title = 'What is your hair telling you?' if quiz else d['title']
    tag = 'Tap what you notice. We show only the parts that match.' if quiz else d.get('hero_tag', 'Six things to look at before you change your products.')
    return f'''<section class="gd-hero fd-hero"><div class="gd-copy"><span class="eyebrow">{'Quiz' if quiz else 'Article'} · hair science</span><h1>{e(title)}</h1>
<p class="gd-tag"><em>{e(tag)}</em></p><p class="gd-intro">{e(d['lede'])}</p>
<a class="gd-go" href="#start">{e(d['hero_go'])} &darr;</a></div>
<div class="fd-hero-art"><span class="pc-label">The six things</span><ol>{SIX_TILES(P)}</ol></div></section>'''

def page(quiz=False):
    d = json.load(open(os.path.join(B.ROOT, 'content', 'fiber-draft.json'), encoding='utf-8'))
    r = '../../' if quiz else '../'
    P = d['pillars']
    opts = ''.join(f'<label class="fd-opt"><input type="checkbox" value="{i}" data-p="{",".join(map(str, ns))}" data-s="{e(sn)}"><span>{e(t)}</span></label>' for i, (t, ns, sn) in enumerate(d['start']))
    panel = (f'<p class="fd-note">{e(d["start_note"])}</p><fieldset class="fd-picks"><legend class="sr">Tap everything you notice</legend>{opts}</fieldset>'
             '<button type="button" class="fd-clear" id="fd-clear" hidden>Start over</button>'
             '<div class="fd-result" id="fd-result" aria-live="polite"><p class="fd-note">Pick one or more to see where to look first.</p></div>')
    six = sections_html(r, P)
    plans = ''.join(f'<a href="{r}{u}"><small>{e(t)}</small><b>{e(n)} →</b></a>' for n, u, t in d['plans'])
    rd = ''.join(f'<li><a href="{e(u)}" rel="noopener">{e(t)}</a></li>' for t, u in d['reading'])
    jump = [('start', "What you're noticing"), ('six', 'The six things'), ('next', 'Where to go next')]
    out = [sec('start', d['start_h'], panel, 'gd-paper')]
    if quiz:
        out.append(sec('six', 'Where to look', f'<div id="fq-secs" class="fq-secs">{six}</div><p><button type="button" class="fd-all" id="fq-all" hidden>See all six</button> <a class="fd-fine" href="{r}fiber-draft/">Read the full article instead →</a></p>'))
    else:
        out.append(sec('six', 'The six things to look at', f'<div class="prose"><p>{e(d["overlap"][0])}</p></div>{six}'))
    out.append(sec('next', d.get('plans_h', 'Where to go next'), f'<p>{e(d["start_foot"])}</p><div class="tp-next">{plans}</div>', 'gd-ink', None))
    out.append(f'<section class="gd-sec gd-paper"><div class="tp-in"><p class="fd-credit">{e(d["credit"])}</p><h2 class="fd-h">{e(d["reading_h"])}</h2><ul class="fd-read">{rd}</ul>{f'<p class="fd-note">{e(d["foot"])}</p>' if d.get("foot") else ''}</div></section>')
    banner = f'<p class="fd-banner" role="note">{e(d["banner"])}</p>'
    body = banner + hero(d, P, quiz) + '<nav class="gd-jump fd-jump" aria-label="On this page">' + ''.join(f'<a href="#{a}">{e(b)}</a>' for a, b in jump) + '</nav>' + ''.join(out) + (QUIZ_JS if quiz else FILTER_JS.replace('%NAMES%', json.dumps([[p['label'], p['head']] for p in P]))) + SCRIPT_OPEN
    title = ('What is your hair telling you?' if quiz else d['title']) + ' · The Good Coil Library'
    path = 'test-program/fiber-quiz/' if quiz else 'fiber-draft/'
    html = B.shell(r, title, d['lede'], body, path, '')
    html = html.replace('<main id="main" class="wrap">', '<main id="main" class="gd">', 1).replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write(path + 'index.html', html)

FILTER_JS = """<script>(function(){var N=%NAMES%;var box=document.querySelectorAll('.fd-opt input'),res=document.getElementById('fd-result'),clr=document.getElementById('fd-clear');
function upd(){var c={},tips=[],n=0;box.forEach(function(b){if(b.checked){n++;b.parentNode.classList.add('on');tips.push(b.getAttribute('data-s'));b.getAttribute('data-p').split(',').forEach(function(k){c[k]=(c[k]||0)+1;});}else b.parentNode.classList.remove('on');});
clr.hidden=!n;if(!n){res.innerHTML='<p class="fd-note">Pick one or more to see where to look first.</p>';return;}
var ks=Object.keys(c).sort(function(a,b){return c[b]-c[a]||a-b;}),h='<h3>Look at these first</h3><ol class="fd-look">';
ks.slice(0,3).forEach(function(k){h+='<li><a href="#p'+k+'" data-open="p'+k+'"><b>'+N[k-1][0]+'</b> <span>'+N[k-1][1]+'</span></a></li>';});
h+='</ol>';if(ks.length>3)h+='<p class="fd-note">Also possible: '+ks.slice(3).map(function(k){return '<a href="#p'+k+'" data-open="p'+k+'">'+N[k-1][0]+'</a>';}).join(', ')+'.</p>';
if(n>1)h+='<p class="fd-note">Your picks overlap, which is common. Start with the first one or two and give a change six to eight weeks.</p>';
h+='<ul class="fd-tips">'+tips.slice(0,3).map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';res.innerHTML=h;}
box.forEach(function(b){b.addEventListener('change',upd);});clr.addEventListener('click',function(){box.forEach(function(b){b.checked=false;});upd();});})();</script>"""

QUIZ_JS = """<script>(function(){var box=document.querySelectorAll('.fd-opt input'),res=document.getElementById('fd-result'),wrap=document.getElementById('fq-secs'),clr=document.getElementById('fd-clear'),all=document.getElementById('fq-all');
var secs=[].slice.call(wrap.querySelectorAll('.fd-acc'));
function show(list){secs.forEach(function(s){s.hidden=true;s.open=false;s.style.order=99;});list.forEach(function(k,j){var s=document.getElementById('p'+k);s.hidden=false;s.style.order=j;s.open=j<2;});}
function upd(){var c={},n=0,tips=[];box.forEach(function(b){var on=b.checked;b.parentNode.classList.toggle('on',on);if(on){n++;tips.push(b.getAttribute('data-s'));b.getAttribute('data-p').split(',').forEach(function(k){c[k]=(c[k]||0)+1;});}});
clr.hidden=!n;all.hidden=!n;if(!n){secs.forEach(function(s){s.hidden=true;});res.innerHTML='<p class="fd-note">Pick one or more to see where to look first. These are clues, not a diagnosis.</p>';return;}
var ks=Object.keys(c).sort(function(a,b){return c[b]-c[a]||a-b;});show(ks.slice(0,3));
var h='<p><b>'+(ks.length>1?'Look at these first':'Look at this first')+'</b></p><ul class="fd-tips">'+tips.slice(0,3).map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
if(n>1)h+='<p class="fd-note">Your picks overlap, which is common. Start with the first one or two and give a change six to eight weeks.</p>';res.innerHTML=h;}
box.forEach(function(b){b.addEventListener('change',upd);});clr.addEventListener('click',function(){box.forEach(function(b){b.checked=false;});upd();});
all.addEventListener('click',function(){secs.forEach(function(s,i){s.hidden=false;s.style.order=i;});all.hidden=true;});
secs.forEach(function(s){s.hidden=true;});})();</script>"""

def build():
    page(False)
