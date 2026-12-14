# How I Made One More Christmas: decisions

Settled with the author. Started 2026-12-13, after the competition deadline.

| Decision | Choice |
| --- | --- |
| Brief (13 December 2026) | The author: a "how it was made" video for *One More Christmas*, "just like" the earlier explainer *How We Make Films with Claude* (`claude-youtube/making-of-cines-engine`, which featured The Weight of Heaven and The D-Word): "check it out before you know what you're doing". The footage was made with Seedance 2.5 4K in CapCut Video Studio. |
| Length | About 5 minutes (the author's pick of three offered). |
| Voice | Gemini TTS, voice Leda, as in the earlier explainer (the author's pick). Tested in this session on 13 December: one line came back as audio/wav. |
| Shape | 16:9 for YouTube, 1920×1080, 24 fps (the author's pick), with chapters, captions and a description. |
| Look and engine | The earlier explainer's flat-cartoon kits and engine, copied from `claude-youtube/making-of-cines-engine` on main (`kit/`, `src/`, `film/`, `tools/`, `audio/sfx/`), with its round-2 standards: one studio, one author's chair, one terminal rule, moving clips on the dark monitor, stills on cream prints. The real material of the film (the twelve reference sheets, the prompts as sent, the CapCut clips, the before-and-after fixes, the score) is shown on screens inside the drawing. |
| Order of work | Research, then the script, the chapter plan and style frames go to the author before any long render. |
| Script (14 December) | 744 spoken words in ten chapters plus a 10 s cold open and an 8 s end card, about 5:28 on the stand-in clock. Kept as data in `design/script_src.py`, which writes `design/SCRIPT.md` and `audio/vo/script.json` (`lead_s` 10: the cold open plays before the first word). Waiting for the author's go before the narration is voiced. |
| Stand-in clock | `tools/scratch_clock.py` times every word from the script at the earlier explainer's measured pace (3990 words in 1610.9 s of chapters: 2.48 words a second, pauses included, about 1 s between chapters) and writes a noise-burst `out/vo/narration.wav`, so sequences and style frames can be built before the paid narration. The real narration and Whisper word times overwrite it. |
| Title | HOW I MADE / ONE MORE CHRISTMAS (second line in yellow) with a "with Claude" chip, in the earlier explainer's lock-up (`MK.TITLE` in `film/mk.js`). |
| This film's media | `tools/media/omc.sh` makes `out/media/omc/` (git-ignored): the twelve clean sheets as 1280 px JPEGs, and stills from the 90 s film and from beat 1 before the recut. The shared media list and the shelf thumbnail now point at these; the old films' stills are gone from `MK.MEDIA`. |
| Style frames, round 1 | `design/style/BOARD_style_frames.jpg`: the title on the studio wall; chapter 1, the film on the wall monitor with the counts landing as they are named; chapter 4, the twelve sheets on the corkboard in three named rows; chapter 7, the first cut's old last frame on the monitor and three reviewers, FAIL on Picture. Built as the real first shots of those chapters (`film/seq/C00`, `C01`, `C04`, `C07`). Sent to the author with the script. |
