"""Word-level reader: every word gets an 8-bit code (learned), a forward and a backward memory of one-bit neurons."""
import sys,pickle,random,time,re,collections,jax,jax.numpy as jnp,optax,numpy as np
from d4 import parse,load,gold,CL
FOLD=str.maketrans('éèêñçîïâáàäãåíóôöõúüûø’',"eeenciiaaaaaaioooouuuo'")
TOK=re.compile(r"[a-z']+|[0-9]+|[½¼¾⅓⅔⅛]|\S")
norm=lambda t:t.lower().replace('×','x').translate(FOLD)
def toks(t):return [(m[0],m.start(),m.end()) for m in TOK.finditer(norm(t))]
def key(w):
    if w[0].isdigit():return '#%d'%min(len(w),3)
    if w in '½¼¾⅓⅔⅛':return '½'
    if w in '-–—':return '-'
    return w
HOT=re.compile(r"(\d+)(?:\s?(?:-|–|to|or)\s?\d+)?\s?(?:°|degrees)?\s?([fc]?)\b",re.I)
FOODT=re.compile(r"\b(oil|syrup|sugar|caramel|candy|internal|inside|center|centre|middle|thickest|core|thermometer|probe|registers?|reads?|reach(?:es)?|hits|pull|water|milk|custard|yogurt|fry|deep-fry|done at|baked at|until)\b",re.I);OVENT=re.compile(r"\b(oven|bake|roast|broil(?:er)?|preheat|grill|smoker|rack)\b(?! inside)",re.I)
def foodtemp(t,lab):
    """Heat comes in two kinds, so the font can draw the right picture: 3 an oven or a stove, 9 the temperature food, oil or water reaches."""
    lab=list(lab);i=0
    while i<len(lab):
        j=i
        while j<len(lab) and lab[j]==lab[i]:j+=1
        m=HOT.search(t[i:j]) if lab[i]==3 else None
        if m and not re.search('mark|speed|psi',t[i:j],re.I):
            v=int(m[1]);c=m[2].lower()=='c' or bool(re.search('c',t[i:j].replace('F',''),re.I)) and 'f' not in t[i:j].lower();a=max(t.rfind(q,0,i) for q in('. ','; ',': '));s=t[max(0,a+1):i]
            f=[q.end() for q in FOODT.finditer(s) if q[0].lower() not in('until','center','centre','middle','inside','core','pull','water','milk','reads') or len(s)-q.end()<28];o=[q.end() for q in OVENT.finditer(s)]
            plain=not c and not m[2] and 130<=v<200 and o and not f      # "bake at 180 degrees"
            if v<(100 if c else 200) and not plain or (f and (not o or f[-1]>o[-1])):lab[i:j]=[9]*(j-i)
        i=j
    return lab
def prep(ps):
    out=[]
    for t,lab in ps:
        lab=foodtemp(t,lab)
        k=toks(t);out.append(([key(w) for w,_,_ in k],[lab[a] if lab[a]==lab[b-1] else lab[a] for _,a,b in k]))
    return out
def vocab(tr,n=3):
    c=collections.Counter(w for x,_ in tr for w in x);W=[w for w,k in c.most_common() if k>=n and (w[0].isalpha())];O=['#1','#2','#3','½']+sorted({w for w in c if not w[0].isalnum() and w[0] not in "#½'"})
    V=['<other>']+O+W;return {w:i for i,w in enumerate(V)}
C=10                                                    # none, amount, minutes, heat, size, cue, hours, other time, machine setting
def st(x,m):
    y=jnp.tanh(x);return y+m*jax.lax.stop_gradient(jnp.where(x>=0,1.,-1.)-y)
class Net:
    def __init__(s,nv,W=8,F=7,E=6,B=6,H=192):s.nv,s.W,s.F,s.E,s.B,s.H=nv,W,F,E,B,H
    def init(s,k):
        ks=iter(jax.random.split(k,60));l=lambda a,b:jax.random.normal(next(ks),(a,b))/np.sqrt(a)
        def cell(n,i):return dict(a=l(n,s.H),b=l(i,s.H),c=jnp.zeros(s.H),h=l(s.H,s.H),o=l(s.H,n),g=l(s.H,n),g0=jnp.ones(n))
        return dict(w=jax.random.normal(next(ks),(s.nv,s.W))*.7,sf=jax.random.normal(next(ks),(27*27,s.W))*.5,f=cell(s.F,s.W),e=dict(a=l(s.F,s.H),b=l(s.W,s.H),c=jnp.zeros(s.H),o=l(s.H,s.E)),b=cell(s.B,s.E),o1=l(s.B,48),ob=jnp.zeros(48),o2=l(48,C),aux=l(s.F+s.W,C))
    def step(s,q,h,x,m):
        u=jax.nn.relu(h@q['a']+x@q['b']+q['c']);u=u+jax.nn.relu(u@q['h']);g=jax.nn.sigmoid(u@q['g']+q['g0']);return st(1.5*g*h+(1-g)*2*(u@q['o']),m)
    def code(s,p,i,sf,m):return st(jnp.where((i>=0)[...,None],p['w'][i],p['sf'][sf])*2,m)
    def sym(s,p,f,w,m):q=p['e'];return st(2*jax.nn.relu(f@q['a']+w@q['b']+q['c'])@q['o'],m)
    def out(s,p,b):return jax.nn.relu(b@p['o1']+p['ob'])@p['o2']
    def fwd(s,p,I,SF,L,m):
        w=s.code(p,I,SF,m).transpose(1,0,2);n=I.shape[0];v=(jnp.arange(I.shape[1])[:,None]<L[None])[...,None]
        _,f=jax.lax.scan(lambda h,x:(lambda n:(n,n))(s.step(p['f'],h,x,m)),-jnp.ones((n,s.F)),w)
        e=s.sym(p,f,w,m)
        _,b=jax.lax.scan(lambda h,x:(lambda n:(n,n))(jnp.where(x[1],s.step(p['b'],h,x[0],m),h)),-jnp.ones((n,s.B)),(e,v),reverse=True)
        return s.out(p,b),jnp.concatenate([f,w],-1)@p['aux']
let=lambda c:ord(c)-96 if 'a'<=c<='z' else 0
suf=lambda w:27*let(w[-2] if len(w)>1 else "'")+let(w[-1])
COMMON=set()                                              # words never swapped for their last two letters in training: 'hours' as '-rs' taught it that dollars are hours
def pack(ps,V,T=80,rng=None):
    B=len(ps);I=np.zeros((B,T),np.int32);S=np.zeros((B,T),np.int32);Y=np.zeros((B,T),np.int32);L=np.zeros(B,np.int32)
    for r,(x,y) in enumerate(ps):
        x,y=x[:T],y[:T];L[r]=len(x);Y[r,:len(x)]=y
        for j,w in enumerate(x):
            if w[0].isalpha() or w[0]=="'":S[r,j]=suf(w);I[r,j]=-1 if (rng and w not in COMMON and rng.random()<.18) else V.get(w,-1)
            else:I[r,j]=V.get(w,0)
    return I,S,L,Y
VES={'bowl','bowls','saucepan','pot','skillet','pan','baking','mixing','heatproof','dutch','microwave','ovenproof','dish','frying','sauce','stockpot','nonstick','cast'}
def aug(p,P,rng):
    x,y=p;x=list(x);y=list(y)
    if rng.random()<.6:                                  # 1/2 printed as one ready-made character, as sites do
        j=0
        while j+2<len(x):
            if x[j]=='#1' and x[j+1]=='/' and x[j+2]=='#1':x[j:j+3]=['½'];y[j:j+3]=[y[j]]
            j+=1
    for j in range(len(x)-1):
        if x[j] in('large','small','big','heavy','medium') and y[j]==0 and x[j+1] in VES and rng.random()<.5:x[j]='medium'
    if rng.random()<.08:
        v=rng.choice(sorted(VES));q=rng.choice([['in','a','medium',v,','],['transfer','to','a','medium',v,'.'],['bring','a','medium',v,'of','salted','water','to','a','boil','.'],['one','at','a','time','.'],['#1','tbsp','at','a','time',','],['take','off','the','heat','.']])
        l=[0]*len(q)
        if 'boil' in q:l[-2]=l[-3]=3
        if q[0]=='#1':l[:2]=[1,1]
        x,y=(q+x,l+y) if rng.random()<.5 else (x+q,y+l)
    while len(x)<60 and rng.random()<.45:
        q=rng.choice(P);x,y=x+q[0],y+q[1]
    if rng.random()<.2:
        k=rng.randint(1,3);z=[w for w in rng.choice(P)[0] if w.isalpha()][:k];x,y=z+[':']+x,[0]*(len(z)+1)+y
    if rng.random()<.6 and len(x)>8:
        a=rng.randint(0,len(x)-6);b=min(len(x),a+rng.randint(5,16)) if rng.random()<.75 else rng.randint(a+5,len(x));x,y=x[a:b],y[a:b]
    return x,y
def evalu(net,p,V,ps,jp):
    n=np.zeros((C,3))
    for i in range(0,len(ps),400):
        q=ps[i:i+400];I,S,L,Y=pack(q+[ps[0]]*(400-len(q)),V,140);P=np.array(jp(p,I,S,L)).T;m=np.arange(140)[None]<L[:,None];m[len(q):]=False
        for c in range(1,C):n[c]+=((P==c)&(Y==c)&m).sum(),((P==c)&(Y!=c)&m).sum(),((P!=c)&(Y==c)&m).sum()
    f=lambda t,a,b:round(float(2*t/(2*t+a+b+1e-9)),3);return f(*n.sum(0)),{k:f(*n[i+1]) for i,k in enumerate('athscHOMI')}
import frames
VS=VES|{'plate','platter','bag','jar','casserole','container','roasting','ramekin','pitcher','serving','springform','loaf','sheet','stock','cutting'}
def kinds(y,x):
    """Time comes in three kinds, so the font can draw the right clock: minutes 2, hours 6, anything else 7."""
    i=0
    while i<len(y):
        j=i
        while j<len(y) and y[j]==y[i]:j+=1
        if y[i]==2:
            w=x[i:j];k=6 if any(re.match('hours?$|hrs?$|h$',v) for v in w) else 2 if any(re.match('mins?$|minutes?$|m$',v) for v in w) else 7;y[i:j]=[k]*(j-i)
        if y[i]==3 and any(w in('speed','power','psi') for w in x[i:j]):y[i:j]=[8]*(j-i)
        if y[i]==3 and not any(w=='heat' or w[0] in '#½' for w in x[i:j]) and any(w in('low','medium','high') for w in x[i:j]):
            a=i;b=j                                      # a mixer or pressure cooker setting is no flame: 8
            while a and x[a-1] not in '.;':a-=1
            while b<len(x) and x[b] not in '.;':b+=1
            if stove(x[a:i]) and not any(w in('speed','pressure') for w in x[i:min(j+1,len(x))]) and not any(w in('cooker','mixer') for w in x[a:b]):i=j;continue
            if any(w in('speed','pressure') for w in x[i:min(j+1,len(x))]) or 'speed' in x[max(a,i-3):i] or (x[i-1:i]!=['over'] and any(w in MIX for w in x[a:b])) and 'simmer' not in x[i:j]:y[i:j]=[8]*(j-i)
        i=j
def stove(x):
    """The words before a level say it is the stove's: "reduce the heat to", "turn the burner down to". What comes later in the sentence ("... and whisk in the cream") doesn't matter."""
    x=[w for w in x if w not in('back','down','up','right','all','the','way','just')];return x[-1:]==['to'] and x[-2:-1] in(['heat'],['flame'],['burner'],['stove'])
FIRE=set('heat heats heated flame burner burners stove stovetop hob simmer simmers simmering boil boiling skillet pan saucepan pot wok griddle stockpot dutch sear searing fry frying saute sauteing sauteed brown browning grill grilling broil broiler braise poach'.split())
GEAR=set('slow speed mixer beaters beater paddle attachment beat beating whip whipping knead kneading blend blender blending processor pulse mix mixing machine cooker cookers pressure microwave instant setting power whirl hook'.split())
LEVEL={'low','medium','high'}
def unsure(x,y):
    """A level whose line doesn't say what it belongs to, as when a page cuts "reduce the heat to / medium, stirring" in two: 9, bold with no picture. Guessing would put a flame on a mixer.
    A clue has to stand in the same sentence."""
    y=list(y);i=0
    while i<len(y):
        j=i
        while j<len(y) and y[j]==y[i]:j+=1
        if y[i] in(3,8) and any(w in LEVEL for w in x[i:j]) and not any(w[0] in '#½' for w in x[i:j]):
            a=i;b=j                                      # one sentence: the memory is small, and what an earlier sentence was about is the first thing it loses
            while a and x[a-1] not in '.;':a-=1
            while b<len(x) and x[b] not in '.;':b+=1
            if not(any(w in(FIRE if y[i]==3 else GEAR) for w in x[a:b]) or y[i]==3 and x[i-1:i]==['over']):y[i:j]=[9]*(j-i)
        i=j
    return y
MIX={'mixer','beaters','machine','whirl','run','beat','beating','paddle','whisk','knead','kneading','blender','blend','processor','hook','whip','whipping','cream','attachment','mix','instant','manual','slow','cooker','microwave','cookers'}
def split(ps):
    for x,y in ps:kinds(y,x)
    return ps
def tidy(ps):
    """The big model wavered on a few things; settle each one the same way everywhere, following the definitions it was given."""
    for x,y in ps:
        for j,w in enumerate(x):
            if w in('small','medium','large','big') and any(v in VS for v in x[j+1:j+3]) and '#' not in ''.join(x[j+1:j+3]):
                y[j]=0
                if j and x[j-1] in('a','the') and y[j-1]==4:y[j-1]=0
            if w=='remaining' and j+1<len(x) and x[j+1][0].isalpha() and y[j]==0 and j and x[j-1] in('the','any'):y[j]=y[j-1]=1
            if w=='rest' and x[j-1:j]==['the'] and x[j+1:j+2]==['of'] and y[j]==0:y[j-1]=y[j]=y[j+1]=1
            if w=='least' and x[j-1:j]==['at'] and x[j+1:j+2] and y[j+1:j+2]==[2]:y[j]=y[j-1]=2
    for x,y in ps:kinds(y,x)
    return ps
if __name__=='__main__':
    STEPS=int(sys.argv[1]);OUT=sys.argv[2];INIT=sys.argv[3];LR=float(sys.argv[4]);SEED=int(sys.argv[5]);SH=float(sys.argv[6])
    V,cfg,p0=pickle.load(open(INIT,'rb'));tr,dev=load();tr,dev,te=tidy(prep(tr)),tidy(prep(dev)),split(prep(gold()));rng=random.Random(SEED)
    fr=split(prep([parse(l) for l in frames.make(20000,random.Random(SEED+7))]));net=Net(len(V),**cfg);p=jax.tree.map(jnp.array,p0)
    if p['o2'].shape[1]<C:
        for k in('o2','aux'):p[k]=jnp.concatenate([p[k],p[k][:,2:3],p[k][:,2:3]],1)
    sched=optax.warmup_cosine_decay_schedule(0,LR,100,STEPS,3e-5);opt=optax.chain(optax.clip_by_global_norm(1.),optax.adamw(sched,weight_decay=1e-3));o=opt.init(p);W=jnp.ones(C)
    def loss(p,b):
        I,S,L,Y=b;q,x=net.fwd(p,I,S,L,1.);M=(jnp.arange(I.shape[1])[:,None]<L[None]);ce=lambda q:(optax.softmax_cross_entropy_with_integer_labels(q,Y.T)*M).sum()/M.sum();return ce(q)+.2*ce(x)
    @jax.jit
    def step(p,o,b):
        l,g=jax.value_and_grad(loss)(p,b);u,o=opt.update(g,o,p);return optax.apply_updates(p,u),o,l
    jp=jax.jit(lambda p,I,S,L:net.fwd(p,I,S,L,1.)[0].argmax(-1));t=time.time();A=0;best=0
    fdev=split(prep([parse(l) for l in frames.make(400,random.Random(99))]))
    for n in range(1,STEPS+1):
        b=pack([aug(rng.choice(fr if rng.random()<SH else tr),tr if rng.random()<.6 else fr,rng) for _ in range(128)],V,80,rng);p,o,l=step(p,o,b);A=.98*A+.02*float(l)
        if n%200==0:
            d=evalu(net,p,V,dev,jp);f=evalu(net,p,V,fdev,jp);g=evalu(net,p,V,te,jp);k=sum(d[1][c] for c in 'aHths')+.5*sum(f[1][c] for c in 'aHths')
            print(n,round(A,3),round(time.time()-t),'dev',d,'frames',f[0],'binder',g,flush=True)
            if k>best:best=k;pickle.dump((V,cfg,jax.tree.map(np.array,p)),open(OUT,'wb'));print('  kept',flush=True)
