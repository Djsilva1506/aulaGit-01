const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log('LOG',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/scene.html');await p.evaluate(j=>setTL(j),JSON.parse(fs.readFileSync('timeline.json')));
await p.evaluate(()=>document.fonts.load('900 60px "Inter Display"'));
const ts=process.argv.slice(2).map(Number);
await p.evaluate(()=>{window.COVER=1});for(const t of ts){await p.evaluate(t=>render(t),t);await p.screenshot({path:`capa.png`});}
await b.close();})();
