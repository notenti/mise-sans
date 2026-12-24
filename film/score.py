"""The typing: every keystroke, shaped by HarfBuzz in the real font. Writes score.js."""
import json,random,re
from shaper import shape,font,U
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
T=TTFont('../fonts/allo/MiseSans-Regular.ttf');GS=T.getGlyphSet();ORDER=T.getGlyphOrder()
NAMES=open('../fonts/allo/MiseSans-Regular.ttf.names').read().split('\n')
PIC=re.compile(r'clock\d+|hours\d+|night|thermo\d?|flame\d|(?:cup|tbsp|tsp)\d+')
random.seed(3);ev=[];M={};keys=[];t=0.;L=[''];row=0;car=0
def put(k=None):
    ev.append([round(t,3),list(L),row,car])
    if k:keys.append([round(t,3),k])
def typ(s,d=.062):
    global t,car,row
    for c in s:
        if c=='\n':L.insert(row+1,'');row+=1;car=0
        else:L[row]=L[row][:car]+c+L[row][car:];car+=1
        put('k');t+=d*random.uniform(.75,1.25)*(1.35 if c==' ' else 1)
def back(n,d=.045):
    global t,car,row
    for _ in range(n):
        if car==0:
            if row==0:break
            L.pop(row);row-=1;car=len(L[row])
        else:L[row]=L[row][:car-1]+L[row][car:];car-=1
        put('b');t+=d
def at(r,c):
    global row,car
    row=r;car=c;put()
def to(x):
    global t
    assert x>=t-.02,(x,t);t=x
def mark(n):M[n]=round(t,3)
def clear():
    global L,row,car
    L=[''];row=0;car=0;put()
put();to(.35);typ('Add 1 tbsp');mark('tbsp');typ('\nof butter.')
to(2.2);at(0,10);to(2.4);back(6);to(2.8);typ('3 cups',.07);mark('cups')
to(6.3);mark('s2');clear();to(7.3);typ('Cook over\nlow');typ(' heat',.03);mark('low')
to(9.2);at(1,3);to(9.3);back(3);typ('medium',.05);mark('med')
to(11.0);back(6);typ('high',.055);mark('high')
to(13.1);mark('s3');clear();to(13.25);typ('for 10 minutes.');mark('ten')
to(15.0);at(0,6);back(2);typ('20',.08);mark('twenty')
to(16.1);back(2);typ('45',.08);mark('forty')
to(17.2);at(0,14);back(10,.028);typ('4 hours',.05);mark('hours')
to(20.1);mark('rew');at(0,12);back(12,.075);mark('clean');clear()
to(21.35);typ('Feeds 350');typ(' people.',.035);typ('\n');to(22.7);typ('Bake at 350°F.');mark('bake')
to(25.8);mark('s5');clear();to(26.3);typ('Chill\novernight.');mark('night')
to(29.5);mark('melt');to(34.6);mark('fin')
runs={};paths={}
def run(s):
    if s in runs:return
    if not s:runs[s]={'g':[],'c':[0]};return
    r,x=shape(s);out=[]
    if s[0] in 'lmh':                                    # the second half of "Cook over / low heat" is read with the first, as one sentence
        p='Cook over ';q,X=shape(p+s);x0=min(v[2] for v in q if v[1]>=len(p));r=[(g,c-len(p),v-x0,w) for g,c,v,w in q if c>=len(p)];x=X-x0
    for g,cl,gx,adv in r:
        i=int(g[3:]) if g.startswith('gid') else font.get_nominal_glyph(0) or 0
        n=NAMES[i]
        if n not in paths:
            p=SVGPathPen(GS);GS[ORDER[i]].draw(p);paths[n]=p.getCommands()
        if paths[n]:out.append([n,cl,round(gx/U,4),1 if PIC.fullmatch(n) else 0])
    # where the caret stands after each letter
    c=[0]*(len(s)+1);c[len(s)]=x/U
    first={}
    for g,cl,gx,adv in r:first.setdefault(cl,gx/U)
    last=x/U
    for i in range(len(s)-1,-1,-1):
        last=first.get(i,last);c[i]=last
    runs[s]={'g':out,'c':[round(v,4) for v in c]}
for _,l,_,_ in ev:
    for s in l:run(s)
for s in('Mise Sans','A font that reads recipes.'):run(s)
for s in('Add 1 tbsp','Add 3 cups','low heat','medium heat','high heat','for 10 minutes.','for 20 minutes.','for 45 minutes.','for 4 hours.','Feeds 350 people.','Bake at 350°F.','overnight.'):print(s,runs[s]['c'][-1],[g[0] for g in runs[s]['g'] if g[3]],[g[0] for g in runs[s]['g']][-3:])
json.dump({'M':M,'keys':keys},open('meta.json','w'));print(M)
open('score.js','w').write('const SCORE='+json.dumps({'U':U,'ev':ev,'runs':runs,'paths':paths,'M':M},separators=(',',':')))
