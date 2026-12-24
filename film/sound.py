"""Score and sound for the film, synthesised from the same marks that drive the picture."""
import json,wave,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
R=44100;m=json.load(open('meta.json'));M=m['M'];CUT=2.5;OP=5.5;D=M['fin']-CUT+OP;N=int(D*R);rng=np.random.default_rng(7)
dry=np.zeros((N,2));wet=np.zeros((N,2));hz=lambda n:440*2**((n-69)/12)
def add(s,t,g=1,pan=0,rev=.3):
    if 15.4<=t<17.5:return            # the scene that was cut
    if t>=17.5:t-=CUT
    t+=OP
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
def chord(ns,t,g=.1):
    for i,n in enumerate(ns):add(key(n),t+i*.045,g,(-.5+i/len(ns)),.5)

for t,k in m['keys']:
    if 31.5<t<38.2 or k=='w':continue
    v,g={'k':(rng.uniform(.88,1.14),rng.uniform(.11,.17)),' ':(.62,.19),'b':(.78,.13),'a':(1.3,.07)}[k];p=rng.uniform(-.25,.25)
    add(tick(v),t,g,p,.12);add(tick(v*1.25),t+rng.uniform(.045,.07),g*.3,p,.1)   # down, and the softer way up
B=.5
def tock(v):
    t=np.arange(int(.09*R))/R;return np.sin(2*np.pi*1150*v*t)*np.exp(-t*75)+.5*np.sin(2*np.pi*2900*v*t)*np.exp(-t*150)
def pluck(n,d=.9):# marimba
    t=np.arange(int(d*R))/R;f=hz(n);return (np.sin(2*np.pi*f*t)*np.exp(-t*7)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*24))*np.minimum(1,t/.002)
def bass(n,d=.42):
    t=np.arange(int(d*R))/R;f=hz(n);return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*4)*np.minimum(1,t/.005)*np.clip((d-t)/.05,0,1)
def glide(f,g=None):# a tone that follows a curve of pitches, one value a sample
    p=np.cumsum(f)/R*2*np.pi;y=np.sin(p)+.3*np.sin(2*p);return y if g is None else y*g
t=np.arange(int(.35*R))/R;kick=np.sin(2*np.pi*np.cumsum(46+75*np.exp(-t*38))/R)*np.exp(-t*11)
def noise(d,k):return rng.standard_normal(int(d*R))*np.exp(-np.arange(int(d*R))/R*k)
hat=filt(noise(.05,90),'high',7000);clap=filt(noise(.16,30),'band',[900,3200])
# 0 the font menu: the same dull note for every ordinary font, then the one that isn't
for a,g in((1.05,.2),(3.5,.2),(4.1,.16)):add(tick(1.5),a-OP,g,-.2,.1);add(tick(1.9),a-OP+.06,g*.5,-.2,.1)
add(tick(.7),.36-OP,.16,.1,.1);add(tick(1),.42-OP,.18,.1,.1)
for a in(1.5,2.,2.25,2.5):add(pluck(53,.35),a-OP,.2,-.2,.12);add(tick(.8),a-OP,.1,-.2,.1)
for i in range(6):add(kick,i*B-OP,.16,0,.03)
for i in range(4):add(kick,3+i*B-OP,.27,0,.03);add(hat,3+(i+.5)*B-OP,.05,.3,.15);add(bass((41,45,48,53)[i]),3.25+i*B-OP,.13,0,.05)
chord([53,60,65,69,72,76,79],3-OP,.1);padat([41,53,57,60,64],3-OP,2.0,.022,cut=1500,a=.1,r=.5);add(whoosh(.7,200,2400,.4),2.93-OP,.2,-.2,.3)
for i,q in enumerate((77,79,84,89)):add(pluck(q),3.12+i*.12-OP,.12,-.4+.25*i,.4)
add(whoosh(.7,250,1800,.6),-.4,.16,-.2,.3)
# 1 salt: every grain
x=np.zeros(int(3*R))
for i in range(900):
    a=int((M['pinch']+.45+.95*(i/900)**.8+rng.uniform(0,.1) if i>13 else 1.0+i*.05)*R)
    if a<len(x)-200:x[a:a+200]+=rng.standard_normal(200)*np.exp(-np.arange(200)/rng.uniform(8,30))*rng.uniform(.3,1)
add(filt(x,'high',3500),0,.075,0,.15);chord([65,72,77],M['pinch'],.07);add(whoosh(.7,300,2600,.8),2.55,.13,0,.3)
# 2 cups: one note, then three
chord([53,60,65,69,72],3,.085);add(whoosh(.9,200,1100,.5),M['one']-.2,.16,.3,.3)
for i,n in enumerate((69,72,77)):add(pluck(n),M['three']+i*.11,.2,-.3+.3*i,.4);add(whoosh(.5,220,1300,.4),M['three']-.1+i*.11,.09,-.4+.4*i,.3)
for _ in range(14):add(blip(rng.uniform(300,900)),rng.uniform(3.6,5.6),rng.uniform(.01,.035),rng.uniform(-.6,.8),.4)
# 3 pan: a plop, then the sizzle grows with the puddle
t=np.arange(int(.3*R))/R;add(np.sin(2*np.pi*np.cumsum(170*np.exp(-t*9)+60)/R)*np.exp(-t*13),M['stick']+.35,.42,0,.15);add(clap,M['stick']+.37,.12,0,.2)
n=int(2.0*R);e=np.interp(np.arange(n)/R,[0,.15,1.3,1.75,2.0],[0,.35,1,.8,0]);z=filt(rng.standard_normal(n),'high',5200)*e*.35
for q in rng.integers(0,n-400,420):z[q:q+300]+=rng.standard_normal(300)*np.exp(-np.arange(300)/rng.uniform(8,40))*rng.uniform(.2,1.1)*e[q]
add(filt(z,'high',1800),M['stick']+.37,.085,.05,.12);chord([62,65,69,76],6,.08);chord([60,64,69,72],7.5,.07)
# 4 burner
add(whoosh(.6,120,700,.7),9.2,.22,0,.3);chord([50,57,62,65],9.75,.08);add(whoosh(1.0,120,600,.3),M['low'],.1,0,.3)
for i,q in enumerate((57,62,65,69,74,77)):add(key(q),M['high']+i*.06,.085,-.5+.2*i,.5)
n=int(1.6*R);e=np.interp(np.arange(n)/R,[0,.25,1.2,1.6],[0,1,.8,0]);add(filt(rng.standard_normal(n),'low',420)*e*(1+.35*np.sin(np.arange(n)/R*70)),M['high'],.2,0,.2);add(whoosh(.9,200,2600,.35),M['high']-.05,.2,0,.3)
padat([38,50,57,62],M['high'],1.0,.024,cut=1500,a=.2,r=.4)
# 5 mixer: the motor
n=int(3*R);x=np.arange(n)/R+12.55;f=np.interp(x,[12.5,12.9,M['fast']-.05,M['fast']+.4,15.2,15.6],[40,98,98,220,226,90]);p=np.cumsum(f)/R*2*np.pi;g=np.interp(x,[12.55,12.8,M['fast'],M['fast']+.35,15.25,15.55],[0,.6,.6,1,1,0])
y=sum(np.sin(h*p)/h for h in range(1,9))*(1+.3*np.sin(p/9));add(filt(y*g,'low',1500),12.55,.06,.2,.12);chord([58,65,70,74],12.5,.08);chord([60,67,72,76,79],M['fast'],.085)
for i in range(16):add(blip(rng.uniform(500,1500),.09),M['fast']+.25+rng.uniform(0,.7),.035,rng.uniform(-.9,.9),.3)
# 6 into the oven
add(whoosh(.75,250,3600,.9),17.55,.24,0,.3)
# 7 the mercury climbs as the picture does
n=int(1.5*R);x=np.arange(n)/R;v=np.clip(x/1.17,0,1);v=1+1.9*(v-1)**3+.9*(v-1)**2;add(filt(glide(220*2**(v*2),np.interp(x,[0,.05,1.0,1.5],[0,1,.7,0])),'low',2400),M['bake']-.02,.075,.35,.4)
padat([53,57,60,64],18.1,1.9,.018,cut=1200);bell=np.sin(2*np.pi*hz(89)*np.arange(int(1.8*R))/R)*np.exp(-np.arange(int(1.8*R))/R*3.2);add(bell,M['bake']+1.12,.13,.3,.6);add(bell[::1]*0+np.sin(2*np.pi*hz(89)*2.76*np.arange(len(bell))/R)*np.exp(-np.arange(len(bell))/R*8),M['bake']+1.12,.05,.3,.5)
add(whoosh(.8,150,2000,.6),20.3,.22,0,.3)
# 8 the clock: a tock for every five minutes, then the hours burn
for at,gap,c in((M['m10']-.45,.17,2),(M['m15']-.05,.17,1),(M['m20']-.1,.17,1),(M['m45']-.05,.12,5)):
    for i in range(c):add(tock(1 if i%2 else .84),at+i*gap+.06,.17,.2*(-1)**i,.35)
for k,q in(('m10',(65,69,72)),('m15',(67,70,74)),('m20',(69,72,76)),('m45',(72,76,79,84))):chord(q,M[k],.09)
padat([53,57,60],20.9,3.7,.015,cut=1100)
h=M['hours']-.1;t=np.arange(int(2.3*R))/R;f=hz(57)*2**(-t*.85);y=sum(np.sin(2*np.pi*np.cumsum(f*q)/R)/q for q in(1,2,3,1.5));add(filt(y*np.minimum(1,t/.2)*np.clip((2.3-t)/1.0,0,1),'low',700),h,.085,0,.6)
for i in range(4):add(pluck(60-i*5),h+(i+1)*.36,.2,0,.5)
add(whoosh(2.0,90,520,.6),h,.2,0,.25)
# 9 three days: crickets, then a chord and a bird for every sunrise
for a,b in((27.5,28.2),(29.02,29.3),(29.98,30.25)):
    q=a
    while q<b:
        for i in range(3):t=np.arange(int(.022*R))/R;add(np.sin(2*np.pi*4300*t)*np.sin(np.pi*t/.022),q+i*.032,.022,.6*(-1)**i,.4)
        q+=.21
for d,(a,c) in enumerate(((28.25,[53,60,65,69]),(29.2,[55,62,67,70]),(30.15,[57,64,69,72,76]))):
    chord(c,a+.1,.09);add(whoosh(.9,200,900,.45),a,.07,0,.4)
    for i in range(3+d):
        t=np.arange(int(.09*R))/R;add(np.sin(2*np.pi*np.cumsum(2500+900*np.sin(t*70+d)+i*160)/R)*np.sin(np.pi*t/.09),a+.42+i*.12,.03,.5-.3*d,.5)
# 10 the ball plays the recipe
tune=[65,72,69,77,72, 67,74,70,69,77,74, 69,81,77,76,72, 67,82,74,79, 65,77,72,81]
hops=[k[0] for k in m['keys'] if k[1]=='w' and k[0]>31.9]
for i,h in enumerate(hops):
    q=tune[i%len(tune)];add(pluck(q),h,.2,-.4+.8*(i%5)/4,.35);add(pluck(q+12,.5),h,.05,.3,.4)
for i,c in enumerate(([53,57,60,64],[55,58,62,65],[57,60,64,69],[55,58,62,67],[53,57,60,65],[60,64,67,72])):padat(c,32+i,1.0,.013,cut=1300,a=.05,r=.3)
add(whoosh(.6,200,1700,.5),31.4,.18,0,.3)
# 11 the moon
add(whoosh(1.0,150,900,.5),37.8,.16,0,.5);padat([46,53,57,62,65],38.2,2.4,.022,cut=800)
for i,q in enumerate([77,81,84,89,86,81]):add(key(q,2.6),38.6+i*.2,.045,.3-.12*i,.9)
# 12 the title; the dot lands, bounces, lands
chord([53,60,65,69,72,76,79,84],41.45,.11);padat([41,53,60,64,67,69],41.4,2.6,.022,cut=1500,a=.3,r=1.0);add(whoosh(.6,200,2200,.5),41.15,.2,0,.4)
for a,g,q in((42.25,.34,81),(42.55,.18,81),(42.75,.09,81)):add(pluck(q,1.4),a,g,-.35,.6);add(blip(520,.09),a,g*.3,-.35,.3)
# drums and bass, in and out so that no scene sits on the same groove
for a,b,st,bl in((3,5.9,'k',(41,41,45,48)),(6,9.2,'h',(38,45,50,45)),(10,12.4,'kh',(38,38,38,45)),(12.5,15.3,'khh',(46,46,48,48)),(18.5,20.2,'h',(41,45,48,53)),(21,24.9,'kh',(41,41,43,45)),(28.5,31.3,'h',(41,43,45,45)),(32,37.6,'khh',(41,43,45,43,41,48))):
    q=a;i=0
    while q<b:
        if 'k' in st:add(kick,q,.27,0,.03)
        add(bass(bl[(i//2)%len(bl)] if len(bl)>4 else bl[i%4]),q+(B/2 if 'k' in st else 0),.13,0,.05)
        if 'h' in st:add(hat,q+B/2,.045,.3,.15)
        if 'hh' in st:add(hat,q+B/4,.02,-.3,.15);add(hat,q+B*.75,.025,-.3,.15)
        q+=B;i+=1
n=int(2.6*R);ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/R*2.6)[:,None];ir=np.stack([filt(ir[:,c],'low',4200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
out=dry+np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)*.75
f=np.ones(N);k=int(1.1*R);f[-k:]=np.linspace(1,0,k)**1.5;out*=f[:,None]
out=np.tanh(out/np.abs(out).max()*2.1);out*=.88/np.abs(out).max()
w=wave.open('sound.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((out*32767).astype('<i2').tobytes())

