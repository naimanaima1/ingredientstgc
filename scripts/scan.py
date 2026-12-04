"""The Label Scanner at /scan/: snap a label, see protein, ceramides, sulfates, parabens and 17 more.

A single page (src/scan.html). The sorting rules are copied in from scripts/decoder.py at build time,
so the scanner and the Label Decoder always sort every word the same way. Photos are read in the
browser with Tesseract.js; nothing is uploaded. On the live site the page also loads data/tips.json
to link each ingredient it finds to its Library page.
"""
import json, os, re
import build as B
import watchlist as W
import decoder as D


def engine():
    return {'fams': D.FAMILIES, 'cats': D.CATS, 'rules': D.RULES, 'quick': D.QUICK,
            'paraben': {k: v[1] for k, v in W.PARABEN_STATUS.items()}, 'phthBanned': W.PHTH_BANNED,
            'example': D.EXAMPLE}


def page():
    html = open(os.path.join(B.ROOT, 'src', 'scan.html'), encoding='utf-8').read()
    assert '/*ENGINE*/null' in html, 'src/scan.html lost its /*ENGINE*/null marker'
    return html.replace('/*ENGINE*/null', json.dumps(engine(), ensure_ascii=False, separators=(',', ':')))


def lib_json():
    """data/scan-lib.json: every name the Library knows an ingredient by -> its page, first line and tags
    (the tags give the scanner its heat-protectant check).

    The scanner loads it on the live site to link each word and say what it does. Rows are listed
    once and the names point at them, to keep the file small.
    """
    rows, idx, keys = [], {}, {}
    for k, i in B.keys.items():
        if id(i) not in idx:
            idx[id(i)] = len(rows)
            rows.append([i['_slug'], B.first_sentence(i.get('what_it_does') or ''), i.get('_tags') or []])
        keys[k] = idx[id(i)]
    B.write('data/scan-lib.json', json.dumps({'r': rows, 'k': keys}, ensure_ascii=False, separators=(',', ':')))


def build():
    D.check_rules()
    B.write('scan/index.html', page())
    lib_json()
    return 'scan/'


def _piece(html, name):
    a, b = f'<!--SC:{name}-->', f'<!--/SC:{name}-->'
    assert a in html and b in html, f'src/scan.html lost its {a} marker'
    return html.split(a, 1)[1].split(b, 1)[0]


def embed(extra_intro=''):
    """The scanner's hero and answer, ready to drop into another page (the homepage).

    It sits in a declarative shadow root, so the site's stylesheet and the scanner's never touch:
    both use names like .paste, .go and .btn. Light theme only, like the rest of the site.
    """
    html = page()
    base = re.sub(r'</?style>', '', _piece(html, 'BASE'))
    base = re.sub(r':root\[data-theme=(light|dark)\]\{[^}]*\}', '', base)
    base = base.replace(':root{', ':host{').replace('body{', ':host{display:block;')
    base += (':host{color-scheme:light}'
             '.bridge{margin-top:16px;font-size:15px;color:#e9edff}.bridge a{color:#fff;font-weight:800}')
    hero = _piece(html, 'HERO')
    hero = re.sub(r'<header class="top">.*?</header>\s*', '', hero, flags=re.S).replace('<main>', '')
    if extra_intro:
        anchor = '</ul>\n   </div>\n   <form class="paste" id="paste"'
        assert anchor in hero, 'scanner intro changed: update scan.embed()'
        hero = hero.replace(anchor, '</ul>\n   ' + extra_intro + '\n   </div>\n   <form class="paste" id="paste"', 1)
    shadow = f'<style>{base}</style>{hero}{_piece(html, "OUT")}{_piece(html, "TOAST")}'
    boot = ('<script>{const h=document.getElementById("sc-host");'
            'if(!h.shadowRoot){const t=h.querySelector("template");h.attachShadow({mode:"open"}).appendChild(t.content);t.remove();}'
            'window.SC_ROOT_NODE=h.shadowRoot;}</script>')
    return f'<div id="sc-host"><template shadowrootmode="open">{shadow}</template></div>\n{boot}{_piece(html, "JS")}'


def _base_css(html):
    base = re.sub(r'</?style>', '', _piece(html, 'BASE'))
    base = re.sub(r':root\[data-theme=(light|dark)\]\{[^}]*\}', '', base)
    return base.replace(':root{', ':host{').replace('body{', ':host{display:block;') + ':host{color-scheme:light}'


def embed_faq():
    """The scanner's "Good to know" answers as their own block, for below the homepage doors."""
    html = page()
    return (f'<div id="sc-faq"><template shadowrootmode="open"><style>{_base_css(html)}</style>{_piece(html, "FAQ")}</template></div>'
            '<script>{const h=document.getElementById("sc-faq");if(!h.shadowRoot){const t=h.querySelector("template");'
            'h.attachShadow({mode:"open"}).appendChild(t.content);t.remove();}}</script>')


def structured_data():
    """The WebApplication and FAQ structured data, for the page that hosts the scanner."""
    return _piece(page(), 'LD')
