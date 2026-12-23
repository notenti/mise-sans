"""python3 typing_test.py <font.ttf>: every test line replayed key by key. How often does a glyph flash wrong or vanish while you type, and how soon does a finished phrase settle?"""
import sys,json,re,os
import shaping as R
from multiprocessing import Pool
fam=lambda n:re.sub(r'\d+$','',n)
def st(t):
    o,q=R.look(t);p={}
    for a,n in q:p.setdefault(a,[]).append(n)
    return o,{k:tuple(v) for k,v in p.items()}
def one(x):
    g,t,P=x;S=[st(t[:n]) for n in range(1,len(t)+1)];F,Q=S[-1];r=dict(t=t,keys=len(t),flash=0,wait=0,done=0,right=0,stray=0,ev=[])
    prev={}
    for n,(o,p) in enumerate(S,1):
        for a in prev:
            if a not in p or {fam(z) for z in p[a]}!={fam(z) for z in prev[a]}:r['flash']+=1;r['ev'].append((t[:n][-22:],prev[a],p.get(a)))
        prev=p
    for a,b,c in P:
        for n in range(b,len(t)+1):
            o,p=S[n-1];r['done']+=1;ok=all(o[i]==F[i] for i in range(a,b) if t[i].isalnum()) and {k:v for k,v in p.items() if a<=k<b}=={k:v for k,v in Q.items() if a<=k<b};r['right']+=ok
    for m in re.finditer(r"[A-Za-z’']+",t):                 # ordinary words that light up, at the cursor or after it
        for n in range(m.start()+1,len(t)+1):
            i=range(m.start(),min(m.end(),n))
            if not any(F[j] for j in range(*m.span())) and any(S[n-1][0][j] for j in i):r['stray']+=1
    return r
if __name__=='__main__':
    L=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/lines.json'));R.init(sys.argv[1])
    with Pool(4,R.init,(sys.argv[1],)) as q:O=q.map(one,L,chunksize=20)
    for s,q in (('should highlight',[o for o,l in zip(O,L) if l[2]]),('should stay plain',[o for o,l in zip(O,L) if not l[2]])):
        f=lambda k:sum(o[k] for o in q);print(f"{s}: {len(q)} lines, {f('keys')} keys; glyph changes its mind {f('flash')} times ({f('flash')/len(q):.2f} a line), in {sum(o['flash']>0 for o in q)} lines; ordinary word lit for {f('stray')} keys ({f('stray')/f('keys'):.1%})"+(f"; finished phrases settled {f('right')/f('done'):.1%} of the time" if f('done') else ''))
