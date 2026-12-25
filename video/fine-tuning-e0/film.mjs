import { chromium } from 'playwright'; import fs from 'fs'; import {spawn} from 'child_process';
const T=JSON.parse(fs.readFileSync('t.json')),N=Math.round(T.total*30),half=Math.ceil(N/2),[part]=process.argv.slice(2).map(Number); const a=part?half:0,z=part?N:half;
const b=await chromium.launch(),p=await b.newPage(); await p.goto('http://localhost:8123/film.html'); await p.evaluate(()=>window.ready);
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','20','-preset','medium',`p${part}.tmp.mp4`],{stdio:['pipe','inherit','inherit']});
const t0=Date.now(); for(let i=a;i<z;i+=15){const L=await p.evaluate(([i,n])=>Array.from({length:n},(_,k)=>shot((i+k)/30)),[i,Math.min(15,z-i)]); for(const s of L) if(!f.stdin.write(Buffer.from(s.split(',')[1],'base64'))) await new Promise(r=>f.stdin.once('drain',r));}
f.stdin.end(); await new Promise(r=>f.on('close',r)); await b.close(); fs.renameSync(`p${part}.tmp.mp4`,`p${part}.mp4`); console.log(part,(Date.now()-t0)/1000);
