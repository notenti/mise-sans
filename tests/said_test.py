"""python3 said_test.py <font.ttf>: amounts and waits that take more than one number or are written in words.
The pictures have to add up to what the words say. No picture is allowed where the font has none to draw, or where the network left the phrase plain: a missing
picture is a pity, a wrong one spoils dinner. So only wrong pictures fail; missing ones are counted."""
import re, sys
import shaping as R
R.init(sys.argv[1])
SHARE = {'1': 1, '18': 1 / 8, '14': 1 / 4, '13': 1 / 3, '12': 1 / 2, '23': 2 / 3, '34': 3 / 4, **{f'0{n}': n / 10 for n in (1, 2, 3, 4, 6, 7, 8, 9)}}
WHOLE = [('', 0), ('1', 1), ('2', 2), ('3', 3), ('5', 5), ('one', 1), ('two', 2), ('three', 3), ('six', 6)]
PART = [('a half', .5), ('one half', .5), ('one-half', .5), ('1/2', .5), ('½', .5), ('a quarter', .25), ('one quarter', .25), ('1/4', .25), ('three quarters', .75), ('three-quarters', .75), ('3/4', .75)]
THIRD = [('a third', 1 / 3), ('one-third', 1 / 3), ('1/3', 1 / 3), ('two thirds', 2 / 3), ('two-thirds', 2 / 3), ('2/3', 2 / 3)]
MEASURES = {'cup': 'cup', 'tablespoon': 'tbsp', 'teaspoon': 'tsp', 'tbsp': 'tbsp', 'tsp': 'tsp', 'pint': 'pint', 'quart': 'quart', 'gallon': 'gal', 'stick': 'stick'}
def hours(n):                                           # hours125 is an hour and a quarter
    return 12 if n in ('10', '11', '12') and n == '12' else int(n) if n in ('10', '11') else int(n[0]) + {'': 0, '25': .25, '5': .5, '75': .75}[n[1:]]
def drawn(pics):
    """-> (what is measured, how much), or None for a picture that cannot be added up"""
    kinds = {re.match('[a-z]+', p)[0] for p in pics}
    if kinds <= {'clock', 'hours'}: return 'hours', sum(int(p[5:]) / 60 if p[0] == 'c' else hours(p[5:]) for p in pics)
    if len(kinds) == 1 and (k := kinds.pop()) in MEASURES.values(): return k, sum(SHARE[p[len(k):]] for p in pics)
def cases():
    for unit, kind in MEASURES.items():
        for w, n in WHOLE:
            for p, v in PART + THIRD:
                for join in (' and ', ' & ', ' - ', *(['-', ' '] if '/' in p and w.isdigit() else [])) if n else ('',):
                    yield f'Add {{{w}{join}{p} {unit}{"s" if n else ""}}} of milk.', kind, n + v if n + v < 4 else 1          # past four, one stands for all
        for p, v in PART + THIRD: yield f'Add {{{p} of a {unit}}} of milk.', kind, v
    for w, n in WHOLE:
        for p, v in PART:
            for join in (' and ', ' & ', *(['-', ' '] if '/' in p and w.isdigit() else [])) if n else ('',): yield f'Cook for {{{w}{join}{p} hour{"s" if n else ""}}}, then stir.', 'hours', n + v
        for u in ('hour', 'hours', 'hr', 'hrs', *([' h', 'h'] if w.isdigit() else [])):
            for m in (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55):
                for join in (' ', ' and '):
                    for mm in ('minutes', 'min') if n else (): yield f'Cook for {{{w}{" " if u[0] == "h" and len(u) > 1 else ""}{u}{join}{m} {mm}}}, then stir.', 'hours', n + m / 60
    for t, v in (('an hour and a half', 1.5), ('an hour and a quarter', 1.25), ('an hour and 20 minutes', 4 / 3), ('two hours and a half', 2.5), ('1h30', 1.5), ('1h 30m', 1.5), ('1h30m', 1.5), ('2h15', 2.25), ('1:30 hours', 1.5), ('half an hour', .5), ('a half hour', .5),
                 ('a quarter of an hour', .25), ('three quarters of an hour', .75), ('three-quarters of an hour', .75), ('one hour and thirty minutes', 1.5), ('a few mins', .05), ('a couple of minutes', 1 / 30), ('two hours', 2), ('an hour', 1), ('1 hour', 1), ('2.5 minutes', 2 / 60), ('1.5 hours', 1.5), ('2.25 hours', 2.25)): yield f'Cook for {{{t}}}, then stir.', 'hours', v
    for m in range(1, 181): yield f'Cook for {{{m} minutes}}, then stir.', 'hours', m / 60
    for n in 'fifteen twenty thirty fifty sixty ninety'.split():
        for u, k in (('milliliters', 'beaker'), ('millilitres', 'beaker'), ('grams', 'scale')): yield f'Add {{{n} {u}}} of milk.', k, None
right = missing = 0; wrong = []
for line, kind, amount in cases():
    a, b = line.index('{'), line.index('}') - 1; t = line.replace('{', '').replace('}', ''); _, pics = R.look(t); names = [p for _, p in pics]
    if not names: missing += 1; continue
    if amount is None: ok = names == [kind]
    else: got = drawn(names); ok = got is not None and got[0] == kind and abs(got[1] - amount) <= (.13 if kind == 'hours' and amount > 1 else .051 if kind == 'hours' else .01)
    if ok and all(a <= i < b for i, _ in pics): right += 1
    else: wrong.append(f'    {t[a:b]}: {" ".join(names)}')
print(f'right {right}, no picture {missing}, WRONG {len(wrong)}'); print("\n".join(wrong[:: max(1, len(wrong) // 40)])); sys.exit(bool(wrong))
