# build:relay_void

*Helper report, 2026-12-20 19:06 UTC*

## cameras

- **name:** line_1000
  
  **beat:** 11.03-11.06 the chain, LIT=1000: only the phone's pool lit; the warning has gone nowhere yet
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1000_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1000.png
  
  **variant:** LIT=1000
- **name:** line_1100
  
  **beat:** 11.03-11.06 the chain, LIT=1100: phone to headset, line lit between pools 1 and 2
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1100_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1100.png
  
  **variant:** LIT=1100
- **name:** line_1110
  
  **beat:** 11.03-11.06 the chain, LIT=1110: line runs on to the handset (the parent)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1110_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1110.png
  
  **variant:** LIT=1110
- **name:** line_1111
  
  **beat:** 11.03-11.06 the chain, LIT=1111: all four pools and the whole line lit
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1111_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1111.png
  
  **variant:** LIT=1111
- **name:** line_1101
  
  **beat:** 11.04 PARENT dims: third pool dark, line broken after it, FBI pool still lit
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1101_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_line_1101.png
  
  **variant:** LIT=1101
- **name:** headset
  
  **beat:** 11.03 'another young person believed the warning' (LIT=1100)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_headset_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_headset.png
  
  **variant:** LIT=1100
- **name:** handset
  
  **beat:** 11.03 'a parent involved the FBI' (LIT=1110)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_handset_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_handset.png
  
  **variant:** LIT=1110
- **name:** laptop
  
  **beat:** 11.03 'investigators verified crucial details' (LIT=1111)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_laptop_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/final_laptop.png
  
  **variant:** LIT=1111

## changes

All eight relay_void finals are rendered at 1280x720 with 64 spp, raw and graded. Renders used: 16 of 16. The report is at /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/relay_void.json. No previews are left on disk.

Code: this is a new stage in three files.
- /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/relay_void.py
- /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/relay_void_set.py
- /home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/relay_void_props.py

Set:
- It uses the last film's void grammar: black space and a 60 m worn hardboard floor (sheet seams, heel marks, scratches, spike tape, dust).
- The floor's specular fades out between 7 and 16 m, so there is no hard horizon line.
- Four overhead spots 4.6 m up, each with a hotspot and a haze cone (0.030), with soft 0.07 m shadows.

Objects, 1.2 m apart on a receding diagonal:
1. A generic slab phone, face up, with an amber screen and a small amber light.
2. A modelled over-ear headset: oval cups, leatherette cushions, cloth, forks, sliders, an arched band, and a boom mic. It is grounded to the floor.
3. A household cordless handset lying face down, beside its charging base with a cord on the floor. The handset has a body that swells to the earpiece, a battery-cover seam and ringer grille in the shader, an antenna stub and nickel contacts.
4. The 'laptop' prop, open, with the lid fitted by ray casts and a blank cold screen plus a cold light.

There are no people, no door frame and no text.

The amber line:
- Each segment is a 9 mm half-round glowing bead with end kicks.
- Each lit segment also has a thin area light facing down (0.6 W per metre). It is light-linked so it never lights the bead itself, so a warm band shows on the floor beside the line.
- Dark segments switch to a near-black bead.

The LIT dial (set by env or per camera):
- Spots are at full power or 4 % standby.
- Each haze cone turns off with its pool.
- The phone and laptop glow only when their pools are lit.
- Segment k is lit when pools 1 to k are lit and some later pool is lit. So in 1101 the third pool is dark and the line is broken after it, while the FBI pool stays lit.

Cameras:
- line: 35 mm, 0.55 m high, low along the diagonal, f/5.6. Rendered at all five masks with identical framing.
- headset: 50 mm, f/4, LIT=1100.
- handset: 40 mm, f/4, LIT=1110.
- laptop: 40 mm, f/5, LIT=1111.

Files written by frame_metadata, all in /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/:
- word_positions.json: for each pool, the pool centre, the near rim, a word anchor on the clear floor below the pool, the maximum word width, and the pixel ends of each line segment.
- final_line_<mask>.words.json for each line final.
- final_line_<mask>.corners.json: the phone-screen corners for each line final.
- final_laptop.corners.json: the laptop-screen corners.

Word anchors (x, y in pixels):
- GIRL (201, 559)
- OTHER PLAYER (584, 462)
- PARENT (807, 407)
- FBI (953, 374)

Changes after preview 2, applied in the last round:
- Deeper amber (1, .42, .08) at lower strength, so AgX keeps it amber.
- The point glows were replaced with thin area lights along each segment. Before, the floor beside the line measured 26/255; now it shows a warm band 3 to 4 px wide (about 60/255).
- Haze raised from 0.018 to 0.030.
- Softer spot shadows.
- Floor specular fades with distance.
- Phone screen strength lowered from 6.0 to 4.5.

## weaknesses

- The shot-plan grade (hue s=0.55) turns the amber line and phone screen pale beige in the *_graded frames. As the plan says, amber has to come back from a mask in the comp.
- The centre of the line's bead still reads pale cream in the raw frames. Only its edges and the floor spill are clearly amber.
- The pool rims are not amber. The only amber at each pool is where the line meets it. If the plan means an amber ring on each rim, that is not built.
- The haze beams are still faint at 0.030. They read as soft columns rather than clear shafts.
- In the background of the line wide, where the haze and far sheen meet the dark, a faint lighter band remains.
- The objects are true size, so in the line wide they are small: the headset is about 85 px tall and the handset about 25 px long. The close shots carry the detail.
- The PARENT and FBI anchors have only about 30 to 40 px of clearance from the line, and their max widths are about 131 px. Set those words small or nudge them in the comp.
- The handset's battery-cover seam and ringer grille are subtle at 1280x720. It reads as a handset mainly from its shape, antenna and base.
- The last-round changes (strip glow, haze, shadow radius, specular fade, amber colour) went into the finals untested, because the 16-render budget left no room for a third preview. I checked the finals afterwards and they look right: the strip glow, the 1101 break and the 1000 state all read correctly.
- final_laptop.corners.json names laptop.mask.png and laptop.glass.png, which are screen_frame_metadata defaults. This stage does not write those files.

## helper_issues

- At the start of the run the disk was full (0 MB free), so Bash failed for a while. It cleared without my doing anything and was at about 12 GB free during the finals. I deleted no one else's files.
- The shared render lock caused long waits: about 21 minutes before preview 2, and 27 minutes (1617 s) before the finals, with up to eight other shoot.py runs queued.
- I found no bugs in noir-kit or shoot.py.
