"""Hidden previews of the hair plans rebuilt to the page standard, at /test-program/<plan>/ (noindex, unlinked).
The live plans in content/guide-*.json are NOT changed: each preview loads the live json, applies the standard
(see the 'Good Coil hair plans: page standard' doc) and writes to the test-program path.
"""
import copy, json, os
import build as B
import guide as G

def load(slug_file):
    return json.load(open(os.path.join(B.ROOT, 'content', slug_file), encoding='utf-8'))

def winter():
    d = copy.deepcopy(load('guide-winter.json'))
    d.update(std=True, _out='test-program/winter-arc-lock-in/', email_first=False,
             go='Read the five habits', track_jump='Free guide', tagline='Five habits for keeping your length through dry air, hats and hot showers.')
    steps = d['routine']['washes'][0]['steps']
    # Habit 03, rewritten from the model in the doc (Habit 3 of 5, nothing swipes)
    h3 = steps[2]
    h3[0] = 'Seal your ends against friction'
    h3[1] = ("Winter's biggest enemy is friction. On wash day, condition for slip and softness. Then seal the last few inches "
             "so your ends stop catching on each other all week. When the ends feel rough midweek, reseal.")
    x = h3[2]
    x['dek'] = 'Hats, scarves and collars rub all winter. Slip and a seal stop the snapping.'
    x['quote'] = None
    blocks = [b for b in x['blocks'] if b['type'] != 'vs']
    for b in blocks:
        if b['type'] == 'cards':
            b['title'] = 'Pick one way to seal'; b['grid'] = True
    x['blocks'] = blocks
    x['deeper']['title'] = 'More on strand lipids'
    x['lockin'] = 'Slip first, then a seal.'
    for st in steps:
        st[2].pop('quote', None)
    return d

def build():
    for mk in (winter,):
        G.page(mk())
