# critique:departure_gate#1

*Helper report, 2026-11-26 16:12 UTC*

## scores

**composition:** 5

**lighting:** 4

**materials:** 4

**set_dressing:** 4

**grounding_scale:** 5

**cast:** 3.5

**story_read:** 5

**technical:** 5

**pro_level:** False

## verdict

This is not pro level yet. The ideas are right: the window frame (her back against the floodlit aircraft) is the best of the three and nearly carries its beat. The build undermines them.

1. The aircraft looks like a toy. Its nose is a blunt half-ellipsoid with no ogive and no droop. The cockpit windows are four big pale-blue squares set low on the nose, so it reads as a bus or a Zeppelin. The skin is plastic grey with round specular blobs. In the wide there is also a dark noisy smudge on the nose.

2. Dawn breaks two rules the brief already wrote down:
   - She wears female_elegantsuit01, whose pinstripe the brief flagged.
   - She wears shoes05, the branded-looking sneakers the brief flagged.
   - Seated, the short skirt reads as bare thighs or shorts, and the skirt_under paint hack shows. With dark socks to mid-shin she looks like a mannequin in gym kit, not a traveller.
   - Her knees are spread and she perches on the front edge of the seat.
   - In the seated frame her shoes are cut by the bottom edge.

3. The lighting is fill, not a lit island. In the wide every seat row is the same mid blue-grey and there is no pool of light around Dawn. She is a small ghost against the bright window, not a lit figure. The podium screen and the door sign barely glow and throw no spill. The seated frame's light is frontal and soft, not the top light from the one fitting the brief asks for.

4. The gate-seating prop's perforated panels render as lumpy snakeskin in the 42 mm close-up and as a crawling texture in the wide. Twenty-odd identical instances, with no other dressing, read as one CG asset repeated across a flat carpet.

5. The carpet shows no tile pattern. The ceiling fittings hang as dark slabs and light nothing. The raw wide has white speckle across the ceiling. Two light-mast shafts in the window frame read as glowing white tubes, and there is a round hotspot on the dark column at the right edge.

The colour grade and the restraint are on tone; the craft is well short of the koi-pond or cube-to-cafe-racer bar. Scores by camera:
- wide: 4.5
- seated: 4.5
- window: 5.5

## fixes

- **priority:** 1
  
  **camera:** seated, window, wide
  
  #### problem
  
  Dawn's wardrobe breaks the brief (pinstripe on female_elegantsuit01; shoes05 look branded). Seated, the short skirt reads as bare thighs or shorts, and the skirt_under paint hack shows through. Bare legs and dark socks look like gym kit, not a traveller.
  
  #### fix
  
  In departure_gate.py dawn(): change the outfit to female_casualsuit01 (trousers) with a flat tint of about (0.10, 0.10, 0.11), so the stone skin covers only the head, neck and hands. Change shoes05 to plain shoes01/02/03 tinted (0.05, 0.05, 0.05). Delete the skirt_under() call. If the casual suit's top is busy, tint it flat about 0.35 grey so it separates from the trousers. In sit_legs, close the knees to about 0.16-0.20 m apart, feet flat and parallel about 0.12 m apart. Seat the pelvis about 0.10 m further back so she sits on the pan, not its front lip. Check that the thighs rest on the pan with about 0 mm gap and no intersection.
- **priority:** 1
  
  **camera:** window, wide
  
  #### problem
  
  The aircraft reads as a toy. Its nose is a blunt hemispherical ellipsoid with no taper and no droop. The cockpit 'windows' are four large pale-blue squares set too low, the skin has plastic round specular blobs, and the wide shows a dark noisy smudge on the nose.
  
  #### fix
  
  In departure_gate_set.aircraft(), rebuild the nose as a lathed ogive: sample a profile over 6.0-6.5 m from radius R=1.98 down to a 0.25 m tip, with the tip axis dropped about 0.55 m below ZC (the nose droop). Replace the box cockpit panes with 6 panes (2 centre and 2 side on each side), each about 0.50 x 0.38 m, sitting high on the crown: their lower edge at ZC+0.9 to ZC+1.1, about 1.2-2.0 m behind the tip, raked back about 45 deg. Glass is near-black, roughness 0.05, with a faint emission of 0.2 for the instrument glow, inside a dark frame 15 mm proud. Fuselage paint: raise roughness to 0.45-0.55 and set specular to about 0.3. Add panel lines by bump: a brick texture at about 1.5 m x 0.5 m pitch with mortar 0.004 and strength 0.05, plus a slightly darker belly gradient. Check what makes the dark smudge on the nose in the wide (haze self-shadow or noise from a light inside the nose); move or clamp that light.
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  There is no lit island. Every row is the same mid grey, Dawn has no pool of light, and the practicals glow without spilling. The window_spill area light (60 W across the whole wall) is doing the work of fill.
  
  #### fix
  
  Put a per-camera trim on window_spill of about 0.25 in the wide. Set FX_LEVEL so that only the fitting over Dawn's front row (and at most one more, over the podium) burns at 1.0, with two or three far fittings at 0.15 and the rest off. Add a spot under that fitting: size about 55 deg, blend 0.7, radius 0.3, energy set so the pool on the carpet is about 2.5 m across with a visible falloff edge. Podium screen: make it emissive, about 2-3 strength, cool-white. Add a 0.4 x 0.25 m area light 5 cm in front of it at about 3-6 W facing the desk and floor. Door sign: add a 2-4 W point light under it. Aim for the foreground rows at about 15-20% of Dawn's pool luminance in the raw.
- **priority:** 2
  
  **camera:** seated, wide
  
  #### problem
  
  The gate-seating prop's perforated back and pan render as lumpy, irregular snakeskin up close and as a crawling texture in the wide. The seat backs also look warped.
  
  #### fix
  
  In seat_source(), after loading gate-seating, replace the prop's material on the back and pan faces with your own perforated steel. Use a brick or voronoi grid with an 8 mm pitch and 2.5 mm hole radius, driving the base colour (holes at 0.01, steel at 0.32), metallic 0.85 and roughness 0.4. Set the bump strength to at most 0.08 and remove the GLB's normal map from those faces. If the panel mesh is visibly warped, flatten it: select the faces by normal and scale them to 0 along their normal around their median, or replace back and pan with bevelled boxes about 0.45 x 0.5 x 0.012 m. Keep the frame's armrests at roughness 0.35.
- **priority:** 2
  
  **camera:** seated
  
  #### problem
  
  The shoes are cut by the bottom edge of the frame. The light is frontal and soft, not the top light from the one fitting, so the face is flat and the figure has no modelling.
  
  #### fix
  
  Set the seated camera to aim (-0.95, 2.95, 0.58) and move loc 0.35 m back along the view axis (or set lens to 38). Check there are at least 30 px below the shoes, or frame deliberately above the ankles. Lighting: put a 1.15 x 0.11 area light (the fitting) directly over her seat at H-0.045 and make it the key. Cut the KEY trim for this camera to about 0.4 and BACKFILL to 0. The brow, nose and chin should cast short downward shadows and the eye sockets should go darker. Add a faint cool rim from the window side, about 10% of the key, so her back edge separates from the dark rows.
- **priority:** 2
  
  **camera:** window
  
  #### problem
  
  The jet bridge reads as a plain building block with square windows, and it does not visibly meet the aircraft's door. Two mast shafts render as glowing white vertical tubes. A round hotspot sits on the dark column at the right edge.
  
  #### fix
  
  In jet_bridge(), give the tunnel ribbed cladding: bump stripes at a 0.30 m pitch across the tunnel and strength 0.1. Add a dark bellows canopy (a cylinder with a ridged bump) closing onto the forward door. Make the side windows small and warm-dim at emission about 1.5, not white, and add 1-2 small service lamps under the cab. In mast(), give the shaft a non-emissive dark galvanised material (0.18 grey, roughness 0.6) and make only the head lamps emissive, with a faint haze cone if the outside haze allows. Find the light or bright reflection that makes the circular blob on the right-edge column and remove it, or set the column's roughness to 0.7 or more.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  There is white speckle across the raw wide's ceiling. The fittings hang as dark slabs below the ceiling and do not read as practicals. The mesh texture shimmers in the foreground rows.
  
  #### fix
  
  Set the render to clamp indirect at 3-5 and enable the denoiser (OIDN) for the finals. If the speckle remains, check the ceiling_pan material for a sparkle or noise term and the haze density (0.0035) against the low fixture energy: raise spp for this camera or lower the haze to 0.002 under the ceiling. Mount the fittings flush or on short visible rods: set the housing z to H-0.0175 and remove any gap. Make the active fittings' lenses brighter than their housings at all levels, and the off fittings a mid grey (0.22), not black slabs.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The set dressing is thin and repetitive: more than 20 identical seat units on flat carpet and an empty right third, so it reads as a CG asset grid.
  
  #### fix
  
  Vary the rows: rotate alternate seat units 180 deg about Z (back-to-back pairs) and leave 1-2 units out to make a boarding lane. Add 3-4 more bins, a second charging post, a floor-standing blank pictogram sign about 1.8 m tall, and a rope-less lane of floor tape (dark yellow 0.25, 0.20, 0.06) from the podium toward the door. Add a forgotten paper cup on one seat arm and one folded blank newspaper on a seat. Carpet: raise the tile contrast with alternate quarter-turned tiles at plus or minus 8% value and a pile-direction bump, plus a slightly darker, worn traffic lane in front of the podium.
- **priority:** 3
  
  **camera:** window, wide
  
  #### problem
  
  The apron is a flat foggy grey slab. Outside lacks depth cues: stand lead-in lines, ground vehicles and floodlight pools.
  
  #### fix
  
  In exterior() and markings(): add a yellow stand lead-in line and stop bar under the nose (paint 0.35, 0.28, 0.06, roughness 0.6). Light the apron with 2-3 spot pools from the masts (size about 35 deg) instead of an even wash, so the concrete falls dark between the pools. Add a dark tug and a belt loader near the aircraft from vehicles(), with small amber beacons. Add a wet-sheen patch (roughness 0.15 in a noise mask) to catch the mast reflections.
