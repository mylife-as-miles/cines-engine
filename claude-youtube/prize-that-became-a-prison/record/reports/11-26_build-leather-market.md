# build:leather_market

*Helper report, 2026-11-26 22:42 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 04 'The gift inside the gift': the lane seen from its dark end. Stalls on both sides are shut behind roller shutters, the concrete is wet, and the one stall still lit sits at mid-distance on the right. Dawn and the organiser stand small at its counter while the organiser takes the extra bag. Puddles reflect them and the battens.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/leather_market/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/leather_market/final_wide.png
- **name:** stall
  
  #### beat
  
  Ch 04: Dawn inside the lit stall, seen full length from the lane in lost profile, chin lifted toward the wall of handbags. About 150 handbags hang on peg hooks on wire grids, with blank tags and no prices. A bare tube burns above, and the black extra bag waits on the counter in the right foreground.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/leather_market/final_stall_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/leather_market/final_stall.png
- **name:** purchase
  
  #### beat
  
  Ch 04: controlled close-up from the cross alley, looking down onto the counter. The black extra bag lies across it. The stallholder's hand rests flat on his end of the bag, pushing it over, and the organiser's hand comes onto the other end by the strap. Both men are dark masses at the frame edges, with blank tags and a roll of tape on the counter.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/leather_market/final_purchase_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/leather_market/final_purchase.png

## changes

I created three files in /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/ and edited nothing else. Nothing is committed.

leather_market.py holds CAMERAS, EXPOSURE, build(cast) and the per-camera hook:
- The black extra bag is the prop table's grade with spec 0.32 and val 0.42, so its satin folds, straps and zip read instead of a black silhouette.
- The cast: people.dawn(); people.man('Organiser', age=0.4, suit male_casualsuit03, tone 0.1/0.1/0.11, shoes04); and a different stallholder, people.man('Stallholder', 167 cm, age 0.66, weight 0.7, male_casualsuit05 in warm grey). All three have darker stone hands.
- A hook on setkit.render blocks and poses the cast for each camera's beat and hides the organiser and stallholder in the stall shot. It also moves the focus empty onto Dawn's solved eyes, trims named lights per camera and sets the haze density (0.008 for the wide).
- Gazes are solved to about 0.1-0.6 degrees. Both bag hands are solved palm-down onto the bag's real top, found by a ray onto its mesh: wrist fit about 1 mm, palm gap 1-8 mm.
- Exposures: wide -0.9, stall -1.5, purchase -1.6.

leather_market_set.py builds the set in Python:
- A 2.5 m concrete lane with a cast-iron slot drain and a cross alley. There are 11 stalls a side, each with painted partitions, steel posts and shutter guides, a board ceiling, a blank fascia and a rolled shutter drum.
- Galvanised corrugated awnings have real sine-profile sheet, drip edges and brackets. Roller shutters are corrugated, with bottom bars and hasps; one stall a side is half up.
- Each awning has a bare fluorescent batten on hangers. The hero stall's is on, five security ones are dim, and the rest are off.
- The hero corner stall has wire-grid walls of real wire geometry on three sides plus an outside display, peg hooks, two plywood shelves of standing bags, a front rail of bags, a post column of bags, a stool and crates. Its laminate counter is seamed. It has two ceiling battens and an alley batten, plus a junction box and leads.
- Dim and warm-bulb stalls sit further down the lane. The far cross aisle has a high-bay lamp and shutters. The high roof has steel trusses, purlins and a faint skylight strip.
- Real-geometry slotted plastic crates are coloured per object. Sagging tangled cable bundles run along the awnings and across the lane, and a cable coil hangs on a post.
- Handbags: each of the three generated handbags is loaded once and hung as about 250 linked copies. Each copy carries its own leather (15 leathers) through object attributes, and a neighbour-aware palette keeps rows and columns from matching. Totes always show their clean face, and blank swing tags hang on strings over the bags' faces.

leather_market_mats.py holds the materials, all in object or world space with tone and roughness variation:
- Wet concrete: puddle field biased toward the drain, damp rims, saw-cut joints, aggregate bump flattened by the water, faint ripples.
- Stall tiles; galvanised sheet with run-off streaks and rust; chalky shutter paint with scuffs and foot grime; moulded crate plastic; worn, scratched counter laminate; matt card for the tags; tube emitters; powder-coated wire.
- recolour(): drives a bag texture by object tint or hue/saturation/value while keeping its luminance detail, and keeps metal clasps (from the ORM metallic channel) in their own colour.

Process: 12 renders, the cap: three 960x540 passes of all cameras, then the finals.
- Pass 1: the wide's thirds were pure black, and the close-up had a palm-up right hand with hands hovering above the bag.
- Pass 2: added the security battens and sky glow, darkened the drain, and fixed the right hand. Also moved the hand targets onto the bag's flat top, which sits off-centre in Y, and squared the men to the counter.
- Pass 3: gave the bag a sheen, reframed the close-up to show the counter, moved the crates that were cut by the frame edge, toned down the pale leather, and set the haze per camera.
- Before the finals: the last aim change and counter props were checked by projection only, not by a preview render.

## weaknesses

- Wide: from down a 2.5 m lane the stall fronts hide every stall interior. So the wall of bags and the stallholder are not visible in the wide; the lit island is the stall front (rail of bags, counter edge, batten) plus Dawn and the organiser. About 50 % of raw pixels are still below 0.02, the outer left and right edges are near-black, and the roof and skylight barely read.
- Stall: Dawn is seen in lost profile from behind, so her face is not visible; the action reads through the head tilt only. The counter front is a large dark block in the right foreground. The thin bright sliver at the top-right edge is the lit end of a partition wall (not a fitting), but a critic may take it for a light leak. The grade turns many leathers pastel.
- Purchase: both hands rest flat, palm down, on the bag top with no grip on the handles. So 'passing from hand to hand' reads as both men touching the bag rather than an actual hand-off. The organiser's idle left hand shows at the left edge.
- Purchase: the counter top is still a sizeable grey plane in the foreground. The folded black carrier-bag stack reads as a dark tablet or book. The tape roll's core is a solid cylinder, so it reads as a lid rather than a hole. Lowering the aim to clear the stallholder's chin pushed most of the hanging bags out of the background. These last prop and aim changes were checked by projection only, because the 12-render budget was spent.
- The extra bag's generated texture has a small rectangular patch on its front; it carries no legible marks at these sizes.
- Hanging bags rest rigidly on their handle apex over the peg hooks; their handles do not visibly loop around the hook or rail.

## helper_issues

- The statue-eye objects' bone-parented matrices read stale from Python. A gaze solved on them sent Dawn's look upward: head (-17, 0) where (11, 0) was right. eye_centre now uses the head bone, as inspection_room.py already does.
- checkin_hall.py's rest_hand was written for a left hand. Rigify mirrors the .R hand bone axes, so on a right hand it turns the palm up, and its pitch correction also flips sign. My module's copy flips the hand's X axis for .R and pitches about a side-free axis; the shared file is unchanged.
- props.load re-imports the GLB, including its 4k textures, on every call, which is impractical for the roughly 250 bag copies this set needs. I loaded each bag once and hung linked copies, with colour driven by object attributes through leather_market_mats.recolour().
- shoot.py has no way to render a subset of cameras: 'all' renders every camera, so each preview pass cost all three renders against the 12-render cap. Waits for the shared render lock ran about 15-19 minutes per pass.
