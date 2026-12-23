import sys;src,dst=sys.argv[1:3];sys.argv=['x'];from x import *
import os;BIAS=jnp.zeros(C).at[9].set(-9.).at[8].set(float(os.environ.get('B8','0')))
V,cfg,p=pickle.load(open(src,'rb'));n=Net(len(V),**cfg)
bits=lambda b:jnp.array([[1. if i>>j&1 else -1. for j in range(b)] for i in range(2**b)])
idx=lambda x:np.array(((x>0)*(2**jnp.arange(x.shape[-1]))).sum(-1))
W,F,E,B=(bits(cfg[k]) for k in 'WFEB');r=lambda a,b:jnp.broadcast_to(a,(len(b),a.shape[-1]))
code=idx(n.code(p,jnp.arange(len(V)),jnp.zeros(len(V),int),1.));sfx=idx(n.code(p,jnp.full(729,-1),jnp.arange(729),1.))
np.savez_compressed(dst,words=np.array(list(V)),code=code.astype(np.int16),suffix=sfx.astype(np.int16),
 fw=np.stack([idx(n.step(p['f'],r(f,W),W,1.)) for f in F]).astype(np.int16),sym=np.stack([idx(n.sym(p,r(f,W),W,1.)) for f in F]).astype(np.int16),
 bk=np.stack([idx(n.step(p['b'],r(b,E),E,1.)) for b in B]).astype(np.int16),out=np.array((n.out(p,B)+BIAS).argmax(-1)))
print(len(V),'words')
