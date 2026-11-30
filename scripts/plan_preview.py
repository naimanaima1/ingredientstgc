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

def moisture():
    d = copy.deepcopy(load('guide-moisture.json'))
    d.update(std=True, _out='test-program/moisture-and-protein/', track_jump='Track it', jump_skip=['stock', 'label'],
             tagline='An eight-week wash-day plan for hair that feels dry, rough or keeps snapping.',
             preview_note='PREVIEW of the page standard. The Lock-in lines on each week and the recap list are DRAFT wording for review. The live page is unchanged.')
    locks = ['Plain conditioning first. That is your baseline.', 'One lipid product. Notice what changes.', 'Protein only if your hair asks for it.',
             'Compare photos. Treat what you see as clues.', 'Bond support only if your history calls for it.', 'Same lipid product. Check how many layers you use.',
             'Protein again only if week 3 went well.', 'Keep what worked. Let go of the rest.']
    for it, l in zip(d['timeline']['items'], locks):
        it['lockin'] = l
    d['end'] = dict(d['end'], title='Your lock-in',
        notes=['Compare your week 8 notes and photos with your baseline, then keep what worked.', 'See a dermatologist if your scalp is sore or itchy, or you see patchy hair loss. That is worth a dermatologist\'s time, not another product.'],
        list=['Keep the gentle cleanser, conditioner, deep conditioner and leave-in.', 'Keep lipid support at an interval you will really stick to.',
              'Keep protein and bond treatments only if your hair clearly answered them.', 'Compare your week 8 photos with your baseline.', 'Change one thing at a time from here.'])
    d['end']['next'] = [[n.replace('Edge Growth Plan', 'Edge growth plan'), w, u] for n, w, u in d['end']['next']]
    return d

def build():
    for mk in (winter, moisture):
        G.page(mk())
