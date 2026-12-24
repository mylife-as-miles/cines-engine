# critique:type

*Helper report, 2026-12-20 19:06 UTC*

**score:** 7

## rule_breaches



**pass:** False

## verdict

No hard-rule breach on the type page. There is no name, face or stand-in for the girl, no game art, no brand, no label or source credit, and no text in the bottom-right corner of a full-frame card. All type is cold white, and the only amber is the map's live point, which is the signal. Everything reads at 480 px wide (crit/phone_480_grid.png). The system holds together: Archivo throughout, a consistent 136 px left margin and top-left anchor, short lines, and a disciplined held counter. It is still louder and busier than the house standard. The prize film's approved type (type_looks.jpg top row, place_supers.jpg) is light, single-weight and shadowless, with one quiet size step. Here the chapter titles are set near weight 740 with tight tracking, every date mixes a regular month with a bold year, the sublines are tracked so wide (about 0.2 em) that they read as a different voice, and a dark drop-shadow halo shows as a smudge on light plates (05.01, 09.01, 02.01). The counter's roll uses boxed motion-blur streaks that read as a slot machine rather than a documentary clock, and at 03.15 three spinning cells land on a single digit. The title lockup lets map borders run through the type. These are tuning fixes, not redesigns. Note for the lead, outside this page: the dawn_standin plate behind 02.01, 02.02, 03.18 and 10.04 carries a warm glow that the plan reserves for the last shot. Approve those supers only over the real cold plates. The critique is saved to /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/critique.json, with crops in /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/crit/.

## fixes

- **priority:** 1
  
  **page:** tools/type.html (supers, story_type, legal_steps: KEY/RUN styles, kw param)
  
  #### problem
  
  Chapter titles and key words are set at about weight 740 with -0.004 tracking. That reads as news-chyron heavy next to the house standard of light, single-weight sans (type_looks.jpg row 1).
  
  #### fix
  
  Drop the default kw from 740 to about 520-560 and open the title tracking to +0.01. Keep the size, so the hierarchy comes from size, not weight. Check the change on 0301, 0501, 0601, 1101 and 1201.
- **priority:** 2
  
  **page:** tools/type.html (shade() and the SHA shadow on super text)
  
  #### problem
  
  The dark drop-shadow and halo behind supers shows as a grey smudge on light or mid plates: 05.01 (crit/c_0501_shade.png), 09.01, and 02.01 at 0.45 s. The house looks use no shadow.
  
  #### fix
  
  Make the shade default 0 and set shadowBlur to 0 on the glyphs. Where a plate is too bright, either move the super to the plate's dark part or use a very soft area shade (alpha at most 0.35, radius at least 2x the text block, no offset). Cap 'shade' at 0.6 (05.01 is at 1.6 now).
- **priority:** 3
  
  **page:** tools/type.html (counter: streak(), digitAt() blur, spin/down/climb)
  
  #### problem
  
  The rolling digits draw boxed vertical streak blocks with hard rectangular edges (01.28 at 3.2 s, 03.15, 07.14 at 1.3 s, 09.12 at 0.6 s). They read as a fruit-machine reel. At 03.15 three cells spin and then land on a single-digit 7.
  
  #### fix
  
  Remove the streak boxes, or keep them under 0.15 alpha with soft edges. Limit motion blur to about 0.18 of the digit size. Spin only as many cells as the landing value has (one for 7, two for 30). Shorten the spin to about 0.5 s with an ease-out landing, keeping the 0.06 s right-to-left stagger.
- **priority:** 4
  
  **page:** tools/type.html (date and run styles: isYear -> KEY)
  
  #### problem
  
  Every date sets the year in bold against a regular or tracked month (NOVEMBER 1, 2026; MAY 29, 2025; OCTOBER 2026). In the sublines that makes three weights in one super; it reads as a template tic.
  
  #### fix
  
  Set the whole date in one weight: RUN (300-400) in supers, and KEY only when the date is the super's only line (01.01, 10.13). If emphasis is wanted, raise the year by about 100 weight units, not to bold.
- **priority:** 5
  
  **page:** tools/type.html (subline 'b' tracking)
  
  #### problem
  
  The subline tracking is about 0.2 em (place names, DAYS MISSING, legal step words). Under a tight heavy title it reads as a second typeface.
  
  #### fix
  
  Reduce the tracking to 0.10-0.12 em and keep the subline at about 0.42-0.45 of the title size. Add about 6 px to the title-to-rule-to-subline gaps. Give the counter's DAYS MISSING the same style.
- **priority:** 6
  
  **page:** tools/type.html (story_type title lockup, 01.29) with map.html
  
  #### problem
  
  Map borders run through the lockup. At 1.9 s the Oregon-Idaho border meets the 5's left edge, and at 0.85 s a border crosses the half-faded DAYS.
  
  #### fix
  
  Put a soft local matte behind the lockup that dims map lines to about 25% inside an ellipse about 1.3x the lockup box. Alternatively, shift the lockup's x so that no border passes within 20 px of a glyph at t = 0.85, 1.9, 2.6 and 3.45.
- **priority:** 7
  
  **page:** tools/type.html (legal_steps line rise)
  
  #### problem
  
  At 10.05, 0.6 s, the NOV 4 line's em-dash rule is drawn at its final height while its words are still rising under the mask, so a stray dash floats above the line (crit/c_1005_dash.png).
  
  #### fix
  
  Draw the rule inside the same rising and masked group as its line, with the same offset and alpha, or draw it only after the line lands, left to right over 8 frames.
- **priority:** 8
  
  **page:** tools/type.html (counter ink) and type_layers 11.01
  
  #### problem
  
  The counter digits use a neutral rgba(238,238,238,0.96), while all other type uses the cool INK rgba(236,239,243), so the counter reads slightly warmer and greyer. The 11.01 title also breaks with the em dash hanging at a line end.
  
  #### fix
  
  Draw counter digits with INK(0.96) so there is one cold white. Break 11.01 as 'WHAT THE GAME DID' / '— AND DID NOT — DO', or use spaced en dashes.
