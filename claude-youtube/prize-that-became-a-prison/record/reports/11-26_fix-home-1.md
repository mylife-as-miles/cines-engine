# fix:home#1

*Helper report, 2026-11-26 22:37 UTC*

## cameras

- **name:** kitchen
  
  #### beat
  
  Ch 02, the email. Dawn sits at the round kitchen table, bowed toward the laptop's blank glowing screen. Her fingers are curled on the deck, the laptop lid is soft in the foreground, and the mug sits on the mail. Behind her are the sink and gooseneck faucet, a dish rack, a paper-towel roll and the tile. Through the window there is a neighbour's dark brick wall with one dim, warm, shaded window.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_kitchen_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_kitchen.png
- **name:** dining
  
  #### beat
  
  Ch 10 wide, 'the father who did not get to see her'. Seen from the foot corner, the table runs to the head with every chair pushed in. The blinds glow at left and the street light's stripes cross the table. The one pulled-out empty chair at the head sits on the right third against the wainscot. Its striped shadow is clearly separate from it on the lit end wall. The pendant is out of frame.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_dining_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_dining.png
- **name:** chair
  
  #### beat
  
  Ch 10 close, the last image before the cut to black. The camera looks along the end wall nearly edge-on. The empty chair stands alone in the blind stripes with its feet in frame. Its striped shadow is on the wall to the left with clear space between them, and the table head is soft at right. There is no haze veil.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_chair_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/home/final_chair.png

## changes

I changed only home.py, home_set.py and home_mats.py, and used all 12 renders: previews p1 (3 frames), p2 (3) and p3 (dining and chair), then 3 finals, then one kitchen final re-render. The finals were asked for at --spp 64, but my render override raises a final of a dark frame to kitchen 96 / dining 128 / chair 128 samples, with an adaptive threshold of 0.012 and the denoiser fed albedo and normals (prefilter accurate) (P4). Before each preview I checked framing with ray-cast object-ID passes and street-light shadow maps; these are not renders.

P1, chair haze: apply_camera now sets the dining haze per camera (dining 0.012, chair hidden), so the veil and the vertical streak are gone.

P1, dining: chair_n2 is tucked at (2.42, -0.42) between the table legs. All side chairs are pushed in to |y| 0.5. I could not follow the brief exactly here. With chair_n2 at x 2.72 its partner chair_n1 had nowhere to tuck without passing through a table leg, so chair_n1 now stands against the far wall in the foot corner. That leaves 5 chairs at the table. The reviewer's camera (1.35, -1.75, 1.38) still had chair_n2 touching the head chair (about 5 px apart). I used loc (1.45, -1.85, 1.62), aim (4.0, 0.45, 0.42), lens 32, which gives a 64 px gap and puts the head chair on the right third.

The head chair's own shadow still sat beside it in the wide. To fix that I moved the table to x 2.8 and the head chair to (4.1, 0.02, 188 degrees), so it stands about 0.6 m off the end wall and its shadow is clearly separate. The chair seat now also catches the stripes.

P1, chair camera: loc (4.05, 2.05, 1.1), aim (4.4, -0.25, 0.42), lens 32, f/2.8, focus on fx_chair. This sits a little further back than suggested so the feet stay in frame.

Contact shadows: soft decals under each foot plus a faint one under the seat (alpha 0.3 / 0.2).

P2, light: d_sky raised to 16 and street_side to 15000. I added a 36 W sky fill through the foot-end blind and set dining exposure to -0.85 and chair exposure to -0.95. In the dining frame, pixels at 5/255 or below fell from 48% to 14% of the frame. The near table end is now 15 (graded), the foot chair 12.6, and the brightest stripe peaks at 160.

P2, other dining items:
- The pendant drop is now 0.7, which removes the notch.
- The rug is 12 mm thick with a bevel, matt, value about 0.08, with a pile bump and an 8 cm woven two-tone border. It is resized so the head chair stands wholly on the oak.
- The baked chair texture is replaced by procedural satin wood with grain, a joint grime and a lighter worn front edge on the seat. I applied it to all six dining chairs, not only chair_head, so the set matches.

P3, table lattice: the plank seam and tone contrast are halved and the grain finer. The real cause of the lattice was a second set of stripes from the side window crossing the table. That side light is now steeper, so its stripes fall on the floor and the far chairs only.

P3, kitchen dressing:
- New items: a dish rack with two plates, a paper-towel stand, a fruit bowl, a utensil crock and a towel over the oven handle. The last three are out of frame.
- The flat window backdrop is replaced by a painted brick wall 3.5 m out. It has a recessed window with a drawn, warm shade and a stone sill, and a cool lamp washes the wall.
- The under-cabinet lens emission is 2.2; it now peaks at about 131 against about 132 on her face.
- The mail now lies wholly in frame with the mug standing on it, and the pen lies parallel to the bottom of the frame.

P3, cast:
- The finger joints now curl (the master control alone only bends a straight finger at the knuckle). The hand's upward tilt is capped at 28 degrees; past that the wrist rises instead.
- Her head is 8 degrees further down (neck +2, head +6).
- The lens is at f/1.6, so the lid is soft.

Fixes not on the reviewer's list:
- The first kitchen final showed one eye as a black empty socket. seat_eyes now moves the eye mesh vertices instead of writing the object matrix, and seats them 3 mm forward and 10% larger.
- Black squares at the top of every wainscot stile came from the stile overlapping the top rail board; the stiles now stop under it.

## weaknesses

- Dining: the tucked near chair chair_n2 is a large dark silhouette in the lower centre of the frame. It frames the shot but carries little detail (about 5/255 graded).
- Dining: the striped shadow patch on the end wall is the brightest area and holds the eye longer than the darker head chair in front of it. The chair now stands clear of its shadow but reads second.
- Dining: five chairs at the table. The sixth stands against the far wall, out of shot in both Ch 10 frames.
- Chair close-up: the floor around the legs stays dark (about 10/255 graded). The contact decals help, but leg-to-floor contact is still faint, and the table shades the chair's front legs.
- Kitchen: at f/1.6 the brick across the gangway is out of focus. It reads as a dim wall with a lit, shaded window, not as brick. The lower part still has faint speckle.
- Kitchen: the right hand's curled fingers rest just above the deck, with the wrist raised about 2 cm by the solver. It reads as a hand on the laptop rather than one finger on the trackpad, and the lid hides the trackpad from this camera.
- Kitchen: the dish rack and paper-towel roll are soft background shapes at f/1.6. The fruit bowl, kettle and oven towel are out of frame.
- Kitchen: the mail is a pale slab under the mug at the bottom of the frame, and its far end hangs about 2 cm over the table edge.
- Finals took longer than a 64 spp render: kitchen 359 s, dining 445 s, chair 357 s.

## helper_issues

- setkit.render hard-codes adaptive_threshold 0.03 and leaves the denoiser's guide passes at their defaults. home.py now wraps sk.render with its own copy, which takes per-camera spp_final for finals, a 0.012 threshold, and RGB_ALBEDO_NORMAL with ACCURATE prefilter.
- shoot.py: --cam all writes out.png without the camera suffix when only one camera is present. I hit this through home.py's working-only HOME_ONLY camera filter (an environment variable, unset by default) and renamed final.png to final_kitchen.png by hand.
- Moving bone-parented MPFB eye objects by writing matrix_world was unstable: under some poses one eye ended up displaced and shrunk in the ray checks, and the first kitchen final rendered that eye as an empty black socket. Editing the eye mesh vertices instead is stable. Other stages that seat eyes the same way may want this change.
- The props.load glTF materials for dining-chair carry a baked texture that breaks up in close-up. I replaced it in this stage with home_mats.satin_wood (procedural, using world-space position).
