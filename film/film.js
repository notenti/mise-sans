// One circle: the salt, the cup, the pan, the burner, the bowl, the bulb, the clock, the sun, the ball, the moon and the dot on the i are all the same circle.
const K='#17130E',C='#FFF8EA',RED='#F4552F',HOT='#FF4B2B',YEL='#FFC72C',NAVY='#10163F',CUP=[1385,540,340];
const L={};for(const n in LN)if(!/mise|tag|^o\d/.test(n))L[n]=new Line(n);
const iris=(x,y,r,f)=>inside(()=>ctx.arc(x,y,Math.max(0,r),0,7),f),far=(x,y)=>Math.hypot(Math.max(x,W-x),Math.max(y,H-y))+4;

// 0. the same words in one font after another, picked from a menu. Only the last one reads them.
const OP=5.5,OX=120,OS=112,OY=[796,962],FM=[['Arial','"Liberation Sans"',OS*.98],['Charter','"Bitstream Charter"',OS*1.0],['Courier New','"Liberation Mono"',94],['Mise Sans','mise',OS],['Times New Roman',null,0]],OT=['Simmer 2 cups of stock','over low heat for 20 minutes.'],MB=[OX-8,84,720,112],row=i=>MB[1]+MB[3]+14+i*84;
function opener(t){bg(C);const at=[1.5,2,2.5,3],pick=at.filter(a=>t>=a).length-1,f=Math.max(0,pick),menu=t>=1.05&&t<3.6,G=pick>=3,k=io(3,3.55,t),X0=MB[0]+50,Y0=row(3)+42;
 const PT=[[0,1500,1060],[.35,OX,OY[0]-30],[.84,OX+1530,OY[1]-24],[1.02,MB[0]+560,MB[1]+66],[1.2,MB[0]+560,MB[1]+66],[1.46,MB[0]+500,row(0)+50],[1.62,MB[0]+500,row(0)+50],[1.97,MB[0]+490,row(1)+50],[2.15,MB[0]+490,row(1)+50],[2.47,MB[0]+480,row(2)+50],[2.65,MB[0]+480,row(2)+50],[2.96,MB[0]+470,row(3)+52],[3.75,MB[0]+470,row(3)+52],[4.6,1500,560]];let i=PT.length-1;while(i&&PT[i][0]>t)i--;const a=PT[i],b=PT[i+1]||a,q=b===a?0:sm(a[0],b[0],t),px=mix(a[1],b[1],q),py=mix(a[2],b[2],q);
 const plain=i=>{const[,face,s]=FM[Math.min(2,i)];ctx.textBaseline='alphabetic';ctx.font=`400 ${s}px ${face}`;OT.forEach((l,j)=>{const w=ctx.measureText(l).width,low=t>.84||py>OY[0]+34,p=t<.36?0:t>.84||(j===0&&low)?1:j===1&&!low?0:cl((px-OX)/w);if(p>0){ctx.fillStyle='#B9D5FF';ctx.fillRect(OX-6,OY[j]-OS*.92,(w+12)*p,OS*1.24)}ctx.fillStyle=K;ctx.fillText(l,OX,OY[j])})};
 plain(f);if(G)iris(X0,Y0,far(X0,Y0)*k,()=>{bg(YEL);['o1','o2'].forEach((n,j)=>{const F=LN[n].runs[OT[j]];if(t<3.6){ctx.fillStyle='#FFE9A8';ctx.fillRect(OX-6,OY[j]-OS*.92,F.w*OS+12,OS*1.24)}let q=0;for(const[g,c,x,p,w]of F.g){const m={x:OX+x*OS,y:OY[j],r:0,z:1,a:1};if(p){const a=3.08+j*.1+x*.022;m.z=back(a,a+.4,t,2.8);q=lin(a,a+.55,t);if(q>0&&q<1){ctx.strokeStyle=HOT;ctx.globalAlpha=1-q;ctx.lineWidth=16*(1-q);ctx.beginPath();ctx.arc(m.x+(BOX[g][0]+BOX[g][2])/2*OS,m.y-OS*.36,OS*(.4+1.2*out(0,1,q)),0,7);ctx.stroke();ctx.globalAlpha=1}}if(m.z>0)put(g,m,OS,w,K)}})});
 const cur=menu?0:G?3:0;button(...MB,FM[cur][0],FM[cur][1],G&&!menu?'#0E5A44':null,menu?1:0);
 if(menu){const u=out(1.05,1.2,t),h=(5*84+20)*u;ctx.fillStyle='#fff';ctx.strokeStyle=K;ctx.lineWidth=5;ctx.beginPath();ctx.roundRect(MB[0],row(0)-10,MB[2],h,26);ctx.fill();ctx.stroke();ctx.save();ctx.clip();FM.forEach(([n,face],i)=>{const y=row(i);if(pick===i-0&&pick>0||pick===0&&i===0&&t>=1.5){ctx.fillStyle=i===3?K:'#E9E2D3';ctx.beginPath();ctx.roundRect(MB[0]+12,y+2,MB[2]-24,80,18);ctx.fill()}ctx.fillStyle=pick===3&&i===3?C:K;ctx.textBaseline='alphabetic';label(n,face||TIMES,MB[0]+100,y+60,54);if(i===(pick>=0?pick:0))disc(MB[0]+50,y+42,14,i===3?YEL:HOT)});ctx.restore()}
 // the pointer
 const z=1-.14*[1.04,3.58].reduce((v,c)=>v+Math.max(0,1-Math.abs(t-c)/.08),0);
 ctx.save();ctx.translate(px,py);ctx.scale(3.3*z,3.3*z);ctx.beginPath();[[0,0],[0,17],[3.9,13.4],[6.5,19.4],[9.2,18.2],[6.6,12.4],[12,12.1]].forEach(p=>ctx.lineTo(...p));ctx.closePath();ctx.lineJoin='round';ctx.strokeStyle='#fff';ctx.lineWidth=2.6;ctx.stroke();ctx.fillStyle='#000';ctx.fill();ctx.restore()}

// 1. salt: 900 grains fall and settle into a disc
const GR=[...Array(900)].map((_,i)=>{const r=Math.sqrt((i+.5)/900)*290,a=i*2.39996;return{x:Math.cos(a)*r,y:Math.sin(a)*r,t:i<14?.55+i*.05:M.pinch+.02+.95*(i/900)**.8+rnd(i)*.1,r:rnd(i+5)*6,s:7+4*rnd(i+9),sx:(rnd(i+31)-.5)*150}});
function salt(t){bg('#0E5A44');const g=io(2.72,3,t);for(const p of GR){const k=lin(p.t,p.t+.5,t);if(!k)continue;const b=bounce(0,1,k),x=960+mix(p.sx,p.x,out(0,1,k)),y=mix(-60,430+p.y,b);ctx.save();ctx.translate(x,y);ctx.rotate(p.r+(1-k)*7);const s=p.s*(1+g*2.2);ctx.fillStyle=C;ctx.fillRect(-s/2,-s/2,s,s);ctx.restore()}
 L.salt.draw(t,{x:960,y:915,s:150,al:.5,col:C})}

// 2. cups, from above
function cups(t){bg(RED);const m=io(3,3.6,t),X=mix(960,CUP[0],m),Y=mix(430,CUP[1],m),n=back(M.three,M.three+.8,t,1.1)*(1-io(5.6,6.05,t)),R=mix(290,CUP[2],m),r=mix(R,R*.52,n),pour=out(M.one-.25,M.one+.5,t);
 [[-.05,-1.0],[-1.02,.72],[.98,.72]].forEach(([a,b],i)=>{if(i&&n<=0)return;const x=X+a*R*.58*n+62*n,y=Y+b*R*.63*n,h=back(3.15,3.65,t);ctx.save();ctx.translate(x,y);ctx.rotate([-.6,1.75,.55][i]);ctx.fillStyle=C;ctx.beginPath();ctx.roundRect(r*.6,-r*.15,r*(.25+.55*h),r*.3,r*.15);ctx.fill();ctx.restore();
  disc(x,y,r,C);disc(x,y,r*.86*sm(3,3.3,t),'#E9DDC4');const p=i?1:pour;disc(x,y,r*.86*p,YEL);const w=t*2.2+i*2;disc(x-r*(.22+.03*Math.cos(w))*p,y-r*(.25+.03*Math.sin(w))*p,r*.2*p,'#FFDD6E')});
 L.cups.draw(t,{x:105,y:578,s:104,col:C})}

// 3. butter melting in a pan, the sentence written round the rim
function pan(t){bg('#FFB3C7');const m=io(6,6.55,t),X=mix(CUP[0],960,m),Y=540,R=mix(CUP[2],318,m),h=back(6.3,6.75,t),D='#2B2523';
 ctx.fillStyle=D;ctx.beginPath();ctx.roundRect(X-44,Y+R-60,88,h*420,20);ctx.fill();disc(X,Y,R,D);disc(X,Y,R*.9,'#3B3330');const y0=1-io(6,6.4,t);if(y0>0){disc(X,Y,R*y0,C);disc(X,Y,R*.86*y0,YEL)}
 const A0=M.stick+.02,d=lin(A0,A0+.35,t),q=sm(A0+.5,A0+1.8,t),fall=1-(1-inn(0,1,d)),wob=sm(A0+.35,A0+.45,t)*(1-sm(A0+.45,A0+.9,t))*Math.sin((t-A0-.35)*32)*.06;
 if(d>0){const z=mix(2.6,1,fall),a=-.35+q*.9;ctx.save();ctx.translate(X-30*(1-q),Y+10*(1-q));ctx.rotate(a);
  const blob=(w,hh,sq,am,col)=>{ctx.fillStyle=col;ctx.beginPath();for(let i=0;i<=120;i++){const u=i/120*Math.PI*2,c=Math.cos(u),s=Math.sin(u),e=2/sq,x=Math.sign(c)*Math.abs(c)**e*w,y=Math.sign(s)*Math.abs(s)**e*hh,k=1+am*(Math.sin(u*3+t*2)+.7*Math.sin(u*5-t*2.6)+.5*Math.sin(u*2+t));ctx.lineTo(x*k,y*k)}ctx.fill()};
  if(d<1)ctx.globalAlpha=lin(0,.3,d);const am=.05*Math.sin(q*Math.PI);
  if(q>0)blob(mix(120,262,q),mix(58,262,q**.7),mix(9,2,Math.min(1,q*2)),am,'#FFB81F');const s=1-sm(.45,1,q);if(s>0){blob(126*z*(1+wob)*s,60*z*(1-wob)*s,mix(12,3,q),am,YEL);blob(112*z*(1+wob)*s,46*z*(1-wob)*s,mix(12,3,q),am,'#FFE27A')}ctx.restore();
  for(let i=0;i<34;i++){const b=8.45+rnd(i)*.9,k=lin(b,b+.55,t);if(!k||k>=1)continue;const a=rnd(i+3)*7,r=Math.sqrt(rnd(i+8))*225;ctx.globalAlpha=1-k*k;disc(X+Math.cos(a)*r,Y+Math.sin(a)*r,(6+16*rnd(i+4))*out(0,1,k),'#FFE9A0');ctx.globalAlpha=1}}
 const s=92,r=372,T=L.pan.at(t),a0=-Math.PI/2-T.w*s/r/2-.02,on=(x,z,g)=>{ctx.save();ctx.translate(X,Y);ctx.rotate(a0+x*s/r+Math.PI/2);ctx.scale(z,z);ctx.fillStyle=K;g();ctx.restore()};
 for(const G of T.L){const b=BOX[G.g],w=b?b[0]+b[2]:G.w,z=G.pic?back(.03,.27,G.age,2):1;if(z>0)on(G.x+w/2,1,()=>{ctx.translate(-w/2*s*z,-r-(1-z)*s*.3);ctx.scale(z*s/U,-z*s/U);ctx.fill(P[G.g])})}
 if(t>6.1&&L.pan.lit(T))on(T.car,1,()=>ctx.fillRect(-2,-r-s*.86,4,s*1.1))}

// 4. the burner, coming up like a sun
function fire(t){const hi=sm(M.high-.05,M.high+.5,t),lo=sm(M.low,M.low+.5,t),X=960,Y=1090,up=back(9.6,10.1,t,1.1);bg(cm('#1D120E','#E8321A',hi));
 if(hi>0)for(let i=6;i>=0;i--){const p=((t-M.high)*1.1+i/7*1)%1,r=560+p*1100;ctx.globalAlpha=hi*(1-p)*.5;ctx.strokeStyle='#FF7A1C';ctx.lineWidth=90*(1-p*.5);ctx.beginPath();ctx.arc(X,Y,r,0,7);ctx.stroke()}ctx.globalAlpha=1;
 for(let i=5;i>=0;i--){const on=i<1?lo:i<2?Math.max(lo*.45,sm(M.high,M.high+.15,t)):sm(M.high+i*.07,M.high+.15+i*.07,t),fl=1+.02*Math.sin(t*13+i*1.7)*on;ctx.strokeStyle=cm('#3A2A22',['#FFF0B0','#FFD84A','#FFB01F','#FF8A1C','#FFB01F','#FFD84A'][i],on);ctx.lineWidth=i?66+on*hi*16:150;ctx.beginPath();ctx.arc(X,Y,Math.max(1,(i?100+i*92:40)*up*fl+hi*8*Math.sin(t*18-i)),0,7);ctx.stroke()}
 L.fire.draw(t,{x:960,y:365,s:288,al:.5,col:C,map:(m,G)=>{const w=3+hi*13;m.y+=Math.sin(t*(4+hi*11)+G.x*2.1)*w;m.r+=Math.sin(t*(3+hi*9)+G.x*3)*.012*(1+hi*3)}})}

// 5. the mixing bowl
const spin=t=>{const f=M.fast-.05,a=Math.max(0,t-12.5),b=Math.max(0,t-f);return a*1.6+(b<.5?b*b*13:3.25+(b-.5)*13)};
function mixer(t){bg('#2747FF');const e=out(12.6,13.2,t),z=io(15.15,15.55,t),X=mix(mix(2400,1350,e),BULB[0],z),Y=mix(385,BULB[1],z)-Math.sin(z*Math.PI)*60,R=mix(430,174,z),q=sm(M.fast-.05,M.fast+.5,t),a=-spin(t)-(1-e)*3;disc(X,Y,R,C);disc(X,Y,R*.93,'#FFE3EA');
 iris(X,Y,R*.93,()=>{const n=5,tw=mix(1.5,3.1,q);for(let k=0;k<n;k++){ctx.fillStyle='#FF5C8A';ctx.beginPath();const N=44,f=(j,o)=>{const u=j/N,r=u*R*.95,h=a+k/n*Math.PI*2+o+tw*(1-u)**1.4*2.2+.06*Math.sin(u*14+t*9)*q;ctx.lineTo(X+Math.cos(h)*r,Y+Math.sin(h)*r)};for(let j=0;j<=N;j++)f(j,0);for(let j=N;j>=0;j--)f(j,Math.PI/n);ctx.fill()}disc(X,Y,R*.1,C)});
 for(let i=0;i<60;i++){const b=M.fast+.2+rnd(i)*1.5,k=(t-b)/.75;if(k<0||k>1)continue;const g=rnd(i+7)*7,d=R+k*(420+500*rnd(i+2));disc(X+Math.cos(g+k*.5)*d,Y+Math.sin(g+k*.5)*d+k*k*260,(8+22*rnd(i+3))*(1-k*.6),i%3?'#FF5C8A':'#FFE3EA')}
 const lean=-.32*q;L.mix.draw(t,{x:110,y:965,s:126,col:C,lean,map:(m,G,s)=>{m.kx=lean;m.x+=q*Math.sin(t*50+G.x*5)*2.5;if(G.pic)m.r+=q*Math.sin(t*40)*.06}})}

const BULB=[1440,820];
// 6. the oven: a bulb, and a very long tube
function oven(t){const v=350*back(M.bake-.02,M.bake+1.15,t,.9),w=lin(0,350,v);bg(cms(['#BFE6F2','#FFE0A6','#FF9A4A'],w));const[X,Y]=BULB,k=1+.12*Math.sin(lin(18.05,18.45,t)*Math.PI),px=4.4,top=t<18.3?Y:mix(Y,430,sm(0,1,Math.min(1,v/90))),R=150*k,cam=v;
 ctx.fillStyle=C;const tb=Y-(Y+200)*out(18.05,18.5,t);ctx.beginPath();ctx.roundRect(X-78,tb,156,Y-tb,78);ctx.fill();disc(X,Y,R+24*k,C);
 ctx.save();ctx.font='600 58px Mise';ctx.textBaseline='middle';ctx.globalAlpha=sm(18.3,18.6,t);for(let d=0;d<=520;d+=10){const y=top-(d-cam)*px;if(y>Y-190||y<-40)continue;const b=d%50===0;ctx.fillStyle=K;ctx.fillRect(X+100,y-(b?5:2.5),b?64:32,b?10:5);if(b){ctx.fillStyle=d===350&&v>300?HOT:K;ctx.fillText(d,X+184,y+3)}}ctx.restore();
 ctx.fillStyle=HOT;ctx.beginPath();ctx.roundRect(X-52,top,104,Y-top+10,[52,52,0,0]);ctx.fill();disc(X,Y,R*(1+.025*Math.sin(t*12)*w),HOT);disc(X-50*k,Y-48*k,24*k,'#FF9C82');
 L.oven.draw(t,{x:105,y:600,s:138,col:K,pcol:HOT})}

// 7. the clock, with the sentence across it
const mins=t=>{let m=0;[[10,M.m10-.45],[15,M.m15-.05],[20,M.m20-.1],[45,M.m45-.05]].reduce((p,[to,at])=>{const n=(to-p)/5,g=to===45?.12:.17;for(let i=0;i<n;i++)m+=5*back(at+i*g,at+i*g+g*1.2,t,2.4);return to},0);return m};
function clock(t){const X=960,Y=540,H0=M.hours-.1,m=t<H0-.25?mins(t):mix(45,60,inn(H0-.25,H0,t)),laps=4*(x=>x<.5?2*x*x*.9+.05*x*2:.5+(x-.5)*1.0)(lin(H0,H0+1.45,t)),hour=t>=H0,lp=Math.min(3,Math.floor(laps)),f=laps-lp,done=laps>=4;
 const dk=[HOT,'#C4361A','#8A2B16','#562012','#241712'],tx=[C,C,C,C,C],out0=cm(YEL,'#7A3A1C',sm(H0+.5,H0+1.4,t)),R=470*back(20.75,21.2,t,1.6)*(1+.02*Math.sin(m/5*Math.PI*2)*(hour?0:1));
 const base=hour?(done?dk[4]:dk[lp]):C,next=hour?dk[Math.min(4,lp+1)]:HOT,a=hour?(done?0:f):m/60,a1=-Math.PI/2+a*Math.PI*2;
 const face=()=>ctx.arc(X,Y,R,0,7),wedge=()=>{ctx.moveTo(X,Y);ctx.arc(X,Y,R,-Math.PI/2,a1);ctx.closePath()};
 const words=col=>L.clock.draw(t,{x:960,y:716,s:172,al:.5,col});
 bg(out0);words(t<H0+.9?K:C);if(R<=1)return;
 disc(X,Y,R,base);const ticks=c=>{if(!hour)for(let i=0;i<12;i++){const u=i/12*Math.PI*2-Math.PI/2,z=i%3?.9:.85;ctx.strokeStyle=c;ctx.lineWidth=i%3?7:15;ctx.beginPath();ctx.moveTo(X+Math.cos(u)*R*z,Y+Math.sin(u)*R*z);ctx.lineTo(X+Math.cos(u)*R*.95,Y+Math.sin(u)*R*.95);ctx.stroke()}};
 iris(X,Y,R,()=>{ticks(K);words(hour?tx[done?4:lp]:K)});if(a>.0005)inside(wedge,()=>{ctx.fillStyle=next;ctx.fillRect(0,0,W,H);ticks(C);words(hour?tx[Math.min(4,lp+1)]:C)})}

// 8. three days, three suns
const DAY=[[28.25,.95],[29.2,.95],[30.15,1.5]];
function sun(t){const G=740;let d=0;while(d<2&&t>=DAY[d+1][0])d++;const k=lin(DAY[d][0],DAY[d][0]+DAY[d][1],t),u=d<2?k:.5*out(0,1,k*1.15),h=t<DAY[0][0]?0:Math.sin(u*Math.PI),x=960-Math.cos(u*Math.PI)*640,y=G+170-h*560,R=165;
 bg(cms(['#141A4A','#FF8A5C','#FFC58A','#7FD0F5','#5BC0F2'],h*1.05));for(let i=0;i<50;i++)disc(rnd(i)*W,rnd(i+60)*620,(2+3*rnd(i+9))*(1-lin(0,.35,h)),'#FFE9B0');
 const drop=inn(27.45,28,t);if(drop<1)disc(960,540+drop*760,470*(1-.3*drop),'#241712');
 if(t>=DAY[0][0]){ctx.fillStyle=cm('#FF9A3C','#FFE48A',h);for(let i=0;i<14;i++){ctx.save();ctx.translate(x,y);ctx.rotate(i/14*Math.PI*2+t*.9);ctx.beginPath();ctx.moveTo(R*1.1,-26);ctx.lineTo(R*(1.42+.05*Math.sin(t*9+i*2)),0);ctx.lineTo(R*1.1,26);ctx.fill();ctx.restore()}disc(x,y,R,YEL);ctx.save();ctx.font='600 190px Mise';ctx.textAlign='center';ctx.textBaseline='alphabetic';ctx.fillStyle='#E8641C';ctx.fillText(d+1,x,y+68);ctx.restore()}
 const gy=mix(H+10,G,out(27.5,28,t)),lit=sm(0,.5,h),gr=cm('#0B3A2C','#1F8A5B',lit);ctx.fillStyle=gr;ctx.beginPath();ctx.moveTo(0,H);ctx.lineTo(0,gy+26);ctx.quadraticCurveTo(960,gy-26,W,gy+26);ctx.lineTo(W,H);ctx.fill();
 const base=915,s=146,Q={x:960,y:base,s,al:.5,caret:0};ctx.save();ctx.beginPath();ctx.rect(0,gy,W,H);ctx.clip();ctx.translate(0,base);ctx.transform(1,0,cl((960-x)/420,-1.6,1.6)*(h>0?1:0),-mix(1.25,.45,h),0,0);ctx.translate(0,-base);ctx.globalAlpha=lit;if(t>=DAY[0][0])L.sun.draw(t,{...Q,col:'#125C3C'});ctx.restore();
 L.sun.draw(t,{...Q,caret:1,col:cm('#9FC7B4',C,lit)})}

// 9. a whole recipe; the circle is the ball that bounces along it
const PX=120,PS=89,PY=i=>282+i*166,PCOL=n=>/cup/.test(n)?RED:/tsp|tbsp/.test(n)?'#2747FF':/stick/.test(n)?'#F29A00':/flame|thermo/.test(n)?HOT:/clock|hours/.test(n)?'#0E5A44':'#3B3FA8';
const HOP=[{t:32,r:-1,i:0,e:0,x:430,y:44-24}];PAGE.forEach((l,r)=>l.hops.forEach(([t,i],j)=>{const p=l.g.find(g=>g[3]&&g[1]===i),e=l.hops[j+1]?.[1]??1e9,b=p&&BOX[p[0]];HOP.push({t,r,i,e,pic:p?.[0],x:PX+(p?p[2]+(b[0]+b[2])/2:l.c[i]+.5)*PS,y:PY(r)-PS*.92-24})}));
const ball=t=>{const s0=[960,350];let i=HOP.length-1;while(i>=0&&HOP[i].t>t)i--;if(i<0){const k=lin(31.5,HOP[0].t,t);return[mix(s0[0],HOP[0].x,k),mix(s0[1],HOP[0].y,k*k)-Math.sin(k*Math.PI)*140,mix(165,24,out(0,1,k)),9]}const a=HOP[i],b=HOP[i+1];if(!b)return[a.x,a.y,24,t-a.t];const k=(t-a.t)/(b.t-a.t),h=a.r===b.r?95:60;return[mix(a.x,b.x,k),mix(a.y,b.y,k)-4*h*k*(1-k),24,t-a.t]};
const TIMES='"Liberation Serif"',PF=91;
// the name of the font in use, on a button: the thing everyone has clicked
function button(x,y,w,h,name,face,dot,open=0){ctx.fillStyle='#fff';ctx.strokeStyle=K;ctx.lineWidth=5;ctx.beginPath();ctx.roundRect(x,y,w,h,h*.24);ctx.fill();ctx.stroke();ctx.save();ctx.textBaseline='alphabetic';ctx.fillStyle=K;label(name,face,x+h*.36+(dot?h*.44:0),y+h*.67,h*.52);ctx.restore();if(dot)disc(x+h*.5,y+h*.5,h*.15,dot);
 ctx.lineCap=ctx.lineJoin='round';ctx.lineWidth=h*.07;ctx.beginPath();const a=x+w-h*.55,b=y+h*.5,d=h*.09*(1-2*open);ctx.moveTo(a-h*.17,b-d);ctx.lineTo(a,b+d);ctx.lineTo(a+h*.17,b-d);ctx.stroke()}
function label(n,face,x,y,s){if(face==='mise'){for(const[g,,gx,,w]of LN.mise.runs['Mise Sans'].g)put(g,{x:x+gx*s,y,r:0,z:1,a:1},s,w,ctx.fillStyle)}else{ctx.font=`400 ${s}px ${face}`;ctx.fillText(n,x,y)}}
function page(t){bg(C);const on=t>=32;button(PX-6,44,620,96,on?'Mise Sans':'Times New Roman',on?'mise':TIMES,on?HOT:null);
 PAGE.forEach((l,r)=>{let x=PX;l.hops.forEach(([h,i],j)=>{const e=l.hops[j+1]?.[1]??l.s.length,txt=l.s.slice(i,e),age=t-h,mw=(l.c[e]-l.c[i])*PS;ctx.font=`400 ${PF}px ${TIMES}`;const tw=ctx.measureText(txt).width;
   if(age<0){ctx.fillStyle='#6F675C';ctx.textBaseline='alphabetic';ctx.fillText(txt,x,PY(r));x+=tw;return}
   for(const[g,c,gx,p,w]of l.g){if(c<i||c>=e)continue;const m={x:x+(gx-l.c[i])*PS,y:PY(r),r:0,z:1,a:1};if(p){const n=l.g.filter(q=>q[3]&&q[1]===c&&q[2]<gx).length;m.z=back(n*.05,n*.05+.35,age,2.6);if(m.z>0)put(g,m,PS,w,PCOL(g))}else{m.y+=Math.sin(lin(0,.22,age)*Math.PI)*7;put(g,m,PS,w,K)}}
   x+=mw})});
 for(const h of HOP){const k=lin(h.t,h.t+.5,t);if(h.pic&&k>0&&k<1){ctx.strokeStyle=PCOL(h.pic);ctx.globalAlpha=1-k;ctx.lineWidth=14*(1-k);ctx.beginPath();ctx.arc(h.x,PY(h.r)-PS*.36,PS*(.45+1.15*out(0,1,k)),0,7);ctx.stroke();ctx.globalAlpha=1}}
 const[x,y,r,age]=ball(t),sq=1-.24*Math.exp(-age*30)*(r<30);ctx.fillStyle=cm(YEL,HOT,lin(31.5,31.9,t));ctx.beginPath();ctx.ellipse(x,y+r*(1-sq),r*(2-sq),r*sq,0,0,7);ctx.fill()}

// 10. the moon
const LB=HOP[HOP.length-1];
function moon(t){bg(NAVY);const g=io(37.9,38.75,t),X=mix(LB.x,960,g),Y=mix(LB.y,395,g)-Math.sin(g*Math.PI)*120,R=mix(24,290,g),c=io(38.6,40.1,t);
 for(let i=0;i<90;i++){const x=rnd(i)*W,y=rnd(i+99)*H,k=back(38.3+rnd(i+7)*1.4,38.7+rnd(i+7)*1.4,t,2);if(Math.hypot(x-960,y-395)<330||(y>700&&y<990&&x>200&&x<1720))continue;disc(x,y,(2+4*rnd(i+50))*k*(.75+.25*Math.sin(t*3+i)),'#FFE9B0')}
 iris(X,Y,R,()=>{bg(cm(HOT,'#FFE9A8',g));disc(X-70,Y+90,44,'#F4D584');disc(X+20,Y+190,26,'#F4D584');disc(X-150,Y-40,24,'#F4D584');if(c>0&&t<41.3)disc(X+mix(2.15,.52,c)*R,Y-mix(.3,.2,c)*R,R*1.02,NAVY)});
 L.moon.draw(t,{x:960,y:935,s:232,al:.5,col:'#FFF3D0',pcol:'#FFE08A'})}

// 11. the circle is the dot on the i
function title(t){bg(YEL);const s=350,y=590,F0=LN.mise.runs['Mise Sans'],F={w:F0.w,g:F0.g.map(g=>g[0]==='i'?['idotless',...g.slice(1)]:g)},x0=960-F.w*s/2;F.g.forEach(([g,c,x,p,w],i)=>{const a=t-41.45-i*.045,k=back(0,.5,a,1.5);if(a>0)put(g,{x:x0+x*s,y:y+(1-k)*300,r:(1-k)*.12,z:1,a:lin(0,.12,a)},s,w,K)});
 const T=LN.tag.runs['A font that reads recipes.'],ts=88,tx=960-T.w*ts/2;for(const[g,c,x,p,w]of T.g){const a=t-42.35-c*.02,k=out(0,.4,a);if(a>0)put(g,{x:tx+x*ts,y:790+(1-k)*30,r:0,z:1,a:k},ts,w,K)}
 const j=F.g[1],b=BOX.j,i=BOX.i,cx=x0+(j[2]+(b[0]+b[2])/2)*s,r=(i[2]-i[0])*s*.66,cy=y-(i[3]*s)+r*.75,k=bounce(41.75,42.75,t),sq=1-.25*Math.exp(-Math.max(0,t-42.25)*14)*(t>42.25);ctx.fillStyle=HOT;ctx.beginPath();ctx.ellipse(cx,mix(-120,cy,k)+r*(1-sq),r*(2-sq),r*sq,0,0,7);ctx.fill()}

// how each scene takes over from the last: never the same way twice in a row
const SC=[[0,salt],
 [3,cups,(t,f)=>iris(960,430,mix(290,far(960,430),io(3,3.55,t)),f),.55],
 [6,pan,(t,f)=>iris(CUP[0],540,mix(CUP[2],far(CUP[0],540),io(6,6.45,t)),f),.45],
 [9.35,fire,(t,f)=>iris(960,540,mix(0,far(960,540),io(9.35,9.75,t)),f),.4],
 [12.35,mixer,(t,f)=>iris(960,1090,far(960,1090)*io(12.35,12.8,t),f),.45],
 [18.02,oven,(t,f)=>iris(...BULB,far(...BULB)*io(18.02,18.55,t),f),.53],
 [20.35,clock,(t,f)=>{const y=k=>mix(3300,900,k);disc(960,y(io(20.35,20.8,t)),2150,HOT);iris(960,y(io(20.5,20.95,t)),2150,f)},.6],
 [27.4,sun,(t,f)=>{ctx.globalAlpha=sm(27.4,27.75,t);f();ctx.globalAlpha=1},0],
 [31.5,page,(t,f)=>inside(()=>ctx.rect(0,H*(1-out(31.5,31.95,t)),W,H),f),.45],
 [37.9,moon,(t,f)=>iris(LB.x,LB.y,far(LB.x,LB.y)*io(37.9,38.4,t),f),.5],
 [41.2,title,(t,f)=>iris(960,395,mix(290,far(960,395),io(41.2,41.65,t)),f),.45]];
// 2.5 seconds, five beats, were cut out after the mixer: from here on the clock runs that much ahead
const CUT=2.5,JOIN=15.52;
window.render=t=>{ctx.globalAlpha=1;if(t<OP-.3)return opener(t);t-=OP;if(t<.25){opener(t+OP);const x=MB[0]+MB[3]/2,y=MB[1]+MB[3]/2;return iris(x,y,mix(17,far(x,y),io(-.3,.25,t)),()=>salt(t))}if(t>=JOIN)t+=CUT;let i=SC.length-1;while(SC[i][0]>t)i--;const[a,f,tr,d]=SC[i];if(tr&&t<a+d){SC[i-1][1](f===oven?t-CUT:t);tr(t,()=>f(t))}else f(t)};
