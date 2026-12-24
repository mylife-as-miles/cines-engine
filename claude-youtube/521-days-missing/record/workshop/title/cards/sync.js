// what each frame of the film really draws: every word's strength (alpha of its draw call x the layer's fade) on the film's frame grid
const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{ const R='/home/user/cines-engine/claude-youtube/521-days-missing/'; const lay=JSON.parse(fs.readFileSync(process.argv[2])), edl=JSON.parse(fs.readFileSync(R+'design/edit/EDL_v2.json')), cards=JSON.parse(fs.readFileSync(R+'design/edit/voice_cards.json')).passages;
 const b=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await b.newPage({viewport:{width:1920,height:1080}});
 await p.goto('file://'+R+'gfx/voice.html'); await p.waitForFunction(()=>window.READY===true);
 await p.evaluate(()=>{ window.LOG=[]; const o=ctx.fillText.bind(ctx); ctx.fillText=(s,x,y)=>{ const m=ctx.getTransform(); LOG.push([s,ctx.globalAlpha,Math.round(m.e+x),Math.round(m.f+y)]); o(s,x,y); }; });
 let worst=0,n=0; const late=[];
 for(const v of edl.voice){ if(!cards[v.id]) continue; const W=cards[v.id].words, frames=[]; let low=0;
  for(const s of edl.shots){ for(const l of (lay[s.id]||[])){ if(Math.abs(s.start+l.t0-l.in-(v.start-1))>.002) continue;
    const dur=s.frames/24, end=l.t1===undefined?dur:l.t1, fo=l.t1===undefined?0:.3, fi=l.t0>0?.25:0;
    const ks=[]; for(let k=0;k<s.frames;k++){const t=k/24; if(t>=l.t0-1e-6&&t<end-1e-6) ks.push(k);}
    const pl2=JSON.parse(JSON.stringify(l.plan)); for(const L of pl2.lines) for(const w of L[2]){ const k=W.findIndex(x=>Math.abs(x[1]+1-w[1])<.0006&&x[0]===w[0]); if(k<0) throw 'word '+w; w[0]=w[0]+'\u200b'.repeat(k+1);} 
    const got=await p.evaluate(([pl,ts])=>{window.PLAN=pl; return ts.map(t=>{LOG.length=0;window.draw('card',t);return LOG.slice()})},[pl2,ks.map(k=>k/24-l.t0+l.in)]);
    got.forEach((g,q)=>{const t=ks[q]/24, f=Math.min(fi?(t-l.t0)/fi:1, fo?(end-t)/fo:1, 1); frames.push({T:s.start+t, shot:s.id, ws:g.map(([a,b,x,y])=>[a,b*f,x,y])});}); } }
  frames.sort((a,b)=>a.T-b.T);
  // words in order: the n-th word of the passage = the first yet unmatched appearance of that text
  const first=[], last=[]; let cursor=0;
  for(let i=0;i<W.length;i++){ const [w,s]=W[i], h=v.start+s; let f=null,z=null;
    for(const F of frames){ if(F.T<h-.2) continue; if(F.T>h+.6&&!f) break; const hit=F.ws.filter(q=>q[0]===w+'\u200b'.repeat(i+1)&&q[1]>=.5); if(hit.length&&!f){f=F.T} if(f&&hit.length) z=F.T; if(f&&!hit.length) break; }
    const d=f===null?9:f-h; n++; if(d>.1||d<-.1) late.push([v.id,i,w,+d.toFixed(3)]); worst=Math.max(worst,Math.abs(d)); first.push(d); last.push(z-f+1/24); }
  const L=W.length-1; console.log(v.id, 'frames',frames.length,' word seen minus heard: from',Math.min(...first).toFixed(3),'to',Math.max(...first).toFixed(3),' last word stands',last[L].toFixed(2),'s  shortest-standing word',W[last.indexOf(Math.min(...last))][0],Math.min(...last).toFixed(2)); 
 }
 console.log(n,'words; beyond 0.1 s:',JSON.stringify(late)); await b.close(); })();
