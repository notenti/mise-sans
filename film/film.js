const $=i=>document.getElementById(i),C=$('c').getContext('2d'),O=$('o').getContext('2d'),W=1920,H=1080,PI=Math.PI,TAU=2*PI;
const INK='#17140F',CREAM='#FFF3D9',YOLK='#FFC21A',RED='#F0452B',ORANGE='#FF8A1F',NAVY='#141A3C',BUTTER='#FFD54A',WHITE='#FFFFFF';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,k)=>a+(b-a)*k,pr=(t,a,d)=>cl((t-a)/d),
 out=x=>1-Math.pow(1-x,3),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,inn=x=>x*x*x,
 pop=x=>x<=0?0:x>=1?1:1-Math.pow(2,-9*x)*Math.cos(x*TAU*1.6);
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),col=(a,b,k)=>{const x=hex(a),y=hex(b);return `rgb(${x.map((v,i)=>Math.round(mix(v,y[i],cl(k))))})`};
let seed=11;const rnd=()=>(seed=seed*16807%2147483647)/2147483647,hash=n=>{const x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
// ---- the script: a clock that types
const M={},SFX=[],tracks={line:[[0,'',0]],a:[[0,'',0]],b:[[0,'',0]]};let T=0;
const cur={line:'',a:'',b:''},mark=n=>M[n]=T,wait=s=>T+=s,say=(n,at=T,o={})=>SFX.push({n,t:at,...o});
const put=(k,s)=>{cur[k]=s;tracks[k].push([T,s])};
const type=(k,s,v=.055)=>{for(const c of s){put(k,cur[k]+c);say('key',T,{v:rnd()});T+=c===' '?v*1.25:v*(.75+rnd()*.55)}};
const back=(k,n,v=.036)=>{for(let i=0;i<n;i++){put(k,cur[k].slice(0,-1));say('del',T,{v:rnd()});T+=i?v:.09}};
wait(.35);mark('t0');type('line','Fry over low heat for 5 minutes.',.056);wait(.6);
mark('mise');say('switch');say('whoosh');wait(1.0);mark('crack');wait(2.9);mark('done1');wait(.2);
back('line',8);mark('hours');type('line','hours.',.085);mark('burn');wait(2.6);mark('alarm');wait(1.5);
mark('rew');back('line',6,.075);type('line','minutes.',.06);mark('rewEnd');wait(.75);
mark('hiA');back('line','low heat for 5 minutes.'.length,.03);                                      // back to "Fry over "
type('line','high heat.',.07);mark('high');wait(2.5);
mark('clr');back('line',cur.line.length,.02);mark('add');type('line','Add 1 tsp of butter.',.05);mark('tsp');wait(1.35);
back('line',16,.028);type('line','3 cups',.09);mark('cups');type('line',' of butter.',.05);wait(2.0);mark('full');wait(.1);
mark('net');wait(.45);mark('ta');type('a','Feeds 350 people.',.055);wait(.15);mark('tb');type('b','Bake at 350°F.',.06);mark('read');wait(3.6);mark('same');wait(2.6);
mark('w1');wait(.72);mark('w2');wait(.72);mark('w3');wait(1.75);
mark('drain');cur.line='';put('line','');wait(1.15);mark('scrub');type('line','Scrub the pan.',.07);wait(1.15);back('line',14,.04);wait(.15);
type('line','Soak the pan ',.06);type('line','overnight.',.075);mark('night');wait(2.6);mark('end');wait(4.0);mark('fin');
const DUR=T;const CAPS=[[-1,M.mise-.12,'A recipe in a normal font.'],[M.mise,M.crack+.75,'The same recipe in Mise Sans.'],[M.crack+.95,M.hours-.1,'The font reads it as you type.'],[M.rewEnd,M.high+.1,'Edit a word and it keeps up.'],
 [M.high+.25,M.clr,'Low is an outline. High is full.'],[M.tsp,M.cups-.5,'It counts, too.'],[M.net,M.read+.9,'There’s a tiny AI model inside the font file.'],[M.read+1.05,M.same-.1,'It reads each line forwards, then back.'],[M.same,M.w1-.1,'So it knows 350 people from 350 degrees.']];
// sounds that follow the picture
say('crack',M.crack+.35);say('sizzle',M.crack+.5,{d:M.hours-M.crack-.4,g:.55});say('tick',M.crack+.9,{d:M.hours-M.crack-1});say('burn',M.burn,{d:M.rew-M.burn});say('alarm',M.alarm,{d:M.rew-M.alarm});say('rewind',M.rew,{d:M.rewEnd-M.rew});
say('whoosh',M.high-.05,{g:1.3});say('sizzle',M.rewEnd,{d:M.high-M.rewEnd,g:.4});say('sizzle',M.high,{d:M.clr-M.high,g:.95});say('toss',M.high+.75);say('land',M.high+1.72);say('plop',M.tsp+.62);say('sizzle',M.tsp+.65,{d:.9,g:.6});for(let i=0;i<3;i++)say('pop',M.cups+.05+i*.1,{i});say('pour',M.cups+.75,{d:M.full-M.cups-.6});
say('fwd',M.read+1.05);say('bwd',M.read+2.05);say('ding',M.read+2.95);['w1','w2','w3'].forEach((w,i)=>say('hit',M[w],{i}));say('drain',M.drain,{d:1.1});say('night',M.night);say('title',M.end+.35);
// ---- drawing helpers
const P={};for(const k in GLY)if(GLY[k].d)P[k]=new Path2D(GLY[k].d);
function glyph(g,n,x,y,h,o={}){const[b0,b1,b2,b3]=GLY[n].box,s=h/(b3-b1);g.save();g.translate(x,y);g.rotate(o.rot||0);if(o.skew)g.transform(1,0,o.skew,1,0,0);g.scale(s*(o.sx||1),-s*(o.sy||1));g.translate(-(b0+b2)/2,-(o.base?b1:(b1+b3)/2));g.fillStyle=o.c||INK;g.fill(P[n],o.rule||'nonzero');g.restore()}
const ell=(g,x,y,a,b,c,r=0)=>{g.beginPath();g.ellipse(x,y,Math.max(0,a),Math.max(0,b),r,0,TAU);g.fillStyle=c;g.fill()};
const blob=(g,x,y,rx,ry,c,ph=0,am=1)=>{g.beginPath();for(let i=0;i<=72;i++){const a=i/72*TAU,r=1+am*(.075*Math.sin(3*a+.6+ph)+.05*Math.sin(5*a+2-ph*.7)+.03*Math.sin(2*a+1));g[i?'lineTo':'moveTo'](x+rx*r*Math.cos(a),y+ry*r*Math.sin(a))}g.closePath();g.fillStyle=c;g.fill()};
const PX={x:0,y:560};
function pan(g,x,y,rot=0,dirty=0,water=0,t=0){g.save();g.translate(x,y);g.rotate(rot);
 g.lineCap='round';g.strokeStyle=INK;g.lineWidth=46;g.beginPath();g.moveTo(330,-6);g.quadraticCurveTo(480,-40,650,-46);g.stroke();g.strokeStyle='#6B3A1E';g.lineWidth=46;g.beginPath();g.moveTo(470,-36);g.lineTo(652,-46);g.stroke();ell(g,646,-46,8,8,CREAM);
 g.beginPath();g.moveTo(-365,0);g.bezierCurveTo(-350,120,-250,152,0,152);g.bezierCurveTo(250,152,350,120,365,0);g.closePath();g.fillStyle=INK;g.fill();
 ell(g,0,0,366,122,'#2C2822');ell(g,0,6,338,104,'#3B362F');ell(g,0,16,318,88,'#474139');
 if(dirty){for(let i=0;i<26;i++){const a=hash(i)*TAU,r=Math.sqrt(hash(i+50));ell(g,r*270*Math.cos(a),18+r*68*Math.sin(a),6+hash(i+9)*16,3+hash(i+9)*6,i%3?'#15110C':'#8A5A17',a)}}
 if(water){g.save();g.beginPath();g.ellipse(0,10,332,98,0,0,TAU);g.clip();g.globalAlpha=.88*water;ell(g,0,16,332,96,'#6F8FE8');g.globalAlpha=water;for(let i=0;i<16;i++){const a=hash(i+3)*TAU,r=Math.sqrt(hash(i+70))*.85;ell(g,r*300*Math.cos(a),14+r*78*Math.sin(a)+Math.sin(t*1.4+i)*2,18+hash(i)*26,9+hash(i)*13,'rgba(255,255,255,.85)')}g.restore()}
 g.restore()}
// cook: 0 raw, 1 just right, 2 charcoal
function egg(g,x,y,s,cook,t,sq=0,rot=0){g.save();g.translate(x,y);g.rotate(rot);g.scale(s,s);const b=cl(cook-1),wh=cook<1?col('#F3EBCB','#FFFFFF',cook*1.3):col('#FFFFFF','#1B1510',Math.pow(b,.6)*1.05);
 if(cook<1){g.globalAlpha=mix(.72,1,cl(cook*1.6))}
 blob(g,0,0,218*(1-b*.16),70*(1+sq*.2)*(1-b*.12),cook<.7?wh:col('#E9A94A','#0B0806',b*1.6),t*.2);g.globalAlpha=1;blob(g,0,-5,209*(1-b*.18),64*(1-b*.12),wh,t*.2);
 const yy=-22-Math.sin(t*9)*2*(1-b)-sq*14,yc=col('#FFB30F','#0E0A07',b*1.5);ell(g,-14,yy+9,76,36,cook<1.1?'rgba(200,120,0,.22)':'rgba(0,0,0,.2)');g.beginPath();g.ellipse(-14,yy,74*(1-b*.25),46*(1-b*.55)*(1+sq*.25),0,0,TAU);g.fillStyle=yc;g.fill();
 if(b<.7){g.globalAlpha=1-b/.7;ell(g,-40,yy-18,17,8,'rgba(255,255,255,.9)',-.5);g.globalAlpha=1}
 if(b>.35)for(let i=0;i<9;i++){g.strokeStyle=`rgba(240,70,30,${(b-.35)*.9*(.5+.5*Math.sin(t*5+i*2))})`;g.lineWidth=4;g.beginPath();const a=hash(i)*TAU;g.moveTo(130*Math.cos(a),38*Math.sin(a));g.lineTo(170*Math.cos(a+.18),52*Math.sin(a+.18));g.stroke()}
 g.restore()}
function shell(g,x,y,r,rot){g.save();g.translate(x,y);g.rotate(rot);g.beginPath();g.moveTo(0,-r*1.28);g.bezierCurveTo(r*.78,-r*1.28,r,-r*.1,r,r*.18);g.bezierCurveTo(r,r*.75,r*.55,r,0,r);g.bezierCurveTo(-r*.55,r,-r,r*.75,-r,r*.18);g.bezierCurveTo(-r,-r*.1,-r*.78,-r*1.28,0,-r*1.28);g.fillStyle='#F2C79B';g.fill();ell(g,-r*.36,-r*.5,r*.16,r*.3,'rgba(255,255,255,.6)',.35);for(let i=0;i<9;i++)ell(g,(hash(i)-.5)*r*1.2,(hash(i+20)-.4)*r*1.1,2.5+hash(i+4)*2.5,2.5+hash(i+4)*2.5,'#D99F6B');g.restore()}
const fire=(g,n,x,y,h,t,k=0)=>{const w=1+.035*Math.sin(t*17+k*2),s=.05*Math.sin(t*11+k*3);glyph(g,'flame5',x,y,h,{base:1,c:YOLK,sy:w,skew:s});glyph(g,n,x,y,h,{base:1,c:RED,sy:w,skew:s})};
function clock(g,x,y,r,hrs,frac,spin,c=INK){g.save();g.translate(x,y);g.lineWidth=r*(hrs?.29:.19);g.strokeStyle=c;g.beginPath();g.arc(0,0,r-g.lineWidth/2,0,TAU);g.stroke();const q=r*(hrs?.64:.71);if(frac>0){g.beginPath();g.moveTo(0,0);g.arc(0,0,q,-PI/2,-PI/2+TAU*Math.min(frac,.9999));g.closePath();g.fillStyle=c;g.fill()}
 if(spin!=null){g.rotate(spin);g.strokeStyle=RED;g.lineWidth=r*.055;g.lineCap='round';g.beginPath();g.moveTo(0,0);g.lineTo(0,-q*.98);g.stroke();ell(g,0,0,r*.07,r*.07,RED)}g.restore()}
const smoke=(g,x,y,k,t,n=34)=>{for(const lay of[1,0])for(let i=0;i<n;i++){if(i%2!==lay)continue;const life=((t*.3+hash(i))%1),z=Math.min(1,life*5)*Math.min(1,(1-life)*3)*cl(k*1.9-hash(i+31)*.9);if(z<=0)continue;ell(g,x+(hash(i+7)-.5)*300*(1+life*4)+Math.sin(t*1.3+i)*30,y-life*700,(60+life*170)*z,(54+life*150)*z,lay?'#4B443C':'#37312A')}};
const textAt=(k,t)=>{let s='';for(const e of tracks[k]){if(e[0]<=t+1e-6)s=e[1];else break}return s};
// ---- where the glyphs sit in the line, measured from the real font
let X={};function measure(){const e=$('line'),r=document.createRange();const at=(s,i)=>{e.textContent=s;r.setStart(e.firstChild,i);r.setEnd(e.firstChild,i+1);return r.getBoundingClientRect().left};
 X.flame=at('Fry over low heat for 5 minutes.',9)+38;X.clock=at('Fry over low heat for 5 minutes.',22)+44;X.spoon=at('Add 1 tsp of butter.',4)+22;X.cup=at('Add 3 cups of butter.',4)+44;X.moon=at('Soak the pan overnight.',13)+46;
 for(const[k,s]of[['a','Feeds 350 people.'],['b','Bake at 350°F.']]){const q=$(k);q.textContent=s;X[k]=[...s.matchAll(/\S+/g)].map(m=>{const z=k==='b'&&m.index===8?1:0;r.setStart(q.firstChild,m.index);r.setEnd(q.firstChild,m.index+m[0].replace(/\.$/,'').length);const b=r.getBoundingClientRect();return[(b.left+b.right)/2,b.top]})}
 PX.x=X.flame+20}
const show=(id,s,cls,o={})=>{const e=$(id);e.style.opacity=o.op==null?1:o.op;e.style.transform=o.tf||'';e.className='t '+(cls||'');if(e._s===s+cls)return;e._s=s+cls;e.textContent='';const body=s.replace('|','');if(body)e.append(body);if(s.includes('|'))e.append(document.createElement('i'))};
window.render=t=>{
 C.clearRect(0,0,W,H);O.clearRect(0,0,W,H);
 const ng=io(pr(t,M.night-.1,1.3)),burnK=t<M.burn?0:t<M.rew?pr(t,M.burn,2.5):1-pr(t,M.rew,M.rewEnd-M.rew),bk=io(burnK);
 let bg=col(CREAM,'#6E5A4A',bk*.9);if(ng)bg=ng<.42?col(CREAM,'#F08A5D',ng/.42):col('#F08A5D',NAVY,(ng-.42)/.58);C.fillStyle=bg;C.fillRect(0,0,W,H);
 const ink=ng?col(INK,CREAM,(ng-.52)*9):bk>.6?col(INK,CREAM,(bk-.6)*9):INK;document.body.style.setProperty('--ink',ink);
 const px=PX.x,py=PX.y,late=t>=M.drain,preFull=t<M.full+.05;
 // scene one: pan, flame, egg
 if(!late&&preFull){
  const hi=t>=M.high,shake=hi?Math.sin(t*47)*3.5:bk>.5?Math.sin(t*39)*2:0,drop=pop(pr(t,M.mise+.02,.75));
  let y=py-(1-drop)*780+shake,rot=0;const tj=t-M.high-.6;if(hi&&tj>0&&tj<.35)rot=-.13*Math.sin(tj/.35*PI);if(hi&&tj>1.05&&tj<1.45)y+=16*Math.sin((tj-1.05)/.4*PI);
  const sink=t>M.cups?0:0;
  const f0=pop(pr(t,M.mise+.3,.7)),off=t>=M.hiA&&t<M.high?1-out(pr(t,M.hiA+.35,.25)):t>=M.clr?1-out(pr(t,M.clr,.25)):1;
  if(t>M.mise&&f0*off>0.01||hi&&t<M.clr+.3){ // the glyph climbs out of the line and gets to work
   if(!hi) fire(C,'flame1',px,850,178*f0*off,t)}
  if(t>M.mise)pan(C,px,y,rot);
  // the egg: rolls along behind the caret, hops, cracks, cooks
  const ex0=mix(330,X.clock+470,io(pr(t,.2,M.mise-.75)));
  if(t<M.crack+.4){const h=pr(t,M.mise+.35,M.crack+.4-M.mise-.35);const x=mix(ex0,px,io(h)),r=78,gy=797;const yy=mix(gy,y-10,h)-Math.sin(h*PI)*430*(h>0?1:0);shell(C,x,yy,r,ex0/r*1.0-h*4.2)}
  else{const ck=t-M.crack-.4;let cook=cl(ck/2.1);if(bk)cook=1+bk*1;let sq=Math.exp(-ck*3)*Math.sin(ck*22)*.9,ey=y+2,er=0,s=out(cl(ck/.22));
   if(hi&&tj>.2){const a=pr(t,M.high+.75,.98);if(a<1){ey-=Math.sin(a*PI)*255;er=-a*TAU;sq=.4*Math.sin(a*PI)}else sq=Math.exp(-(tj-1.13)*5)*Math.sin((tj-1.13)*26)*1.1}
   const flo=pr(t,M.cups+.95,M.full-M.cups-1);if(!(t>M.cups+1.2))egg(C,px,ey+8,s,cook,t,sq,er);
   if(ck<1)for(const d of[-1,1]){C.save();C.globalAlpha=1-inn(ck);C.translate(px+d*(80+ck*330),y-60-Math.sin(cl(ck*1.2)*PI)*190+ck*ck*300);C.rotate(d*ck*5);C.beginPath();C.arc(0,0,72,0,PI);for(let i=0;i<=6;i++)C.lineTo(-72+i*24,i%2?-20:4);C.fillStyle='#F2C79B';C.fill();C.restore()}
   if(cook>.05&&bk<.3)for(let i=0;i<14;i++){const q=(t*2.2+hash(i))%1,a=hash(i+Math.floor(t*2.2+hash(i))*13)*TAU;C.globalAlpha=(1-q)*(hi?1:.8);ell(C,px+248*Math.cos(a),y+16+74*Math.sin(a)-q*(hi?80:26),3+4*(1-q),3+4*(1-q),'#FFE9B0')}C.globalAlpha=1}
  if(hi&&t<M.clr+.3){const k=pop(pr(t,M.high-.05,.55))*off,F=(x,b,h,i)=>{const z=h*(1+.07*Math.sin(t*13+i*1.7))*k;fire(C,'flame5',x,b,z,t,i);glyph(C,'flame5',x-z*.02,b-z*.03,z*.55,{base:1,c:YOLK,sy:1+.05*Math.sin(t*19+i),skew:.06*Math.sin(t*12+i)})};if(k>.01){F(px-352,798,230,4);F(px+352,798,220,5);F(px-190,836,220,1);F(px+190,836,214,2);F(px,852,262,0)}}
  // butter
  if(t>=M.tsp-.1&&t<M.cups){const a=pop(pr(t,M.tsp,.6)),away=out(pr(t,M.tsp+1.2,.3));C.globalAlpha=1-away;glyph(C,'tsp1',mix(X.spoon,px+70,a),mix(900,330,a),mix(80,300,a),{rot:mix(0,1.05,a)+.75*io(pr(t,M.tsp+.32,.3))});C.globalAlpha=1;const d=pr(t,M.tsp+.45,.22);if(d>0){const mlt=out(pr(t,M.tsp+.75,1));C.save();C.translate(px-70,mix(350,y+34,inn(d)));C.rotate(.12);const w=34+mlt*60,h=24-mlt*8;C.globalAlpha=1-mlt*.15;C.beginPath();C.roundRect(-w,-h,2*w,2*h,mix(6,24,mlt));C.fillStyle=YOLK;C.fill();C.restore()}}
  // a clock the size of the wait
  if(t>M.mise&&t<M.high){const k=pop(pr(t,M.mise+.45,.75))*(t>M.hiA?1-out(pr(t,M.hiA,.3)):1),hrs=t>=M.hours+.09&&t<M.rew+.3;const cx=mix(X.clock,1580,cl(k)),cy=mix(900,350,cl(k));
   let fr,sp;if(hrs){const z=t<M.rew?pr(t,M.burn-.35,2.9):1-pr(t,M.rew,.4);fr=5/12*io(z);sp=io(z)*TAU*5}else if(t>=M.rew){fr=5/60;sp=5/60*TAU*(1-0)}else{const z=pr(t,M.crack+.4,2.5);fr=5/60*z;sp=z*TAU/12}
   if(t>=M.hours-.3&&t<M.hours+.09){fr=0;sp=0}if(k>0.01)clock(C,cx,cy,215*k*(1+(hrs&&t<M.burn+.3?.08*Math.sin(pr(t,M.hours+.09,.4)*PI):0)),hrs,fr,sp,bk>.6?ink:INK)}
  if(bk>.12)smoke(O,px,py-20,cl((bk-.12)*1.5)*.93,t);
  if(t>=M.alarm&&t<M.rew){const on=Math.sin((t-M.alarm)*TAU*2)>0;O.fillStyle=`rgba(240,69,43,${on?.3:.1})`;O.fillRect(0,0,W,H);ell(O,1090,165,58,58,'#F6EFE0');ell(O,1090,165,18,18,on?RED:'#7A6A5C');if(on){O.strokeStyle=RED;O.lineWidth=9;O.lineCap='round';for(const r of[86,114])for(const d of[0,PI]){O.beginPath();O.arc(1090,165,r,d-.55,d+.55);O.stroke()}}}
  if(t>=M.rew&&t<M.rewEnd){O.fillStyle='rgba(255,243,217,.16)';for(let i=0;i<9;i++)O.fillRect(0,(hash(i)*H-(t*900))%H+H*(((hash(i)*H-(t*900))%H)<0),W,6+hash(i+3)*26)}
 }
 // three cups, poured
 const fl=t<M.cups||t>=M.drain+1.2?0:t<M.drain?io(pr(t,M.cups+.85,M.full-M.cups-.85)):1-io(pr(t,M.drain,1.1));
 if(t>=M.cups&&t<M.full+.1)for(let i=0;i<3;i++){const a=pop(pr(t,M.cups+i*.1,.65)),tilt=io(pr(t,M.cups+.5+i*.08,.4)),x=mix(X.cup+i*92,760+i*420,cl(a)),y=mix(900,235,cl(a)),h=mix(84,250,cl(a));
  const s=pr(t,M.cups+.78+i*.08,.3);if(s>0){const sx=x-64,top=y+88;C.fillStyle=BUTTER;C.beginPath();C.moveTo(sx-34,top);for(let q=0;q<=20;q++)C.lineTo(sx-34-6*Math.sin(q*.7+t*16),top+(H-top)*inn(s)*q/20);for(let q=20;q>=0;q--)C.lineTo(sx+34+6*Math.sin(q*.8+t*15),top+(H-top)*inn(s)*q/20);C.closePath();C.fill()}
  glyph(C,'cup1',x,y,h,{rot:-1.95*tilt})}
 if(fl>0){const lv=mix(H+70,-90,fl),g=t<M.drain?O:O;const full=t>=M.full&&t<M.drain;const G=full?C:O;for(const[c,o,sp]of[['#FFE07A',-34,2.1],[BUTTER,0,3]]){G.beginPath();G.moveTo(0,H);for(let x=0;x<=W;x+=24)G.lineTo(x,lv+o+26*Math.sin(x*.006+t*sp)+12*Math.sin(x*.013-t*sp*1.7));G.lineTo(W,H);G.closePath();G.fillStyle=c;G.fill()}
  if(t<M.full+.1){const ex=px+Math.sin(t*1.7)*40+pr(t,M.cups+1.2,2)*330;if(t>M.cups+1.2)egg(O,ex,Math.min(py+10,lv+6+26*Math.sin(ex*.006+t*3)),1,1,t,.3*Math.sin(t*6),.12*Math.sin(t*3.1))}}
 // inside the font
 if(t>=M.read&&t<M.w1){const a=out(pr(t,M.read,.5))*(1-out(pr(t,M.w1-.25,.25)));C.globalAlpha=a;for(const k of['a','b']){const N=X[k].map(([x,y])=>[x,y-30]),n=N.length,f=pr(t,M.read+1.05,.85)*n,bw=pr(t,M.read+2.05,.85)*n,done=t>M.read+2.95;
   const D=N.map(([x,y],i)=>({x,y:y}));C.lineCap='round';
   for(let i=0;i<n-1;i++){const p=D[i],q=D[i+1],mx=(p.x+q.x)/2,l=100;const arc=(c,w,from,to)=>{if(to<=from)return;C.strokeStyle=c;C.lineWidth=w;C.beginPath();for(let j=0;j<=24;j++){const z=mix(from,to,j/24),x=(1-z)*(1-z)*p.x+2*z*(1-z)*mx+z*z*q.x,y=(1-z)*(1-z)*p.y+2*z*(1-z)*(p.y-l)+z*z*q.y;C[j?'lineTo':'moveTo'](x,y)}C.stroke()};
    arc('rgba(23,20,15,.22)',8,0,1);if(!done){const z=cl(f-i-.4,0,1);if(bw<=0)arc(INK,13,0,z);const zb=cl(bw-(n-2-i)-.4,0,1);if(bw>0)arc(RED,13,1-zb,1)}}
   D.forEach((p,i)=>{const lit=bw>0?bw>n-1-i:f>i,hot=done&&k==='b'&&i===2,z=hot?pop(pr(t,M.read+2.95,.5)):0;ell(C,p.x,p.y,22+z*13,22+z*13,hot?RED:done?'#FFE9A6':lit?(bw>0?RED:INK):'#FFE9A6');C.strokeStyle=hot?RED:INK;C.lineWidth=6;C.beginPath();C.arc(p.x,p.y,22+z*13,0,TAU);C.stroke()})}C.globalAlpha=1}
 // the washing-up
 if(late){const sl=inn(pr(t,M.end-.05,.6)),y=py+sl*900,w=out(pr(t,M.night-1.1,.9));pan(C,px,y,0,1,w,t);
  if(w>0)for(let i=0;i<13;i++){const q=(t*.28+hash(i+2))%1,x=px+(hash(i+30)-.5)*520+Math.sin(t*1.5+i)*22,r=9+hash(i+11)*22;C.globalAlpha=w*(1-q)*.9*(1-sl);C.strokeStyle=ng>.5?CREAM:'#6F8FE8';C.lineWidth=4;C.beginPath();C.arc(x,y-20-q*470,r,0,TAU);C.stroke()}C.globalAlpha=1;
  if(ng){for(let i=0;i<64;i++){C.globalAlpha=ng*(.35+.65*Math.abs(Math.sin(t*(.6+hash(i))+i)));const r=2+hash(i+5)*4;ell(C,hash(i+1)*W,hash(i+90)*700,r,r,CREAM)}C.globalAlpha=1;
   const a=io(pr(t,M.night,1.35)),x=mix(X.moon,1560,a),yy=mix(905,300,a)-Math.sin(a*PI)*60,r=mix(30,185,a)*(1+.012*Math.sin(t*2));C.save();C.translate(x,yy);ell(C,0,0,r*1.55,r*1.55,'rgba(255,243,217,.07)');ell(C,0,0,r*1.27,r*1.27,'rgba(255,243,217,.08)');C.beginPath();C.arc(0,0,r,0,TAU);C.fillStyle='#FFE9A6';C.fill();C.beginPath();C.arc(r*.42,-r*.42,r*.84,0,TAU);C.save();C.beginPath();C.arc(0,0,r+2,0,TAU);C.clip();C.beginPath();C.arc(r*.5,-r*.42,r*.86,0,TAU);C.fillStyle=col(NAVY,'#1F2752',.6);C.fill();C.restore();C.restore()}}
 // words
 const typing=Math.floor(t*2)%2===0,lt=textAt('line',t),active=t<M.full||t>=M.scrub-.3;
 const busy=tracks.line.some(e=>Math.abs(e[0]-t)<.25);
 show('line',lt+(active&&t<M.end-.3&&(busy||typing)?'|':''),t<M.mise?'plain':'',{op:t>M.full&&t<M.drain?0:1-pr(t,M.end-.15,.3),tf:t>=M.mise&&t<M.mise+.35?`translateY(${-14*Math.sin(pr(t,M.mise,.35)*PI)}px)`:''});
 const net=t>=M.ta&&t<M.w1;for(const k of['a','b']){const last=tracks[k][tracks[k].length-1][0];show(k,net?textAt(k,t)+(t<last+.1&&t>=(k==='a'?M.ta:M.tb)&&!(k==='a'&&t>=M.tb)?'|':''):'','',{op:net?1-pr(t,M.w1-.2,.2):0})}
 const cp=CAPS.find(c=>t>=c[0]&&t<c[1]+.15);if(cp){const i=out(pr(t,cp[0],.3)),o=pr(t,cp[1],.15);show('cap',cp[2],'',{op:i*(1-o),tf:`translateY(${(1-i)*26}px)`})}else show('cap','','');
 const n=t>=M.w3?3:t>=M.w2?2:t>=M.w1?1:0,bt=['','No app.','No app.\nNo plugin.','No app.\nNo plugin.\nJust a font.'][n];const wT=n?t-M['w'+n]:0;show('big',t<M.drain+.4?bt:'','',{op:t>M.drain?1-pr(t,M.drain,.25):1,tf:`scale(${1+.035*Math.exp(-wT*12)})`});
 $('big').style.transformOrigin='0 50%';
 const e1=out(pr(t,M.end+.3,.7)),e2=out(pr(t,M.end+.85,.6));show('title',t>M.end?'Mise Sans':'','',{op:e1,tf:`translateY(${(1-e1)*70}px)`});show('sub',t>M.end?'A font that reads recipes.':'','',{op:e2,tf:`translateY(${(1-e2)*40}px)`});
};
window.ready=(async()=>{await Promise.all([document.fonts.load('100px Mise'),document.fonts.load('100px MiseB')]);measure();window.meta={DUR,M,SFX};render(0);return window.meta})();
