#!/usr/bin/env node
// Prints the game's own clock for the score as JSON: the intro's phases and cue frames (storm/intro.mjs,
// storm/intro-cues.mjs) and each cinematic ultimate's length, impact, capture, stages and voice lines
// (arsenal-curriculum-cinema.mjs, arsenal-curriculum-data.mjs). score_compose.py runs this at render time, so a
// re-timed intro or ultimate rebuilds its cue.
//
//   node tools/score/game_timing.mjs [RIG_DIR] > timing.json
//
// RIG_DIR defaults to /home/user/project-TTK/abuja-blockout/character-lab/arsenal-rig (env TTK_RIG overrides).
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const rig=path.resolve(process.argv[2]??process.env.TTK_RIG??'/home/user/project-TTK/abuja-blockout/character-lab/arsenal-rig');
const load=rel=>import(pathToFileURL(path.join(rig,rel)).href);
const [intro,cues,cinema,data,victory]=await Promise.all([
  load('storm/intro.mjs'),load('storm/intro-cues.mjs'),load('arsenal-curriculum-cinema.mjs'),
  load('arsenal-curriculum-data.mjs'),load('arsenal-curriculum-victory.mjs')
]);

const ultimates={};
for(const id of ['tome-of-oblivion','the-final-examination','the-theory-of-everything']){
  const move=data.curriculumMoves[id];
  const stages=[];let end=null,impact=null;
  // The script table is private to the cinema module: walk a confirmed action frame by frame and read the scene.
  for(let frame=0;frame<2000;frame++){
    const scene=cinema.sampleCurriculumCinema({curriculum:{action:{id,frame,confirmed:true,origin:[0,0,0],target:[0,0,2.4]}},
      state:{position:[0,0,0],steps:4000+frame}});
    if(!scene){end=frame;break;}
    impact=scene.impact;
    if(!stages.length||stages.at(-1).id!==scene.phase)stages.push({id:scene.phase,frame});
  }
  const capture=move.beats.find(b=>b.kind==='capture')?.at??null;
  const hit=move.beats.find(b=>!b.kind)?.at??null;
  ultimates[id]={name:move.name,end,impact,capture,hit,moveEnd:move.end,stages,lines:cinema.curriculumVoiceCues(id)};
}

console.log(JSON.stringify({
  rig,
  intro:{beat:intro.introBeat,frames:intro.introFrames,rematchStart:intro.rematchStart,
    phases:intro.introPhases,cues:cues.introCues,curtains:intro.introCurtains.map(c=>c.frame)},
  ultimates,
  victory:victory.victoryTiming
},null,1));
