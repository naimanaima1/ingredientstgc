"""The Label Scanner at /scan/: snap a label, see protein, ceramides, sulfates, parabens and 17 more.

A single page (src/scan.html). The sorting rules are copied in from scripts/decoder.py at build time,
so the scanner and the Label Decoder always sort every word the same way. Photos are read in the
browser with Tesseract.js; nothing is uploaded. On the live site the page also loads data/tips.json
to link each ingredient it finds to its Library page.
"""
import json, os
import build as B
import watchlist as W
import decoder as D


def engine():
    return {'fams': D.FAMILIES, 'cats': D.CATS, 'rules': D.RULES, 'quick': D.QUICK,
            'paraben': {k: v[1] for k, v in W.PARABEN_STATUS.items()}, 'phthBanned': W.PHTH_BANNED,
            'example': D.EXAMPLE}


def build():
    D.check_rules()
    page = open(os.path.join(B.ROOT, 'src', 'scan.html'), encoding='utf-8').read()
    assert '/*ENGINE*/null' in page, 'src/scan.html lost its /*ENGINE*/null marker'
    B.write('scan/index.html', page.replace('/*ENGINE*/null', json.dumps(engine(), ensure_ascii=False, separators=(',', ':'))))
    return 'scan/'
