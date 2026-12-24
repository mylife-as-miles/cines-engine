export const meta = {
  name: '521-pipeline',
  description: 'Port the edit pipeline, the mixer and the narration checks from the last film to 521 Days Missing, each proved on a short test',
  phases: [
    { title: 'Port', detail: 'assembler and type system; mixer, sound plan and working bed; narration check' },
    { title: 'Verify', detail: 'a fresh agent runs each tool from its README and reports what breaks' },
  ],
}

const ROOT = '/home/user/cines-engine/claude-youtube/521-days-missing'
const BRIEF = `${ROOT}/scenes/AGENT_BRIEF.md`
const PRIZE = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
const HANDBOOK = '/home/user/cines-engine/.claude/skills/cines-engine/references'
const MODEL = 'opus'   // the author: sub-agents run on [model]
const S = '$WORK'
const COMMON = `Read first: ${BRIEF} (the film and its hard rules; you are not a stage agent, but the rules bind you: never the girl's name
or face anywhere, no on-screen labels or source credits, straight cuts only, no black cards, no paid generation, no downloads beyond
what your task names) and ${ROOT}/design/DECISIONS.md. Other agents are working in this folder at the same time: three or four are
building Blender stages (scenes/stages, out/stages; Blender renders hold the CPU through a lock, so keep your own CPU use modest: at
most 2 threads or 2 parallel jobs, and no long renders), and a design team is writing design/SHOTPLAN.md and design/shotplan.json
(they may not exist yet). Write only the files your task names. Do not commit or push. Disk is tight (about 4 GB free): keep outputs
small, delete scratch files, and put test outputs under ${ROOT}/out/.`

const REPORT = { type: 'object', properties: {
  files: { type: 'array', items: { type: 'string' } }, how_to_run: { type: 'string' }, proved_by: { type: 'string' },
  not_done: { type: 'array', items: { type: 'string' } }, problems: { type: 'array', items: { type: 'string' } } },
  required: ['files', 'how_to_run', 'proved_by', 'not_done', 'problems'] }

const P_ASSEMBLE = `You are the edit-pipeline engineer for the documentary "521 Days Missing". ${COMMON}

The channel's last film has a working edit pipeline that this film should reuse, ported as a clean, smaller tool with that film's
special cases removed. Study it: ${PRIZE}/tools/assemble.py (read all of it: the docstring, time, render_shot and its helpers, card
layers, overlay_chain, join, sheets), ${PRIZE}/tools/v3_7/make_cut_v3_7.py and ${PRIZE}/design/edit/EDL_v3_7.md (what a finished cut
looks like), ${PRIZE}/gfx/README.md, ${PRIZE}/gfx/type.html with gfx/type_render.js (story typography: supers and words over a frame;
"look B" is the approved one; see ${PRIZE}/design/boards/type_looks.jpg and place_supers.jpg), ${PRIZE}/gfx/doc_composite.py (corner-pin
compositing of a page or a screen onto a 3D frame, with marks drawn under phrases), ${PRIZE}/gfx/screen.html (screen contents drawn as
a canvas page) and ${HANDBOOK}/environment.md (encoding, frame-exact work). The canvas renderer is
/home/user/cines-engine/.claude/skills/cines-engine/scripts/canvas_render.js; the last film's graphics Python is ${S}/gfxenv/bin/python
(use it if it has what you need; otherwise say what is missing).

Build, in ${ROOT}:
1. tools/assemble.py with the same commands (time, render, join, sheets, review, all) and the same anchor language on the voice clock
("03.02", "03.02@0.45", "03.02$", plus or minus seconds), reading design/edit/cut.json and the measured narration in
audio/vo/scratch/lines.json (line ids are chapter.index, for example 03.02; a cut may add holds: silences of so many seconds between
lines). Shot kinds this film needs:
   - plate: a Blender frame (frames/raw/<stage>/<cam>.png, falling back to out/stages/<stage>/final_<cam>.png; always the RAW frame,
     graded here with the grade in scenes/shoot.py and fresh grain on every frame) with a slow move at constant speed in log space:
     push in or out, drift left or right, tilt up or down, given as percent over the shot; edges never pulled into frame. No depth
     warp or parallax (the author rejected it).
   - type: story typography over any shot (a super with place and date over an establishing shot; a large quiet word; the day
     counter), each layer with its own in and out times and a short fade so nothing pops on a cut; port type.html's look B and the
     Archivo fonts in gfx/fonts.
   - gfx: a canvas page (gfx/<name>.html with window.draw(mode, t) as canvas_render.js expects) rendered for the shot's length, full
     frame, or with alpha over a plate.
   - screen and page: a canvas page or a real page composited onto a screen or a sheet inside a plate through the corner pins that
     shoot.py writes beside a final frame (final_<cam>.corners.json), following the plate's move; port what is needed from
     doc_composite.py, including phrase marks on a document page.
   - photo: a still with a slow push; ground: the text system's dark ground.
   Keep what the last film paid for: cuts on whole frames; a layer whose offset is under one frame snaps to 0; every shot cached by a
   hash of its parameters; every frame BT.709; shots rendered at 1920x1080 24 fps into out/film/shots, joined without re-timing; a
   720p review copy; contact sheets (a frame every 2 s, and frame by frame around every cut) and a luma check of each shot's first and
   last frames (no black, no flash). Nothing draws a label, a black frame, a fade to black or a dissolve.
2. tools/make_cut.py: turns design/shotplan.json into design/edit/cut.json, deterministically. The plan's shape is fixed:
   {"chapters":[{"chapter","title","super":{"text","on_shot"}}], "shots":[{"id","line","from","to","kind":"3d|gfx|doc|map|photo|type",
   "stage","cam","dial","gfx","over":"full|screen|page|frame","see","move","words","hero","note"}], ...} where from and to are fractions
   of the line's spoken length (a negative from sits in the pause before the line). Hand changes live in design/edit/overrides.json
   (per shot id), applied last, so a new plan does not lose them. A shot whose frame or graphic does not exist yet renders as a plain
   dark ground with nothing written on it, and make_cut lists what is missing.
3. A proof, because the shot plan and most frames do not exist yet: write design/edit/test_cut.json by hand for the first 35 to 45
   seconds of chapter 01 (lines 01.01 to 01.04) using whatever frames exist under ${ROOT}/out/stages/ when you get there (if none, use
   two of the last film's frames from ${PRIZE}/frames/raw/void_stage/ as stand-ins), one super ("NOVEMBER 1, 2026" over the first shot,
   in a dark part of the frame), one large word, one canvas graphic over a plate and, if a corners file exists, one screen composite;
   run time, render, join and sheets on it; lay the narration under it (a plain mux of the right lines at their times, 48 kHz AAC);
   look at the contact sheets and at the frames around each cut with the Read tool and fix what you see. Deliver
   out/film/test_ch01_720p.mp4 and its sheets.
4. tools/README.md: how each command is run, the cut's fields, how to add a graphic page, what is cached where.
Return the structured report: files written, how to run, what the proof showed (frame counts against the edit list, the luma check,
what you looked at), what is not done, and problems.`

const P_SOUND = `You are the sound engineer for the documentary "521 Days Missing". ${COMMON}
Read ${HANDBOOK}/sound.md in full, the script's AUDIO / CUTTING notes for each chapter in ${ROOT}/design/script/SCRIPT.md, and the last
film's sound work: ${PRIZE}/audio/tools/mix_v3.py (the mixer: read all of it), ${PRIZE}/audio/SOUND_PLAN.md, ${PRIZE}/audio/SCORE.md,
${PRIZE}/audio/cues.json and ${PRIZE}/tools/v3_7/make_cut_v3_7.py (its "v35" mix settings at the end: the levels the author accepted).
The author's standing taste: few, quiet effects; music comes in from nothing under the end of the shot before and rises slowly; it
keeps going under the voice, well down while anyone speaks and a little up between lines, moving slowly so it never pumps; never cut
to the beat; a stop-down (the music stopping for a beat) where the script asks for one. No fake radio, 911, call audio or notification
sounds presented as real. Tools on this machine: Stable Audio 3 Small SFX through audio.cpp
(/home/user/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli with the SFX model under /home/user/0xshug0/audio.cpp/models/;
use --threads 2), earshot if /home/user/leonxlnx/earshot/.venv/bin/earshot runs, numpy and soundfile in ${S}/voice/.venv/bin/python,
ffmpeg. Nothing paid: no Lyria, Gemini, ElevenLabs or Higgsfield calls.

Build, in ${ROOT}:
1. audio/tools/mix.py: this film's mixer, ported from mix_v3.py with that film's special cases removed. It reads the edit list the
   assembler writes (design/edit/EDL.json: the voice clock with each narration line's start; until it exists, build the same times
   yourself from audio/vo/scratch/lines.json laid end to end with their pauses) and places: the narration lines; a score from
   audio/score/placements.json (cue, file, start anchor on the voice clock, gain, fades, loop); ambience beds per stretch from
   audio/cues.json; the few effects. Music ducks under the voice as described above (start from the last film's accepted numbers).
   It masters to -14 LUFS integrated with true peak at or under -1.5 dBTP after AAC encoding, and writes a report (loudness, true
   peak, the quietest and loudest minute, any gap of digital silence).
2. audio/SOUND_PLAN.md and audio/cues.json: every bed and effect on the film's clock by chapter and line id, from the script's notes
   and the stage list in ${ROOT}/scenes/agent_loop/stages.json (meeting-room tone, lake shore at dusk, a canyon river, a quiet house at
   night, a basement's hum, a bedroom with a computer fan, an office at night, high-desert wind, a courtroom's air). Generate the beds
   and the few effects locally with Stable Audio (one take each first; check each with earshot or by measurement; finish them as
   sound.md section 3 says) into audio/sfx/ as FLAC with a plan.json of prompts and seeds. About a dozen sounds in all.
3. A working score made here for free, so the first cut is not silent: audio/SCORE.md with the plan by chapter (key, motif, where it
   enters, where it stops down: the one-beat drop at "Among Us" in 01.02, the half beat after 02.07, the silence before 04.07's last
   sentence, the held silence in 06.07, the swell only after 09.05, the 1.5 s of silence before 12.06, the last note left to decay),
   and the cues themselves synthesised in Python (a low pulse, a held drone, a soft high note, a simple felt-piano-like motif by
   additive or plucked-string synthesis with a room reverb; restrained, in tune, no drums) as audio/score/*.flac with
   placements.json. Say plainly in SCORE.md that this is a working bed, and add a section "A real score (needs the author's go)":
   the package for a paid score (Lyria: cue list, prompts, lengths, cost) that is NOT generated.
4. A proof: mix chapters 01 and 02 of the working narration with their beds and score into out/audio/test_ch01_02.m4a, measure it,
   and list in audio/LISTEN.md the moments only a human ear can judge.
Return the structured report: files, how to run, what the proof measured, what is not done, problems.`

const P_VOICE = `You are the narration checker for the documentary "521 Days Missing". ${COMMON}
The working narration is Kokoro (local, free), voice am_michael, recorded line by line into ${ROOT}/audio/vo/scratch/ (lines.json has
each line's text, file, duration and phonemes; narration.wav is the whole read). The tools are ${ROOT}/audio/vo/tools/vo_kokoro.py and
asr_check.py; run them from that folder as
PYTHONPATH=${S}/voice/.venv-asr/lib/python3.12/site-packages ${S}/voice/.venv/bin/python <tool> ... (use at most 2 CPU threads where a
tool lets you choose; other agents are rendering).
1. Pronunciation: the voice says "Oregon" with a full last vowel (OR-uh-gahn); people there say OR-ih-gun. Add a pronunciation hint to
   vo_kokoro.py's SAY table (the tool's own mechanism: it changes how a word is said, never the words) and check the other names the
   same way from each line's phonemes: Harmel (HAR-mul), Huntington, Ontario (on-TAIR-ee-oh), Boise (BOY-see), Logan Canyon, [home town], Among Us, FBI. Re-record only the lines whose pronunciation changes.
2. Round trip: run asr_check.py over all 91 lines and read its report; for every line where the recogniser's words differ from the
   script's (other than a name's spelling), listen by measurement (re-record once with the same text if a word was dropped or slurred)
   and report what remains.
3. Pace: report words a minute per chapter and each line's length; flag any line read faster than 175 or slower than 135 words a
   minute. Do not change speeds: report.
4. Rebuild lines.json and narration.wav so they describe the files on disk, rewrite ${ROOT}/audio/vo/timing_scratch.json (id, t0, dur,
   pause_after, words, text for each line, laid end to end) and write ${ROOT}/audio/vo/VOICE.md: what the working voice is, the hints
   used, the check's result, and the note that the final voice is the author's choice by ear from a test line.
Never change a word of the narration. Return the structured report.`

phase('Port')
const built = await parallel([
  () => agent(P_ASSEMBLE, { label: 'port:assembler', phase: 'Port', schema: REPORT, effort: 'high', model: MODEL }),
  () => agent(P_VOICE, { label: 'check:narration', phase: 'Port', schema: REPORT, model: MODEL }),
  () => agent(P_SOUND, { label: 'port:sound', phase: 'Port', schema: REPORT, effort: 'high', model: MODEL }),
])

phase('Verify')
const names = ['the edit pipeline (tools/assemble.py, tools/make_cut.py, tools/README.md, design/edit/test_cut.json)', 'the narration (audio/vo/scratch, audio/vo/VOICE.md, audio/vo/timing_scratch.json)', 'the sound (audio/tools/mix.py, audio/SOUND_PLAN.md, audio/SCORE.md, audio/cues.json, audio/score, audio/sfx)']
const VERIFY = { type: 'object', properties: {
  works: { type: 'boolean' }, checked: { type: 'array', items: { type: 'string' } },
  faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string' }, where: { type: 'string' }, what: { type: 'string' }, fixed: { type: 'boolean' } }, required: ['severity', 'where', 'what', 'fixed'] } },
  rule_breaches: { type: 'array', items: { type: 'string' } } }, required: ['works', 'checked', 'faults', 'rule_breaches'] }
const verified = await parallel(built.map((b, i) => () => b ? agent(`You are an independent verifier for the documentary "521 Days Missing". You did not build what you are checking.
${COMMON}
Another agent delivered ${names[i]} and reported: ${JSON.stringify(b)}
Check it by using it, from its own documentation, as the next person would: run each documented command on its proof (the test cut, a
few lines, the two-chapter mix), compare what it writes with what it claims (frame counts and durations with ffprobe; loudness and
true peak with ffmpeg ebur128; that every narration line's file exists and matches lines.json), and LOOK at or measure the output:
contact sheets and frames around cuts with the Read tool for picture; levels, silences and clipping for sound. Hunt for the faults
the last film paid for: a one-frame flash at a cut, a layer popping on, a black or near-black frame, a label or credit on screen, text
outside the safe area or too small for a phone, a duck that pumps, digital silence, a true peak over -1 dBTP after AAC, a word of the
narration changed. Also check the hard rules (no girl's name anywhere in the files, no paid call made, nothing copied from a real
game). Fix small faults yourself in the delivered files (say exactly what you changed); report larger ones with the file and line.
Return the structured result.`, { label: `verify:${['assembler', 'narration', 'sound'][i]}`, phase: 'Verify', schema: VERIFY, effort: 'high', model: MODEL }) : null))
return { built, verified }
