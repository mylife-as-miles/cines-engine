# One More Christmas: the reviews and the last hour (13 December 2026)

Written on 14 December from the session's record, so the explainer can cite it. Times are UTC.

## Three agents in parallel (launched about 07:30, after the author asked to "have multiple agents work on this")

Each was a fresh agent with its own brief and a limit of about 8 minutes, read-only apart from its own scratch folder.

| Agent | Brief | Finding |
| --- | --- | --- |
| Picture review | Judge the 45 s beat 1 cut "picture alone first": what each moment says without words; at most 5 fixes doable in the edit with ffmpeg only, with timestamps | **"Verdict: FAIL as it stands."** In the last 1.3 s (43.83–45.1 s) "the hero turns his back on us and walks into the open gate and the forest", which reads as escape, the opposite of the story. Fixes, most damaging first: (1) hold frame 1048 (43.667 s), him facing us while the officer gestures, for the last 34 frames; (2) push in on the bakery (frames 336–427) so the bite reads; (3) hold the platter insert (17.83–19.33 s) 1 s longer and drop the static first second of the bakery shot; (4) push in on the gate shot (frames 679–804), where the gate and gift were "a red speck". Design checks: no fourth button, no flashes, the join clean; off model and not fixable in the edit: the final officer scowls, the charging officers' faces glow red, no separate customer in the bakery. |
| Sound check | Clipping, loudness, the join, speech or music in the clips' own sound, the score's sync, the balance | No clipping; loudness −17.1 LUFS, 1.1 LU short of −16; a small spike at the join (clip 2's sound starts hard); no speech pattern in the clips' sound, two short pitched sounds to check (14.2–15.3 s, 22.2–22.9 s); every score hit in sync (the chase stops as the gift lands at about 29.8–30.0 s, the theme returns at the 33.54 s cut, the pulse runs into the 24.04 s join); the score sits in front because the clips' own sound is near silence there. |
| Entry text | Title options, logline, description, credits, an AI-use line, hashtags, from the production's files only | `ENTRY.md`: title "One More Christmas — Wanted", the required tags #CapCutUS #4KforSeedance25 #Gingerbread from `design/COMPETITION.md`; it flagged that the clips are 1920×1080 while the contest is called "4K". |

Applied: the sound fixes at about 07:33 (`tools/edit_beat1.sh`, commit 850d06f2: a 10 ms fade-in on clip 2's sound, a measured make-up gain under a limiter, −16.2 LUFS, peak −1.8 dBFS); the four picture fixes at about 07:35 (`tools/recut_beat1.sh`, commit 8a4863e5), with the score rebuilt on the new clock rather than cut. The recut was checked on frames at 12.9, 13.1, 15.5, 17.5, 19.0, 19.5, 28, 30, 33, 43.5, 44.5 and 45.05 s and sent at 07:36 as `One_More_Christmas_Wanted_final.mp4` (1080p) and `…_final_4K.mp4` (a lanczos upscale).

## Beat 2 (the author's CapCut result, about 07:44)

- Two clips, `Beat 2 | Clip 1` (22.08 s) and `Beat 2 | Clip 2` (23.07 s), 1920×1080, 24 fps, AAC 32 kHz stereo; loudness −25.7 and −30.4 LUFS.
- Cuts found by scene detection: clip 1 at 4.71, 9.92 and 17.08 s; clip 2 at 9.0 and 14.875 s.
- What it shows, in order: him climbing the hall steps beside the officer and going in; the officer's hooves setting him on the platter by the picture card, the families and the child at the table; him lying on the platter under the window, eyes closing; a wide of the hall as the child reaches the small chair; him getting up from the platter and sitting beside the child; the two at the table with the apple slices and clementine, a small smile; outside, the round-topped window glowing with the family inside, ending in a wipe of painted snow.
- Drift: the wide of the hall (about 17–22 s) is small and far away. No colour fix was needed.
- The score (`tools/score_beat2.py`, written while the clips were being made) was moved to the real cuts and mixed as beat 1 was (`tools/edit_beat2.sh`).

## The last minutes

- About 07:46:35: the full film, beat 1 then beat 2, 90.3 s, 1080p, −16.5 LUFS, sent as `One_More_Christmas_full.mp4`; about 07:47: the 4K upscale (186 MB).
- The author was given the title, the 90 s description and the tags. The author was told the submission needs the film, a public post with the tags, and the CapCut project link, and asked how to make the CapCut link public. Whether and when the entry was submitted is not recorded here.
- The renders are not in git. Copies are kept, ignored, in `claude-youtube/making-of-one-more-christmas/out/media/film/`.
