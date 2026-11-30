"""Guard: plans point at products by TGC id, so a renumbered catalog silently swaps products.
content/plan-products.lock.json records which product each id meant when the plan was checked.
The build compares it with the live catalog and prints a loud PLAN CHECK list on any mismatch.
After you have confirmed a plan's products on purpose:  python3 scripts/plan_lock.py --update
"""
import glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCK = os.path.join(ROOT, 'content', 'plan-products.lock.json')

def plan_ids():
    ids = set()
    for f in glob.glob(os.path.join(ROOT, 'content', 'guide-*.json')) + [os.path.join(ROOT, 'content', 'programs-full.json')]:
        if os.path.exists(f):
            ids |= set(re.findall(r'TGC-\d+', open(f, encoding='utf-8').read()))
    return sorted(ids)

def label(p):
    return f"{p['brand'].strip()} | {p['name'].strip()}"

def check(cat, update=False):
    by = {p['id']: p for p in cat}
    if update:
        lock = {i: label(by[i]) for i in plan_ids() if i in by}
        json.dump(lock, open(LOCK, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        return []
    lock = json.load(open(LOCK, encoding='utf-8')) if os.path.exists(LOCK) else {}
    bad = []
    for i in plan_ids():
        if i not in by:
            bad.append(f'{i}: not in the catalog (plan expects {lock.get(i, "?")})')
        elif i in lock and label(by[i]) != lock[i]:
            bad.append(f'{i}: plan expects "{lock[i]}" but the catalog now has "{label(by[i])}"')
        elif i not in lock:
            bad.append(f'{i}: new in a plan, not yet confirmed ({label(by[i])}); run scripts/plan_lock.py --update')
    if bad:
        print('\n' + '=' * 70 + '\nPLAN CHECK: product ids in the hair plans no longer match the catalog\n' + '\n'.join('  - ' + b for b in bad) + '\n' + '=' * 70 + '\n')
    return bad

if __name__ == '__main__':
    sys.path.insert(0, os.path.join(ROOT, 'scripts'))
    import build as B
    check(B.cat, update='--update' in sys.argv)
    print('lock updated' if '--update' in sys.argv else 'checked')
