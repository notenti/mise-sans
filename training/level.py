"""The second, tiny network: does a heat level belong to a stove or to a machine, or can't the line tell? The first network has already decided what is bold.
python3 level.py STEPS OUT.npz [SEED]     trains from nothing in about four minutes and writes the font's tables"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import x as X,d4,frames,stories,policy,tablelines
from x import *
X.C=4                                                     # leave alone, stove, machine, can't tell
SMALL="over to on at the a and or then with it back up down until for in of all way while still from off into".split()
VOC=['<other>','#1','#2','#3','½','-',*'.,;:()°/',"'"]+sorted(FIRE|GEAR|LEVEL|set(SMALL))
def answers(x,y):
    """1 stove, 2 machine, 3 can't tell on the words of a level; 0 everywhere else"""
    y=unsure(x,y);z=[0]*len(y);i=0
    while i<len(y):
        j=i
        while j<len(y) and y[j]==y[i]:j+=1
        if y[i] in(3,8,9) and any(w in LEVEL for w in x[i:j]) and not any(w[0] in '#½' for w in x[i:j]):z[i:j]=[{3:1,8:2,9:3}[y[i]]]*(j-i)
        i=j
    return z
def about(x):
    """what the sentence has spoken of so far: nothing (0), a stove (1), a machine (2). Training asks the forward memory this directly; without that it hardly learns to keep it."""
    z=[];k=0
    for w in x:k=0 if w in '.;' else 1 if w in FIRE else 2 if w in GEAR else k;z.append(k)
    return z
def tables(net,p,cfg):
    bits=lambda b:jnp.array([[1. if i>>j&1 else -1. for j in range(b)] for i in range(2**b)]);idx=lambda v:np.array(((v>0)*(2**jnp.arange(v.shape[-1]))).sum(-1)).astype(np.int16)
    W,F,E,B=(bits(cfg[k]) for k in 'WFEB');r=lambda a,b:jnp.broadcast_to(a,(len(b),a.shape[-1]));code=idx(net.code(p,jnp.arange(len(VOC)),jnp.zeros(len(VOC),int),1.))
    keep=[i for i,w in enumerate(VOC) if not w[0].isalpha() or code[i]!=code[0]]      # a word that means nothing here needs no spelling rule
    return dict(words=np.array([VOC[i] for i in keep]),code=code[keep],suffix=np.full(729,code[0],np.int16),fw=np.stack([idx(net.step(p['f'],r(f,W),W,1.)) for f in F]),
        sym=np.stack([idx(net.sym(p,r(f,W),W,1.)) for f in F]),bk=np.stack([idx(net.step(p['b'],r(b,E),E,1.)) for b in B]),out=np.array(net.out(p,B).argmax(-1)))
if __name__=='__main__':
    STEPS=int(sys.argv[1]);OUT=sys.argv[2];SEED=int(sys.argv[3]) if len(sys.argv)>3 else 0;rng=random.Random(SEED);cfg=dict(W=6,F=4,E=5,B=4,H=96);T=40
    V={w:i for i,w in enumerate(VOC)};G=lambda L:split(prep([policy.fix(*d4.parse(l)) for l in L]));has=lambda P:[z for z in P if any(w in LEVEL for w in z[0])]
    tr,dev=(split(prep([policy.fix(*z) for z in q])) for q in d4.load());near=has(tr+G(frames.make(10000,rng)+stories.make(16000,rng))+split(prep(tablelines.make(30000,rng))));lv=G(frames.levels(24000,rng))
    held=[aug(z,lv,random.Random(i)) for i,z in enumerate(G(frames.levels(1500,random.Random(96))))]+has(dev)*3
    def pk(ps):
        I=np.zeros((len(ps),T),np.int32);Y=I.copy();A=I.copy();L=np.zeros(len(ps),np.int32)
        for r,(x,y) in enumerate(ps):
            z=answers(x,y)[:T];x=x[:T];L[r]=len(x);Y[r,:len(x)]=z;A[r,:len(x)]=about(x);I[r,:len(x)]=[V.get(w,0) for w in x]
        return I,L,Y,A
    net=Net(len(V),**cfg);p=net.init(jax.random.PRNGKey(SEED));p['ask']=jnp.zeros((cfg['F'],3));sched=optax.warmup_cosine_decay_schedule(0,4e-3,100,STEPS,1e-4);opt=optax.chain(optax.clip_by_global_norm(1.),optax.adamw(sched,weight_decay=1e-3));o=opt.init(p);WR=.3
    def fwd(p,I,L,hard):
        w=net.code(p,I,I*0,hard).transpose(1,0,2);_,f=jax.lax.scan(lambda h,x:(lambda n:(n,n))(net.step(p['f'],h,x,hard)),-jnp.ones((len(I),cfg['F'])),w);return *net.fwd(p,I,I*0,L,hard),f
    def loss(p,b,hard):
        I,L,Y,A=b;q,x,f=fwd(p,I,L,hard);Y=Y.T;M=jnp.arange(T)[:,None]<L[None];w=M*jnp.where(Y>0,3.,.3);ce=lambda q:(optax.softmax_cross_entropy_with_integer_labels(q,Y)*w).sum()/w.sum()
        pr=jax.nn.softmax(q);bad=jnp.where(Y==1,pr[...,2],jnp.where(Y==2,pr[...,1],pr[...,1]+pr[...,2]));wrong=-(jnp.log(1-jnp.clip(bad,0,.999))*(Y>0)*M).sum()/((Y>0)*M).sum()      # a flame on a mixer costs more than no flame
        return ce(q)+.3*ce(x)+WR*wrong+.5*(optax.softmax_cross_entropy_with_integer_labels(f@p['ask'],A.T)*M).sum()/M.sum()
    @jax.jit
    def step(p,o,b,hard):
        l,g=jax.value_and_grad(loss)(p,b,hard);u,o=opt.update(g,o,p);return optax.apply_updates(p,u),o,l
    jp=jax.jit(lambda p,I,L:net.fwd(p,I,I*0,L,1.)[0].argmax(-1));HI,HL,HY,_=pk(held);best=-9;t=time.time()
    for n in range(1,STEPS+1):
        b=pk([aug(rng.choice(lv if rng.random()<.6 else near),lv if rng.random()<.5 else near,rng) for _ in range(192)]);p,o,l=step(p,o,b,min(1.,n/(STEPS*.4)))
        m=jax.tree.map(lambda a,c:a*.99+c*.01,m,p) if n>1 else p
        if n%500==0 and n>STEPS*.4:
            for q in(p,m):
                P=np.array(jp(q,HI,HL)).T;k=(np.arange(T)[None]<HL[:,None])&(HY>0);c=np.zeros((4,4),int);np.add.at(c,(HY[k],P[k]),1);wrong=c[1,2]+c[2,1]+c[3,1]+c[3,2];s=(np.trace(c)-3*wrong)/c.sum()
                if s>best:best=s;np.savez_compressed(OUT,**tables(net,q,cfg));print(n,round(time.time()-t),'kept',round(s,3),c[1:].tolist(),flush=True)
