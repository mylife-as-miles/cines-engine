export const meta = {
  name: 'story-architecture-v3',
  description: 'Three story architectures for the Dawn Hunt film, judged on retention, integrity and buildability, synthesized into SCRIPT_V3 and fact-checked',
  phases: [
    { title: 'Design', detail: 'three architects, three angles' },
    { title: 'Judge', detail: 'retention, integrity, producer lenses score all three' },
    { title: 'Write', detail: 'the winner plus grafts, as a full script' },
    { title: 'Fact-check', detail: 'every sentence against the sources' },
  ],
}

const P = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
const SOURCES = `Read these before anything else (all local files):
- ${P}/design/script/SCRIPT_V2.md: the current script (about 12:55, ten chapters, present-tense cold open on the excess-baggage fee, the YES / WHEN? motif, the closing reveal that the unanswered question was Dawn's own).
- ${P}/archive/text/production_script_pdf.txt: the original production script with its fact base, its editorial-review record and the source ledger S1-S9. Every fact, number, date and attribution must come from these sources.
- ${P}/archive/text/S1_tim_hunt_2024.txt: Tim Hunt's 2024 written statement (S1).
- ${P}/archive/text/S2_tim_hunt_written_testimony_2026.txt: Tim Hunt's 2026 testimony (S2), which he gave in person in September 2026.
- ${P}/archive/text/S5_cecc_hearing_2024_transcript.txt: the official transcript of the 18 Sep 2024 CECC hearing, where Tim Hunt spoke in person (his statement starts near line 631; his answers near line 1053). These are his real spoken words, so the film can play them in his own voice from the hearing video.
- ${P}/design/DECISIONS.md: the film's settled rules. The last two rows are new: real archival media is wanted.
- ${P}/design/REFERENCES.md: what the reference films (fern, LEMMiNO) do.
- ${P}/design/COVERAGE.md and ${P}/design/edit/EDL.md: the 3D sets and cameras already built and the current cut (what can be shown without new work).`

const RULES = `Hard rules:
- Every fact, date, number and attribution comes from S1-S9 or the hearing transcript. Family claims are attributed ("according to her brother", "Tim testified"). Disputed facts stay disputed: the Australia/Qingdao itinerary, and 2 kg versus about 4.5 lb.
- The sexual-assault allegation is never staged or dwelt on. If it is mentioned at all, it is attributed to Tim's testimony.
- No fabricated or imitated voice of a real person; no invented photo of a real person. Real recordings and published photos are wanted.
- No on-screen labels or source credits; story typography is fine.
- No triumphant ending: Dawn is still in prison as of November 2026.
- Scene changes are straight or match cuts, never dissolves or black cards.
- Red marks only the seam.
- The narrator carries the film, and Tim's real voice is used where it is strongest.`

const ARCH = {
  type: 'object',
  properties: {
    title: { type: 'string' }, logline: { type: 'string' },
    device: { type: 'string', description: 'the one storytelling device that makes this film unlike any other, and why it holds attention' },
    first_60s: { type: 'string', description: 'the first 60 seconds verbatim: narration, picture, sound and any real archival audio (exact quote and source), second by second' },
    retention_map: { type: 'string', description: 'minute by minute: the open loops opened and closed, the re-hooks, the pattern interrupts, where the viewer could leave and what stops them' },
    chapters: { type: 'string', description: 'each chapter: title, length, what happens, its last line (the cliffhanger into the next)' },
    archival: { type: 'string', description: 'where real media goes: Tim\'s real voice (exact quotes from S5 or S2 with line refs), photos, articles, documents, and why each placement' },
    ending: { type: 'string' },
    new_visuals: { type: 'string', description: 'what would need building beyond the existing sets and graphics' },
    fact_risks: { type: 'string' },
  },
  required: ['title', 'logline', 'device', 'first_60s', 'retention_map', 'chapters', 'archival', 'ending', 'new_visuals', 'fact_risks'],
}

const ANGLES = [
  { key: 'mystery', brief: 'THE MYSTERY ENGINE. Build it as a true-crime thriller. Who gave her the bags? Where was she really flying, Australia or Qingdao? What did she know, and when? Open loops the viewer cannot leave, misdirection that is honest, and a reveal at each chapter end. The investigation is the spine.' },
  { key: 'wait', brief: 'THE EMOTIONAL ENGINE. Build it around time and the family. Tim and Gene waiting, Gene dying without seeing her come home, the July 2026 visit where Tim did not recognize his sister. Time itself is the antagonist. Tim\'s real voice carries the heart. The viewer stays because they care, and because a clock is running.' },
  { key: 'device', brief: 'THE FORMAL DEVICE. Find ONE structural device no other true-crime YouTube documentary uses, that comes from this story\'s own material. For example: the whole film told through the luggage, or through the one word "yes", or through the excess-baggage fee receipt, or as a count of days, or in reverse from the 2026 hearing, or something better. The device must make the story more gripping, not just clever, and it must be buildable.' },
]

phase('Design')
const archs = await parallel(ANGLES.map(a => () => agent(
  `You are a story architect for a YouTube investigative documentary, "The Prize That Became a Prison" (Dawn Michelle Hunt). It aims to out-hook and out-retain fern and LEMMiNO. ${SOURCES}

${RULES}

Your angle: ${a.brief}

Design the complete story architecture for a film of 12-14 minutes. Aim it at a viewer who is one thumb-flick from leaving: the first 30 seconds must make leaving impossible, and every 45-90 seconds must renew the reason to stay. Use real archival media (Tim's real words from the hearing transcript and S2, published photos, articles) where it is stronger than a reconstruction. Write the first 60 seconds in full. Be specific and concrete; no generic retention advice. Do not edit any files.`,
  { label: `architect:${a.key}`, phase: 'Design', schema: ARCH })))

const valid = archs.map((x, i) => x ? { ...x, key: ANGLES[i].key } : null).filter(Boolean)
log(`${valid.length} architectures`)

const JUDGE = {
  type: 'object',
  properties: {
    scores: { type: 'array', items: { type: 'object', properties: {
      key: { type: 'string' }, hook: { type: 'number' }, retention: { type: 'number' }, uniqueness: { type: 'number' },
      integrity: { type: 'number' }, buildability: { type: 'number' }, overall: { type: 'number' }, why: { type: 'string' } },
      required: ['key', 'hook', 'retention', 'uniqueness', 'integrity', 'buildability', 'overall', 'why'] } },
    winner: { type: 'string' },
    grafts: { type: 'string', description: 'the specific best elements from the other architectures to graft into the winner' },
    fatal_flaws: { type: 'string' },
  },
  required: ['scores', 'winner', 'grafts', 'fatal_flaws'],
}
const LENSES = [
  'a YouTube retention analyst who has studied the audience graphs of top documentary channels: judge the first 30 s, the curiosity gaps, the payoff timing and where viewers would drop',
  'a documentary editor responsible for accuracy, fairness and ethics: judge whether every fact is sourced, whether disputed facts stay disputed, whether Dawn and her family are treated fairly, and whether anything is sensationalized',
  'a producer who must deliver it with the existing 3D sets, motion graphics and real archival media: judge buildability, cost in new work, and whether it truly looks and feels unlike fern and LEMMiNO',
]
phase('Judge')
const doc = valid.map(v => `=== ARCHITECTURE "${v.key}" ===\n${JSON.stringify(v, null, 1)}`).join('\n\n')
const judges = await parallel(LENSES.map((l, i) => () => agent(
  `You are ${l}. Three story architectures for the documentary "The Prize That Became a Prison" follow. ${SOURCES}

${RULES}

Score each architecture from 1 to 10 on hook, retention, uniqueness, integrity, buildability and overall, with a short reason. Pick a winner. Name the exact elements from the others that should be grafted into it. Name any fatal flaw. Check the facts they use against the source files. Do not edit any files.

${doc}`,
  { label: `judge:${i + 1}`, phase: 'Judge', schema: JUDGE })))
const J = judges.filter(Boolean)
const tally = {}
for (const j of J) for (const s of j.scores) tally[s.key] = (tally[s.key] || 0) + s.overall
const winner = Object.entries(tally).sort((a, b) => b[1] - a[1])[0][0]
log(`winner by summed overall: ${winner} ${JSON.stringify(tally)}`)

phase('Write')
const written = await agent(
  `You are the head writer of the documentary "The Prize That Became a Prison". ${SOURCES}

${RULES}

The winning story architecture is "${winner}". Below are all three architectures and the three judges' verdicts, including the grafts they recommend. Write the full script as ${P}/design/script/SCRIPT_V3.md, in the same table layout as SCRIPT_V2.md: per row, the narration verbatim; the picture (existing set and camera names where they exist, or NEW: what to build); the real archival media (an exact quote with its source and line, which photo, which article); and the sound.

Requirements:
- Length 12-14 minutes at the voice's measured pace (about 155 wpm, 125-135 in the slowest chapters). State each chapter's estimated length.
- The first 30 seconds are written so a viewer cannot leave. Re-hooks come every 45-90 s; every chapter ends on a line that pulls into the next.
- The YES / WHEN? motif and the seam stay if the winner allows them.
- Keep what works in SCRIPT_V2.
- At the top, add a one-page "Why this keeps viewers" section: the device, the open loops and where each closes, and the retention map.
- At the bottom, add a list of every factual claim with its source (S1-S9 or the S5 transcript line) and a list of the new visuals and archival items needed, in order of priority.

Write the file, then return a short summary: the device, the first 30 s, the chapter list with lengths, and what changed from V2.

${doc}

=== JUDGES ===
${JSON.stringify(J, null, 1)}`,
  { label: 'writer', phase: 'Write' })

phase('Fact-check')
const FC = {
  type: 'object',
  properties: {
    issues: { type: 'array', items: { type: 'object', properties: {
      row: { type: 'string' }, claim: { type: 'string' }, problem: { type: 'string' }, severity: { type: 'string' }, fix: { type: 'string' } },
      required: ['row', 'claim', 'problem', 'severity', 'fix'] } },
    verdict: { type: 'string' },
  },
  required: ['issues', 'verdict'],
}
const fc = await agent(
  `You are an adversarial fact checker for a documentary. Read ${P}/design/script/SCRIPT_V3.md, then check EVERY factual sentence in its narration, on-screen text and archival quotes against the sources. ${SOURCES}

Flag anything unsourced, overstated, misattributed, quoted inexactly (archival quotes must be word for word), stated as fact when it is a family claim, or that makes a disputed fact certain. Also flag anything unfair to Dawn or her family, and any sensationalism. Severity is one of: must-fix, should-fix, nit. Do not edit any files. Default to flagging when unsure.`,
  { label: 'fact-check', phase: 'Fact-check', schema: FC })

return { tally, winner, judges: J.map(j => ({ winner: j.winner, fatal: j.fatal_flaws, grafts: j.grafts })), architectures: valid.map(v => ({ key: v.key, title: v.title, logline: v.logline, device: v.device })), written, factcheck: fc }
