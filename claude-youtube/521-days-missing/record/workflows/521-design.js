export const meta = {
  name: '521-design',
  description: 'Fact-check the script against its sources, catalogue real archive material, and choose the shot plan from three independent treatments',
  phases: [
    { title: 'Sources', detail: 'one reader per source page' },
    { title: 'Research', detail: 'fact-check with updates since the cutoff; archive catalogue' },
    { title: 'Treatments', detail: 'three directors, three angles' },
    { title: 'Judges', detail: 'retention, survivor safety and law, cinematography and feasibility' },
    { title: 'Shot plan', detail: 'synthesis into the plan the builders use' },
  ],
}

const ROOT = '/home/user/cines-engine/claude-youtube/521-days-missing'
const BRIEF = `${ROOT}/scenes/AGENT_BRIEF.md`
const PRIZE = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
const HANDBOOK = '/home/user/cines-engine/.claude/skills/cines-engine/references'
const SOURCES = args.sources
const MODEL = 'opus'   // the author: sub-agents run on [model]

const NAME_RULE = `The girl in this story is a minor and a survivor. Never write her name, in any form, in anything you return or save: call her "the girl". Do not describe or save any photograph of her. Do not name the other child or the parent.`

// ---------- Sources: one reader per page ----------
phase('Sources')
const digests = await parallel(SOURCES.map(s => () =>
  agent(`Fetch this page and report what it says, as a careful fact digest for a documentary's fact-check: ${s.url}
It should be: ${s.what}. ${NAME_RULE}
Report, in plain text: (1) whether the page loaded and its headline, outlet and date; (2) every stated fact with who it is attributed to
(an agency, a court filing, a named official, a family member, the outlet itself): dates, ages, places, distances, the charge's exact
wording, the court and the hearing date, how the girl made contact (which game, which other app, what kind of phone), who called whom,
what the video call involved, where and how she was recovered, where and how the man was arrested, his name and age and town as given;
(3) exact short quotations of official statements (under 25 words each); (4) anything the page says about the case's status. If the
page will not load or is not about this case, say exactly that and stop; do not fill in from memory or from other pages.`,
    { label: `source:${s.id}`, phase: 'Sources', agentType: 'web-fetch' })
    .then(text => ({ id: s.id, outlet: s.outlet, text: text || 'NO RESULT (the reader failed)' }))))
const digestBlock = digests.filter(Boolean).map(d => `### ${d.id} ${d.outlet}\n${d.text}`).join('\n\n')

// ---------- Research ----------
const FACT_SCHEMA = {
  type: 'object',
  properties: {
    sources_read: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, loaded: { type: 'boolean' }, note: { type: 'string' } }, required: ['id', 'loaded'] } },
    claims: { type: 'array', items: { type: 'object', properties: {
      claim: { type: 'string' }, lines: { type: 'array', items: { type: 'string' } },
      status: { type: 'string', enum: ['confirmed', 'partly', 'not_found', 'contradicted', 'changed_since_cutoff'] },
      evidence: { type: 'string' } }, required: ['claim', 'lines', 'status', 'evidence'] } },
    updates_after_cutoff: { type: 'array', items: { type: 'string' } },
    blocked: { type: 'array', items: { type: 'string' } },
    story_verified: { type: 'boolean' },
    verdict: { type: 'string' },
  },
  required: ['sources_read', 'claims', 'updates_after_cutoff', 'blocked', 'story_verified', 'verdict'],
}
const factPrompt = `You are the fact-checker for the documentary "521 Days Missing". ${NAME_RULE}
Read ${ROOT}/design/script/SCRIPT.md (the narration, with line ids) and ${ROOT}/design/DECISIONS.md. The script's own checklist and
source list are on pages 18-19 of ${ROOT}/out/src/script.txt (that file must not be copied anywhere; one of its links carries the
girl's name).
Seven readers have each fetched one of the script's sources. Their digests are below. Today is 3 December 2026; the script's research
stopped on 7 November 2026 and the script itself asks for the docket and coverage to be checked again before publication.

Your job:
1. For EVERY factual sentence of the narration (dates, ages, places, distances, who did what, what is alleged and by whom, the charge,
the court, the hearing dates, the phone, the game, the other app, the call, the recovery, the arrest, "no reported conviction"), decide
whether the digests support it, and give the line ids. Mark it confirmed (an official source or two independent outlets say it), partly
(supported in substance but a detail differs or only one secondary outlet says it), not_found, or contradicted, and quote the evidence
briefly with its source id. Check the arithmetic too (29 May 2025 to 1 November 2026 in days; ages).
2. Look for anything after 7 November 2026: an indictment, a plea, new or changed charges, a detention ruling, a trial date, a
correction. Use web search (load the WebSearch tool with ToolSearch if it is not already available) and any page-reading tool you have;
search by the man's name and the towns, not by the girl's name. If you cannot search or read (no tool, a refusal, a blocked host), say
exactly which step was blocked and why, and do not work around a refusal.
3. If a source did not load for its reader, try once more yourself if you have a way, then mark what remains unverified.
4. Say plainly whether the story as narrated is verified by official sources (story_verified), and list every line the author should
re-check or change, with the reason. Do not rewrite the narration.
Write the full record to ${ROOT}/design/FACTCHECK.md (a table: claim | lines | status | evidence and source; then updates since the
cutoff; then what was blocked). Cite sources by outlet, title and date; give links except for any link that carries the girl's name.
Return the structured result.

THE READERS' DIGESTS
${digestBlock}`

const ARCH_SCHEMA = {
  type: 'object',
  properties: {
    items: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' }, kind: { type: 'string' }, what: { type: 'string' }, source: { type: 'string' }, rights: { type: 'string' },
      use_in: { type: 'string' }, in_hand: { type: 'boolean' }, path: { type: 'string' } }, required: ['id', 'kind', 'what', 'source', 'rights', 'in_hand'] } },
    place_notes_file: { type: 'string' },
    map_data: { type: 'string' },
    blocked: { type: 'array', items: { type: 'string' } },
    for_the_author: { type: 'array', items: { type: 'string' } },
  },
  required: ['items', 'blocked', 'for_the_author'],
}
const archPrompt = `You are the archive researcher for the documentary "521 Days Missing". ${NAME_RULE}
Read ${BRIEF}, ${ROOT}/design/DECISIONS.md, ${ROOT}/design/script/SCRIPT.md and ${HANDBOOK}/research.md. The author's standing wish for
these documentaries is real material beside the 3D, as fern and LEMMiNO use it: real records, real places, real official statements.
The last film's catalogue is a model of the form: ${PRIZE}/archive/MEDIA_CATALOGUE.md (read its head only).

Find and catalogue, with exact links and rights, what this film can really use. In order of value:
1. Official records, which are public domain as US government works: the FBI Salt Lake City release of 1 November 2026, the Justice
Department release of 4 November 2026, the federal criminal complaint and affidavit (court and case number; try CourtListener / RECAP
and the US Attorney's page), any official video or audio statement. For each: is the text obtainable here, and where. Save the plain
text of the two releases (not PDFs) under ${ROOT}/archive/media/records/ if you can read them (that folder is not in git).
2. Map data in the public domain for a Utah-Idaho-Oregon route map: US state outlines and the towns ([home town] UT, Logan Canyon,
Perry UT, Salt Lake City, Boise ID, Ontario OR, Huntington OR), rivers and lakes ([home lake], Snake River), and the main road between
them. Natural Earth and US Census cartographic boundary files are public domain. The last film's tools/prep_land.py and tools/maps/
show how land shapes were prepared. If you can download small GeoJSON files (try raw.githubusercontent.com for Natural Earth's
ne_50m_admin_1_states_provinces, ne_10m_lakes, ne_10m_rivers_lake_centerlines, ne_10m_roads), save them under ${ROOT}/archive/media/maps/
and say so; give town coordinates and the road distance and route (which highways) with their source.
3. Real places, for the set builders and for possible stills: openly licensed photographs (Wikimedia Commons: CC BY, CC BY-SA, CC0 or
public domain only) of [home town] and [home lake], Logan Canyon and the Logan River, Huntington (Oregon), Ontario (Oregon), the federal
courthouse in Boise, and an FBI Salt Lake City building if one is openly licensed. Give the file page, author and licence. Then write
${ROOT}/design/PLACES.md: for each place, eight to twelve lines a set builder can use (terrain, vegetation, buildings, road, light,
colours, what makes it that place), from what the photographs and maps show, with the reference links.
4. News footage and photographs (copyright, short excerpts only, never the girl's face): list what exists (outlet, link, what it shows)
so the author can decide; do not download it.
Never download, describe or link an image of the girl, a missing-person poster or a family photograph of her. Do not search by her
name. If a fetch is refused or a host is blocked, list it under blocked with the exact reason and do not work around it. List under
for_the_author the things only the author can get (with exact links).
Write ${ROOT}/archive/CATALOGUE.md (this one is committed: no girl's name, no link that carries it) and return the structured result.`

// ---------- Treatments ----------
const KIT = `THE KIT YOU CAN SHOOT WITH
3D stages (Blender stills, 1280x720, moved in the edit by a slow push, drift or tilt of 2 to 6 percent; a few can be rendered as short
real camera moves later). The first eleven are defined in ${ROOT}/scenes/agent_loop/stages.json with their cameras and dials (read it):
house_exterior, basement_room, call_room, canyon_river, lake_town, gamer_room, game_table (wave 1, being built now), search_desk,
desert_road, girl_room, courtroom (wave 2). You may ask for extra cameras on any of them, and for at most two new stages.
The evidence table from the channel's last film is reusable as it stands: a dark table under a lamp on which a real page lies pinned
(${PRIZE}/design/boards/latest_evidence_table.jpg); documents are composited onto it with marks drawn under phrases as the narrator says them.
Graphics (drawn in code, full frame or composited onto a screen or page in a 3D frame): a video-call window (blurred shapes and a
waveform only, never a face or words spoken); date and place supers over establishing shots; a day counter; a Utah-Idaho-Oregon route
map with real state outlines, towns and the road; a phone status screen (no service, then Wi-Fi connected; no brand); an original
multiplayer lobby (a plain player list; never the real game's art); the chain (GIRL, OTHER PLAYER, PARENT, FBI) and later (CONNECTION,
DISCLOSURE, PARENT, FBI, RESCUE); wall-calendar pages from May 2025 to October 2026; a timeline (TIP, VIDEO CALL, POLICE RESPONSE,
SAFE RECOVERY); typeset real records (the FBI and Justice Department releases; the complaint if public) and dated legal steps
(NOV 2 COMPLAINT FILED, NOV 4 FIRST APPEARANCE); story typography in the film's type system (large quiet words over a frame).
Real photographs of the places may be available (openly licensed); never any image of the girl.
Colour: everything cold and desaturated; AMBER only on the signal (the phone's glow, the Wi-Fi mark, the connection line, the lit link).`

const TREAT_SCHEMA = {
  type: 'object',
  properties: {
    file: { type: 'string' }, idea: { type: 'string' }, shot_count: { type: 'number' },
    cold_open: { type: 'string' },
    hero_shots: { type: 'array', items: { type: 'string' } },
    extra_cameras: { type: 'array', items: { type: 'string' } },
    new_stages: { type: 'array', items: { type: 'string' } },
    gfx: { type: 'array', items: { type: 'string' } },
    risks: { type: 'array', items: { type: 'string' } },
  },
  required: ['file', 'idea', 'shot_count', 'cold_open', 'hero_shots', 'extra_cameras', 'new_stages', 'gfx', 'risks'],
}
const ANGLES = [
  { k: 'T1', name: 'The signal', brief: 'Light is the story. A phone\'s glow is thrown into a river and goes out; 521 days of dark; then one small amber light in a basement window reaches another screen, and the light is handed from person to person until a whole sky is lit. Build every chapter around where the light is, who holds it, and how far it has to travel. The picture should be able to tell the story with the sound off.' },
  { k: 'T2', name: 'The distance', brief: 'Distance and time are the story. Two places 400 miles apart that could not find each other; a day count that keeps climbing; roads, maps, empty rooms that wait. Build every chapter around geography and the calendar: where she was, where the search was, how far apart, and how the gap finally closed in one afternoon. Maps and the day counter are recurring characters.' },
  { k: 'T3', name: 'The chain', brief: 'People and hand-offs are the story. Nobody solved it alone: a girl, a stranger her own age, a parent, agents, officers. Build every chapter around who knows what at that moment and who they tell next; use records on the evidence table and the chain of pieces as the film\'s spine, so that the viewer can always say who holds the information now.' },
]
function treatPrompt(a) {
  return `You are one of three directors, each writing an independent visual treatment and full shot plan for the documentary "521 Days
Missing". You will not see the others. Your angle is "${a.name}": ${a.brief}
${NAME_RULE}
Read first: ${BRIEF} (rules and look), ${ROOT}/design/DECISIONS.md (settled choices: they bind you, including no on-screen labels or
source credits, straight cuts only, no black cards), ${ROOT}/design/script/SCRIPT.md (the narration with line ids and the script's own
directions), ${ROOT}/audio/vo/timing_scratch.json (each line's measured length in seconds in the working narration: 12 min 47 s of
voice; the film will run about 14 minutes with pauses and openings), ${ROOT}/scenes/agent_loop/stages.json, ${PRIZE}/design/REFERENCES.md
(what fern does: read it closely), and ${HANDBOOK}/claude-youtube.md section 3 (retention). Open two or three boards in
${PRIZE}/design/boards/ to see the house look (latest_void_stage.jpg, latest_evidence_table.jpg, place_supers.jpg, type_looks.jpg).

${KIT}

Write ${ROOT}/design/treatments/${a.k}.md (create the folder):
1. The idea in five lines; the motif system and where each motif returns; exactly how the amber rule is used.
2. The cold open, second by second for the first 60 seconds: what is on screen at 0, 3, 8, 15, 30, 45 and 60 s, and why a viewer stays.
3. For every chapter: its opening establishing shot and its super (place and date, over the shot, never on black), then a table with one
row per narration line: line id | seconds | the shots under it. Each shot: kind (3d, gfx, doc, map, photo, type), the stage and camera
(with dial) or the graphic, what we see in one line, how it moves, and any words on screen. Every line has at least one shot; nothing
holds longer than 8 seconds without a change (a new shot, a graphic arriving, a mark drawn, a light changing); the average shot is 4 to
6 seconds; cuts are straight or match cuts. Mark the hard lines (the abuse allegations, 03.03; the knife, 08.03) and say exactly what is
on screen there: it must be restrained and must not illustrate the harm.
4. The retention resets the script names (0:00 the call, about 4:00 the search continues, about 5:00 the Wi-Fi phone, about 6:00 the
game, about 9:00 the verification, about 11:00 the recovery): what changes in the picture at each.
5. The five hero shots worth extra render time, and why.
6. What you need that the kit lacks: extra cameras per stage (name them as stage.cam with one line each), at most two new stages, and
the graphics list with one line of specification each.
7. Risks: where your plan could look cheap, repeat itself, or break a rule, and your fallback.
Be concrete and filmable with this kit on four CPU cores: prefer strong still frames and graphics over anything that needs animation
of people. Return the structured summary (file path, idea, shot count, the cold open in three lines, hero shots, extras, risks).`
}

phase('Research')
const research = parallel([
  () => agent(factPrompt, { label: 'fact-check', phase: 'Research', schema: FACT_SCHEMA, agentType: 'general-purpose', effort: 'high', model: MODEL }),
  () => agent(archPrompt, { label: 'archive', phase: 'Research', schema: ARCH_SCHEMA, agentType: 'general-purpose', model: MODEL }),
])

phase('Treatments')
const treatments = (await parallel(ANGLES.map(a => () =>
  agent(treatPrompt(a), { label: `treatment:${a.k}`, phase: 'Treatments', schema: TREAT_SCHEMA, effort: 'high', model: MODEL })
    .then(r => r ? { ...r, k: a.k, angle: a.name } : null)))).filter(Boolean)
const [fact, archive] = await research
log(`fact-check: story_verified=${fact ? fact.story_verified : 'no result'}; ${fact ? fact.claims.filter(c => c.status !== 'confirmed').length : '?'} claims not fully confirmed; updates: ${fact ? fact.updates_after_cutoff.length : '?'}`)
if (treatments.length === 0) return { fact, archive, error: 'no treatment was written' }

// ---------- Judges ----------
const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    lens: { type: 'string' },
    scores: { type: 'array', items: { type: 'object', properties: { k: { type: 'string' }, score: { type: 'number' }, why: { type: 'string' } }, required: ['k', 'score', 'why'] } },
    winner: { type: 'string' },
    graft: { type: 'array', items: { type: 'object', properties: { from: { type: 'string' }, where: { type: 'string' }, idea: { type: 'string' } }, required: ['from', 'where', 'idea'] } },
    cut: { type: 'array', items: { type: 'object', properties: { from: { type: 'string' }, where: { type: 'string' }, problem: { type: 'string' } }, required: ['from', 'where', 'problem'] } },
    rule_breaches: { type: 'array', items: { type: 'string' } },
  },
  required: ['lens', 'scores', 'winner', 'graft', 'cut', 'rule_breaches'],
}
const files = treatments.map(t => `${t.k} "${t.angle}": ${t.file}`).join('\n')
const LENSES = [
  { id: 'retention', text: 'a YouTube retention editor who has cut long-form documentaries at the level of fern and LEMMiNO. Judge the first 15 and 60 seconds, whether something changes every 5 to 10 seconds, whether each chapter opens on a picture that restates the stakes, whether the middle (chapters 3 to 5) sags, whether the six retention resets land in the picture, whether the picture carries the story with the sound off, and whether the ending holds to the last second. Read ' + HANDBOOK + '/claude-youtube.md section 3 and ' + PRIZE + '/design/REFERENCES.md first.' },
  { id: 'safety_law', text: 'a survivor-safety editor and media lawyer. The girl is a minor; the accused is named, real and unconvicted. Judge every shot against the hard rules in ' + BRIEF + ' and ' + ROOT + '/design/DECISIONS.md: nothing that shows or suggests her face or identity, nothing that stages or eroticises or sensationalises harm, no invented evidence or messages, nothing that pictures the accused or implies guilt beyond the narration\'s "alleged", nothing that identifies the other child or the parent, no copied game art, no on-screen labels. Be exact about the hard lines (03.03, 08.03) and about every frame in which a figure of the girl appears. Also flag where a picture would mislead about a fact (for example a map route drawn where the route is not known).' },
  { id: 'cinema_feasibility', text: 'a director of photography and CG supervisor who must make this with still Blender frames on four CPU cores, graphics in code and one editor. Judge the beauty and variety of the frames, the motif system, whether the amber rule is used with discipline and builds to something, whether shots repeat too often, how many distinct 3D frames and graphics each plan needs (count them), whether any shot needs animation of people or anything the kit cannot do, and which plan gets the most picture for the least render time. Read ' + BRIEF + ' and ' + ROOT + '/scenes/agent_loop/stages.json first.' },
]
phase('Judges')
const judges = (await parallel(LENSES.map(l => () =>
  agent(`You are ${l.text}
${NAME_RULE}
Three directors wrote independent treatments and shot plans for the documentary "521 Days Missing" (script: ${ROOT}/design/script/SCRIPT.md).
Read all three in full:
${files}
Score each from 1 to 10 on your lens alone, strictly (7 is good professional work; do not round up), with the reason. Name the winner on
your lens. Then list the best ideas to graft into the winner from the other two (which treatment, which chapter or line ids, the idea),
the things to cut from any of them (where, the problem), and every breach of a hard rule you found (treatment, line id, what). Be
specific: line ids and shot descriptions, not generalities. Return the structured result; do not edit any file.`,
    { label: `judge:${l.id}`, phase: 'Judges', schema: JUDGE_SCHEMA, effort: 'high', model: MODEL })))).filter(Boolean)

const tally = {}
for (const j of judges) for (const s of j.scores) tally[s.k] = (tally[s.k] || 0) + s.score
const ranked = Object.entries(tally).sort((a, b) => b[1] - a[1])
log(`judges: ${ranked.map(([k, v]) => `${k} ${v}`).join(', ')}`)

// ---------- Synthesis ----------
const PLAN_SCHEMA = {
  type: 'object',
  properties: {
    plan_md: { type: 'string' }, plan_json: { type: 'string' }, base: { type: 'string' }, shot_count: { type: 'number' },
    distinct_3d_frames: { type: 'number' }, graphics_count: { type: 'number' },
    stage_requests: { type: 'array', items: { type: 'object', properties: { stage: { type: 'string' }, cam: { type: 'string' }, is_new_stage: { type: 'boolean' }, what: { type: 'string' } }, required: ['stage', 'cam', 'is_new_stage', 'what'] } },
    gfx: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, spec: { type: 'string' }, shots: { type: 'number' } }, required: ['name', 'spec'] } },
    open_questions: { type: 'array', items: { type: 'string' } },
  },
  required: ['plan_md', 'plan_json', 'base', 'shot_count', 'stage_requests', 'gfx', 'open_questions'],
}
phase('Shot plan')
const plan = await agent(`You are the supervising director of the documentary "521 Days Missing". Three directors wrote independent treatments and
three judges scored them. Write the one shot plan the builders and the editor will work from.
${NAME_RULE}
Read ${BRIEF}, ${ROOT}/design/DECISIONS.md, ${ROOT}/design/script/SCRIPT.md, ${ROOT}/audio/vo/timing_scratch.json,
${ROOT}/scenes/agent_loop/stages.json, and all three treatments in full:
${files}
The judges (totals: ${ranked.map(([k, v]) => `${k} ${v}`).join(', ')}):
${JSON.stringify(judges, null, 1)}
The fact-check's verdict, for anything a picture must not assert: ${fact ? fact.verdict : 'not available'}
Lines not fully confirmed: ${fact ? JSON.stringify(fact.claims.filter(c => c.status !== 'confirmed').map(c => ({ lines: c.lines, status: c.status, claim: c.claim }))) : 'not available'}

Take the treatment that scored highest overall as the base, graft the ideas the judges named where they improve it, cut what they
flagged, and remove every rule breach. Keep one motif system, used with discipline. Count render cost: aim for no more than about 75
distinct 3D frames (a frame reused with a different push counts once) and about 25 graphics, and say the counts.

Write two files:
1. ${ROOT}/design/SHOTPLAN.md: the idea and motifs in ten lines; the cold open second by second; then per chapter its opening shot and
super and a table (shot id | line id | seconds | kind | source | what we see | move | words on screen); then the hero shots; then what
is still open.
2. ${ROOT}/design/shotplan.json, exactly this shape, every shot in film order:
{"chapters":[{"chapter":"01","title":"...","super":{"text":"...","on_shot":"01-01"}}],
 "shots":[{"id":"01-01","line":"01.01","from":0.0,"to":1.0,"kind":"3d|gfx|doc|map|photo|type","stage":"call_room","cam":"wide","dial":{"TIME":"night"},
   "gfx":null,"over":"full|screen|page|frame","see":"one line","move":"push 4%|drift left 3%|tilt up 3%|static|match cut from <id>","words":null,"hero":false,"note":null}],
 "stage_requests":[{"stage":"...","cam":"...","is_new_stage":false,"what":"..."}],
 "gfx":[{"name":"call_ui","spec":"what it draws and how it changes over time","used_by":["01-02"]}],
 "sound":[{"at":"line id","note":"what the picture needs from sound"}]}
"from" and "to" are the fractions of the line's own length that the shot covers (several shots under one line split it; a shot may
also sit in the pause before a line, with "line" set to that line and from -0.2 to 0). Every narration line id from 01.01 to 12.07 must
be covered from 0 to 1 with no gap. Use only stage and camera names that exist in stages.json, or list the camera or stage you need
under stage_requests. Validate the JSON by loading it with Python and checking the coverage before you finish.
Return the structured summary (paths, the base treatment, counts, the stage requests, the graphics list with a specification each, and
open questions for the author).`, { label: 'shot-plan', phase: 'Shot plan', schema: PLAN_SCHEMA, effort: 'high', model: MODEL })

return { fact, archive, treatments: treatments.map(t => ({ k: t.k, angle: t.angle, file: t.file, idea: t.idea, shot_count: t.shot_count })), judges, ranked, plan }
