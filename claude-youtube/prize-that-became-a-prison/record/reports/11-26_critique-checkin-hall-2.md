# critique:checkin_hall#2

*Helper report, 2026-11-26 16:14 UTC*

## scores

**composition:** 5.5

**lighting:** 5

**materials:** 4.5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 4.5

**story_read:** 5.5

**technical:** 4.5

**pro_level:** False

## verdict

Better than a first pass, but not yet good enough for a fern film. The wide has the right idea: one lit position in a dark hall, closed desks fading into the dark, and the eye led in by the queue belts. But the brightest thing in the wide is the overhead sign panel and its haze beam, not Dawn or the scale. The agent's monitor reads as a thin stick. The conveyor behind the scale is a jumble of angled planks that does not read as a belt. The counter is untextured grey boxes with no visible bevels, banding or wear. The 'steel' weigh plate reads as dark streaky wood in the profile. Neither practical spills light: the agent is lit from above in the profile, not blue from his monitor, and the scale display is a flat pale card with no glow on the bags or post. In the profile the display head faces away from the agent, so 'he reads the display' does not happen. Cast is the weakest area. Dawn's pinstripe knit is high-contrast and will shimmer in motion, which the brief warned about. In the close shot her ribbed hair reads as a beanie. In the wide her shoes read as white sneakers. In the over-the-shoulder shot she looks at his chest, not his eyes. On the technical side, the shoulder shot has visible blotchy speckle in the haze: down the column at left (x 180-230, y 150-330) and around the bokeh at x 370, 560 and 760 (y 250-300). Its bokeh are identical bright white discs that look like floating orbs, two of them cut by the top edge. The scale shot shows a stray hand at the top-left corner and half of Dawn's figure cut by the left edge. Its focus sits on the suitcase behind instead of the duffel, which is the subject. The profile has a grey haze veil over the left half, and the display post makes a cluttered tangent between Dawn's hip and the counter corner. Measured: wide raw p1 3 / p99 168 (good range); shoulder raw mean 79 with 0.3% clipped, the brightest and flattest of the four.

## fixes

- **priority:** 1
  
  **camera:** shoulder
  
  **problem:** Blotchy speckle in the haze down the column at left and around the bokeh. Denoised volume noise reads as dirty grain.
  
  #### fix
  
  For this camera, drop the haze volume density to about 0.004 (or exclude the far forecourt from the volume box, so the haze stops about 3 m behind Dawn). Set scene.cycles.sample_clamp_indirect = 2 and volume_step_rate = 2. Render at 128+ spp with the OpenImageDenoise prefilter set to ACCURATE and albedo/normal passes. Check final_shoulder.png at 200% on the column before grading.
- **priority:** 1
  
  **camera:** all
  
  #### problem
  
  Dawn's outfit: the high-contrast pinstripe knit shimmers (the brief already flagged this), the ribbed hair reads as a beanie, and the shoes read as white sneakers in the wide. In the shoulder shot her eyeline drops to the agent's chest.
  
  #### fix
  
  Tint female_elegantsuit01 flat (charcoal, rgb about 0.12/0.12/0.13, no stripe texture), or switch to female_casualsuit01 in a flat charcoal. Replace the hair material's ribbed normal/bump with a smooth sculpted stone (bump strength about 0.05) so it reads as a sculpted bun. Swap to plain dark shoes (shoes01/02, val about 0.2). For the shoulder shot, set pose head down about -5 deg (up) and turn about 8 deg toward the agent so her blank eyes meet his head height (about 1.55 m).
- **priority:** 1
  
  **camera:** profile
  
  #### problem
  
  The agent is not lit blue by his monitor. The monitor is a narrow edge-on slab at the counter front, and the scale display head faces away from him, so 'he reads the display' does not read.
  
  #### fix
  
  Move the monitor 0.25 m toward the agent and rotate it so its face is three-quarter to him. Give it a 4-5 cm deep housing with a darker bezel. Add an area light (0.35 x 0.22 m, about 8-12 W, rgb 0.65/0.8/1.0) 0.15 m in front of the screen, aimed at his face and chest. Cut the top key on him by about 40% so the blue spill is visible. Turn his head (turn about 15-20 deg) toward that screen, or rotate the display head so it angles toward him.
- **priority:** 2
  
  **camera:** scale
  
  #### problem
  
  Weak framing: a stray hand in the top-left corner, Dawn's arm and skirt cut by the left edge, focus on the suitcase instead of the duffel, and a mid-grey frame where the display does not dominate.
  
  #### fix
  
  Pan the camera about 5-6 deg right (or move it 0.25 m along +X) so no part of Dawn and no hand is in frame. Set the DoF focus object to the duffel's centre at f/2.8. Raise the display emission about 1.5x and add a cool area light (0.18 x 0.08 m, about 3 W) under the display hood, aimed down onto the post top and the duffel's near face. Lower the general key on the counter by about 30% so the bags and plate fall darker and the display is clearly the brightest thing.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The overhead sign panel at the top right and its haze beam are the brightest element and pull the eye away from the lit position. The open counter is not the clear centre of light.
  
  #### fix
  
  Halve the emission of the blank sign panels (the near one especially). Lower the troffer above it, or narrow its spread, so the visible shaft weakens. Add a soft downlight (area 1.2 x 0.6 m) directly above the open position, aimed at Dawn, the counter top and the scale plate, so the island holds the highest values. Let the fixtures in the closed positions fade by 30%.
- **priority:** 2
  
  **camera:** wide, profile, scale
  
  #### problem
  
  The counter is flat grey slabs with no bevels, banding or wear. The pale upper box on the agent side reads as foam core.
  
  #### fix
  
  Bevel every counter box 6-8 mm (3 segments). Run a 12 mm brushed-steel edge band along the top front. Recess a 10 cm dark kick plate. Give the laminate roughness noise between 0.35 and 0.55 plus faint scuffs near the floor. Darken the agent-side upper block to val about 0.25 and dress it with a small blank bag-tag printer, a keyboard and a closed passport folder (no text).
- **priority:** 2
  
  **camera:** profile, scale
  
  **problem:** The weigh plate reads as dark streaky wood, not steel.
  
  #### fix
  
  Make the plate stainless: metallic 1.0, roughness 0.32, anisotropic 0.5 along the belt, with a fine diamond tread bump (scale about 400, strength 0.08). Add a raised 8 mm bevelled rim. Keep the platform body dark painted steel.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The conveyor behind the scale is a confusing stack of angled planks and a slatted box. It does not read as a rubber baggage belt.
  
  #### fix
  
  Replace it with a flat black rubber belt (roughness 0.8, fine rib bump) between two brushed-steel side rails, about 0.45 m high. The belt runs back into a dark opening in the back wall with a strip curtain (8-10 semi-matt PVC strips, about 0.12 m wide). Remove the tilted panels.
- **priority:** 3
  
  **camera:** shoulder
  
  #### problem
  
  The bokeh are identical bright white discs at similar heights, two cut by the top edge, and they read as floating orbs. The counter top is a flat grey bar across the bottom of the frame.
  
  #### fix
  
  Spread the forecourt lights in size (radius 0.03-0.15 m), intensity (cut the brightest by about 40%) and colour (warm 0.9/0.75/0.55 sodium mixed with cool LED). Keep them 0.5-3 m high behind the glazing and delete any that land in the top 60 px. Bevel the counter-top edge and add the steel edge band so a thin highlight line breaks up the slab. Darken the agent's shoulder mass (no rim on its left edge) so it reads as a soft dark shape.
- **priority:** 3
  
  **camera:** profile
  
  #### problem
  
  A grey haze veil over the left half flattens the glazing and trolley. The display post forms a cluttered tangent between Dawn's hip, her hanging hand and the counter corner.
  
  #### fix
  
  Lower the haze density on the window side by about 40% (or end the volume box 2 m from the glazing). Move the scale display post 0.3 m toward camera-right so it sits clear of Dawn's silhouette. Move the trolley 0.2 m right so its wheel is not cut by the left frame edge.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  Foreground stanchions are cut by the bottom edge at the left and right. The hall is sparse beyond the stanchions and trolley.
  
  #### fix
  
  Tilt the camera up about 2 deg, or dolly back 0.5 m, so no stanchion base is cut. Add restrained dressing: a closed-position bag-drop with a left-behind blank tray, a waste bin by the column, and a faint floor queue line (inset dark strip, no text).
