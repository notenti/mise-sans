"""Score and sound for the film, synthesised from the same marks that drive the picture."""
import json,wave,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
R=44100;m=json.load(open('meta.json'));M=m['M'];D=M['fin'];N=int(D*R);rng=np.random.default_rng(7)
dry=np.zeros((N,2));wet=np.zeros((N,2));hz=lambda n:440*2**((n-69)/12)
def add(s,t,g=1,pan=0,rev=.3):
    i=int(t*R);
    if i<0:s=s[-i:];i=0
    s=s[:max(0,N-i)]
    if not len(s):return
    st=np.stack([s*np.sqrt((1-pan)/2),s*np.sqrt((1+pan)/2)],1)*g;dry[i:i+len(s)]+=st;wet[i:i+len(s)]+=st*rev
def filt(s,k,f):return sosfilt(butter(2,f,k,fs=R,output='sos'),s)
def key(n,d=2.2):# soft electric piano
    t=np.arange(int(d*R))/R;f=hz(n);return np.sin(2*np.pi*f*t+1.1*np.exp(-t*5)*np.sin(2*np.pi*f*2*t))*np.exp(-t*2.1)*np.minimum(1,t/.006)+.12*np.sin(2*np.pi*f*7*t)*np.exp(-t*22)
def pad(ns,d,a=.8,r=1.2,cut=900):
    t=np.arange(int((d+r)*R))/R;L=0;Q=0
    for n in ns:
        for k,det in enumerate((-.07,.0,.08)):
            f=hz(n+det);w=sum(np.sin(2*np.pi*f*h*t+rng.uniform(0,6))/h**1.6 for h in range(1,7));L=L+w*(1+.4*(k-1));Q=Q+w*(1-.4*(k-1))
    e=np.minimum(1,t/a)*np.clip((d+r-t)/r,0,1);return [filt(x*e,'low',cut) for x in(L,Q)]
def padat(ns,t,d,g,**k):
    L,Q=pad(ns,d,**k);add(L,t,g,-.6,.5);add(Q,t,g,.6,.5)
def whoosh(d,lo,hi,peak=.6):# liquid rush: noise through a moving band
    n=int(d*R);x=rng.standard_normal(n);o=np.zeros(n);B=512;F=np.fft.rfftfreq(2048,1/R);w=np.hanning(2048)
    x=np.pad(x,2048);o=np.zeros(n+4096)
    for i in range(0,n+1024,B):
        u=min(1,i/n);c=lo*(hi/lo)**(np.sin(np.pi*min(1,u/(2*peak))) if u<peak else np.cos(np.pi/2*(u-peak)/(1-peak))*.999+.001)
        seg=x[i:i+2048]
        if len(seg)<2048:break
        o[i:i+2048]+=np.fft.irfft(np.fft.rfft(seg*w)*np.exp(-(np.log((F+1)/c)/.55)**2))*w
    e=np.interp(np.arange(n)/n,[0,peak,1],[0,1,0])**1.5;y=o[1024:1024+n]*e;return y/np.abs(y).max()
def blip(f,d=.13):# a drop
    t=np.arange(int(d*R))/R;return np.sin(2*np.pi*np.cumsum(f*(1+1.6*(t/d)**2))/R)*np.exp(-t*26)*np.minimum(1,t/.003)
def tick(v):
    t=np.arange(int(.03*R))/R;return filt(rng.standard_normal(len(t)),'band',[1400*v,4200*v])*np.exp(-t*190)+.5*np.sin(2*np.pi*190*v*t)*np.exp(-t*120)
for t,k in m['keys']:add(tick(rng.uniform(.85,1.15)*(1 if k=='k' else .8)),t,.17 if k=='k' else .11,rng.uniform(-.25,.25),.12)
def chord(ns,t,g=.1):
    for i,n in enumerate(ns):add(key(n),t+i*.045,g,(-.5+i/len(ns)),.5)
B=.6
# colour by colour
chord([65,69,72,76],M['tbsp'],.085)
padat([53,60,64,67,69],M['cups'],4.4,.020,cut=1100);chord([53,60,65,69,72,76,79],M['cups'],.10)
chord([62,65,69,72],M['low'],.085);padat([50,57,60,64],M['low'],1.5,.016)
chord([60,64,67,71],M['med'],.095);padat([48,55,59,64],M['med'],2,.019,cut=1200)
chord([57,64,69,72,76],M['high'],.11);padat([45,52,57,60,64],M['high'],2.3,.022,cut=1700)
for k,n in(('ten',[65,69,72]),('twenty',[67,71,74]),('forty',[69,72,76])):chord(n,M[k],.1)
padat([53,57,60],M['ten'],3.2,.016,cut=1200)
# four hours: everything sinks
t=np.arange(int(2.6*R))/R;f=hz(57)*2**(-t*.85);s=sum(np.sin(2*np.pi*np.cumsum(f*h)/R)/h for h in(1,2,3,1.5));add(filt(s*np.minimum(1,t/.2)*np.clip((2.6-t)/1.2,0,1),'low',700),M['hours'],.085,0,.6)
padat([29,36],M['hours']+1.3,.9,.045,cut=220,a=.5,r=.25)
rv=key(72,1.0)[::-1]+key(77,1.0)[::-1]+key(69,1.0)[::-1];add(rv,M['clean']-1.0,.10,0,.5);add(whoosh(1.0,300,3800,.92),M['rew']-.05,.14,0,.3)
chord([65,72],M['clean'],.09);chord([64,69],M['clean']+1.8,.06)
chord([57,60,65,69],M['bake'],.11);padat([41,53,57,60],M['bake'],1.9,.022,cut=1300)
padat([46,53,57,62,65],M['s5'],3.6,.021,cut=800);
for i,n in enumerate([77,81,84,89]):add(key(n,2.6),M['night']+i*.16,.05,.3-.2*i,.9)
chord([53,60,65,69,72,76,79,84],M['melt']+1.65,.12);padat([41,53,60,64,67,69],M['melt']+.2,3.2,.024,cut=1500,a=1.1,r=1.0)
# the pours
for k,o,d,lo,hi,g,p in(('tbsp',-.1,.7,250,900,.06,.3),('cups',-.3,2.6,140,1500,.24,.62),('low',-.2,1.3,160,700,.09,.4),('med',-.2,1.4,170,1000,.13,.4),('high',-.2,1.7,180,2200,.2,.55),('ten',-.8,.8,400,1800,.08,.6),('twenty',-.15,.6,400,2000,.09,.5),('forty',-.15,.8,400,2200,.11,.5),('hours',-.1,2.4,120,900,.2,.35),('bake',-.4,1.2,180,1700,.2,.4),('s5',-.3,1.5,200,1300,.18,.45),('night',-.05,1.2,500,1600,.05,.5),('melt',-.1,1.9,130,1900,.25,.68)):
    add(whoosh(d,lo,hi,p),M[k]+o,g,-.2,.3);add(whoosh(d,lo,hi*1.2,p),M[k]+o,g*.8,.4,.3)
for k in range(46):
    a,b=[(M['tbsp'],3),(M['cups']+.3,4.2),(M['low'],4.6)][k%3];add(blip(rng.uniform(260,900)),a+rng.uniform(0,b),rng.uniform(.012,.04),rng.uniform(-.8,.8),.4)
# three cups, three pours; the clock's five-minute ticks; the page catching fire
for i,n in enumerate((65,69,72)):add(key(n,1.6),M['cups']-.12+i*.3,.12,-.5+.5*i,.4);add(whoosh(.7,220,1300,.35),M['cups']-.15+i*.3,.11,-.6+.6*i,.3)
def tock(v):
    t=np.arange(int(.09*R))/R;return np.sin(2*np.pi*1150*v*t)*np.exp(-t*75)+.5*np.sin(2*np.pi*2900*v*t)*np.exp(-t*150)
for at,gap,c in((M['ten']-.6,.24,2),(M['twenty']-.1,.24,2),(M['forty']-.1,.15,5)):
    for i in range(c):add(tock(1 if i%2 else .84),at+i*gap,.13,.2*(-1)**i,.35)
n=int(2.2*R);c=np.zeros(n);k=rng.integers(0,n-400,170);k=k[rng.random(170)<np.interp(k/n,[0,.3,.75,1],[.3,1,.8,.05])]
for q in k:c[q:q+300]+=rng.standard_normal(300)*np.exp(-np.arange(300)/rng.uniform(12,60))*rng.uniform(.2,1)
add(filt(c,'high',900),M['hours']+.1,.13,.1,.12);add(whoosh(2.1,90,520,.6),M['hours']+.05,.24,0,.25)
# pulse from the pour until time runs out
t=np.arange(int(.35*R))/R;kick=np.sin(2*np.pi*np.cumsum(46+75*np.exp(-t*38))/R)*np.exp(-t*11);hat=filt(rng.standard_normal(int(.05*R)),'high',7000)*np.exp(-np.arange(int(.05*R))/R*90)
q=M['cups']
while q<M['hours']-.1:
    add(kick,q,.26,0,.03);add(hat,q+B/2,.045,.3,.15);add(hat,q+B*.75,.02,-.3,.15);q+=B
q=M['bake']
while q<M['s5']-.1:add(kick,q,.24,0,.03);add(hat,q+B/2,.04,.3,.15);q+=B
n=int(2.6*R);ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/R*2.6)[:,None];ir=np.stack([filt(ir[:,c],'low',4200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
out=dry+np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.75
f=np.ones(N);k=int(1.1*R);f[-k:]=np.linspace(1,0,k)**1.5;out*=f[:,None]
out=np.tanh(out/np.abs(out).max()*2.1);out*=.88/np.abs(out).max()
w=wave.open('sound.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((out*32767).astype('<i2').tobytes())
for k in range(0,int(D),2):print(k,round(20*np.log10(np.sqrt((out[k*R:(k+2)*R]**2).mean())+1e-9),1),end=' | ')
