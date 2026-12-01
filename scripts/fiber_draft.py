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


def strand_svg(P, uid, big=False):
    """A drawn hair strand with the six things marked on it. Zones light up (class "on") when a pick points to them."""
    L = [e(p['label']) for p in P]
    scales = ''.join(f'<path d="M{x} 112 C{x + 9} 126 {x + 9} 154 {x} 168"/>' for x in range(96, 500, 22))
    fibrils = ''.join(f'<path d="M{70 + dx} {118 + i * 9} L{140 + dx} {119 + i * 9}"/>' for i, dx in enumerate((4, 0, 6, 2, 8, 3)))
    def mark(n, x, y, lx, ly, anchor='middle'):
        lab = f'<text class="zl" x="{lx}" y="{ly}" text-anchor="{anchor}">{L[n - 1]}</text>' if big else ''
        return f'<g class="zm"><circle cx="{x}" cy="{y}" r="13"/><text x="{x}" y="{y + 5}" text-anchor="middle">{n}</text></g>{lab}'
    z = [
        # 1 water access: droplets beading on top of the strand
        ('<rect class="hl" x="120" y="74" width="92" height="34" rx="14"/>'
         '<path class="drop" d="M136 106 c-7 0 -9 -7 -6 -12 l6 -10 l6 10 c3 5 1 12 -6 12z"/>'
         '<path class="drop" d="M168 107 c-8 0 -10 -8 -7 -13 l7 -12 l7 12 c3 5 1 13 -7 13z"/>'
         '<path class="drop" d="M196 106 c-6 0 -8 -6 -5 -10 l5 -8 l5 8 c3 4 1 10 -5 10z"/>', mark(1, 166, 52, 166, 26)),
        # 2 oxidation: sun overhead, rays onto the strand
        ('<rect class="hl" x="268" y="24" width="96" height="80" rx="14"/>'
         '<circle class="sun" cx="316" cy="46" r="15"/>'
         '<path class="ray" d="M300 70 L288 100 M316 70 L316 102 M332 70 L344 100"/>', mark(2, 362, 34, 392, 30, 'start')),
        # 3 mineral buildup: specks along the underside
        ('<rect class="hl" x="206" y="172" width="88" height="26" rx="14"/>'
         + ''.join(f'<rect class="min" x="{x}" y="{y}" width="7" height="7" transform="rotate(45 {x + 3} {y + 3})"/>' for x, y in ((214, 175), (232, 179), (248, 174), (264, 180), (282, 176))),
         mark(3, 250, 218, 250, 250)),
        # 4 product buildup: a film over part of the strand
        ('<rect class="hl" x="378" y="96" width="98" height="90" rx="10"/>'
         '<rect class="film" x="384" y="102" width="86" height="76" rx="12"/>', mark(4, 427, 218, 427, 250)),
        # 5 strand strength: a cut-away of the inside at the root end
        ('<rect class="hl" x="40" y="96" width="112" height="88" rx="14"/>'
         f'<ellipse class="cut" cx="70" cy="140" rx="16" ry="30"/><g class="fib">{fibrils}</g>', mark(5, 70, 218, 70, 250)),
        # 6 wear and tear: the split, frayed end
        ('<rect class="hl" x="508" y="94" width="88" height="84" rx="14"/>'
         '<path class="frayed" d="M540 124 L588 106 M542 132 L592 128 M540 142 L586 154 M536 136 L574 118"/>', mark(6, 560, 218, 560, 250)),
    ]
    zones = ''.join(f'<a class="zone" data-z="{i + 1}" href="#p{i + 1}" data-open="p{i + 1}" aria-label="{i + 1}. {L[i]}: {e(P[i]["head"])}">{art}{m}</a>' for i, (art, m) in enumerate(z))
    h = 262 if big else 236
    return (f'<svg class="strand{" strand-big" if big else ""}" id="{uid}" viewBox="20 0 590 {h}" role="group" aria-label="A hair strand with the six things marked">'
            '<path class="body" d="M70 110 L505 113 C520 114 530 118 540 124 L540 146 C530 152 520 166 505 167 L70 170 Z"/>'
            f'<g class="scales">{scales}</g>{zones}</svg>')

def legend(P):
    return '<ol class="fd-legend">' + ''.join(f'<li data-z="{i + 1}"><a href="#p{i + 1}" data-open="p{i + 1}"><span>{i + 1}</span><b>{e(p["label"])}</b><small>{e(p["head"])}</small></a></li>' for i, p in enumerate(P)) + '</ol>'

SIX_TILES = lambda P: ''.join(f'<li><a href="#p{i + 1}" data-open="p{i + 1}"><small>{e(p["label"])}</small><b>{e(p["head"])}</b></a></li>' for i, p in enumerate(P))

def sections_html(r, P):
    out = ''
    for i, p in enumerate(P):
        ing = chips(r, p['ing']).replace('<span class="pc-label">Ingredients to recognize</span>', '') + ''.join(
            f'<p class="fd-fine"><a href="{r}properties/{sl}/">Browse {e(lb)} in the Ingredient Library →</a></p>' for sl, lb in p.get('prop', []))
        prod = tagged(r, p.get('tags', []))
        wash = ''.join(f'<li>{e(x)}</li>' for x in p.get('wash', []))
        plan = (f'<p class="fd-route"><span>Put it into a routine</span><a href="{r}{p["plan_url"]}">{e(p["plan"])} →</a></p>' if p.get('plan_url') else '')
        out += f'''<details class="fd-acc" id="p{i + 1}" data-n="{i + 1}"><summary><small>{i + 1} · {e(p['label'])}<em class="fd-match">Matches your picks</em></small><b>{e(p['head'])}</b></summary>
<div class="fd-acc-in"><h3>What this means</h3><p>{e(p.get('means') or p['q'])}</p>
<h3>What you might notice</h3><p>{e(p['see'])}</p>
<h3>What to do</h3>{f'<div class="fd-wash"><span class="pc-label">On your next wash</span><ol>{wash}</ol></div>' if wash else ''}
{('<table class="fd-t fd-kinds"><thead><tr><th>Kind of wear</th><th>What you notice</th><th>First fix</th></tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b_)}</td><td>{e(c)}</td></tr>' for a, b_, c in p['kinds']) + '</tbody></table>') if p.get('kinds') else ''}
<p class="fd-sub">Over the next few weeks</p><ul class="fd-steps">{''.join(f'<li>{e(x)}</li>' for x in p['steps'])}</ul>
{(f'<div class="fd-balance"><p class="fd-sub">{e(p["balance"]["title"])}</p><ol>' + ''.join(f'<li>{e(x)}</li>' for x in p['balance']['items']) + '</ol></div>') if p.get('balance') else ''}
<p class="fd-tip"><b>Good Coil tip.</b> {e(p['tip'])}</p>{plan}
{f'<details class="fd-more"><summary>Ingredients to recognize</summary>{ing}</details>' if ing.strip() else ''}
{f'<details class="fd-more"><summary>Products in the Library</summary>{prod}</details>' if prod else ''}
<p class="fd-fine fd-fw">In the framework: {e(p['n'])}. {e(p['q'])}</p></div></details>'''
    return out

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
<div class="fd-hero-art"><span class="pc-label">The six things, on one strand</span>{strand_svg(P, 'strand-hero', True)}{legend(P)}</div></section>'''

def page(quiz=False):
    d = json.load(open(os.path.join(B.ROOT, 'content', 'fiber-draft.json'), encoding='utf-8'))
    r = '../../' if quiz else '../'
    P = d['pillars']
    opts = ''.join(f'<label class="fd-opt"><input type="checkbox" value="{i}" data-p="{",".join(map(str, ns))}" data-s="{e(sn)}"><span>{e(t)}</span></label>' for i, (t, ns, sn) in enumerate(d['start']))
    panel = (f'<p class="fd-note">{e(d["start_note"])}</p><fieldset class="fd-picks"><legend class="sr">Tap everything you notice</legend>{opts}</fieldset>'
             '<button type="button" class="fd-clear" id="fd-clear" hidden>Start over</button>'
             '')
    panel = (f'<div class="fd-pickwrap"><div class="fd-pickcol">{panel}</div><div class="fd-rescol"><div class="fd-result">{strand_svg(P, "strand-live")}'
             '<div id="fd-result" aria-live="polite"><p class="fd-note">Pick one or more to see where to look first.</p></div></div></div></div>')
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
    body = banner + hero(d, P, quiz) + '<nav class="gd-jump fd-jump" aria-label="On this page">' + ''.join(f'<a href="#{a}">{e(b)}</a>' for a, b in jump) + '</nav>' + ''.join(out) + (QUIZ_JS if quiz else FILTER_JS.replace('%NAMES%', json.dumps([[p['label'], p['head'], p.get('wash', [])[:3], p.get('plan', ''), r + p.get('plan_url', '')] for p in P])).replace('%JARA%', B.utm('https://itsjara.com', 'fiber_draft', 'jara_beta', 'fiber_result'))) + SCRIPT_OPEN
    title = ('What is your hair telling you?' if quiz else d['title']) + ' · The Good Coil Library'
    path = 'test-program/fiber-quiz/' if quiz else 'fiber-draft/'
    html = B.shell(r, title, d['lede'], body, path, '')
    html = html.replace('<main id="main" class="wrap">', '<main id="main" class="gd">', 1).replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write(path + 'index.html', html)

FILTER_JS = """<script>(function(){var N=%NAMES%;var box=[].slice.call(document.querySelectorAll('.fd-opt input')),res=document.getElementById('fd-result'),clr=document.getElementById('fd-clear');
var zones=[].slice.call(document.querySelectorAll('.strand .zone, .fd-legend li')),secs=[].slice.call(document.querySelectorAll('.fd-acc'));
function esc(t){var d=document.createElement('div');d.textContent=t;return d.innerHTML;}
function upd(save){var c={},tips=[],n=0,picked=[],prim={};box.forEach(function(b){var on=b.checked;b.parentNode.classList.toggle('on',on);if(on){n++;picked.push(b.value);tips.push(b.getAttribute('data-s'));prim[b.getAttribute('data-p').split(',')[0]]=1;b.getAttribute('data-p').split(',').forEach(function(k){c[k]=(c[k]||0)+1;});}});
var ks=Object.keys(c).sort(function(a,b){return (c[b]+(prim[b]?.5:0))-(c[a]+(prim[a]?.5:0))||a-b;}),top=ks.filter(function(k,i){return i<3||prim[k];}).slice(0,4);
zones.forEach(function(z){var k=z.getAttribute('data-z');z.classList.toggle('on',top.indexOf(k)>-1);z.classList.toggle('dim',n>0&&top.indexOf(k)<0);});
secs.forEach(function(s){s.classList.toggle('match',top.indexOf(s.getAttribute('data-n'))>-1);});
document.querySelector('.fd-pickwrap').classList.toggle('picked',n>0);
clr.hidden=!n;
if(save!==false){try{var u=new URL(location.href);if(n)u.searchParams.set('picks',picked.join('-'));else u.searchParams.delete('picks');history.replaceState(null,'',u.pathname+u.search+u.hash);}catch(e){}}
if(!n){res.innerHTML='<p class="fd-note">Pick one or more to see where to look first. The strand lights up as you go.</p>';return;}
var h='<h3>Your first priorities</h3><ol class="fd-look">';
top.forEach(function(k){var m='';for(var i=0;i<n;i++)m+='<i'+(i<c[k]?' class="on"':'')+'></i>';
h+='<li><a href="#p'+k+'" data-open="p'+k+'"><span class="fd-num">'+k+'</span><span class="fd-lk"><b>'+esc(N[k-1][0])+'</b><span>'+esc(N[k-1][1])+'</span></span><span class="fd-meter" aria-label="'+c[k]+' of your '+n+' picks"><span>'+m+'</span><small>'+c[k]+' of '+n+'</small></span></a>'+(top.indexOf(k)<2&&N[k-1][2].length?'<div class="fd-try"><b>Try this on your next wash</b><ol>'+N[k-1][2].map(function(t){return '<li>'+esc(t)+'</li>';}).join('')+'</ol></div>':'')+'</li>';});
h+='</ol>';var rest=ks.filter(function(k){return top.indexOf(k)<0;});if(rest.length)h+='<p class="fd-note">Also possible: '+rest.map(function(k){return '<a href="#p'+k+'" data-open="p'+k+'">'+esc(N[k-1][0])+'</a>';}).join(', ')+'.</p>';
var P1=N[top[0]-1];h+='<div class="fd-next"><h3>Put it into a routine</h3><p>Start with the steps above on your next wash and keep them up. Check back in six to eight weeks. Split ends and damage you already have won\\'t reverse, so judge the new growth and how your hair handles day to day.</p><p class="fd-nextlinks"><a class="fd-plan" href="'+P1[4]+'">'+esc(P1[3])+' plan →</a><a class="fd-jara" href="%JARA%">Track your washes in JARA ↗</a></p></div>';
res.innerHTML=h;}
box.forEach(function(b){b.addEventListener('change',upd);});clr.addEventListener('click',function(){box.forEach(function(b){b.checked=false;});upd();});
try{var q=new URL(location.href).searchParams.get('picks');if(q){q.split('-').forEach(function(v){box.forEach(function(b){if(b.value===v)b.checked=true;});});}}catch(e){}
upd(false);})();</script>"""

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
