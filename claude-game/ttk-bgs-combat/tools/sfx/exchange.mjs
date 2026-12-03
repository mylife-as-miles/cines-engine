// The review exchange: a scripted 11-12 s piece of the BGS fight, timed by the game's own code, as a list of sounds.
//
//   node tools/sfx/exchange.mjs [arsenal-rig dir] > exchange-events.json
//
// Scripted on the simulation tick axis: Academic Discipline (light, light, ... heavy knockdown) into the rival's jab
// (blocked), the rival's guard-break, the Loose-Leaf Cyclone, and the Tome of Oblivion. Every sound comes from the
// game's modules, not from this file: hits through impactSoundKind + impactCue (storm/sfx-cues.mjs), start-ups,
// whooshes, body falls and cutscene beats through createSfxCueTracker().observe(live) on one snapshot per tick, takes and
// pitch through the tracker's round robin and pitchFor. Wall time follows the hit stop: the clock runs 1 ms at a time
// and the simulation advances by storm/impact.mjs stopPace (the strongest shot still printing keeps the screen, as in
// createImpactTimeline), so a cue on tick T sounds when the frozen simulation actually reaches T. The tome's two voice
// lines come from its cinema script (frames 2 and 181), so the floor slam is heard against 'Moving on.'.
const rig=process.argv[2]??'/home/user/project-TTK/abuja-blockout/character-lab/arsenal-rig';
const {curriculumMoves}=await import(rig+'/arsenal-curriculum-data.mjs');
const {classifyImpact}=await import(rig+'/storm/fx-catalog.mjs');
const {stopPace,stopLength}=await import(rig+'/storm/impact.mjs');
const {impactKind,impactSoundKind}=await import(rig+'/arsenal-impact.mjs');
const {createSfxCueTracker,impactCue,pitchFor,hashInts}=await import(rig+'/storm/sfx-cues.mjs');
const {sfxBank}=await import(rig+'/storm/sfx-bank.mjs');
const {examination}=await import(rig+'/arsenal-examination.mjs');

const tickMs=1000/60,tomeFloorDelay=(examination.floor-examination.impact)/60;
const strongOrder=['chip','guard','light','medium','heavy','launcher','finisher','awakening','ultimate'];
const rank=w=>strongOrder.indexOf(w);

// The script (simulation ticks).
const player=[{id:'academic-discipline',start:20},{id:'loose-leaf-cyclone',start:262},{id:'tome-of-oblivion',start:340}];
const rivalJabs=[{start:165,art:null,heavy:false,blocked:true},{start:215,art:'guard-break',heavy:false,blocked:false}];
const guardTicks=[160,200];                       // the player holds guard through the first jab
const tomeLines=[[2,'activation','Class is now in session.'],[181,'moving-on','Moving on.']];
const endTick=575;

const actionAt=t=>{for(const p of player){const m=curriculumMoves[p.id];if(t>=p.start&&t<p.start+m.end)return {p,m,frame:t-p.start};}return null;};
const rival={state:'ready',frame:0,duration:0},me={state:'ready',frame:0,duration:0};
const enter=(a,state,duration=0)=>{a.state=state;a.frame=0;a.duration=duration;};
const timed=new Set(['block','stagger','knockdown','getup','jab']);
const advance=a=>{a.frame++;if(a.duration&&a.frame>=a.duration&&timed.has(a.state)){if(a.state==='knockdown')enter(a,'getup',28);else enter(a,'ready');}};

const tracker=createSfxCueTracker();
const events=[],marks=[];
let shot=null,sim=0,tick=-1,now=0,lastPlayed=null;
const begin=(weight,label)=>{
  if(shot&&now-shot.start<stopLength(shot.weight)&&rank(weight)<rank(shot.weight)&&rank(shot.weight)>=4)return;
  shot={weight,start:now,label};
};
const sfx=(sound,{gain=0,rate=1,offset=0,duration=null,key,seed,variant,why})=>{
  const entry=sfxBank[sound];
  events.push({t:+(now/1000).toFixed(4),tick,type:'sfx',sound,file:entry?entry.files[variant]:null,gain:+((entry?.gain??0)+gain).toFixed(2),
    rate:+rate.toFixed(4),offset:+offset.toFixed(4),...(duration!=null?{duration:+duration.toFixed(4)}:{}),key,why});
};

function hitAt(hit,why){
  const kind=impactSoundKind(hit),cue=impactCue(hit,kind);
  const look=classifyImpact({kind:impactKind(hit),source:hit.source,moveId:hit.id,beat:hit.beat},{ko:false});
  if(look)begin(look.weight,hit.id+'#'+hit.beat);
  if(!cue)return;
  const seed=hit.tick*8+(Number.isFinite(hit.beat)?hit.beat:0);
  const variant=tracker.variant(cue.sound,seed);
  sfx(cue.sound,{gain:cue.gain,rate:cue.split?1:pitchFor(cue.sound,seed),key:'hit:'+hit.id+'#'+hit.beat,
    seed,variant,why:why+' ('+kind+', '+(look?.weight??'-')+' stop)'});
  marks.push({t:+(now/1000).toFixed(4),tick,label:why});
}

function step(t){
  // Fighters' clocks: one frame per tick, as arsenal-sparring.mjs recover().
  if(t>0){advance(rival);advance(me);}
  if(t===guardTicks[0])enter(me,'guard');
  if(t===guardTicks[1]&&me.state==='guard')enter(me,'ready');
  for(const j of rivalJabs){
    if(t===j.start){enter(rival,'jab',30);rival.heavy=j.heavy;rival.closeArt=j.art;}
    if(t===j.start+14){
      const id=j.art?'rival-'+j.art:j.heavy?'rival-heavy':'rival-jab';
      const hit={id,source:'rival',tick:t,blocked:j.blocked,defense:j.blocked?'guard':undefined,defeated:false};
      hitAt(hit,j.blocked?'rival jab, blocked':'rival guard break');
      if(j.blocked)enter(me,'block',4);else enter(me,'stagger',15);
    }
  }
  const a=actionAt(t);
  if(a){
    const {p,m,frame}=a;
    if(m.ultimate&&frame===m.lock)marks.push({t:+(now/1000).toFixed(4),tick:t,label:p.id+' capture (lock)'});
    for(const [i,b] of (m.beats??[]).entries()){
      if(frame!==b.at||b.kind||!b.damage)continue;
      hitAt({id:p.id,source:'player',beat:i,tick:t,defeated:false},p.id+' beat '+i+' (frame '+b.at+')');
      if(b.knockdown)enter(rival,'knockdown',37);else if(rival.state!=='knockdown'&&rival.state!=='getup')enter(rival,'stagger',15);
    }
    if(p.id==='tome-of-oblivion'){
      if(frame===181)begin('heavy','tome mat');  // storm/impact.mjs cueOf: the giant tome reaches the mat
      for(const [at,id,text] of tomeLines)if(frame===at){events.push({t:+(now/1000).toFixed(4),tick:t,type:'voice',line:id,text,why:'tome cinema line at frame '+at});}
    }
  }
  const live={state:{steps:t,grounded:true},
    curriculum:a?{action:{id:a.p.id,frame:a.frame,confirmed:!curriculumMoves[a.p.id].ultimate||a.frame>=curriculumMoves[a.p.id].lock,sealed:false}}:{},
    sparring:{rival:{state:rival.state,frame:rival.frame,heavy:!!rival.heavy,closeArt:rival.closeArt??null,elevation:0},
      player:{state:me.state,frame:me.frame}}};
  for(const cue of tracker.observe(live)){
    const late=t-cue.tick;
    if(late>cue.maxLate)continue;
    if(cue.floor){
      sfx('ult-oblivion-floor',{offset:late/60,key:cue.key,variant:0,why:'tome floor (frame 181)'});
      marks.push({t:+(now/1000).toFixed(4),tick:t,label:'tome floor (frame 181)'});
      continue;
    }
    const seed=hashInts(cue.tick,cue.key.length,cue.key.charCodeAt(0));
    const variant=tracker.variant(cue.sound,seed);
    sfx(cue.sound,{gain:cue.gain,rate:pitchFor(cue.sound,seed),offset:Math.max(0,cue.offset+late/60),key:cue.key,seed,variant,why:'cue '+cue.key});
  }
}

// The clock: 1 ms steps; the simulation advances by the hit-stop pace and steps each tick it crosses.
for(now=0;tick<endTick;now++){
  const pace=shot?stopPace(shot.weight,now-shot.start):1;
  while(sim>=tick+1&&tick<endTick){tick++;step(tick);}
  sim+=pace/tickMs;
}
// The floor plays the take that pairs with the cover the impact started (arsenal-impact.mjs playFloor).
const cover=events.find(e=>e.sound==='ult-oblivion');
for(const e of events)if(e.sound==='ult-oblivion-floor'&&cover){
  const files=sfxBank['ult-oblivion-floor']?.files??[];
  e.file=files[Math.min(sfxBank['ult-oblivion'].files.indexOf(cover.file),files.length-1)]??null;
}
process.stdout.write(JSON.stringify({rig,tickMs,length_s:+(now/1000).toFixed(3),script:{player,rivalJabs,guardTicks},marks,events},null,1)+'\n');
