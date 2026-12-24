# fix_catch_2722

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

Read /dev/shm/mw/BRIEF.md first and follow all of it (especially the machine rules: write only under /dev/shm/mw/fix_catch/, TMPDIR=/dev/shm/tmp, no git, nothing on the main disk).

Your job: the catching palm at frame 2722, in "Second heel hook and catch" (frames 2720–2725; look at 2712–2732 for context). A review of the cleanup pass found: "the catching palm at 2722 is clean but flatter than the frames around it, a flat vector style with zigzag shading" — it does not match the drawings next to it. The author: "fix the catching palm at 2722 too".

Precedent on this film: the grip at 450–455 had a frame (452) with no clean drawing at all (the take's in-between was a morph and the cleanup pass had painted flat hands over it); it was fixed by holding the clean neighbouring drawing one frame longer, keeping the hit on its original frame so the sound stays in sync.

Do this:
1. Study 2712–2732 in master v2 at full size, and the original take frames for the same moment (take A2; map them as the brief explains and confirm by image difference). Work out exactly which frames carry the flat palm and what the take drew there.
2. Choose the fix that reads best at full size and keeps the action's timing (the catch must land on the frame it lands on now): e.g. restore the take's own palm for that region, matched to the cleanup pass's line weight and colour; or redraw the palm in code to match the neighbouring drawings' shading and line weight; or a hold of a clean neighbour. The palm must stay attached to its arm and read as the same hand as the frames around it. No neural or generative model.
3. Deliver `/dev/shm/mw/fix_catch/fix_catch.py` exposing `FRAMES` (sorted list of the frame indices it changes) and `apply(idx, rgb)` (rgb: uint8 1080×1920×3 RGB from frames.read; returns the fixed frame; frames outside FRAMES untouched), loading any assets from its own folder; deterministic.
4. Look at the result enlarged: before|after of 2716–2728 (full frame ~640 px) and the hand at full size for every changed frame and its neighbours. Iterate until it matches. Save the sheets as JPG in your folder.

Final answer (short, plain): the frames changed, which fix you chose and why, what you checked, the paths of the module and the sheets, and anything still weak.

---

## The agent's report

I fixed the catching palm by redrawing it in code on frame 2722 only. Every point in the Director's notes is done, and only 2722 changes.

**Frames changed:** `FRAMES = [2722]`. I ran the module over 2712–2732 and only 2722 changed. Running it twice gave identical output. The flat palm with zigzag shading is only on 2722: 2721 is a motion smear, and 2723 is a new composition with the take's own painterly hand.

**Which fix and why:**
- **Restoring the take's palm was not possible.** 2722 maps to take A2 frame 561, which I confirmed by image difference. Frame 561 has no clean hand, only an orange smudge next to the sneaker.
- **Holding a neighbour frame would break the catch.** Holding 2721 shows only the smear and loses the palm. Holding 2723 makes the catch land one frame early.
- **So I redrew the palm in code.** It has the same position, size and pose as before. The silhouette is hand-drawn curves with smooth, rounded fingertips and one even ink line. Shading is one flat palm shadow plus soft form shadows on the fingers, in the same skin and shadow colours as 2723–2724.
- **Cleanup around the hand:** the orange smudge around it is replaced with sky. The stray light arc that crossed the palm, the circle on the heel and the drip under it are all removed. The thumb outline is closed. The navy sleeve now reaches up to the heel, so the hand meets the arm with no gap. The dark effect arc below the heel is extended up to the hand's edge.
- **Timing:** the catch still lands on 2722.
- **Method:** all in code with OpenCV/numpy, with no neural or generative model. The randomness is seeded with drawing_id 2722.

**What I checked (stills only; nobody here can watch playback):**
- Before|after of 2716–2728, full frame.
- 2722 at full size before|after, plus 1× and 2× zooms of the heel, thumb and sky.
- Hand crops of 2720–2725.
- **Colour:** skin on 2722 averages (179,116,92), against (184,117,90) on 2723 and (187,120,92) on 2724, so it should not pop. Frame brightness rises steadily from 2721 through 2722 to 2723.
- **Size:** the hand's size and position on 2722 are unchanged.
- **Attachment:** on 2722 the heel meets the navy sleeve with no gap. On 2723–2725 the hands are the take's own drawing; I left them untouched and they are attached.

**Files (all in `/dev/shm/mw/fix_catch/`):**
- Module: `/dev/shm/mw/fix_catch/fix_catch.py` (`FRAMES`, `apply(idx, rgb)`). It loads `/dev/shm/mw/fix_catch/catch_2722_patch.png` from its own folder.
- Builder: `/dev/shm/mw/fix_catch/build_patch.py` (`python3 -I build_patch.py --fresh` regenerates the patch from master v2).
- Sheets:
  - `/dev/shm/mw/fix_catch/sheet_before_after_2716_2728.jpg`
  - `/dev/shm/mw/fix_catch/hand_2722_before_after_fullsize.jpg`
  - `/dev/shm/mw/fix_catch/sheet_hand_2720_2725.jpg`
  - `/dev/shm/mw/fix_catch/hand_full_2720.jpg` through `/dev/shm/mw/fix_catch/hand_full_2725.jpg`
  - `/dev/shm/mw/fix_catch/style_cmp.jpg` (2723 | new palm | 2724)

**Still weak or worth knowing:**
- The patch is a fixed overlay built from unprocessed master v2 frame 2722. Apply it before any other pass that touches 2722, or rebuild it if the source changes.
- The thumb is still a broad wedge; that shape comes from the original design.
- The new palm is cleaner cel shading than the painterly 2723. It sits close to 2724's style.
- The navy sleeve now reaches about 10–40 px higher under the heel.
- The effect arcs that used to cross the palm now pass behind it.
- The repainted sky left of the hand is slightly softer than the sky elsewhere in the frame.

I deleted my own large working arrays to free /dev/shm. Nothing new to save to memory.
