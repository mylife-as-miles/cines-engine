export const meta = {
  name: '521-stages-v2',
  description: 'Build Blender stages of 521 Days Missing on CPU ([model] agents), each with an independent critique and one fix round; the cast only in the run given cast:true',
  phases: [
    { title: 'Cast', detail: 'people.py for this film and a cast sheet' },
    { title: 'Build', detail: 'one builder per stage; renders queue through shoot.py' },
    { title: 'Critique', detail: 'an independent critic scores the final frames and checks the survivor rules' },
    { title: 'Fix', detail: 'the fixer applies the critique and re-renders' },
  ],
}

const ROOT = '/home/user/cines-engine/claude-youtube/521-days-missing'
const BRIEF = `${ROOT}/scenes/AGENT_BRIEF.md`
const PRIZE = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
const MAX_CRITIQUES = 2
const MODEL = 'opus'   // the author: sub-agents run on [model]
const STAGES = args.stages
const RUN_CAST = args.cast === true

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    cameras: { type: 'array', items: { type: 'object', properties: {
      name: { type: 'string' }, beat: { type: 'string' }, graded_path: { type: 'string' }, raw_path: { type: 'string' }, variant: { type: 'string' } },
      required: ['name', 'beat', 'graded_path'] } },
    changes: { type: 'string' },
    weaknesses: { type: 'array', items: { type: 'string' } },
    helper_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['cameras', 'changes', 'weaknesses'],
}

const CRIT_SCHEMA = {
  type: 'object',
  properties: {
    scores: { type: 'object', properties: {
      composition: { type: 'number' }, lighting: { type: 'number' }, materials: { type: 'number' },
      set_dressing: { type: 'number' }, grounding_scale: { type: 'number' }, cast: { type: 'number' },
      story_read: { type: 'number' }, technical: { type: 'number' } },
      required: ['composition', 'lighting', 'materials', 'set_dressing', 'grounding_scale', 'cast', 'story_read', 'technical'] },
    rule_violations: { type: 'array', items: { type: 'string' } },
    pro_level: { type: 'boolean' },
    verdict: { type: 'string' },
    fixes: { type: 'array', items: { type: 'object', properties: {
      priority: { type: 'number' }, camera: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } },
      required: ['priority', 'problem', 'fix'] } },
  },
  required: ['scores', 'rule_violations', 'pro_level', 'verdict', 'fixes'],
}

const CAST_PROMPT = `You are the cast agent for the documentary "521 Days Missing". Read the shared brief first and follow it exactly: ${BRIEF}
Then read ${ROOT}/design/DECISIONS.md, /home/user/cines-engine/claude-youtube/noir-kit/README.md, noir-kit/cast.py and noir-kit/rigged.py, and
${ROOT}/scenes/people_prize_reference.py (the last film's people module: a working example of this film's needs: its fabric rule,
_dress, officer, staff and man helpers; its named characters do not belong in this film).

${ROOT}/scenes/people.py and ${ROOT}/scenes/stages/cast_sheet.py already exist from an earlier run that was interrupted on 4 December before any review: read both and continue them rather than starting over. The first previews are in ${ROOT}/out/stages/cast_sheet/ (p1_*); the author has seen them: the hood hides the face, but the girl's figure reads as a crude blob (a lumpy shape with no shoulders, no sleeves and no real hood shape). Make her read as a real teenager in a real hooded sweatshirt: shoulders, sleeves, the hood's opening and fabric folds, a natural seated hunch. Keep people.py's API stable: other agents are waiting to use it. It is this film's whole cast, so every stage shows the same people. Keep the fabric rule and the useful
generic helpers; remove the last film's characters. Document the API in the module docstring. It must provide:
- teen(): the girl. She is only ever seen from BEHIND or as a silhouette: female, about 163 cm, slight, in a plain dark cold-grey
  hooded sweatshirt with the HOOD UP as real geometry (model the hood yourself; it must hide the head and every facial feature from the
  sides and from three-quarter behind, so that no camera placed behind or beside her can see a face), plain dark trousers, plain shoes.
  Give a helper that returns her seated and hunched (on a floor or a bed edge, knees up, arms round the knees or hands in her lap hidden
  by her body), for example teen(pose="sit_floor"|"sit_edge"|"stand").
- agent(name, variant=0|1|2): three federal agents who differ (two men and a woman; different height, build, age, hair, suit tint): plain
  dark suits or jacket and shirt, no insignia, no caps, no lanyards with text. Helpers or documented pose dicts for: seated leaning in to
  listen, standing with arms folded, standing by a window.
- parent(): one adult in plain home clothes (a cardigan or casual jacket), designed to be seen from behind, with a pose helper for a
  phone held to the ear in which the hand, forearm and sleeve are clearly attached and the elbow is bent naturally. Build a tiny generic
  slab phone for the hand (no brand).
- deputy(name, variant=0|1): a county deputy or state trooper in a plain dark uniform shirt and trousers, no patches or badges with detail,
  no hat (or the kit's peaked cap in a dark tone); a seated-at-desk pose seen from behind.
- mother(): an adult woman in plain clothes, designed to be seen from behind standing in a doorway or on a porch.
Then write ${ROOT}/scenes/stages/cast_sheet.py, a stage for scenes/shoot.py on a plain dark floor with one soft key and a rim light, with cameras:
lineup_front (the adults only, facing camera), lineup_back (everyone from behind, including the teen standing), teen_back (the teen seated,
from behind and slightly above, close enough to judge the hood: confirm no facial feature is visible), teen_side (the teen seated from
the side at eye height: confirm the hood hides the face; if anything of the face shows, fix the hood until it does not), parent_call (the
parent from behind with the phone at the ear, close enough to judge the hand and arm), agents (the three agents in their listening poses).
Render previews as you work (at most 14 renders in all), then final frames for every camera at --res 1280x720 --spp 64 named
final_<cam>.png in ${ROOT}/out/stages/cast_sheet/. Look at every final enlarged where a hand or the hood matters and fix what you see.
Save your report as JSON to ${ROOT}/scenes/agent_loop/reports/cast_sheet.json (create the folder) and return the structured report: each
camera's beat and graded and raw paths, what you built (the API), known weaknesses, helper problems.`

function buildPrompt(s) {
  const reuse = s.reuse ? `\nReuse: ${s.reuse}.` : ''
  return `You are the stage agent for "${s.name}" in the documentary "521 Days Missing".
Read the shared brief first and follow it exactly, including its hard rules and its "Lessons already paid for": ${BRIEF}
Then read ${ROOT}/design/DECISIONS.md and the script (${ROOT}/design/script/SCRIPT.md) for the chapters your stage serves: ${s.chapters}.
For the house look, open three or four boards in ${PRIZE}/design/boards/ (for example latest_home.jpg, latest_void_stage.jpg,
latest_tim_desk.jpg, latest_prison_exterior.jpg) and read one or two of that film's stage modules that are close to yours
(${PRIZE}/scenes/stages/: home.py, tim_desk.py with its screen corners, prison_exterior.py, void_stage.py, evidence_table.py) for how a
stage is put together. Read, never edit them; you may copy useful code into your own module.

Your stage: ${ROOT}/scenes/stages/${s.name}.py (helpers ${s.name}_*.py). Create it.${reuse}
What it must show: ${s.beats}
Cameras to deliver (you may add one if the stage needs it): ${s.cameras}
${s.people ? `People: only through ${ROOT}/scenes/people.py (read its docstring; the cast agent finished it before you started). Obey the survivor rules to the letter.` : 'This stage has no people in it: do not add any.'}
If ${ROOT}/scenes/stages/${s.name}.py already exists (an earlier run was interrupted on 4 December before any final frame), read it and its helpers first and continue them rather than starting over.

Goal: frames that would sit in a fern or LEMMiNO documentary and read as professional CG in this channel's look: a lit island in the
dark, deep but readable shadows, cold desaturated light, amber only where your brief names it. Work like a careful set builder: a
complete, correct blockout first with all cameras framed (cheap previews), then realism: bevels that catch light, believable materials
with roughness variation and wear, contact shadows and grounding, motivated practical lights, restrained dressing that tells the place,
clean silhouettes, compositions with a clear subject and depth (foreground, subject, background), and no wide that looks like a toy.
Check every render critically against the brief and fix what you see. Keep within the render budget in the brief (at most 16 renders:
plan them; render several cameras in one build with a comma list or all).

Deliver final frames for every camera (and every variant your brief names) at --res 1280x720 --spp 64 named final_<cam>.png (variants:
final_<cam>_<variant>.png or the names your brief gives) in ${ROOT}/out/stages/${s.name}/; shoot.py writes final_<cam>_graded.png beside
each. Where a camera frames a screen or page for graphics, make sure its corners file is written. Save your report as JSON to
${ROOT}/scenes/agent_loop/reports/${s.name}.json (create the folder if needed) and return the structured report: for each camera its
beat and the graded and raw paths, what you built, known weaknesses, helper problems.`
}

function critiquePrompt(s, frames, round) {
  const list = frames.map(f => `- ${f.name}${f.variant ? ' [' + f.variant + ']' : ''} (${f.beat}): ${f.graded_path}`).join('\n')
  return `You are an independent, demanding reviewer of CG frames for a YouTube documentary. You did not make them.
Read ${BRIEF} (the film, the look, the hard rules, the lessons) and ${PRIZE}/design/REFERENCES.md (what fern's films do).
For a professional CG bar, look at a few stills from the reference Blender films: /home/user/leonxlnx/koi-pond-keycap/out/stills/
and /home/user/leonxlnx/cube-to-cafe-racer/media/stills.jpg (a different, high-key look: judge craft, not style), and at the channel's
own last film: ${PRIZE}/design/boards/latest_void_stage.jpg and latest_home.jpg.

Stage: ${s.name} — ${s.beats}
Final graded frames to review (open every one with the Read tool; open the raw .png beside one if colour or noise is in doubt; where a
hand, a hood or a small detail matters, crop and enlarge it with ffmpeg into your scratch folder and look again):
${list}

First check the hard rules and list every breach in rule_violations (empty if none): any facial feature of the girl visible; any hand
without the arm it belongs to; the accused shown as a figure; the other child shown; staged harm or restraint; legible text, a real
brand, logo, insignia or copied game art; amber used on anything but the signal named in the stage's brief; a red accent.
Then score 1-10 for the stage as a whole: composition (clear subject, framing, depth, no toy-like wide), lighting (motivated, contrast,
falloff, no flat fill, no clipping, deep but readable shadows), materials (believable, no plastic CG sheen, bevels, wear), set_dressing
(believable density, tells the place, restrained), grounding_scale (contact, no floating or intersecting, real sizes), cast (statue
people posed believably, no clipping, clothes; if the stage has no people, score how well the absence is staged), story_read (does each
frame carry its beat for a viewer who hears the narration), technical (noise, fireflies, aliasing, haze speckle). Set pro_level true
only if it would sit in a fern film without looking amateur. Be specific and harsh; do not round up. Then list the fixes that would
raise it most, highest priority first (1 = must; every rule violation is a priority 1), each tied to a camera where it applies, with
a concrete instruction a Blender Python author can act on (which object, what change, roughly what values). At most eight fixes. This is
critique round ${round}. Do not edit the stage's files or render. Save your critique as JSON to
${ROOT}/scenes/agent_loop/reports/${s.name}.critique${round}.json and return it.`
}

function fixPrompt(s, frames, crit, round) {
  const fixes = crit.fixes.map(f => `[P${f.priority}]${f.camera ? ' (' + f.camera + ')' : ''} ${f.problem} -> ${f.fix}`).join('\n')
  const viol = crit.rule_violations.length ? `\nRULE VIOLATIONS (fix these first, without exception):\n- ${crit.rule_violations.join('\n- ')}` : ''
  return `You are the stage agent for "${s.name}" in the documentary "521 Days Missing", fix round ${round}.
Read the shared brief first and follow it exactly: ${BRIEF}
Your module: ${ROOT}/scenes/stages/${s.name}.py (plus any ${s.name}_*.py helpers). What it must show: ${s.beats}
Cameras: ${s.cameras}

An independent reviewer scored the current final frames ${JSON.stringify(crit.scores)} and said: ${crit.verdict}${viol}
Their fixes, highest priority first:
${fixes}

Apply them, the priority 1 items first, verifying each with preview renders (--res 960x540 --spp 24, --nocast where the cast is not
involved; at most 16 renders in all, finals included, so batch cameras in one build). Use your judgement where a fix conflicts with the
brief or the look, and say so. Then re-render every camera and variant as final_<cam>.png at --res 1280x720 --spp 64 in
${ROOT}/out/stages/${s.name}/ (overwrite), and look at each final before you finish. Overwrite your report at
${ROOT}/scenes/agent_loop/reports/${s.name}.json and return the structured report with the final graded paths.`
}

function passes(c) {
  const v = Object.values(c.scores)
  const mean = v.reduce((a, b) => a + b, 0) / v.length
  return { ok: c.pro_level && c.rule_violations.length === 0 && Math.min(...v) >= 6 && mean >= 7.5, mean: Math.round(mean * 10) / 10, min: Math.min(...v) }
}

async function loop(s, rep) {
  const history = []
  for (let round = 1; round <= MAX_CRITIQUES; round++) {
    const crit = await agent(critiquePrompt(s, rep.cameras, round), { label: `critique:${s.name}#${round}`, phase: 'Critique', schema: CRIT_SCHEMA, effort: 'high', model: MODEL })
    if (!crit) break
    const p = passes(crit)
    history.push({ round, scores: crit.scores, mean: p.mean, min: p.min, pro_level: crit.pro_level, violations: crit.rule_violations, verdict: crit.verdict, fixes: crit.fixes })
    log(`${s.name}: critique ${round} mean ${p.mean}, min ${p.min}, violations ${crit.rule_violations.length}${p.ok ? ' — PASSED' : ''}`)
    if (p.ok) return { stage: s.name, passed: true, rounds: history, report: rep }
    if (round === MAX_CRITIQUES && crit.rule_violations.length === 0) {
      log(`${s.name}: stopped after ${MAX_CRITIQUES} critiques; its last fixes are recorded, not applied`)
      return { stage: s.name, passed: false, rounds: history, report: rep }
    }
    const fixed = await agent(fixPrompt(s, rep.cameras, crit, round), { label: `fix:${s.name}#${round}`, phase: 'Fix', schema: BUILD_SCHEMA, model: MODEL })
    if (fixed) rep = fixed
    if (round === MAX_CRITIQUES) return { stage: s.name, passed: false, rounds: history, report: rep, note: 'a rule violation was fixed after the last critique: not re-reviewed' }
  }
  return { stage: s.name, passed: false, rounds: history, report: rep }
}

const NEED_CAST = RUN_CAST
phase(NEED_CAST ? 'Cast' : 'Build')
const castDone = !NEED_CAST ? Promise.resolve(null) : agent(CAST_PROMPT, { label: 'cast', phase: 'Cast', schema: BUILD_SCHEMA, model: MODEL })
  .then(rep => rep ? loop({ name: 'cast_sheet', beats: 'The film\'s cast sheet: the girl (only ever from behind, hood up, no facial feature visible from any camera), three federal agents, a parent with a phone at the ear, a deputy and a mother, as matte statue people. Judge the people themselves, the hood, the hands and the clothes; set dressing and story do not apply (score them 6).', cameras: 'lineup_front, lineup_back, teen_back, teen_side, parent_call, agents', people: true }, rep) : { stage: 'cast_sheet', error: 'cast agent failed' })

async function runStage(s) {
  if (s.people) await castDone
  const rep = await agent(buildPrompt(s), { label: `build:${s.name}`, phase: 'Build', schema: BUILD_SCHEMA, model: MODEL })
  if (!rep) return { stage: s.name, error: 'builder failed' }
  return loop(s, rep)
}

// stages without people start at once; stages with people wait for the cast
const ordered = [...STAGES.filter(s => !s.people), ...STAGES.filter(s => s.people)]
const results = await pipeline(ordered, s => runStage(s))
const cast = await castDone
return { cast, stages: results }
