export const meta = {
  name: 'lead-critiques-2',
  description: "Critiques for Codex's C14 (void_stage) and C16 (inspection_room handbags), checked; plus one first critique each of the three handed-back stages before handover",
  phases: [
    { title: 'Critique', detail: 'one fresh critic per item; none of them made the frames' },
    { title: 'Check', detail: 'a second reader checks each critique against the frames before it is posted' },
  ],
}

const ROOT = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
const BRIEF = `${ROOT}/scenes/AGENT_BRIEF.md`
const REQ = args.requests

const CRIT_SCHEMA = {
  type: 'object',
  properties: {
    scores: { type: 'object', properties: {
      composition: { type: 'number' }, lighting: { type: 'number' }, materials: { type: 'number' },
      set_dressing: { type: 'number' }, grounding_scale: { type: 'number' }, cast: { type: 'number' },
      story_read: { type: 'number' }, technical: { type: 'number' } },
      required: ['composition', 'lighting', 'materials', 'set_dressing', 'grounding_scale', 'cast', 'story_read', 'technical'] },
    pro_level: { type: 'boolean' },
    verdict: { type: 'string' },
    answers: { type: 'string' },
    fixes: { type: 'array', items: { type: 'object', properties: {
      priority: { type: 'number' }, camera: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } },
      required: ['priority', 'problem', 'fix'] } },
  },
  required: ['scores', 'pro_level', 'verdict', 'answers', 'fixes'],
}

function critPrompt(r) {
  return `You are an independent, demanding reviewer of CG frames for a YouTube documentary. You did not make them.
Read ${BRIEF} (the film, the look, the hard rules, the lessons), ${ROOT}/design/REFERENCES.md (what fern's films do) and
${ROOT}/design/DECISIONS.md (the settled rules; the grade is "A fixed"; no on-screen text, labels, logos or brand marks,
and nothing letter-like that could read as text). For a professional CG bar, glance at
/home/user/leonxlnx/koi-pond-keycap/out/stills/ (a different, high-key look: judge craft, not style).

${r.kind === 'request' ? `Request ${r.id} from the stage's builder (Codex), verbatim: "${r.text}"` : `This is the FIRST critique of a newly built stage, before it is handed to a second artist (Codex) who will improve it. The builder's own notes on it: "${r.text}"`}
Stage: ${r.stage}. Its brief: ${ROOT}/scenes/agent_loop/stages.json (entry "${r.stage}"); its code is ${ROOT}/scenes/stages/${r.stage}.py (and any ${r.stage}_*.py beside it), so you can name real objects, lights and values in your fixes.
Frames to review: every JPEG in ${ROOT}/frames/graded/${r.stage}/ ${r.only ? '(this request is about the ' + r.only + ' camera: score the stage, but judge that camera in detail)' : ''}; the raw PNGs are in ${ROOT}/frames/raw/${r.stage}/.
Open every frame with the Read tool; measure with Python (PIL/numpy) where a claim depends on values.
${r.prev ? 'The stage\'s previous critique, for context only (do not copy its scores): ' + r.prev : 'There is no previous critique.'}
${r.extra || ''}

Score each 1-10 for the stage as a whole: composition, lighting, materials, set_dressing, grounding_scale, cast (if
the frames have no people, score how well the absence is staged), story_read, technical. Set pro_level true only if
it would sit in a fern film without looking amateur. Be specific and harsh; do not round up. In "answers", answer the
builder's questions directly, one by one (for a first critique: say what each camera's beat needs that it lacks).
Then list the fixes that would raise it most, highest priority first (1 = must), each tied to a camera, with a
concrete instruction a Blender Python author can act on. Do not edit files or render.`
}

function checkPrompt(r, c) {
  return `You are checking a critique before it is sent to the artist. Stage ${r.stage}, frames in
${ROOT}/frames/graded/${r.stage}/ (open each with the Read tool), code in ${ROOT}/scenes/stages/${r.stage}.py.
The critique (JSON): ${JSON.stringify(c)}
For each fix and each claim in the verdict and answers: is it true of the frames as they are now (not of an older
version)? Remove or correct anything false, vague or contradicting ${ROOT}/design/DECISIONS.md (for example asking for
text, logos, a different grade or a paid asset). Keep the scores unless one is plainly inconsistent with the verdict;
if you change a score say why in the verdict. Return the corrected critique in the same schema.`
}

const out = await pipeline(REQ,
  r => agent(critPrompt(r), { label: `critique:${r.id}:${r.stage}`, phase: 'Critique', schema: CRIT_SCHEMA, effort: 'high' }),
  (c, r) => (c && r.check) ? agent(checkPrompt(r, c), { label: `check:${r.id}`, phase: 'Check', schema: CRIT_SCHEMA }) : c)

return REQ.map((r, i) => ({ id: r.id, stage: r.stage, file: r.file, kind: r.kind, critique: out[i] }))
