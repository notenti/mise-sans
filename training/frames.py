"""Practice steps for the words the network finds hardest, written as frames with blanks. Tags follow the 2026-12-23 guide
(a amount, t time, h heat, s size, c cue). They teach by example: "a medium bowl" next to "medium heat", "zest one lemon" next to
"for 4 servings". Nothing here ends up in the font as a rule."""
import random, re
_mn='min,mins,minutes,m, min, mins, minutes, m,min,min'.split(',');_hr='h,hr,hrs,hours, h, hr, hrs, hours,h'.split(',');_sc='s,sec,secs,seconds, s, sec, secs, seconds'.split(',')
_r=random.Random(3);TIMES=[]
for _ in range(900):                                    # every way people write a duration
    k=_r.random();n=str(_r.choice([1,2,3,4,5,6,7,8,9,10,12,15,18,20,25,30,35,40,45,50,60,75,90]));h=str(_r.choice([1,2,3,4,5,6,8,10,12,18,24]));q=str(int(n)+_r.choice([1,2,5]));j=_r.choice(['-',' to ','-'])
    w=_r.choice('one,two,three,four,five,six,eight,ten,twelve,fifteen,twenty,thirty,forty,forty-five,ninety'.split(','))
    TIMES.append(n+_r.choice(_mn) if k<.3 else h+_r.choice(_hr) if k<.5 else _r.choice(['10','15','20','30','45','60','90'])+_r.choice(_sc) if k<.6 else n+j+q+_r.choice(_mn) if k<.7 else h+j+str(int(h)+1)+_r.choice(_hr) if k<.75
        else h+_r.choice(['h',' h','hr',' hr',' hour',' hours'])+_r.choice([' ','',' and '] if 0 else [' ',' and ',' '])+_r.choice(['15','20','30','45'])+_r.choice(_mn) if k<.8 else h+'h'+_r.choice(['15','30','45']) if k<.82 else w+_r.choice([' min',' mins',' minutes',' hours',' seconds']) if k<.87
        else h+_r.choice(['d',' d',' days',' day',' weeks',' wks',' wk',' months',' nights']) if k<.93 else _r.choice(['1.5','2.5','0.5','1 1/2','2 1/2','1/2','½','1½'])+_r.choice([' hours',' hrs',' hr','h',' h']) if k<.97 else _r.choice(['a few mins','a couple of mins','a few secs','a couple of hours','half an hour','an hour and a half','a quarter of an hour','a minute or two','an hour','a full day']))
NOUNS='dollars,bucks,cents,euros,pounds sterling,people,guests,friends,visitors,neighbors,kids,adults,eaters,diners,families,calories,stars,percent,chairs,tables,burners,racks,timers,helpers,years,recipes,photos,pages,stores,cars,houses,winners,sisters,brothers,daughters,sons,teachers,players,floors,doors,drawers,towels,plates,forks,glasses,napkins,trays,ovens,cookers,mixers,dishes,layers of foil,shelves,batches,tries,trips,members,customers,readers,letters,numbers,members,mothers,workers,coolers,toasters,steamers,strainers,orders,corners,partners,cookers,rulers,rubber bands,matches,candles'.split(',')
B = dict(
 VES='bowl,mixing bowl,saucepan,pot,skillet,nonstick skillet,pan,frying pan,baking dish,sheet pan,Dutch oven,stockpot,plate,microwave-safe bowl,heatproof bowl,zip-top bag,platter,cutting board,cast-iron skillet,jar',
 SZ='small,medium,large,big,wide,shallow,deep,small,medium,large',
 FOOD='butter,sugar,flour,oil,onion,garlic,cheese,sauce,dough,batter,filling,cream,stock,chicken,beef,pork,rice,noodles,beans,herbs,cilantro,parsley,scallions,tomatoes,carrots,spinach,mushrooms,marinade,glaze,frosting,berries,chocolate,nuts,breadcrumbs,topping,salsa,yogurt,spice blend,vinaigrette,potatoes,shrimp,tofu,ginger,honey',
 WHOLE='lemon,lime,onion,apple,orange,avocado,bell pepper,shallot,cucumber,egg,zucchini,carrot',
 CUT='halve,quarter,dice,mince,chop,peel,slice,core,trim,zest,juice',
 LQ='water,stock,broth,milk,cream,wine,cider,syrup,sauce,soup,brine,marinara',
 N='1,2,3,4,5,6,8,10,12', M='2,3,5,8,10,12,15,18,20,25,30,35,40,45,50,55', NW='one,two,three,four,six,eight', MR='2-3,3-5,5-7,8-10,10-12,15-20,20-25,25-30,40-50,50-60',
 FR='1/2,1/4,3/4,1/3,2/3,1 1/2,2 1/2,1 1/4,½,¼,¾,⅓,1½', U='cup,cups,tsp,tbsp,oz,lb,g,ml,quarts,cans,cloves,sprigs,sticks,slices',
 TIME='{t:M minutes},{t:MR minutes},{t:N hours},{t:1 hour},{t:1 minute},{t:30 seconds},{t:a few minutes},{t:several hours},{t:an hour},{t:a couple of minutes},{t:MR minutes},{t:M minutes more},{t:overnight}',
 NT='{t:M minutes},{t:MR minutes},{t:N hours},{t:1 hour},{t:1 minute},{t:M seconds},{t:MR minutes}',
 HEAT='{h:medium heat},{h:medium-high heat},{h:medium-low heat},{h:low heat},{h:high heat},{h:medium-high},{h:low},{h:medium}',
 TEMP='{h:350°F},{h:375°F},{h:400°F},{h:425°F},{h:450°F},{h:325°F},{h:180°C},{h:200°C},{h:165°F},{h:145°F}',
 SIM='simmer,gentle simmer,brisk simmer,lively simmer,low simmer,bare simmer,boil,rolling boil,full boil,steady simmer',
 AMT='a pinch,a splash,a drizzle,a handful,a dash,a squeeze,a knob,a glug,a big pinch,a small handful,a large drizzle,a generous splash,a dollop,{a:FR cup},{a:N tbsp},{a:N cups},{a:FR tsp},{a:half},{a:the remaining},{a:N U}',
 REM='{a:the remaining},{a:the rest} of the,{a:half} the,{a:half} of the,{a:a third} of the,{a:two thirds} of the,{a:a quarter} of the,{a:any remaining},most of the,all {a:the remaining},the last of the',
 CUE='{c:until golden},{c:until fragrant},{c:until softened},{c:until browned},{c:until tender},{c:until cooked through},{c:until thickened},{c:until doubled},{c:until light and fluffy},{c:until smooth},{c:until melted},{c:until pale, thick and fluffy},{c:until the edges brown},{c:until a tester comes out clean}',
 ST='Prep,Marinate,Make the sauce,Roast,Brown the beef,Cook the pasta,Finish,Serve,Assemble,Scoop,Boil water,Heat the grill,Thin,Chill,Rest,Overnight rise,Add half the dry,Pound the chicken,Bake,Mix')
F = '''In a SZ VES, mix the FOOD and FOOD.
In a SZ VES, whisk AMT FOOD with the FOOD.
Transfer to a SZ VES and toss with FOOD.
Set a SZ VES over HEAT and add AMT oil.
Heat AMT oil in a SZ VES over HEAT.
Heat the oil in a SZ VES over HEAT.
Heat the grill to HEAT.
Heat the oven to TEMP and line a SZ VES with parchment.
Heat the oven to TEMP.
Bring a SZ VES of water to {h:a boil}.
Return to the pan and heat through over HEAT.
Off the heat, stir in AMT FOOD.
Remove from the heat and let stand TIME.
Take the pan off the heat and season to taste.
For more heat, add a few chiles.
Turn down the heat to {h:low}.
Lower the heat and cook, covered, NT.
Cook on {h:low} for NT, or on {h:high} for NT.
Mix on {h:low speed} CUE, then on {h:high speed} for NT.
Beat on {h:medium speed} CUE, about NT.
Beat on {h:LV} CUE, NT.
With the paddle, beat on {h:LV} CUE, NT.
With the mixer on {h:LV}, add the FOOD gradually.
Whisk over {h:LV heat} CUE.
With the mixer on {h:LV}, add the FOOD a little at a time.
Bring to {h:a SIM}, then cover.
Bring the LQ to {h:a SIM} in a SZ VES.
Lower to {h:a SIM} and cook CUE, about NT.
Lower to {h:a SIM} and cook, stirring now and then, NT.
Simmer CUE, about NT.
Simmer the LQ for about NT.
Cook CUE, about NT.
Cook, turning now and then, CUE, about NT.
Bake CUE, about NT.
Bake for about NT, CUE.
Roast CUE, NT.
Rest at {h:room temperature} for about NT.
Cool to {h:room temperature}, about NT.
Chill in the fridge for {t:at least M minutes}.
Marinate for {t:at least N hours} or {t:overnight}.
Let cool on wire racks for {t:at least M minutes}.
Keeps in the fridge for {t:up to N days}.
Refrigerate {t:N hours} or {t:overnight}.
Cook {t:MR minutes} per side, CUE.
Sear {t:M minutes} per side over HEAT.
Bake NT more, CUE.
Stir in REM FOOD and FOOD.
Top with REM FOOD.
Sprinkle REM FOOD over the FOOD.
Repeat with REM FOOD.
Add REM FOOD and stir CUE.
Season with {a:the remaining FR tsp} salt.
Whisk {a:the remaining N tbsp} FOOD into the LQ.
Toss with REM spice blend, salt and pepper.
Serve with REM lime wedges on the side.
Fold in {a:half} the FOOD, then {a:the rest}.
Drizzle with AMT oil.
Add AMT FOOD and AMT FOOD.
Loosen with AMT water if it looks dry.
Finish with AMT FOOD.
Stir in {a:FR cup} water ({a:FR cup} for N servings).
Stir in {a:N tbsp} butter ({a:N tbsp} for N) CUE.
Shape into {a:MR} meatballs (N for 4 servings).
Zest and quarter the WHOLE (for 4 servings, zest {a:one} WHOLE and quarter {a:both}).
CUT the WHOLE and mince the FOOD.
CUT {a:NW} WHOLEs and set aside.
CUT {a:N} WHOLEs.
Zest and halve the WHOLE.
Cut the WHOLE in half and remove the core.
Halve the chicken horizontally into thin cutlets.
Press each half into the pan.
Slice into {s:FR-inch} pieces.
Cut into {s:N-inch} cubes.
Roll into a {s:N-inch} circle about {s:FR inch thick}.
Roll it {s:FR inch thick}.
Pat into a rectangle {s:N inches long} and {s:N inches wide}.
Trim the overhang to about {s:N inch}.
Leave {s:N inches} between them.
Space the cookies {s:N inches apart}.
Pound to an even {s:FR-inch} thickness.
Cut into {s:bite-size} pieces.
Slice the FOOD thinly and set aside.
Grease a 9x13-inch VES.
Grease two 9-inch cake pans.
Line a N-inch springform pan with parchment.
Set a N- to N-quart pot over HEAT.
Roll into a {s:12- to 14-inch} circle.
Arrange in a single layer, touching but not overlapping.
Flip once and push the FOOD to one side of the pan.
Reach down one side of the dough and fold it over the top.
Give it one more stir, then taste.
Add the eggs one at a time, beating well after each.
Work in two batches so the pan isn't crowded.
Fold the dough over itself NW or NW times.
Pulse a few times CUE.
Divide among plates and top with the FOOD.
Divide between two bowls and serve.
Drop onto the sheet, N per sheet.
Meanwhile, cook the FOOD.
While the FOOD cooks, make the FOOD.
Repeat the steps with the second half of the dough.
Pinch the seams to seal and dust off the extra flour.
Quarter the potatoes and dice the onion.
Stir the cornstarch, {a:N tbsp} water and soy sauce together.
Scoop: Scoop {a:N tbsp} dough per cookie.
Set the rack in the top position and heat the oven to TEMP.
Wash and dry the produce.
Season all over with salt and pepper.
Season with salt and pepper to taste.
Serve warm or cold, with bread on the side.
Break it up with a spoon as it cooks.
Hold the open door ajar with a wooden spoon.
Use a flat-bottomed cup to press it down.
Cut a shallow X in the top.
Save a little of the juice for serving.
Add a little more LQ if it looks dry.
Add just enough water to cover.
Stir in as much cheese as you like.
Toss in {a:NW} sprigs of thyme and {a:N cloves} garlic.
Whisk {a:N U} FOOD, {a:FR U} FOOD and a pinch of salt.
Add {a:N U} FOOD.
Pour in {a:FR U} LQ.
Combine {a:FR cup} FOOD and {a:N tsp} FOOD.
Bake at TEMP for NT.
Roast at TEMP CUE, NT.
Cook to TEMP in the center.
The center should read TEMP.
Drop the oven to TEMP and bake NT more.
If it browns too fast, cover it with foil.
It won't thicken until it cools, so don't worry.
The dough shouldn't stick; if it does, add a little flour.
Don't let it boil.
Simmer the sauce while the pasta boils.
Boil the potatoes in salted water CUE.
Warm the tortillas in a dry pan.
Chill the bowl first.
Toast the nuts over HEAT, shaking the pan now and then, NT.
Serve right away.
Steps can be done a day ahead.
Set up the coals for two zones, one hot and one cool.
Spray the sides of the pan with oil.
Lower the heat, cover, and let it go for {t:about an hour}.
Let it sit for {t:a good hour}, or {t:all day} if you can.
Add {a:a cup and a half} of LQ.
Leave it be for {t:half an hour}.
Rest {t:an hour and a half}.
Chop {a:half} an onion.'''.split('\n')
# numbers written every which way, in short lines and long ones; and numbers that measure nothing
F += '''Add {a:N} ADJ WHOLEs.
Beat in {a:N} ADJ eggs.
VERB {a:N} ADJ FOOD.
VERB {a:NW} ADJ WHOLEs.
VERB {a:N} WHOLEs.
VERB {a:NW} WHOLEs.
VERB {a:N U} FOOD.
VERB {a:N U} ADJ FOOD.
VERB {a:FR U} FOOD.
VERB {a:DEC U} FOOD.
VERB {a:BIG g} FOOD.
VERB {a:BIG ml} LQ.
VERB {a:200g} FOOD.
VERB {a:N U} FOOD, {a:N} ADJ eggs and {a:FR U} FOOD.
VERB {a:N U} FOOD, {a:N U} FOOD, {a:FR tsp} salt.
VERB {a:N U} FOOD and {a:N U} FOOD.
VERB {a:N U} plus {a:N U} FOOD.
VERB {a:N U} ({a:BIG g}) FOOD.
VERB {a:N} (DEC-ounce) cans of beans.
VERB {a:N} (N-oz) cans tomatoes.
VERB {a:MR U} FOOD.
VERB {a:N to N U} FOOD.
VERB {a:N or N} WHOLEs.
VERB {a:NW or NW} WHOLEs.
VERB {a:half} the FOOD.
VERB {a:half} of the FOOD.
VERB {a:the other half} of the FOOD.
VERB {a:NW thirds} of the FOOD.
VERB AFEW WHOLEs.
VERB {a:a dozen} WHOLEs.
VERB {a:a cup} of FOOD.
VERB {a:a tablespoon} of FOOD.
VERB AMT FOOD.
KEEP NT.
KEEP {t:N days}.
KEEP {t:MR days}.
KEEP for {t:N days}.
KEEP for {t:NW days}.
KEEP {t:up to N weeks}.
KEEP {t:N weeks}.
KEEP for {t:up to NW months}.
KEEP {t:overnight}.
KEEP {t:overnight}, then slice.
KEEP {t:all day}.
KEEP for {t:NW hours}.
KEEP for {t:DEC hours}.
KEEP {t:N to N hours}.
KEEP {t:1 hour N minutes}.
KEEP {t:N hr}.
COOK {t:M min}.
COOK {t:MR min}.
COOK {t:M minutes}.
COOK for {t:M minutes}.
COOK {t:M more minutes}.
COOK for {t:M more minutes}.
COOK {t:another M minutes}.
COOK for {t:another NW minutes}.
COOK {t:NW minutes}.
COOK {t:M to M minutes}.
COOK {t:M seconds}.
COOK {t:a minute}.
COOK for {t:a minute or two}.
COOK {t:1 minute}, flip, then {t:N minutes}.
COOK at TEMP, {t:M minutes}.
COOK at {h:DEG}.
COOK at {h:DEG degrees}.
COOK at {h:DEG°}.
COOK at {h:DEG F}.
COOK at {h:DEG to DEG°F}.
COOK at {h:DEG-DEG°F}.
COOK at {h:DEG°F (180°C)}.
Heat the oil to {h:DEG°F}.
COOK to {h:IN°F} inside.
COOK on {h:low}.
COOK on {h:high}.
COOK on {h:medium}.
COOK over {h:low}.
COOK over HEAT.
Turn it down to {h:low}.
Cut into {s:N-inch} pieces.
Cut {s:N inches} thick.
Cut into {s:N cm} pieces.
Cut {s:FR inch thick}.
Cut into {s:N- to N-inch} pieces.
Use a NxN-inch pan.
Use a N x N inch pan.
Use a N-quart pot.
Use an 8-inch pan.
Roll {s:N inches wide}.
Cut into {a:N} wedges.
Cut into {a:N} pieces.
Shape into {a:N} balls.
Makes N ROLLS.
Makes about N ROLLS.
Makes MR ROLLS.
Serves N.
Serves MR.
Serves N to N.
For N servings, use two pans.
Feeds N people.
Divide among N plates.
Divide among NW bowls.
Repeat step N.
Repeat steps N and N.
See step N.
Repeat N times.
Fold N times.
Pulse N times.
Stir once or twice.
Line N baking sheets.
Line NW baking sheets.
Set out a SZ VES.
Use a SZ VES.
Use a rimmed baking sheet.
Set the pan on the second rack.
Cook the scallion whites CUE.
Separate the whites and yolks.
VERB the FOOD.
COOK the FOOD.
COOK CUE.
VERB the FOOD, then the FOOD.
COOK the first side CUE.'''.split('\n')
F += """Add AFEW tablespoons of FOOD and cook CUE.
Stir in AFEW drops of LQ.
Add AFEW spoonfuls of FOOD.
Grease two N-inch round cake pans.
Line a 9x13-inch VES and pat in the dough {s:FR inch thick}.
Heat the oil in a 12-inch skillet over HEAT CUE.
Melt {a:N tbsp} butter in a 10-inch pan over HEAT.
Cut into {s:N-inch} pieces and spread in an 8-inch square pan.
For 2 greased 9x5-inch loaf pans, bake about {t:M minutes}.
Bring to {h:a boil}, cover and lower the heat.
Bring to {h:a boil} over HEAT, then lower the heat and simmer for about {t:M minutes}.
Bring the LQ to {h:a boil}, then cover and lower to {h:a SIM}.
Bring back to {h:a boil}.
Cover and simmer on {h:low} for {t:MR minutes}, {c:until as thick as you like}.
Simmer gently for {t:a few hours}, stirring often.
Cook on manual, {h:high pressure}, for {t:M minutes}.
Repeat with the second half.
Cut each half into {a:N} wedges.
Put the FOOD in a medium VES with water to cover by {s:1 inch}.
Set them {s:N inches} apart on a VES.
Stir in water {a:1 tsp} at a time {c:until it drizzles}.
Beat in the butter {a:1 tbsp} at a time.
Keep covered off the heat until serving.
Set aside until needed.
Refrigerate until ready to serve.
Refrigerate {t:at least 1 hour} or {t:up to N days}.
Rest {t:M minutes} at {h:room temperature}, then refrigerate {t:at least N hours}.
It keeps in the fridge for {t:up to N hours}.
Season with {a:the remaining FR tsp} salt, or to taste.
Whisk {a:the remaining FR cup} sugar with {a:N tbsp} spice.
Sprinkle {a:the rest} on top.
Fold in {a:the remaining} FOOD {c:just until combined}.
Simmer {t:1 1/2 hours}.
Bake for {t:FR hours}.
Rest for {t:1/2 hour}.
Let rise {c:until doubled}, {t:1 1/2 hours}.
Simmer for {t:1 1/2-2 hours}.
Cook CUE.
Cook the FOOD, stirring now and then, CUE, {t:MR minutes}.
Let rise CUE, about {t:M minutes}.
{c:When the edges are set}, flip and cook {t:N minutes} more.
Bake {c:until the top is set and a toothpick comes out clean}, about NT.""".split('\n')
F += '''KEEP {t:TV}.
KEEP for {t:TV}.
COOK {t:TV}.
COOK for {t:TV}.
COOK the FOOD {t:TV}.
COOK about {t:TV}, stirring.
COOK the FOOD for {t:TV}, then the FOOD.
COOK CUE, {t:TV}.
After {t:TV}, stir in the FOOD.
Set a timer for {t:TV}.
Give it {t:TV}.
{t:TV} should do it.
Flip after {t:TV}.
COOK at TEMP {t:TV}.
COOK over HEAT {t:TV}, then on {h:low} {t:TV}.
Simmer it {t:TV} with the lid on.
It costs N NOUN.
It costs about N NOUN.
About N NOUN a pound.
It costs $N.
There are about N NOUN here.
We had N NOUN over.
For about N NOUN, double it.
Enough for BIG NOUN.
Has BIG NOUN.
Take N NOUN and wait.
Use N NOUN.
N NOUN can share this.
Wait for the N NOUN.'''.split('\n')
B |= dict(TV=TIMES, NOUN=NOUNS,LV='low,medium,medium-high,medium-low,high',ADJ='large,small,medium,ripe,fresh,big,whole,peeled,cold,firm,medium-size,chopped,diced,softened,beaten,extra-large', VERB='Add,Stir in,Mix,Whisk in,Use,Toss in,Fold in,Pour in,Measure,Beat in,Combine,Crack in,Blend,Chop,Slice,Mince,Peel,Top with,Finish with,Melt,Grate,Drain',
 DEC='1.5,2.5,0.5,14.5,1.25,3.5,2.25,15.5', BIG='50,75,100,120,150,200,250,300,350,400,450,500,750,800', KEEP='Chill,Rest,Marinate,Freeze,Refrigerate,Soak,Let rise,Store,Keep,Brine,Cool,Leave,Proof,Dry,Let stand,Cure',
 COOK='Bake,Simmer,Boil,Roast,Fry,Broil,Steam,Cook,Sear,Grill,Toast,Braise,Knead,Microwave,Poach,Sauté,Warm,Brown', DEG='300,325,350,375,400,425,450,475,500,350,375', IN='125,130,135,140,145,155,160,165,170,190,200,205',
 TURN='Set,Reduce,Lower,Turn,Raise,Increase,Drop,Bring,Adjust,Reduce,Lower', TURNL='set,reduce,lower,turn,raise,increase,drop,bring,adjust,reduce,lower', HOB='heat,flame,burner,heat,flame,burner,stove', HOW='down,up,back down,back up,down,up',
 ROLLS='cookies,rolls,muffins,servings,pancakes,buns,loaves,cups,dumplings,squares', AFEW='a few,several,a couple of,some,a couple')
# The same level is a flame after "heat" and a dial after "mixer" or "speed". The network has to remember which one it was across
# "to medium-low", so these pairs get a share of every batch to themselves (train.py).
STOVE = '''COOK the FOOD over {h:LV} CUE.
COOK over {h:LV}, stirring, for NT.
Set a SZ VES over {h:LV}. Add the FOOD.
COOK the FOOD over {h:LV heat} for NT.
TURN the heat to {h:LV}.
TURN heat to {h:LV}.
TURN the HOB to {h:LV}.
TURN the heat to {h:LV} and COOK, stirring, NT.
TURN heat to {h:LV} and COOK CUE.
TURN heat to {h:LV} and whisk in AMT FOOD.
TURN the HOB to {h:LV}, stir in the FOOD and COOK for NT.
TURN the HOB HOW to {h:LV}, then stir in the FOOD.
TURN the HOB HOW to {h:LV} and COOK CUE.
TURN the HOB HOW to {h:LV}. Add the FOOD.
COOK over HEAT for NT, then TURNL heat to {h:LV}. With the FOOD still in the pan, keep going.
COOK the FOOD CUE, about NT, then TURNL the heat to {h:LV}.
Bring to {h:a SIM}, then TURNL heat to {h:LV} and cover.
Bring the LQ to {h:a SIM}, TURNL the HOB to {h:LV} and cook for NT.
Once it bubbles, TURNL the HOB HOW to {h:LV heat}.
When the FOOD is ready, TURNL the HOB HOW to {h:LV}.
COOK the FOOD over {h:LV}, turning often, NT.
TURN the flame to {h:LV} before the LQ catches.
Keep the HOB on {h:LV} and COOK the FOOD.
TURN the HOB from {h:LV} to {h:LV}.
Heat the wok on {h:LV} for NT.
Put the wok on {h:LV} and COOK the FOOD.
With the wok still on {h:LV}, add the FOOD.
Keep the HOB at {h:LV} or {h:LV} until the FOOD is ready.
Leave the VES on the stove over {h:LV} for NT.
With the HOB on {h:LV}, add the FOOD.
Whisk the LQ in a pan over {h:LV} CUE.
Beat the FOOD, then cook in a skillet over {h:LV} for NT.
Heat the skillet on {h:LV} for NT.'''.split('\n')
MACHINE = '''With the mixer on {h:LV}, pour in the LQ.
Beat the FOOD and FOOD on {h:LV} CUE.
Mix on {h:LV speed} for NT.
Set the slow cooker to {h:low} and leave it for NT.
Slow cook the FOOD on {h:high} for NT.
TURN the mixer to {h:LV}.
TURN the mixer to {h:LV} and add the FOOD.
TURN the mixer HOW to {h:LV}, then add the FOOD.
TURN the mixer to {h:LV} and mix CUE.
TURN the mixer speed to {h:LV} and beat for NT.
TURN the mixer speed to {h:LV}. Pour in the LQ.
TURN the speed to {h:LV}.
TURN the speed to {h:LV} and pour in the LQ.
TURN speed to {h:LV} and mix CUE, about NT.
Beat the FOOD for NT, then TURNL the speed to {h:LV}.
Keep the mixer on {h:LV} or {h:LV}.
Keep the mixer at {h:LV} and add the FOOD.
Blend the FOOD on {h:LV} for NT.
Blend on {h:LV} CUE.
Knead on {h:LV} for NT.
Whip the LQ on {h:LV} CUE.
Pulse the FOOD, then blend on {h:LV} for NT.
Microwave the FOOD on {h:LV} for NT.
Start the blender on {h:LV} and work up to {h:LV}.
Take the FOOD off the heat, then beat on {h:LV} for NT.
Pour the hot LQ into the bowl with the mixer on {h:LV}.'''.split('\n')
# Nothing here says stove or machine; x.unsure() turns these into the class that gets no picture.
EITHER = '''TURN to {h:LV} and add the FOOD.
TURN to {h:LV}.
TURN it HOW to {h:LV} for NT.
Then TURNL to {h:LV}, add the FOOD and keep going for NT.
Keep it on {h:LV} for NT.
Start on {h:LV}, then go up to {h:LV} after NT.
Add the FOOD on {h:LV}.
Cook on {h:LV} for NT.
{h:LV}, about NT, CUE.'''.split('\n')
KEYS = sorted(B, key=len, reverse=True); V = {k: v if isinstance(v, list) else re.split(r',(?![^{]*\})', v) for k, v in B.items()}
def fill(f, rng):
    for _ in range(4):
        f = re.sub(r'(?<![A-Za-z])(' + '|'.join(KEYS) + r')(?=s?(?![A-Za-z]))', lambda m: rng.choice(V[m[1]]), f)
    return f[0].upper() + f[1:]
def make(n, rng):
    out = []
    for _ in range(n):
        s = ' '.join(fill(rng.choice(F), rng) for _ in range(rng.randint(1, 4)))
        if rng.random() < .3: s = rng.choice(V['ST']) + ': ' + s
        out.append(re.sub(r'\b(pinch|splash|drizzle|handful|dash|squeeze|knob|glug|dollop) (?=[a-z])', lambda m: m[1] + ' of ' if rng.random() < .85 else m[0], s).replace(' of of ', ' of '))
    return out
def levels(n, rng):
    out = []
    for _ in range(n):
        s = [rng.choice(rng.choice((STOVE, STOVE, MACHINE, MACHINE, EITHER)))] + [rng.choice(F) for _ in range(rng.choice((0, 0, 1, 2)))]; rng.shuffle(s)
        out.append(' '.join(fill(l, rng) for l in s))
    return out
if __name__ == '__main__': print('\n'.join(make(40, random.Random(1))))
