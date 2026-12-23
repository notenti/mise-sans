"""python3 lines_test.py <font.ttf> [out.json]: every test line through the font, as typed. A line passes only when exactly the right words are bold
and no clock, flame, oven or thermometer is drawn on the wrong thing."""
import sys,json,re,collections,os
HERE=os.path.dirname(os.path.abspath(__file__));A=sys.argv
import shaping as R
from expect import expect
R.init(A[1]);G=collections.OrderedDict();PC=[0,[]];out=[]
FORG=set('another at least up to about just and a an'.split())
for g,t,P in json.load(open(HERE+'/lines.json')):
    k,p=R.look(t);w=[0]*len(t);K=[0]*len(t)
    for a,b,c in P:w[a:b]=[1]*(b-a);K[a:b]=[c]*(b-a)
    miss=[];bad=[]
    for m in re.finditer(r"[A-Za-z’']+|\d+|[½¼¾⅓⅔⅛]",t):
        a,b=m.span();on=any(k[a:b]) if not w[a] else all(k[u] for u in range(a,b) if t[u].isalnum())
        near=a and any(w[max(0,a-6):a]) or any(w[b:b+6])
        if w[a] and not on and not(m[0].lower() in FORG):miss.append((a,b))
        if not w[a] and on and not(m[0].lower() in FORG|{'heat','speed','thick','thickness','setting','more','degrees'} and near):bad.append((a,b))
    got=[(c,re.sub(r'(oven|thermo)\d?$',r'\1',n)) for c,n in p];pic=[];where={'Oven temperatures':'thermo','Inside temperatures':'thermo','Machine settings':'machine'}.get(g)
    for a,b,c in P:
        w_=where
        if c=='h' and not w_ and not g.startswith('Stove'):w_='thermo'
        e=expect(t[a:b],c,w_) if not(c=='a' and t[max(0,a-1):a]=='(' and any(y in(a-2,a-3) for _,y,_ in P)) else [];h=[n for i,n in got if a<=i<b]
        if e is None or e==h or c=='h' and e and e[0].startswith('flame') and re.search(r'mixer|mixing|beat|whip|knead|paddle|blend',t[max(0,a-60):b]) and not h:continue
        pic.append((a,b,e,h))
    pic+=[(i,i+1,[],[n]) for i,n in got if not any(a<=i<b for a,b,_ in P)]
    ok=not(miss or bad or pic)
    G.setdefault(g,[0,0]);G[g][0]+=ok;G[g][1]+=1;PC[0]+=bool(pic) and not(miss or bad);PC[1].append((t,pic));out.append([g,t,int(ok),miss,bad,bool(P),[(a,b) for a,b,_,_ in pic]])
for s,q in(('positive',True),('negative',False)):
    z=[x for x in out if x[5]==q];print(s,sum(x[2] for x in z),'of',len(z),f'{sum(x[2] for x in z)/len(z):.1%}')
print('; '.join(f'{g} {a}/{n}' for g,(a,n) in G.items()))
print('lines where only the glyph is wrong',PC[0])
if len(A)>2:json.dump(PC[1],open(A[2]+'.pics','w'),ensure_ascii=False)
if len(A)>2:json.dump(out,open(A[2],'w'),ensure_ascii=False)
