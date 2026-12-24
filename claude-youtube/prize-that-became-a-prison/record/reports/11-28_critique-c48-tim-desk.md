# critique:C48:tim_desk

*Helper report, 2026-11-28 05:43 UTC*

## scores

**composition:** 5

**lighting:** 5

**materials:** 6

**set_dressing:** 6

**grounding_scale:** 6

**cast:** 5

**story_read:** 5

**technical:** 6

**pro_level:** False

## verdict

This is a real step forward from r1. The warm light now survives the grade on two of the three frames. On the graded desk frame the pad measures R-B +44 (hue 17), and on the overhead the sheet measures +33 with 96% of lit pixels warm. The set is carefully built: worn five-board oak top, 43 filed envelopes in a card tray, a banded airmail bundle, a ruled pad with wire glasses, a blue-grey mug, slatted blinds throwing street-light stripes, contact shadows everywhere. It still would not sit in a fern film.

The camera this stage leans on most is `window`. The EDL uses it three times (01-07b, 07-06, 09-12: 17.3 s, against 12.3 s for `desk` and 5.8 s for `letters`), and it fails the stage's one job. The brightest large area in it is the cool blinds, not the lamp's pool: of pixels above luminance 60, only 21% are warm. The blinds region carries 42% of all the frame's light; the desk top carries 11%. Tim's head measures R-B -12, a cool grey back with the pool falling beyond him on the desk. The frame also repeats the family home's double-hung window with blinds (home/blinds), so it reads as the same house rather than as a distinct warm room.

`desk` has a warm pool, but Tim's face reads mauve rather than lamplit: graded hue 358, G equal to B. The desk camera's lamp override is (1.0, 0.195, 0.013), close to red, and the grade's cool shadows tip it into magenta. The writing hand is a four-finger claw over the page and does not rest on it. The left hand lies hyperextended and splayed. A hot laptop edge slashes the lower-left corner, the framed picture is cut by the top edge, and 31.6% of the frame is below 8/255.

`letters` is the weakest composition. A pure-black off-desk band fills the right 14% (mean luminance 3), the lamp is a cut black blob at the top left, and the letter tray (the one object that says "years") is cut by the top edge. The opened trifold reply reads as a thick blank board with a drop shadow, with no creases visible from straight down. Its two window envelopes read as plain cards. The bundle's pale band reads as a twig lying on top. A hard 2 px black line about 225 px long runs across the reply envelopes like a stray wire.

Technically clean: no clipping (no channel above 245 in any graded frame), noise-free, no text anywhere. The blacks are heavy in `desk` (55% of pixels under 16) and `letters` (23.5% under 8).

## answers

Q1, does Tim's grip read as writing? Not yet. It reads as a hand holding a pen over the page, not one writing on it. Good: the nib really does touch the pad (the hand_pen ray cast works), and the barrel leans back toward his shoulder. The problems, seen from the `desk` camera:

- All four fingers hang in the same downward curl, with gaps between them, like a claw.
- The barrel sticks up past the thumb tip instead of lying in the web between thumb and index.
- Nothing of the hand rests on the paper. The hand's shadow lies apart from the fingertips, so the heel and little-finger edge float. A writing hand is anchored on its little-finger edge, with ring and little fingers tucked into the palm.
- At 53 degrees and seen from this angle, the pen looks close to vertical, like a dart.
- The left hand makes it worse. CURLS "L" are negative (-12, -12, -6), so its fingers are bent backwards, straight and splayed on the sheet: a mannequin's hand, against the brief's 12-20 degree curl.

Q2, does the correspondence read as a history of letters? Only partly. In `letters` the history signals are:

- The tray of 43 envelopes, which is the best idea but sits cut off at the top edge, in shadow.
- The airmail bundle, whose pale band reads as a stick.

Everything else in the correspondence corner reads as one uniform cream stock:

- The unfolded reply (`reply_letter`, the trifold) shows no crease from overhead, because its raised outer panels just make it look like a thick board.
- `reply_env_a` and `reply_env_b` show no window and no flap: blank cards.

There is no variety of age, stock, size or colour across the pile, so nothing says twelve years. In `window` the pile is small, and the spiral notebook and the loose sheets read as a desk, not an archive. In `desk` the correspondence is barely present (only a small stack behind the pad), although the stage docstring promises "the letters soft in the foreground". The foreground there is the laptop and the mug instead.

Q3, does the `window` angle keep him within a warm pool distinct from the other interiors? No. Measured on the graded frame:

- Lit pixels (luminance above 60) are 21% warm and 79% cool or neutral.
- The blinds region gives 42% of the frame's light at mean luminance 81. The lamp-lit desk top gives 11% at mean 66.
- Tim's head is R-B -12, luminance 48. The bare bulb is the only hot warm point.

The cause is TRIMS["window"]: room_fill x9.0 and night_glow x3.0. The ceiling fill lights the upward-facing room-side faces of the 31-degree slats, so the blinds glow like an overcast day rather than night. The pool lies on the desk in front of him, while his back, head and shoulders are lit by the cool fill. Against the other interiors: hotel_room frames run 55-79% warm and chicago_night/wide 87%. The home stage is about 0% warm and uses the same double-hung window with blinds, which this frame most resembles. The window angle currently matches the cold family home, not a warm island. The high camera (z 2.09, lens 22) adds to this: it spends the left third on an empty dark wall and bookcase, puts Tim's head tangent to the laptop screen, and cuts a file box in the lower-right corner.

The stage scores are in "scores". The highest-priority structural fix is fix 1: relight `window` so the lamp pool, not the blinds, is the brightest and warmest large area, and Tim sits inside it.

## fixes

- **priority:** 1
  
  **camera:** window
  
  #### problem
  
  The stage's main camera (17.3 s in the EDL) reads cool: 79% of lit pixels are cool or neutral, the blinds carry 42% of the frame's light against 11% for the desk pool, and Tim's head is R-B -12. The cool ceiling fill (room_fill x9) lights the upward-facing slat faces, so the window reads as daylight.
  
  #### fix
  
  In tim_desk.py TRIMS['window']:
  - Set room_fill 9.0 to about 2.5 and night_glow 3.0 to about 1.0.
  - Light-link room_fill so it does not reach the blinds: after lights(), give room_fill a receiver collection, or set light_linking.blocker on a collection holding the 'blind0' and 'blind1' slat objects (children of 'window_wall'). The slats should then read dark, with only the gaps glowing faint blue from the 'night' backdrop.
  - Keep lamp_spill x3 so the slats nearest the lamp catch warm.
  - Put Tim inside the pool: add a light-linked warm rim (st.area with st.WARM, about 0.15 x 0.15 m, near the lamp head at the bulb's height, receivers = Tim's meshes only, like tim_bounce) aimed at the back of his head, his right ear and his right shoulder, so they pick up a warm edge.
  - Re-expose with CAMERAS['window'] exposure if needed.
  - Accept when, on the graded frame: at least 55% of pixels above luminance 60 are warm (R-B > 10); the blinds region (x 790-1400, y 0-560) holds no more than 25% of total luminance; Tim's head and shoulder rim measure R-B of at least +15; the desk-top pool is the brightest large area in frame.
- **priority:** 2
  
  **camera:** window
  
  #### problem
  
  The angle is high and wide. The left third is an empty dark wall and bookcase, Tim is a small grey back whose head overlaps the laptop screen's edge (a tangent), a file box is cut in the lower-right corner, and the frame shares the home stage's window composition.
  
  #### fix
  
  Bring CAMERAS['window'] down and in, as its own docstring says ('low'):
  - loc z 2.09 to about 1.45; loc x/y about 0.3 m closer (about (-1.45, 1.35, 1.45)); lens 22 to 27.
  - Aim at the lamp head rather than (0.10, -0.25, 0.83), so Tim's head and shoulders sit as a silhouette against the lit desk top and the lamp.
  - Check that his head clears the laptop screen by at least 40 px (move LAPTOP x +0.05 if needed).
  - Let filebox_a/b either sit fully in frame or leave it.
  - Once fix 1 has darkened the blinds, they become a striped dark backing rather than the subject.
  - Keep final_res 1920x1080.
- **priority:** 3
  
  **camera:** letters
  
  #### problem
  
  The overhead's right 14% is the black floor beyond the desk edge (x -0.70; luminance 3). The lamp is a cut black blob at the top left. The letter tray, the strongest 'years of letters' object, is cut by the top edge.
  
  #### fix
  
  The frame is 1.116 m wide at lens 100 and z 3.1, centred on x -0.30, so it runs to x -0.86, past the desk edge.
  - Move the correspondence 0.10-0.12 m toward +X in papers(): reply_env_a -0.635 to -0.52, reply_env_b -0.6 to -0.49, reply_letter -0.47 to -0.36, bundle -0.54 to -0.43, letter_tray (-0.54, -0.245) to (-0.44, -0.20).
  - Re-centre CAMERAS['letters'] loc/aim at x -0.24, y -0.03, lens 105, so the right edge falls inside the desk (about -0.73 to -0.69: check that no floor shows) and the tray sits whole at the top.
  - If the lamp head still enters the frame, show it whole as a deliberate dark wedge with its lit rim, or crop it out entirely; do not leave a half shade at the edge.
  - Accept when, on the graded frame, fewer than 8% of pixels are below 8/255.
- **priority:** 4
  
  **camera:** letters
  
  #### problem
  
  The correspondence does not read as a history. The unfolded trifold reply reads as a thick blank board with a drop shadow. The window envelopes read as blank cards. Every paper is the same cream stock. The bundle's band reads as a twig.
  
  #### fix
  
  In tim_desk_paper.py and tim_desk_mats.py:
  - Trifold: lower the panel lift in trifold_shape up=(14, 10) to about (5, 4), so it stops casting a slab shadow, and make the creases visible from above: put a 1.5 mm darker, rougher crease band in the paper material, and raise the crease ridge 0.0007 to 0.0012.
  - Window envelopes: give them their glassine window as a slightly darker, glossier blank rectangle (no lines), so they read as official replies.
  - Age variety, wherever the letters show: give the bundle, the loose pile and the 43 tray envelopes 3-4 stocks. Older ones are yellow-grey and soft-cornered with a darker edge wear; newer ones crisp white; add 3-4 larger C5 brown manila envelopes.
  - Blank stamps: add a perforated-edged blank coloured stamp rectangle (one flat colour, no glyphs, no cancellation lines) on some airmail fronts.
  - Bundle band: make it read as rubber (deep red-brown, value about 0.08, roughness 0.6), or replace it with a string tied in a cross that wraps the stack's edges, so it does not read as a stick lying on top.
  - Tray: break the uniform pitch: 4-5 envelopes leaning out of line, one card divider.
- **priority:** 5
  
  **camera:** desk
  
  #### problem
  
  Tim's lit face reads mauve or pink, not lamplit. Graded face RGB is about (141, 120, 120), hue 358, G-B 0; the hand is hue 7. The apply_camera override sets lamp_spot to (1.0, 0.195, 0.013) for this camera, a near-red with almost no green, and the grade's cooled shadows push skin toward magenta.
  
  #### fix
  
  In apply_camera:
  - Use about (1.0, 0.45, 0.12) for lamp_spot on 'desk' instead of (1.0, 0.195, 0.013). Keep its energy and re-balance with lamp_spot TRIMS if the pad brightens.
  - Drop TRIMS['desk']['night_glow'] 1.5 to about 0.8, and light-link room_fill away from Tim's meshes on this camera, so no cool fill mixes into the warm-lit skin.
  - Accept when, on the graded frame, the lit cheek and hands measure hue 15-30 degrees with G-B of at least +12 and R-B of at least +30, and the pad stays at or above R-B +40 without clipping.
- **priority:** 6
  
  **camera:** desk
  
  #### problem
  
  The writing hand is a claw. All four fingers curl down evenly with gaps, the barrel rises past the thumb tip, and neither the palm heel nor the little-finger edge touches the pad. It reads as poised, not writing.
  
  #### fix
  
  In tim_desk.py:
  - Tuck the ring and little fingers into the palm: CURLS['R'] f_ring (27, 36, 19) to about (55, 70, 40) and f_pinky (30, 40, 22) to about (60, 75, 45).
  - Close the spread for the writing hand: SPREAD (2.0, 2.5, 4.5) to about (1, 1, 1.5).
  - Roll the hand onto its little-finger edge: PALM_TILT['R'] 40 to about 60.
  - Require the heel and the bent little finger to rest on the sheet. In arms_on_desk's pitch search, reject any pitch whose heel gap is over 2 mm.
  - In grip_pen, run the barrel from the nib toward the index knuckle (the web) rather than toward upper_arm_fk.R, and lower the tilt from 53 to about 45 degrees, so the barrel visibly lies in the thumb-index web with the index pad on top of it.
  - Check from the 'desk' camera that the barrel's upper end disappears behind the index knuckle, not beside the thumb tip.
- **priority:** 7
  
  **camera:** desk
  
  #### problem
  
  The left hand lies hyperextended and splayed, fingers bent backwards (CURLS 'L' are negative), like a mannequin's hand: against the brief's 12-20 degree relaxed curl.
  
  #### fix
  
  Set CURLS['L'] to about f_index (10, 14, 8), f_middle (12, 16, 9), f_ring (14, 18, 10), f_pinky (16, 20, 12), with THUMB_CURL['L'] about 15. Let the fingertips hold the pad's corner down rather than lying flat across the sheet. Re-run the heel-and-fingertip contact search with the new curls.
- **priority:** 8
  
  **camera:** desk
  
  #### problem
  
  The framing leaks at the edges. A hot laptop lid edge slashes diagonally through the lower-left corner as a bright line on a black slab. The framed picture on the back wall is cut by the top edge just over his head.
  
  #### fix
  
  Laptop: nudge CAMERAS['desk'] loc from (1.33, 0.08, 1.42) about 0.15 m toward +Y, or pan the aim about 0.06 m toward +Y, until the laptop's lid edge leaves the frame; alternatively, turn LAPTOP so its glancing screen edge no longer faces this camera. Picture: either show it whole or not at all. Move picture('pic', -0.2, 1.5) along the wall so its frame clears the top edge entirely, or lower it until its whole frame sits in the picture beside, not above, his head. Keep the blind-stripe shadows on the wall: they are the frame's best background.
- **priority:** 9
  
  **camera:** letters
  
  #### problem
  
  A hard black line, about 2 px wide and 225 px long, runs across the reply envelopes on the right, near x -0.65, y -0.04 to 0.15, and reads as a stray wire. It is most likely the 3-4 mm shadow under reply_env_b's puffed long edge where it lies on reply_env_a, cut hard by the small 'street' spot (radius 0.03) at x3 with no fill.
  
  #### fix
  
  Confirm it by rendering 'letters' with the street spot muted. If confirmed: set envelope_front puff 0.002 to about 0.0008 for the two replies, give reply_env_b a small extra turn (84 to about 78) so its edge does not lie parallel to and inside a stripe, and on this camera widen the street spot's radius (0.03 to about 0.08) or lower its trim 3.0 to about 2.0, so paper edges cast soft, short shadows.
- **priority:** 10
  
  **camera:** desk
  
  #### problem
  
  The room is crushed: 31.6% of pixels are below 8/255 and 55% below 16. The back wall measures luminance 10 and the window side about 34. The lit island is right, but the place it sits in is gone.
  
  #### fix
  
  Raise 'lamp wall return' (5.2) by about 1.5x for this camera through TRIMS['desk'] so the right wall and its blind stripes come up to about luminance 18-25 on the graded frame. Keep the left third's blinds as dark slats with lit gaps, not black. Target under 20% of pixels below 8/255, with the pad, face and hands still the brightest areas.
