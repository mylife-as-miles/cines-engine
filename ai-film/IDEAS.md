# AI Film: ideas saved for later films

Ideas the author wants kept for another film, with what was learned and where the work is.

## The illustrated look (from *My Name Is Oren*, 2026-11-30)

**The idea.** Make a film in a hand-drawn illustrated style: confident black ink outlines, flat painted planes with hard-edged shadow shapes, halftone dots in the shadows, a violet-blue rim on the figures, violet and deep-blue shade (never grey), one warm light source glowing in each place. It came from nine illustrated portraits the author shared, combined into one style, and was pushed toward *Arcane* and the Spider-Verse films (studied in words only, never fed to a generator).

**Parked for *My Name Is Oren*.** The author: "save this idea for another film"; *My Name Is Oren* continues in live action.

**How to make it (what worked).**
1. Character sheets, places and props drawn in the style with Seedream 5.0 Pro, each from the film's approved photographic sheet as the layout truth plus the six style references (`my-name-is-oren/prompts/refs/RESTYLE_*.txt`, `CHAR_*_style_v1.txt`, `PROP_carrier-bag_style_v1.txt`).
2. A free finish on every still: `my-name-is-oren/tools/sheet_edit.py --style` (violet shade, halftone, the frame-right rim on figures); for places `--style --scene --rim`. The author chose this finish over a painterly pass (`tools/paint_edit.py`) and over a bolder regenerated v3.
3. Places: a low late-autumn sun with coloured shade, haze and street life made them stop looking "boring" (`my-name-is-oren/design/STYLE_STUDY_environments.md`). Describe each place left to right exactly as it is, or the generator rebuilds it (lesson 71).
4. A shot starts as a still: a film frame redrawn from the illustrated sheets, places and props (2.5 credits), cleaned and finished free, then animated with MAGI-2 in first-frame mode. The 4 s test held the drawing in every frame, the framing to 0.1 %, and the small actions on time (`out/takes/XFORM_Q13cw_anim_t1.mp4`).

**What did not work.** Restyling the live-action cut by giving MAGI-2 the footage as a video reference: it matched every shot and cut within a frame, but the author found it looked bad (`out/takes/RESTYLE_first30_t1.mp4`). A test with the sheets and a written shot list only, no footage, was run next (`prompts/sent/RESTYLE_first30_noVideo_t1.txt`).

**Files.** Boards: `my-name-is-oren/design/boards/STYLE_pack_v1.jpg`, `ENV_style_v2_charedit_compare.jpg`, `XFORM_Q13cw_t1.jpg`. Lessons 67–73 in `my-name-is-oren/LESSONS.md`.
