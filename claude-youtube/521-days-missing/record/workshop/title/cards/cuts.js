// at every cut inside a passage: do both shots' layers draw the same words at the same places at the moment of the cut?
const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{ const R='/home/user/cines-engine/claude-youtube/521-days-missing/'; const lay=JSON.parse(fs.readFileSync('layers.json')), edl=JSON.parse(fs.readFileSync(R+'design/edit/EDL_v2.json'));
 const b=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await b.newPage(); await p.goto('file://'+R+'gfx/voice.html'); await p.waitForFunction(()=>window.READY===true);
 await p.evaluate(()=>{window.LOG=[];const o=ctx.fillText.bind(ctx),r=ctx.fillRect.bind(ctx);ctx.fillText=(s,x,y)=>{const m=ctx.getTransform();LOG.push([s,+ctx.globalAlpha.toFixed(2),Math.round(m.e+x),Math.round(m.f+y)]);o(s,x,y)};ctx.fillRect=(x,y,w,h)=>{LOG.push(['bar',Math.round(x),Math.round(h)]);r(x,y,w,h)};});
 const ids=edl.shots.filter(s=>lay[s.id]); for(let i=0;i+1<ids.length;i++){ const A=ids[i],B=ids[i+1]; if(Math.abs(A.start+A.frames/24-B.start)>.01||Math.abs((A.start-lay[A.id][0].in)-(B.start-lay[B.id][0].in))>.002) continue;
  const t=B.start-A.start+lay[A.id][0].in; const g=async pl=>p.evaluate(([pl,t])=>{window.PLAN=pl;LOG.length=0;window.draw('card',t);return JSON.stringify(LOG.filter(q=>q[1]>.02))},[pl,t]); const x=await g(lay[A.id][0].plan),y=await g(lay[B.id][0].plan); console.log(A.id,'|',B.id,x===y?'same':'DIFFERENT'); }
 await b.close(); })();
