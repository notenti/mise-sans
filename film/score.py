"""The typing: every line, keystroke by keystroke, shaped by HarfBuzz in the real font. Writes score.js and meta.json."""
import json,random,re
from shaper import shape,U
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
F='../fonts/allo/MiseSans-Regular.ttf'
T=TTFont(F);GS=T.getGlyphSet();ORDER=T.getGlyphOrder();NAMES=open(F+'.names').read().split('\n')
PIC=re.compile(r'clock\d+|hours\d+|night|thermo\d?|flame\d|dial\d|grain\d|cal\d|(?:cup|tbsp|tsp|stick)\d+')
random.seed(5);paths={};box={};keys=[];LN={};M={}
def path(n):
    if n not in paths:
        g=ORDER[NAMES.index(n)];p=SVGPathPen(GS);GS[g].draw(p);paths[n]=p.getCommands();b=BoundsPen(GS);GS[g].draw(b)
        if b.bounds and PIC.fullmatch(n):box[n]=[round(v/U,4) for v in b.bounds]
def run(s,pre=''):
    if not s:return {'g':[],'c':[0],'w':0}
    r,x=shape(pre+s);k=len(pre);x0=min(v[2] for v in r if v[1]>=k);r=[(g,c-k,v-x0,w) for g,c,v,w in r if c>=k];x-=x0
    out=[];first={}
    for g,cl,gx,adv in r:
        n=NAMES[int(g[3:])] if g.startswith('gid') else NAMES[0];path(n);first.setdefault(cl,gx/U)
        if paths[n]:out.append([n,cl,round(gx/U,4),1 if PIC.fullmatch(n) else 0,round(adv/U,4)])
    c=[0]*(len(s)+1);last=c[-1]=x/U
    for i in range(len(s)-1,-1,-1):last=first.get(i,last);c[i]=last
    return {'g':out,'c':[round(v,4) for v in c],'w':round(x/U,4)}
FAST={'th','he','in','er','re','es','ou','st','te','ea','ee','on','at','nu'}
class Typed:
    """One line in an editor. d is the typist's average gap between keys; the real gaps wander the way a person's do."""
    def __init__(s,name,at,d=.08,pre=''):s.n=name;s.pre=pre;s.d=d;s.L='';s.car=0;s.sel=-1;s.ev=[];s.runs={};LN[name]=s;s.t=at-.45;s.put();s.t=at
    def put(s,k=None):
        s.ev.append([round(s.t,3),s.L,s.car,s.sel]);s.runs.setdefault(s.L,run(s.L,s.pre))
        if k:keys.append([round(s.t,3),k])
    def to(s,x):assert x>=s.t-.03,(s.n,x,s.t);s.t=x;return s
    def wait(s,x):s.t+=x;return s
    def typ(s,x,k=1):
        for i,c in enumerate(x):
            if s.sel>=0:a,b=sorted((s.sel,s.car));s.L=s.L[:a]+s.L[b:];s.car=a;s.sel=-1
            s.L=s.L[:s.car]+c+s.L[s.car:];s.car+=1;s.put(' ' if c==' ' else 'k');n=x[i+1:i+2]
            g=s.d*k*random.lognormvariate(0,.24)*(.72 if c+n in FAST else .8 if c==n else 1.45 if n in '0123456789°' and n else 1.25 if c==' ' else .9 if n==' ' else 1.02)
            s.t+=max(.035,g)
        return s
    def back(s,n,d=.085):
        for _ in range(n):s.L=s.L[:s.car-1]+s.L[s.car:];s.car-=1;s.put('b');s.t+=d*random.uniform(.85,1.15)
        return s
    def wordback(s):                                     # option and delete: a word at a time
        a=s.L[:s.car].rstrip();a=a.rfind(' ')+1;s.L=s.L[:a]+s.L[s.car:];s.car=a;s.put('b');s.t+=.13;return s
    def hop(s,c,d=.13,sel=False):                        # an arrow key; with shift it selects
        if sel and s.sel<0:s.sel=s.car
        if not sel:s.sel=-1
        s.car=c;s.put('a');s.t+=d*random.uniform(.9,1.1);return s
    def mark(s,n):M[n]=round(s.ev[-1][0],3);return s
# scene starts sit on a 120 bpm grid
S=dict(salt=0,cups=3,pan=6,fire=9.5,mix=12.5,oven=18,clock=20.5,sun=27.5,page=31.5,moon=38,title=41.25,fin=45.25);M.update(S)
Typed('salt',.3,.088).typ('Just a pinch').mark('pinch').typ('.')
a=Typed('cups',3.12,.072).typ('Add 1 cup').mark('one');a.to(max(4.2,a.t+.25)).hop(6,.12).hop(5,.11).hop(4,.17,True).typ('3').mark('three').hop(9,.12).typ('s')
Typed('pan',6.2,.064).typ('Melt one stick').mark('stick').typ(' of butter in a wide pan.')
a=Typed('fire',9.72,.085,'Cook over ').typ('low').mark('low').typ(' heat').mark('lowd').to(10.8).hop(4).hop(3).hop(0,.2,True).typ('high').mark('high')
a=Typed('mix',12.72,.075).typ('Beat on low').to(13.85).back(3,.08).wait(.05).typ('high').mark('fast').typ(' speed')
Typed('oven',18.15,.072).typ('Bake at 350').mark('bake').typ('°F.')
a=Typed('clock',20.72,.072).typ('for 10 minutes').mark('m10').to(22.2).hop(7).hop(6).back(1).typ('5').mark('m15')
a.to(22.92).hop(5,.09,True).hop(4,.17,True).typ('20').mark('m20').to(23.67).hop(5,.09,True).hop(4,.17,True).typ('45').mark('m45').to(24.7).hop(14,.16).wordback().wordback().wait(.04).typ('4 hours').mark('hours')
Typed('sun',27.65,.072).typ('Let it rest for 3 days.').mark('days')
Typed('moon',38.45,.1).typ('Ovre',.9).wait(.2).back(2,.12).wait(.05).typ('ernight').mark('night').typ('.')
for n,s in(('mise','Mise Sans'),('mise1','Mıse Sans'),('tag','A font that reads recipes.')):x=Typed(n,0);x.L=s;x.car=len(s);x.put()
# the page: read line by line, the way a browser hands lines to a font. | marks where the ball lands, one eighth note each
PAGE=['Whisk |3 cups |flour, |2 tbsp |sugar','and |1 tsp |salt. |Melt in |1 stick |of butter','over |low heat. |Stir, pour and','bake at |350°F |for |45 minutes.','Rest for |1 hour, |then chill |overnight.']
t=S['page']+.75;pg=[];keys.append([S['page']+.5,'w'])   # the ball lands on the font's name first
for l in PAGE:
    s=l.replace('|','');r=run(s);i=0;h=[]
    for w in l.split('|'):h.append([round(t,3),i]);keys.append([round(t,3),'w']);i+=len(w);t+=.25
    pg.append({**r,'hops':h,'s':s});print(s,r['w'],[g[0] for g in r['g'] if g[3]])
# the recipe in the opening, wrapped the way a word processor wraps it
DOC=[(64,'Tomato soup'),(46,'Melt 2 tbsp butter in a pot over medium heat.'),(46,'Add 1 onion and cook for 10 minutes, until soft.'),(46,'Add 3 cups of stock. Simmer over low heat for 20 minutes, then stir in 1 tsp salt.'),(46,'Serve hot, or chill overnight.')];DW=1100
doc=[]
for size,p in DOC:
    L=[];cur=''
    for w in p.split(' '):
        n=(cur+' '+w).strip()
        if cur and run(n)['w']*size>DW:L.append(cur);cur=w
        else:cur=n
    L.append(cur);doc.append({'s':p,'size':size,'lines':[{**run(l),'s':l} for l in L]});print(L,[[g[0] for g in run(l)['g'] if g[3]] for l in L])
M['ballend']=round(t-.25,3)
for ch in 'iı':
    n=NAMES[int(shape(ch)[0][0][0][3:])];b=BoundsPen(GS);GS[ORDER[NAMES.index(n)]].draw(b);box['i' if ch=='i' else 'j']=[v/U for v in b.bounds]
print(M,box['i'],box['j'],'')
for n,l in LN.items():
    p=None
    for tt,s,*_ in l.ev:
        q=[g[0] for g in l.runs[s]['g'] if g[3]]
        if q!=p:print(n,tt,repr(s),q,l.runs[s]['w'])
        p=q
json.dump({'M':M,'keys':sorted(keys)},open('meta.json','w'))
open('score.js','w').write('const LN='+json.dumps({n:{'ev':l.ev,'runs':l.runs} for n,l in LN.items()})+',PAGE='+json.dumps(pg)+',DOC='+json.dumps(doc)+',DW='+str(DW)+',PATHS='+json.dumps(paths)+',BOX='+json.dumps(box)+',M='+json.dumps(M)+',U='+str(U))

for n,l in LN.items():print(n,l.ev[min(1,len(l.ev)-1)][0],l.ev[-1][0],repr(l.ev[-1][1]))
