# critique:evidence_table#1

*Helper report, 2026-11-26 20:14 UTC*

## scores

**composition:** 5

**lighting:** 5

**materials:** 4

**set_dressing:** 5

**grounding_scale:** 5

**cast:** 6

**story_read:** 5

**technical:** 6

**pro_level:** False

## verdict

This is a competent first pass, but it is not yet fern-level. The camera grammar is right: an overhead plan, a low push toward the practical, a night laptop shot, a row of bags and an insert close-up. The paper props have real thickness and nothing clips. What gives it away as CG is the paper itself. Every sheet, boarding pass and the receipt is a uniform, perfectly flat white-grey slab with no fibre, curl, translucency or edge variation, and the photographs read as grey cards in white frames. That is the opposite of the 'documents shot as paper' look this stage exists for.

The practical is also broken in two of the five frames. In OVERHEAD the lamp shade is a dead black disc, a hole in the left third of the frame, and the room loses 40% of its pixels to pure black. In PUSH the reflector is a blown white orb floating in black with no arm, shade exterior or cone in the haze, above a grey foreground slab that fills the bottom third.

PURSES carries Ch 04 best. Even so, the bags sit in near-darkness (p99 luminance 95/255) with no visible pool. The cognac tote grades to olive-taupe and the burgundy to grey-mauve, and a small oval maker's mark is still visible at the top centre of the tote's front. The 'thermal receipt' is a bright white bent plank, the brightest thing in frame, with no rolled curl.

In PASSPORT the cover has a blotchy mottled-noise albedo that reads as stained cloth, not grained leatherette. The 'cover springs open at the fore-edge' does not read: the passport is a closed brick. The boarding passes outshine the subject.

LAPTOP is the most finished frame: the screen glows inside a darker bezel and lights its keys. But the table, mug and room fall into void, and the foreground is two out-of-focus grey slabs.

Raw versus graded: no clipping in the graded frames (the raw PUSH clips 0.36% at the bulb). Noise is clean except the passport cover's low-frequency blotch. Measured numbers: overhead 40.7% of pixels below 4/255 graded, push 45%, laptop 41%, purses 38%.

## fixes

- **priority:** 1
  
  **camera:** overhead, push
  
  #### problem
  
  The lamp, the stage's only practical, does not read as a lamp. From above, its metallic shade mirrors the black room and becomes a solid black disc about 120 px across in the left third of OVERHEAD. In PUSH only the lit reflector shows: a white orb floating in black, with no shade exterior, arm or base, and no cone in the air.
  
  #### fix
  
  In lamp(), replace the ('Metallic','MAXIMUM',0.45) node with ('Metallic','MINIMUM',0.12) and keep Roughness x0.55 → set it to about 0.35 absolute, so the shade and arm become painted enamel that picks up the pool and room_bounce. Give the lamp a dark-grey enamel base colour (about 0.06), not black. Add a tiny back-rim light only the lamp sees: an area light 0.15 x 0.15 m, 1.5 W, warm, 0.4 m behind and above the shade, with light linking or visible_diffuse limited to the lamp holder, so the shade's outer edge and arm get a 1-2 px rim in PUSH. For PUSH, move aim down or pull the camera back so the lamp's arm and base enter the frame (aim z TOP+0.169 → TOP+0.12, lens 32 → 28). Raise haze density inside the cone only: a second haze box about 0.6 x 0.6 x 0.5 m under the shade at density 0.035, so the cone is a visible wedge from the reflector to the table.
- **priority:** 1
  
  **camera:** all, especially overhead, passport, laptop
  
  #### problem
  
  Paper reads as CG planes: uniform albedo, no fibre, no translucency, almost no curl. Sheets in the folder are nearly coincident and pristine, the boarding passes are flat white cards, and the white is greyish-cold after the grade.
  
  #### fix
  
  In evidence_table_mats.paper(): add a fibre bump (Noise texture scale about 900 per metre, detail 8, Bump strength 0.03, distance 0.0002 m). Add a very low-frequency albedo variation of ±3% (Noise scale 6) and a warmer base (0.74, 0.71, 0.64). Add Subsurface weight about 0.08 or Transmission 0.06 so lamp-side edges and curls glow. In sheet_shape: raise wave from 0.0006-0.0008 to 0.003-0.005 and corner lifts from 0.0045 to 0.010-0.015 on one corner per sheet. Offset sheet_b from sheet_a by about 18 mm in x and 9 mm in y, with a 5° rotation difference, so both edges read. Give boarding passes a slightly off-white card (0.66, 0.66, 0.63) with matt roughness 0.75. Lift the perforated stubs (lift=0.004 → 0.008-0.010, hinged on the perforation).
- **priority:** 2
  
  **camera:** overhead, push
  
  #### problem
  
  The photographs read as flat grey cards in white frames. With no sheen and no tonal variety they could be anything, and they are the main mass on the right of OVERHEAD.
  
  #### fix
  
  Give photo_l and photo_p a glossy print finish: Coat weight 0.7, coat roughness 0.12, base roughness 0.35, so the lamp lays a soft highlight across at least one print in OVERHEAD (tilt photo_2 about 2° on x with curl 0.003). Vary the blank image tones: one near-black (0.03), one mid (0.12) with a slight vertical gradient, one cooler (0.08 with a blue tint 0.9/0.95/1.0). Keep the white border at about 5 mm and give the border a 0.2 mm paper edge. Remove or fix the thin dark diagonal line ending in a dot on photo_3 (about x 1000, y 180-245 in final_overhead_graded). It is a stray shadow or an artefact.
- **priority:** 2
  
  **camera:** purses
  
  #### problem
  
  The bags sit in near-darkness with no visible pool (p99 95/255), so this is a dark frame, not a lit island. The tote grades to olive-taupe (the brief requires warm cognac), the burgundy shoulder bag reads grey-mauve, contact shadows are weak, and the brightest thing in frame is the receipt.
  
  #### fix
  
  For ch04, raise the lamp energy about 1.8x (LAMP_LEVEL['ch04'] = 1.8) and move the mark closer: LAMP ch04 to about (-0.62, -0.30, -60). Tighten spot_blend to about 0.55 so a soft-edged pool falls on the table in front of the bags and fades to dark behind and right. Tote: change hue 0.545 → about 0.52 (toward orange) and sat 0.9 → 1.25, so it still reads cognac after the cooling grade (check the graded pixel: R noticeably above G above B). Shoulder bag: sat 0.55 → 0.8, val 0.5 → 0.55. Widen the tote retouch box (455,205,535,275) to catch the small oval maker's mark still visible at the top centre of the front (about x 958, y 238 in final_purses_graded). Add a contact-shadow check: drop each bag 1 mm into the table, or add a 2 cm-wide ambient-occlusion darkening of the wood under each base.
- **priority:** 2
  
  **camera:** purses, overhead
  
  #### problem
  
  The thermal receipt reads as a bent white plank in PURSES: a uniform curve in plan, no roll, no serrated edge, too white. In OVERHEAD the receipt reads as a white card with a grey flap folded hard across it.
  
  #### fix
  
  Rebuild pp.receipt as a strip 80 mm x 240 mm, 0.06 mm thick, with 120 or more segments along its length. Curl it up into a rolled memory curve at one end (radius 20-30 mm, about 200° of roll over the last 70 mm) and give it a gentle 4-6 mm lengthwise cup. Add a zig-zag tear edge (1 mm teeth) at the cut end. Thermal material: albedo 0.62 slightly cool, roughness 0.55, transmission or SSS 0.15, so the lamp glows through the roll. In PURSES it should be about one stop under the tote's lit face, not the brightest object. In OVERHEAD, move the receipt off the other sheet onto bare wood near the pool edge (for example (0.42, -0.02)) so the curl reads in plan as a tube shadow.
- **priority:** 3
  
  **camera:** push
  
  #### problem
  
  The bottom third is a large out-of-focus grey slab (the letter and pen), which the brief explicitly forbids. Above it, half the frame is empty black, and the sharp subject (the sheet edge) is a thin line in the middle.
  
  #### fix
  
  Slide the letter 8-10 cm toward +x and rotate it so only one corner and the pen enter the lower right, or hide 'letter' for this camera. Raise the camera to TOP+0.10 so the in-focus sheet and folder occupy more of the frame. Keep fstop 2.2 but move fx_push to the corner of sheet_a with the biggest curl, so the sharp plane shows paper thickness. With fix 1, the lamp arm then gives the upper half a shape instead of an orb on black.
- **priority:** 3
  
  **camera:** overhead
  
  #### problem
  
  Framing: the left 30% is dead black around the lamp's black disc, the case-folder stack is cut by the top edge, and the pool is too even. The prints and letter on the right are almost as bright as the folder, so the 'falls off into dark wood' read is weak.
  
  #### fix
  
  Shift the camera and aim x from -0.05 to +0.03 and move the folder stack to y 0.33 so it sits fully inside the top edge with 15-20 px of dark wood above it. With the enamel fix, the lamp head should read as a shape at the left edge. Narrow the spot from spot_size 96° to about 75° with blend 0.55, so the right-hand letter corner and outer prints sit 1.5-2 stops below the folder centre. Lower room_bounce from 2.4 to about 1.6 so the outer spread is deep, not even.
- **priority:** 3
  
  **camera:** passport
  
  #### problem
  
  The passport cover has a blotchy, low-frequency mottled albedo that reads as stained cloth or noise. It is a closed block: the brief's 'cover springs open at the fore-edge' and page block are not visible. The bright boarding passes outshine the navy subject, and the bright folder leaf at the right edge pulls the eye out of frame.
  
  #### fix
  
  Cover material: a flat base colour (about 0.025, 0.035, 0.07), plus a fine leatherette grain bump (Voronoi scale about 1500 per metre, bump strength 0.12) and a satin coat (coat 0.3, roughness 0.3), with no albedo noise. Geometry: hinge the front cover at the spine and open it 3-4° so a 1.5-2 mm wedge shows at the fore-edge. Inside, show a cream page block (0.7, 0.66, 0.58), 3.5 mm thick, inset 1.5 mm, with a slight page-edge striation bump. Retarget the lamp for this beat, or add a soft 30% gobo or falloff, so the passes are about 0.7 stop under the passport's lit edge. Pan aim x by about -0.02 or lower the right-hand folder leaf's albedo so the right edge is not a white strip.
- **priority:** 4
  
  **camera:** laptop
  
  #### problem
  
  The screen glows, but the scene around it falls into void: no table back edge, faint spill on the mug and table, and no room. The foreground is two unreadable grey slabs, the Ch 02 passport is a black tile with no thickness, and a highlighter is cut at the bottom-right corner.
  
  #### fix
  
  Raise the screen-spill area light in laptop() to about 2x and widen it to the screen's size, placed 2 cm in front of the screen, so a cool pool about 30 cm deep appears on the table and the mug's near face. Make sure the table's back edge catches a 1-2 px line from it. Move passport_c2 so it overlaps the lamp's half-power pool and shows its page-block edge, or tilt the camera down 2° so its thickness reads. Hide the highlighter for this camera or bring it fully inside the frame. Move the right-hand foreground sheet out about 10 cm so the lower right is dark wood, not a grey slab.
- **priority:** 5
  
  **camera:** overhead, purses
  
  #### problem
  
  The table wood is plausible but too clean and regular for a worn investigation table: even planks, little wear on the lit areas.
  
  #### fix
  
  In worn_wood: add fine scratch streaks (stretched Noise scale 400 x 4, roughness modulation ±0.08) and a darker, rougher wear band 2-3 cm in from the front edge. Make one of the existing mug rings visible inside the pool in OVERHEAD (the ring at (0.135, 0.3) is under the mug; move one to about (-0.25, -0.18)). Bevel the table's front edge at 3-4 mm so it catches a highlight in PURSES.
