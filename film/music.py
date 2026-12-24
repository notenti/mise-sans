"""The music: one bossa from the first frame to the last, played by sampled instruments (FluidR3, MIT licence) through FluidSynth.
Everything that lands on a picture is a note from the chord that is sounding. Writes one wav per instrument into stems/."""
import json,os,random,subprocess,mido
from concurrent.futures import ThreadPoolExecutor
random.seed(11);B=.5;M=json.load(open('meta.json'))['M'];OP,CUT=5.5,2.5
F=lambda t:(t+OP if t<15.5 else t+OP-CUT)                     # the picture's clock to the film's
V=dict(F=(41,[57,60,64,67]),Dm=(38,[57,60,64,65]),Gm=(43,[58,62,65,69]),C=(36,[58,62,64,69]),Am=(45,[55,60,64,67]),D7=(38,[54,60,63,69]),Bb=(46,[57,60,62,65]),G=(43,[53,59,64,69]),C7=(36,[58,61,64,70]),
 Bbm=(46,[56,61,65,67]),Db=(37,[56,60,63,65]),Gb=(42,[58,61,65,68]),Ab=(44,[55,60,63,67]),Abo=(44,[56,59,62,65]),E7=(40,[56,62,64,71]),Cs=(36,[58,60,65,69]),F6=(41,[57,62,67,72]))
# sections: first beat, chords as name:beats, what plays
SEC=[(0,'F:2 Dm:2 Gm:1 C:1','g'),(6,'F:2 Dm:1 Gm:1 C:1','gbse'),(11,'F:2 Dm:2 Gm:1 C:1','gbs'),(17,'Bb:2 Am:2 D7:2','gbske'),(23,'Gm:2 C:2 F:2 D7:1','gbskr'),(30,'Gm:2 C7:2','be'),(34,'F:2','gbskrc'),
 (36,'Bb:2 Am:2','gbskr'),(40,'Gm:1 C7:1','gbskrc'),(42,'F:2 E7:2 D7:1','gbse'),(47,'Gm:2 C:2 Am:2 D7:2 Gm:1 C:1','bke'),(57,'Db:2 Gb:2','ep'),(61,'Cs:1.5','p'),(62.5,'F:2 Gm:2 Am:2.5','gsep'),
 (69,'Cs:1','e'),(70,'F:2 Dm:2 Gm:2 C:2 F:2 Bb:1 C:1','gbskrc'),(82,'Bb:3 Am:2 Gm:1 C:1','ep'),(89,'F6:7.5','gep')]
N={k:[] for k in('guitar','bass','keys','vibes','pad','drums')}
def n(k,t,p,v,d):N[k].append((max(0,t+random.gauss(0,.004)),p,int(min(120,max(8,v*random.uniform(.92,1.08)))),d))
def strum(t,ps,v,d,up=0):
    for i,p in enumerate(ps[::-1] if up else ps):n('guitar',t+i*.011,p,v-i*2,d)
for a,cs,play in SEC:
    x=a;prev=None
    for c in cs.split():
        nm,b=c.split(':');b=float(b);root,ps=V[nm];t=x*B;k=int((x-a)*2)                 # k counts eighths from the start of the section
        if 'g' in play:
            if a==0:                                                                      # the opening: the guitar alone, picked
                for i in range(int(b*2)):n('guitar',t+i*B/2,([root+12]+ps+ps[::-1])[i],54 if i==0 else 44,.9)
            elif nm=='F6':
                for i,p in enumerate([41,48,57,62,67,72]):n('guitar',t+i*.045,p,66-i*2,3.6)
            else:
                for i in range(int(b*2)):
                    j=(k+i)%16
                    if j in(0,3,6,8,11,14) or (i==0 and b>=1):strum(t+i*B/2,ps,62 if i==0 else 48,.34 if j in(3,11) else .5,j in(3,11))
        if 'b' in play:
            r=root if root<46 else root-12
            n('bass',t,r,82,min(b*B*.72,.72))
            if b>=2:n('bass',t+1.5*B/1,r+7 if r+7<50 else r-5,60,.22)
            if b>=1.5 and 'k' in play and b<2:n('bass',t+B,r+12,50,.2)
        if 'e' in play:
            for i,p in enumerate(ps):n('keys',t+i*.008,p,46 if a!=89 else 52,b*B*.96)
            if a in(82,89):n('keys',t,root if root>40 else root+12,48,b*B)
        if 'p' in play:
            for p in[root+12 if root<44 else root]+ps[1:]:n('pad',t,p,44,b*B+.25)
        x+=b
    end=x
    for i in range(int((end-a)*2)):                                                        # drums, in straight eighths so the ball and the clock sit on them
        t=(a+i/2)*B;j=i%16
        if 's' in play:n('drums',t,82,(52 if i%2==0 else 36)-(8 if a in(6,42,62.5) else 0),.1)
        if 'k' in play:
            if j in(0,3,4,7,8,11,12,15):n('drums',t,36,58 if j%4==0 else 40,.1)
            if j in(0,3,6,10,13):n('drums',t,37,46,.1)
        if 'r' in play:n('drums',t,42 if i%4!=2 else 44,34 if i%2 else 44,.1)
        if 'c' in play:
            for q,p in((0,63),(.5,64)):
                if (j,q) in((1,.5),(2,0),(3,.5),(5,0),(6,.5),(7,0),(9,.5),(10,0),(12,.5),(14,0),(15,0),(15,.5)):n('drums',t+q*B/2,p,46,.1)
fill=lambda b,ps=((0,63),(.25,63),(.5,64),(.75,64)):[n('drums',(b+q)*B,p,50+q*22,.1) for q,p in ps]
for b in(10,16,22,41,69):fill(b)
for b in(34,70):n('drums',b*B,49,46,2)
def ring(t,ps,v=56,g=.07,d=1.6):
    for i,p in enumerate(ps):n('vibes',t+i*g,p,v-i,d)
# the vibraphone plays what is seen
for a,p in((1.5,60),(2.0,60),(2.25,60),(2.5,60)):n('guitar',a,p,34,.12)
ring(3.0,[65,69,72,76,79,84],56,.06,2.2);ring(4.5,[74,77],40,.25,1)
ring(F(M['pinch']),[77,84],50,.09);ring(F(M['one']),[74],50);ring(F(M['three']),[74,77,81],58,.11)
ring(F(M['stick']),[70,74],50,.1);[n('vibes',F(M['stick'])+1.4+i*B/2,p,42,.8) for i,p in enumerate((76,79,77,74,72))]
ring(F(M['low']),[70],42);ring(F(M['high']),[69,72,76,79,84],62,.055,2)
ring(F(12.75),[74],40);ring(F(M['fast']),[70,73,76,82],58,.06)
for i,p in enumerate((65,67,69,72,74,77,79,81)):n('vibes',F(M['bake'])+i*.13,p,40+i*3,.5)         # the mercury climbs a scale
ring(F(M['bake'])+1.13,[84,88],58,.02,2);n('drums',F(M['bake'])+1.13,81,46,1)
ring(F(M['m10']),[74,77],50,.05);ring(F(M['m15']),[76,79],52,.05);ring(F(M['m20']),[77,81],54,.05);ring(F(M['m45']),[81,84,86],58,.05)
for at,gap,c in((M['m10']-.45,.17,2),(M['m15']-.05,.17,1),(M['m20']-.1,.17,1),(M['m45']-.05,.12,5)):
    for i in range(c):n('drums',F(at)+i*gap+.05,76 if i%2 else 77,58,.1)
for i,p in enumerate((80,77,75,72,70,68,65)):n('vibes',F(M['hours'])+i*.27,p,46-i*3,1.4)              # four hours sink
for a,ps in((28.25,[72,76,79]),(29.2,[74,77,82]),(30.15,[76,79,84,88])):ring(F(a)+.08,ps,50,.08,1.8)      # three sunrises, each a step higher
TUNE=[69,72,76,72,74,77,76,74,70,74,77,81,79,76,74,70,69,72,77,81,82,81,79]
hops=[M['page']+.5+i*.25 for i in range(len(TUNE))]
for i,(h,p) in enumerate(zip(hops,TUNE)):n('vibes',F(h),p,66 if i%2==0 else 56,.55)
for i,p in enumerate((77,81,84,81,89)):n('vibes',F(38.6)+i*.5,p,40,2.4)
for a,v in((42.25,64),(42.55,44),(42.75,32)):n('vibes',F(a),89,v,2)                                    # the dot lands, bounces, lands
ring(F(42.75)+.55,[72,77,81,84],36,.13,3)
# a melody note a semitone away from the chord it lands on moves to the nearest note of that chord
SPAN=[]
for a,cs,_ in SEC:
    x=a
    for c in cs.split():nm,b=c.split(':');SPAN.append((x*B,(x+float(b))*B,nm));x+=float(b)
moved=0
for i,(t,p,v,d) in enumerate(N['vibes']):
    nm=next((q for a,b,q in SPAN if a-.03<=t<b-.03),'F6');pcs={V[nm][0]%12,(V[nm][0]+2)%12 if nm not in('C7','D7','E7','Abo') else V[nm][0]%12}|{q%12 for q in V[nm][1]}
    if p%12 not in pcs and any((p-q)%12 in(1,11) for q in pcs):
        N['vibes'][i]=(t,min(range(p-3,p+4),key=lambda q:(q%12 not in pcs,abs(q-p))),v,d);moved+=1
N['vibes']=list({(round(t,2),p):(t,p,v,d) for t,p,v,d in N['vibes']}.values());print('moved',moved,'of',len(N['vibes']))
PR=dict(guitar=24,bass=32,keys=4,vibes=11,pad=89,drums=40);os.makedirs('stems',exist_ok=True)
def render(k):
    m=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();m.tracks.append(tr);ch=9 if k=='drums' else 0
    ev=[(0,0,mido.Message('program_change',channel=ch,program=PR[k]))]
    for t,p,v,d in N[k]:ev+=[(t,2,mido.Message('note_on',channel=ch,note=p,velocity=v)),(t+d,1,mido.Message('note_off',channel=ch,note=p))]
    last=0
    for t,_,g in sorted(ev,key=lambda e:e[:2]):
        q=round(t*960);tr.append(g.copy(time=q-last));last=q                                             # 120 bpm: 960 ticks a second
    tr.append(mido.Message('control_change',channel=ch,control=7,value=100,time=2400));m.save(f'stems/{k}.mid')
    subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-g','.6','-r','44100','-F',f'stems/{k}.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f'stems/{k}.mid'],check=True,stdout=subprocess.DEVNULL)
with ThreadPoolExecutor(4) as e:list(e.map(render,PR))
