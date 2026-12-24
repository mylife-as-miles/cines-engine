// node stills.js jobs.json : [{plan, t, out}] -> transparent PNGs, one browser; also prints the lines' sizes per plan
const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{ const b=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await b.newPage({viewport:{width:1920,height:1080}});
 const er=[]; p.on('pageerror',e=>er.push(e.message)); p.on('console',m=>{if(m.type()==='error')er.push(m.text())});
 await p.goto('file:///home/user/cines-engine/claude-youtube/521-days-missing/gfx/voice.html'); await p.waitForFunction(()=>window.READY===true);
 const jobs=JSON.parse(fs.readFileSync(process.argv[2])); const sizes={};
 for(const j of jobs){ await p.evaluate(pl=>{window.PLAN=pl},j.plan);
  const u=await p.evaluate(t=>{window.draw('card',t);return document.getElementById('c').toDataURL('image/png')},j.t); fs.writeFileSync(j.out,Buffer.from(u.split(',')[1],'base64'));
  sizes[j.shot]=await p.evaluate(()=>window.boxes()); }
 fs.writeFileSync(process.argv[2].replace('.json','.sizes.json'),JSON.stringify(sizes,null,0)); if(er.length)console.log('ERR',er.slice(0,4)); await b.close(); })();
