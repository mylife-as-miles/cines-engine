# 521 Days Missing: rules for every helper (read all of it first, it is short)

The film: a serious YouTube documentary for the channel False Floor. 1920x1080, 24 fps, about 6 minutes, 4 chapters.
Project root R=/home/user/cines-engine/claude-youtube/521-days-missing (start every command with `cd $R`).
Scratch S=$WORK
Today is 23 Dec 2026. The whole film goes to the author about 03:00 UTC (04:00 at the latest). `date -u` tells the time.

## Never
1. The girl is a minor and a survivor. Never her face, name, photograph or home town: not in a picture, sound, file name,
   text, log you quote, or in your report. Some source clips and links hold them: do not repeat them, do not put such frames in
   any sheet. She is only seen from behind or as a silhouette in our own pictures.
2. Her mother's face stays out (it would give the girl away). Her voice may be used.
3. The other player is 16: his face stays out of every picture, also at the edge of a crop. His mother is an adult who spoke on
   national TV: she may be shown. Nobody's name is spoken, written or shown, except the accused's name where the narrator says it.
4. The accused is presumed innocent. Nothing that marks, mocks or judges him. His two FBI photos are never altered.
5. No staged abuse, no invented chat or screenshot, no recreated voice, no fake 911/radio/call audio.
6. No labels, tags, captions, credits or source lines on screen. (The author asked for that.)
7. We never draw or model Among Us figures or its screens ourselves. The real game may only appear in real footage.
8. Nothing paid, no generation service, no provider key, no upload of any file or text about this project to an outside service.
9. Narration words are never changed. Real people's words: whole sentences, original order, meaning unchanged.
10. Not like an ad and not like a toy: real places, one visible light, slow camera, small quiet type, no whooshes, no trailer hits.
    Orange (linear 1.0, 0.30, 0.03) is the only signal colour and stays deep.

## The machine (4 cores, 16 GB, about 2.4 GB disk free) is shared and busy
- Two lines render day and night: rooms (`$S/col/rooms_auto.log`) and film shots (`$S/col/shots_auto.log`). Do not stop them.
- Your own quick looks: `export NUMBA_NUM_THREADS=1`; first command in a call `echo -11 > /proc/self/autogroup`.
- Anything over about 20 s or over 1 GB of memory: run it in the background through the one lock for heavy work:
  `flock $S/agents/heavy.lock nice -n 5 COMMAND > LOG 2>&1 &`. Never two heavy jobs of yours at once.
- Foreground commands: under 2 minutes, no long sleeps.
- Python for pictures: `$S/gfxenv/bin/python` (numpy, PIL, cv2, scipy, skia, moderngl, numba; no soundfile, use ffmpeg).
  Read downloaded or sent files only with `python -I`.
- Keep disk use small (your folder under 300 MB); delete your own test files when done. Delete nothing that you did not make.

## Files: who may write what
- lead (main): `design/shotplan_v2.json`, `audio/vo/timing_v2.json`, `design/edit/cut_v2.json`, `design/edit/EDL_v2.*`, git.
- look: `design/edit/tones.json`. takes: `design/edit/moves.json`, `design/edit/touch.json`. voices: `audio/vo/scratch/v2/`.
  footage: `out/footage/`, `tools/footage.py`, `design/edit/footage.json`. graphics: `gfx3/`, `gfx/`, `out/gfx3/`.
  music: `audio/score/`, `audio/tools/`, `audio/cues_v2.json`, `audio/foley_v2.json`, `out/audio/`. facts: `design/*.md`.
  Need a change in a file of somebody else: send it to them with SendMessage (names as above), or to "main".
- `design/edit/overrides_v2.json` is shared by look, takes and footage: one key at a time with
  `python3 $S/col/jset.py design/edit/overrides_v2.json KEY 'JSON'` (locked, keeps the rest); the same helper for tones.json.
  For moves.json: `python3 $S/col/setmove.py KEY 'JSON'|false|null` (false under a shot id = plain slow push, no camera move).
- After a change of overrides, tones or moves the edit list must be rebuilt before filming: `bash $S/col/relist.sh`
  (locked, about 8 s). The film line then films every changed shot by itself within some minutes, except ids listed in
  `$S/col/hold_shots`. To film one at once: `(setsid nohup bash $S/col/film.sh ID ID > YOURLOG 2>&1 &)` (locked, one after
  another; `ID!` = again although nothing changed). A plain slow push takes 10-50 s, a camera move 2-9 minutes.
- Finished shots: `out/film/shots/<id>.mp4`; the edit list with sources, starts and frames: `design/edit/EDL_v2.json`.
- Do not touch `tools/dolly.py`, `scenes/shoot.py` (a change makes every finished shot count as out of date) or
  `tools/assemble.py`. No git commands that change anything. The lead commits.

## Looking
Look at your results yourself at real size before you say they are right (Read tool on a jpg you made; at most 1600 px wide).
Say plainly what you checked and what you did not. Do not call something finished that you have not looked at or measured.

## Report
Short: what you made (paths), numbers the lead needs, what is still open. No praise, no retelling of the brief.
