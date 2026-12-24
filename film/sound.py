"""The mix: the instruments from music.py, with a few quiet, natural sounds under them. Writes sound.wav."""
import json,wave,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
R=44100;m=json.load(open('meta.json'));M=m['M'];OP,CUT=5.5,2.5;D=M['fin']-CUT+OP;N=int(D*R);rng=np.random.default_rng(7)
F=lambda t:t+OP if t<15.5 else t+OP-CUT
def filt(s,k,f,o=2):return sosfilt(butter(o,f,k,fs=R,output='sos'),s,axis=0)
def stem(k):
    w=wave.open(f'stems/{k}.wav');x=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2)/32768;y=np.zeros((N,2));q=min(N,len(x));y[:q]=x[:q];return y
def pan(x,p):return np.stack([x[:,0]*np.sqrt(1-p),x[:,1]*np.sqrt(1+p)],1)
dry=np.zeros((N,2));wet=np.zeros((N,2));LV={}
#            level pan  room  low cut  high cut
for k,(g,p,r,lo,hi) in dict(guitar=(1.2,-.22,.22,150,11000),bass=(.8,0,.04,40,3800),keys=(.7,.18,.3,220,7000),vibes=(4.3,.12,.5,250,11000),pad=(.9,0,.5,180,5000),drums=(2.1,.05,.16,50,11000)).items():
    x=pan(filt(filt(stem(k),'high',lo),'low',hi),p)*g;x=x+(filt(x,'high',1800,1)*{'guitar':.9,'vibes':.6,'keys':.5}.get(k,0));LV[k]=np.sqrt((x**2).mean());dry+=x;wet+=x*r
fx=np.zeros((N,2));fw=np.zeros((N,2))
def add(s,t,g,p=0,rev=.2):# t is the film's clock
    i=int(t*R);s=s[:max(0,N-i)];st=np.stack([s*np.sqrt((1-p)/2),s*np.sqrt((1+p)/2)],1)*g;fx[i:i+len(s)]+=st;fw[i:i+len(s)]+=st*rev
def noise(d):return rng.standard_normal(int(d*R))
def env(d,xs,ys):n=int(d*R);return np.interp(np.arange(n)/n,xs,ys)
def tap(v):# a soft laptop key: a short padded thump, no click
    n=int(.05*R);t=np.arange(n)/R;return filt(rng.standard_normal(n)*np.exp(-t*150),'band',[500*v,2300*v])+.35*np.sin(2*np.pi*150*v*t)*np.exp(-t*110)
def air(d,lo,hi,peak):return filt(noise(d),'band',[lo,hi])*env(d,[0,peak,1],[0,1,0])**1.6
for t,k in m['keys']:
    if 31.5<t<38.2 or k=='w':continue
    v,g={'k':(rng.uniform(.9,1.1),rng.uniform(.045,.065)),' ':(.7,.07),'b':(.8,.05),'a':(1.1,.035)}[k];add(tap(v),F(t),g,rng.uniform(-.2,.2),.1)
for a in(.4,1.05,3.5,4.1):add(tap(1.5),a,.07,-.1,.08);add(tap(1.8),a+.07,.035,-.1,.08)
# the camera leaves the page: a breath, no whoosh
add(filt(air(1.5,180,1500,.62),'low',1200),4.25,.05,-.15,.6);add(filt(air(1.5,180,1500,.62),'low',1200),4.25,.05,.15,.6)
# salt, butter, heat, a whisk
x=np.zeros(int(3*R))
for i in range(900):
    a=int((M['pinch']+.45+.95*(i/900)**.8+rng.uniform(0,.1) if i>13 else 1.0+i*.05)*R)
    if a<len(x)-200:x[a:a+200]+=rng.standard_normal(200)*np.exp(-np.arange(200)/rng.uniform(8,30))*rng.uniform(.3,1)
add(filt(filt(x,'high',3500),'low',9000),F(0),.03,0,.15)
for a in(M['one']-.2,M['three']-.05):add(air(.8,250,1100,.45),F(a),.05,.3,.25)
n=int(2*R);e=np.interp(np.arange(n)/R,[0,.15,1.3,1.75,2],[0,.3,1,.8,0]);z=rng.standard_normal(n)*e*.3
for q in rng.integers(0,n-400,420):z[q:q+300]+=rng.standard_normal(300)*np.exp(-np.arange(300)/rng.uniform(8,40))*rng.uniform(.2,1)*e[q]
add(filt(filt(z,'high',2500),'low',9000),F(M['stick']+.37),.028,.05,.12)
add(filt(noise(1.7),'low',300)*env(1.7,[0,.2,.7,1],[0,1,.7,0]),F(M['high']),.09,0,.2)
n=int(1.4*R);t=np.arange(n)/R;add(filt(rng.standard_normal(n),'band',[1500,5200])*(.5+.5*np.sin(2*np.pi*7*t))**2*env(1.4,[0,.25,.75,1],[0,1,1,0]),F(M['fast'])-.15,.028,.25,.15)
add(filt(noise(2.2),'low',420)*env(2.2,[0,.5,1],[0,1,0]),F(M['hours']),.06,0,.25)
# a warm room, then the whole mix held together gently
n=int(2.1*R);ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/R*3.1)[:,None];ir[:int(.018*R)]=0;ir=filt(filt(ir,'low',4800),'high',220);ir/=np.sqrt((ir**2).sum(0))
room=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
music=dry+room(wet)*.8;mus=np.sqrt((music**2).mean());out=music/mus*.12+(fx+room(fw)*.6)*2.4
lvl=np.sqrt(fftconvolve((out**2).mean(1),np.hanning(int(.25*R))/np.hanning(int(.25*R)).sum(),'same').clip(1e-9));gain=np.minimum(1,(.13/lvl)**.45);out*=gain[:,None]
k=int(1.4*R);out[-k:]*=(np.linspace(1,0,k)**1.3)[:,None];pk=np.abs(out).max();out=np.tanh(out/pk*1.35)/np.tanh(1.35)*.8
w=wave.open('sound.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((out*32767).astype('<i2').tobytes())
print({k:round(20*np.log10(v),1) for k,v in LV.items()},'effects',round(20*np.log10(2.4*np.sqrt((fx**2).mean())/.12),1),'dB under the music')
print(' '.join(f'{20*np.log10(np.sqrt((out[i*R:(i+1)*R]**2).mean())+1e-9):.0f}' for i in range(int(D))))
S=np.abs(np.fft.rfft(out.mean(1)))**2;f=np.fft.rfftfreq(N,1/R)
print('energy by band %',{f'{a}-{b}':round(100*S[(f>=a)&(f<b)].sum()/S.sum(),1) for a,b in((0,60),(60,250),(250,1000),(1000,4000),(4000,16000))})
