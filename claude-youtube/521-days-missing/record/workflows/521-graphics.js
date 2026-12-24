export const meta = {
  name: '521-graphics',
  description: 'Build the film\'s graphics pages (type, map, screens, time and chain) in four groups, each with an independent critique and one fix round',
  phases: [
    { title: 'Build', detail: 'one builder per group of graphics' },
    { title: 'Critique', detail: 'a fresh critic per group, stills only' },
    { title: 'Fix', detail: 'the builder applies the critique' },
  ],
}

const MODEL = 'opus'
const ROOT = '/home/user/cines-engine/claude-youtube/521-days-missing'
const PRIZE = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
const GROUPS = [
  { k: 'type', names: 'supers, story_type, counter, legal_steps',
    note: 'These extend tools/type.html (the ported type system) rather than new pages, unless a separate page is clearly better: supers are this film\'s chapter, place and date supers in Archivo (look "sys"; the cinema serif "B" is the look the author rejected on the last film); story_type is the title lockup 521 DAYS MISSING, the date NOVEMBER 7, 2026 and FOUND SAFE; counter is the day counter with its beats (521; the roll that empties; 7, 30, 365; the stop where MISSING lifts away), with 29 May 2025 as day 0; legal_steps is NOV 2 - COMPLAINT FILED and NOV 4 - FIRST APPEARANCE rising over a plate\'s dark edge. Study the last film\'s boards for the house type: ' + PRIZE + '/design/boards/type_looks.jpg and place_supers.jpg.' },
  { k: 'map', names: 'map, map_continent, search_pins',
    note: 'The map is the film\'s spine (the treatment "The distance"). Real geography only: public-domain Natural Earth data is in ' + ROOT + '/archive/media/maps/ (git-ignored): prepare simplified, cropped JSON for the pages into ' + ROOT + '/gfx/data/ (committed: small, public domain, with a README naming the source and licence) with a script in tools/ so it can be rebuilt. One fixed projection of Utah, Idaho and Oregon in cold lines; the map shows only what the narration says ([home town], [home lake], Logan Canyon, Huntington, Ontario, Boise if needed), no road route drawn as fact, no mileage, no pickup town (the shot plan cut those); the amber line is the signal, not a route. search_pins draws cold pins and thread on the search_desk map board (a texture for a screen/page composite), all in Utah, spreading at 04.01 but never to Oregon. map_continent: North America at night with points arriving from everywhere (04.01) and later the wider online world with one amber path (11.05). Study the last film\'s route map: ' + PRIZE + '/gfx/route.html and its boards.' },
  { k: 'screens', names: 'phone_status, call_window, lobby, platform_panel, speaker_light',
    note: 'Screens composited into 3D frames (basement_room.phone, call_room.screen, gamer_room.screen): no brand, no real interface, no words beyond the plan\'s (NO SERVICE, Wi-Fi CONNECTED). call_window: two tiles of undifferentiated blurred shapes, nothing that stands for the girl or reads as a face; an amber waveform driven by smooth noise, never by a voice; a waiting state. lobby: ten grey rows, each a dot and a blank bar, no names, no game palette or shapes (never anything resembling the real game: no crewmates, no visor shapes, no lobby layout copied); only her dot amber; the states the plan lists (two rows joined, rows folding into one, every row cold). platform_panel: a blank panel with one amber dot for "another platform", no messages. speaker_light: a small recolour layer (cold to amber) for the call_room speaker frame. Study the last film\'s screen page for the method: ' + PRIZE + '/gfx/screen.html.' },
  { k: 'time', names: 'calendar, day_grid, timeline, chain_words, table_thread, split_frame',
    note: 'calendar: plain paper wall-calendar pages May 2025 to November 2026, past days crossed in pencil (a texture for search_desk.calendar and full frame), with the states the plan lists; real weekdays (1 November 2026 is a Sunday). day_grid: 521 small cold squares grouped by month, the pull-back, the last square filling. timeline: TIP, VIDEO CALL, POLICE RESPONSE, SAFE RECOVERY, each node lighting amber in 10 frames, never on the knife line. chain_words: GIRL, OTHER PLAYER, PARENT, FBI under the chain pieces of game_table.chain and the pools of relay_void.line (their word positions are written by those stages as out/stages/game_table/*.json and out/stages/relay_void/word_positions.json when they finish; until then use the positions in the shot plan), lighting with their piece, PARENT dimming at 11.04; the composite of the chain\'s LIT states from the per-piece mattes. table_thread: a thin amber thread drawn between the two pawns of game_table.two over 20 frames. split_frame: two plates side by side with a thin cold gap that parts from the centre.' },
]

const COMMON = `Read first: ${ROOT}/scenes/AGENT_BRIEF.md (the film's hard rules: never the girl's name or face, the other child never shown,
the accused never pictured, no real brands or game art, no on-screen labels or source credits, amber only on the signal, straight cuts),
${ROOT}/design/DECISIONS.md, ${ROOT}/design/SHOTPLAN.md (its graphics section and every shot that uses your graphics) and
${ROOT}/design/shotplan.json (its "gfx" list gives each graphic's specification and the shots that use it), and ${ROOT}/tools/README.md
("Adding a graphic page": the window.draw(mode, t) contract, PLAN, READY, page_render.js for stills; type.html's modes). Fonts are in
${ROOT}/gfx/fonts. Other agents are rendering Blender stages on this 4-core machine through a lock: keep your own CPU light (stills and
short tests, one Chromium at a time, no full-length sequences) and disk small (about 2.3 GB free for everyone; keep test stills under
${ROOT}/out/gfx/<your group>/ and delete what you no longer need). Write only your own pages (gfx/<name>.html), gfx/data/, and for the type
group tools/type.html; do not edit assemble.py, make_cut.py or anything another group owns. Do not commit or push. No paid generation.`

const REP = { type: 'object', properties: {
  pages: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, file: { type: 'string' }, modes: { type: 'string' }, plan_fields: { type: 'string' }, stills: { type: 'array', items: { type: 'string' } } }, required: ['name', 'file', 'modes', 'stills'] } },
  notes: { type: 'string' }, not_done: { type: 'array', items: { type: 'string' } } }, required: ['pages', 'notes', 'not_done'] }
const CRIT = { type: 'object', properties: {
  score: { type: 'number' }, rule_breaches: { type: 'array', items: { type: 'string' } }, pass: { type: 'boolean' }, verdict: { type: 'string' },
  fixes: { type: 'array', items: { type: 'object', properties: { priority: { type: 'number' }, page: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } }, required: ['priority', 'page', 'problem', 'fix'] } } },
  required: ['score', 'rule_breaches', 'pass', 'verdict', 'fixes'] }

async function group(g) {
  const build = `You are the motion-graphics designer for the "${g.k}" graphics of the documentary "521 Days Missing": ${g.names}.
${COMMON}
${g.note}
The standard is fern's and LEMMiNO's documentary graphics: quiet, exact, typographically clean, cold and restrained, with amber used only
for the signal and with discipline. Every page draws from t alone (deterministic), works at 1920x1080, holds up on a phone (text at least
32 px tall at 1080p, nothing in the bottom-right timestamp corner where the plan puts a full-frame graphic), and moves with eased, slow
motion. Build each graphic with every mode and state the plan uses, render stills of each state at the key times (and over a stand-in
plate where it is a layer: a frame in ${ROOT}/out/stages/*/final_*.png if one exists, else a dark ground), look at every still with the
Read tool at full size and fix what you see. Save a contact sheet of your stills as ${ROOT}/out/gfx/${g.k}/sheet.jpg. Return the report:
each page with its file, modes, the plan fields it reads, and the still paths.`
  const rep = await agent(build, { label: `build:${g.k}`, phase: 'Build', schema: REP, model: MODEL })
  if (!rep) return { group: g.k, error: 'builder failed' }
  const stills = rep.pages.flatMap(p => p.stills.map(s => `${p.name}: ${s}`)).join('\n')
  const crit = await agent(`You are an independent, demanding critic of documentary motion graphics. You did not make these.
Read ${ROOT}/scenes/AGENT_BRIEF.md (the hard rules), ${ROOT}/design/DECISIONS.md and the graphics section of ${ROOT}/design/SHOTPLAN.md.
The bar: fern's and LEMMiNO's graphics (quiet, exact, clean type, restrained colour). Look at the last film's approved type for the
house standard: ${PRIZE}/design/boards/type_looks.jpg and place_supers.jpg.
Graphics "${g.k}" (${g.names}). Open every still with the Read tool at full size (crop and enlarge small text with ffmpeg into
${ROOT}/out/gfx/${g.k}/crit/), and the contact sheet ${ROOT}/out/gfx/${g.k}/sheet.jpg:
${stills}
List every hard-rule breach (a name, a face or anything standing for the girl in the call, the accused pictured, game art or anything
resembling the real game, a real brand, an on-screen label or source credit, amber off the signal, a route or mileage drawn as fact,
text a phone cannot read, text in the bottom-right corner of a full-frame graphic). Score the group 1-10 against the bar; pass only at 7.5
or above with no breach. List at most eight fixes, highest priority first, each tied to a page, concrete enough to act on (what, where,
roughly what values). Save the critique as JSON to ${ROOT}/out/gfx/${g.k}/critique.json and return it. Do not edit any page.`,
    { label: `critique:${g.k}`, phase: 'Critique', schema: CRIT, model: MODEL, effort: 'high' })
  if (!crit) return { group: g.k, report: rep, error: 'critic failed' }
  log(`${g.k}: score ${crit.score}, breaches ${crit.rule_breaches.length}${crit.pass ? ' — passed' : ''}`)
  if (crit.pass) return { group: g.k, report: rep, critique: crit }
  const fixes = crit.fixes.map(f => `[P${f.priority}] ${f.page}: ${f.problem} -> ${f.fix}`).join('\n')
  const fixed = await agent(`You are the motion-graphics designer for the "${g.k}" graphics of "521 Days Missing" (${g.names}), fix round.
${COMMON}
An independent critic scored your pages ${crit.score}/10 and said: ${crit.verdict}
Rule breaches (fix these first, without exception): ${crit.rule_breaches.join(' | ') || 'none'}
Fixes, highest priority first:
${fixes}
Apply them, re-render the stills, look at each, rebuild ${ROOT}/out/gfx/${g.k}/sheet.jpg, and return the report.`,
    { label: `fix:${g.k}`, phase: 'Fix', schema: REP, model: MODEL })
  return { group: g.k, report: fixed || rep, critique: crit, fixed: !!fixed }
}

const results = await pipeline(GROUPS, g => group(g))
return results
