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
class Typed:
    def __init__(s,name,pre=''):s.n=name;s.pre=pre;s.L='';s.car=0;s.ev=[];s.runs={};LN[name]=s
    def put(s,k=None):
        s.ev.append([round(s.t,3),s.L,s.car]);s.runs.setdefault(s.L,run(s.L,s.pre))
        if k:keys.append([round(s.t,3),k])
    def to(s,x):s.t=x if not hasattr(s,'t') else max(s.t,x);return s
    def typ(s,x,d=.055):
        for c in x:s.L=s.L[:s.car]+c+s.L[s.car:];s.car+=1;s.put('k');s.t+=d*random.uniform(.8,1.2)
        return s
    def word(s,x,k='w'):s.L=s.L[:s.car]+x+s.L[s.car:];s.car+=len(x);s.put(k);return s
    def back(s,n,d=.045):
        for _ in range(n):s.L=s.L[:s.car-1]+s.L[s.car:];s.car-=1;s.put('b');s.t+=d
        return s
    def at(s,c):s.car=c;s.put();return s
    def mark(s,n):M[n]=round(s.t,3);return s
# scene starts sit on a 120 bpm grid
S=dict(salt=0,cups=3,pan=6,fire=9.5,mix=12.5,oven=18,clock=20.5,sun=27.5,page=31.5,moon=38,title=41.25,fin=45.25);M.update(S)
a=Typed('salt').to(.35).typ('Just a pinc',.06).typ('h').mark('pinch').typ('.')
a=Typed('cups').to(3.2).typ('Add 1 cup').mark('one').to(4.35).at(5).back(1).typ('3',.08).at(9).typ('s').mark('three')
a=Typed('pan')
for i,w in enumerate(['Melt ','1 stick ','of ','butter ','in ','a ','wide ','pan.']):a.to(6.25+[0,.25,.5,.75,1.25,1.5,1.75,2.][i]).word(w)
M['stick']=6.5
a=Typed('fire','Cook over ').to(9.75).typ('low heat',.05).mark('lowd').to(10.75).at(3).back(3).typ('high',.05).mark('high')
M['low']=9.9
a=Typed('mix').to(12.75).typ('Beat on low speed',.04).to(13.8).at(11).back(3,.04).typ('high',.045).mark('fast')
a=Typed('oven').to(18.2).typ('Bake at 350',.05).mark('bake').typ('°F.',.05)
a=Typed('clock').to(20.75).typ('for 10 minutes',.055).mark('m10')
for n,x in (('15',22.),('20',22.75),('45',23.5)):
    a.to(x).at(6)
    if n=='15':a.back(1).typ('5',.05)
    else:a.back(2).typ(n,.05)
    a.mark('m'+n)
a.to(24.75).at(14).back(10,.022).typ('4 hours',.05).mark('hours')
a=Typed('sun').to(27.75).typ('Let it rest for 3 days.',.05).mark('days')
a=Typed('moon').to(38.55).typ('Overnight',.09).mark('night').typ('.')
for n,s in(('mise','Mise Sans'),('mise1','Mıse Sans'),('tag','A font that reads recipes.')):x=Typed(n);x.t=0;x.word(s,None)
# the page: read line by line, the way a browser hands lines to a font. | marks where the ball lands, one eighth note each
PAGE=['Whisk |3 cups |flour, |2 tbsp |sugar','and |1 tsp |salt. |Melt in |1 stick |of butter','over |low heat. |Stir, |pour and','bake at |350°F |for |45 minutes.','Rest for |1 hour, |then chill |overnight.']
t=S['page']+.5;pg=[]
for l in PAGE:
    s=l.replace('|','');r=run(s);i=0;h=[]
    for w in l.split('|'):h.append([round(t,3),i]);keys.append([round(t,3),'w']);i+=len(w);t+=.25
    pg.append({**r,'hops':h,'s':s});print(s,r['w'],[g[0] for g in r['g'] if g[3]])
M['ballend']=round(t-.25,3)
for ch in 'iı':
    n=NAMES[int(shape(ch)[0][0][0][3:])];b=BoundsPen(GS);GS[ORDER[NAMES.index(n)]].draw(b);box['i' if ch=='i' else 'j']=[v/U for v in b.bounds]
print(M,box['i'],box['j'],LN['mise1'].runs['Mıse Sans']['g'][:3])
for n,l in LN.items():
    p=None
    for tt,s,_ in l.ev:
        q=[g[0] for g in l.runs[s]['g'] if g[3]]
        if q!=p:print(n,tt,repr(s),q,l.runs[s]['w'])
        p=q
json.dump({'M':M,'keys':sorted(keys)},open('meta.json','w'))
open('score.js','w').write('const LN='+json.dumps({n:{'ev':l.ev,'runs':l.runs} for n,l in LN.items()})+',PAGE='+json.dumps(pg)+',PATHS='+json.dumps(paths)+',BOX='+json.dumps(box)+',M='+json.dumps(M)+',U='+str(U))
