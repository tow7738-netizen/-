const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [,,mode,...a]=process.argv;const b=await chromium.launch();const mk=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('http://localhost:8123/v11.html');await p.evaluate(()=>window.ready);return p};
if(mode=='s'){const p=await mk();for(const t of a){fs.writeFileSync(`out11/s_${t}.jpg`,Buffer.from((await p.evaluate(t=>frame(t),+t)).split(',')[1],'base64'))}}
else{const fps=30,N=Math.round(8.8*fps);fs.mkdirSync("fr11",{recursive:true});let n=0;await Promise.all([0,1,2,3].map(async()=>{const p=await mk();while(n<N){const i=n++;fs.writeFileSync(`fr11/${String(i).padStart(4,'0')}.jpg`,Buffer.from((await p.evaluate(t=>frame(t,.97),i/fps)).split(',')[1],'base64'))}}))}
await b.close()})();
