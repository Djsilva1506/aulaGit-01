const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{const TL=JSON.parse(fs.readFileSync('timeline.json'));const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/scene.html');await p.evaluate(j=>setTL(j),TL);
await p.evaluate(()=>Promise.all([document.fonts.load('900 60px "Inter Display"'),document.fonts.load('60px "Noto Color Emoji"','😭')]));
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-i','-','-i','mix.wav','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','video.mp4']);
ff.stderr.on('data',d=>process.stderr.write(d));
const n=Math.round(TL.total*30);
for(let i=0;i<n;i++){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',0.93);},i/30);
 const buf=Buffer.from(d.split(',')[1],'base64');if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%300===0)console.log(i,'/',n);}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('done');})();
