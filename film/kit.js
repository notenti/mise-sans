const W=1920,H=1080,P={};for(const n in PATHS)P[n]=new Path2D(PATHS[n]);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,k)=>a+(b-a)*k,lin=(a,b,x)=>cl((x-a)/(b-a)),sm=(a,b,x)=>{x=lin(a,b,x);return x*x*(3-2*x)};
const io=(a,b,x)=>{x=lin(a,b,x);return x<.5?4*x**3:1-(2-2*x)**3/2},out=(a,b,x)=>1-(1-lin(a,b,x))**4,inn=(a,b,x)=>lin(a,b,x)**3,back=(a,b,x,o=1.7)=>{x=lin(a,b,x);return x?1+(o+1)*(x-1)**3+o*(x-1)**2:0};
const bounce=(a,b,x)=>{x=lin(a,b,x);if(x<.5)return 4*x*x;if(x<.8){x=(x-.65)/.15;return 1-.16*(1-x*x)}x=(x-.9)/.1;return 1-.035*(1-x*x)};
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),cm=(a,b,k)=>{a=rgb(a);b=rgb(b);k=cl(k);return'#'+a.map((v,i)=>Math.round(v+(b[i]-v)*k).toString(16).padStart(2,'0')).join('')};
const cms=(cs,k)=>{k=cl(k)*(cs.length-1);const i=Math.min(cs.length-2,Math.floor(k));return cm(cs[i],cs[i+1],k-i)};
const rnd=i=>{const s=Math.sin(i*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const cv=document.getElementById('c'),ctx=cv.getContext('2d');
const disc=(x,y,r,c)=>{if(r<=0)return;ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fill()};
const bg=c=>{ctx.fillStyle=c;ctx.fillRect(0,0,W,H)};
const inside=(path,f)=>{ctx.save();ctx.beginPath();path();ctx.clip('evenodd');f();ctx.restore()};
// The letters keep their identity from one keystroke to the next, so they slide instead of jumping.
class Line{constructor(name,tau=.05){const S=LN[name];this.tau=tau;this.tr=[];let nid=1,p='',q=[];S.ev.forEach(([t,s,car],i)=>{let a=0;while(a<p.length&&a<s.length&&p[a]===s[a])a++;let b=0;while(b<p.length-a&&b<s.length-a&&p[p.length-1-b]===s[s.length-1-b])b++;
  const ids=[...s].map((_,k)=>k<a?q[k]:k>=s.length-b?q[p.length-(s.length-k)]:nid++),gl={},n={},R=S.runs[s];
  for(const[g,c,x,pc,w]of R.g){const base=(pc?'p':'l')+ids[c],k=n[base]=(n[base]??-1)+1;gl[base+'_'+k]={g,x,w,pic:pc,k,c,ch:ids[c]}}
  const o=this.tr[i-1];for(const id in gl){const u=o?.gl[id],G=gl[id];G.born=u?u.born:t+(G.pic?G.k*.06:0);G.x0=u?u.x+(u.x0-u.x)*Math.exp(-(t-o.t)/tau):G.x}
  const ex=(v,v0)=>o?v+(v0-v)*Math.exp(-(t-o.t)/tau):v;this.tr.push({t,s,gl,cx:R.c[car],c0:o?ex(o.cx,o.c0):0,w:R.w,w0:o?ex(o.w,o.w0):0});p=s;q=ids})}
 at(t){let i=this.tr.length-1;while(i&&this.tr[i].t>t)i--;const K=this.tr[i],e=Math.exp(-Math.max(0,t-K.t)/this.tau),L=[];if(t>=K.t)for(const id in K.gl){const G=K.gl[id],a=t-G.born;if(a>=0)L.push({...G,id,age:a,x:G.x+(G.x0-G.x)*e})}
  return{L,s:K.s,w:K.w+(K.w0-K.w)*e,car:K.cx+(K.c0-K.cx)*e,idle:t-K.t}}
 // o: x, y, s size, al 0 left .5 centre, col, pcol picture colour, ent(age, glyph) and map(glyph) may move a letter, caret 0 hides it
 draw(t,o){const K=this.at(t),s=o.s,x0=o.x-K.w*s*(o.al||0);for(const G of K.L){let m={x:x0+G.x*s,y:o.y,r:0,z:1,a:1,kx:0};if(G.pic)m.z=back(0,.34,G.age,2.2);else if(o.ent)o.ent(m,G,s);else m.a=.3+.7*lin(0,.07,G.age);if(o.map)o.map(m,G,s);if(m.a<=0||m.z<=0)continue;
   put(G.g,m,s,G.w,G.pic&&o.pcol?o.pcol:o.col)}
  if(o.caret!==0&&(o.early||t>=this.tr[0].t-.15)&&(K.idle<.35||(K.idle*1.7)%1<.55)){ctx.fillStyle=o.col;ctx.save();ctx.translate(x0+K.car*s+s*.03,o.y);if(o.lean)ctx.transform(1,0,o.lean,1,0,0);ctx.fillRect(0,-s*.78,Math.max(3,s*.035),s*.95);ctx.restore()}return{K,x0}}}
// one glyph, turned and scaled about its own middle
function put(n,m,s,w,col){const B=BOX[n],cx=(B?(B[0]+B[2])/2:w/2)*s,cy=(B?(B[1]+B[3])/2:.36)*s;ctx.save();ctx.globalAlpha*=m.a;ctx.translate(m.x+cx,m.y-cy);if(m.r)ctx.rotate(m.r);if(m.kx)ctx.transform(1,0,m.kx,1,0,0);ctx.scale(m.z*s/U,-m.z*(m.sy||1)*s/U);ctx.translate(-cx*U/s,-cy*U/s);ctx.fillStyle=col;ctx.fill(P[n]);ctx.restore()}
