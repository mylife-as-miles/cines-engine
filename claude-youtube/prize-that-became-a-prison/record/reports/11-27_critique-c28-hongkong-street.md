# critique:C28:hongkong_street

*Helper report, 2026-11-27 15:04 UTC*

## scores

**composition:** 6

**lighting:** 5.5

**materials:** 5

**set_dressing:** 5.5

**grounding_scale:** 5

**cast:** 4.5

**story_read:** 5

**technical:** 5

**pro_level:** False

## verdict

This is better than r1, but it is not at the fern bar. The wide now reads as night: the sky (graded 11-12) sits below the facades, Dawn's stretch of pavement is the brightest (53 against 34 farther along the same side, measured on the graded JPEG), the road has good long wet streaks, and the one-point canyon with tram wires, AC boxes and balconies is a real place. The dawn frame is the best of the four: a clear eyeline to the bags, the street soft beyond, and no ghost reflection. Four things keep the stage amateur.

First, the dawn frame has a contact failure that any viewer will catch. Neither bag is in Dawn's hand. The right hand ends at raw y≈450 and the kraft bag's two handle peaks start at y≈464, about 5 cm below her fingertips. The handles are two separate sharp Λ peaks that never gather into the fist, and the left bag's tissue hangs the same way below that hand. The hands are flat paddles; the grip curl does not show.

Second, the window insert has lost its beat. The reflected face is 14 against 10-12 on the felt (graded 8-bit), which is invisible at normal viewing and will vanish entirely on a YouTube encode. The frame is a dark product shot of two bags with a black hole in the middle, a flat grey slab over the left quarter, no glass cue at all, and 8.9 % of pixels below 8/255.

Third, the signs carry the location, and they read as paint chips. Every raw face sits at v150-165 and s0.5-0.6, so after grade A they are all pastel cards at s0.29-0.44 and v91-137. Lavender, mint, sky blue, pink and tan all have equal weight and are spread evenly over the whole upper half, with no hierarchy. Two of them are cut at the top edge of the frame.

Fourth, the pavement joints still glow as green, pink and violet hairlines (57 saturated bright pixels in the dawn frame's paving). They read as LED strips set in the floor, in dawn and company alike.

Smaller problems:
- The company frame reads as two bodyguards escorting her, not as hosts treating her well.
- Dawn's left calf glows as bare stone (60 against 31 on the other leg).
- A hard white triangle of light on the shop pier right of Dawn in the wide (up to 155) outshines her.
- A teal sign reflection smears across the tote in the dawn frame.

No text or logo reads anywhere. Two shapes come close to glyphs: the tram at the vanishing point shows as two stacked grey bars (an '=' at the exact point the eye rests on), and the far teal panel has a violet bar inside it.

Per camera: wide about 6, dawn about 5.5 (it would be 6.5 without the floating bags and the floor glints), window about 4.5, company about 5. Mean about 5.2.

## answers

Your measurements first. I confirm them on the published frames.
- Pavement near Dawn against farther along: 53 against 34 on my boxes, the same 1.6x as your 68/39.
- Sky against facade: 11-12 against 13-20. The inversion is gone.
- The turquoise sign: it is now clear of the laundry in both wide and dawn.
- The tote: graded h28 s0.50 v0.30, raw h28 s0.92. It now reads as cognac-camel, no longer khaki. Pass.
- The reflected face: 14 against 10-12. Your number is right, but that number is the problem (see 4).

1. Colour and spacing of the blank signs.

Spacing: the overlap rejection works. The r1 stepped glyph is gone, and there is now a dark sign-free slot at top centre (x 480-680, y 0-180, mean 14, p98 21) that will take a small two-line HONG KONG / 9 DAYS super. It is only about 220 px wide. A Cormorant super at a comfortable size (cap height about 40-50 px) needs about 300-380 px, so widen the slot (fix 7).

Colour: this fails. Every lightbox is at the same raw value (v150-165, s0.5-0.6), so AgX and the 0.55 saturation of grade A turn them all into equal-weight pastels: graded s0.29-0.44 at v91-137. The upper half reads as a swatch book of lavender, mint, sky blue, pink and tan, evenly sprinkled. Nothing says Hong Kong night, which is mostly warm-white and amber with a few hot accents. The signs also barely light their walls: the wall beside the left teal sign is raw 64 against 45 elsewhere.

There are also two edge cuts: the purple panel across the top edge (x 730-1075, y 0-25) and the tan panel at the top-left corner. On the right the tan, lavender, teal and blue panels stack with offset edges (x 690-760, y 260-420), which still makes L-steps. No panel reads as a letter.

2. Where the street light draws the eye.

The street lamp head (lamp_30, the 'street lamp lens' emitter at strength 30) is the single brightest pixel in the wide: L 224 at (506, 289). It is a hard cool-white sliver inside the left sign cluster, about 330 px left of Dawn and 250 px above her. Its pool on the road does not register, so it pulls the eye up and away from her without lighting anything.

Two other things compete harder around Dawn:
- The pale fascia over the right shops (L 88).
- A hard-edged white triangle on the shop pier just right of her (L 129-155). It reads as a light leak, and it is brighter than her head (92) and her bags (37-67).

Net: the eye goes to the signs, then to the wedge, then to Dawn. It should go street → pool → Dawn.

3. The three walkers with empty hands (company).

The empty hands read clearly. The problem is what the shot says. Two dark-suited men of the same build, in near-identical charcoal (tones 0.1 and 0.105), flank her in a line abreast at the same spacing, all heads square ahead, no one turning to anyone. That is a custody escort, not 'the people running the trip treated her well, every expense covered'.

The empty hands also break continuity: she has two bags in wide and dawn, which cut next to this.

Dawn's left calf (frame right) glows as bare stone, 60 against 31 on the other leg, because the door spill at 0.62 hits the sheer tights. The pavement hairline glints run straight up the middle of the frame between the figures.

The stride, grounding and contact shadows are fine.

4. Does the face read in the glass while the satchel stays clear in the three-quarter view?

The satchel stays clear in dawn. There is no ghost figure now, and the shoulder bag on the riser is visible too. But the face does not read in window. In the graded insert the head-shaped patch is 14 against a 10-12 surround. You can only find it with an autocontrast stretch. On a YouTube encode, near black, it will not exist.

r1's target was 'no more than 1.25x the felt'. At these levels a ratio is meaningless: what makes a reflection visible is the absolute step. You need about +10 to +14 code values over the felt with soft edges, so the face sits at about 24-28 graded over felt at 12-14. Without that, the insert loses its idea (Dawn looking at the prize) and becomes a catalogue shot.

In dawn, a teal sign reflection also lies as a green smear across the front of the cognac tote (x 930-960, y 300-360), which reads as a stain.

What each camera still lacks for its beat:
- wide: signs with hierarchy and real colour, and the eye led to Dawn rather than to a pier wedge and a lamp.
- dawn: bags actually held, and no floor LEDs.
- window: a visible reflection and some evidence of glass.
- company: warmth or hosting, not an escort.

## fixes

- **priority:** 1
  
  **camera:** dawn
  
  #### problem
  
  Neither bag is held: the kraft bag's two handle peaks start about 5 cm below the right hand (raw y≈450 hand, ≈464 handles), the handles do not gather, and the tissue bag hangs below the left hand the same way. The hands read as flat paddles.
  
  #### fix
  
  In hang_bag(), stop trusting grip_point() from hand_fk.tail. After ground(h), evaluate Dawn's body mesh, take the vertices weighted more than 0.5 to DEF-f_middle.01.{side} and DEF-f_index.01.{side}, and use their centroid minus 0.015 m along the palm normal as the handle apex. Then, in bag_mesh(), make both handles' apex the same point (apex = Vector((0,0,0)) for both s), so the two loops meet inside the fist. Make the loop a rounded quadratic, with no 0.55·sin² pinch to a sharp peak. Raise CURL_GRIP to f_index (75,85), f_middle (80,88), f_ring (80,85), f_pinky (78,80), thumb (35,40), so a fist closes around the handles. Add an assert that prints the distance from the bag apex to the nearest finger vertex, and require it to be under 0.012 m on both sides for the 'window' and 'walk' beats. Re-render dawn and inspect the hands at 4x.
- **priority:** 1
  
  **camera:** window
  
  #### problem
  
  Dawn's reflection is invisible (graded 14 against felt 10-12), so the insert loses its beat. 8.9 % of pixels are below 8/255, and nothing says glass.
  
  #### fix
  
  In TRIMS['window'], raise bq_glow from 0.18 to about 0.55 and set CAMERAS['window'] glass_refl to 0.012 (keep glass_grazing 0.36). In mats.shop_glass(), widen the smudge roughness for this camera to 0.04-0.12 (expose the map-range 'To Max' and set it from apply_camera), so the face is soft, not a sharp double exposure. Target, measured on the graded JPEG: the face patch (about x 600-760, y 60-280) at 24-28, the felt next to it 12-14, the face's edge blurred over at least 6 px. Remove 'signboards' from hide_glossy for window, so two or three out-of-focus sign colours sit faintly in the top corners. Add a dark bronze mullion edge (the d1 frame at y 19.95) inside the left frame edge. Lift the black floor so that no more than 3 % of pixels are under 8/255: raise the felt's base colour by about 30 % or give EXPOSURE for window -1.15.
- **priority:** 1
  
  **camera:** dawn
  
  #### problem
  
  The pavement joints still glint as green, pink and violet hairlines (57 saturated bright pixels in the dawn paving; also running up the middle of company). They read as LED strips set in the floor.
  
  #### fix
  
  In mats.pavers(), drop the joint term from the bump height entirely: h = noise(90)·(1-wet) only. The slab-edge normals tilted by the joint step on the 0.03-roughness wet areas are what catch the sign colours. Add a second ShaderNodeTexBrick with the same scale and Mortar Size 0.04, Mortar Smooth 0.6, and use (1 - its Factor) to force roughness to at least 0.55 within 2 cm of every joint: r = _fmix(nt, band, r, 0.6). Check: in the raw dawn and company frames, no paving pixel within 5 px of a joint has saturation above 0.3 and max channel above 60.
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  Every sign face sits at the same raw value (v150-165, s0.5-0.6), so the graded signs are equal-weight pastels (s0.29-0.44, v91-137): a paint-chip catalogue with no hierarchy and little spill on the walls.
  
  #### fix
  
  In signs(), replace the single strength range for 'box' with a skewed draw: 60 % dim at rng.uniform(0.25,0.5), 30 % mid at 0.6-1.0, and 10 % hero at 1.4-2.0. Allow hero signs only on the right side for 8<yw<30, so the brightest colour clusters around Dawn. Change SIGN_W toward a Hong Kong night: warm 5, amber 5, cream 3, magenta 2, teal 1.5, violet 1, blue 1, green 0.5, yellow 1, cool 0.5. At these lower strengths AgX keeps the hue, so target raw s≥0.75 at v100-140 and graded s≥0.45. Raise the sign-spill power from 8·reach·h·strength to 14·reach·h·strength, so the dim signs still colour their balconies. Check on the graded wide: the sign faces' value spread (p90 minus p10) at least 50 code values, and the walls within 1 m of a lit sign at least 1.6x the same wall 3 m away.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  A hard white triangle of light on the shop pier right of Dawn (graded up to 155) and the street lamp head (L 224, the frame maximum, top left of centre) pull the eye away from her; her head is 92.
  
  #### fix
  
  The wedge's edge is the 68-degree cone of 'boutique door spill' (or the nearest spill_ area light) striking the pier face. Confirm by rendering wide with that light at 0. Then light-link 'boutique door spill' to a collection of Dawn's meshes, the two bags and street_ground (the way paving_light is linked already), or raise its spread to 140. In lamps(), drop the M['lamp_head'] emission from 30 to 12 so the head stops being the frame maximum. Check on the graded wide: nothing within 150 px of Dawn brighter than her head, and the lamp head under 170.
- **priority:** 2
  
  **camera:** company
  
  #### problem
  
  Reads as a custody escort: two near-identical dark-suited men flank Dawn in lockstep, heads square ahead. Her hands are empty though she had two bags in wide and dawn. Her left calf (frame right) glows as bare stone (60 against 31).
  
  #### fix
  
  Story: give the Organiser her kraft bag. In apply_camera, stop hiding the bags for the company beat; in act(), hang bags['R'] from the Organiser's right hand with the same grip fix as priority 1, and leave Dawn's left hand with the small boutique bag. Turn the Organiser's head about 25 degrees toward Dawn (solve_head target her eye_centre plus 0.1 m), and turn Dawn's head 10 degrees toward him, so they are talking. Differentiate the men: T1 in male_casualsuit05 at tone (0.2,0.18,0.15), a lighter brown-grey, and drop 4-5 cm of spacing between T1 and Dawn so the line is not even. Leg: trim 'boutique door spill' for company from 0.62 to 0.35 and lower tights() value to 0.045 with a slightly higher sheen roughness, so the lit calf stays at or under 1.3x the shaded one.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The dark slot for the HONG KONG / 9 DAYS super is only about 220 px wide (x 480-680, y 0-180), and two signs are cut by the top edge (purple x 730-1075, y 0-25; tan at the top-left corner).
  
  #### fix
  
  In separated_sign(), reject any sign whose projected rectangle in the wide view overlaps the frame box x 420-860, y 0-200 px (normalised: x0 > -0.17 and x1 < 0.17 band with y top under 0.28 from the top edge; convert from your x/y projection). Also reject any sign whose projected top edge comes within 12 px of the top of the frame, or whose left/right edge crosses it, so nothing is cut at the edge. Keep the rng order with a dummy draw. Target: the box x 420-860, y 0-190 with graded p98 at or below 25.
- **priority:** 2
  
  **camera:** dawn
  
  #### problem
  
  A teal sign reflection lies as a green smear across the cognac tote (x 930-960, y 300-360), so the prize bag looks stained. The kraft bag is a flat grey-beige card (graded s0.17, v0.45), the brightest object after her head.
  
  #### fix
  
  For the dawn camera, set the reflection floor lower only in the display zone: give the shop_glass mix an extra multiply by a Geometry/Object-Z gradient so reflection is 0 between z 0.9-1.5 m (the shelf band), or set signboards visible_glossy=False for 'dawn' in apply_camera. Trim 'display shelf return' for dawn from 28 W to about 12 W, and raise the kraft crumple bump to 0.3 with three or four creases (a Voronoi distance-to-edge term at scale 6), so the bag reads as paper at v about 0.33. Replace the tissue cones with three crumpled planes (a subdivided grid displaced by noise 0.03 m) so the tissue reads as paper, not white plastic spikes.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  At the vanishing point the tram shows only as two stacked grey bars (an '=' where the eye rests). The far teal panel with a violet bar inside (about x 588-600, y 470-498) is a near-glyph.
  
  #### fix
  
  In tram(), use a painted body material (dark green 0.05,0.09,0.07 with roughness 0.5) instead of G['railing'], so the body reads against the haze. Split each end window band into three panes with 6 cm mullions. Add two warm headlights (small emissive discs at z 0.9, strength 8) and one plain blank route box on the roof. In end_building() and signs(), remove any inset second colour: col2 and field must stay ignored, so find the source of the violet bar in the teal far panel (likely two signs in line along Y) and extend the separated_sign rule to signs beyond y 90 as well.
- **priority:** 3
  
  **camera:** window
  
  #### problem
  
  The left quarter is a flat grey slab (graded v about 24, featureless) and the upper right is an empty shelf slab; the frame has no sense of glass or place.
  
  #### fix
  
  Swing the window camera aim 2-3 degrees right, or put a bronze frame upright with a 3 mm bevel at the slab's edge. Give the slab the walnut or stone material with a faint vertical brushed bump. Put one small blank folded-card item or a scarf box on the upper shelf at the right, so the top right holds something. Keep the tote's left handle clear of the slab edge.
