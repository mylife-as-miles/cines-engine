export const meta = {
  name: '521-factcheck-v2',
  description: 'Read the script\'s sources and the later coverage through the page reader, redo the fact-check, prepare the public records for the graphics, and verify it',
  phases: [
    { title: 'Read', detail: 'one reader per source, through r.jina.ai' },
    { title: 'Check', detail: 'fact-check every narrated claim; docket and later coverage' },
    { title: 'Verify', detail: 'an independent check of the record and of the privacy rules' },
  ],
}

const MODEL = 'opus'
const ROOT = '/home/user/cines-engine/claude-youtube/521-days-missing'
const RAW = `${ROOT}/archive/media/records/raw`
const NAME_RULE = `The girl in this story is a minor and a survivor. Never write her name, in any form (first name, surname, initials), in anything you return or in any file outside ${RAW}: call her "the girl". Pages you read may name her; that is expected, and the raw page text stays only in ${RAW} (git-ignored, never committed). Do not describe or save any photograph of her. Do not name the other child or the parent.`
const READER = `Read pages through the page reader the author approved: curl -s -m 120 -H "X-Timeout: 90" -H "X-Return-Format: text" "https://r.jina.ai/<full page URL>" -o <file>. It returns the page as plain text. A JSON error body (for example a 422 timeout) means the page did not load: try once more with -H "X-Timeout: 120"; if it still fails, say so. Do not fetch the pages any other way and do not work around a refusal.`
const SOURCES = args.sources

const DIGEST = { type: 'object', properties: {
  id: { type: 'string' }, loaded: { type: 'boolean' }, raw_file: { type: 'string' }, headline: { type: 'string' }, outlet: { type: 'string' }, date: { type: 'string' },
  facts: { type: 'array', items: { type: 'object', properties: { fact: { type: 'string' }, attributed_to: { type: 'string' }, quote: { type: 'string' } }, required: ['fact', 'attributed_to'] } },
  status_of_case: { type: 'string' }, note: { type: 'string' } }, required: ['id', 'loaded', 'facts'] }

phase('Read')
const digests = (await parallel(SOURCES.map(s => () => agent(`You read one source for the fact-check of the documentary "521 Days Missing". ${NAME_RULE}
${READER}
Source ${s.id}: ${s.what}
URL: ${s.url}
Create ${RAW} if needed and save the page text as ${RAW}/${s.id}.txt. If the page loaded, report: the headline, outlet and date; every stated fact about the case with who it is attributed to (an agency, a court filing, an affidavit, a named official, a family member, the outlet): dates, ages, places, distances, the charge's exact wording, the court and hearing dates, how the girl made contact (which game, which other app, what kind of phone), who called whom, what the video call involved, where and how she was recovered, where and how the man was arrested (and whether he was with her), whether she was taken into protective custody or given medical care, whether the page says "that afternoon" or gives a time, his name, age and town as given; short exact quotations (under 25 words) of official statements, with the girl's name replaced by [the girl] if it occurs; and what the page says about the case's status. If the page did not load or is not about this case, say exactly that. Do not fill in from memory or from other pages.`,
  { label: `read:${s.id}`, phase: 'Read', schema: DIGEST, model: MODEL })))).filter(Boolean)
const loaded = digests.filter(d => d.loaded).map(d => d.id)
log(`sources loaded: ${loaded.join(', ') || 'none'} of ${SOURCES.length}`)

const FACT_SCHEMA = {
  type: 'object',
  properties: {
    story_verified: { type: 'boolean' },
    official_records_read: { type: 'array', items: { type: 'string' } },
    claims: { type: 'array', items: { type: 'object', properties: {
      claim: { type: 'string' }, lines: { type: 'array', items: { type: 'string' } },
      status: { type: 'string', enum: ['confirmed', 'partly', 'not_found', 'contradicted', 'changed_since_cutoff'] },
      evidence: { type: 'string' }, suggested_wording: { type: 'string' } }, required: ['claim', 'lines', 'status', 'evidence'] } },
    updates_after_cutoff: { type: 'array', items: { type: 'string' } },
    records_written: { type: 'array', items: { type: 'string' } },
    blocked: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['story_verified', 'official_records_read', 'claims', 'updates_after_cutoff', 'records_written', 'blocked', 'verdict'],
}
phase('Check')
const fact = await agent(`You are the fact-checker for the documentary "521 Days Missing". ${NAME_RULE}
${READER}
Read ${ROOT}/design/script/SCRIPT.md (the narration, with line ids), ${ROOT}/design/DECISIONS.md and the earlier fact-check
${ROOT}/design/FACTCHECK.md, which had to rely on search summaries because no page could be read; its findings are leads to confirm or
correct, not evidence. Now pages can be read. The readers' digests of the script's sources are below; their raw page texts are in
${RAW}/ (read them yourself where a detail matters). Today is 4 December 2026; the script's research stopped on 7 November 2026.

1. Find and read the later coverage and the court record through the page reader: use web search (load WebSearch with ToolSearch if it
is not loaded) by the man's name and the towns, never the girl's name, to find the pages, then read them through r.jina.ai and save each
to ${RAW}/F<n>.txt. At least: the District of Utah and District of Idaho court steps (indictment, detention hearing, transfer) from
KUTV, KSL, FOX 13 Utah, Idaho News, the East Oregonian or the Baker City Herald; the other player's family's account (Gray TV / KOAA,
November 2026); any official US Attorney's release after 4 November; the docket on CourtListener (search https://www.courtlistener.com/?q=Harmel
through the reader; a docket page, if found, gives the case number and filings). Prefer official texts over news.
2. For EVERY factual sentence of the narration, decide confirmed (an official text read, or two independent outlets read), partly,
not_found, contradicted, or changed_since_cutoff, with the evidence (source id or outlet, title, date, a short quote). Settle the earlier
open points: 02.01 [home town] or Perry; 02.02 the mother's interviews; 03.02 "not allowed to leave"; 05.01-05.05 the Wi-Fi-only phone;
04.02/06.06 her belief that police had stopped looking; 06.05 pointing the player to information; 07.07 the tip's date; 08.03 the knife
"near the bed"; 08.09 "that afternoon"; 09.02 protective custody and medical attention; 09.03 "arrested separately" and the distance;
10.03 the online-spaces warning (FBI or Justice Department wording); 10.04-10.05 the case's status now; 12.07 "day 521".
Where a line is wrong or out of date, give a suggested_wording that keeps the author's voice and length (the author decides; you do not
change the script).
3. Write the public records the film will show as typeset pages: for each official text you read in full (the FBI Salt Lake City
release of 1 November 2026; the US Attorney's or Justice Department's release of 4 November 2026; any later official release), write
${ROOT}/design/records/<short_id>.md with the title, issuing office, date and the full text verbatim EXCEPT that any name, initials or
identifying detail of the girl, the other child or the parent is removed (write [the girl] or leave it out), with a line at the top saying
what was removed. These are US government works in the public domain.
4. Rewrite ${ROOT}/design/FACTCHECK.md in full: what was read (each source, loaded or not), the arithmetic, the claims table (claim |
lines | status | evidence | suggested wording), updates since the cutoff, what remains blocked, and a short list for the author of every
line that needs their decision. Cite by outlet, title and date; give links except any link that carries the girl's name.
Return the structured result.

THE READERS' DIGESTS
${JSON.stringify(digests, null, 1)}`, { label: 'fact-check', phase: 'Check', schema: FACT_SCHEMA, model: MODEL, effort: 'high' })

phase('Verify')
const VER = { type: 'object', properties: {
  name_leaks: { type: 'array', items: { type: 'string' } }, wrong_statuses: { type: 'array', items: { type: 'string' } },
  record_errors: { type: 'array', items: { type: 'string' } }, fixed: { type: 'array', items: { type: 'string' } }, verdict: { type: 'string' } },
  required: ['name_leaks', 'wrong_statuses', 'record_errors', 'fixed', 'verdict'] }
const ver = await agent(`You independently verify a fact-check for the documentary "521 Days Missing". You did not write it. ${NAME_RULE}
Read ${ROOT}/design/FACTCHECK.md and every file in ${ROOT}/design/records/. The raw page texts it relied on are in ${RAW}/.
1. Privacy: search every file outside ${RAW} under ${ROOT}/design and ${ROOT}/archive (but not ${ROOT}/archive/media) for the girl's
name, which you can learn from the raw texts: any first name, surname or initials of the girl, the other child or the parent. Remove
any you find (replace with "the girl" or delete the detail) and list each fix. Never write the name in your answer: describe a leak as
"<file>: line N carried the girl's first name".
2. Statuses: for at least twelve claims, including every one marked confirmed on a single source and every changed_since_cutoff, open the
raw text it cites and check that the source says it. List any claim whose status is too strong or too weak, and correct FACTCHECK.md.
3. Records: compare each design/records file with its raw page: the text must be verbatim apart from the stated removals. Fix errors.
Return the structured result.
The fact-checker reported: ${fact ? JSON.stringify({ verdict: fact.verdict, records: fact.records_written, official: fact.official_records_read }) : 'no result'}`,
  { label: 'verify', phase: 'Verify', schema: VER, model: MODEL, effort: 'high' })
return { loaded, fact, verify: ver }
