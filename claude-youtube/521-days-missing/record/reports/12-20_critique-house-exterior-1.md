# critique:house_exterior#1

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 5

**lighting:** 4

**materials:** 4

**set_dressing:** 4

**grounding_scale:** 6

**cast:** 7

**story_read:** 5

**technical:** 6

## rule_violations



**pro_level:** False

## verdict

No hard-rule breach. I checked every frame pixel by pixel: warm colour appears only at the one basement window in the AMBER=1 frames, with none in any AMBER=0, afternoon or door frame. There are no people, no text and no red. The best frames are the wide (low camera, house in the left third, pole and wires, fence in the foreground) and the approach (low three-quarter view). The door pair holds the same frame for the match cut.

Overall, though, the stage looks like clean, untextured CG, not a fern frame:
- Every surface is plain flat paint. The roof is a plain grey plane, the concrete is smooth, and the ground is a featureless grey sheet with no gravel shoulder, ruts or aggregate.
- The grass is a sparse, even grid of straight single-blade cards. In road_far the sagebrush is a band of identical balls, the trees are lollipop shapes, and the neighbour houses are copies of one model set in a row.
- The night light is an even moon fill with no falloff, and the streetlamp barely makes a pool.

Frame by frame:
- The HERO road_far fails its brief. The house is one of six equal houses on a single line, so nothing picks it out. Only one hill ridge and a flat band read, not three hazed layers.
- The window plate at AMBER=0 is near black (graded max 50) and shows nothing.
- At AMBER=1 the whole window glass is an even orange card, like a lit room rather than a faint phone glow. Nothing spills onto the sill or the grass.
- The high frame is murk (graded mean 15), with a hard black shadow slab and a blank road band.

Critique saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/house_exterior.critique1.json

## fixes

- **priority:** 1
  
  **camera:** road_far
  
  #### problem
  
  The HERO frame has no subject. The house is one of six same-size houses on one line at the same depth. The trees are lollipop shapes in an even scatter, the sagebrush is a band of identical spheres, and the foreground fence is a clump of upright rods. Only one hill ridge reads instead of three hazed layers. The whole frame looks like a toy village.
  
  #### fix
  
  Keep the camera. Delete all but two neighbours and move them off the house's line: one about 400 m left and 150 m further back, one about 900 m right. Make each a different model: a single-wide mobile home (4.3x20 m) and a gable shed. Set the house on a 1-2 m rise. Build three hill ridges as separate displaced strips at about 2 km, 6 km and 15 km. Separate them with haze, either world volume scatter at about 0.0004-0.0008 density or a mix of each ridge toward the sky colour at 0.35, 0.6 and 0.8, so each ridge is a distinct lighter step. Replace the sphere sagebrush with irregular clumps: displaced icospheres or 20-40 short branch curves each, 0.3-1.2 m, random rotation and squash, scattered through a noise mask so they cluster and leave bare patches. In the foreground, use one line of 3-4 wooden posts, 1.2 m tall and 3 m apart, receding on a diagonal, with two strands of wire catching faint sky, all out of focus.
- **priority:** 2
  
  **camera:** all
  
  #### problem
  
  The ground, road and shoulder are one flat, featureless grey sheet. The asphalt cannot be told from the dirt. There is no gravel shoulder, driveway or tyre rut, so nothing says high-desert lot, and the afternoon frame looks like snow.
  
  #### fix
  
  Displace the terrain: noise at 8-20 m scale with 0.1-0.3 m amplitude, plus a fine 0.02 m bump. Give the dirt a Voronoi gravel bump (about 200 per metre, strength 0.3) and a tan-grey colour mix with darker patches. Add a 1.5 m gravel shoulder strip on each side of the road, with coarser aggregate and a few scattered stones. Make the asphalt dark grey with fine aggregate noise and roughness 0.75-0.9, a lighter worn band in each wheel track and a ragged, crumbling edge. Add a dirt driveway with two tyre ruts from the road to the parked vehicle.
- **priority:** 3
  
  **camera:** window
  
  #### problem
  
  AMBER=0 is near black (graded max 50) and shows nothing, yet it is the plate for six shots. AMBER=1 fills the whole glass with even orange, like a lit room, has a floating streak highlight, and its glow spills onto nothing. The deep trapezoid window box has no scale cue and reads as a huge opening.
  
  #### fix
  
  Make the glass Principled with transmission, roughness 0.05 and IOR 1.5, so it carries a faint cold sky reflection in AMBER=0. Let a weak cold moon or sky light rake the foundation so the frame, sill and concrete read (target graded mean about 22-28). For AMBER=1, replace the even interior glow with a small emissive phone plane (about 0.07x0.15 m) low in the room, 1-1.5 m behind the glass, plus a weak amber point light (about 0.3-0.8 W) beside it. The glass should then be brightest at one low point and fall to dark corners. Add a tiny amber area light (0.3x0.05 m, about 0.2 W) just inside the glass, aimed out and down, so the sill, the window well and the nearest grass blades pick up faint amber. Delete the streak highlight. Cut the box depth to a real 0.15-0.2 m reveal, and keep a strip of siding or sill flashing in frame for scale. Give the concrete a board-form texture with form-tie dots and stains.
- **priority:** 4
  
  **camera:** wide, road_far, window, approach
  
  #### problem
  
  The vegetation is a sparse, even grid of straight single-blade cards. High-desert dry grass grows in bunches, with curved blades and tan tips.
  
  #### fix
  
  Build bunchgrass clumps of 30-80 curved blades each: blades 0.2-0.6 m with a random bend, lighter grey-tan tips, translucency 0.2. Scatter them through a noise mask so density varies: dense along the fence line and the foundation, bare in the driveway and under the lamp. Use random scale 0.5-1.5 and random rotation. Mix in 20-30% sagebrush clumps. In the window camera, use a few of these out of focus instead of the straight rods.
- **priority:** 5
  
  **camera:** wide, approach, door, high
  
  #### problem
  
  The night light is an even moon fill with no falloff, and the streetlamp barely makes a pool. The high frame is murk (graded mean 15) with a hard black shadow slab. The lit areas are flat and the unlit areas are crushed.
  
  #### fix
  
  Lower the world (sky) fill by about 40%. Keep a soft cold moon as the key from behind-left, with an angle of 1.5-3 degrees so shadows have soft edges; the front wall should then show a gradient and the roof edge a rim. Make the streetlamp a real practical: an emissive head plus a spot light (cold, 5000-6000 K, 60-90 degree cone) strong enough to lay a visible pool 6-8 m across on the road and shoulder that fades to dark. In the high camera, raise exposure about +0.7 stop (target graded mean 25-30), and lift the house's cast shadow with sky light so the lot inside it stays readable.
- **priority:** 6
  
  **camera:** all
  
  #### problem
  
  The materials are flat CG paint. The roof is a plain grey plane. The siding, trim and concrete show no wear or grime, and the porch posts and step have no visible bevels or chips.
  
  #### fix
  
  Roof: rows of asphalt shingles (0.14 m exposure), made as a wave or brick texture driving bump 0.3 with 5-10% value variation per tab, and a dark drip line at the eaves. Siding: a grime gradient over the bottom 0.3 m and under each window (15% darker), faint chalky paint noise, and a slight value change from board to board. Trim and posts: 4-6 mm bevels and scuffs near the bottom. Concrete foundation and step: noise bump, water stains, a hairline crack and chipped bevelled edges. Doormat: fabric bump and a frayed edge. Door: worn paint around the knob.
- **priority:** 7
  
  **camera:** door
  
  #### problem
  
  Both door frames end in a big flat grey step slab across the bottom 15% or so, which breaks the brief's no-flat-slab lesson. In the afternoon frame the hall behind the open door is a dark void with no floor, so 'empty hall' does not read.
  
  #### fix
  
  Keep the camera identical so the pair stays registered. Texture the step and porch deck (concrete with a crack and grime, or painted boards with gaps), and weather the edge where the deck meets the step. Inside, build a hall 1.0 m wide and 4 m deep, with a wood board floor, a skirting board and a far wall with a doorway into a darker room. Let overcast daylight from the open door fall off along the floor, using a soft, cold, low-strength area light at the doorway, so the floor reads near the threshold and fades to dark. Leave nothing on the floor.
- **priority:** 8
  
  **camera:** wide, approach, high
  
  #### problem
  
  The set dressing is thin and some objects are ambiguous. In the night wide the parked vehicle reads as a box. In the approach, a dark rectangle at the right edge of the foundation (about x 1215-1280, y 485-555) reads as a second opening, against the brief's one basement window. The neighbour house is a copy of the hero model.
  
  #### fix
  
  Vehicle: give it readable wheel arches with dark tyres, a raked windshield with a faint cold sky reflection, and a wet-looking highlight along the roofline (clearcoat 0.5) so it reads at night. Keep it unlit and unbranded, with a blank plate. Approach: identify the dark shape at the right edge and either remove it or aim the camera 3-4 degrees left so nothing at the frame edge reads as a hole. Replace the neighbour house with a different model, such as a mobile home or a hip-roof house. Add a few restrained details: a blank mailbox on a post at the driveway, the propane tank in the night frames too, and a metal trash can by the vehicle.
