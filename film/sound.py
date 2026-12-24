import json,numpy as np,wave
R=44100;m=json.load(open('meta.json'));M=m['M'];N=int((m['DUR']+.3)*R);out=np.zeros((N,2));rng=np.random.default_rng(4)
def add(x,t,g=1,pan=0,rev=0):
    i=int(t*R);x=np.asarray(x)*g;j=min(N,i+len(x));
    if i<0 or j<=i:return
    x=x[:j-i];out[i:j,0]+=x*np.cos((pan+1)*np.pi/4)*1.2;out[i:j,1]+=x*np.sin((pan+1)*np.pi/4)*1.2
T=lambda d:np.arange(int(d*R))/R
def filt(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);F*=1/(1+(lo/np.maximum(f,1))**4)*1/(1+(f/hi)**4);return np.fft.irfft(F,len(x))
noise=lambda d,lo,hi:(lambda x:x/(np.abs(x).max()+1e-9))(filt(rng.standard_normal(int(d*R)),lo,hi))
fade=lambda x,a,b:x*np.minimum(1,np.arange(len(x))/(a*R+1))*np.minimum(1,(len(x)-np.arange(len(x)))/(b*R+1))
def mar(f,d=.7):t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*17)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*40))*np.minimum(1,t*600)
def bass(f,d=.42):t=T(d);return np.tanh(1.6*np.sin(2*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t*200)
def pad(fs,d):t=T(d);return fade(sum(np.sin(2*np.pi*f*t+.4*np.sin(2*np.pi*.23*t+i))+.3*np.sin(4*np.pi*f*1.002*t) for i,f in enumerate(fs))/len(fs),.7,1.2)
def sweep(f0,f1,d):t=T(d);f=f0*(f1/f0)**(t/d);return np.sin(2*np.pi*np.cumsum(f)/R)
n2f=lambda n:440*2**((n-69)/12)
hits={}
for e in m['SFX']:
    k,t=e['n'],e['t'];d=e.get('d',1);g=e.get('g',1)
    if d<=0:continue
    if k=='key':add(noise(.03,900+900*e['v'],6500)*np.exp(-T(.03)*150),t,.36,(e['v']-.5)*.4);add(np.sin(2*np.pi*(170+60*e['v'])*T(.035))*np.exp(-T(.035)*110),t,.26)
    elif k=='del':add(noise(.022,1800,8500)*np.exp(-T(.022)*190),t,.27,(e['v']-.5)*.4)
    elif k=='switch':add(mar(n2f(79)),t,.28);add(mar(n2f(86)),t+.09,.28)
    elif k=='whoosh':x=noise(.55,300,2600);add(fade(x,.25,.28),t,.24*g)
    elif k=='crack':
        for i in range(7):add(noise(.012,2500,11000)*np.exp(-T(.012)*300),t+.006*i*i,.5/(1+i*.3))
        add(fade(noise(.12,200,900),.01,.1),t+.05,.3)
    elif k=='sizzle':
        x=noise(d,3000,11000)*(.75+.25*np.interp(np.arange(int(d*R)),np.linspace(0,d*R,max(4,int(d*14))),rng.random(max(4,int(d*14)))));add(fade(x,.12,.25),t,.17*g)
        for _ in range(int(d*16*g)):add(noise(.008,2000,9000)*np.exp(-T(.008)*400),t+rng.random()*d,.22*rng.random()*g,rng.random()-.5)
    elif k=='tick':
        for i in range(int(d/.5)):add(noise(.012,2200,5200)*np.exp(-T(.012)*300),t+i*.5,.22,.35)
    elif k=='burn':
        x=noise(d,90,700);add(fade(x,1.2,.05),t,.34);n=int(d/.05);tt=0;gap=.3
        while tt<d-.05:add(noise(.01,2200,5200)*np.exp(-T(.01)*300),t+tt,.2,.35);gap=max(.045,gap*.86);tt+=gap
        add(fade(sweep(98,46,d),.2,.05),t,.24)
    elif k=='alarm':
        i=0
        while i/2<d-.02:x=np.sign(np.sin(2*np.pi*2950*T(.2)))*.5+np.sin(2*np.pi*2950*T(.2));add(fade(x,.004,.01),t+i/2,.12);i+=1
    elif k=='rewind':x=sweep(260,1900,d)*(.6+.4*np.sin(2*np.pi*23*T(d)));add(fade(x,.05,.06),t,.1);add(fade(noise(d,1200,7000)*(.5+.5*np.sin(2*np.pi*17*T(d))),.1,.1),t,.16)
    elif k=='toss':add(fade(sweep(300,900,.34),.02,.2),t,.13);add(fade(noise(.3,500,3000),.1,.18),t,.16)
    elif k=='land':add(np.sin(2*np.pi*np.cumsum(120*np.exp(-T(.2)*9)+50)/R)*np.exp(-T(.2)*16),t,.55);add(fade(noise(.35,2500,10000),.005,.3),t,.3)
    elif k=='plop':add(fade(sweep(520,190,.12),.004,.05),t,.35)
    elif k=='pop':add(mar(n2f([72,76,79][e['i']]+12),.4),t,.3,[-.4,0,.4][e['i']])
    elif k=='pour':
        x=noise(d,250,1700)*np.linspace(.4,1,int(d*R));add(fade(x,.15,.35),t,.3)
        for _ in range(int(d*20)):f=280+rng.random()*520;add(fade(sweep(f,f*1.7,.07),.008,.04),t+rng.random()*d,.09,rng.random()-.5)
    elif k in('fwd','bwd'):
        s=[60,64,67,72,76];s=s if k=='fwd' else s[::-1]
        for i,n in enumerate(s):add(mar(n2f(n+12),.5),t+i*.17,.24,(-.5+i*.25)*(1 if k=='fwd' else -1))
    elif k=='ding':add(mar(n2f(91),1.2),t,.3);add(np.sin(2*np.pi*n2f(103)*T(1))*np.exp(-T(1)*5),t,.07)
    elif k=='hit':
        b=[48,53,60][e['i']];add(np.sin(2*np.pi*np.cumsum(90*np.exp(-T(.35)*10)+48)/R)*np.exp(-T(.35)*9),t,.7);[add(mar(n2f(b+q),.9),t,.24,p) for q,p in((12,-.3),(16,0),(19,.3),(24,0))]
    elif k=='drain':add(fade(sweep(520,110,d)*(.6+.4*np.sin(2*np.pi*np.cumsum(np.linspace(6,22,int(d*R)))/R)),.05,.25),t,.15);add(fade(noise(d,200,1100),.1,.3),t,.2)
    elif k=='night':
        for i,n in enumerate((84,79,76,72)):add(mar(n2f(n),1.4),t+i*.22,.2,.4-i*.2)
    elif k=='title':[add(mar(n2f(n),2.2),t+i*.07,.24,p) for i,(n,p) in enumerate(((60,-.4),(67,0),(72,.2),(76,.4),(84,0)))]
# a small kitchen band; it stops dead when the egg burns
B=60/112
def groove(a,b,seed,lv=1):
    r=np.random.default_rng(seed);ch=[(48,(60,64,67,71)),(45,(60,64,69,72)),(53,(60,65,69,72)),(43,(59,62,67,71))];i=0;t=a
    while t<b-.05:
        bar=(i//8)%4;st=i%8;ro,c=ch[bar]
        if st in(0,3,6):add(bass(n2f(ro-12)),t,.2*lv)
        if st in(0,2,3,5,6):add(mar(n2f(c[(st*3+bar)%4]+12*(st==5)),.5),t,.15*lv,(-1)**st*.35)
        if st%2:add(noise(.03,5000,12000)*np.exp(-T(.03)*120),t,.07*lv,.2)
        if st==4:add(noise(.06,900,4000)*np.exp(-T(.06)*60),t,.17*lv,-.1)       # spoon on a pan
        t+=B/2;i+=1
groove(M['mise']+.05,M['hours']+.05,1);groove(M['rewEnd']+.05,M['full'],2);groove(M['ta'],M['w1']-.1,3,.6)
add(pad([n2f(n) for n in(48,55,60,64,71)],m['DUR']-M['night']+.2),M['night'],.19)
for i in range(18):
    t=M['night']+.8+i*.36
    if t<m['DUR']-.4:
        for q in range(3):add(np.sin(2*np.pi*4300*T(.03))*np.hanning(int(.03*R)),t+q*.045,.022,.6)
# a little room
ir=rng.standard_normal((int(.5*R),2))*np.exp(-np.arange(int(.5*R))/R*11)[:,None];L=N+len(ir)
wet=np.stack([np.fft.irfft(np.fft.rfft(out[:,c],L)*np.fft.rfft(ir[:,c],L),L)[:N] for c in(0,1)],1);out=out+wet*(.13*np.abs(out).max()/np.abs(wet).max()*2.2)
out[-int(.5*R):]*=np.linspace(1,0,int(.5*R))[:,None];out=np.tanh(out/np.percentile(np.abs(out),99.9)*.85);out*=.89/np.abs(out).max()
w=wave.open('sound.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((out*32767).astype('<i2').tobytes());print('ok',N/R)
