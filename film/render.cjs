// Draws every frame at 60 fps, coarse steps first. node render.cjs [step] [from-to seconds] [folder]
const {chromium}=require('playwright'),fs=require('fs');const stop=+process.argv[2]||1,only=(process.argv[3]||'0-999').split('-').map(Number);
(async()=>{const FPS=60,d=__dirname+'/'+(process.argv[4]||'fr');fs.mkdirSync(d,{recursive:true});let q=null,done=0;const b0=Date.now();
await Promise.all([0,1,2].map(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/film.html');const m=await p.evaluate(()=>ready);
if(!q){const n=Math.floor(m.DUR*FPS),s=new Set();for(const k of[8,4,2,1])if(k>=stop)for(let i=0;i<n;i+=k)s.add(i);q=[...s].filter(i=>i/FPS>=only[0]&&i/FPS<=only[1])}
while(q.length){const i=q.shift(),f=`${d}/${String(i).padStart(5,'0')}.jpg`;if(!process.argv[3]&&fs.existsSync(f))continue;await p.evaluate(t=>render(t),i/FPS);await p.screenshot({path:f,type:'jpeg',quality:95});if(++done%100==0)console.log(done,((Date.now()-b0)/done|0)+'ms')}await b.close()}))})()
