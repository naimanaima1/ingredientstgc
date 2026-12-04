"""Hidden preview of the devotional plan at /test-program/natural-hair-devotional/ (noindex, unlinked). Copy: content/devotional.json (her wording)."""
import json, os, html as H
import build as B

def e(t): return H.escape(t, quote=True)

def build():
    d = json.load(open(os.path.join(B.ROOT, 'content', 'devotional.json'), encoding='utf-8'))
    path = 'test-program/natural-hair-devotional/'
    r = '../../'
    why = ''.join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in d['why'])
    walk = ''.join(f'<li><span class="dv-step">{e(a)}</span><p>{e(b)}</p></li>' for a, b in d['walk'])
    nxt = ''.join(f'<a href="{r}plans/{u}"><small>Another plan</small><b>{e(n)} →</b></a>' for n, u in d['next'])
    body = f'''<p class="fd-banner" role="note">{e(d['banner'])}</p>
<section class="gd-hero dv-hero"><div class="gd-copy"><span class="eyebrow">Devotional plan</span><h1>{e(d['title'])}</h1>
<p class="gd-tag"><em>{e(d['tag'])}</em></p><p class="gd-intro">{e(d['intro'])}</p>
<a class="gd-go" href="#why">Why it can serve you &darr;</a></div>
<div class="dv-art" aria-hidden="true"><span>Grace begins right where honesty starts.</span></div></section>
<section class="gd-sec gd-paper" id="why"><div class="tp-in"><h2>{e(d['why_h'])}</h2><ul class="dv-why">{why}</ul></div></section>
<section class="gd-sec gd-mist" id="walk"><div class="tp-in"><h2>{e(d['walk_h'])}</h2><ol class="dv-walk">{walk}</ol><p class="fd-fine">{e(d['walk_more'])}</p></div></section>
<section class="gd-sec gd-ink" id="join"><div class="tp-in"><h2>{e(d['cta_h'])}</h2><p>{e(d['cta_p'])}</p><div class="tp-next">{nxt}</div></div></section>'''
    html = B.shell(r, d['title'] + ' · The Good Coil Library', d['intro'][:150], body, path, '')
    html = html.replace('<main id="main" class="wrap">', '<main id="main" class="gd">', 1).replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write(path + 'index.html', html)
