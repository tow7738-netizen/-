const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [,,mode,...a]=process.argv;const b=await chromium.launch();const mk=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>m.type()=='error'&&console.log(m.text().slice(0,900)));p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('http://localhost:8123/v13.html');await p.evaluate(()=>window.ready);return p};
if(mode=='s'){const p=await mk();for(const t of a){fs.writeFileSync(`out13/s_${t}.jpg`,Buffer.from((await p.evaluate(t=>frame(t),+t)).split(',')[1],'base64'))}}
else{const fps=30,N=Math.round(8.8*fps);fs.mkdirSync("fr13",{recursive:true});let n=0;await Promise.all([0,1,2,3].map(async()=>{const p=await mk();while(n<N){const i=n;n+=2;const B=Buffer.from((await p.evaluate(t=>frame(t,.97),i/fps)).split(',')[1],'base64');for(const k of[i,i+1])fs.writeFileSync(`fr13/${String(k).padStart(4,'0')}.jpg`,B)}}))}
await b.close()})();
