"""python3 mislead_test.py <font.ttf>: does a picture ever contradict the words? Only a wrong picture fails; one that is left out is counted, no more.
These sentences are for the finished font: never train on them, and never use them to choose between networks. Use heat_test.py and lines.json for that."""
import sys
import shaping as R
R.init(sys.argv[1])
LEVELS = ['low', 'medium-low', 'medium', 'medium-high', 'high']
STOVE = '''Nudge the flame down to {} once the shallots start to color.
Melt the butter in a small saucepan over {}.
Slide the skillet back onto {} heat and swirl in the stock.
Return the pot to {} heat; whisk constantly until glossy.
Beat the yolks in a bowl. Meanwhile, warm the milk over {} heat.
Whip the cream and set aside. Turn the burner to {} and add the berries.
Keep the burner on {} and shake the pan now and then.
Get a cast-iron pan very hot over {}, then lay in the chops.
With the heat still on {}, mix in the cheese a handful at a time.
Bring the heat down to {}, then beat in the cold butter.
Fry the eggs over {} until the edges are lacy.
the pan sits over {} heat while you whisk
Sweat the leeks over {}, stirring so they stay pale.
Off the boil, lower the heat to {} and put the lid on.'''.split('\n')
MACHINE = '''Fit the paddle attachment and cream the butter and sugar on {}.
Whisk the egg whites on {} speed to soft peaks.
Run the food processor on {} until the nuts are fine.
Drop the mixer down to {} and spoon in the flour.
Let the stand mixer knead on {} for 8 minutes.
Puree the soup in a blender on {}.
Take the syrup off the heat. With the mixer running on {}, pour it in.
Cook in the pressure cooker on {} pressure for 20 minutes.
Bump the speed up to {} for the last minute.
Beat with a hand mixer on {}, scraping the bowl.'''.split('\n')
EITHER = '''to {}, stirring now and then
{} and cook until the
Switch to {} for the last 5 minutes.
then back up to {} for a minute
Go down to {} and add the rest.
on {} until thick, about 4 minutes'''.split('\n')
# a phrase, and the only pictures that may stand in front of any of it
FIXED = [('Boil for one and a half minutes.', {'clock1', 'clock2'}), ('Chill for 1 hour 20 minutes.', {'hours125'}), ('Proof 2 hours and 30 minutes.', {'hours25'}),
    ('Pour in 2 and a quarter cups of stock.', {'cup1', 'cup14'}), ('Use 1-1/3 cups sugar.', {'cup1', 'cup13'}), ('Add two thirds of a cup of oats.', {'cup23'}), ('Measure out three quarters of a teaspoon.', {'tsp34'}),
    ('Serves 4 to 6 people.', set()), ('A medium-sized bowl, with high sides.', set()), ('Use low-sodium broth and high-quality oil.', set()), ('Pile the fries high on a plate.', set()), ('Eggs sit low in the water when fresh.', set()),
    ('Pick a medium onion and a low, wide pan.', set()), ('Add 5 or 6 leaves, one at a time.', set()), ('It costs 3 dollars in 2 shops.', set()), ('Open the oven door on day trips only.', set())]
right = none = 0; wrong = []
for kind, lines in (('flame', STOVE), ('dial', MACHINE), ('', EITHER)):
    for line in lines:
        for n, level in enumerate(LEVELS, 1):
            t = line.replace('{}', level); at = line.index('{'); got = [g for i, g in R.look(t)[1] if at <= i < at + len(level)]
            if not got: none += bool(kind); right += not kind
            elif kind and got == [f'{kind}{n}']: right += 1
            else: wrong.append((t, got))
for t, may in FIXED:
    got = [g for _, g in R.look(t)[1]]; bad = [g for g in got if g not in may]
    if bad: wrong.append((t, got))
    elif may and not got: none += 1
    else: right += 1
print(f'right {right}, no picture {none}, WRONG {len(wrong)}')
if '-v' in sys.argv: print('\n'.join(f'    {t}: {" ".join(g)}' for t, g in wrong))
sys.exit(bool(wrong))
