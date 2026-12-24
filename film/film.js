// Type set by the real font (score.js), liquid colour drawn per pixel by the shader, timing by GSAP.
const W=1920,H=1080,M=SCORE.M,U=SCORE.U,DUR=M.fin;
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255);
const CREAM='#FFF4DC',INK='#17130E';
// each wash: three tones that marble together, and the ink that reads on it
const PAL={
 butter:['#FFC91F','#FFDD55','#FFF0A0',INK], amber:['#FF9A1F','#FFB52E','#FFD75A',INK], orange:['#F9601B','#FF8A24','#FFC043',INK],
 red:['#D9210F','#F2401A','#FF8A2B',CREAM], brown:['#4A200C','#7A3610','#B45A18',CREAM], char:['#0E0B0A','#1B1614','#352B26',CREAM],
 night:['#0B1240','#142063','#2B3F9C',CREAM], moon:['#FFD23F','#FFE27A','#FFF3BE',INK]};
const pal=(a,b=a,k=0)=>PAL[a].flatMap((c,i)=>{const x=hex(c),y=hex(PAL[b][i]);if(i===3)k=Math.min(1,Math.max(0,(k-.5)*40+.5));return x.map((v,j)=>v+(y[j]-v)*k)});

// ---- timing: one plain object per wash, moved by a GSAP timeline
const S={blob:{x:610,y:500,r:0,k:0},cup:{a:0,b:0,c:0},burn:{p:-260},heat:{y:-160,k:0},wedge:{a:0,on:0,k:0},char:{r:2600,on:0,x:0,y:0},bake:{y:512,x:-200},night:{y:-170},moon:{x:0,y:0,r:0,cut:.34,k:0},tx:{wet:0,out:0},end:{a:0,y:60,b:0},speed:{v:0}};
const tl=gsap.timeline({paused:true});
const T=(o,v,at,d,e='power2.inOut')=>tl.to(o,{...v,duration:d,ease:e},at);
T(S.blob,{r:235},M.tbsp-.05,1.5,'elastic.out(1,.7)');
// three cups, three pours, each on its own beat; then they join
T(S.cup,{a:430},M.cups-.12,.7,'back.out(1.5)');T(S.cup,{b:430},M.cups+.18,.7,'back.out(1.5)');T(S.cup,{c:430},M.cups+.48,.7,'back.out(1.5)');
T(S.cup,{a:2000,b:2000,c:2000},M.cups+1.2,1.15,'power2.in');
T(S.tx,{wet:1},M.cups+.7,1.2);
T(S.heat,{y:190},M.low-.1,1.3,'back.out(1.6)');
T(S.heat,{y:600,k:.5},M.med-.1,1.2,'back.out(1.4)');
T(S.heat,{y:1420,k:1},M.high-.12,1.25,'power2.inOut');
T(S.tx,{wet:.9},M.high,.8);T(S.tx,{wet:.6},M.s3,.4);
// the clock ticks round in five-minute steps
const ticks=(from,to,at,gap)=>{for(let m=from+5,i=0;m<=to;m+=5,i++)T(S.wedge,{a:m/60},at+i*gap,gap*.8,'back.out(2.2)')};
ticks(0,10,M.ten-.6,.24);ticks(10,20,M.twenty-.1,.24);ticks(20,45,M.forty-.1,.15);
T(S.wedge,{a:1.12},M.hours-.15,.45,'power2.in');
// four hours: the page catches fire from the edges in
T(S.burn,{p:900},M.hours+.15,1.7,'power1.in');
T(S.tx,{wet:.25},M.hours+1.4,.6);
T(S.char,{r:0},M.rew+.02,M.clean-M.rew+.12,'power2.in');
T(S.bake,{x:2200},M.bake-.55,.95,'power3.out');
T(S.night,{y:2300},M.s5-.15,1.15,'power2.inOut');
T(S.moon,{r:255,k:1},M.night-.05,1.5,'back.out(1.25)');
T(S.moon,{cut:1.35},M.melt-.55,.8,'power2.inOut');
T(S.moon,{r:2500},M.melt+.05,1.25,'power3.in');
T(S.end,{a:1,y:0},M.melt+1.6,1.1,'none');T(S.end,{b:1},M.melt+2.4,.7,'power2.out');
// the text dissolves into the colour just before each new sentence
for(const m of ['s2','s3','s5']){tl.fromTo(S.tx,{out:0},{out:1,duration:.42,ease:'power2.in',immediateRender:false},M[m]-.42);tl.set(S.tx,{out:0},M[m])}
tl.to(S.tx,{out:1,duration:.5,ease:'power2.in'},M.melt+.35);tl.set(S.tx,{out:0,wet:.3},M.melt+.95);

// ---- type: letters keep their identity through edits, so they slide instead of jumping
const EV=SCORE.ev,SIZE=204,LEFT=112,TAU=.055;let nid=1;const track=[];
{let prev=[],ids=[];for(let i=0;i<EV.length;i++){const[t,L]=EV[i],ni=L.map((s,r)=>{const p=prev[r]??'',q=ids[r]??[];let a=0;while(a<p.length&&a<s.length&&p[a]===s[a])a++;let b=0;while(b<p.length-a&&b<s.length-a&&p[p.length-1-b]===s[s.length-1-b])b++;
  return [...s].map((_,k)=>k<a?q[k]:k>=s.length-b?q[p.length-(s.length-k)]:nid++)});
 const gl={};L.forEach((s,r)=>{const n={};for(const[g,c,x,pic]of SCORE.runs[s].g){const base=(pic?'p':'l')+ni[r][c],k=n[base]=(n[base]??-1)+1;gl[base+'_'+k]={g,x:x*SIZE,r,pic,k}}});
 const old=track[i-1],pt=old?.t;for(const id in gl){const o=old?.gl[id],G=gl[id];G.born=o?o.born:t+(G.pic?G.k*.07:0);G.x0=o?o.x+(o.x0-o.x)*Math.exp(-(t-pt)/TAU):G.x}
 const cx=SCORE.runs[L[EV[i][2]]].c[EV[i][3]]*SIZE,cr=EV[i][2];track.push({t,gl,cx,cr,c0:old&&old.cr===cr?old.cx+(old.c0-old.cx)*Math.exp(-(t-pt)/.03):cx,n:L.length});prev=L;ids=ni}}
const P={};for(const n in SCORE.paths)P[n]=new Path2D(SCORE.paths[n]);
const two=t=>t<M.s3||t>=M.clean;const base=(t,r)=>two(t)?[505,745][r]:905;
const tc=new OffscreenCanvas(W,H),x=tc.getContext('2d',{willReadFrequently:true});
const outBack=k=>{k=Math.min(1,Math.max(0,k));return 1+2.6*(k-1)**3+1.6*(k-1)**2};
function glyph(n,px,py,s){x.save();x.translate(px,py);x.scale(s/U,-s/U);x.fill(P[n]);x.restore()}
function line(s,px,py,z,a,rise=0){x.globalAlpha=a;for(const[g,,gx]of SCORE.runs[s].g)glyph(g,px+gx*z,py+rise,z);x.globalAlpha=1}
function now(t){let i=track.length-1;while(i&&track[i].t>t)i--;return i}
function drawText(t){x.clearRect(0,0,W,H);x.fillStyle='#fff';const i=now(t),K=track[i];
 if(t<M.melt+.85){const o=S.tx.out,mode=t<M.s2?'sink':t<M.s3?'rise':t<M.s5?'drop':'slide';const go=G=>{const d=Math.min(1,Math.max(0,o*1.7-(G.x/1700)*.7));return d*d};
  for(const id in K.gl){const G=K.gl[id],e=t-G.born;if(e<0)continue;const q=o?go(G):0,A=1-q,px=LEFT+G.x+(G.x0-G.x)*Math.exp(-(t-K.t)/TAU)+(mode==='slide'?-q*500:0),py=base(t,G.r)+(mode==='rise'?-q*260:mode==='drop'?q*330:mode==='sink'?q*70:0);x.globalAlpha=A;if(A<=0)continue;
   if(G.pic){const z=outBack(e/.38),mid=SIZE*.42,mx=SIZE*.36;x.save();x.translate(px+mx,py-mid);x.scale(z,z);x.rotate((1-Math.min(1,e/.38))*-.5);glyph(G.g,-mx,mid,SIZE);x.restore()}
   else{const k=Math.min(1,e/.09);x.globalAlpha=A*(.35+.65*k);glyph(G.g,px,py+(1-k)*16,SIZE);x.globalAlpha=A}}
  const idle=t-K.t;if(S.tx.out<.02&&(idle<.45||(idle*1.7)%1<.55)){const cx=LEFT+K.cx+(K.c0-K.cx)*Math.exp(-(t-K.t)/.03),by=base(t,K.cr);x.fillRect(cx+7,by-SIZE*.80,9,SIZE*1.0)}
  x.globalAlpha=1}
 if(S.end.a>0){SCORE.runs['Mise Sans'].g.forEach(([g,,gx],i)=>{const k=Math.min(1,Math.max(0,S.end.a*1.9-i*.11)),e=1-(1-k)**3;x.globalAlpha=e;glyph(g,LEFT-8+gx*330,600+(1-e)*150,330)});x.globalAlpha=1;line('A font that reads recipes.',LEFT+6,735,84,S.end.b,(1-S.end.b)*24)}}

// ---- the liquid
const gl=document.getElementById('c').getContext('webgl2',{preserveDrawingBuffer:true,antialias:false});
const FS=`#version 300 es
precision highp float;out vec4 o;uniform sampler2D tx;uniform float t,flow,wet;uniform int n;
uniform vec4 kind[4];uniform vec4 par[4];uniform vec3 c0[4],c1[4],c2[4],ink[4];
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 h2(vec2 p){float a=hash(p)*6.28318;return vec2(cos(a),sin(a));}
float vn(vec2 p){vec2 i=floor(p),f=fract(p),k=f*f*f*(f*(f*6.-15.)+10.);
 return .5+.78*mix(mix(dot(h2(i),f),dot(h2(i+vec2(1,0)),f-vec2(1,0)),k.x),mix(dot(h2(i+vec2(0,1)),f-vec2(0,1)),dot(h2(i+vec2(1,1)),f-vec2(1,1)),k.x),k.y);}
mat2 R=mat2(.8,.6,-.6,.8);
float fb(vec2 p){float a=vn(p);p=R*p*2.03+7.;a+=.32*vn(p);return a/1.32;}
float silk(vec2 u,out vec2 a){a=vec2(fb(u*.8+vec2(0,flow*.3)),fb(u*.8+vec2(5.2,1.3-flow*.25)));vec2 q=u*vec2(.62,.95)+2.3*(a-.5);return fb(q+vec2(-flow*.2,flow*.26));}
float field(int i,vec2 p,vec2 w){vec4 k=par[i];int z=int(kind[i].x);float f;
 if(z==0){f=k.x-p.y+w.x*kind[i].y+sin(p.x*.0042+t*1.1)*kind[i].y*.22;}
 else if(z==1){f=k.x-(1080.-p.y)+w.x*kind[i].y;}
 else if(z==2){vec2 d=p-k.xy;f=k.z-length(d)+(w.x)*min(k.z*.42,kind[i].y);}
 else if(z==3){vec2 d=p-vec2(960.,660.);float r=length(d),a=atan(d.x,d.y)/6.28318;a=a<0.?a+1.:a;float L=6.28318*max(r,1.);
   float e=k.x*1.0-a,b=a;f=min(e,k.x>=1.?1.:b)*L+w.x*kind[i].y*smoothstep(0.,420.,r);if(k.x<1.&&a>.5)f=max(f,-(1.-a)*L);if(k.x>1.02)f=900.;}
 else if(z==5){vec2 c=vec2(560.,560.);float a=k.x-length(p-vec2(600.,650.)),b=k.y-length(p-vec2(960.,360.)),e=k.z-length(p-vec2(1330.,690.)),q=k.w-length(p-vec2(610.,580.));
   float h=90.;f=h*log(exp(clamp(a/h,-30.,30.))+exp(clamp(b/h,-30.,30.))+exp(clamp(e/h,-30.,30.))+exp(clamp(q/h,-30.,30.)));f+=w.x*kind[i].y*.55;}
 else if(z==6){vec2 s=vec2(p.x+w.x*60.,p.y);float lick=1.-abs(vn(vec2(s.x*.0034,s.y*.0009-t*.5))-.5)*3.2;lick=lick*lick*.75+.5*vn(vec2(s.x*.008+4.,s.y*.002-t*.9));f=k.x-p.y+(lick-.72)*kind[i].y*1.15+w.x*50.;}
 else if(z==7){vec2 d=min(p,vec2(1920.,1080.)-p);float e=-60.*log(exp(-d.x/60.)+exp(-d.y/60.));f=k.x-e+w.x*kind[i].y+(vn(p/70.)-.5)*90.+(vn(p/19.)-.5)*26.;}
 else if(z==8){f=min(k.x-p.y+w.x*kind[i].y,k.y-p.x-p.y*.35+w.y*90.);}
 else if(z==9){f=k.x-(1080.-p.y)-(1920.-p.x)*.55+w.x*kind[i].y;}
 else{vec2 d=p-k.xy;float a=k.z-length(d),b=length(d-vec2(-k.z*k.w,k.z*k.w*.55))-k.z*.92;f=k.w>1.2?a:min(a,b);f+=w.x*min(kind[i].y,k.z*.35)*kind[i].z;}
 return f;}
void main(){vec2 p=gl_FragCoord.xy;vec2 u=p/560.;
 // domain warping: noise pushed around by noise, which is what makes it pour
 vec2 a,z;float v=silk(u,a),e=.006;
 vec2 w=vec2((a.x-.5)*2.2+(v-.5)*.5,(a.y-.5)*2.);
 vec2 g=vec2(silk(u+vec2(e,0),z)-v,silk(u+vec2(0,e),z)-v)/e*.42;
 // paper: a still tooth and a few long fibres, lit from the top left
 float tooth=vn(p*.55)+.6*vn(p*.21+9.)-vn((p+vec2(-1.3,1.3))*.55)-.6*vn((p+vec2(-1.3,1.3))*.21+9.);
 float fib=vn(R*p*vec2(.012,.32)+3.)+vn(p*vec2(.34,.014)+8.)-1.;
 float torn=(vn(p*.10)-.5)*9.+(vn(p*.33)-.5)*5.;
 vec3 col=vec3(1.,.957,.863),ik=vec3(.09,.075,.055);
 for(int i=0;i<n;i++){float f=field(i,p,w);f+=torn*step(.5,abs(kind[i].x-3.))*.8;
  // three fronts chase each other: pale lip, middle tone, then the body
  float A=smoothstep(-.8,.8,f);
  float band=kind[i].w;float m=smoothstep(-1.,1.,f-band*.5),d=smoothstep(-1.,1.,f-band*1.2);float rim=smoothstep(band*.5-16.,band*.5,f)*(1.-m)+smoothstep(band*1.2-18.,band*1.2,f)*(1.-d)*m;
  // the marbling is cut from stacked sheets: a clean edge, and a soft shadow on the sheet below
  float e1=.44,e2=.53,e3=.62,z=.010;float vv=v+torn*.00045;
  float s0=smoothstep(.27,.40,vv),s1=smoothstep(e1-z,e1+z,vv),s2=smoothstep(.47,.59,vv),s3=smoothstep(e3-z,e3+z,vv);
  vec3 body=mix(c0[i],mix(c0[i],c1[i],.5),s0);body=mix(body,c1[i],s1);body=mix(body,mix(c1[i],c2[i],.5),s2);body=mix(body,c2[i],s3);
  float under=smoothstep(.385,e1,vv)*(1.-s1)+smoothstep(.565,e3,vv)*(1.-s3);
  vec3 c=mix(c2[i],c1[i],m);c=mix(c,body,d);
  float li=dot(normalize(vec3(-g,1.)),normalize(vec3(-.45,.6,.75)));
  float dk=clamp((.75-li)*.5,0.,.28)+mix(.3*rim,.2*under,d);c=mix(c,c*(c0[i]*.92+.02),dk);c=mix(c,c2[i],clamp((li-.75)*.4,0.,.13));c+=pow(max(li,0.),40.)*.05*c2[i];
  if(int(kind[i].x)==7){float h=smoothstep(-170.,-6.,f);col=mix(col,vec3(.36,.15,.04),h*h*.9*(1.-A));ik=mix(ik,vec3(1.,.957,.863),smoothstep(-60.,-30.,f));}
  else col*=1.-.30*(1.-A)*exp(min(f,0.)*.075)*vec3(.75,.95,1.1);
  col=mix(col,c,A);ik=mix(ik,ink[i],A);if(int(kind[i].x)==7){float g2=.5+.5*vn(p/23.+t*3.);col=mix(col,vec3(1.,.42,.06),exp(-abs(f-3.)*.16)*g2);col+=vec3(.55,.16,.01)*exp(-abs(f)*.028)*.45*g2;}}
 vec2 off=(w*vec2(9.,13.)+g*5.+vec2(sin(p.y*.006+t*1.7),sin(p.x*.0045+t*1.35))*vec2(3.,9.))*wet;
 float T=texture(tx,vec2(p.x+off.x,1080.-p.y+off.y)/vec2(1920.,1080.)).a;
 col*=1.+tooth*.085+fib*.034;
 col=mix(col,ik,T*(.965+.05*fib));
 col+=(hash(p+fract(t)*91.)-.5)*.012;
 o=vec4(col,1.);}`;
const sh=(k,s)=>{const q=gl.createShader(k);gl.shaderSource(q,s);gl.compileShader(q);if(!gl.getShaderParameter(q,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(q));return q};
const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,`#version 300 es
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}`));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);gl.useProgram(pr);
const loc=n=>gl.getUniformLocation(pr,n);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());for(const[a,b]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,a,b);
// how fast the liquid moves, added up over time so changes of speed never jump
const RATE=[[0,.5],[M.cups,1.9],[M.s2+.9,.7],[M.high,1.8],[M.s3,1],[M.hours,2.4],[M.hours+1.6,.35],[M.rew,-3],[M.clean,.6],[M.s5,.8],[M.night,.45],[M.melt,1.3],[M.fin,.5]];
const flow=t=>{let s=0;for(let i=0;i<RATE.length&&RATE[i][0]<t;i++)s+=(Math.min(t,RATE[i+1]?.[0]??1e9)-RATE[i][0])*RATE[i][1];return s+3};
const picX=(t,k)=>{const K=track[now(t)];for(const id in K.gl)if(K.gl[id].pic)return LEFT+K.gl[id].x+SIZE*.36;return 400};
function sheets(t){const L=[];// [kind,lobes,extra,band],[params],palette
 if(t<M.hours+1.9){if(S.blob.r>1)L.push([[2,150,0,34],[S.blob.x,H-S.blob.y,S.blob.r,0],pal('butter')]);
  if(S.cup.a>1)L[0]=[[5,170,0,46],[S.cup.a,S.cup.b,S.cup.c,S.blob.r],pal('butter')];
  if(t>M.low-.2)L.push([[6,230,0,64],[S.heat.y,0,0,0],S.heat.k<.5?pal('amber','orange',S.heat.k*2):pal('orange','red',S.heat.k*2-1)]);
  if(S.wedge.a>0)L.push([[3,9,0,20],[S.wedge.a,0,0,0],pal('butter')]);
  if(S.burn.p>-250)L.push([[7,190,0,20],[S.burn.p,0,0,0],pal('char')])}
 else if(t<M.clean+.2){const K=track[now(t)];L.push([[2,190,0,60],[LEFT+K.cx+12,H-540,S.char.r,0],pal('char')])}
 else{if(t<M.s5+1.05)L.push([[8,46,0,30],[S.bake.y,S.bake.x,0,0],pal('red','orange',.12)]);
  if(t>M.s5-.2)L.push([[9,200,0,80],[S.night.y,0,0,0],pal('night')]);
  if(S.moon.r>1){const k=S.moon.k,gx=picX(M.night+.01);L.push([[4,170,Math.min(1,Math.max(0,(S.moon.r-255)/500)),S.moon.r>300?90:10],[gx+(1530-gx)*k,H-(685+(300-685)*k-Math.sin(Math.PI*Math.min(1,k))*70),S.moon.r,S.moon.cut],pal('moon','butter',Math.min(1,Math.max(0,(S.moon.r-255)/900)))])}}
 return L.filter(l=>!(l[0][0]===2&&l[1][2]<1))}
window.render=t=>{tl.time(t);drawText(t);const L=sheets(t).slice(-4);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,tc);
 gl.uniform1f(loc('t'),t);gl.uniform1f(loc('flow'),flow(t));gl.uniform1f(loc('wet'),S.tx.wet*.45+(t<M.s2?S.tx.out*7:0));gl.uniform1i(loc('n'),L.length);
 if(L.length){gl.uniform4fv(loc('kind'),L.flatMap(l=>l[0]));gl.uniform4fv(loc('par'),L.flatMap(l=>l[1]));['c0','c1','c2','ink'].forEach((c,j)=>gl.uniform3fv(loc(c),L.flatMap(l=>l[2].slice(j*3,j*3+3))))}
 gl.drawArrays(gl.TRIANGLES,0,3);gl.finish()};
window.ready=Promise.resolve({DUR,M});
