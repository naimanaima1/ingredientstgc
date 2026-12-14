"""Hidden preview, v2 of the shelf check, at /test-program/shelf-check-2/ (noindex, unlinked, not in the sitemap).
A guided, step-by-step walk through the shelf: needs, then shampoo, conditioner, treatments, leave-ins, stylers, sealants and
serums, heat protectants, anything else. Ends with the same plain statements as v1: has / gap / several doing one job.
Descriptions, not verdicts. Tags come from the product sheet's `properties` column."""
import json, html as H
import build as B
import products as PR
from shelf_check import NEEDS

e = lambda s: H.escape(str(s), quote=True)

STEPS = [  # id, heading, question, help, filter
    ('cleanse', 'Shampoos', 'What shampoos do you have?', 'Clarifying, gentle, anything you wash with.'),
    ('condition', 'Conditioners and deep conditioners', 'What conditioners and deep conditioners do you use?', 'Rinse-out conditioners, masks, deep treatments you leave on for a while.'),
    ('treatment', 'Treatments', 'Do you use any treatments?', 'Protein or bond treatments, reconstructors, pre-poos.'),
    ('leave-in', 'Leave-ins', 'What leave-ins do you like?', 'Anything you put in after washing and do not rinse out.'),
    ('style', 'Stylers', 'What stylers do you use?', 'Gels, creams, custards, mousses, anything that holds a style.'),
    ('seal', 'Sealants and serums', 'Any sealants or serums?', 'Oils, butters, pomades, serums that finish or seal.'),
    ('heat', 'Heat protectants', 'Do you use a heat protectant?', 'Anything you use before a blow dryer or hot tool.'),
]

def build():
    path = 'test-program/shelf-check-2/'
    r = '../../'
    data = []
    for p in B.products:
        st = PR.step_of(p)
        if st == 'tool': continue
        tags = [x.strip().lower() for x in (p.get('properties') or '').split(',') if x.strip()]
        url = (p.get('link') or '').strip()
        url = url if url.lower().startswith('https://') else ''
        host = url.split('/')[2].lower() if url else ''
        amazon = bool(url) and ('amazon.' in host or host in ('amzn.to', 'a.co') or host.startswith('link.amazon'))
        data.append({'id': p['id'], 'n': B.product_full_name(p), 's': p['_slug'], 'st': st, 't': tags, 'u': url, 'a': 1 if amazon else 0, 'b': (p.get('brand') or '').strip()})
    steps = [{'id': i, 'h': h, 'q': q, 'help': hp} for i, h, q, hp in STEPS]
    needs = ''.join(f'<label class="sc-chip"><input type="checkbox" name="need" value="{e(k)}"><span>{e(v)}</span></label>' for k, v in NEEDS)
    body = f'''<p class="fd-banner" role="note">Preview. Not linked anywhere yet. Version 2 of the shelf check: one step at a time.</p>
<section class="gd-hero sc-hero"><div class="gd-copy"><span class="eyebrow">Shelf check</span><h1>Walk through your shelf.</h1>
<p class="gd-tag"><em>A few questions, one product type at a time.</em></p>
<p class="gd-intro">Tell us what your hair may need, then what you own, step by step. At the end you see what your shelf covers and where there is a gap. Plain statements, no scores.</p></div></section>
<section class="gd-sec gd-paper"><div class="tp-in sc-in sq">
<div class="sq-prog" id="sq-prog" aria-live="polite"></div>
<div id="sq-stage" tabindex="-1">
<div data-step="needs"><h2 id="sq-h-needs" tabindex="-1">What may your hair need?</h2><p class="fd-fine">Pick as many as you like. If you took the fiber quiz, your result is already picked.</p><div class="sc-chips" id="sc-needs">{needs}</div></div>
<div data-step="list"><h2 id="sq-h-list" tabindex="-1"></h2><p class="fd-fine" id="sq-help"></p>
<label class="sc-find"><span class="pc-label">Search this list</span><input type="search" id="sq-q" placeholder="Brand or product name" autocomplete="off"></label>
<fieldset class="sq-opts"><legend class="sr" id="sq-leg"></legend><ul id="sq-list"></ul></fieldset>
<p class="sc-count" id="sq-cnt"></p><p class="fd-fine">Can't find yours? We add products often. For now, skip it and keep going.</p></div>
<div data-step="more"><h2 id="sq-h-more" tabindex="-1">Anything else on your shelf?</h2><p class="fd-fine">Search the whole Library for anything we missed.</p>
<label class="sc-find"><span class="pc-label">Search the Library's {len(data)} products</span><input type="search" id="sq-q2" placeholder="Brand or product name" autocomplete="off"></label>
<ul class="sc-list" id="sq-all"></ul><ul class="sc-mine" id="sq-mine"></ul></div>
<div data-step="result"><h2 id="sq-h-result" tabindex="-1">What your shelf shows</h2><div id="sq-out"></div>
<p class="fd-fine">These describe what a product lists or what its brand says it does. They are not a verdict on any product, and they do not replace a patch test or a conversation with a professional.</p></div>
</div>
<div class="sq-nav"><button type="button" class="sq-btn sq-ghost" id="sq-back">Back</button><button type="button" class="sq-btn" id="sq-next">Next</button><button type="button" class="sq-link" id="sq-skip">Skip this step</button><button type="button" class="sq-link" id="sq-restart" hidden>Start over</button></div>
</div></section>
<script>(function(){{var D={json.dumps(data, ensure_ascii=False)};var N={json.dumps(dict(NEEDS))};var S={json.dumps(steps, ensure_ascii=False)};
var R="{r}",KEY='tgc-shelf-v2',mine={{}},need={{}},i=0,total=S.length+3;
try{{var sv=JSON.parse(localStorage.getItem(KEY)||'{{}}');mine=sv.m||{{}};need=sv.n||{{}}}}catch(e){{}}
function save(){{try{{localStorage.setItem(KEY,JSON.stringify({{m:mine,n:need}}))}}catch(e){{}}}}
function $(id){{return document.getElementById(id)}}
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function byId(id){{for(var k=0;k<D.length;k++)if(D[k].id===id)return D[k]}}
function shop(p){{if(!p.u)return '';return '<a class="shop-btn" href="'+esc(p.u)+'" target="_blank" rel="sponsored nofollow noopener">'+(p.a?'Shop on Amazon':'Shop at '+esc(p.b||'the brand'))+' &#8599;</a>'}}
function stepList(sid){{if(sid==='heat')return D.filter(function(p){{return p.t.indexOf('heat protectant')>-1}});return D.filter(function(p){{return p.st===sid}})}}
var m=/[?&]need=([^&]+)/.exec(location.search);if(m){{decodeURIComponent(m[1]).split(',').forEach(function(k){{need[k.trim().toLowerCase()]=1}})}}
Array.prototype.forEach.call(document.querySelectorAll('#sc-needs input'),function(c){{c.checked=!!need[c.value]}});
$('sc-needs').addEventListener('change',function(ev){{var c=ev.target;if(c.checked)need[c.value]=1;else delete need[c.value];save()}});
function drawList(){{var s=S[i-1],t=$('sq-q').value.trim().toLowerCase();var h='',n=0;stepList(s.id).forEach(function(p){{if(t&&p.n.toLowerCase().indexOf(t)<0)return;n++;h+='<li><label><input type="checkbox" data-p="'+p.id+'"'+(mine[p.id]?' checked':'')+'><span>'+esc(p.n)+'</span></label></li>'}});$('sq-list').innerHTML=h||'<li class="sc-none">No match in this list.</li>';cnt()}}
function cnt(){{var n=Object.keys(mine).length;$('sq-cnt').textContent=n?n+(n==1?' product':' products')+' on your shelf so far.':'Nothing picked yet.'}}
$('sq-list').addEventListener('change',function(ev){{var c=ev.target;if(!c.getAttribute('data-p'))return;if(c.checked)mine[c.getAttribute('data-p')]=1;else delete mine[c.getAttribute('data-p')];save();cnt()}});
$('sq-q').addEventListener('input',drawList);
function drawMore(){{var t=$('sq-q2').value.trim().toLowerCase(),h='',n=0;for(var k=0;k<D.length&&n<8;k++){{var p=D[k];if(mine[p.id])continue;if(!t&&k>=8)break;if(t&&p.n.toLowerCase().indexOf(t)<0)continue;h+='<li><button type="button" data-add="'+p.id+'">'+esc(p.n)+' <span aria-hidden="true">+</span><span class="sr"> add to shelf</span></button></li>';n++}}$('sq-all').innerHTML=h||'<li class="sc-none">No match in the Library.</li>';
$('sq-mine').innerHTML=Object.keys(mine).map(function(id){{var p=byId(id);return p?'<li>'+esc(p.n)+'<button type="button" data-rm="'+id+'" aria-label="Remove '+esc(p.n)+'">&times;</button></li>':''}}).join('')}}
$('sq-q2').addEventListener('input',drawMore);
$('sq-all').addEventListener('click',function(ev){{var b=ev.target.closest('[data-add]');if(b){{mine[b.getAttribute('data-add')]=1;save();drawMore()}}}});
$('sq-mine').addEventListener('click',function(ev){{var b=ev.target.closest('[data-rm]');if(b){{delete mine[b.getAttribute('data-rm')];save();drawMore()}}}});
function drawOut(){{var ns=Object.keys(need),ids=Object.keys(mine),h='';
h+='<h3 class="sq-sub">By step</h3><ul class="sq-steps">'+S.map(function(s){{var c=stepList(s.id).filter(function(p){{return mine[p.id]}}).length;return '<li><b>'+esc(s.h)+'</b> '+(c?c+(c==1?' product':' products'):'Nothing added')+'</li>'}}).join('')+'</ul>';
if(!ns.length){{h+='<p>You did not pick any needs, so there is nothing to compare. Go back to step 1 to choose some.</p>';$('sq-out').innerHTML=h;return}}
h+='<h3 class="sq-sub">By need</h3>';
ns.forEach(function(k){{var have=ids.map(byId).filter(function(p){{return p&&p.t.indexOf(k)>-1}});h+='<article class="sc-card"><h3>'+esc(N[k]||k)+'</h3>';
if(have.length){{h+='<p class="sc-fit sc-yes">'+(have.length==1?'1 product on your shelf is tagged ':have.length+' products on your shelf are tagged ')+esc(k)+'.</p><ul>'+have.map(function(p){{return '<li><a href="'+R+'products/'+p.s+'/">'+esc(p.n)+'</a></li>'}}).join('')+'</ul>';if(have.length>1)h+='<p class="sc-note">Several products here do the same job. That is a fact about the shelf, not a mistake.</p>'}}
else{{var sug=D.filter(function(p){{return p.t.indexOf(k)>-1&&p.u&&!mine[p.id]&&!/acacia/i.test(p.b)}}).slice(0,3);h+='<p class="sc-fit sc-no">Nothing on your shelf is tagged '+esc(k)+'.</p>';if(sug.length)h+='<p class="pc-label">In the Library, tagged '+esc(k)+'</p><ul class="sc-sug">'+sug.map(function(p){{return '<li><a href="'+R+'products/'+p.s+'/">'+esc(p.n)+'</a>'+shop(p)+'</li>'}}).join('')+'</ul>'}}
h+='</article>'}});
h+='<p class="shop-note">Some shop links here are affiliate links: we may earn a small commission at no extra cost to you. <a href="'+R+'about/#affiliate">Disclosure</a></p>';$('sq-out').innerHTML=h}}
function show(){{var secs=document.querySelectorAll('#sq-stage [data-step]');Array.prototype.forEach.call(secs,function(s){{s.hidden=true}});
var kind=i===0?'needs':i<=S.length?'list':i===S.length+1?'more':'result';document.querySelector('#sq-stage [data-step="'+kind+'"]').hidden=false;
var pr=$('sq-prog');pr.innerHTML='<span>'+(kind==='result'?'Done':'Step '+(i+1)+' of '+(total))+'</span><div class="sq-bar" aria-hidden="true"><i style="width:'+Math.round((i+1)/total*100)+'%"></i></div>';
$('sq-back').hidden=i===0;$('sq-next').textContent=kind==='result'?'':(i===S.length+1?'See my shelf':'Next');$('sq-next').hidden=kind==='result';$('sq-skip').hidden=!(kind==='list');$('sq-restart').hidden=kind!=='result';
var hd;if(kind==='list'){{var s=S[i-1];$('sq-h-list').textContent=s.q;$('sq-help').textContent=s.help;$('sq-leg').textContent=s.h;$('sq-q').value='';drawList();hd=$('sq-h-list')}}
else if(kind==='more'){{drawMore();hd=$('sq-h-more')}}else if(kind==='result'){{drawOut();hd=$('sq-h-result')}}else hd=$('sq-h-needs');
if(window.__sqMoved)hd.focus();window.__sqMoved=true}}
$('sq-next').addEventListener('click',function(){{if(i<total-1){{i++;show()}}}});
$('sq-skip').addEventListener('click',function(){{if(i<total-1){{i++;show()}}}});
$('sq-back').addEventListener('click',function(){{if(i>0){{i--;show()}}}});
$('sq-restart').addEventListener('click',function(){{mine={{}};need={{}};save();Array.prototype.forEach.call(document.querySelectorAll('#sc-needs input'),function(c){{c.checked=false}});i=0;show()}});
show()}})();</script>'''
    html = B.shell(r, 'Shelf check, step by step · The Good Coil Library', 'A guided walk through your shelf: what you have, what you may be missing.', body, path, '')
    html = html.replace('<main id="main" class="wrap">', '<main id="main" class="gd">', 1).replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write(path + 'index.html', html)
