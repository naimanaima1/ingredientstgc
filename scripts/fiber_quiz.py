"""Hidden quiz version of the fiber guide at /test-program/fiber-quiz/ (noindex, unlinked).
Reader taps what they notice and sees only the matching one to three sections, open. 'See all six' shows the rest.
Same content as /fiber-draft/ (content/fiber-draft.json); without scripts all six sections show."""
import json, os, html as H
import build as B
import fiber_draft as F
e = lambda s: H.escape(str(s))

def build():
    d = json.load(open(os.path.join(B.ROOT, 'content', 'fiber-draft.json'), encoding='utf-8'))
    r = '../../'
    P = d['pillars']
    opts = ''.join(f'<label class="fd-opt"><input type="checkbox" value="{i}" data-p="{",".join(map(str, ns))}" data-s="{e(sn)}"><span>{e(t)}</span></label>' for i, (t, ns, sn) in enumerate(d['start']))
    secs = ''.join(f'''<details class="fd-acc" id="p{i + 1}" data-n="{i + 1}"><summary><small>{e(p['label'])}</small><b>{e(p['head'])}</b></summary>
<div class="fd-acc-in"><p class="fd-q">{e(p['n'])}: {e(p['q'])}</p>
<h3>What you might notice</h3><p>{e(p['see'])}</p>
<h3>What helps</h3><ul class="fd-steps">{''.join(f'<li>{e(s)}</li>' for s in p['steps'])}</ul>
{F.chips(r, p['ing'])}{F.tagged(r, p.get('tags', []))}{''.join(f'<p class="fd-fine"><a href="{r}properties/{sl}/">Browse {e(lb)} in the Ingredient Library →</a></p>' for sl, lb in p.get('prop', []))}<p class="fd-tip"><b>Good Coil tip.</b> {e(p['tip'])}</p></div></details>''' for i, p in enumerate(P))
    plans = ''.join(f'<li><a href="{r}{u}"><b>{e(n)} →</b><span>{e(t)}</span></a></li>' for n, u, t in d['plans'])
    body = f'''<div class="fd fq"><p class="fd-banner" role="note">DRAFT quiz version, not published. Section names are not yet confirmed with Acacia Hair.</p>
<span class="eyebrow">Quiz · hair science</span><h1>What is your hair telling you?</h1>
<p class="gd-lead">Tap everything you notice. We will show only the parts of the guide that match.</p>
<fieldset class="fd-picks"><legend class="sr">Tap everything you notice</legend>{opts}</fieldset>
<button type="button" class="fd-clear" id="fq-clear" hidden>Start over</button>
<div class="fd-result" id="fd-result" aria-live="polite"><p class="fd-note">Pick one or more to see where to look first. These are clues, not a diagnosis.</p></div>
<div id="fq-secs" class="fq-secs">{secs}</div>
<p><button type="button" class="fd-all" id="fq-all" hidden>See all six</button> <a class="fd-fine" href="{r}fiber-draft/">Read the full article instead →</a></p>
<h2 class="fd-h">Where to go next</h2><ul class="fd-plans">{plans}</ul>
<p class="fd-note">{e(d['foot'])}</p></div>
<script>(function(){{var box=document.querySelectorAll('.fd-opt input'),res=document.getElementById('fd-result'),wrap=document.getElementById('fq-secs'),clr=document.getElementById('fq-clear'),all=document.getElementById('fq-all');
var secs=[].slice.call(wrap.querySelectorAll('.fd-acc'));document.documentElement.classList.add('fq-js');
function show(list,openFirst){{secs.forEach(function(s){{s.hidden=true;s.open=false;s.style.order=99;}});list.forEach(function(k,j){{var s=document.getElementById('p'+k);s.hidden=false;s.style.order=j;s.open=j<2;}});}}
function upd(){{var c={{}},n=0,tips=[];box.forEach(function(b){{var on=b.checked;b.parentNode.classList.toggle('on',on);if(on){{n++;tips.push(b.getAttribute('data-s'));b.getAttribute('data-p').split(',').forEach(function(k){{c[k]=(c[k]||0)+1;}});}}}});
clr.hidden=!n;all.hidden=!n;if(!n){{secs.forEach(function(s){{s.hidden=true;}});res.innerHTML='<p class="fd-note">Pick one or more to see where to look first. These are clues, not a diagnosis.</p>';return;}}
var ks=Object.keys(c).sort(function(a,b){{return c[b]-c[a]||a-b;}});show(ks.slice(0,3));
var h='<p><b>'+(ks.length>1?'Look at these first':'Look at this first')+'</b></p><ul class="fd-tips">'+tips.slice(0,3).map(function(t){{return '<li>'+t+'</li>';}}).join('')+'</ul>';
if(n>1)h+='<p class="fd-note">Your picks overlap, which is common. Start with the first one or two and give a change six to eight weeks.</p>';res.innerHTML=h;}}
box.forEach(function(b){{b.addEventListener('change',upd);}});clr.addEventListener('click',function(){{box.forEach(function(b){{b.checked=false;}});upd();}});
all.addEventListener('click',function(){{secs.forEach(function(s,i){{s.hidden=false;s.style.order=i;}});all.hidden=true;}});
secs.forEach(function(s){{s.hidden=true;}});}})();</script>'''
    page = B.shell(r, 'What is your hair telling you? · The Good Coil Library', d['lede'], body, 'test-program/fiber-quiz/', '')
    page = page.replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write('test-program/fiber-quiz/index.html', page)
