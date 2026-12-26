"""Train on the new labels: python3 train.py STEPS OUT INIT LR SEED SHARE F E B H   (memories wider than INIT's are grown from it)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import x as X,d4,frames,stories,policy,tablelines,pickle,random,collections,time
from x import *
STEPS=int(sys.argv[1]);OUT,INIT=sys.argv[2:4];LR=float(sys.argv[4]);SEED=int(sys.argv[5]);SH=float(sys.argv[6]);F,E,B,H=map(int,sys.argv[7:11])
V,cfg,p=pickle.load(open(INIT,'rb'));P=d4.load();tr,dev,te=(split(prep([policy.fix(*z) for z in q])) for q in (*P,d4.gold()));rng=random.Random(SEED)
G=lambda L:split(prep([policy.fix(*d4.parse(l)) for l in L]));fr=G(frames.make(10000,random.Random(SEED+7))+stories.make(16000,random.Random(SEED+8)));fdev=G(frames.make(400,random.Random(99))+stories.make(400,random.Random(98)))
tb=split(prep(tablelines.make(30000,random.Random(SEED+9))));tdev=split(prep(tablelines.make(800,random.Random(97))));ST=float(sys.argv[11]) if len(sys.argv)>11 else .3;SL=.15      # shares of a batch: the terms table, flame or dial
lv=G(frames.levels(8000,random.Random(SEED+10)));ldev=G(frames.levels(600,random.Random(96)))
for q in(tr,dev,te,fr,fdev,tb,tdev,lv,ldev):                               # doneness cues are no longer drawn, so stop spending memory on them
    for x_,l_ in q:l_[:]=[0 if v==5 else 3 if v==9 else v for v in l_]          # and one kind of temperature: the font tells an oven from a food by the number
r=np.random.default_rng(SEED);p=jax.tree.map(np.array,p);S=.25
def grow(a,sh,s=S):
    z=(r.normal(size=sh)*s/np.sqrt(sh[0]) if len(sh)==2 else np.full(sh,1. if s==1 else 0.)).astype(np.float32);z[tuple(slice(0,n) for n in a.shape)]=a;return z
c=collections.Counter(w for x,_ in tr+fr+tb for w in x);new=[w for w,k in c.most_common() if k>=5 and w[0].isalpha() and w not in V][:700]
let_=X.suf;p['w']=np.concatenate([p['w'],p['sf'][[let_(w) for w in new]]]);V=dict(V)|{w:len(V)+i for i,w in enumerate(new)};W=cfg['W']
f0,e0,b0,h0=(cfg[k] for k in 'FEBH')
for k,n in (('f',F),('b',B)):
    q=p[k];i=W if k=='f' else E;q['a']=grow(q['a'],(n,H));q['b']=grow(q['b'],(i,H));q['c']=grow(q['c'],(H,));q['h']=grow(q['h'],(H,H));q['o']=grow(q['o'],(H,n),1.01);q['g']=grow(q['g'],(H,n));q['g0']=grow(q['g0'],(n,),1)
q=p['e'];q['a']=grow(q['a'],(F,H));q['b']=grow(q['b'],(W,H));q['c']=grow(q['c'],(H,));q['o']=grow(q['o'],(H,E),1.01)
p['o1']=grow(p['o1'],(B,p['o1'].shape[1]));a=p['aux'];p['aux']=np.concatenate([a[:f0],np.zeros((F-f0,p['aux'].shape[1]),np.float32),a[f0:]])
for k in('o2','aux') if p['o2'].shape[1]<10 else ():p[k]=np.concatenate([p[k],p[k][:,3:4]],1)
X.COMMON|={w for w,k in c.most_common(200)}-{w for n in frames.NOUNS for w in n.split()}|set('min mins minute minutes m h hr hrs hour hours s sec secs second seconds d day days wk wks week weeks month months night nights cup cups tbsp tsp oz lb g ml f c'.split());cfg=dict(W=W,F=F,E=E,B=B,H=H);net=Net(len(V),**cfg);p=jax.tree.map(jnp.array,p);print(len(tr),len(dev),len(te),'vocab',len(V),cfg,flush=True)
sched=optax.warmup_cosine_decay_schedule(0,LR,100,STEPS,3e-5);opt=optax.chain(optax.clip_by_global_norm(1.),optax.adamw(sched,weight_decay=1e-3));o=opt.init(p)
CW=jnp.array([1,1,1,1.3,1,1,1,1,2.5,1.3])                # mixer settings are rare: count them two and a half times
def loss(p,b):
    I,S,L,Y=b;q,x=net.fwd(p,I,S,L,1.);M=(jnp.arange(I.shape[1])[:,None]<L[None]);M=M*CW[Y.T];ce=lambda q:(optax.softmax_cross_entropy_with_integer_labels(q,Y.T)*M).sum()/M.sum();return ce(q)+.2*ce(x)
@jax.jit
def step(p,o,b):
    l,g=jax.value_and_grad(loss)(p,b);u,o=opt.update(g,o,p);return optax.apply_updates(p,u),o,l
jp=jax.jit(lambda p,I,S,L:net.fwd(p,I,S,L,1.)[0].argmax(-1));t=time.time();A=0;best=0
for n in range(1,STEPS+1):
    b=pack([aug(rng.choice(tb if (z_:=rng.random())<ST else fr if z_<ST+SH else lv if z_<ST+SH+SL else tr),tr if rng.random()<.6 else fr,rng) for _ in range(128)],V,80,rng);p,o,l=step(p,o,b);m=jax.tree.map(lambda a,c:a*.995+c*.005,m,p) if n>1 else p;A=.98*A+.02*float(l)
    if n%250==0:
        d=evalu(net,m,V,dev,jp);f=evalu(net,m,V,fdev,jp);g=evalu(net,m,V,te,jp);h=evalu(net,m,V,tdev,jp);l_=evalu(net,m,V,ldev,jp);w_=evalu(net,p,V,dev,jp)[0];k=d[0]+.5*f[0]+.7*h[0]+.3*(l_[1]['h']+l_[1]['M'])+.05*sum(d[1][c] for c in 'aths')
        print(n,round(A,3),round(time.time()-t),'dev',d,'frames',f[0],'table',h,'levels',l_[1]['h'],l_[1]['M'],'binder',g,'unaveraged',w_,flush=True)
        if k>best:best=k;pickle.dump((V,cfg,jax.tree.map(np.array,m)),open(OUT,'wb'))
