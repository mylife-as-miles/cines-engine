# critique:evidence_table#2

*Helper report, 2026-11-26 23:55 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 5

**set_dressing:** 6

**grounding_scale:** 6

**cast:** 7

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

Round 2 is better than a first pass. The purses frame is close to usable and the overall noir mood is right. As a stage, though, it would still look like CG next to fern's documents. Five problems recur across the frames.

(1) The desk lamp, which carries the whole lighting story, never reads as a lamp. In the overhead it is a huge black disc that the left frame edge cuts, sitting on a white disc. In the push, the shade is a glowing white bowl floating in black, with no visible arm or base. Its outside is lit white although the bulb faces down, which reads as a self-lit object rather than a rim-lit shade.

(2) The "pool" is not a pool. In the overhead the brightest patch is a hard wedge on the case stack at top centre. The open folder, the letter at lower right and the envelope are all lit about equally, even though they sit 40-70 cm apart. That points to fill or a second source rather than one lamp with inverse-square falloff. Meanwhile 53% of the graded overhead is below 8/255, so the right third and the bottom-left are dead black rather than readable wood.

(3) The paper props read as cards and slates, not paper. The sheets are uniform flat white with denoiser smudges (bottom of the right sheet) instead of cockle. The three "glossy prints in three tones" are all the same near-black with white borders: no gloss highlight, no tonal difference, and they read as empty picture frames. The receipt in the overhead is a flat grey rectangle. The mug is only a dark ring from above, and in the laptop shot it is a featureless black cylinder.

(4) The passport is the weakest object in the set. Corner radius is about 8% of its width, the slab has a plastic matte look, and there is no spine, no cover board or turn-in and no visible spring. In the close-up it reads as a phone or tablet lying on a folder, which is exactly the hero beat. That frame is also mid-grey and murky (p1 = 2, no true dark). The "graduated net" just dims everything rather than shaping it.

(5) Surfaces in the push: the foreground planks are big smooth grey slabs with almost no grain, bevel or wear. The prints on the right become thin white outlines floating in black, which reads like wireframe. The lifted corner is ambiguous: a dark wedge, not clearly a curled sheet in focus.

The laptop frame tells its beat (screen glow, passport across passes), but there is a problem with the screen. It is a flat 170/255 grey slab whose spill barely reaches the keys. The bezel is very thin, so it reads more like a lit card than an LCD in a dark room. The case stack is cut by the left edge, and the lamp named in the brief is not visible.

Purses is the strongest frame: good values, warm tote, gold hardware, wood grain, a believable soft pool. Even so, the tote has graded to mustard/olive rather than cognac, and there is a stray arc mark on the table in front of the satchel. The receipt is too wide for a thermal roll; it looks like a half-curled A6 sheet.

Noise is clean, with no fireflies and no clipping (max 197-246 graded), but denoiser smear shows on the large white sheets. No cast is required. The absence is staged acceptably, though nothing in the frames, such as a chair edge or a pushed-back cup, suggests someone just left the table.

Mean is about 5.9. It is not pro level yet. The top-priority fixes are the lamp silhouette and falloff, the passport model and the paper/print materials.

## fixes

- **priority:** 1
  
  **camera:** overhead
  
  #### problem
  
  The lamp reads as a giant black disc cut by the left frame edge, and the pool is a hard wedge on the case stack while distant props are lit equally (fill, not one practical).
  
  #### fix
  
  Move the desk-lamp prop about 0.12-0.18 m toward the frame centre so base, arm and shade are all inside frame with at least 4% margin. Tilt the shade head about 25-35 degrees so the opening points at the open folder. Delete or zero any secondary fill/area light over the letter, pen and envelope. Drive the pool only with a spot (spot_size about 70-80 degrees, blend 0.6-0.8, shadow_soft_size 0.02-0.03) parented inside the shade, aimed at the folder centre, so the letter and envelope sit 1.5-2.5 stops darker than the folder. Add a very low bounce (an area light 0.6x0.6 under the table plane, or world strength around 0.002) so the dead-black right third rises to about 10-18/255 and the wood grain is readable rather than crushed.
- **priority:** 1
  
  **camera:** passport
  
  #### problem
  
  The passport reads as a phone or tablet: rounded plastic slab, no spine, no board edge, no visible sprung cover. Flat, murky, mid-grey light.
  
  #### fix
  
  Rebuild the passport in Python as three parts. Back board 125x88x0.9 mm. Page block 123x86x3.5 mm in cream (0.80, 0.76, 0.66), with a slight stack ripple from a Wave modifier (amp 0.15 mm), inset 1 mm from the fore edge. Front board 0.9 mm, hinged at the spine with a 3 mm round spine piece, rotated 4-6 degrees (2.5 does not read) so a visible wedge of page block shows. Corner radius 3-4 mm, not about 8 mm. Use a coated-cloth cover material: base (0.03, 0.05, 0.12), roughness 0.55, a fine noise bump (scale 800, strength 0.08) and a 0.4 mm bevel that picks up the key light. Relight with a single warm spot from front-left at about 30 degrees elevation, so the cover has a gradient falloff and the far half of the folder drops 2 stops. Let the frame's darkest 10% reach 3-6/255, not the current lifted greys. Focus on the near cover edge at f/2.0 so the passes behind go soft.
- **priority:** 2
  
  **camera:** push
  
  #### problem
  
  The lamp is a floating, uniformly glowing white bowl with no arm or base. The lifted corner of sheet_a is an ambiguous dark wedge. The foreground is a smooth grey slab.
  
  #### fix
  
  Make the shade exterior a dark enamel (base 0.05, roughness 0.35) so it shows only a rim highlight. Put the emission on a small bulb mesh inside, and add a weak rim light (area 0.1 m, about 3 W) behind and above the lamp to outline the arm and base against black. Add a thin haze volume (density 0.01-0.015) only inside a cone mesh under the shade so the beam reads. Re-curl sheet_a with a Simple Deform bend of 15-25 degrees over the last 6 cm of one corner, set the DOF focus object to that corner, and give the curl's underside a little light (a small warm point at 1 W under the lamp) so it reads as paper, not a black shape. Add a plank bevel (2 mm), a stronger grain bump (0.15) and some roughness variation (0.45-0.7 noise) to the foreground wood. Lower the camera 2-3 cm so the highlighter and a plank seam lead into the frame.
- **priority:** 2
  
  **camera:** overhead
  
  #### problem
  
  The three prints all render as near-black slates in white outlines: no gloss, no three tones. The sheets are flat white with denoiser smudges, not cockled paper. The receipt and mug are unreadable from above.
  
  #### fix
  
  Give the prints three distinct blank image tones (dark slate 0.08, mid warm grey 0.25, faded sepia 0.35), clearcoat 0.6, clearcoat roughness 0.08, so each catches a lamp specular streak. Add a 0.3 mm thickness and a 1-2 degree twist so the highlights differ. Give the paper sheets a cockle (Displace with a large-scale noise, scale 4, strength 0.6-1.2 mm, on a 40x56 subdivided grid), a fibre bump (scale 1500, strength 0.03) and a base of (0.80, 0.78, 0.72), not near-white. Render with more samples (128+) or turn the denoiser to OIDN with albedo/normal passes to stop the smudge. Turn the receipt so its curl rises toward the lamp, with a 30-40 mm roll diameter so it reads in plan. Give the mug a lighter interior (0.25) with a liquid disc at 0.02, and a rim highlight, so it reads as a mug and not a ring.
- **priority:** 3
  
  **camera:** laptop
  
  #### problem
  
  The screen is a flat grey slab with a weak spill. The bezel is too thin to read as an LCD. The mug is a black can. The case stack is cut by the left edge. The turned-down lamp named in the brief is not visible.
  
  #### fix
  
  Widen the bezel to 6-8 mm in near-black glossy (base 0.01, roughness 0.15). Give the screen a slight vertical gradient (top 10% brighter) and a cool tint (0.75, 0.82, 1.0) in emission, strength about 2, and add an area light the size of the screen, 3-5 cm in front of it, facing the keys at about 8-12 W so the keycaps and the passport's top edge pick up a cool rim. Frame or move the case stack about 6 cm right so its end sits inside frame with a margin. Show the lamp base and shade at the left, dimmed to about 15% with a warm bulb, so the 'turned down' beat reads. Give the mug a visible rim highlight and handle silhouette.
- **priority:** 3
  
  **camera:** purses
  
  #### problem
  
  The tote grades toward mustard/olive, not cognac. The receipt is the proportions of an A6 sheet, not a thermal slip. A stray arc mark (the mug ring?) on the front plank looks like a glitch.
  
  #### fix
  
  Shift the tote's hue toward red (hue -0.03, sat +0.1), or exempt warm leather from the grade's desaturation with a mask, so it reads cognac (around 0.45, 0.22, 0.10 in the raw frame). Rebuild the receipt at 80 mm wide by 220 mm long with a tighter 20-25 mm curl and a slight long-axis bow. Remove or fade the mug-ring decal in this setup (mix factor 0.3) or move it off the hero plank. Add a small specular kicker (spot, 3 W) to catch the satchel clasp and the top edge of the tote.
- **priority:** 4
  
  **camera:** all
  
  **problem:** No sense of a person having just been at the table, and the black void has no depth cue.
  
  #### fix
  
  Add one absence cue per wide frame, for example a chair-back edge catching the lamp spill at the near table edge, or reading glasses folded by the letter. Place a barely-visible far wall at 2.5-3 m with a 0.5-1% lamp spill (values 4-8/255) so the room has depth without breaking the black-room look.
