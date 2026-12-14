"""Hidden preview of the shelf check at /test-program/shelf-check/ (noindex, unlinked, not in the sitemap).
Pick what you own, pick what your hair needs (or arrive from the fiber quiz with ?need=protein,ceramides), and see
what the shelf covers, what it does not, and where several products do the same job. Descriptions, not verdicts.
Tags come from the product sheet's `properties` column. Suggestions are Library products carrying the tag."""
import json, html as H
import build as B
import products as PR

e = lambda s: H.escape(str(s), quote=True)
NEEDS = [('protein', 'Protein'), ('ceramides', 'Ceramides'), ('bond repair', 'Bond repair'), ('humectant', 'Moisture binders (humectants)'),
         ('slip/detangler', 'Slip and detangling'), ('heat protectant', 'Heat protection'), ('uv filter', 'UV filter'),
         ('chelating', 'Chelating (hard water)'), ('clarifier', 'Clarifying')]

def build():
    path = 'test-program/shelf-check/'
    r = '../../'
    data = []
    for p in B.products:
        if PR.step_of(p) == 'tool': continue
        tags = [x.strip().lower() for x in (p.get('properties') or '').split(',') if x.strip()]
        url = (p.get('link') or '').strip()
        url = url if url.lower().startswith('https://') else ''
        host = url.split('/')[2].lower() if url else ''
        amazon = bool(url) and ('amazon.' in host or host in ('amzn.to', 'a.co') or host.startswith('link.amazon'))
        data.append({'id': p['id'], 'n': B.product_full_name(p), 's': p['_slug'], 't': tags, 'u': url, 'a': 1 if amazon else 0,
                     'b': (p.get('brand') or '').strip()})
    needs = ''.join(f'<label class="sc-chip"><input type="checkbox" name="need" value="{e(k)}"><span>{e(v)}</span></label>' for k, v in NEEDS)
    body = f'''<p class="fd-banner" role="note">Preview. Not linked anywhere yet. Tags come from the product sheet and describe a product, not a result.</p>
<section class="gd-hero sc-hero"><div class="gd-copy"><span class="eyebrow">Shelf check</span><h1>What does your shelf cover?</h1>
<p class="gd-tag"><em>See what you have, what you may be missing, and where products overlap.</em></p>
<p class="gd-intro">Pick what your hair may need, then add the products you own. We read their tags and show what each need has, in plain statements. No scores.</p></div></section>
<section class="gd-sec gd-paper"><div class="tp-in sc-in">
<h2>1. What may your hair need?</h2><p class="fd-fine">Coming from the fiber quiz? Your result picks these for you.</p>
<div class="sc-chips" id="sc-needs">{needs}</div>
<h2>2. What is on your shelf?</h2>
<label class="sc-find"><span class="pc-label">Search the Library's {len(data)} products</span><input type="search" id="sc-q" placeholder="Try a brand or a product name" autocomplete="off"></label>
<ul class="sc-list" id="sc-list"></ul>
<p class="sc-count" id="sc-count" aria-live="polite">Nothing added yet.</p>
<ul class="sc-mine" id="sc-mine"></ul>
</div></section>
<section class="gd-sec gd-mist" aria-live="polite"><div class="tp-in sc-in"><h2>3. What your shelf shows</h2><div id="sc-out"><p>Choose a need and add a product to see this fill in.</p></div>
<p class="fd-fine">These describe what a product lists or what its brand says it does. They are not a verdict on any product, and they do not replace a patch test or a conversation with a professional.</p></div></section>
<script>(function(){{var D={json.dumps(data, ensure_ascii=False)};var N={json.dumps(dict(NEEDS))};
var R="{r}",mine={{}},need={{}},q=document.getElementById('sc-q'),list=document.getElementById('sc-list'),mineEl=document.getElementById('sc-mine'),out=document.getElementById('sc-out'),cnt=document.getElementById('sc-count');
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function byId(id){{for(var i=0;i<D.length;i++)if(D[i].id===id)return D[i]}}
function shop(p){{if(!p.u)return '';var w=p.a?'Shop on Amazon':'Shop at '+(p.b||'the brand');return '<a class="shop-btn" href="'+esc(p.u)+'" target="_blank" rel="sponsored nofollow noopener">'+esc(w)+' &#8599;</a>'}}
function drawList(){{var t=q.value.trim().toLowerCase();var h='';var n=0;for(var i=0;i<D.length&&n<8;i++){{var p=D[i];if(mine[p.id])continue;if(t&&p.n.toLowerCase().indexOf(t)<0)continue;if(!t&&i>=8)break;h+='<li><button type="button" data-add="'+p.id+'">'+esc(p.n)+' <span aria-hidden="true">+</span><span class="sr"> add to shelf</span></button></li>';n++}}list.innerHTML=h||'<li class="sc-none">No match in the Library.</li>'}}
function drawMine(){{var ids=Object.keys(mine);mineEl.innerHTML=ids.map(function(id){{var p=byId(id);return '<li><a href="'+R+'products/'+p.s+'/">'+esc(p.n)+'</a><button type="button" data-rm="'+id+'" aria-label="Remove '+esc(p.n)+'">&times;</button></li>'}}).join('');cnt.textContent=ids.length?ids.length+(ids.length==1?' product':' products')+' on your shelf.':'Nothing added yet.'}}
function drawOut(){{var ns=Object.keys(need);if(!ns.length){{out.innerHTML='<p>Choose a need above.</p>';return}}var ids=Object.keys(mine);if(!ids.length){{out.innerHTML='<p>Add a product to see what it covers.</p>';return}}var h='';
ns.forEach(function(k){{var have=ids.map(byId).filter(function(p){{return p.t.indexOf(k)>-1}});h+='<article class="sc-card"><h3>'+esc(N[k])+'</h3>';
if(have.length){{h+='<p class="sc-fit sc-yes">'+(have.length==1?'1 product on your shelf is tagged ':have.length+' products on your shelf are tagged ')+esc(k)+'.</p><ul>'+have.map(function(p){{return '<li><a href="'+R+'products/'+p.s+'/">'+esc(p.n)+'</a></li>'}}).join('')+'</ul>';if(have.length>1)h+='<p class="sc-note">Several products here do the same job. That is a fact about the shelf, not a mistake.</p>'}}
else{{var sug=D.filter(function(p){{return p.t.indexOf(k)>-1&&p.u&&!mine[p.id]&&!/acacia/i.test(p.b)}}).slice(0,3);h+='<p class="sc-fit sc-no">Nothing on your shelf is tagged '+esc(k)+'.</p>';if(sug.length){{h+='<p class="pc-label">In the Library, tagged '+esc(k)+'</p><ul class="sc-sug">'+sug.map(function(p){{return '<li><a href="'+R+'products/'+p.s+'/">'+esc(p.n)+'</a>'+shop(p)+'</li>'}}).join('')+'</ul>'}}}}
h+='</article>'}});
h+='<p class="shop-note">Some shop links here are affiliate links: we may earn a small commission at no extra cost to you. <a href="'+R+'about/#affiliate">Disclosure</a></p>';out.innerHTML=h}}
function all(){{drawList();drawMine();drawOut()}}
list.addEventListener('click',function(ev){{var b=ev.target.closest('[data-add]');if(b){{mine[b.getAttribute('data-add')]=1;all()}}}});
mineEl.addEventListener('click',function(ev){{var b=ev.target.closest('[data-rm]');if(b){{delete mine[b.getAttribute('data-rm')];all()}}}});
q.addEventListener('input',drawList);
document.getElementById('sc-needs').addEventListener('change',function(ev){{var i=ev.target;if(i.checked)need[i.value]=1;else delete need[i.value];drawOut()}});
var m=/[?&]need=([^&]+)/.exec(location.search);if(m){{decodeURIComponent(m[1]).split(',').forEach(function(k){{var i=document.querySelector('#sc-needs input[value="'+k.trim().toLowerCase()+'"]');if(i){{i.checked=true;need[i.value]=1}}}})}}
all()}})();</script>'''
    html = B.shell(r, 'Shelf check · The Good Coil Library', 'Pick what your hair may need and the products you own, and see what your shelf covers.', body, path, '')
    html = html.replace('<main id="main" class="wrap">', '<main id="main" class="gd">', 1).replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write(path + 'index.html', html)
