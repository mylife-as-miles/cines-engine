#!/usr/bin/env node
// Rig trial (Synfig): read reach_v2 out of POPP (rig v2) as joint positions, one record per drawing.
//
//   node extract_pose.js [pose] [out.json]      default: reach_v2 -> out/reach_v2_joints.json
//
// pop_people.js is read, never edited: its source is evaluated in a sandbox with one extra line that hands this
// script the rig's own skeleton(), followOf() and pose table, so every joint below is exactly what POPP solves
// for that drawing (two-bone IK, spine curve, shoulder lead, torso stretch, cloth lag). Units: POPP local px at
// scale 1, x forward (facing +1), y down, origin = the ground point between the feet.
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');

const KIT = path.resolve(__dirname, '../../../pop-test/kit/pop_people.js');
const pose = process.argv[2] || 'reach_v2';
const out = process.argv[3] || path.join(__dirname, 'out', pose + '_joints.json');

let src = fs.readFileSync(KIT, 'utf8');
const hook = '  W.POPP = { figure,';
if (!src.includes(hook)) throw new Error('extract_pose: POPP export line not found (kit changed?)');
src = src.replace(hook, '  W.__TRIAL = { skeleton, stretchCh, followOf, pickKey, merge, CAST, POSES, noodle, nAt, GEST, FB, exposureOf };\n' + hook);
const ctx = vm.createContext({ console });
vm.runInContext(src, ctx, { filename: 'pop_people.js' });
const R = ctx.__TRIAL, POPP = ctx.POPP;

const D2R = Math.PI / 180;
const def = R.POSES[pose];
if (!def) throw new Error('no pose ' + pose);
const ch0 = R.CAST.sam;
const r3 = v => Array.isArray(v) ? v.map(r3) : (typeof v === 'number' ? Math.round(v * 1000) / 1000 : v);

const drawings = [];
for (let i = 0; i < def.keys.length; i++) {
  const o = { drawing: i };
  const pk = R.pickKey(def, o);
  let p = ch0.over && ch0.over[pose] ? R.merge(pk.key, ch0.over[pose]) : pk.key;
  let ch = ch0;
  if (p.tst) { ch = R.stretchCh(ch, p.tst); p = Object.assign({}, p, { tsy: (p.tsy || 1) * p.tst }); }
  const env = {};
  const S = R.skeleton(ch, p, env);
  const fol = R.followOf(def, pk, ch0, pose, o, p, S, env);
  const arm = k => {
    const A = S[k], q = A.q || {}, side = k[1];
    const nd = R.noodle(A.sh, A.el, A.wr, q.rr == null ? .85 : q.rr, q.c == null ? (q.b || -1) * .03 : q.c);
    const end = R.nAt(nd, 1);
    const ang = Math.atan2(end.t[1], end.t[0]) + (q.r || 0) * D2R;
    // mid: halfway along POPP's 'noodle' arm (the rounded curve it actually skins), where the trial puts its elbow joint
    return { sh: A.sh, el: A.el, wr: A.wr, mid: R.nAt(nd, .5).p, handAng: ang, shape: q.s || 'relax', hk: q.hk || 1, splay: q.splay || 1, fing: q.fing || 1,
      flip: q.flip != null ? !!q.flip : side === 'F', st: q.st || 0, z: q.z || 'front', lead: q.lead || 0, up: q.up || 0 };
  };
  const leg = k => {
    const Lg = S[k], q = Lg.q || {}, wide = (ch0.bottom || {}).type === 'wide';
    const nd = R.noodle(Lg.hip, Lg.knee, Lg.ank, q.r == null ? (wide ? .5 : .78) : q.r, q.c || 0);   // as drawLegs
    return { hip: Lg.hip, knee: Lg.knee, ank: Lg.ank, mid: R.nAt(nd, .5).p, a: Lg.a };
  };
  const sp = [0, 1 / 3, 2 / 3, 1].map(s => S.spine(s));
  drawings.push(r3({
    drawing: i, expr: p.expr || ch0.expr, turn: S.turn, lean: p.lean || 0, bend: p.bend || 0, tst: p.tst || 1, T: S.T, shrug: p.shrug || 0,
    root: S.root, chest: S.chest, spine: sp, spine92: S.spine(.92), spineN: [0, 1 / 3, 2 / 3, 1].map(s => S.sn(s)),
    shB: S.shB, shF: S.shF, sh0: S.sh0 || null, hipB: S.hipB, hipF: S.hipF,
    neckBase: S.neckBase, headBase: S.headBase, headAng: S.headAng,
    aB: arm('aB'), aF: arm('aF'), lB: leg('lB'), lF: leg('lF'),
    fol: fol ? { hem: fol.hem, arms: fol.arms, legs: fol.legs } : null
  }));
}
const exposure = POPP.exposure(pose);
const res = { pose, source: 'pop_people.js (POPP rig v2), read-only', units: 'POPP local px at scale 1; x forward, y down; origin = ground point',
  cast: { head: ch0.head, neck: ch0.neck, neckW: ch0.neckW, torso: ch0.torso, leg: ch0.leg, arm: ch0.arm, ankle: ch0.ankle, hipW: ch0.hipW, shW: ch0.shW,
    hand: ch0.hand, shoe: ch0.shoe, body: ch0.body, legW: ch0.legW, armW: ch0.armW, skin: ch0.skin, headK: ch0.headK, face: ch0.face, hair: ch0.hair,
    top: ch0.top, bottom: ch0.bottom, socks: ch0.socks, shoes: ch0.shoes },
  gest: { relax: R.GEST.relax, open: R.GEST.open, palm: R.GEST.palm }, fb: R.FB,
  exposure, frames: exposure.reduce((a, e) => a + e.frames, 0), drawings };
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, JSON.stringify(res, null, 1));
console.log(pose, drawings.length, 'drawings,', res.frames, 'frames ->', out);
console.log('exposure', JSON.stringify(exposure));
