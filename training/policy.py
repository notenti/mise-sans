"""The 2026-12-23 terms table as label changes: older practice lines were labelled before the table existed, so bring them in line with it.
Works on (text, one label per character). Used on practice and test labels only; none of this is in the font."""
import re
NW='one|two|three|four|five|six|seven|eight|nine|ten|twelve|a dozen|half a dozen'
F=r'(?:\d+[ -])?\d/\d|\d*[½¼¾⅓⅔⅛]|\d+(?:\.\d+)?';R=rf'(?:{F})(?:\s?(?:-|–|to|or)\s?(?:{F}))?'
N=rf'(?:{R}|a few|several|a couple(?: of)?|another|{NW}|half an?|a half|an?)';ADJ=r'(?:(?:small|medium|large|big|good|generous|extra-large|little|tiny|heaping|full|quick|light|fresh|thin|thick|whole)[ -])?'
V='pinch(?:es)?|dash(?:es)?|smidgens?|smidge|splash(?:es)?|drizzles?|glugs?|squeezes?|handfuls?|knobs?|pats?|dollops?|drops?|sprinkles?|sprinkling|grinds?|cranks?|shakes?|spoonfuls?|ladles?|ladlefuls?|scoops?|nubs?|teacups?|mugs?|gills?|wineglass(?:es)?|jiggers?|shots?|dessertspoons?'
C='cloves?|stalks?|ribs?|sprigs?|leaves|heads?|bunch(?:es)?|ears?|bulbs?|slices?|pieces?|sheets?|fillets?|strips?|cans?|tins?|jars?|bottles?|box(?:es)?|bags?|packets?|packages?|pkgs?|envelopes?|sachets?|cartons?|cubes?|blocks?|loaf|loaves|wedges?|racks?|balls?|parts?|sticks?|bay leaves|portions?|segments?|spears?|links?|patties|patty|knobs?|tubs?|containers?'
U=r'cups?|c\.?|tbsps?|tbs|tbl|tablespoons?|teaspoons?|tsps?|gallons?|gals?|fl\.? ?oz|fluid ounces?|pints?|pts?|quarts?|qts?|ounces?|oz|pounds?|lbs?|grams?|gr|gms?|g|kg|kilos?|kilograms?|ml|mls|m?ill?ilit(?:er|re)s?|lit(?:er|re)s?|l|dl|decilit(?:er|re)s?|cl|dsp'
M='heaping|heaped|rounded|level|scant|generous|packed|full|good|lightly packed|firmly packed|fluid'
NOTOF=r'(?!parchment|foil|paper|plastic|pie\b|cake\b|advice|us\b|my\b|our\b|friends|people|guests|cloth|kitchen|history|wax|bread for)'
VES=r'(?:round |square |rectangular |deep |metal |glass |nonstick |cast[- ]iron |heavy |large |greased |oven-?proof |springform |loaf |cake |pie |tart |bundt |tube |baking |sheet |sauté |frying |sauce|muffin |roasting |casserole |gratin |stock|soup )*(?:pan|pans|pot|pots|tin|tins|skillets?|dish(?:es)?|plates?|casseroles?|saucepans?|ovens?|baskets?|moulds?|molds?|ramekins?|bowls?|cookers?|baking)\b'
I=re.I
RULES=[(re.compile(p,I),c,g) for p,c,g in [
 (rf'\b(?:in|into|with) ((?:{R}|{NW}) (?:equal )?(?:batches|additions|parts|portions|stages|goes|rounds))\b',1,1),
 (rf'(?<![\w.])((?:{R}|{NW}|a few|several)(?: more| or \w+)* times)\b(?! (?:as|a|the|out|zone|table)\b)',1,1),
 (r'\b(twice)\b(?! (?:as|a|the|about|on|in|for|his|her|before)\b)',1,1),
 (rf'(?<![\w$.])(\d+(?:\.\d+)?(?:\s?[x×]\s?\d+(?:\.\d+)?){{1,2}}(?:[ -]?(?:inch(?:es)?|in\.|cm|"))?)',4,1),
 (rf'(?<![\w.])((?:{F})(?:-?\s?(?:to|or|-|–)\s?(?:{F}))?[- ]?(?:inch|in\.|cm|"|quart|qt|cup|lit(?:er|re)|l|lb|pound)(?: (?:round|square))?)(?=[- ]{VES})',4,1),
 (r'\b((?:bite|pea|walnut|thumb|golf[- ]ball|marble|egg|coin|matchstick|almond|hazelnut|cherry|palm|fist)[- ]sized?)\b',4,1),
 (r'(?<!\w)(\d+(?: ?%| percent) power|(?:half|full|high|medium|low|medium-high) power|\d+ psi)\b',8,1),
 (r'\b((?:in)?direct heat)\b',3,1),(r'\bin (a (?:very |moderately )?(?:slow|moderate|hot|low|cool|warm) oven)\b',3,1),
 (rf'(?<![\w$.])((?:{R}|{NW}|an?|half an?) (?:(?:{M}) )+(?:{U}))\b',1,1),
]]
VAG=re.compile(rf"(?<![\w$.'’])({N} {ADJ}(?:{V}))\b(?= of\b|[.,;)]| (?:salt|sugar|pepper|cayenne|nutmeg|butter|oil|water|milk|parsley|\w+ (?:salt|pepper)))",I)
VAGN=re.compile(rf"(?<![\w$.])((?:{R}|{NW}|a few|several|a couple(?: of)?) {ADJ}(?:{V}))\b",I)
CNT=re.compile(rf"(?<![\w$.])((?:{R}|{NW}|half an?|a few|several) {ADJ}(?:\([^)]{{1,18}}\) |{R}[- ](?:oz|ounce|g|gram|lb|pound)\.? )?(?:{C}))\b",I)
ONEOF=re.compile(rf"\b(an? {ADJ}(?:{C}|gallon|quart|pint|pound|kilo|liter|litre|teacup|gill|mug))\b(?= of {NOTOF}[a-z])",I)
UNIT=re.compile(rf'(?<![\w$.])({R} ?(?:{U}))(?![\w])')
def fix(t,lab):
    lab=list(lab);q=t.replace('\xa0',' ').replace('‑','-').replace('’',"'")
    def put(a,b,c,only=(0,)):
        if any(lab[i] not in(0,1,4,5) and c in(1,4) for i in range(a,b)):return      # never over a time or a temperature
        lab[a:b]=[c]*(b-a)
    for m in CNT.finditer(q):                             # "2 stalks": the count was already bold, so its noun is too
        if lab[m.start(1)]==1:put(*m.span(1),1)
    for m in UNIT.finditer(q):
        if lab[m.start(1)]==1:put(*m.span(1),1)
    for r in(VAG,VAGN,ONEOF):
        for m in r.finditer(q):put(*m.span(1),1)
    for r,c,g in RULES:
        for m in r.finditer(q):
            if c in(3,8):lab[m.start(g):m.end(g)]=[c]*(m.end(g)-m.start(g))
            else:put(*m.span(g),c)
    return t,lab
