# critique:C34:hongkong_street

*Helper report, 2026-11-28 02:38 UTC*

## scores

**composition:** 6

**lighting:** 5.5

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 4.5

**story_read:** 5.5

**technical:** 6

**pro_level:** False

## verdict

Better than r2 but still not a fern plate. The wide is a believable one-point Kowloon canyon at night and its title slot is clean. `dawn` is the best frame: a woman at a shop window with real carriers in her hands. Four problems hold the stage back. First, `company` still reads as two men escorting Dawn, not as people she trusted. Second, the shop satchel in `window` is a charcoal leather satchel with a gold clasp, which is the black gift satchel in a slightly lighter shade. Third, across the stage the signs are flat UI rectangles, the shops are cold and look closed, and the street is nearly empty, so the 'nine days of sightseeing' beat reads as a deserted late night. Fourth, the hands are still blocks or mittens, and Dawn's legs change from dark stockings (dawn: 18-23) to bare pale stone (company: 50-54) between consecutive shots. There are also three small sign overlaps near the vanishing point, plus wires drawn across sign faces in `company`, that read as glyphs. Mean 5.44, lowest score cast at 4.5.

## answers

I checked the frames against d9fa391. All four graded JPEGs and raw PNGs in the working tree are byte-identical to that commit. All values below are Rec.709 luma on the graded 1280x720 frames unless I say otherwise.

1. WIDE: THE EYE'S PATH TO DAWN. It mostly works but is not clean.
- Dawn sits close to the lower-right third point (x 826-852, y 500-580). Her pale head is the hottest small point in that area (p95 153, max 172). She stands on the brightest stretch of her pavement: median 51.6 by her, 42.5 farther along. That gap is smaller than the 68 against 39 claimed at a881741.
- The two signs hanging over her stretch are the brightest large shapes in the frame: yellow (688-770, 296-378) median 99 and teal (803-856, 270-370) median 102. They sit on the diagonal above her and do pull the eye down toward her.
- The eye reaches the upper-left first, though. The big near panels there are the largest areas: beige 255-385 x 45-135 (median 66), tall white 338-383 x 200-320 (median 81), red (median 48), plus the tall tan panel cut by the top edge at 62-150. The teal road reflection (640-700, 560-700, p95 118) and the rails then pull the eye to the vanishing point, not to Dawn.
- Near Dawn, a second figure stands frontal and still at about x 775, y 505-555 (T1, 'walk_up', reads as standing), next to a warm tan lightbox. His pale head competes with hers.
- Her dark coat (median 42) barely separates from the doorway behind her (28-40).
- Net: you find her in about 1.5 s, not at once.

2. DAWN: CARRIER GRIPS AND PAVEMENT.
- The grips are now physically right. Both sets of handles converge into the hands. The kraft bag's two cords loop up into the right hand, and the tissue bag's cords go into the left fist. The r2 gap is gone.
- The hands themselves still fail. The right hand is a pale rectangular block with no fingers (median 58, p95 110: the second-brightest skin after the head). It reads as a cuff or a stump. The left hand is a closed grey mitten.
- The bun pokes out at the left side of the skull at ear height, so from this angle it reads as a growth, not a low bun at the nape.
- Pavement: the coloured joint glints from r2 are fixed. Off the reflection, chroma has median 5 and p99 22, and only 1.2% of pixels are above 20. The joints are neutral and dark.
- Two pavement faults remain. (a) The teal sign reflection is confined to exactly one file of slabs, with hard edges at the joints on both sides (median luma 56-75, chroma 13-22). It is the most saturated thing in the frame and looks like a lit runway lane, not water. (b) The per-slab random value (25 against 41 on neighbouring tiles along row 650) reads as a checker texture, not relaid stone.
- The shop window she is looking into is almost black. Its shelf bags have median 28, so the 'lit shop window' does not throw light on her.

3. WINDOW: REFLECTED FACE.
- The face is there and survives the grade: median 25.1 against 19.6 on the felt beside it and 13.1 to the right. That is about 1.3x, a little lower than the reported 25.2 over 13.9 because I measured the adjacent felt. It should survive the encode.
- It reads as a faceless ghost standing inside the shop between the hobo and the satchel, not as a reflection on glass. Nothing else in the frame says 'glass': no street colour, no sheen, no edge of the pane.

4. WINDOW: SHELF COLOURS.
- The slate tote passes: graded median 32, hue 213, saturation 0.28, clearly slate blue.
- The olive hobo is borderline. It reads as dark green-grey, with graded saturation 0.06.
- The 'stone' satchel fails. Its dye is (0.066, 0.059, 0.046), a near-black. Graded it is median 33, saturation 0.09: charcoal. It is the same satchel model with the same gold clasp and swivel hooks. On screen it reads as the black gift satchel, so it breaks the intent of C30 even though its value is technically 'a little above' the felt (25-31).
- The whole display is underlit. Median 22.6, p99 60, and no visible pools of light under the three spots, so the 'lit shelf' does not read.
- The left-quarter grey slab from r2 is now darker (34 graded) but is still a flat, featureless block.

5. COMPANY: DO THEY READ AS WALKING TOGETHER? Not yet.
- The strides now differ, the hands are empty and the suits differ (left man median 42, right man 22). That fixes the 'clones in step' part of r2.
- The formation is unchanged: Dawn in the middle, a man on each side, a 1.5 m gap from the near-left man, all three heads square ahead. Two men flanking a woman from behind is an escort. COVERAGE row 9's 'people she now trusted' needs closeness or shared attention, and that is possible without faces or gesture.
- The near-left man (T1) has his right shoe touching the bottom edge of the frame.
- Dawn's legs read as bare pale stone here (shins 50 and 54) but as dark stockings in `dawn` (18-23) and the wide. That is a continuity jump between two consecutive shots.

6. SIGN OVERLAPS THAT READ AS GLYPHS. I am flagging these:
- (a) Wide (646-671, 388-410): two tan panels overlap into a stepped inverted-L / Γ.
- (b) Wide (583-600, 470-497): a teal vertical panel partly covered by something dark, so only a teal bracket '[' or 'コ' outline remains, with a small teal square beside it.
- (c) Wide (614-636, 474-481): two tan bars butted into a step. This is minor.
- (d) Company: a tram wire runs exactly horizontal across the violet panel at about (312-358, 61), drawing a '一' stroke on it. A kinked wire crosses the small tan panel above the teal one at about (523-551, 103-118), drawing a check-mark stroke.
- (e) Dawn and company: the teal panel has two or three wires crossing its face, and the cream bar butts against its lower-left corner, making a stepped compound shape. This is the weakest of the flags.
- The satchel's twisted gold lock in `window` is a borderline letter-like squiggle at 2x. It goes away with fix 2.

7. TITLE SLOT AGAINST C30. It passes.
- Box x 450-830, y 40-230 on the graded wide: median 12.1, mean 13.5, p99 28.1, max 39.0. That agrees with Codex's 12.3, 28.4, 38.6.
- Every pixel above 30 sits at y 133-229, almost all at x 730-820 (the right facade's balcony edges) and at 454-456.
- No sign face or bright window is inside the box.
- The violet/burgundy sign at the top edge now ends at about x 872 or more, clear of 830.
- Nits: one straight vertical hanging wire at x 609-614 brightens from 13 at y 50 to 29 at y 200 and runs right through where the G of HONG will fall. A faint dark '+' at about (580-650, 135) measures 7 against 10, which is harmless at real brightness. The 'night sky' is really a dark far facade; nothing would show as sky. The title's right end (about x 755) will overlap the facade edge lines at 730-760, which is acceptable.

## fixes

- **priority:** 1
  
  **camera:** company
  
  #### problem
  
  Formation reads as a custody escort: Dawn centred, a man flanking each side, heads square ahead, a 1.5 m gap from T1. T1's shoe touches the bottom frame edge.
  
  #### fix
  
  In BLOCK['company'], stop flanking her. Make Dawn and the Organiser a loose pair with Dawn on the kerb side: Dawn (5.55, 16.6), Organiser (6.05, 16.75), 0.45-0.5 m shoulder to shoulder, the same pace. Put T1 half a step ahead on the shop side, e.g. (6.55, 17.4), not behind her left. With solve_head, turn the Organiser's head 10-14 degrees toward Dawn and T1's head 15-20 degrees toward the boutique glass. Both are looking, not gesturing, so COVERAGE row 9 holds. Give Dawn a 4-6 degree head turn toward the Organiser. Keep every foot at least 25 px above the frame bottom: put the nearest figure at y >= 16.3, or aim the camera 0.05 m lower.
- **priority:** 1
  
  **camera:** window
  
  #### problem
  
  The 'warm stone' satchel is dye (0.066, 0.059, 0.046), which grades to median 33 at saturation 0.09: a charcoal satchel with a gold clasp, i.e. the black gift satchel. The display is underlit (median 22.6, p99 60) with no light pools.
  
  #### fix
  
  In boutique() dyes, lift handbag-satchel to a true warm stone, about (0.20, 0.185, 0.16) / (0.34, 0.32, 0.28). Give its metal slots (the clasp, the ring/swivel hooks) a brushed gunmetal finish: base (0.22, 0.22, 0.23), metallic 1, roughness 0.45. No gold. Raise bq_spot_tote/satchel/shoulder from 145-150 W to about 280 W with size 14 and blend 0.2, so each bag sits in a visible pool on the felt. Then re-balance so the felt reads about 35 graded and the bags 40-50, keeping the C30 'felt value or a little above' relation at a visible level. Check that the tote stays slate blue (hue 200-220) and the hobo reads olive (graded saturation >= 0.12).
- **priority:** 2
  
  **camera:** company
  
  #### problem
  
  Dawn's legs read as bare pale stone (shins 50-54) here but as dark stockings in dawn (18-23) and the wide: a continuity jump between consecutive shots.
  
  #### fix
  
  Confirm tights(h, 0.07) applies in the company beat. Render a flat-colour debug pass of legmask with the walk_away pose: the rear knee and calf weights may drop below the mask threshold when the leg extends back. If the mask is fine, the 'boutique door spill' trim of 0.26 is lighting her calves. Flag her legs off that light, or drop the trim to 0.12, so her shins read at or below her skirt (about 36 graded).
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  Three sign overlaps read as glyphs: a stepped tan Γ at (646-671, 388-410), a teal '[' bracket at (583-600, 470-497), and butted tan bars at (614-636, 474-481).
  
  #### fix
  
  In separated_sign(), reject any projected overlap (overlap > 0) and any rectangles within 0.01 NDC of each other when both are lit, instead of the 0.15*min(size) allowance. Run the same check for end_building()'s four panels against the street signs (the teal 2.4x6.5 end panel at a=26 is the likely '[' once something dark covers its middle). After the change, render a sign-ID or flat-emission pass of the wide and check every compound silhouette under 40 px by eye.
- **priority:** 2
  
  **camera:** company
  
  #### problem
  
  Wires drawn across sign faces read as strokes: a horizontal wire across the violet panel at about (312-358, 61) reads as '一', and a kinked wire over the tan panel at about (523-551, 103-118) reads as a check mark. The dawn camera has the same wires over the teal panel.
  
  #### fix
  
  In wires(), project each span into the company and dawn cameras and move or re-sag any span whose screen path crosses a lit sign face, e.g. shift its y by 0.6 m or change the sag so it passes above or below the panel. Never let a wire run parallel to a panel's top or bottom edge across its face.
- **priority:** 3
  
  **camera:** dawn
  
  #### problem
  
  Hands read as a pale block (right, the second-brightest skin, p95 110) and a mitten (left). The bun sticks out at the side of the skull. The window she faces is black (shelf bags median 28), so the 'lit shop window' does not light her.
  
  #### fix
  
  Pose the fingers around the handles with curl(): curl the four fingers 60-80 degrees around the cord, thumb over the index, wrist pronated so the knuckles face the camera. Set hands_stone(Dawn, 0.30) so the hand sits under the face. In dawn(), move the bun offset toward the nape centre: add about +0.02 m in the head's local x toward the midline, so from three-quarter back it sits behind the head. Raise TRIMS['dawn']['display shelf return'] from 12/28 to about 0.8 and give bq_glow about 40 W in this camera. You want the shelf bags at about 40 graded and a warm edge on the right side of her coat and cheek from the glass.
- **priority:** 3
  
  **camera:** dawn
  
  #### problem
  
  The teal reflection is confined to one file of slabs, with hard edges at the joints (median 56-75, chroma 13-22): it reads as a lit runway lane. The per-slab random value (25 against 41) reads as a checker texture.
  
  #### fix
  
  In pavers(), let the wet zones override the border roughness step: compute r = _fmix(border, r, 0.60) before the wet mix, so reflections cross the joints, and rotate or stretch the wetf noise (scale 0.7) so wet patches span 2-4 slabs irregularly. Narrow the slab tone range from (0.048-0.086) to about (0.058-0.078) and keep the 'odd' relaid slabs at 1 in 15. If needed, cut the teal 'sign spill' area lights on side>0 near y 17-22 by about 40%.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The eye path competes. The big near-left panels (beige median 66, tall white 81) and the frontal standing T1 by a tan lightbox (about x 775) pull against Dawn. Shops are cold white and look closed; the brief asks for warm shop light spilling onto the pavement.
  
  #### fix
  
  For side<0 signs with yw < 14, cap strength at 0.35 so they recede. Give T1's walk_up a visible stride (legs_walk with tf=19, tb=12) or move him to the far-left pavement, so Dawn's is the only pale head in the right half. In spill_out(), warm the 3-4 shop spills nearest Dawn (y 12-30) to about (1.0, 0.78, 0.55) and add one warm-lit interior with goods on each side, so the pavement under the walkers carries warm pools against the cool signs.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  The street is nearly empty (about 9 figures) and has no street clutter, so 'nine days of sightseeing and shopping' reads as a deserted late night.
  
  #### fix
  
  Add 6-8 more walkers in pairs and threes on both pavements at y 20-45, built from varied people.man and woman() variants. They are small at that depth, so lower subdivision is fine. Add some street-level dressing (a few bins, a folded A-frame stand with a blank face, a parked delivery trolley), with none of it inside the title box.
- **priority:** 4
  
  **camera:** window
  
  **problem:** The reflected face reads as a ghost standing inside the shop because nothing marks the glass.
  
  #### fix
  
  Raise glass_refl from 0.017 to about 0.028 so a faint vertical streak of one sign colour and the street's pale fascia line also reflect at the top-left. Add a very low-contrast roughness noise (smudge and dust, scale about 40) to the bqglass material. Keep the face at about 1.3-1.5x the felt beside it.
- **priority:** 5
  
  **camera:** wide
  
  #### problem
  
  A straight vertical wire at x 609-614 (luma 13 to 29) runs through where the title's G will sit. The far canyon shows denoiser smears at 64 samples. A tall tan panel (62-150, 0-240) and the burgundy panel are cut by the top edge.
  
  #### fix
  
  Move that hanging wire to x < 520 on screen or give it a diagonal run. Render the wide final at 128 samples, or at 2560 width with denoising off for the far facades, to remove the painterly smears around (560-720, 330-520). Shorten or lower the top-left tall panel so it clears the top edge by at least 10 px.
