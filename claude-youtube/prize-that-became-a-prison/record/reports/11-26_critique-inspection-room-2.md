# critique:inspection_room#2

*Helper report, 2026-11-26 18:18 UTC*

## scores

**composition:** 5

**lighting:** 5

**materials:** 5

**set_dressing:** 4

**grounding_scale:** 6

**cast:** 3

**story_read:** 5

**technical:** 5

**pro_level:** False

## verdict

Not at fern level yet; mean about 4.8. The best frame is the empty Ch 11 one: a lit island, the light line under the door, a believable bench with a lower shelf. The weakest are the two-shot and the overhead. Problems that hurt every frame:
(1) Dawn's clothes read as bare skin. In the two-shot crop the female suit is the same stone value as her body. It has no lapels, collar or hem thickness, and the bust and waist show through, so she reads as a nude mannequin, not a dressed woman.
(2) The X-ray scanner reads as a white chest freezer: a featureless grey box with no tunnel, no belt and no lead curtain. It is cut off at the right edge in wide and empty. Nothing in the room says "airport".
(3) The troffer that is meant to motivate the light never appears. In the two-shot the ceiling is in frame and black, so the light comes from nowhere.
(4) Overhead: the steel bench top is a blown white lightbox with snowy blotches (raw p99 is 249 and 0.9% of pixels clip). That is exactly the clipping the brief bans. Officer A's arm is a rigid pole from shoulder to tote, with a white hand.
(5) Two-shot: the suitcase's top edge is tangent to Officer A's nose. His left sleeve ends in a stump at the bench top. Both he and Dawn look down at the bags, so the question-and-answer eyeline across the bench is lost. The vision panel sits between Dawn and the tote, not between the two people.
(6) Continuity and values: the "black extra bag" is a light grey duffel in the empty frame (raw about 85 against the suitcase at about 38). It reads as a different bag from the dark one in wide and overhead.
(7) Tag close-up: the twine stands straight up out of the eyelet like a stiff wire. It is not tied round the handle, the tag lies flat on the lid, and the zip pulls look like pretzel bows. The paper is cold grey-white, not manila. The officer's dark mass beyond the trolley tubes cannot be seen.
(8) Technical: OIDN smearing and blotches on the fabric and on Dawn's back, posterised banding on the two-shot wall, and a grade that crushes 21–31% of pixels below 8/255. The block wall and the room detail vanish on the left of the two-shot and the wide.
The empty shot's "cleaner patch" is a hard-edged dark square that reads as a decal. The bench top texture is cloudy plaster, not brushed steel.

## fixes

- **priority:** 1
  
  **camera:** all (two_shot, wide, overhead most)
  
  #### problem
  
  Dawn's garment reads as bare skin: the female suit has the same stone value as her body, with no lapels, collar or hem, and her anatomy shows through.
  
  #### fix
  
  In the stage module, after people.dawn(), find her clothing meshes (children whose name contains 'suit' or 'elegant') and give them their own darker matte material: base about (0.16, 0.17, 0.19), roughness 0.85, plus a weave from a Noise texture (scale 400) feeding a 0.05 bump. Keep the statue skin at about 0.55 grey so garment and body separate by at least 2.5x in value. If the elegant suit still clings, switch to female_casualsuit01 or add a Solidify modifier (thickness 0.006, offset 1) on the jacket, so the hem and cuffs throw a visible edge shadow. Check the two-shot raw: the jacket should sit about 40–60/255 against skin at 120–150.
- **priority:** 1
  
  **camera:** overhead
  
  **problem:** The steel bench top clips to a white lightbox with snowy blotches (raw p99 249, 0.9% clipped).
  
  #### fix
  
  In the bench material, set base colour to about 0.30 grey, metallic 0.9, roughness 0.42, anisotropic 0.6 with the tangent along the bench's long axis. Replace the cloud-noise smudge with a stretched Noise texture (scale (1,60,1), detail 8) driving roughness 0.35–0.5, so the top reads as brushed lines. For this camera only, set EXPOSURE about 0.7 stops lower, or tilt the troffer area light 10–15 degrees off vertical so its mirror reflection leaves the overhead lens. Target: raw bench top 170–200 with brushed streaks visible, and no pixel over 245.
- **priority:** 1
  
  **camera:** wide, two_shot, empty
  
  **problem:** The X-ray scanner reads as a chest freezer: no tunnel, belt, curtain or monitor. It is cut at the frame edge in empty.
  
  #### fix
  
  Rotate the xray-scanner prop so its +X tunnel side faces the cameras (about turn_deg 90 to 180; check which). Build an exit conveyor in Python: a frame 1.2 x 0.6 x 0.75 m with 12 roller cylinders (r 0.025 m, at 0.09 m spacing) and a dark rubber belt (roughness 0.9). Over the tunnel mouth add a lead curtain of 8 strips (0.07 x 0.45 m, dark grey, slight random rotation of ±3 degrees). Stack two grey plastic trays on the rollers. Add a small operator monitor on an arm with a blank cool emissive face (strength 3) and a 0.1 m darker bezel, plus a weak area light (about 5 W) in front of it so it spills on the belt. In empty and wide, pan or move the camera so the whole scanner sits inside frame and is not cut at the right edge.
- **priority:** 1
  
  **camera:** two_shot
  
  #### problem
  
  The suitcase is tangent to Officer A's face. His left arm ends in a stump at the bench top. Both people look down at the bags, so the questioning eyeline is lost.
  
  #### fix
  
  Move the suitcase 0.25–0.3 m toward Dawn along the bench, or move Officer A 0.3 m right, so his whole head and shoulders clear the case by at least 40 px. Pose Officer A with head (down -5, turn toward Dawn about 20–25 degrees) and chest turned 10 degrees toward her. Put his left hand on the bench edge with curled fingers, or behind his back, so no sleeve ends without a hand. Turn Dawn's head 10 degrees up and toward him. Reframe so the door vision panel falls in the gap between Dawn's and Officer A's heads, not between Dawn and the tote.
- **priority:** 2
  
  **camera:** two_shot, wide
  
  **problem:** The motivating fluorescent troffer never appears, so the ceiling is black and the light comes from nowhere.
  
  #### fix
  
  Build the troffer as a 1.2 x 0.6 m recessed housing (dark steel rim 0.03 m, beveled) with a prismatic diffuser plane. Give the diffuser an emission shader (cool white about 5500 K, strength 4–6) that is visible to the camera. Keep the area light just under it for the actual illumination. In the two-shot, tilt the camera up 2–3 degrees, or lower the ceiling, so the whole troffer sits inside frame (do not cut it at the edge). Add a soft falloff gradient on the ceiling tiles around it.
- **priority:** 2
  
  **camera:** overhead
  
  **problem:** Officer A's arm is a rigid straight pole reaching about 0.5 m to the tote, with a stark white hand.
  
  #### fix
  
  Move Officer A 0.25 m closer to the bench and toward the tote. Pose r_arm with forward about 50, out 10 and elbow 35–45 degrees so the forearm angles down onto the tote handle. Curl the fingers over the handle. Give the hands the same grey stone value as the faces (about 0.5), not near-white.
- **priority:** 2
  
  **camera:** empty, wide
  
  #### problem
  
  The 'black extra bag' is a light grey duffel in the empty frame (raw about 85, against the suitcase at about 38), which breaks continuity and the prop-value rule.
  
  #### fix
  
  Load extra-bag-closed with val 0.35, sat 0.5 and rough_add 0.3, as the prop table says. Confirm the extra-bag-open loaded in wide uses the same values. If the empty shot uses a different model, give it the same material override. Target: raw value 25–45 on its lit face, close to the charcoal suitcase.
- **priority:** 2
  
  **camera:** tag
  
  #### problem
  
  The twine stands up like a stiff wire and is not tied to the handle. The tag lies flat. The zip pulls look like pretzel bows. The paper is cold white. The officer's mass cannot be seen.
  
  #### fix
  
  Make the twine a curve from the eyelet that loops round the handle grip (2 turns, radius 0.012 m) and comes back through the eyelet in a lark's-head knot. Use bevel depth 0.0012 with a fibre texture (twisted Wave bump, roughness 0.95, warm tan about (0.55, 0.45, 0.32)). Let the tag hang under gravity: rotate it about 35–55 degrees off the lid, resting on the lid edge with one corner touching. Give the paper a warm manila base (0.72, 0.62, 0.42), roughness 0.9, a faint fibre bump and slightly frayed edges. Replace the zip pulls with small rectangular gunmetal tabs (0.025 x 0.012 m, metallic 1, roughness 0.35) and set focus on the eyelet. Place Officer A (or a dark proxy) 1.5–2 m beyond the trolley tubes with a faint rim from the troffer, so a dark shoulder silhouette reads in the bokeh.
- **priority:** 2
  
  **camera:** all
  
  #### problem
  
  The grade crushes 21–31% of pixels below 8/255, and the block wall and room disappear on the left of the two-shot and wide.
  
  #### fix
  
  In this stage, add a weak cool practical: a corridor light behind the door vision panel (area light 0.1 x 0.6 m, 30 W) that grazes the near block wall, and a very low wall wash (area light 2 x 0.3 m at 2.4 m height aimed down the far wall, 15–25 W, about 7000 K) so the mortar lines read at 15–25/255 after the grade. Raise world strength only to about 0.02 to lift the blacks without adding fill. Target: graded frames with under 10% of pixels below 8.
- **priority:** 3
  
  **camera:** all (two_shot, wide most)
  
  **problem:** Denoiser smearing on the fabric and on Dawn's back, and posterised banding on the two-shot wall.
  
  #### fix
  
  For finals, render at --spp 128, or keep 64 and set OIDN prefilter 'ACCURATE' with albedo and normal passes. Add a 0.6% film-grain pass in the grade, so the denoised flats do not band. Clamp indirect light at about 3 to stop blotches in the haze.
- **priority:** 3
  
  **camera:** empty
  
  #### problem
  
  The 'cleaner patch' where the tote stood is a hard-edged dark square that reads as a decal, and it sits slightly off-centre.
  
  #### fix
  
  Drive the bench's dust/smudge mask with a rounded-rectangle mask the size of the tote footprint (0.35 x 0.16 m) blurred by a 0.03 m falloff. Inside it, lower the roughness by only 0.08 and lift the reflection slightly, so the patch is cleaner and shinier, not darker. Place it under the frame centre (about 640, 360) by moving the camera target or the patch.
- **priority:** 3
  
  **camera:** wide, overhead
  
  **problem:** The set dressing is thin: the room does not say airport customs beyond a bench.
  
  #### fix
  
  Add a box of nitrile gloves (0.24 x 0.12 x 0.09 m, blue-grey) and a blank clipboard (no text) at the bench's officer end. Add a stack of four grey inspection trays by the scanner and a steel waste bin by the door. Add a wall-mounted blank-face panel with a pictogram-only sign plate near the door. Keep everything outside the lit island darker than the bags.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  From behind, Dawn's bun reads as a knob stuck on the side of her head. Officer A's white splayed hand sits flat on the duffel, not an open cupped gesture.
  
  #### fix
  
  Move Dawn's bun 0.03 m toward the back of the head centre and lower it 0.02 m, so it reads at the occipital. Pose Officer A's right hand 4–6 cm above the duffel, palm up and fingers half curled (finger curl about 30–40 degrees), so it reads as 'this one?'. Bring his hand value down to the face stone grey.
