# critique:C21:inspection_room

*Helper report, 2026-11-27 10:47 UTC*

## scores

**composition:** 6.5

**lighting:** 5.5

**materials:** 6

**set_dressing:** 6

**grounding_scale:** 6.5

**cast:** 5

**story_read:** 6.5

**technical:** 6.5

**pro_level:** False

## verdict

The match plate works for its job and is the best-built frame in the stage: a level, frontal evidence-display composition, the bench centred (x 150-1125), the bags a touch right of centre, a quiet block wall above for the type, and a straight cut that registers. Measured on the raw PNGs, phase correlation of gradient maps between match and void_stage bags gives a 0,0 px shift in the suitcase, duffel and handle windows. A 50/50 blend of the frames either side of 2.0 s in match_to_void.mp4 shows no doubling. Even the bright band under the bags carries across the cut. The bench top reads 108 / 164 / 95 graded (left of the case / between the bags / right of the duffel), and the void pool reads 86 / 141 / 80 at the same pixels. The pool's width matches the bench's.

The frame fails on one thing a match cut cannot survive: the suitcase changes value. Its front pocket grades 77 median (p90 103), a light grey nylon. In void_stage bags it is 29 (p90 50). In this stage's own empty, wide and two_shot it is 13-14. On the cut, the duffel holds (13 against 14), but the case drops about 1.5 stops and reads as a different, lighter bag turning black. The empty frame (same Ch 11 beat) and match even disagree with each other: in empty the duffel is the grey one (44) and the case the black one (13). Match reverses that. The cause looks like a frontal key on the case's +Y face, which only this camera sees. It contradicts the stage's single hard top light and the void's top pool.

Second, the luggage tag lies flat on the lid as a pale card, roughly 35x10 px at 1280. Its peak of 230 graded at (518, 272) is the brightest pixel in the frame, sitting at the registration point, and it does not exist in the void. It pops off at the cut.

Smaller faults in the plate:
- Cut fragments at the frame edges read as clutter, not place: the scanner monitor's back with a pale rim (x 0-75, y 255-480), the conveyor and tray (bottom-left), and a dark tray edge (x 680-965, y 690-720).
- The duffel's top edge (y about 378) runs inside the dado band (y 355-395).
- The bench top is a plain, even slab with no visible brushing.
- The plate is 1280x720, but the composite is mastered at 1920 and holds about 10 s under YES.

At the stage level nothing else has moved. Wide, overhead, tag, two_shot and empty are still the 06:14 regrades of round-5 renders. handbags.jpg (08:36) predates the code it is published against: at 62bdb11, CAMERAS["handbags"] already cheats Dawn to (1.75, -1.10) and uses pose bag_insert with OfficerA's hands behind him. The published frame still shows the headless lapelled torso and the hand hovering over the tote. All of r6's open faults therefore still show: the overhead's white hand, the near-white tag card, the cap fit and the flat scanner. enter and dawn_close, which SCRIPT_V2 cuts into the cold open right before match, are not published for review at all. Not pro level yet. The match is two small fixes away from being the strongest cut in the film.

## answers

Q1. Do the two silhouettes register against void_stage bags? Yes. I measured on the raw PNGs, not only the blend. Phase correlation of gradient magnitude gives (0, 0) px in all three windows: suitcase (x 400-600, y 200-510), duffel (590-970, 360-540) and handle (440-530, 205-260). Peak correlations are 0.44, 0.55 and 0.53. I also took a 50/50 blend of frames 1.90 s and 2.10 s from out/gfx/cut/match_to_void.mp4. Case outline, handle, wheels, duffel body and both strap loops coincide, with no doubling. Your 0.003 px vertex figure is consistent with that. What does not register is value and detail:
(a) The suitcase. Its front pocket grades 77 median (p90 103) in match, against 29 (p90 50) in void bags. The duffel holds (13 against 14). The case also grades 13-14 in this stage's empty, wide and two_shot. Match is the outlier: on the cut the case reads as a lighter grey bag going black, which undercuts "the same bags".
(b) The tag. It is a pale card lying on the lid, about 35x10 px at 1280, with a peak of 230 graded at (518, 272), the frame's brightest pixel. It is present in match and absent in void, so it blinks out at the exact point the eye is registering.
(c) The zip pulls hang differently: short pale tabs in match, long dark pulls in void. This is minor.

Q2. Is the wall quiet enough for the later YES composite while the room still reads? Quiet: yes, with margin. I confirm your numbers. Graded title box (x 420-860, y 30-200): median 39, p90 45, peak 50. The local high-pass (luminance minus a 5 px blur) stays within -2.3 / +2.9, so the mortar coursing never competes with the cream YES at about 235. In match_yes.png the word reads cleanly with nothing letter-like behind it. Do not darken the wall further. Its vertical profile is right as it stands: 27 at the top edge, 38-44 through the title rows and 46 peak behind the bags (y 270-330). That gives the bags a soft halo and the type a slightly darker field.
Does the room read? As an institutional room, yes: block coursing, the two-tone dado, chrome bench legs, the wall/floor junction and floor tiles. As an inspection room, only through what precedes it. The cut fragments at the edges (monitor back, conveyor, under-bench tray) are too small and too dark to say "scanner"; they read as clutter. That is acceptable, because the cold open reaches match through two_shot and dawn_close, and chapter 4 through enter and wide. Tidy the fragments rather than add identifiers.
For the composite (the lead's lane): YES's baseline sits about 22 px (at 720) above the case's handle top. That is tight but workable.

Q3 (the job and the cut). The straight cut is what the film's rule asks for: YES holds, no dissolve, no black. The wall drops out, the bench becomes the pool at nearly the same width and brightness, and the meaning lands: the same bags, now in the void. With the suitcase brought down to the room's own charcoal and the tag taken off for this camera, the cut would be seamless. As published, the case's value jump and the vanishing tag are the two things a viewer will notice at 1080.

## fixes

- **priority:** 1
  
  **camera:** match
  
  #### problem
  
  The suitcase reads light grey under this camera only. The front pocket grades 77 median (p90 103) against 29 in void_stage bags and 13-14 in this stage's empty, wide and two_shot. The duffel holds (13 against 14). The case's +Y face, which only this camera sees, is front-keyed against the stage's top-light logic. The likely sources are troffer_scanner_light (360 x 0.12 = 43 W at (1.2, 1.8), facing that face) and mon_spill (9 W off the scanner monitor toward the bench). Across the cut the case turns from grey to black.
  
  #### fix
  
  In apply_camera(), add `for n in ("troffer_scanner_light", "mon_spill"): o = bpy.data.objects.get(n); o.hide_render = (name == "match") if o else None` (written as a plain if-block). Neither fitting is in this frame. Re-render match with --nocast at 1280x720 and measure the case pocket (x 470-580, y 320-440). Target: 25-40 graded median, p90 at most 55. If it is still above 45, also hide 'scanner exit bounce' for match. If it is still high after that, the remaining light is diffuse fill on a val 0.9 material: give match a per-camera grade by multiplying the case material's HSV/value node by about 0.4 when name == "match", and restore it for the other cameras. Check afterwards that the case's left side panel (x 425-465) stays at least 8 levels below the wall behind it (x 360-412, currently 31) and that the handle and lid edge keep a top-light rim. Then re-run the 50/50 blend against void bags: the case should differ by no more than about 10 graded levels.
- **priority:** 1
  
  **camera:** match
  
  #### problem
  
  The luggage tag lies flat on the lid as a pale card, roughly 35x10 px. It peaks at 230 graded at (518, 272), the brightest pixel in the frame, at the registration point. It is absent from void_stage bags, so it pops off on the cut. Under the direct troffer the manila card grades near white anyway.
  
  #### fix
  
  In apply_camera(), hide the tag for this camera: `for o in bpy.data.objects: if o.name.startswith("luggage_tag"): o.hide_render = (name == "match")`. Include the twine and the ring; print the names the tag builder creates in inspection_room_set.luggage_tag() and cover them all. Restore them for the other cameras, so the tag close-up, wide and empty keep it. Check: the 99th percentile in the case-top window (x 440-600, y 250-300) is at or below 150 graded. If the lead would rather keep the tag across the cut, it has to be added to void_stage instead, at the same value. That is not this stage's file, so flag it in the reply.
- **priority:** 2
  
  **camera:** handbags, overhead, wide, two_shot, tag, empty (and the unpublished enter, dawn_close)
  
  #### problem
  
  The stage's published frames are stale against the code at 62bdb11. handbags.jpg (08:36) still shows the headless lapelled torso and OfficerA's hand hovering over the tote. In the code, CAMERAS['handbags'] already cheats Dawn to (1.75, -1.10) and pose bag_insert puts OfficerA's hands behind him. The other five frames are the 06:14 regrades of round-5 renders: white hand in the overhead, near-white tag card, caps, flat scanner. SCRIPT_V2 cuts enter and dawn_close into the cold open directly before match, but neither is in frames/graded/inspection_room/.
  
  #### fix
  
  Re-render and publish handbags, overhead, wide, two_shot, tag and empty, plus enter and dawn_close, with shoot.py at --res 1280x720 --spp 64. Run regrade_frames.sh. Then run r6's checks on the new frames: no figure crossing the handbags frame's top edge, no hand above the tote, the bench top near 45-65 graded in handbags, cap bands seated all round, the duffel opening darker than its outside, the tag card buff with R clearly above B, and the scanner's right side above 10 graded. Without these frames the stage cannot score above its round-6 level, however good the match is.
- **priority:** 3
  
  **camera:** match
  
  #### problem
  
  The plate is 1280x720, but the composite and the cut are mastered at 1920x1080. This frame holds about 10 s under YES in the cold open and is the film's last cut, so a 1.5x upscale softens the case's zips and the duffel's folds exactly where the eye rests.
  
  #### fix
  
  Render match at --res 1920x1080 --spp 64 (and ask void_stage for bags at 1920x1080 too). The cameras keep their sensor fit and lens, so the registration holds. Verify by repeating the gradient phase correlation at 1920 (expect a 0,0 shift) before the lead re-composites.
- **priority:** 3
  
  **camera:** match
  
  #### problem
  
  Cut fragments at the frame edges read as clutter, not place. (1) The scanner monitor's back is a dark panel with a pale rim at x 0-75, y 255-480, which reads like a doorway. (2) A dark tray edge sits at the bottom centre, x 680-965, y 690-720, cut by the frame's bottom edge. By projection it is the under-bench shelf_tray (scale 2.0 at (-0.42, 0.02, 0.27)) or the bench shelf's far edge. (3) The conveyor and tray sit in the bottom-left corner.
  
  #### fix
  
  Confirm what (2) is by hiding shelf_tray, then bench_shelf, for a --nocast test render. Hide whichever it is when name == "match" (the camera is locked for registration, so do not reframe). Hide the scanner monitor's housing and bezel parts for match, or darken their rim, so that x 0-75 has nothing above about 12 graded. Keep the conveyor at the bottom-left: it is dark (median 16) and gives depth. Check that the frame's bottom row and side columns hold no shape with an edge brighter than about 30 graded.
- **priority:** 4
  
  **camera:** match
  
  #### problem
  
  The duffel's top silhouette (y about 375-385) runs inside the front wall's dado band (y 355-395, a darker band over a lighter line). The bag's top edge and the band run parallel and nearly coincide, which weakens the duffel's outline at its most important edge on the cut.
  
  #### fix
  
  The front wall is wild in wide and empty, so for match only move the front wall's rail_f and the dado paint split down by about 0.25 m, from about 1.06 m to about 0.81 m. They then project behind the bags' bodies (about row 430) rather than along the duffel's top. Do it as a camera-only z offset on rail_f and cove_f, with a matching shift of the dado value split in the front wall's material, toggled in apply_camera(). Check that no horizontal line runs within 10 px of the duffel's top edge.
