"""Practice sentences around a recipe that hold numbers and kitchen words but nothing to measure, next to ones that do. Written by hand, filled at random."""
import random,re
P=lambda s:s.split(',')
B=dict(
 PC=P('bite,taste,peek,chat,visit,plate,refill,nap,walk,swim,look,laugh,sip'),DO=P('Toss in,Tip in,Press in,Mix in,Layer on,Chop,Mash,Crumble,Puree,Reserve,Sprinkle on,Spread on,Pour in,Melt,Drop in,Set aside,Work in,Whip,Rinse,Blend'),GO=P('Oven at,Oven to,Oven on at,Get the oven to,The oven should be at,Slip it in at,Straight in at,Set it to,Take it up to,Drop it to,Crank it to,Start at,Finish at,Preheated to,Bake things at,Warm the oven to,Then up to,Back in at'),

 VB=P('sizzle,hiss,steep,puff,settle,crackle,burble,smolder,infuse,macerate,wilt,parboil,temper,reduce,render,churn,ripen,thaw,crisp,caramelize,bloom,cool,set,drain,tumble,thicken,firm up,plump,relax,blister'),MV=P('Beat,Whip,Cream,Mix,Knead,Whisk,Blend,Whirl,Run it'),MT=P('mixer,stand mixer,hand mixer,blender,food processor,paddle,dough hook,whisk attachment,beaters,bread machine'),LMH=P('low,medium,high,medium-low,medium-high,medium speed,low speed,high speed,speed 1,speed 2,speed 3,speed 4,speed 5,speed 6,speed 8,speed 10'),PER=P('pound,jar,bag,box,dozen,tin,loaf,bunch,slice,crate,bottle,gallon'),FLM=P('a low flame,a medium flame,a high flame,a gentle flame,a low burner,very low heat,a medium-low flame,fairly high heat'),

 WHO=P('my aunt,my uncle,Grandpa,Nana,my cousin,our neighbor,the butcher,my sister,his brother,Dad,Mom,the baker,a friend,the old cook,my roommate,our landlord,the farmer,Rosa,Henry,Marta,Ollie,Bea'),
 N=[str(i) for i in range(2,13)],BIG=[str(i) for i in (14,15,16,18,20,24,25,30,35,40,42,45,50,60,65,70,75,80,90,99,120,150,200,250,300,350,400,425,450,480,500,600)],
 NW=P('two,three,four,five,six,seven,eight,nine,ten,eleven,twelve,fifteen,twenty,thirty,forty,sixty'),YR=[str(i) for i in range(1948,2024)],
 MON=P('January,February,March,April,June,July,August,October,November,December'),WD=P('Monday,Tuesday,Friday,Sunday,Saturday'),
 CUR=P('dollars,bucks,pounds,euros,cents,quid,pesos,francs,dollars,bucks'),PLACE=P('the market,the corner shop,the co-op,the fair,the bakery,a yard sale,the hardware store,the fish counter,the deli,the station'),
 THING=P('burners,racks,trays,batches,shelves,timers,ovens,bowls,plates,platters,baking sheets,pans,towels,chairs,stools,tables,floors,miles,blocks,kids,guests,cousins,friends,people,diners,mouths,neighbors,calories,points,stars,votes,tries,trips,jars,forks,spoons,knives,skewers,pages,photos,recipes,cookbooks,paper towels,layers of foil,ramekins,glasses,mugs,muffin tins,cake tins,loaf tins,grandkids,roommates,winters,summers,letters,stairs,cats,brothers,sisters'),
 FURN=P('table,shelf,stool,counter,chair,bench,ledge,cabinet,cupboard,window'),VES=P('bowl,saucepan,pot,skillet,baking dish,pan,jar,mixing bowl,stockpot,platter,cutting board,tin,plate,ramekin'),
 DISH=P('stew,pie,cake,soup,roast,bread,curry,chili,casserole,braise,pudding,pickle,sauce,salad'),FOOD=P('butter,sugar,flour,oil,onion,garlic,cheese,dough,batter,cream,stock,chicken,beef,pork,rice,noodles,beans,herbs,parsley,tomatoes,carrots,mushrooms,chocolate,nuts,potatoes,shrimp,tofu,honey,cabbage,squash,leeks,lamb,yeast,cocoa,oats,milk,sesame seeds,vinegar,salt,brown sugar'),
 WHOLE=P('lemon,lime,onion,apple,orange,avocado,bell pepper,shallot,cucumber,potato,egg,carrot,leek'),RARE=P('apricots,kohlrabi,fennel bulbs,quinces,sardines,scallops,oysters,clams,chestnuts,cornichons,capers,endives,artichokes,rutabagas,yams,persimmons,nectarines,kumquats,cherries,walnuts,almonds,crackers,wafers,brioche buns,pita breads,croutons,bay leaves,vanilla beans,cinnamon sticks,star anise pods,cardamom pods,chicken thighs,duck legs,lamb shanks,pork chops,sausages,rashers,fillets,oranges,grapefruits,poblanos,serranos,habaneros,beets,leeks,ears of corn,egg whites,egg yolks,marshmallows,gingersnaps,corn tortillas,flatbreads,garlic heads,celery ribs,rosemary sprigs,thyme sprigs,lemongrass stalks,heads of lettuce,bunches of kale'),ONE=P('kohlrabi,fennel bulb,quince,vanilla bean,cinnamon stick,bay leaf,duck breast,pork shoulder,garlic head,egg yolk,cucumber,cauliflower,cabbage,pineapple,ham hock,butternut squash'),MASS=P('couscous,polenta,lentils,chickpeas,mascarpone,parmesan,gruyere,feta,chutney,relish,gremolata,aioli,meringue,streusel,ganache,custard,brine,cornmeal,buttermilk,miso,gochujang,harissa,ghee,lard,quinoa,barley,rye flour,maple syrup,cocoa powder,pistachios,hazelnuts,chives,dill,basil'),
 ADJ=P('large,small,medium,ripe,fresh,big,yellow,red,cold,peeled,diced,sliced,beaten'),
 T1=P('8h,12h,24h,1hr,2 hrs,1h,3h,6h,1 1/2 hrs,1.5 hours,1h 30min,1h30,2 1/2 hours,3 hours,one hour,two hours,half an hour,an hour,a full hour,three quarters of an hour,an hour and a half,forty-eight hours,twenty-four hours,overnight,overnight,overnight,10 min,4min,20 mins,25min,45 min,6 to 8 minutes,3 or 4 minutes,ten minutes,fifteen minutes,forty minutes,12-15 min,5-7 mins,45 sec,30s,90 seconds,45 seconds,thirty seconds,ninety seconds,20 to 25 minutes,8 to 10 minutes,two minutes,a few minutes,35 minutes,2 to 3 hours,8 to 12 hours,a couple of minutes,a few mins,a couple of mins,1 min,a minute,1 minute,5m,20m,40m,11mins,18min,120 minutes,180 minutes,110 min,150 minutes,10s,15s,25 sec,40 secs,10-15 seconds,sixty seconds,a quarter of an hour,a quarter hour,twenty min,seven minutes,6 mins,9 mins,50min,2 h,5 hrs,18 hours,16 hrs,four hours,a couple of hours'),
 T2=P('up to 3 days,4 days,five days,up to a week,two weeks,3 weeks,up to three months,2 months,a week,up to 5 days,three days,about a month,1 week,1 day,2 days,a day,a fortnight,6 weeks,1 month,10 days,3d,2d,a couple of days,a few days,a couple of weeks,3 to 4 days,2-3 weeks'),
 A1=P('1 cup,2 cups,1/2 cup,1/4 cup,3/4 cup,1 1/2 cups,1c,2c,1/2c,3T,2T,1T,1 T,2 tbsp,1 tbsp,1/2 tsp,1 tsp,1/4 tsp,2 teaspoons,three tablespoons,a tablespoon,half a teaspoon,half a cup,a cup and a half,200g,150 g,75g,500 g,300ml,250 ml,1.2 kg,12 g,8 oz,1 lb,2 lbs,1/2 lb,a pound,two pounds,1 to 1.5 lbs,2 or 3 tablespoons,6 grams,three quarters of a cup,1 stick,two sticks,2 cans,three cloves,4 cloves,1 quart,two tablespoons,one tablespoon,two teaspoons,four cups,one cup,one pound,five ounces,3 ounces,1 liter,a pint,2 pints,1.5 lb,3 lb,2.5 kg,60g,1½ cups,2⅓ cups,¾ cup,½ tsp,6 tbsp,4 Tbsp,10 oz'),
 HT=P('medium heat,low heat,high heat,medium-high heat,medium-low heat,a low flame,medium,low,high,medium-high'),TMP=P('350F,350°F,180C,200°C,375 degrees,400°F,425 degrees F,160C,220°C,gas mark 4,gas mark 6,325°F,450°F'),IN=P('165°F,74°C,63°C,145°F,195°F,96°C,205°F,75C,130°F,160F'),
 HI=P('375°F,350°F,325°F,360 F,240°F,250°F,300°F,340°F,203°F,205°F,210°F,200°F,180°C,170C,190°C,118°C'),LO=P('110°F,105 F,95°F,40°C,38C,78°F'),SZT=P('1/4 inch thick,1/2 inch thick,3/4 inch thick,1 inch thick,an inch thick,5 mm thick,1 cm thick,2 cm thick,half an inch thick,1/8 inch thick,2 inches wide,3 inches long,½ inch thick'),
 SZ=P('1-inch,2-inch,half-inch,quarter-inch,1/4-inch,1/2-inch,2 cm,1cm,3 cm,5mm,bite-size'),
 SP=P('low speed,medium speed,high speed,speed 2,speed 4,medium-low speed,speed 1,speed 6'),
 CK=P('Simmer,Braise,Bake,Roast,Cook,Fry,Boil,Steam,Poach,Toast,Sear,Broil,Brown,Sauté,Stew'),KP=P('Chill,Rest,Marinate,Soak,Freeze,Refrigerate,Proof,Cure,Brine,Let it sit,Leave it'),
 UNT=['{c:%s}'%u for u in P('until golden,until tender,until it bubbles,until soft,until crisp,until it smells nutty,until it sets,until just done,until golden brown and crisp,until the edges brown,until thick')])
F='''WHO paid N CUR for the FOOD at PLACE.
It cost me N CUR at PLACE.
The FOOD was only N CUR a pound.
FOOD runs about NW CUR these days.
WHO found the pot for $BIG at PLACE.
At $N a bag, the FOOD is worth it.
You can get FOOD for $N, not $BIG.
A FOOD this good costs NW CUR a jar at PLACE.
We got a BIG% discount on the FOOD.
Take BIG percent off with the coupon.
WHO wrote this down in YR.
This DISH goes back to YR.
On MON N, YR, WHO made it for the first time.
WHO gave me this on MON BIG.
The card is dated MON N.
That was N years ago.
WHO made this NW years ago in a tiny kitchen.
It has been BIG years since WHO cooked it.
WHO is BIG now and still makes this DISH.
My NW-year-old loves it.
WHO turned N last WD.
We lived at BIG Elm Street then.
WHO still lives at number BIG on Oak Lane.
Take the number N bus to PLACE.
The N bus stops by PLACE.
PLACE is N miles away.
We walked N miles to PLACE.
WHO lives NW floors up.
Call WHO at extension BIG if you get stuck.
Our number was 555-0BIG.
WHO beat me N to N at cards while it cooked.
The final score was BIG to BIG.
It has BIG calories a slice.
Each serving is about BIG calories.
WHO gives it N stars.
It has a N-star rating online.
It feeds N hungry people.
Feeds N, or NW if WHO comes over.
Enough for NW, with seconds.
Set out N plates and call everyone.
Divide it among N shallow bowls.
We fit N THING in our kitchen.
You need N THING for this.
Use NW THING if you have them.
Bake it in N batches.
Work in NW batches so nothing crowds.
Keep NW burners free.
Set N timers so you don't forget.
Bake both trays, one on each rack.
See page BIG for the DISH.
Turn to page BIG of the old book.
Go back to step N.
Follow steps N and N again.
As in step NW, keep stirring.
WHO called a minute ago to ask about it.
I had it ready a minute ago.
Three days ago WHO made a big pot.
One summer we ate this every day.
It is one of my favorites.
WHO took one look and laughed.
At one time WHO sold these at PLACE.
For the first time in years, it worked.
WHO always wants a second helping.
Save the second helping for WHO.
The first time I made this I burned it.
Feed the rest of the family first.
The rest of the crew can wait.
Call the rest of the family to the FURN.
The rest is up to you.
Let the DISH rest while you set the FURN.
Rest your spoon on a plate.
Put it on a high FURN out of reach.
Set the VES on the low FURN.
Take the big VES down from the high FURN.
Pull up a low FURN and stir.
In a medium VES, stir the FOOD.
Use a medium VES, not a small one.
Set a large VES by the stove.
It is a hot day dish.
On a hot day, skip the oven.
Prices are high at PLACE in MON.
WHO has high standards.
We were low on FOOD.
Off the heat, stir in the FOOD.
Pull the pan off the heat.
Heat the oil and add the FOOD.
Heat the oil in a wide VES.
For more heat, add a chile.
WHO likes more heat, so add a pinch of chile.
Cup your hands around the dough.
Cup your hand to catch the seeds.
Pulse the FOOD a few times.
Pulse it, don't run it.
Give it a quick pulse.
Don't let the FOOD stick to the pan.
If it starts to stick, scrape the pan.
The FOOD sticks if the pan is cold.
Pinch the edges shut.
Pinch and fold as you go.
Dash to PLACE if you run out of FOOD.
Add a dash of FOOD and a pinch of FOOD.
Toss in a handful of FOOD.
Add a few FOOD if you like, and some FOOD.
A splash of FOOD is plenty.
Halve the WHOLE and quarter the WHOLE.
Quarter the WHOLE lengthwise.
Halve the WHOLE and scoop out the middle.
Cut the WHOLE in half.
Cut it in half, then cut each half into strips.
Fold each half over the filling.
Press each half flat.
The first half of the game was on.
Add the FOOD ounce by ounce.
Go inch by inch around the edge.
Lay a 12-inch VES on the counter.
Grease a 9x13 pan.
Line a 9-inch springform tin.
Butter a 20cm tin.
Use a 2lb loaf tin.
Get out the N-quart VES.
Heat a 10-inch skillet.
WHO won N ribbons for this DISH.
WHO worked at PLACE for BIG years.
There are NW of us at the FURN.
It was BIG degrees outside that day.
WHO drove BIG miles for this FOOD.
The kitchen is on the second floor.
WHO never measures a thing.
{t:T1} should do it, says WHO.
{t:T1} later, WHO came back for more.
KP {t:T1}.
KP {t:T1} in the fridge.
KP in the fridge {t:T1} if you can.
KP {t:at least T1}, or {t:overnight}.
KP the FOOD {t:T1}, or even {t:overnight}.
KP it {t:overnight}, then slice.
CK the FOOD {t:T1}.
CK {t:T1}, UNT.
CK UNT, {t:T1}.
CK for {t:T1} UNT.
CK over {h:HT} for {t:T1}.
CK at {h:TMP} for {t:T1}.
CK at {h:TMP} {t:T1} UNT.
CK it on {h:HT} {t:T1}, stirring.
CK the FOOD on {h:HT} UNT.
Turn the heat down to {h:low} and CK it {t:T1}.
Turn it up to {h:high}.
Drop it to {h:low} and cover.
Set the oven to {h:TMP}.
Oven {h:TMP}.
Preheat oven {h:TMP}, grease pan.
Heat oven to {h:TMP} and set out the VES.
Cook to an inside temperature of {h:IN}.
The inside temperature should be {h:IN}.
It is done at {h:IN} inside, {t:T1}.
Bring to {h:a boil} over {h:HT}.
Bring the pot to {h:a boil}, then CK {t:T1}.
Bring it to {h:a boil} and turn it down.
Mix on {h:SP} for {t:T1}.
Beat the FOOD on {h:SP} UNT.
Knead on {h:SP} {t:T1}.
Pressure cook on {h:high pressure} {t:T1}.
Keeps {t:T2} in the fridge.
It keeps for {t:T2}.
Keeps {t:T2} cold, {t:T2} frozen.
Freeze it for {t:T2}.
Add {a:A1} FOOD.
Stir {a:A1} FOOD into {a:A1} FOOD.
Mix {a:A1} FOOD, {a:A1} FOOD and {a:A1} FOOD.
Whisk {a:A1} of FOOD with {a:A1} of FOOD.
{a:A1} FOOD, {a:A1} FOOD, {a:A1} FOOD, mix well.
Brown {a:A1} of FOOD.
Add {a:A1} (A1Z) of FOOD.
Add {a:N} ADJ WHOLEs.
Slice {a:NW} ADJ WHOLEs.
Chop {a:one} ADJ WHOLE.
Crack in {a:NW} eggs.
Use {a:N} or so WHOLEs.
Stir in {a:half} the FOOD now.
Stir in {a:half} of the FOOD and save {a:the rest}.
Save {a:the remaining} FOOD for later.
Add {a:the rest} of the FOOD.
Pour over {a:the remaining A1} of FOOD.
Swirl in {a:the remaining} FOOD and serve.
Add {a:the other half} of the FOOD.
Cut into {s:SZ} pieces.
Cut the FOOD into {s:SZ} cubes.
Roll it out {s:1/4 inch thick}.
Slice it {s:1/2 inch thick}.
Slice the FOOD into {s:SZ} strips.
Trim {a:NW} RARE.
Pick over {a:N} RARE.
Rinse {a:NW} RARE and pat them dry.
Lay {a:N} RARE in the VES.
You want {a:NW} RARE for this.
Shell {a:N} RARE.
Toast {a:N} RARE, then crush them.
Tuck in {a:one} ONE.
Split {a:1} ONE down the middle.
Add {a:NW} RARE and {a:N} ADJ RARE.
Tie up {a:N} RARE with {a:one} ONE.
Spread {a:half} the MASS on the base.
Spoon on {a:half} of the MASS and chill.
Dot with {a:the rest} of the MASS.
Pile on {a:the rest} of the RARE.
Sift in {a:the remaining} MASS.
Stir in {a:a quarter} of the MASS.
Work in {a:a third} of the MASS first.
Add {a:the other half} of the MASS.
Keep back {a:a third} of the RARE.
Weigh out {a:A1} MASS.
Spoon {a:A1} MASS over the RARE.
{a:A1} of MASS is about right.
Season with {a:A1} of MASS.
Cut the dough into {a:N} equal pieces.
Shape it into {a:NW} balls.
Divide the MASS into {a:NW} portions.
Leave it {t:another T1}.
Give it {t:another T1}, then look.
{t:Another T1} will do it.
Give it {t:another 5 min}.
Salt the WHOLE {t:T2} ahead.
Make it {t:T2} ahead.
Cure it {t:T2}.
Age it {t:T2}.
Lasts {t:T2}.
Wait {t:T1}, then turn it.
Once {t:T1} are up, take it out.
After {t:T1}, check it.
{t:T1} a side.
{t:T1} per side over {h:HT}.
Take the lid off for the last {t:T1}.
Turn the oven down to {h:TMP}.
Raise the oven to {h:TMP} for the last {t:T1}.
Bake it off at {h:TMP}.
In it goes at {h:TMP}.
Fan oven {h:TMP}.
Broil at {h:TMP}.
Hot oven, {h:TMP}.
Take the WHOLE out at {h:IN}.
Cook the FOOD to {h:IN}.
Stop when the middle hits {h:IN}.
A thermometer should read {h:IN}.
Bring the oil to {h:HI}.
Heat the oil to {h:HI} and fry the FOOD.
Fry the RARE at {h:HI}.
Boil the syrup to {h:HI}.
Cook the sugar to {h:HI}.
The caramel is done at {h:HI}.
The brisket is done at {h:HI} inside.
Pull the pork at {h:HI}.
The bread is baked at {h:HI} in the center.
Let the milk reach {h:IN}, then cool it to {h:LO}.
The water should be {h:LO}.
Proof it somewhere warm, about {h:LO}.
Set it over {h:HT}.
Melt the MASS over {h:HT}.
Keep it on {h:a very low heat}.
Get it to {h:a boil}.
Let it come to {h:a boil}.
Hold it at {h:a bare simmer}.
Bring it back to {h:a simmer}.
Take it down to {h:a gentle simmer}.
Roll it {s:SZT}.
Cut the MASS {s:SZT}.
Slice the ONE {s:SZT}.
Any night of the week will do.
Any day now.
One night we ate it cold.
The finest hour of the fair.
Another WD, another DISH.
WHO brought another DISH.
Half the family showed up.
The other half of the table was empty.
We ate half the night away.
The best half is the crust.
Let it VB {t:T1}.
Let the FOOD VB {t:T1}.
Leave the MASS to VB for {t:T1}.
VB the MASS {t:T1}.
{t:T1} to VB, then on to the ONE.
MV the MASS on {h:LMH}.
MV on {h:LMH} for {t:T1}.
MV the FOOD on {h:LMH} UNT.
With the MT on {h:LMH}, add the MASS.
Set the MT to {h:LMH}.
Turn the MT to {h:LMH}.
Run the MT on {h:LMH} for {t:T1}.
Start the MT on {h:LMH}, then go to {h:LMH}.
Fit the MT and MV on {h:LMH}.
Melt the MASS over {h:FLM}.
Cook the RARE over {h:FLM} for {t:T1}.
Keep the VES over {h:FLM}.
The MASS costs N CUR a PER.
RARE are NW CUR a PER.
RARE go for $N a PER.
RARE are N CUR a PER this week.
That MASS is $BIG a PER now.
At BIG cents a PER, buy two.
The VES was NW CUR.
N CUR well spent.
NW CUR gets you a whole PER.
NW THING came down for supper.
BIG people showed up.
A dozen guests came for a plate.
The rest of them went home.
The rest of the week was quiet.
The rest is easy.
Half the street came over.
Half of us had thirds.
The other half of the bench is free.
FOOD ran low by WD.
High winds that day.
WHO is on a low-salt diet.
Stick with it.
Stick the ONE with a fork.
Quarter the RARE.
Halve the RARE.
Read chapter N again.
See line N of the card.
We eat at N.
WHO rates it N out of N.
It is BIG percent water.
WHO wrote it in the 1960s.
It was big in the 1970s.
Take exit N off Route BIG.
Mail it to BIG Pine Avenue.
DO {a:half} the RARE.
DO {a:half} the MASS.
DO {a:half} the FOOD, then {a:the rest}.
DO {a:half} of the RARE.
DO {a:the other half} of the RARE.
DO {a:the other half} of the FOOD.
DO {a:the remaining} RARE.
DO {a:a quarter} of the RARE.
DO {a:N} RARE.
DO {a:NW} RARE.
DO {a:NW} ADJ RARE.
DO {a:N} ADJ RARE with the MASS.
DO {a:A1} MASS.
DO {a:A1} RARE.
WHO stopped by for a PC.
Everyone came over for a PC.
N friends stopped in for a PC.
GO {h:TMP}.
GO {h:TMP} for {t:T1}.
GO {h:TMP}, then the FOOD goes in.
GO {h:TMP} until the top browns.
Roast the RARE at {h:TMP}.
Get a pan going on {h:HT}.
Get the VES hot on {h:HT}.
Sweat the RARE over {h:HT}.
Work the MASS over {h:HT}.
MV the ONE on {h:LMH}.
MV the MASS with the MT on {h:LMH}.
Use the MT on {h:LMH}.
Keep the MT on {h:LMH} and pour in the FOOD.
KP the MASS {t:overnight}.
Leave the RARE on the rack {t:overnight}.
Let the ONE sit out {t:overnight}.
{t:Overnight} works too.
Everyone needs a minute.
A minute here, a minute there.
Scrub your 10-inch VES.
Put a N-inch tin on the rack.
Wash your 8x8 pan.
Your medium VES will do.
Stack N towels by the sink.
A dozen neighbors stopped by.
WHO grew up on this.
Pull up a chair.
WHO grew up at BIG Mill Road.
The store is at BIG Center Avenue.
Our place is number BIG on Third Street.'''.split('\n')
F=[f.replace(' (A1Z)','') for f in F]
B['THE']=['the'];K=sorted(B,key=len,reverse=True);R=re.compile(r'(?<![A-Za-z])('+'|'.join(K)+r')(?=s?(?![A-Za-z]))')
def fill(f,r):
    for _ in range(3):f=R.sub(lambda m:r.choice(B[m[1]]),f)
    return f[0].upper()+f[1:]
JOIN=P('while,and,but,so,because,since,though')
def make(n,r):
    O=[]
    for _ in range(n):
        L=[fill(r.choice(F),r) for _ in range(r.randint(1,5))]
        s=L[0]
        for q in L[1:]:                                  # half the time run two sentences into one, as people do
            if r.random()<.45:q=q if q[0]=='{' or re.match(r"I |[A-Z][a-z]+ (called|made|lives|gave|paid|still|likes|never|always|took|won|worked|found|wrote|drove|beat|gives|is|has|turned)",q) else q[0].lower()+q[1:];s=s[:-1]+(', ' if r.random()<.7 else ' ')+r.choice(JOIN)+' '+q
            else:s+=' '+q
        k=r.random()
        if k<.12:s=s.lower().replace('°f','f')
        elif k<.18:s=s.replace('.','').replace(',','')if not re.search(r'\d\.\d',s) else s
        O.append(s)
    return O
if __name__=='__main__':print('\n'.join(make(14,random.Random(1))))
