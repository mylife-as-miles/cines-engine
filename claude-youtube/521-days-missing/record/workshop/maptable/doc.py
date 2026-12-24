NEW_DOC = '''"""Stage: the map table (Ch 03 03.05-03.06, Ch 08 08.04-08.06, Ch 09 09.06-09.07, Ch 12 12.05: the distance between
Utah and Oregon as a physical thing).

A dark, worn wooden table in a dark room, lit by one cold-white task lamp. The lamp stands at its own mark for each
camera (a cheat between cuts, as on any table-top shoot; map_table_set.LAMP_MARKS): for the sheet, low at the
table's north-east corner, raking the sheet from there; for string_low, at the table's south edge to the left of
the lens, raking the thread from the side. On a cork board (a 1-2 cm margin) in the middle of the table lies a
blank, matt paper map sheet (page_map, 1.2 x 0.8 m, folded accordion-wise in six 20 cm panels and once across, its
north-west corner curling up); the map graphic is composited onto it later, so nothing is printed on it. Two steel
map tacks with round 10 mm cold-white heads stand in it at the brief's sheet fractions, (0.62, 0.62) for [home town], Utah (lower right) and (0.18, 0.30) for Huntington, Oregon (upper left), each leaning a few degrees toward
the other. A taut cotton thread 0.92 mm across (three plies) is tied to each shaft with one tight turn and a half
hitch, its cut ends lying 1-1.5 cm on the paper, and runs straight between them, casting a fine shadow on the
paper. A spool of the same thread, two spare tacks and a pencil (its butt on the wood, its point resting on the
paper's margin) lie east of the sheet in the lamp's spill. In the west wall a window with a slatted blind and the
cold night behind it (out of string_low's frame); a weak cold light in the room's far corner keeps the far walls
and the table's far edge a readable dark grey. No people, no words, no marks anywhere. `cast` is ignored.

Dial (environment):
  STRING=cold (default) | amber
      cold: plain off-white cotton.
      amber: the taut span alone (not the turns, hitches or cut ends) takes an emissive core of the film's AMBER
      (1.0, 0.5, 0.14), and a thin amber line light just under the span draws a faint warm line on the paper beneath
      it. Nothing else changes, so a cold and an amber frame of one camera register to the pixel (same camera, lens,
      seed).

Cameras (beat):
  string_low  03-12 HERO, 03-15, 08-10 (cold); 08-13 HERO, 09-12, 09-13, 12-09 (amber): 60 mm, f/8, 5.5 cm above
              the paper, 28 cm behind the Utah pin along the thread's line and 13 cm to its south, so it looks about
              25 degrees across the thread: the Utah head crisp in the lower right (0.74, 0.62), the thread crossing
              the frame diagonally up to the left and softening evenly, the Oregon pin a soft round disc near
              (0.27, 0.37) against the dark wood beyond the paper's far edge, which crosses the upper third; above
              it the dark room for the day counter. Focus on the span 2.5 cm out from the Utah shaft. Follows the
              STRING dial.
              Not the brief's 85 mm f/2 at 3 cm: at that distance f/2 holds about 1.5 mm in focus and the thread runs
              down the lens axis into a soft cone that reads as a beam (round-1 review); the review's own swing
              (16 cm off, 22 cm back, 60-65 mm) puts the Oregon pin outside the frame, so the swing is 13 cm off and
              28 cm back; and focusing a third of the way along the span would leave the Utah head soft at any
              stop from f/5.6 to f/8, so the focus sits just past the Utah knot.
  string_low_cold / string_low_amber
              the same camera with the dial pinned, so both variants come from one call with identical framing.
  sheet       the whole sheet from above, 20 degrees off vertical from the south, 62 mm, the sheet turned a few
              degrees in the frame: tacks, thread and its shadow, the lamp's raking pool falling off toward the
              south-west, the wood, spool, spare tacks and pencil in its spill to the east. Returns the sheet's corners
              for the map graphic.

    <bpy python> -I scenes/shoot.py -- map_table string_low_cold,string_low_amber,sheet \\
        out/stages/map_table/final.png --res 1280x720 --spp 64 --nocast
    (writes final_string_low_cold.png, final_string_low_amber.png and final_sheet.png)

Every final frame (final_*.png) writes beside it:
  final_<x>.corners.json  page_map's corners (top-left = the map's north-west), the pins and the span's ends in
                          pixels, and a homography from sheet coordinates (u right, v down, 0..1) to pixels (good where
                          the corners themselves are out of frame or behind the low camera);
  final_<x>.mask.png      page_map's visible coverage (pins, thread and fibres cut out of it), raw;
  final_<x>_matte.png     STRING=amber only: the amber alone on black, recoloured to the film's amber in display
                          space ((255, 160, 40) x its intensity), for the edit to composite after the grade.
For STRING=amber the final's _graded.png already has that matte laid over it after shoot.py's grade (which on its
own turns amber toward beige): map_table_amber.composite, run from frame_metadata. The raw frame is untouched.

Built in map_table_set.py (geometry, lights), map_table_mats.py (materials) and map_table_amber.py (the amber after
the grade).
"""'''
