"""python3 trim.py in.npz out.npz MINUSE: a smaller table for the same network. Drops words whose spelling rule gives the same code as their ending, and fills
table entries that never came up (fewer than MINUSE times) in 60,000 practice lines with a neighbour's value, which packs smaller."""
import sys,random,re,numpy as np
import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/..',HERE+'/../tests']
import reader,d4,stories,frames,tablelines
T=reader.load(sys.argv[1]);K=int(sys.argv[3]);let=reader.let
OUTP=sys.argv[2];tr,_=d4.load();r=random.Random(0);N=int(sys.argv[4]);L=[t for t,_ in tr]+[l for f in('raw.txt','raw5.txt','raw6.txt','rawP.txt') for l in open(HERE+'/labels/'+f).read().split('\n')]+[d4.parse(l)[0] for l in stories.make(20000,r)+frames.make(15000,r)]+[t for t,_ in tablelines.make(35000,r)]
VO=[w for w in T['words'].tolist() if re.fullmatch("[a-z']+",w)]
def vary(t):                                             # lines cut anywhere, as a page wraps them, and with a few words swapped at random
    w=t.split(' ')
    if len(w)>7 and r.random()<.7:i=r.randrange(len(w)-5);w=w[i:i+r.randint(5,14)]
    return ' '.join(r.choice(VO) if r.random()<.06 else x for x in w)
L=list(dict.fromkeys(L));r.shuffle(L);L=L[:80000]+[vary(r.choice(L)) for _ in range(N)]
fw=np.zeros(T['fw'].shape,int);sy=np.zeros(T['sym'].shape,int);bk=np.zeros(T['bk'].shape,int);memo={}
for t in L:
    toks=[]
    for w,_,_ in reader.tokens(t):
        k=w if w in memo else None
        if k is None:memo[w]=reader.code(T,w)
        toks.append(memo[w])
    f=0;e=[]
    for c in toks:fw[f,c]+=1;f=T['fw'][f,c];sy[f,c]+=1;e.append(T['sym'][f,c])
    b=0
    for x in reversed(e):bk[b,x]+=1;b=T['bk'][b,x]
out={k:T[k] for k in('words','code','suffix','fw','sym','bk','out')};n=0
def fill(A,U):
    """entries (state down, code across): keep the used ones; an unused one copies the nearest used state above it"""
    A=A.copy();c=0
    for j in range(A.shape[1]):
        u=np.flatnonzero(U[:,j]>=max(K,1))
        if not len(u):A[:,j]=np.bincount(A[:,j]).argmax();continue
        q=np.searchsorted(u,np.arange(len(A)),side='right')-1;v=A[u[np.maximum(q,0)],j];c+=(v!=A[:,j]).sum();A[:,j]=v
    return A,c
if K:
    out['fw'],a=fill(T['fw'],fw);out['sym'],b=fill(T['sym'],sy);out['bk'],c=fill(T['bk'],bk);print('filled',a,b,c,'of',T['fw'].size,T['sym'].size,T['bk'].size,'used',(fw>=K).sum(),(sy>=K).sum(),(bk>=K).sum())
keep=[i for i,w in enumerate(T['words'].tolist()) if not(re.fullmatch("[a-z']+",w) and int(T['code'][i])==int(T['suffix'][27*let(w[-2] if len(w)>1 else "'")+let(w[-1])]))]
out['words'],out['code']=T['words'][keep],T['code'][keep];print(len(T['words']),'->',len(keep),'words')
np.savez_compressed(OUTP,**out)
