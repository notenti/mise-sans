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
// A line in an editor: a letter is there the moment its key goes down, and the text around it makes room at once. Only the pictures pop.
class Line{constructor(name){const S=LN[name];this.tr=[];let nid=1,p='',q=[];S.ev.forEach(([t,s,car,sel],i)=>{let a=0;while(a<p.length&&a<s.length&&p[a]===s[a])a++;let b=0;while(b<p.length-a&&b<s.length-a&&p[p.length-1-b]===s[s.length-1-b])b++;
  const ids=[...s].map((_,k)=>k<a?q[k]:k>=s.length-b?q[p.length-(s.length-k)]:nid++),gl={},n={},R=S.runs[s],o=this.tr[i-1];
  for(const[g,c,x,pc,w]of R.g){const base=pc?'p'+g.replace(/\d+/,''):'l'+ids[c],k=n[base]=(n[base]??-1)+1,id=base+'_'+k,u=o?.gl[id];gl[id]={g,x,w,pic:pc,k,c,id,born:u?u.born:t+(pc?k*.06:0)}}
  this.tr.push({t,s,gl,car:R.c[car],sel:sel<0?null:R.c[sel],w:R.w});p=s;q=ids});
  // where a centred line stands: placed for the finished sentence, so it doesn't shuffle with every key, and moved gently when that is edited
  this.rest=this.tr.filter((k,i)=>k.s&&(!this.tr[i+1]||this.tr[i+1].t-k.t>.45)).map(k=>({t:k.t,w:k.w,go:this.tr[this.tr.indexOf(k)+1]?.t}))}
 at(t){let i=this.tr.length-1;while(i&&this.tr[i].t>t)i--;const K=this.tr[i];let w=this.rest[0].w;this.rest.forEach((r,j)=>{const n=this.rest[j+1];if(n)w=mix(w,n.w,io(r.go,Math.max(n.t,r.go+.5),t))});
  return{L:Object.values(K.gl).map(G=>({...G,age:t-G.born})).filter(G=>G.age>=0),s:K.s,w,car:K.car,sel:K.sel,idle:t-K.t,on:t>=this.tr[0].t}}
 // solid while keys are going down, then half a second on, half a second off
 lit(K){return K.on&&(K.idle<.5||(K.idle-.5)%1.06>=.53)}
 // o: x, y, s size, al 0 left .5 centre, col, pcol picture colour, map(glyph) may move a letter, caret 0 hides it
 draw(t,o){const K=this.at(t),s=o.s,x0=o.x-K.w*s*(o.al||0),block=(a,b,al)=>{ctx.save();ctx.globalAlpha*=al;ctx.fillStyle=o.col;ctx.translate(x0,o.y);if(o.lean)ctx.transform(1,0,o.lean,1,0,0);ctx.fillRect(a,-s*.86,b-a,s*1.1);ctx.restore()};
  if(o.caret!==0&&K.sel!==null)block(K.car*s,K.sel*s,.3);
  for(const G of K.L){const m={x:x0+G.x*s,y:o.y,r:0,z:G.pic?back(.03,.27,G.age,2):1,a:1,kx:0};if(o.map)o.map(m,G,s);if(m.a>0&&m.z>0)put(G.g,m,s,G.w,G.pic&&o.pcol?o.pcol:o.col)}
  if(o.caret!==0&&K.sel===null&&this.lit(K)){const w=Math.max(4,s*.04);block(K.car*s-w/2,K.car*s+w/2,1)}return{K,x0}}}
// one glyph, turned and scaled about its own middle
function put(n,m,s,w,col){const B=BOX[n],cx=(B?(B[0]+B[2])/2:w/2)*s,cy=(B?(B[1]+B[3])/2:.36)*s;ctx.save();ctx.globalAlpha*=m.a;ctx.translate(m.x+cx,m.y-cy);if(m.r)ctx.rotate(m.r);if(m.kx)ctx.transform(1,0,m.kx,1,0,0);ctx.scale(m.z*s/U,-m.z*(m.sy||1)*s/U);ctx.translate(-cx*U/s,-cy*U/s);ctx.fillStyle=col;ctx.fill(P[n]);ctx.restore()}
