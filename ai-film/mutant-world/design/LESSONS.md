# *Mutant World*: the mistakes, and what each one taught

Every mistake made on FOOTHOLD / KNOCK TWICE between 19 and 24 December 2026, written down at the author's request ("Push everything we have done here... To GitHub mistakes etc"). Each entry has four parts:
- what happened;
- how it came to light, in the author's words where they gave them;
- what it cost;
- the rule now.

`HOW_WE_MAKE_IT.md` describes the process these rules belong to.

When the author signs this production off, these rules go into the handbook on `main` (`.claude/skills/cines-engine/`). Until then they live here.

## Prompts and takes

**1. Part 2 take A1 was too slow.**
- **What happened:** My first prompt for part 2's take A had problems:
  - 15 cuts with an opening hold;
  - holds of more than a second;
  - drawings on threes;
  - six reference images.
- **How it came to light:** Kling followed the prompt, and the fight came out slow. The author: "This is so bad... It is not fast paced to fuckin slow....we will use start frame only..."
- **What it cost:** One paid 45 s take.
- **The rule now:** In a fight:
  - no opening hold;
  - no hold over 0.8 s;
  - nothing on threes;
  - fewer cuts, with the freed time given to action;
  - a start frame (the previous take's last frame) instead of references.

  A2 was written that way.

**2. Take A2 was judged against the wrong prompt.**
- **What happened:** A2 arrived with no words. I checked it against my own A2 prompt. The author had used their own, GROUND STUDY 04 ("I used this prompt").
- **What it cost:** Half my findings were wrong. The "black oval" was the shield the author's shot 06 asked for, and the car and the held ending were asked for too. The real finding was that every one of Kling's cuts fell 17 frames early.
- **The rule now:** Before checking a take, confirm which prompt made it. If the author doesn't say, ask.

**3. My prompts left out camera words that the author's own prompts use.**
- **What happened:** I was following an old rule from The D-Word ("no camera words in 2D prompts"). The author writes camera height, tracking, fisheye and frame-numbered timing into their 2D prompts.
- **How it came to light:** "Use the camera words like I do."
- **The rule now:** Write in the author's own form, section for section, as take B3 does. The skill's AUTEUR ANIME files still carry the old rule, and will be changed on `main` after sign-off.

**4. My reading of "continue" was a guess, and I wrote it down as one.**
- **What happened:** When take A came back with "So let's continue with Mutant world...", I took that as a request for take B. That happened to be right.
- **The rule now:** It goes in DECISIONS as my reading, so the author can correct it. Keep doing that.

## Picture

**5. The AI upscaler.**
- **What happened:** Part 1 and then the 2:14 were upscaled to 1080p with Real-ESRGAN animevideov3 on the CPU. That took about 43 minutes for take A and 22 for take B, and more for A2.
- **What was wrong with it:** It made the lines darker and blobby, and gave skin, rubble and grass an oil-paint look.
- **How it came to light:** The author: "Remove the upscaler it's messing up. The video."
- **What it cost:** About two hours of CPU, and a rebuild of the whole film.
- **The rule now:** Resize with Lanczos only. No AI upscaler and no neural redraw, ever, on the author's 2D films. Look at line work at full size against the take before trusting any filter that "improves" a picture.

**6. My review of the art pass missed a story error.**
- **What happened:** I reviewed the pass's 22 flagged ranges for image faults. The author found what I didn't: through Gaku's stabbed palm, Lucy is seen running towards him, which can't happen at that point ("it shouldn't show her running towards him").
- **The rule now:** A review also checks continuity and story logic (who can be where, what a hole or a window shows), not only drawing quality.

**7. "Worth a look" was really "broken".**
- **What happened:** I marked the catching palm at 2722 "clean but flatter", worth a look. The author asked for it to be fixed. I had also said the grip at 450–455 needed a fix "by whoever made the pass", and the author asked me to fix it.
- **The rule now:** When something reads as wrong, offer the free fix with what it takes, rather than leaving it as a note.

**8. My blur scan undercounted the smear.**
- **What happened:** The first scan measured Laplacian variance. It missed smears that keep painterly high-frequency texture.
- **How it came to light:** The author pointed at two frames: "Do you can see the blur in 2716, 2560."
- **What changed:** A proper smear map was built: several features, sheets checked by eye, 61 ranges graded 1 to 3, 573 frames.
- **The rule now:** Never trust one metric for "this frame is bad". Check the scan's misses on the author's own examples first.

**9. A shader cannot draw over AI smear. I learned it in eight rounds rather than one.**
- **What happened:** The author asked for shade drawn on every frame, over the blur. Three looks were built in parallel, plus ink impact frames, and judged by fresh blind reviewers. The scores were 3, 3, 3 and 2 out of 10, against a bar of 8 (`shade_pass/reviews/`). The same failures came back in every look:
  - **Covers wiped out the place:**
    - Look B swapped backgrounds for flat polygons;
    - Look C turned the train interior into grey blocks and erased 2954's car park and the small figure;
    - Lucy became a red cut-out, and later, in the inked runs, a red splash.
  - **Veils:** they left the smear under a darker picture.
  - **Invented shading:**
    - stray mauve strokes and blobs;
    - pale halos round every figure;
    - posterize bands;
    - hatching in random clumps that ignored form.
- **What it cost:** A day of four agents working in parallel. In the end the smeared shots are graded, not redrawn.
- **What held up:** What held up in every round became master v3: a grade using the drawing's own cel shadows on clean frames, one grade per shot.
- **The rule now:**
  - Test the hardest frames first. A look that can't handle the two worst frames won't handle the film.
  - When the first round shows that free code can't do what was asked, tell the author then, and show them both options:
    - the free grade;
    - the paid re-generation (here about 130 frames in 15 stretches) with its price.
  - The handbook's stop rule applies even under "Do not stop. Keep working on a loop": stop when two rounds don't improve, and say plainly what is still short.

**10. Style frames went to the author before they were reviewed.**
- **What happened:** The author asked to see the style frames as the loop went ("keep going, send me the next style frames"). I sent each look's drafts as they came, and most of them then failed their blind review.
- **The rule now:** Sending on request is right, but each frame goes with its review status: not yet reviewed, or the score and the main fault.

**11. The subtitles got a fringe of the old colour.**
- **What happened:** `subs.protect` copied the burnt-in subtitle back from the original frame, including about 7 px of the original background around each letter. Under a full-frame grade, that left a halo of ungraded colour round every line.
- **How it came to light:** The round 7 blind review found it.
- **The rule now:** Under any grade, re-letter over the graded frame. `subs.protect2` puts back the white letters, anti-aliased from the source brightness, with a made-up dark glow.

**12. The grade popped inside a shot.**
- **What happened:** A grade computed per frame jumped at 3163–3165.
- **The rule now:** One grade per shot. Check the luma of every frame across a shot; it was steady at 56–60 after the fix.

**13. Overlays can crawl on held drawings.**
- **What happened:** Random marks seeded per frame make a held drawing boil at 24 fps.
- **The rule now:** Seed with `frames.drawing_id(idx)`. A held drawing reuses the previous output exactly, and render chunks start on a new drawing. All three are in `tools/shade/render.py`.

## Sound and score

**14. The first score was cut to the picture.**
- **What happened:** The first score was a cue sheet: Crybaby and D.V.M.N. cut into pieces, Crybaby moved a tone down, entries timed to hits, silence on chosen moments.
- **How it came to light:** The author: "you are forcing it ... When the action come, you are forcing it again, like it's cutting the flow. Keep the music flowing to the end."
- **The rule now:** Choose where a piece starts, then let it play straight through, in its own key and tempo. The only moves are dips under the lines.

**15. I misread "Use the dvmn-style original instead of D.V.M.N.".**
- **What happened:** I put the original piece (`music/dvmn-style/`) in D.V.M.N.'s place. The author meant D.V.M.N. as written, not reordered: "No. Pls bring back the orchestra dvwn..."
- **The rule now:** When a sentence can mean two things, ask which, or send both.

**16. The master played silent.**
- **What happened:** The master `.mov` carries 24-bit PCM, which many phone players play as silence. The author asked why it had no sound.
- **The rule now:** Every master goes out with an AAC `.mp4` play copy. That has been done for v2.1 and v3.

## Reporting

**17. Say what was checked, and only that.**
- **What happened:** Nobody here can watch playback. Every master was checked as stills, contact sheets, crops at full size, md5s and decodes, and the reports said so.
- **The rule now:** Keep it that way. Never write "watched" or "looks fine in motion" for a film that was only looked at as frames.

**18. The contact-sheet script is one frame late.**
- **What happened:** With `t = (f + 0.1) / 24`, `contact_sheet.py` shows frame f+1.
- **The rule now:** Ask for `(f − 0.5) / 24` to get frame f, and confirm the index on a frame you know (one of the monochrome flashes) before trusting a sheet. The script itself is part of the handbook and is to be fixed on `main`.

## The machine and the files

**19. The work lived on the RAM disk, and a restart wiped it.**
- **What happened:**
  - **The disk filled:** the main disk filled, mostly with the session's own log (1.5 GB) and the subagents' logs (2.1 GB), until the agents had about 30 MB to work in.
  - **The work moved to the RAM disk:** everything moved to `/dev/shm`: master v2, the takes' work, the look-dev code, the review sheets, the style frames and master v3.
  - **The restart:** the container restarted between 20 and 24 December, and `/dev/shm` was cleared.
- **What was lost:**
  - the masters v2, v2.1 and v3 (the play copies had been sent to the author; the full-quality v3 `.mov` had not);
  - every review sheet and style frame;
  - the look-dev code that hadn't been committed.
- **What was recovered:**
  - The code was rebuilt from the session log on 24 December, by replaying every file write and edit in order (`tools/shade/lookdev/README.md` says how complete each file is).
  - The agents' briefs and reports were recovered too (`shade_pass/agents/`).
- **The rule now:**
  - Commit code as soon as it works, even on a branch, even mid-loop.
  - Send the full-quality master to the author as well as the play copy, or put it somewhere that survives the container, the same day it is made.
  - Treat `/dev/shm` and the scratchpad as gone at the next restart.

**20. Shared machines need hard limits in every brief.**
- **What happened:** Six agents shared 4 cores, 15 GB of RAM and a nearly full disk.
- **The rule now:** The shared brief (`shade_pass/BRIEF.md`) sets hard rules, and they held:
  - one folder per agent;
  - `TMPDIR` on the RAM disk;
  - `nice` and one or two ffmpeg threads;
  - at most about 60 full-size frames on disk at once;
  - no git;
  - never touch the master or another agent's folder.

  Write them into every multi-agent brief.

**21. A safety check refused an `rm` with variable paths.**
- **What happened:** `rm -rf "$S/$d"` was blocked.
- **The rule now:** Delete with literal paths, or with `${VAR:?}`, which fails safely when the variable is empty.
