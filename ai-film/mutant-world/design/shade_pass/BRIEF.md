# Mutant World master v3: shared brief for every agent

You are one of several agents working on the same film at once. Read all of this before doing anything.

## The film

*Mutant World* (FOOTHOLD / KNOCK TWICE), a 2D hand-drawn anime test by the author, Osita Miles. The picture was generated with Kling 4.5 Preview (2D cel style), timed on ones and twos at 24 fps, and then given a cleanup and effects pass made elsewhere ("FOOTHOLD / Knock Twice"). 3226 frames, 1920×1080, 24 fps, 2:14.4. Characters: **Lucy** (a girl in a red track jacket, bandaged hands; in part 2 she grows four black-purple oil legs and makes oil weapons) and **Gaku** (a huge, bald, shirtless man in navy trousers).

- **Master v2 (the input to everything):** `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/foothold_master/Foothold_Knock_Twice_master_v2.mov` (H.264 + 24-bit PCM). Read it only through the helper below. **Never modify, move or delete it.**
- **Frame log** (one row per frame: moment, source frame, exposure, whether a drawing is new or held, overlays, camera changes): `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/drive_foothold/Foothold_Frame_Log.csv`
- **The original Kling takes** (before the cleanup pass), if you need them: take A `/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/05154c77-412578.mp4` (1280×720, 1081 frames), take B `/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/03d11457-413271.mp4` (1280×720, 1081 frames), part 2 take A2 `/root/.claude/uploads/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/dcc3df06-413734.mp4` (848×480, 1064 frames). Map a master frame to a take frame like this: the frame log's "Source frame" column gives a frame of the 720p cut; `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/mw_score/preview/timing.tsv` (columns `frame time shows ...`) gives, for that cut frame, `shows`, a 0-based index into A, B and A2 concatenated (A = 0–1080, B = 1081–2161, A2 = 2162–3225; subtract the offset). Confirm a match by image difference before trusting it (resize the take to 1920×1080 with Lanczos). The cleanup pass also moves the camera on some frames, so the take may be shifted or scaled against the master.
- **Shared helper library** `/dev/shm/mw/lib/`: `frames.read(start, n)` returns RGB uint8 frames `(n,1080,1920,3)` from master v2 (frame-exact); `frames.log()` returns the frame log; `frames.drawing_id(idx)` returns the frame where the drawing shown at idx was first exposed (seed any randomness with it, so a held drawing gets an identical overlay); `frames.in_subtitle(idx)`; `subs.protect(idx, original, drawn)` copies the burned-in subtitle text and its glow back from the original. Use it with `sys.path.insert(0, '/dev/shm/mw/lib')`.
- **Burned-in subtitles** (white bold text with a dark glow, bottom centre, about y 930–990): 9.20–10.80 s "I heard you.", 26.70–28.30 s "Still want to get up?", 90.90–92.90 s "That was ten percent." They must come out of any pass exactly as readable as they went in.
- **One-frame monochrome flashes** at 328, 360, 1156, 1669, 2488, 2917, 3081 are deliberate impact frames: they stay black and white.
- **Frame 452** already repeats 450/451's drawing (the grip fix of master v2); `drawing_id` knows.
- **Blur scan** `/dev/shm/mw/scan/blur.csv` (frame, Laplacian variance, share of "mush", moment): lower `lapvar` and higher `mush` mean blurrier, smeared AI picture.
- **Test frames** for look development: `/dev/shm/mw/test/f_NNNN.png` (1920×1080 BGR PNG, the frame numbers are in `/dev/shm/mw/test/LIST.txt`): ordinary shots, the worst AI blur, and all three subtitles.

## What the author asked for (their words, 20 December)

> "there are a lot of parts that are distorted. I want you to draw on top of it, like use your own art and stuff on top of it like that, so to make it gloomy and all. Yeah, because there's a lot of blurring AI effect that is there that doesn't make sense. So I want you to like draw shade on top of it, like actually draw on each of the frame."
>
> "fix the catching palm at 2722 too"
>
> "On that part whereby he stabbed his palm and it was healing, it showed her running towards him. That's supposed to [not], because his arm opened now, so it shouldn't show her running towards him."
>
> "have multiple agents work on them. Do not stop. Keep working on a loop. Do not stop until things achieve that level."

## Rules from the author's past notes (follow them)

- **Free, local and in code only.** No paid models, no generation APIs, no uploads anywhere. No AI upscaler or neural redraw of any kind: the author rejected an AI anime upscale of these takes on 20 December ("Remove the upscaler it's messing up the video": darker blobby lines, an oil-paint look in skin, rubble and grass). Your drawing must look *drawn*: deliberate shapes, ink, hatching, flat shadow; never a smeary filter, never oil paint.
- **Deterministic**: every output frame must be reproducible from code; seed randomness with `drawing_id`. A held drawing must not boil or crawl at 24 fps unless that is a deliberate, gentle choice.
- **Look at your work enlarged** before you report it: crops at full size of faces, hands, edges and the changed areas, on several frames, plus the frames just before and after anything you change. Every hand must stay attached to its arm. When something must be gone, it must be gone on every frame, including the first and last frames where a trace of it shows.
- **No on-screen labels, tags or text** added to the picture (labels on your *review sheets* are fine).
- Report plainly what you checked as stills and what you could not check (nobody here can watch playback).

## Machine rules (hard; breaking these can wreck the session)

- **The main disk is full** (about 30 MB free). Write **nothing** outside `/dev/shm/`, except that you may not write to the repo at all. Put all your work in your own folder `/dev/shm/mw/<your-folder>/`. Always `export TMPDIR=/dev/shm/tmp` before running anything that makes temp files. Never write PNG/frame dumps of long ranges: keep at most ~60 full-size frames on disk at once; prefer JPG review sheets.
- **Never delete** anything outside your own folder. Never touch `/tmp/foundry_v9`, `/root/.cache/huggingface`, the master, the takes, or other agents' folders (you may read them).
- **RAM** is 15 GB shared by up to six agents: keep your process under ~2 GB. **CPU** is 4 cores shared: run ffmpeg with `-threads 1` or `2`, one heavy process at a time, and `nice -n 10` for anything longer than a minute.
- Python: `python3 -I` (system; has numpy, scipy, cv2 4.x, PIL, PyAV). ffmpeg 6.1 with libx264.
- **No git** (no commits, no checkout, no stash). Do not edit anything under `/home/user/cines-engine`.
- Do not message the user; report back to the coordinator only through your final answer.
