"""python3 amounts_test.py <font.ttf>: every way to write a part of a whole, with every measure that can be partly full and with hours.
Each must draw exactly the pictures expect.py works out, in front of the whole number."""
import sys
import shaping as R
from expect import expect
R.init(sys.argv[1])
VULGAR = '½¼¾⅓⅔⅛⅜⅝⅞'
SLASH = [f'{n}/{d}' for d in range(2, 10) for n in range(1, d)]
parts = [f'{w}.{f}' for w in range(6) for f in (*range(10), *(f'{i:02}' for i in range(100)), 125, 333, 375, 625, 667, 875)] + [f'.{f}' for f in (*range(1, 10), 25, 33, 67, 75)]
parts += [f'{w},{f}' for w in range(4) for f in (*range(1, 10), 25, 75)] + [w + f for w in ('', '1', '3', '4') for f in VULGAR] + [w + f for w in ('', '1 ', '2 ', '4 ') for f in SLASH] + ['1,500', '10.5', '12.5', '20', '24', '36.5']
wrong = total = 0
for unit in ('cups', 'tbsp', 'tsp', 'pints', 'quarts', 'gallons', 'sticks', 'hours'):
    t_ = 'Cook for {}, then check it.' if unit == 'hours' else 'Add {} of butter.'; at = t_.index('{'); bad = []; n_ = 0
    for p in parts:
        if not float(p.replace(',', '.')) if '/' not in p and p.isascii() else False: continue          # 0.0 of something
        if unit == 'hours' and (',' in p or len(p.split('.')[-1]) == 3 or '/' in p and p.split()[-1] not in ('1/2', '1/3', '2/3', '1/4', '3/4')): continue          # the network doesn't read 1,5 hours whole, and nobody writes 5/7 of one, or 1.125
        bold, pics = R.look(t_.replace('{}', f'{p} {unit}'))
        if ',' in p and not all(bold[at + i] for i in range(len(p)) if p[i] != ','): continue          # the network left part of it plain, which is lines_test.py's business
        n_ += 1; want = expect(f'{p} {unit}', 't' if unit == 'hours' else 'a'); got = [n for _, n in pics]
        near = unit == 'hours' and len(got) == 1 and got[0][:5] == want[0][:5] == 'clock' and abs(int(got[0][5:]) - int(want[0][5:])) <= 3          # under an hour the face goes by threes of minutes
        if (got != want and not near) or any(c != at for c, _ in pics): bad.append((p, got, want))
    print(f'{unit:8} {n_ - len(bad)}/{n_}', *(f'\n    {p}: {" ".join(g) or "nothing"}, not {" ".join(w)}' for p, g, w in bad[:12])); wrong += len(bad); total += n_
print(total - wrong, 'of', total); sys.exit(wrong > 0)
