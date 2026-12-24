# Build FBI call room set

*Helper report, 2026-12-22 03:44 UTC*

call_room: all five finals are rendered and pass my full-size check, and the wide_word1 preview is in the render queue.

**Finals** (1920x1080, each with a `_graded.png` beside it)
- /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/call_room/color_wide.png
- /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/call_room/color_listen.png
- /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/call_room/color_over.png
- /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/call_room/color_speaker.png
- /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/call_room/color_speaker_unlit.png

over, speaker and speaker_unlit also have a `.corners.json`.

At full size the eyes, hands, tie and laptop are clean, and there is no visible noise in the dark walls. Graded mean luma: wide 55, listen 53, over 42. The two speaker plates match away from the lamp (at most 0.08 levels apart once smoothed), so you can cut or fade between them.
- **listen:** a sliver of red chair, about 15 px wide, sits at the right edge. It was in c3 too. A 1–2 % push-in hides it, or I can remove the chair and render again (about 6 minutes or more).
- **over:** its corners.json names over.mask.png and over.glass.png, but those files are not made.

**Words**
- The words are a separate stage, /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/call_room_words.py. call_room.py and its helpers are unchanged.
- The preview will be /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/call_room/c4_wide_word1.png (priority 0; about 20 pictures were ahead of it when I last looked). I have only tested this stage without rendering, by casting rays through the real geometry, so the preview is its first real render.
- **Layout:** cream enamel letters, 4 to 39.4 % of the width and 7 to 36 % of the height. Every capital and digit is at least 90 px tall at 1080. NOVEMBER stands in the same place in both pictures.
- **Brightness (estimate):** graded luma 149 on the N rising to 214 on the 1, average about 173. The N stays under your 170 because the grade's vignette darkens that corner by about 28 %.

Two things differ from your brief:
1. **Light:** the pendant points down and its light never reaches that height. I added an unseen light on the lamp's side that lights only the letters and sets their shadows, which fall left and down. The blinds' stripes do not reach that wall. I left out the shadow the corridor light would throw, because it falls towards the lamp.
2. **Final settings:** the letters are laid over the finished color_wide.png, so every pixel away from them is copied from it. In my test, 0 pixels differed there, raw and graded. For that, the word finals must render at 1920x1080 without `--deliver`. If color_wide.png is ever rendered again, the word pictures must be too.

After your go on c4, run this from the project root:
`python3 tools/room_queue.py add 1 call_room_words wide_word1,wide_word2 out/stages/call_room/color.png --res 1920x1080 --spp 24 --noise-threshold 0.03`

I deleted my old c2 and c3 previews, since the finals replace them, and left your c1 files. Nothing is committed. I used nothing from memory.

**Still open**
1. Notes or a go on c4 when it comes out, then the two word finals.
2. Whether to remove the chair sliver in listen.
3. A check of the real word renders: letter brightness, and that nothing but the letters, their light and their shadow differs from color_wide.png. The stage prints that comparison itself for the `color_` files.
