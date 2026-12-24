# critique:C13:evidence_table

*Helper report, 2026-11-27 08:02 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 6

**story_read:** 6

**technical:** 5

**pro_level:** False

## verdict

C13 (commit 9dd229f): the new page camera is not a usable plate yet. It breaks no hard rule: the sheet is blank and no text shows. Its geometry is sound: a flat A4 sheet, corner pins that match the paper (opposite edges about 763/856 and 1080/1150 px, so A4 in perspective) and a raw frame with nothing clipped (max 242) and only 0.6% of the graded frame below 8/255. Three things stop it working as a plate. (1) The sheet shades like a cushion, not paper. pp.sheet(step=0.014) builds a 15x21 grid with use_smooth=True under a Solidify, so the rim normals blend across the last 14 mm cell. The lit left edge brightens (raw 154-172) and the far right edge falls in a soft band about 10 mm wide (raw 93-104 against 126-137 just inside). The right corner turns into a dark rounded wedge, and the corner pin (1975,520) lands on the wedge tip, not the visible paper corner. edge_tone adds a second darkening round the rim. A pinned page multiplied by this shading would carry a dark rounded edge and corner, so the paper would read like a tablet or a plastic tray. (2) The lamp's hot spot is a specular glint of the bulb on the wood, not on the paper. The mirror point of the bulb from this camera lands at about (-0.22, -0.055), which is where the pen is, so the brightest, streakiest wood in frame (raw 138, almost the paper's 161-174) surrounds the pen. The wood there reads as brushed metal and pulls the eye off the sheet. (3) The paper is warm in the raw (161,150,135) but grades to dead neutral, faintly cool (149,149,149 at centre, peak about 156/255). On screen it is a grey card, not slightly warm paper, and dimmer than a fern document insert. The -40 degree turn also means text will run at about 33 degrees on screen, and a 16:9 crop of the lower half is 45% wood with the foot corner 58 px from the bottom edge. The other cameras are unchanged from round 4: an overhead void, the slate passport, the ring stain and the hazed burgundy bag. Across the stage, the paper and wood craft is short of fern, and well short of the koi-pond stills' surface finish.

## answers

1. The blank sheet as a plate for a real A4 page: not yet. The corner pins are accurate to the mesh, and the sheet is planar (stiff=0, SUPPORT cleared), so a homography fits. But the shading under the pin is wrong. Smooth normals on the 14 mm grid make a cushioned rim: the far right edge is about 25% darker over its last 10 mm, the right corner is a dark rounded wedge, and edge_tone darkens a further 6 mm all round. Composite a page by multiplying it with this luminance and it inherits a rounded dark rim. Composite it straight over and the pin's TR corner overhangs the visible paper corner by about 30 px, with nothing in the plate to blend into. The interior is otherwise clean: no mottle, smudge or texture would fight a page, and the falloff is gentle (graded 156 at mid-left, 104-115 at the right edge, about 0.6 stop). It is the paper colour that fails: neutral grey after the grade (149,149,149, faintly blue), not slightly warm, and too dim (peak 61% of white) for a document insert.

2. Framing from the foot of the sheet: the foot corner sits at y=1382 of 1440, 4% from the bottom edge. In the full frame that is tight but acceptable. As a crop it is not. The lower half of the sheet spans x 546-1594, y 474-1382. A 16:9 crop that holds it is about 1614x908, a 1.59x upscale for 1440p and 1.19x for 1080p. The foot corner then sits 6% above the crop's bottom edge, and wood fills about 45% of the crop because of the -40 degree turn. In that crop the page's text lines would run at about 33 degrees and be clipped by the left and right corners. Resolution alone would survive: about 3.9 px/mm on paper, so a 10-11 pt x-height comes out near 9 px at 1080p. But it will not look like a deliberate insert. Use a real second camera on the lower half at native 2560 instead of a crop, and cut the turn to about -15 to -20 degrees.

3. The focus change: on the still, focus (fx_page, 55 mm below the sheet centre, f/5.6, 50 mm, about 0.88 m) sits on the lower half. The upper-left edge stays sharp (10-90% edge widths of 1.75-2.5 px from y 330 to 620) and softens only a little toward the head (3.5 px at y 180). The wood's fine detail drops roughly in half from the bottom rows to the top rows. It is a gentle, believable falloff and right for a crop to the lower half. But nothing in the delivery lets the compositor match it. A flat pinned page will be uniformly sharp over a softening sheet. Export the defocus (depth per corner, or a Z pass) with the corners, or the head of the pinned page will look pasted on. I can only judge the static frame. If "focus change" means an animated pull, no frames of it were delivered.

4. The paper-to-wood edge: not clean. The lit edges (upper left and left corner) have no contact line or edge highlight at all and read as a cut-out laid on the wood. The far edges (right and foot) have a hairline contact shadow, which is good, but it sits under the 10 mm dark smooth-shading band, so it reads as a thick rounded slab. The right corner is a dark rounded wedge instead of a crisp paper corner.

5. Pen and highlighter: in the full frame, the pen pulls more attention than the highlighter. It sits exactly in the bulb's specular glint on the wood, the brightest, streakiest area outside the paper, with a chrome clip glint. The highlighter is the only hue in the frame (graded 65,61,36, a khaki that reads as a glue stick, not a highlighter) and is isolated on the right third, so it is a second stop for the eye. Neither enters the lower-half crop (pen at x 275-420, highlighter at x about 2250-2350), so in that shot they do nothing. Keep the highlighter as a story cue, but move it in to touch the sheet's foot or right edge, inside the crop and the pool. Take the pen out of the glint.

6. The two-sheet camera (pair.jpg, already in the folder) shows the same cushioned right and foot edges, dark rounded corners and stray top-left arc. Fix the shared sheet build before rendering those finals. The laptop screen camera (screen.jpg) has a speckled bright left bezel edge; check it before its final.

## fixes

- **priority:** 1
  
  **camera:** page
  
  #### problem
  
  The blank sheet shades like a cushion. pp.sheet(..., step=0.014) gives a 15x21 grid that place_flat smooth-shades under a Solidify, so the rim normals blend over the last 14 mm. The far edge reads raw 93-104 against 126-137 just inside, the lit edge is over-bright, the right corner is a dark rounded wedge and the pin's TR corner lands on its tip. edge_tone=(0.21, 0.297) darkens a further 6 mm round the rim. A pinned page multiplied by this shading would inherit all of it.
  
  #### fix
  
  In document_plates(), after each pp.sheet(...) returns ob: `for p in ob.data.polygons: p.use_smooth = False` (the sheet is planar, so nothing is lost), and set the solidify's `use_rim = True` with `nonmanifold_thickness_mode = 'FIXED'`. Give the plate sheets their own material: `mt.paper('plate paper', (0.80, 0.74, 0.60), 0.88, fibre=0.02, smudge=0.0, translucency=0.10, edge_tone=None)`. Check on the raw frame: along each edge, luma 3 mm inside the paper is within 5% of luma 20 mm inside; the right corner is a sharp point; the TR pin falls within 2 px of the visible paper corner.
- **priority:** 1
  
  **camera:** page
  
  #### problem
  
  The lamp's brightest light in frame is a specular glint of the bulb on the wood. From this camera the bulb at about (-0.34, 0.16, TOP+0.41) mirrors to about (-0.22, -0.055), the pen's spot, so the wood there reads raw 138 with brushed-metal streaks, almost the paper's 161-174. The eye goes to the pen, not the sheet.
  
  #### fix
  
  For beat 'document' in set_lamp(), set `o.visible_glossy = False` on the lamp's SPOT and bulb-sphere lights (restore True for the other beats), or add 0.25 roughness to table_top for this beat. Then add LAMP_LEVEL['document'] = 1.35 and BOUNCE['document'] = 1.0 so the paper leads. Targets on the graded frame: paper peak 185-200 on the sheet's upper-left third, about 140 at the far right corner; wood beside the pen at or below 45; wood at the frame corners 12-20, above 8 so it does not clip to black.
- **priority:** 1
  
  **camera:** page
  
  #### problem
  
  The paper is warm in the raw (161,150,135) but the fixed grade A turns it neutral, faintly cool (149,149,149). The brief asks for slightly warm paper, and at a 61% peak it reads as a grey card.
  
  #### fix
  
  Warm the raw so warmth survives saturation 0.55 and the shadow cooling: use the plate-paper rgb above (0.80, 0.74, 0.60), aiming for raw R/B of about 1.35-1.40 at the sheet centre. Check graded centre R-B at +6 to +10 and G-B at +3 to +5. Composite the real page into the raw PNG before regrade_frames.sh, multiplied by the blank sheet's normalised luminance, so the page takes the same falloff, warmth and vignette.
- **priority:** 2
  
  **camera:** page
  
  #### problem
  
  The -40 degree turn puts text at about 33 degrees on screen. A 16:9 crop of the lower half is about 45% wood, needs a 1.6x upscale for 1440p and leaves the foot corner 6% from the bottom edge. Cropping is the wrong way to make that shot.
  
  #### fix
  
  Change document_single's turn from -40 to -18, and move the page camera out to loc=(0.0, -0.52, TOP+0.86) so the whole sheet keeps about 8% margin top and bottom. Add a dedicated camera, CAMERAS['page_foot'] = dict(CAMERAS['page'], loc=(-0.02, -0.33, TOP+0.47), aim=(<lower-half centre>), lens=50, focus='fx_page_foot', fstop=4.5), where the lower-half centre is the sheet-local point (0, -0.074) rotated by the new turn: about (-0.023, -0.070, TOP) for -18 degrees. Add empty('fx_page_foot', that point + 0.0003 z). Add 'page_foot': ('document_single',) to frame_metadata's names, so it writes its own corners (expect some off-frame). Check that paper fills at least 65% of the page_foot frame, with the foot corner at least 8% above the bottom edge and no corner cut within 3% of a frame edge.
- **priority:** 2
  
  **camera:** page
  
  #### problem
  
  The depth of field (f/5.6, focus on the lower half) softens the head of the sheet (edge width about 3.5 px against 1.75-2.5 px mid-sheet), but the plate does not tell the compositor how much. A flat pinned page will be uniformly sharp over a softening sheet.
  
  #### fix
  
  In frame_metadata(), add to each page entry 'depth_m' per corner (the distance from the camera to each corner's world point), plus top-level 'focus_m' (the distance to fx_page), 'fstop', 'lens_mm' and 'sensor_mm' from scene.camera.data. Alternatively write a 16-bit Z pass (view_layer.use_pass_z, normalised to the sheet's depth range) next to page.png, so the comp can blur the pinned page by the same circle of confusion. Better still, also deliver an f/11 'page_sharp' render for the pin, with the DOF added in comp.
- **priority:** 2
  
  **camera:** page
  
  #### problem
  
  The paper-to-wood edge on the lit sides has no contact line or edge catch, so the sheet reads as a cut-out. The far sides carry a hairline shadow only.
  
  #### fix
  
  Keep the 0.22 mm solidify thickness but bevel the rim at 0.00008 m with 1 segment, so the lit edges catch a 1 px warm line. Lower place_flat's gap for these sheets from 0.00006 to 0.00002, and add a 1% random lift (0.3-0.6 mm) at the two far corners with sheet_shape(corners=(0, 0, 0.0005, 0.0003)) so a faint contact shadow appears on the far side. Verify: 1-2 px of edge light along the upper-left edge, about 8-15/255 above the paper next to it; a 2-4 px soft shadow line along the foot and right edges on the wood.
- **priority:** 3
  
  **camera:** page
  
  #### problem
  
  Props and set noise outside the paper: the highlighter is the only hue (graded khaki 65,61,36) and stands alone on the right third; the pen sits in the glint; a faint white arc in the top-left corner (raw x 0-80, y 0-150) reads as a stray hair or cable; white diagonal scratches in the top wood catch the eye; the plank-end joints with deep rounded bevels at the top read as floor decking.
  
  #### fix
  
  Move document_highlighter to lie along the sheet's foot edge about 25 mm off the paper, turned parallel to it (with the new turn about x=0.06, y=-0.17, turn -18), inside the page_foot frame. Raise hl_body saturation so it grades as a pale highlighter yellow (raw about 190,170,40), or leave it out of 'page'. Move the pen to (-0.20, -0.16, 70), outside the pool's core. Hide or move whatever draws the top-left arc (likely the lamp cable or base rim). For beat 'document', halve the scratch-layer strength on table_top and shift the sheet 0.05 m in x so no plank end-joint falls within 0.12 m of a corner.
- **priority:** 3
  
  **camera:** pair
  
  #### problem
  
  The same sheet build: the right and foot edges of both sheets have the 10 mm cushion band and dark rounded corners, the highlighter is again isolated on the right edge, and the same top-left arc shows.
  
  #### fix
  
  Apply fixes 1, 3 and 6 to document_left and document_right before rendering the pair finals, and re-export pair.corners.json. Check that both sheets' interiors fall off by less than 0.5 stop and that their far edges show no band darker than 5% within 10 mm of the edge.
- **priority:** 3
  
  **camera:** overhead
  
  #### problem
  
  Carried over: the right third and top fall into a void with no readable wood, the passport reads as a slate tile, and a pen lies across the blank page.
  
  #### fix
  
  As in round 4: lower BOUNCE['spread'] only if the lamp spill reaches the far wood; better, add a weak warm area light (0.6 x 0.4 m, 3 W) 1 m above (0.35, 0.15) so the far wood grades at 12-20 rather than below 8; give the passport cover a 0.92-level graded net so it reads navy, not slate.
- **priority:** 4
  
  **camera:** purses
  
  **problem:** The ring stain on the front plank still reads as a dark scratch crescent, and the burgundy bag sits in a lit haze bank.
  
  #### fix
  
  Delete the ring-stain decal or set its strength to 0.3 with a full, faint ring; reduce the haze density in a 0.6 m box around the shoulder bag, or move the haze volume's light-catching edge off the left of frame, so all three bags share one contrast.
