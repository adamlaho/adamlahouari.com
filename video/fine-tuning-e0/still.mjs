import { chromium } from 'playwright'; import fs from 'fs';
const b=await chromium.launch(),p=await b.newPage(); p.on('pageerror',e=>console.log(e.message)); p.on('console',m=>console.log(m.text())); await p.goto('http://localhost:8123/film.html'); await p.evaluate(()=>window.ready);
const T=JSON.parse(fs.readFileSync('t.json')); const ts=[T.segs[1].t1,T.segs[4].t1,T.segs[6].t1-.3,T.segs[7].t1,T.segs[10].t1,T.segs[13].t1,T.segs[16].t1,T.total-.3]; let i=0; for(const t of ts){fs.writeFileSync(`s${i++}.jpg`,Buffer.from((await p.evaluate(t=>shot(t),t)).split(',')[1],'base64'))} await b.close();
