"""What picture a marked phrase should get, worked out here on its own, separately from the font, so the two can be compared."""
import re
W={w:i for i,w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}|{'twenty':20,'thirty':30,'forty':40,'fifty':50,'sixty':60,'seventy':70,'eighty':80,'ninety':90}
V={'½':.5,'¼':.25,'¾':.75,'⅓':1/3,'⅔':2/3,'⅛':.125,'⅜':.375,'⅝':.625,'⅞':.875}
def number(p):
    """the first amount in the phrase"""
    q=re.sub(r'^(another|at least|up to|about|the remaining|just|only|a full|a good|every)\s+','',p);q=re.sub(r'^(another|at least|up to|about)\s+','',q)
    m=re.match(r'(\d+)[ ](\d)/(\d)|(\d)/(\d)|(\d+)? ?([½¼¾⅓⅔⅛⅜⅝⅞])|(\d{1,3}(?:,\d{3})+|\d*[.,]\d+|\d+)',q)
    if m:
        if m[1]:return int(m[1])+int(m[2])/int(m[3])
        if m[4]:return int(m[4])/int(m[5])
        if m[7]:return int(m[6] or 0)+V[m[7]]
        return float(m[8].replace(',','') if re.fullmatch(r'\d{1,3}(,\d{3})+',m[8]) else m[8].replace(',','.'))
    if re.match(r'half an? |half hour|a half |one half ',q):return .5
    if re.match(r'three[- ]quarters? of an? ',q):return .75
    if re.match(r'(a|one) quarter ',q):return .25
    if re.match(r'(a|one) third of a ',q):return 1/3
    if re.match(r'two[- ]thirds of a ',q):return 2/3
    if re.match(r'an? (\w+ )and a half',q):return 1.5
    m=re.match(r'(\d+|[a-z]+) and (?:a|one)[- ]half ',q)
    if m and (m[1].isdigit() or m[1] in W):return (int(m[1]) if m[1].isdigit() else W[m[1]])+.5
    if re.match(r'a couple( of)? ',q):return 2
    if re.match(r'a few ',q):return 3
    if q.startswith('several '):return 5
    m=re.match(r'([a-z]+)(?:-([a-z]+))?',q)
    if m and m[1] in W:return W[m[1]]+(W.get(m[2],0) if m[2] else 0)
    if re.match(r'(an?|all) ',q) or p.startswith(('a full','a good')):return 1
FR={1/8:'18',1/4:'14',1/3:'13',1/2:'12',2/3:'23',3/4:'34',**{i/10:'0%d'%i for i in (1,2,3,4,6,7,8,9)}}      # the drawings there are, by how full
def kit(u,n):
    w=int(n);f=round(n-w,6);k=FR[min(FR,key=lambda x:abs(x-f))] if f>=.05 or f and not w else None
    if w+bool(k)>4 or not w and not k:return [u+'1']
    return [u+'1']*w+([u+k] if k else [])
def expect(p,kind,where=None):
    """-> list of picture names; oven and thermo without their level"""
    raw=p;p=p.lower().replace('‑','-').replace('–','-').strip();n=number(p);g=lambda r:re.search(r,p)
    if kind=='t':
        if 'overnight' in p:return ['night'] if p in('overnight',) else None
        if n is None:return None
        if g(r'\d ?s\b|sec'):u='s'
        else:
            m=re.search(r'hours?|hrs?\b|(?<=[\d ½¼¾])h(?=\d|\b)|min|(?<=\d) ?m\b|days?|\dd\b|\d d\b|weeks?|wks?|months?|fortnight|nights?',p);u=m and m[0].strip()
        if not u:return None
        if u=='s':return ['clock1'] if not g(r'min') else None
        if u[0]=='h':
            if 0<n<1:return ['clock%d'%max(1,round(n*60))]
            z=re.search(r'h(?:(?:ou)?rs?)?\.? ?(?:and )?(\d\d?) ?(?:m|$)',p)          # 1 hour 45 minutes
            if z:n=int(n)+int(z[1])/60
            q=int(n*4+.5)/4;return ['hours'+(('%g'%q).replace('.','') if q<11 else '%d'%min(12,int(n)))]
        if u.startswith('min') or u=='m':return ['clock%d'%max(1,min(60,int(n)))] if n<68 else ['hours4'] if n>199 else ['hours'+('%g'%(int(n/15+.5)/4)).replace('.','')]
        if u.startswith('w'):return ['cal7' if n==1 else 'cal8']
        if u.startswith(('mo','fo')):return ['cal8']
        return ['cal%d'%min(8,int(n))]
    if kind=='m':
        m=g(r'medium[- ]low|medium[- ]high|medium|low|high|full|half');d=g(r'speed (\d+)|(\d+) ?%');v=None
        if d:v=max(1,min(5,(int(d[1])+1)//2)) if d[1] else 3
        return ['dial%d'%(v or {'low':1,'medium-low':2,'medium':3,'half':3,'medium-high':4,'high':5,'full':5}[m[0].replace(' ','-')])] if d or m else None
    if kind=='h':
        if where=='machine' or g(r'speed|setting|pressure|power'):return expect(raw,'m')
        if g('room'):return ['thermo']
        if g('broil'):return ['broil']
        if g('oven'):return ['thermo']
        if g(r'speed|setting|pressure|boil|simmer|room|psi') or where=='machine':return []
        if g(r'\d|hundred|gas mark'):return [where or 'temp']
        m=re.search(r'medium[- ]low|medium[- ]high|medium|low|high',p);return [{'medium-low':'flame2','medium-high':'flame4','medium':'flame3','low':'flame1','high':'flame5'}[m[0].replace(' ','-')]] if m else []
    if kind=='a':
        if n is None:return []
        if g(r'cup') or re.search(r'[\d½¼¾⅓⅔⅛⅜⅝⅞] ?c\b',raw):return kit('cup',n)
        if g(r'tbsp|tablespoon') or re.search(r'[\d½¼¾⅓⅔⅛⅜⅝⅞] ?T\b',raw):return kit('tbsp',n)
        if g(r'tsp|teaspoon') or re.search(r'[\d½¼¾⅓⅔⅛⅜⅝⅞] ?t\b',raw):return kit('tsp',n)
        if g(r'\bpints?\b|\bpts?\b'):return kit('pint',n)
        if g(r'quarts?\b|\bqts?\b'):return kit('quart',n)
        if g(r'\bgal(lons?|s)?\b'):return kit('gal',n)
        if g(r'\bsticks?\b'):return kit('stick',n)
        for r_,q_ in ((r'\b(can|tin)s?\b','can'),(r'\bjars?\b','jar'),(r'\b(packets?|packages?|pkgs?|envelopes?|sachets?)\b','packet'),(r'pinch','grain4'),(r'\bdash','grain6'),(r'smidg','grain2'),(r'\bdrops?\b','drop1'),(r'splash|drizzle|glug|squeeze','drop3'),(r'fl\.? ?oz|fluid|(?<=[\d ])(ml|l|dl|cl)\b|lit(er|re)','beaker'),(r'(?<=[\d½¼¾ -])(oz|lbs?|k?g|gr|gms?)\b|ounce|pound|gram|kilo','scale')):
            if g(r_):return [q_]
    return []
