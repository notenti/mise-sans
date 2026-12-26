"""python3 heat_test.py <font.ttf>: the same level is a flame on a stove and a dial on a machine, whatever the sentence says next.
"Reduce heat to medium-low" used to draw the dial of a mixer. These sentences are not in the practice lines."""
import sys
import shaping as R
R.init(sys.argv[1])
LEVELS = ['low', 'medium-low', 'medium', 'medium-high', 'high']
STOVE = '''bubble, about 2 minutes, then reduce heat to {}. With the
Reduce heat to {} and simmer until thick.
Reduce the heat to {} and stir in the cream.
Lower the heat to {}, add the garlic and cook for 1 minute.
Turn the heat down to {} and let it bubble away.
Turn the heat up to {} and brown the mushrooms.
Increase the heat to {}. Whisk in the stock.
Raise heat to {} and boil off the wine.
Once the onions are soft, bring the heat back up to {}.
Turn the burner down to {}, then cover the pot.
Drop the flame to {} so the milk does not scorch.
Set the heat to {} and wait for the pan to warm.
Place the wok over {} heat.
Heat the oil in the wok over {}.
Sear the steaks over {}, turning once.
Cook over {} heat, stirring frequently.'''.split('\n')
MACHINE = '''Beat the eggs on {} speed for 3 minutes.
With the mixer on {}, add the sugar.
Turn the mixer to {} and beat until fluffy.
Increase the mixer speed to {} and whip the cream.
Reduce the speed to {} and add the flour.'''.split('\n')
right = total = 0
for name, lines, pic in (('stove', STOVE, 'flame'), ('machine', MACHINE, 'dial')):
    good = 0; wrong = []
    for line in lines:
        for n, level in enumerate(LEVELS, 1):
            at = line.index('{'); t = line.replace('{}', level); bold, pics = R.look(t)
            got = [g for i, g in pics if at <= i < at + len(level)]
            ok = got == [f'{pic}{n}'] and all(bold[i] for i in range(at, at + len(level)) if t[i].isalpha())
            good += ok; total += 1
            if not ok: wrong.append(f'    {t}: {" ".join(got) or "nothing"}')
    right += good; print(name, good, 'of', len(lines) * len(LEVELS)); print('\n'.join(wrong[:12]), end='\n' if wrong else '')
print(right, 'of', total); sys.exit(right < total)
