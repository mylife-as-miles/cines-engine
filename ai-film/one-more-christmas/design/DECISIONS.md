# One More Christmas: decisions

Settled with the author. Started 2026-12-13. Sources: the author's *One More Christmas: Screenplay + Visual Bible* (production development draft, 13 December 2026; `design/One_More_Christmas_Screenplay_and_Visual_Bible.pdf`), the supplied 30 s trailer (`source/trailer.mp4`, not committed), and the author's notes of 13 December.

| Decision | Choice |
| --- | --- |
| What | *One More Christmas*, "a Christmas fairy tale": the supplied 30 s 3D trailer is the first act; 65 s of new 2D cel footage continue it. 95 s in all. "He was wanted as a cookie. He wanted to belong." |
| For | The CapCut × Machine Cinema competition "Wanted: Gingerbread" (the author's link: hub.machinecinema.ai/competitions/capcut-seedance). Rules, deadline and delivery to be read from the page before anything is sent (`design/COMPETITION.md`). |
| Made like | *The D-Word* (`ai-film.md` and its case file `ai-film-d-word.md`): bible, line-free take plan, one package per take, each take "straight on from" the last take's last frame, free fixes first, the cel pass. |
| Format | 16:9, 24 fps delivery. |
| Dialogue | None. No narration, no explanatory flashbacks, no villain speeches, no moral at the end. |
| Medium | 3D trailer → 2D cel animation at about 00:30, through the trailer's snow cloud (29.50 s), as a visual wipe, not a change of universe; no return to 3D. |
| Animation | On twos: about 12 unique drawings a second (ones only for quick impacts and camera moves). |
| Acting | Exaggerated in the chase; restrained in the emotional scenes: subtle eye movements, held poses and silence. |
| Composition | Deliberate framing and strong silhouettes. |
| Effects | Hand-drawn snow, smoke and impact frames; no volumetric particle look after the transition. |
| Visual influences (the author, 13 December) | *Klaus*: painted environments and Christmas atmosphere. *Ernest & Celestine*: character vulnerability and illustrated environments. *The Snowman*: childhood wonder and bittersweet storytelling. *Wolfwalkers*: expressive movement, shape language and composition. The PDF's creative DNA adds *The D-Word* (cel acting, held poses), *Paperman* (economical visual storytelling) and *Flow* (environmental emotion). Principles, never copied designs or shots. |
| StillsLab | Look at *Paperman* and *Flow* there (the author, 13 December). |
| Palettes | The PDF's colour script. Exterior, isolation and pursuit: Night #16283F, Blue #435A76, Snow shade #8BA1B9, Snow #E1E7EC, Police red #C64B58. Interior, danger and belonging: Wood #472A26, Shadow #875039, Cookie #B77745, Amber #F2CB8A, Ribbon #A72E3E. |
| Story | The PDF's seven scenes and fifteen-shot edit map (00:30–01:35), held as written. |
| Reference sheets (the author, 13 December) | All twelve on GPT Image 2.6 at high, 2k, 16:9, one candidate, 2 credits each (`prompts/refs/RUN.md`). |
| Model for the new footage (the author, 13 December, about 05:47 UTC) | HappyWan (`happy_wan`) on Higgsfield, one 45 s take holding two beats: WANTED (scenes 01–04) and A PLACE AT THE TABLE (scenes 05–07). The 65 s of screenplay are told in 45 s. Package: `prompts/H01_wanted-and-welcomed.md`; it replaces the CapCut takes `K01`–`K03`. Footage made this way does not meet the competition's "Made in CapCut Video Studio" / "Seedance 2.5 4K" rule. |
| The footage is made in CapCut (the author, 13 December, about 06:35 UTC) | The author generates the two beats in CapCut Video Studio themselves: `K04` (26 s) with nine of the reference sheets, then `K05` (19 s). |
| No more image generations (the author, 13 December, about 06:50 UTC) | The twelve sheets in `refs/clean/` are final. No new sheets, retakes or stills are made. Any fix to a sheet is made by hand from the existing images, free. |
| Each beat is 45 s (the author, 13 December, about 06:48 UTC) | `K04` WANTED and `K05` A PLACE AT THE TABLE are 45 s each, 90 s of new footage in all, with the same nine sheets per beat. K04 now has 9 cuts and K05 7 cuts; K05 opens on the hall steps and ends in painted snow, as the film begins. This replaces the 26 s + 19 s split. |
| Edit and score of beat 1 (the author, 13 December, about 07:28 UTC) | The two CapCut clips are joined (hard cut at 24.064 s), the pink glow is pulled back to red with `selectivecolor`, and an original score made in code (`tools/score_beat1.py`: celesta theme, pizzicato chase, string pad) sits about 5 LU under the natural sound. Final mix about −17 LUFS, peak −1.4 dBFS. Recipe: `tools/edit_beat1.sh`. |
| Recut after the picture review (13 December, about 07:35 UTC) | The last 1.3 s, where he turned and walked to the gate, is replaced by a hold on frame 1048 (him facing us, the officer gesturing to the hall). The bakery and gate shots are pushed in so the bite, the gift and the gate read; the platter insert is held 1 s longer and the static first second of the bakery shot is dropped. The score is rebuilt on the new clock, not cut. Final: 45.1 s, 1083 frames, −16.2 LUFS, peak −1.8 dBFS, in 1080p and a 4K upscale. Recipe: `tools/recut_beat1.sh`. |
| Branch (the author, 24 December 2026) | The work stays on its own branch, `ccr-a1ca9fd6-0m96vq`, and is not merged into main. The "lessons in progress" in the handbook stay on that branch with it. |
