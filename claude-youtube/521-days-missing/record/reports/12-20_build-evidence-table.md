# build:evidence_table

*Helper report, 2026-12-20 19:06 UTC*

## cameras

- **name:** page
  
  #### beat
  
  The record page close and nearly square-on under the lamp (72 deg down, 50 mm, f/7.1), filling about 74% of the frame height, the pool falling off from the upper left into dark wood, a plain pen at its right. Shot plan 01-17, 02-10, 02-12, 02-16, 03-02, 03-09, 04-03, 08-03, 09-04, 10-02, 10-07, 10-12. Corners: final_page.corners.json; matte: final_page.mask.png.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/evidence_table/final_page_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/evidence_table/final_page.png
- **name:** page_foot
  
  #### beat
  
  The lower ~14 cm of the same page (one corner lifted 3 mm) and the table's worn, rounded front edge rolling into the dark under the table; low from the front right (36 deg, 60 mm, f/8, focus 3 cm above the page foot). Shot plan 02-13 (mark under the place name) and 10-06 (soft, unmarked). Corners: final_page_foot.corners.json (top two corners lie above the frame by design); matte: final_page_foot.mask.png.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/evidence_table/final_page_foot_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/evidence_table/final_page_foot.png
- **name:** overhead
  
  #### beat
  
  Straight down on the desk (75 mm from 2.6 m): the lamp reaching in from the top left, page_main in its pool, two handled pages (one paper-clipped, corners lifted) and a closed grey folder falling off to the right, the pen between; the front edge and faint floorboards along the bottom 15% for the legal steps to rise over. Shot plan 10-01. Corners for all three pages: final_overhead.corners.json.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/evidence_table/final_overhead_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/evidence_table/final_overhead.png

## changes

I built /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/evidence_table.py with two helpers beside it: evidence_table_mats.py and evidence_table_paper.py, cut down from the last film's copies. No earlier version of the stage existed, so I started fresh from the last film's stage.

What was removed: every prop and special rig of the last film (passport, boarding passes, bags and tote, receipts, photos, envelope, highlighter, mug, laptop, chair, art materials).

What was kept from the last film:
- The heavy four-board table with hairline joints and bevels. Its front arris now has a 6 mm worn round, added with a bevel weight on that edge only.
- The desk-lamp prop with its enamel reflector, bulb, spot cone, rim and arm lights (light-linked to the lamp) and the cone haze.
- The plaster room and the haze over the table.

Lamp and light:
- The lamp is re-graded neutral-cold (0.86, 0.92, 1.0). The bounce, the table return and the floor light are colder still, and nothing is amber.
- The lamp now stands closer, at (-0.30, -0.03) turned -126 degrees, with a 58-degree cone, so the pool reads as a lit island.

What is on the table:
- page_main, the record: a flat A4 sheet with 0.8 mm of cockle and one corner lifted 3 mm, clean matt paper.
- Two handled A4 pages, a closed grey-board folder holding four sheets (a new closed_folder helper; each item settles onto what is under it), a pen and a paper clip. Every face is blank.

Other changes:
- Floorboards and a light-linked floor spill, so the dark below the table edge is no longer pure black.
- Each camera sets its own visible groups, lamp level and haze through a render hook. In the page camera the lamp's meshes are hidden; its light is unchanged.
- frame_metadata writes final_<cam>.corners.json for all three cameras: page_main for page and page_foot, all three pages for overhead. The page and page_foot finals also write a matte of page_main, and I checked that both mattes match their corner files.
- worn_wood has a new streaks dial; the table uses 0.15 to stop streaky sheen at grazing angles.

Renders: 4 preview builds (11 images) and 1 final build (3 images), all through shoot.py. I kept three previews (p3_page, p4_page_foot, p4_overhead). The report is at /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/evidence_table.json.

## weaknesses

- The blank pages still read clean and rather card-like. The 0.8 mm cockle barely shows at 1280 px, so they depend on the composited type for life.
- page_foot: the bottom quarter is the table's front face and the deep shadow under the table. In the graded frame it is a dark grey band that could read as a slab. The foreground edge is soft on purpose (f/8, focused on the page), and at that grazing angle the wood grain at the left still shows some stretched sheen.
- page_foot frames only the lower part of the page, so two of its corners are outside the frame. The corner values are exact, but the compositor has to work from points outside the picture.
- overhead: from straight above the lamp is a dark dome, and its arm leaves the frame at the top-left corner. The shade hides the bulb, so the only signs of light are the pool and a faint haze under the head. The folder reads only as a faint dark shape at the top right. page_b and page_c are curled, so their corners are only approximate for a flat corner pin.
- The wood reads as a dark grey-brown after the cold lamp and the grade: clearly wood, but not warm.
- Not checked: the frames enlarged beyond 1280x720, the pen's contact enlarged, or real type composited onto the corner files. No 2560 render size was set, because this stage is not in the shot plan's 2560 list. No depth pass was written: the brief forbids them, although SHOTPLAN.md still asks for one.
- Shot numbers come from the 3 December shot plan and may change with the V2 script now being adopted.

## helper_issues

- At the start of this run the root disk briefly had only 9 to 11 MB free (668 MB a moment earlier). I held all rendering until it recovered to 13 GB. Something else on the machine fills and then frees the disk.
- Each build waited 23 to 40 minutes for the render lock, with up to ten other stages queued; the final build waited 2,373 s.
- setkit.render_object_mask creates a temporary folder inside the output folder while it renders and deletes it afterwards, so it only stays behind if a render is interrupted.
- The render log prints an EGL_BAD_MATCH line on every render; it appears harmless.
