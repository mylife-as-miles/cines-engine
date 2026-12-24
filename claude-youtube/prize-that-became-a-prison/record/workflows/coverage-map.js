export const meta = {
  name: 'coverage-map',
  description: 'Map every beat of the Dawn Hunt script to the frames that exist, verify the claims adversarially, and rank the missing scenes',
  phases: [
    { title: 'Map', detail: 'one agent per group of three chapters: beats, coverage, gaps' },
    { title: 'Verify', detail: 'a skeptic re-opens the frames and the script for each group' },
    { title: 'Synthesize', detail: 'one agent writes design/COVERAGE.md and ranks the new scenes' },
  ],
}

const ROOT = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
const GROUPS = args.groups

const BEAT = { type: 'object', properties: {
  chapter: { type: 'string' }, beat: { type: 'string' }, narration: { type: 'string' }, seconds: { type: 'number' },
  presentation: { type: 'string', enum: ['fluorescent_noir', 'evidence_table', 'void_stage', 'motion_graphics', 'archive'] },
  covered: { type: 'string', enum: ['yes', 'partly', 'planned', 'no'] },
  covered_by: { type: 'array', items: { type: 'string' } },
  note: { type: 'string' },
  proposal_kind: { type: 'string', enum: ['none', 'new_stage', 'new_camera', 'motion_graphic', 'archive_item'] },
  proposal: { type: 'string' },
  priority: { type: 'number' } },
  required: ['chapter', 'beat', 'seconds', 'presentation', 'covered', 'covered_by', 'proposal_kind', 'proposal', 'priority'] }
const MAP_SCHEMA = { type: 'object', properties: { beats: { type: 'array', items: BEAT }, summary: { type: 'string' } }, required: ['beats', 'summary'] }
const SYNTH_SCHEMA = { type: 'object', properties: {
  file: { type: 'string' },
  coverage_seconds: { type: 'object', properties: { yes: { type: 'number' }, partly: { type: 'number' }, planned: { type: 'number' }, no: { type: 'number' } }, required: ['yes', 'partly', 'planned', 'no'] },
  new_stages: { type: 'array', items: { type: 'object', properties: {
    name: { type: 'string' }, chapters: { type: 'string' }, seconds_served: { type: 'number' }, beats: { type: 'string' }, cameras: { type: 'string' }, why: { type: 'string' }, rank: { type: 'number' }, risk: { type: 'string' } },
    required: ['name', 'chapters', 'seconds_served', 'beats', 'cameras', 'why', 'rank'] } },
  new_cameras: { type: 'array', items: { type: 'object', properties: { stage: { type: 'string' }, camera: { type: 'string' }, beat: { type: 'string' }, rank: { type: 'number' } }, required: ['stage', 'camera', 'beat', 'rank'] } },
  motion_graphics: { type: 'array', items: { type: 'string' } },
  archive_items: { type: 'array', items: { type: 'string' } },
  summary: { type: 'string' } },
  required: ['file', 'coverage_seconds', 'new_stages', 'new_cameras', 'motion_graphics', 'archive_items', 'summary'] }

const COMMON = `Project folder: ${ROOT}. Read: design/DECISIONS.md (the settled rules: no on-screen labels or text in 3D,
the 50/30/20 presentation formula, restraint), design/STYLE_PLAN.md (seconds per chapter and what each chapter shows in
each presentation), the script as text in out/coverage/script.txt (each chapter has its narration, a VISUAL note and a
SOUND note; lines 92-600 hold chapters 00-11), the stage briefs in scenes/agent_loop/stages.json and
coordination/lead_stages.json, and out/coverage/frames_index.txt (every finished frame: frames/graded/<stage>/<camera>.jpg).
Seven stages are being BUILT now and have no frames yet: hongkong_street, hotel_room, train (briefs in stages.json) and
aircraft_cabin, baggage_belt, prison_exterior, tim_desk (briefs in lead_stages.json): count a beat they will serve as
"planned". The film's pictures come from three sources: 3D stages (Fluorescent Noir, Evidence Table, Void Stage),
motion graphics made later (maps, dates, typography such as YES / WHEN? / 9 DAYS, the recreated email, calendar pages,
the seam cross-section), and cleared archive (almost none: one CC0 Hong Kong photograph and the source PDFs).
Hard limits for anything you propose: no paid generation; sets are built in Blender with Python from the 26 existing
props (listed in scenes/AGENT_BRIEF.md) plus built geometry; people only as the stone statues from scenes/people.py;
no legible text, logos, flags, emblems or real insignia in 3D; no staging of the alleged assault, no invented
photograph of Dawn, no invented event presented as fact; nothing sensational. Do not edit any file. Do not render.`

function mapPrompt(g) {
  return `You are mapping picture coverage for chapters ${g.chapters} of the documentary "The Prize That Became a Prison".
${COMMON}

For chapters ${g.chapters}: split each chapter into its picture beats (a beat = one image or shot idea the narration
needs for a few seconds; follow the narration paragraph by paragraph and the VISUAL note; a 70-second chapter usually
has 8-14 beats; the beats' seconds must add up to the chapter's length in STYLE_PLAN). For each beat give: the chapter,
a short name, the narration it sits under (a few words), seconds, which presentation should carry it (keep each chapter
near its STYLE_PLAN split), whether it is covered ("yes" a finished frame carries it well; "partly" a frame exists but
is the wrong framing, moment or content; "planned" a stage being built will serve it; "no"), covered_by as
"stage/camera" (open every frame you cite with the Read tool and look at it: a claim without having looked is not
allowed), a note, and a proposal: none, a new_camera in an existing stage (say which stage and what it frames), a
new_stage (name it, say what the set is and what it shows), a motion_graphic, or an archive_item. Priority 1 = the
film has a hole without it, 2 = would clearly improve the cut (retention needs a change of picture every 5-10 s),
3 = nice to have. Prefer new cameras in existing stages over new stages, and reuse over novelty. Return the beats and a
three-sentence summary.`
}

function verifyPrompt(g, m) {
  return `You are a skeptical second reader of a coverage map for chapters ${g.chapters} of "The Prize That Became a Prison".
${COMMON}

The first mapper's beats (JSON): ${JSON.stringify(m.beats)}

Try to prove it wrong, then return the corrected full list of beats for chapters ${g.chapters} in the same schema.
Check, in this order: (1) every "yes" and "partly": open the cited frame with the Read tool and judge whether it really
carries THAT beat (right moment, right objects, right people, readable at a glance); downgrade when it does not, and
say why in the note. (2) Missing beats: re-read each chapter's narration and VISUAL note line by line and add any
picture need the mapper skipped; make the seconds add up to STYLE_PLAN's chapter lengths. (3) Proposals that break a
hard limit (invented events, anything needing a real photograph, legible text in 3D, sensational staging, a real
recognisable building or emblem) are replaced by a compliant alternative or by "none" with the reason. (4) Proposals
that duplicate a stage being built are changed to "planned". (5) Priorities: be honest about what is a real hole.
Keep what is right; do not pad. Default to the more pessimistic coverage value when unsure.`
}

const verified = await pipeline(GROUPS,
  g => agent(mapPrompt(g), { label: `map:ch${g.chapters}`, phase: 'Map', schema: MAP_SCHEMA }),
  (m, g) => m ? agent(verifyPrompt(g, m), { label: `verify:ch${g.chapters}`, phase: 'Verify', schema: MAP_SCHEMA, effort: 'high' }) : null)

const beats = verified.filter(Boolean).flatMap(v => v.beats)
log(`${beats.length} beats verified across ${verified.filter(Boolean).length} of ${GROUPS.length} chapter groups`)
if (verified.filter(Boolean).length < GROUPS.length) log('WARNING: at least one chapter group returned nothing; the map is incomplete')

const synth = await agent(`You are the editor of the coverage map for the documentary "The Prize That Became a Prison".
${COMMON}
(Exception to "do not edit any file": you write exactly one new file, ${ROOT}/design/COVERAGE.md.)

The verified beats for all twelve chapters (JSON): ${JSON.stringify(beats)}

1. Write ${ROOT}/design/COVERAGE.md in plain English: a two-sentence lead with the totals (seconds covered yes /
partly / planned / no out of 928, and by presentation); one table per chapter (beat, seconds, presentation, coverage,
covered by, proposal); then "New stages, ranked", "New cameras in existing stages, ranked" (name the stage's owner:
Codex stages are inspection_room, checkin_hall, departure_gate, evidence_table, leather_market; the Claude session's
are detention_corridor, void_stage, visiting_room, hearing_room, courtroom, home, chicago_night, hongkong_street,
hotel_room, train; the lead session's are aircraft_cabin, baggage_belt, prison_exterior, tim_desk), "Motion graphics
needed" and "Archive items needed". Keep it tight: tables, no filler.
2. Merge proposals that describe the same set into one stage; drop any that duplicate a stage being built. Rank new
stages by seconds of film they serve and by whether the film has a hole without them; a stage that serves under 6
seconds and has a workable alternative is dropped. For each new stage give a builder-ready brief: beats (what it must
show, which props from scenes/AGENT_BRIEF.md, which people from scenes/people.py) and three cameras, in the style of
the briefs in coordination/lead_stages.json. Note any risk (a hard limit it sails close to).
3. Return the structured result (the file path, the coverage totals in seconds, the ranked new stages with briefs, the
new cameras, the motion graphics and archive items as short lines, and a five-sentence summary).`,
  { label: 'synthesize', phase: 'Synthesize', schema: SYNTH_SCHEMA, effort: 'high' })

return { beats: beats.length, groups_ok: verified.filter(Boolean).length, synth }
