# critique:girl_room#1

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 5

**lighting:** 5

**materials:** 4

**set_dressing:** 4

**grounding_scale:** 6

**cast:** 5

**story_read:** 5

**technical:** 6

## rule_violations



**pro_level:** False

## verdict

No hard-rule breach: no people, no amber, no red, no legible text, nothing that identifies her. But the stage is not yet at fern level. The doorway is the only frame with a real idea in its light: the hall wedge runs into the bed's foot, with the jamb's shadow edge. The cable insert reads at once and is the strongest story frame. But the desk top is a flat field filling two thirds of the frame, and the veneer shows stretched horizontal bands (the streaky noise the lessons forbid). The wide is a dim, evenly blue room. The left third is an empty black closet wall, the bottom-right third is a flat grey slab of throw and bed foot, and the desk and lamp sit small in the centre. The lamp's mouth clips (raw 235) while its pool on the desk is weak, so the practical does not light its island. The room is lifted by room_fill, not by the window or the lamp. The backpack frame fails its beat. The bag is a smooth dark blob with no straps, zips, seams or weave and reads as a sack, and the jacket and chair above it make one shapeless black mass. The window insert is centred and static, with flat grey pillows filling the bottom third. Its lower pane shows a pale reflection of the hall doorway and a pure-black trapezoid roof that reads as a hole. In the doorway and the wide, the comforter's left foot corner flares into a stiff pale lobe that reads as a ghost-like draped shape. The set is too sparse for a lived-in teenage room and reads as a motel. Materials are clay-like up close: untextured walls, box books, a featureless bag, the jacket's sleeves as flat strips. Clean denoising, no fireflies. The critique is saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/girl_room.critique1.json.

## fixes

- **priority:** 1
  
  **camera:** backpack
  
  #### problem
  
  The backpack does not read as a backpack: a smooth dark blob with no straps, zips or seams, merged into one black mass with the chair and jacket. The belongings-left-behind beat is lost.
  
  #### fix
  
  In girl_room_props.backpack(): add two padded shoulder straps (sweep(), 0.06 wide x 0.012 thick) slumped over the front and pooling on the rug, a top grab loop (0.10), zip tracks as 6 mm beads with two pullers on the main panel and around the pocket, and 3 mm side-seam piping. Give the material a 600D nylon weave bump (noise scale ~600 plus a wave texture, strength 0.15) and roughness 0.6-0.75. Raise its base colour to 0.06-0.08 linear cold slate. Reframe: loc (1.6, 1.6, 0.34), aim (0.98, 2.6, 0.3), lens 35, with the jacket only in the top-left corner. Raise window_spill from 7 to 14 W at (1.7, 3.2, 1.2), aimed at the bag's top, for a cold rim against the dark desk legs.
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  The subject (desk, lamp, chair with jacket) is small in the centre. The left third is an empty black closet wall and the bottom-right third is a flat grey throw/bed-foot slab. The room is lifted by general fill, not by its practicals.
  
  #### fix
  
  Camera about loc (2.6, 0.75, 1.3), aim (0.95, 3.15, 0.8), lens 28: the closet becomes a sliver at the edge, the bed a diagonal from the lower right to the window, and the lit desk sits on the left third. Set TRIMS['wide']['room_fill'] back to 1.0 or 0.6. Raise dusk_window from 32 to about 55 W, aimed for a soft cold pool across the comforter and the floor. Double the lamp spot with a tighter cone, so the desk pool reaches about 0.45-0.55 raw luma with a hard edge and the cable shows in it.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The lamp's shade mouth clips to white (raw max 235) while its pool and wall spill stay weak: the practical glows but does not light its island.
  
  #### fix
  
  In girl_room_set.lamp(): cut the bulb or mouth emission about 40% so the mouth stays under clipping after AgX. Move that energy into the axis spot (about +100%, size about 55 deg, blend 0.15). Add a weak 0.15 m area light (2-3 W) just above the desk top, facing up, for the desk's bounce onto the wall and the lamp arm: a gradient up the wall, not a blob.
- **priority:** 2
  
  **camera:** window
  
  #### problem
  
  Centred, static framing. The pillows fill the bottom third. The lower pane shows a pale reflection of the hall doorway and a pure-black trapezoid neighbour roof that reads as a hole.
  
  #### fix
  
  Add TRIMS['window'] = {'hall_light': 0.0, 'hall_fill': 0.0} and door 15 deg for this camera. In outside(): move the neighbour to x 15-22, drop its ridge from 3.9 to about 3.0, and lift its material to about 0.03 with a faint sky rim. Add a bare tree or pole silhouette off-centre. Reframe: loc (1.75, 1.6, 1.25), aim (2.45, 3.5, 1.35), lens 50, so the window sits right of centre, the horizon on the lower third, and only the pillow tops show at the bottom edge.
- **priority:** 2
  
  **camera:** cable
  
  #### problem
  
  The desk veneer shows strong stretched horizontal bands (streaky noise), and the plain desk top fills two thirds of the frame.
  
  #### fix
  
  In girl_room_mats.veneer(): grain mapping from (1.6, 90, 90) to about (1.0, 22, 22), colour map range from 0.35-0.65 to 0.45-0.55, plus a pore noise (scale ~400, bump 0.0002) and roughness 0.33-0.45 variation. Reframe: loc (0.88, 2.78, 0.9), lens 65, f/2.8, focus cable_plug, so the plug sits on the lower-right third with the empty lit place where the phone would lie beside it. Keep the plug a generic slightly off-white USB-C with a plain boot.
- **priority:** 2
  
  **camera:** doorway
  
  #### problem
  
  The comforter's left foot corner flares into a stiff pale lobe beside the bed's foot. From the hall it reads as a draped, ghost-like shape (also visible in the wide's lower left).
  
  #### fix
  
  In girl_room_props.comforter(): drop the foot corners from the sheet (keep excludes points within r 0.18 m of the foot corners), or narrow W from 2.04 to about 1.9 m. Bending from 4.0 to about 1.5 and 80 sim frames instead of 48, so the overhang falls straight with soft vertical folds. Check from the doorway camera that nothing stands out of the bed's silhouette.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The set dressing is too sparse for a teenager's room kept as it was. It reads as a motel or showroom, so the 'someone lived here and is gone' read is weak.
  
  #### fix
  
  Add restrained, non-identifying, cold-valued pieces: a floating shelf over the desk (0.8 x 0.2 m at z 1.45) with 5-7 blank-spined books and a small potted plant; a pen cup and generic over-ear headphones on the desk's left corner; cotton curtains (0.6 m each side) at the window; a fabric hamper by the closet; a folded hoodie on the bed's foot corner; a faint low-contrast pattern on the rug. No photos, posters, words or logos. Keep the phone's spot empty and lit.
- **priority:** 3
  
  **camera:** backpack
  
  #### problem
  
  The wall switch plate's two rocker gaps form an E/L-like glyph when enlarged. Walls, books and jacket are clay-smooth up close.
  
  #### fix
  
  In girl_room_set.fixtures(): use a single 0.03 x 0.06 m paddle with a 2 mm bevel. Wall latex roller stipple: noise scale ~300, bump 0.05, distance 0.0002. Books with rounded spines and a 2 mm inset page block (value 0.5). Thicken the jacket's sleeves into tubes (solidify 0.012 plus a skin, or a swept circle of r 0.045) with a rib cuff, so they hang with volume.
