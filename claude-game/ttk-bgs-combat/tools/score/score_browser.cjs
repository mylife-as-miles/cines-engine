'use strict';
// The score's runtime in real Chromium, without the game renderer: decodes every installed file with the browser's
// own decoders, then drives createScore()/createIntroSound() through a round (intro, skip, FIGHT button, theme, an
// ultimate, its return, the knockout, victory) on the real mixer and records the music bus with MediaRecorder.
// Usage: node score-browser.cjs OUT_DIR
const fs=require('node:fs'),path=require('node:path');
const {createViewerServer}=require('/home/user/project-TTK/tooling/serve-viewer.cjs');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const out=path.resolve(process.argv[2]);
(async()=>{
  fs.mkdirSync(out,{recursive:true});
  const server=createViewerServer();await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const base='http://127.0.0.1:'+server.address().port;
  const browser=await chromium.launch({headless:true,args:['--autoplay-policy=no-user-gesture-required']});
  const errors=[];
  try{
    const page=await browser.newPage();
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(m.type()==='error'||m.type()==='warning')errors.push(m.type()+': '+m.text());});
    await page.goto(base+'/character-lab/arsenal-rig/storm/score-manifest.mjs');
    const result=await page.evaluate(async()=>{
      const root='/character-lab/arsenal-rig/';
      const {scoreManifest:M}=await import(root+'storm/score-manifest.mjs');
      const {getMixer}=await import(root+'storm/mixer.mjs');
      const {createScore,loopSpan}=await import(root+'storm/score.mjs');
      const {createIntroSound}=await import(root+'storm/intro-sound.mjs');
      const mix=getMixer(window);await mix.unlock();
      const ctx=mix.context,wait=s=>new Promise(r=>setTimeout(r,s*1000));
      const decoded={};
      const files=['intro.flac','fight.flac','victory.flac','defeat.flac',
        ...Object.values(M.ultimates).flatMap(u=>[u.file,u.release?.file].filter(Boolean)),
        ...M.loop.files.map(f=>f.file)];
      for(const f of files){
        const b=await ctx.decodeAudioData(await (await fetch(root+'sound/score/'+f)).arrayBuffer());
        decoded[f]={length:b.length,rate:b.sampleRate,channels:b.numberOfChannels};
        const lf=M.loop.files.find(x=>x.file===f);
        if(lf)decoded[f].span=loopSpan(b.length,M.loop.samples,b.sampleRate,lf.delay);
      }
      const canPlay=Object.fromEntries(M.loop.files.map(f=>[f.type,document.createElement('audio').canPlayType(f.type)]));
      const starts=[],t0=ctx.currentTime;
      const start=AudioBufferSourceNode.prototype.start;
      AudioBufferSourceNode.prototype.start=function(when=0,offset=0,duration){
        starts.push({at:+(when-t0).toFixed(3),offset:+(+offset).toFixed(3),length:this.buffer?.length,loop:this.loop,
          now:+(ctx.currentTime-t0).toFixed(3)});
        return start.call(this,when,offset,duration);
      };
      // record the music bus
      const tap=ctx.createMediaStreamDestination();mix.bus('music').connect(tap);
      const rec=new MediaRecorder(tap.stream,{mimeType:'audio/webm;codecs=opus',audioBitsPerSecond:256000});
      const chunks=[];rec.ondataavailable=e=>chunks.push(e.data);
      const score=createScore(window),sound=createIntroSound(window);
      const marks=[],mark=w=>marks.push({t:+(ctx.currentTime-t0).toFixed(3),w});
      score.update({gate:'ready',options:{sound:true}});
      await Promise.all(Object.values({a:mix.load(root+'sound/score/intro.flac')}));
      await wait(1.0);                                                     // the round menu: everything preloads
      rec.start();const r0=ctx.currentTime-t0;mark('recording');
      sound.unlock();sound.play(0);mark('intro play(0)');
      score.update({gate:'intro',options:{sound:true}});
      await wait(3.2);
      sound.stop();mark('skip');                                           // skipped before FIGHT
      score.update({gate:null,options:{sound:true},duel:{phase:'fight'}});mark('roundStart');
      await wait(6.0);
      const scene=(frame,confirmed)=>({gate:null,options:{sound:true},duel:{phase:'fight'},
        cinema:{id:'the-final-examination',frame,confirmed}});
      score.update(scene(0,false));mark('ultimate the-final-examination frame 0');
      // the scene's frames from a 60 Hz clock, as the game's simulation gives them: one 0.25 s stall at frame 60 (a
      // long frame or a hidden tab: the picture stops, the audio does not), and the ultimate's hit stop at the impact
      // (storm/impact.mjs stopPace: the frame count stands still, then crawls back to speed)
      const {stopPace}=await import(root+'storm/impact.mjs');
      const impact=M.ultimates['the-final-examination'].impactFrame;
      let prev=ctx.currentTime,frame=0,last=0,stalled=false,hit=null;
      while(last<161){
        await wait(0.004);
        if(!stalled&&last>=60){stalled=true;mark('stall 0.25 s at frame '+last);await wait(0.25);prev=ctx.currentTime;}
        const now=ctx.currentTime;
        frame+=(now-prev)*60*(hit===null?1:stopPace('ultimate',(now-hit)*1000));prev=now;
        if(hit===null&&frame>=impact){hit=now;frame=impact;mark('impact frame '+impact+': hit stop');}
        const f=Math.min(161,Math.floor(frame));
        if(f>last){last=f;score.update(scene(f,f>=16));if(f===impact+8)mark('frame '+f+' (release frame)');}
      }
      score.update({gate:null,options:{sound:true},duel:{phase:'fight'}});mark('scene over (frame 162)');
      await wait(5.0);
      score.update({gate:null,options:{sound:true},duel:{phase:'finish'}});mark('knockout');
      await wait(0.8);
      score.update({gate:null,options:{sound:true},duel:{phase:'over',winner:'bgs'},live:{curriculum:{victory:{frame:0}}}});
      mark('victory frame 0');
      await wait(6.5);
      rec.stop();await new Promise(r=>rec.onstop=r);
      const blob=new Blob(chunks,{type:'audio/webm'});
      const bytes=new Uint8Array(await blob.arrayBuffer());
      let bin='';for(let i=0;i<bytes.length;i+=8192)bin+=String.fromCharCode(...bytes.subarray(i,i+8192));
      score.dispose();sound.dispose();
      return {rate:ctx.sampleRate,state:ctx.state,decoded,canPlay,starts,marks,recordStart:r0,webm:btoa(bin),
        scoreState:score.state};
    });
    fs.writeFileSync(path.join(out,'bus.webm'),Buffer.from(result.webm,'base64'));
    delete result.webm;
    result.errors=errors;
    fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(result,null,1));
    console.log(JSON.stringify(result).slice(0,6000));
  }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e.stack);process.exit(1);});
