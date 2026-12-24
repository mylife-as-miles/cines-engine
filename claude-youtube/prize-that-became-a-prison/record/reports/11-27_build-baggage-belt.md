# build:baggage_belt

*Helper report, 2026-11-27 06:13 UTC*

## cameras

- **name:** curtain
  
  #### beat
  
  Ch 04 end: the bags leave her. From over the belt looking back at the end wall: her charcoal soft case (on its back) pushes out through the rubber strip curtain, the strips draped over it and the lit check-in side showing as cold slivers between them; her black extra bag is ahead of it on the steel transfer rollers. Control panel with a blank glowing screen on the left, blank safety signs falling into shadow on the right.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/baggage_belt/final_curtain_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/baggage_belt/final_curtain.png
- **name:** belt
  
  #### beat
  
  Ch 05 open: low on the belt's centre line, one-point down the tunnel. Her case (blank tag over its lid) and her extra bag are nearest; other people's bags ride ahead of them under battens that dim and die toward the far wall, where only an exit glow and a door panel remain. Sorter landing lit on the left, hazard-taped pilasters both sides.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/baggage_belt/final_belt_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/baggage_belt/final_belt.png
- **name:** overhead
  
  #### beat
  
  Ch 04/05: straight down on the belt at the sorter chute. Her case and her extra bag in the middle, an olive duffel behind them and a navy case ahead, every bag with a blank tag; chute slide at the top, diverter paddle and the walkway's yellow line at the bottom.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/baggage_belt/final_overhead_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/baggage_belt/final_overhead.png

## changes

All three final frames are delivered at 1280x720, 64 spp, and I looked at each one raw and graded. No extra camera was added.

I started from the interrupted run's two modules, `scenes/stages/baggage_belt.py` and `scenes/stages/baggage_belt_set.py`. They built but had never been rendered. I kept the hall, conveyor, chute, strip-curtain drape, bag cloning and recolouring, and the per-camera layout hook, and changed the following after two test rounds.

**Cameras and layout**
- **curtain:** moved from the walkway to over the belt, looking back at the end wall. From the walkway the guards (as high as the bags) hid them, and a photo-eye post stood in front of her case.
- **belt:** now on the centre line at 1.15 m, so the guards are two leading lines and not two grey wedges.
- **overhead:** lens 20, so all four bags sit inside the frame.
- **Bag order:** in every layout her extra bag is about 1.3 m ahead of her case, duffel toward the walkway side, case toward the chute side.
- **Lacing seam:** the belt's seam now moves with the bags per camera.

**Set**
- **Belt:** rewritten as matt dark rubber with scuffs and dust. The first version read as brushed metal.
- **Guards:** duller zinc with fine scratches, rub marks, panel seams and screws. The first version read as motion blur.
- **Rollers:** an eight-roller steel transfer between the in-feed belt and the hall belt.
- **Curtain:** seven strips with small gaps and a lit room behind, so the backlight shows as slivers.
- **End wall:** its own darker paint, a brighter blank screen on the panel, and blank signs (yellow triangle, blue disc), an isolator and a dead bulkhead on the far side.
- **Small parts:** photo-eyes lowered onto the guard tops; drive unit, e-stop and pull switch moved out of the camera corners; hazard tape diagonal on both pilaster faces; lid, screws and cable on the diverter actuator.
- **Chute:** duller stainless, brushed down the slope.

**Light**
- Stronger uplight from the battens so the soffit and beams read.
- A sparse, weak second row of battens over the far side (one by the end wall, one near the sorter landing, one dead), so that half of the hall is not pure black.
- Brighter bulkheads on the far wall.

**Bags**
- Tags rebuilt as stiff paper that bridges straps and hangs a short way over the edge; they are shorter, narrower and less bright.
- Her extra bag uses the brief's table value (val 0.35), not the inspection room's 0.25, which was a pure black blob here.

**State of the files**
- Graded frames have no clipping and at most 3.4% of pixels at or below 8/255.
- All 12 renders of the run are used.
- The orchestrator committed the stage code during the run (5ed57fb, before the finals). Since then only the two module docstrings changed, and those edits are uncommitted.
- Test frames `t1_*` and `t2_*` are still in `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/baggage_belt/`.

## weaknesses

- Nothing after the second test round was test-rendered separately: the last fixes (dimmer service battens, duller chute, flat sign disc, new tags, moving seam, more belt scuffs) went straight into the delivered finals, with no renders left to correct anything.
- curtain: her case is small in frame (about 9% of the width) and dark; it reads as a suitcase mainly by its wheels, and its tag is hidden under the strips.
- curtain: the strips are opaque black rubber, so the backlight shows only as thin slivers and a glow where strips twist, not as a strong silhouette.
- curtain: the bottom quarter is plain belt apart from the lacing seam, and the left half of the end wall is lit fairly evenly by the first batten.
- curtain: the blank triangle and disc signs could read as placeholders.
- belt: the bags ahead are small and soft at f/4, and the pale hard-shell case among them pulls the eye a little.
- belt: the near guard still fills the lower-left corner, the upper third is dark soffit, and the sodium flood shows only as an orange dot with no visible warm pool.
- belt: the tag on her case is a rather stiff strip.
- overhead: the light is even across the frame, more a lit band than an island, and the chute slide is still the lightest surface (not clipped).
- overhead: the diverter actuator is a simple box with a lid, and the olive duffel's tag hangs off its side like a strap.
- Rollers are only visible in the curtain frame; the gravity-roller landing at the chute is in no camera.
- Belt wear is subtle at this resolution.
- Her extra bag is graded val 0.35 here against 0.25 in inspection_room and checkin_hall: the same bag, slightly lighter.

## helper_issues

- shoot.py has no per-camera hook: this stage wraps setkit.render to set the bag layout, drape the strips and move the seam before each render. It also binds the depth-of-field focus object when the camera is created, so the stage re-points it.
- shoot.py with camera 'all' at 1280x720, 64 spp takes about 12 minutes for three cameras, longer than the 10-minute foreground Bash limit (the brief's 1,800,000 ms timeout is not available in the foreground). Render final cameras one at a time.
- setkit.area_light spread: Cycles cuts the light off at the half-angle and renormalises it (about 3 times brighter on axis at 110 degrees). A row of battens at spread 110 puts no direct light on walls beside it; this stage needed a second row at spread 150.
- props.load('dawn-suitcase'): the bounding box includes the pulled-out telescopic handle, so when the case lies on its back its body ends about 0.19 m short of the handle end, and centring by the box is off by about 7 cm.
- props table: extra-bag-closed at the inspection room's val 0.25 is a pure black blob in a dim set. The brief's table value 0.35 works here, but the stages now disagree.
