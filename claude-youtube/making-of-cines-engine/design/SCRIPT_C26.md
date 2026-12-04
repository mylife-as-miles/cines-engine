# How We Make Films with Claude: added chapter 26, "Motion graphics"

An added chapter for the explainer by Osita Miles (they/them), made with Claude. The author asked for it on 4 December 2026, during the build: "And also how the motion graphics section works... I want to teach people how my cines engine work and even how to make their own". 211 spoken words in 16 lines. Narrator: Gemini TTS, voice Leda, like the rest. The lines for the voice are in `audio/vo/script_C26.json`. Every spoken fact comes from `research/10_motion_graphics.md` (the SOURCES list maps each claim to its section), and each was checked again in the repository itself with `git show` (see "Fact check" at the end).

**Where it plays.** After the series chapter (`design/SCRIPT_C25.md`), before the style chapter (`design/SCRIPT_C27.md`) and chapter 17 (How Claude listens and makes sound). The number 26 is the chapter's id, not its place in the running order.

**How to read it.** As in `design/SCRIPT.md`. Each spoken line has its id, the same id as in `audio/vo/script_C26.json`. *(slow)* marks a line read at speed 0.92. Under each line, SCREEN says what we see and where the real material lives, for the edit. Paths are not text to print.

**Short names in the SCREEN notes.**

- `MG/` = `motion-graphics/` on `origin/main`. Its only file is `MG/README.md`.
- `K/` = the handbook's page, `.claude/skills/cines-engine/references/motion-graphics.md` on `origin/main` (106 lines). Its template and renderer: `.claude/skills/cines-engine/assets/gfx_template.html` and `.claude/skills/cines-engine/scripts/canvas_render.js`.
- `P/` = `claude-youtube/prize-that-became-a-prison/` on the branch `origin/ccr-1ecbd2a4-3qp65v` (tip `47a49e82`, not merged). Read with `git show origin/ccr-1ecbd2a4-3qp65v:<path>`. Never check it out.
- `X/` = `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/motion-graphics/`: stills and a two-second clip the research rendered for free from the template and the branch's code. A scratch folder that a reboot can clear; `research/10` §5.2 says how to render them again.

**Rules the screen keeps in this chapter** (from `research/10` §5.3 and the author's rules for the whole video).

- **Be honest about size.** On main this studio is one README and a method in the handbook. No job folder exists on any branch. The template stills below carry the template's placeholder copy ("Product", "The tagline") with route stops like the ad's: they are not the ad, and nothing on screen may say they are.
- **The ad the method came from** has no folder, footage or plan in the repository, so nothing of it can be shown. Its name stays out of the voice. It may appear once as naming text if the author agrees (note 4).
- **The prize documentary is about a real person.** From its branch, show only the rendered route graphic (`X/stills/prize_route_leg1_5s.png`: a Pacific arc, CHICAGO and HONG KONG, "9 DAYS" in cyan) and the eight review scores as numbers. Never: names, `P/gfx/typetest.html` or its renders, family photographs, news footage, documents, the review log's text (it names people).
- Agents and reviewers are small Claude Code windows, never faces. The author is never drawn: Osita's choices land on the empty director's chair (`MK.chair`) or as a cursor tap. Text on screen is 48 px or more.
- As everywhere in the film: no source credits, citation tags or file paths as captions. A tool's name is naming text and may be printed.

---

## 26. Motion graphics

*Plays after the series chapter, before the style chapter · 211 words · about 1.4 min*

- **C26_01** The last of the six studios is Motion Graphics.  
  SCREEN: The row of six door icons; five are already lit from the chapters before. The Motion Graphics door lights last.
- **C26_02** It makes the words on the picture: labels, captions, data cards, end cards and small print.  
  SCREEN: `X/stills/sheet_template_modes.jpg`, the template's five modes, each lighting as it is named: supers (`X/stills/supers_3.png`), captions (`X/stills/subs_3.png`), the title card (`X/stills/title_3.png`), the end card (`X/stills/endcard_3.png`), the notice card (`X/stills/notice_3.png`). Placeholder copy only.
- **C26_03** Honestly, on the main line it's one README, plus a method in the handbook.  
  SCREEN: Behind the door, a near-empty room: one sheet of paper on the floor (`MG/README.md`, its first line "Motion Graphics" readable). The handbook (`MK.book`) opens at its page beside it (K/, 106 lines).
- **C26_04** That method was learned from one eighty-four-second ad, which isn't in the repository.  
  SCREEN: `MK.withheld` (frosted padlock card): "one ad · 84 s". No frame, logo or name of the ad (note 4).
- **C26_05** One plan file holds every word and every timing.  
  SCREEN: A JSON page builds line by line, the shape of K/'s example plan: `"fps": 24`, `"total": 84.375`, one super with its `in` and `out`. Two arrows leave it: one to a graphics page, one to the mix.
- **C26_06** Voice first: captions are timed from the measured speech, and a label lands with its word.  
  SCREEN: A take's waveform; a bracket marks where speech starts and stops (chip: speech span, K/ line 30). A caption bar snaps to the bracket, not to the line's slot. Then a super (the template's "Representative flowline" chip from `X/stills/composite_supers_subs_on_gradient.png`) lands on the waveform at the word "flowline".
- **C26_07** A web page draws any frame at any moment, on a see-through background.  
  SCREEN: A code line from the template: `window.draw(mode, t)`. A time slider scrubs: the supers on a checkerboard (transparency) jump to each moment, back and forth (from `X/clip/supers_0-2s_alpha.mov`).
- **C26_08** The renderer keeps it see-through, and it's laid over the footage, frame for frame.  
  SCREEN: Typed: `node scripts/canvas_render.js ...` (K/), then `ffmpeg ... overlay=format=auto:eof_action=pass,split[c][s]` (the line from K/, shortened). The checkerboard clip slides onto colour: `X/clip/supers_0-2s_over_colour.mp4`. The `split` forks into two files: `_subtitled` and `_clean`.
- **C26_09** Every number on screen carries its source. A notice card goes out exactly as approved.  
  SCREEN: A data card (drawn in the template's style) with a number and, under it, a small source line (K/ line 73; placeholder words, not the ad's). Then `X/stills/notice_3.png`: a cursor tap from the empty chair approves it, and a padlock locks the wording.
- **C26_10** One lesson from that ad: an upscaler rewrote the text on screen.  
  SCREEN: Big type: 1,000 ppm. A drawn upscaler box passes over it; it comes out 1.000 ppn (the handbook's own example, `.claude/skills/cines-engine/references/ai-film.md` line 103). The two wrong characters flash.
- **C26_11** So upscale first, and put the words on last.  
  SCREEN: Two layers stack in order: the picture goes through the upscaler alone, then the text layer drops on top, crisp: 1,000 ppm.
- **C26_12** So far, its only use is the Blender documentary's graphics, on a branch.  
  SCREEN: Chapter 3's branch drawing, small: one side branch that has not joined main. On it, `X/stills/prize_route_leg1_5s.png` (the route graphic only: CHICAGO, HONG KONG, 9 DAYS). Nothing else from that film.
- **C26_13** Eight fresh reviewers scored eight reels. The best got seven point seven; the bar was eight point five.  
  SCREEN: Eight small Claude Code windows in a row, each seeing only its own reel. A line of scores rises under a dashed bar at 8.5: 6.4 · 7.0 · 7.5 · 7.2 · 7.2 · 7.7 · 7.5 · 7.3 (reels 2 to 9, `P/design/reviews/GFX_REVIEW_01.md`; show the numbers only). The 7.7 lights. No reel passes.
- **C26_14** To make your own: write the plan, record the voice, and time the captions from it.  
  SCREEN: The handbook page ticks its first rows: plan · voice · captions from speech.
- **C26_15** Draw each frame from the plan, and check it at phone size over the real footage.  
  SCREEN: Next rows tick: draw(mode, t) · phone-size check. Beside the page, `X/stills/composite_supers_subs_on_gradient.png` shrinks to a phone outline and stays readable.
- **C26_16** *(slow)* Copy this: upscale first, words last.  
  SCREEN: `MK.copyCard`: "Upscale first. Words last." over the crisp 1,000 ppm.

---

## Length

Estimated the way `design/SCRIPT.md` does: 2.7 spoken words a second (a line at speed 0.92 takes longer), plus the pauses in `script_C26.json` (0.25 s within a thought, 0.5 s between thoughts, 1.0 s on the last line).

| # | Chapter | Words | Lines | Speech | With pauses |
| ---: | --- | ---: | ---: | ---: | ---: |
| 26 | Motion graphics | 211 | 16 | 1:18 | 1:25 |

At Leda's measured pace (2.46 words a second) it runs nearer 1:32. If it must be shorter, cut C26_09 first (claims and notice cards), then C26_15. That leaves 180 words.

## PRONUNCIATION

No line carries a "say" yet. Listen for these first.

| Word | Should sound like | Fed to Gemini as | Sure? |
| --- | --- | --- | --- |
| README | READ-mee | README | **Check.** It may be spelled out letter by letter. If so, add "say" to C26_03 with "read-me file" |
| eighty-four-second | as written | eighty-four-second | Yes |
| upscaler | UP-scale-er | upscaler | Yes |
| see-through | as written | see-through | Yes |
| seven point seven, eight point five | as written | as written | Yes |

Numbers are written as words. Whisper may hear "84-second", "7.7", "8.5". Anchor shots on the heard spelling, as `audio/vo/WORDS_DIFF.md` does.

Kept out of the voice: the ad's name, ffmpeg, Playwright, QuickTime RLE, the alpha format, the plan's field names, the 1,000 ppm example (on screen only), and everything about the documentary's subject.

## SOURCES

Claim → section of `research/10_motion_graphics.md`, then the file it was checked against.

- **C26_01.** Six studios, Motion Graphics among them: §1.1; `README.md` at the repository root and chapter 3 (C03_02).
- **C26_02.** "Product launches, ads and explainers: supers, captions, route and progress bars, data cards, product titles, end cards and disclaimers": `MG/README.md`; §1.1.
- **C26_03.** `MG/README.md` is the only file under `motion-graphics/` on any branch; no job folder exists: §1.1, §1.3. The method: K/ (106 lines), from commit ddc72309 (19 Nov).
- **C26_04.** "The method comes from the FloWell ad (oil-field flow assurance, 84 s, 2026)": K/ line 3. No folder, footage or plan on any branch: §1.2.
- **C26_05.** "Every timing and every word lives in one JSON plan (`design/plan.json`), read by the graphics pages ... and the mix script": K/ line 13; §2.2.
- **C26_06.** "captions take their in and out from the speech, not from the line's slot"; "a super lands with the noun it names": K/ lines 30 and 31; §2.3.
- **C26_07.** "Each mode draws one frame at time `t` on a transparent 1920×1080 canvas (`window.draw(mode, t)`)": K/ line 37; §2.4.
- **C26_08.** "overlays render as `.mov` with alpha (QuickTime RLE)": K/ line 47; the `setpts`, `overlay ... eof_action=pass` and `split` graph: K/ lines 54 to 57; §2.5, §2.6.
- **C26_09.** "Every number on screen has a source line on the same card"; the notice card "word for word as approved": K/ lines 73 and 76; §2.8.
- **C26_10, C26_11.** "a FloWell upscale turned '1,000 ppm' into '1.000 ppn'": `.claude/skills/cines-engine/references/ai-film.md` line 103. "Upscale or enhance the clean picture before graphics go on": K/ line 84; §2.10.
- **C26_12.** The only use: the graphics lane of the prize documentary, on `origin/ccr-1ecbd2a4-3qp65v`, not merged: §1.3, §3.1. Its pages render with the handbook's `canvas_render.js`: §3.2.
- **C26_13.** One fresh reviewer a reel, "each seeing nothing before", reels 2 to 9 at 6.4, 7.0, 7.5, 7.2, 7.2, 7.7, 7.5, 7.3, all "fail" against 8.5: §3.3; `P/design/reviews/GFX_REVIEW_01.md`.
- **C26_14 to C26_16.** The make-your-own steps: §6 steps 3, 4, 5, 6, 10.

## Notes and things to confirm

1. **The clock.** 211 words, a little over the 200 asked for. Cuts under Length.
2. **Speed.** C26_16 carries speed 0.92. The Gemini tool does not read the field.
3. **The voice in this studio is generated.** K/ voices an ad with ElevenLabs and auditions two or three voices. C26_06 says only "Voice first", which holds for any voice.
4. **The ad's name.** FloWell is named in the handbook on main, but it was a client job, and nothing else of it is in the repository. The script keeps the name out of the voice and off the screen. If the author agrees, C26_04's card can read "FloWell · 84 s".
5. **What was left out about the documentary's graphics.** Before the fresh reviews, an editorial review that the author passed on scored the first preview 8.5 (`P/design/reviews/GFX_REVIEW_01.md`, review 01). It is not a fresh review, so C26_13 does not count it. On 28 November the author also rejected the first story type ("It's boring") and chose a new one from a type test ("And I love this"): `P/design/DECISIONS.md`. That type test must never be shown, so the beat is not in the voice. It can come back as one line with only the empty chair on screen: "Osita called one type look boring, and loved the one that replaced it." (13 words).
6. **Osita's own films use no labels.** The documentary's decisions say "On-screen labels: None, ever" (`P/design/DECISIONS.md`), while the handbook's client ads put a source line on every number. Both are true; they are different kinds of film. Not in the voice.
7. **Left out to save words**, all in `research/10`: the music and mix for ads (−14 LUFS, the effects bed 9 dB down: §2.7), the text-repair mask recipe (§2.10), the delivery settings (§2.11), and the design rules (§2.12).

## Fact check (4 December 2026)

A second pass read `MG/README.md`, K/ and `ai-film.md` on `origin/main`, and `P/design/reviews/GFX_REVIEW_01.md` and `P/design/DECISIONS.md` on the branch, and looked at the stills and the composite named above.

- **Held as written:** one README on main; the 84 s ad and that nothing of it is committed; one JSON plan read by the pages and the mix; speech spans set the captions; a super lands with its noun; `window.draw(mode, t)` on a transparent 1920×1080 canvas; `.mov` with alpha; the `overlay` and `split` graph; source lines; the notice card word for word; 1,000 ppm to 1.000 ppn; upscale before graphics; eight fresh reviewers, reels 2 to 9, the eight scores, the 8.5 bar, none passed, best 7.7.
- **Changed from the draft:** "an upscaler rewrote the numbers" became "rewrote the text on screen" (the example changes a unit and a separator, not only a number). The type-look beat moved to note 5 to keep under the word target and away from the type test.
- **Checked and kept off screen:** the review log names people from the case (its first table quotes them), so only its scores are shown.
