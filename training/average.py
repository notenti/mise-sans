"""python3 average.py OUT A.pkl B.pkl ...: the mean of several networks trained on from the same one. Each run gets a few different lines wrong; the mean gets fewer wrong than any of them."""
import pickle,sys,numpy as np
def mean(*t):return {k:mean(*[x[k] for x in t]) for k in t[0]} if isinstance(t[0],dict) else np.mean(t,0,dtype=np.float32)
N=[pickle.load(open(f,'rb')) for f in sys.argv[2:]]
assert all(n[0]==N[0][0] and n[1]==N[0][1] for n in N),'not the same words or sizes'
pickle.dump((*N[0][:2],mean(*[n[2] for n in N])),open(sys.argv[1],'wb'))
