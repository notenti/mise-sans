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
const S={blob:{x:610,y:500,r:0,k:0},heat:{y:-160,k:0},wedge:{a:0,on:0,k:0},char:{r:2600,on:0,x:0,y:0},bake:{y:-160},night:{y:-170},moon:{x:0,y:0,r:0,cut:.34,k:0},tx:{wet:0,out:0},end:{a:0,y:60,b:0},speed:{v:0}};
const tl=gsap.timeline({paused:true});
const T=(o,v,at,d,e='power2.inOut')=>tl.to(o,{...v,duration:d,ease:e},at);
T(S.blob,{r:235},M.tbsp-.05,1.5,'elastic.out(1,.7)');
T(S.blob,{r:330},M.cups-.8,.7,'power1.inOut');
T(S.blob,{r:2350,x:760},M.cups-.1,2.1,'power2.in');
T(S.tx,{wet:1},M.cups+.7,1.2);
T(S.heat,{y:190},M.low-.1,1.3,'back.out(1.6)');
T(S.heat,{y:600,k:.5},M.med-.1,1.2,'back.out(1.4)');
T(S.heat,{y:1420,k:1},M.high-.12,1.25,'power2.inOut');
T(S.tx,{wet:1.9},M.high,.8);T(S.tx,{wet:.6},M.s3,.4);
T(S.wedge,{a:10/60},M.ten-.75,.9,'back.out(1.5)');
T(S.wedge,{a:20/60},M.twenty-.1,.7,'back.out(1.6)');
T(S.wedge,{a:45/60},M.forty-.1,.9,'back.out(1.2)');
T(S.wedge,{a:1.12},M.hours-.1,.7,'power2.in');
T(S.wedge,{k:3},M.hours+.1,1.75,'power1.inOut');
T(S.tx,{wet:.25},M.hours+1.4,.6);
T(S.char,{r:0},M.rew+.02,M.clean-M.rew+.12,'power2.in');
T(S.bake,{y:504},M.bake-.35,1.0,'back.out(1.15)');
T(S.night,{y:1290},M.s5-.15,1.15,'power2.inOut');
T(S.moon,{r:255,k:1},M.night-.05,1.5,'back.out(1.25)');
T(S.moon,{cut:1.35},M.melt-.55,.8,'power2.inOut');
T(S.moon,{r:2500},M.melt+.05,1.25,'power3.in');
T(S.end,{a:1,y:0},M.melt+1.65,.9,'expo.out');T(S.end,{b:1},M.melt+2.4,.7,'power2.out');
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
 if(t<M.melt+.85){x.globalAlpha=1-S.tx.out**2;const A=x.globalAlpha;
  for(const id in K.gl){const G=K.gl[id],e=t-G.born;if(e<0)continue;const px=LEFT+G.x+(G.x0-G.x)*Math.exp(-(t-K.t)/TAU),py=base(t,G.r);
   if(G.pic){const z=outBack(e/.38),mid=SIZE*.42,mx=SIZE*.36;x.save();x.translate(px+mx,py-mid);x.scale(z,z);x.rotate((1-Math.min(1,e/.38))*-.5);glyph(G.g,-mx,mid,SIZE);x.restore()}
   else{const k=Math.min(1,e/.09);x.globalAlpha=A*(.35+.65*k);glyph(G.g,px,py+(1-k)*16,SIZE);x.globalAlpha=A}}
  const idle=t-K.t;if(S.tx.out<.02&&(idle<.45||(idle*1.7)%1<.55)){const cx=LEFT+K.cx+(K.c0-K.cx)*Math.exp(-(t-K.t)/.03),by=base(t,K.cr);x.fillRect(cx+7,by-SIZE*.80,9,SIZE*1.0)}
  x.globalAlpha=1}
 if(S.end.a>0){line('Mise Sans',LEFT-8,600,330,S.end.a,S.end.y);line('A font that reads recipes.',LEFT+6,735,84,S.end.b,(1-S.end.b)*24)}}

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
 else{vec2 d=p-k.xy;float a=k.z-length(d),b=length(d-vec2(-k.z*k.w,k.z*k.w*.55))-k.z*.92;f=k.w>1.2?a:min(a,b);f+=w.x*min(kind[i].y,k.z*.35)*kind[i].z;}
 return f;}
void main(){vec2 p=gl_FragCoord.xy;vec2 u=p/560.;
 // domain warping: noise pushed around by noise, which is what makes it pour
 vec2 a,z;float v=silk(u,a),e=.006;
 vec2 w=vec2((a.x-.5)*2.2+(v-.5)*.5,(a.y-.5)*2.);
 vec2 g=vec2(silk(u+vec2(e,0),z)-v,silk(u+vec2(0,e),z)-v)/e*.42;
 vec3 col=vec3(1.,.957,.863),ik=vec3(.09,.075,.055);
 for(int i=0;i<n;i++){float f=field(i,p,w);
  // three fronts chase each other: pale lip, middle tone, then the body
  float A=smoothstep(-.8,.8,f);
  float band=kind[i].w;float m=smoothstep(0.,1.,(f-band*.55)/(band*.10+1.)),d=smoothstep(0.,1.,(f-band*1.25)/(band*.14+1.));
  float s1=smoothstep(.44,.52,v),s2=smoothstep(.60,.70,v),s3=smoothstep(.28,.42,v);
  vec3 body=mix(mix(c0[i],mix(c0[i],c1[i],.55),s3),c1[i],s1);body=mix(body,c2[i],s2*.85);
  vec3 c=mix(c2[i],c1[i],m);c=mix(c,body,d);
  float li=dot(normalize(vec3(-g,1.)),normalize(vec3(-.45,.6,.75)));
  float dk=clamp((.75-li)*1.15,0.,.55);c=mix(c,c*(c0[i]*.92+.02),dk);c=mix(c,c2[i],clamp((li-.75)*.9,0.,.3));c+=pow(max(li,0.),40.)*.05*c2[i];
  col=mix(col,col*mix(col,c0[i],.35),.24*(1.-A)*smoothstep(-60.,0.,f));
  col=mix(col,c,A);ik=mix(ik,ink[i],A);}
 vec2 off=(w*vec2(9.,13.)+g*5.+vec2(sin(p.y*.006+t*1.7),sin(p.x*.0045+t*1.35))*vec2(3.,9.))*wet;
 float T=texture(tx,vec2(p.x+off.x,1080.-p.y+off.y)/vec2(1920.,1080.)).a;
 col=mix(col,ik,T);
 col+=(hash(p+fract(t)*91.)-.5)*.022;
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
 if(t<M.hours+1.9){if(S.blob.r>1)L.push([[2,190,0,34+Math.min(260,S.blob.r*.16)],[S.blob.x,H-S.blob.y+0,S.blob.r,0],pal('butter')]);
  if(t>M.low-.2)L.push([[0,230,0,70],[S.heat.y,0,0,0],S.heat.k<.5?pal('amber','orange',S.heat.k*2):pal('orange','red',S.heat.k*2-1)]);
  if(S.wedge.a>0)L.push([[3,52,0,26],[S.wedge.a,0,0,0],S.wedge.k<=1?pal('butter','orange',S.wedge.k*.999):S.wedge.k<=2?pal('orange','brown',S.wedge.k-1):pal('brown','char',S.wedge.k-2)])}
 else if(t<M.clean+.2){const K=track[now(t)];L.push([[2,190,0,60],[LEFT+K.cx+12,H-540,S.char.r,0],pal('char')])}
 else{if(t<M.s5+1.05)L.push([[0,46,0,36],[S.bake.y,0,0,0],pal('red','orange',.12)]);
  if(t>M.s5-.2)L.push([[1,230,0,90],[S.night.y,0,0,0],pal('night')]);
  if(S.moon.r>1){const k=S.moon.k,gx=picX(M.night+.01);L.push([[4,170,Math.min(1,Math.max(0,(S.moon.r-255)/500)),S.moon.r>300?90:10],[gx+(1530-gx)*k,H-(685+(300-685)*k-Math.sin(Math.PI*Math.min(1,k))*70),S.moon.r,S.moon.cut],pal('moon','butter',Math.min(1,Math.max(0,(S.moon.r-255)/900)))])}}
 return L.filter(l=>!(l[0][0]===2&&l[1][2]<1))}
window.render=t=>{tl.time(t);drawText(t);const L=sheets(t).slice(-4);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,tc);
 gl.uniform1f(loc('t'),t);gl.uniform1f(loc('flow'),flow(t));gl.uniform1f(loc('wet'),S.tx.wet+S.tx.out*9);gl.uniform1i(loc('n'),L.length);
 if(L.length){gl.uniform4fv(loc('kind'),L.flatMap(l=>l[0]));gl.uniform4fv(loc('par'),L.flatMap(l=>l[1]));['c0','c1','c2','ink'].forEach((c,j)=>gl.uniform3fv(loc(c),L.flatMap(l=>l[2].slice(j*3,j*3+3))))}
 gl.drawArrays(gl.TRIANGLES,0,3);gl.finish()};
window.ready=Promise.resolve({DUR,M});
