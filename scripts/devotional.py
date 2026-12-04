"""Hidden preview of the devotional at /test-program/natural-hair-devotional/ (noindex, unlinked). Copy: content/devotional.json (from her journal PDF v4)."""
import json, os, html as H
import build as B

def e(t): return H.escape(t, quote=True)

def build():
    d = json.load(open(os.path.join(B.ROOT, 'content', 'devotional.json'), encoding='utf-8'))
    path = 'test-program/natural-hair-devotional/'
    r = '../../'
    why = ''.join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in d['why'])
    steps = ''.join(f'<li><span class="dv-n">{i+1:02d}</span><div><h3>{e(a)}</h3><p>{e(b)}</p></div></li>' for i, (a, b) in enumerate(d['steps']))
    parts = ''
    for p in d['parts']:
        rows = ''.join(f'<li><span class="dv-day">{n}</span><div><h3>{e(t)}</h3><p class="dv-who"><span>Who God is</span> {e(w)}</p><p>{e(s)}</p><p class="dv-ref">{e(ref)}</p></div></li>' for n, t, w, s, ref in p['days'])
        parts += f'<div class="dv-part"><span class="eyebrow">{e(p["name"])}</span><h3 class="dv-pt">{e(p["title"])}</h3><ol class="dv-days">{rows}</ol></div>'
    nxt = ''.join(f'<a href="{r}plans/{u}"><small>Another plan</small><b>{e(n)} →</b></a>' for n, u in d['next'])
    t = d['title']
    h1 = e(t).replace('God-given', '<em class="dv-blue">God-given</em>')
    body = f'''<p class="fd-banner" role="note">{e(d['banner'])}</p>
<section class="gd-hero dv-hero"><div class="gd-copy"><span class="eyebrow">{e(d['eyebrow'])}</span><h1>{h1}</h1>
<p class="gd-tag"><em>{e(d['tag'])}</em></p><p class="gd-intro">{e(d['intro'])}</p>
<a class="gd-go" href="#days">See the eleven days &darr;</a></div>
<figure class="dv-art"><img src="{r}assets/img/devotional-cover.jpg" alt="A woman with natural hair misting it from a spray bottle, both hands raised" width="640" height="900"><figcaption><q>{e(d['verse'])}</q><small>{e(d['verse_ref'])}</small></figcaption></figure></section>
<nav class="gd-jump" aria-label="On this page"><a href="#why">Why it can serve you</a><a href="#rhythm">The rhythm</a><a href="#days">The eleven days</a><a href="#join">Get the journal</a></nav>
<section class="gd-sec gd-paper" id="why"><div class="tp-in"><h2>{e(d['for_h'])}</h2><p class="gd-lead">{e(d['for_lead'])}</p><ul class="dv-why">{why}</ul></div></section>
<section class="gd-sec gd-mist" id="rhythm"><div class="tp-in"><h2>{e(d['rhythm_h'])}</h2><p class="gd-lead">{e(d['rhythm_lead'])}</p><ol class="dv-steps">{steps}</ol><p class="dv-pace">{e(d['pace'])}</p></div></section>
<section class="gd-sec gd-paper" id="days"><div class="tp-in"><h2>{e(d['days_h'])}</h2>{parts}<p class="fd-fine">{e(d['after'])} {e(d['scripture_note'])}</p></div></section>
<section class="gd-sec gd-ink" id="join"><div class="tp-in"><h2>{e(d['cta_h'])}</h2><p>{e(d['cta_p'])}</p><a class="gd-go" href="{e(d['pdf'])}" download rel="noopener">{e(d['pdf_label'])}</a><div class="tp-next" style="margin-top:40px">{nxt}</div></div></section>'''
    html = B.shell(r, 'Wear your God-given hair · The Good Coil Library', d['intro'], body, path, '')
    html = html.replace('<main id="main" class="wrap">', '<main id="main" class="gd">', 1).replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
    B.write(path + 'index.html', html)
