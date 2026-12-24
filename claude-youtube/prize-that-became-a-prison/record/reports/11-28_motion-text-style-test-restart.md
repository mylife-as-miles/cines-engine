# Motion-text style test (restart)

*Helper report, 2026-11-28 08:10 UTC*

## Type test v1: done (not committed)

I've built the style test: one MP4 with three looks, joined by straight cuts. There was no earlier attempt on disk (neither gfx/typetest.html nor out/gfx/typetest/ existed), so I started fresh.

**MP4:** `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/gfx/typetest/type_test_v1.mp4`
- **Duration:** 33.96 s (815 frames). 1920x1080, 24 fps, H.264 High tagged BT.709, AAC 48 kHz, 64 MB.
- **Look 1, testimony captions (0:00-0:10.9):** Tim's real C-SPAN audio is in. Words arrive two frames before he speaks them. Running words rise out of a mask; key words ("no happy stories", "reunification", "no story", "12 years") land heavier, from a slight blur. The picture punch-cuts on each key word. The second "12 years." becomes a standalone statement while he looks up, after he has wiped his eyes.
- **Look 2, the case file (0:10.9-0:20.5):** a dossier plane turned in real 3D perspective. Cards assemble in layers, the photo opens with a scan line, the name rises letter by letter and the records are typed. Close-up cuts use depth of field and a focus rack. The sentence is typed, struck through in cyan, pushed aside small, and LIFE rises in its place.
- **Look 3, the years (0:20.5-0:34.0):** the camera travels a dark 3D timeline. Year numerals are made of particles that gather as the camera arrives. Each event is a clean sans label at a node, and the line behind the camera lights up. Speed ramps between nodes, then the camera cranes back to a side-on view of the whole span, 2014 to 2026.

**One deviation from the brief:** the requested 160.42-182.46 s range is 22 s, but each look was to be 8-12 s. I cut it, in its pauses, to three lines totalling 10.9 s:
- "There are no happy stories I can tell you about reunification."
- "There is no story about Dawn rebuilding her life."
- "It has been 12 years. 12 years."

The edits are hidden under the punch-cuts. "Don" is corrected to "Dawn". The full 22 s is a config change (`T.lines` in the page, `SEGS` in the build script). Following the no-labels rule, the speaker is not named on screen.

**Fonts:**
- **Archivo** (OFL, variable weight) for all words. It's a grotesk with more character than Inter, and its 300-to-800 weight range gives the hit-versus-running contrast inside one family.
- **IBM Plex Mono** (OFL) for the typed records only, because it has a typewriter, document feel.

Both came from github.com/google/fonts (raw) into `gfx/fonts/archivo/` and `gfx/fonts/ibmplexmono/`, each with its `OFL.txt`.

**Accent: cold cyan (#8AD8E4)**, used only for time: "12", the years, the lit timeline, and the strike on the sentence. Why cyan rather than amber:
- It belongs to the film's cool blue-grey plates.
- It's the opposite of the seam's red, so that red stays unique.
- Pale amber would sit beside the cognac tote and blur that colour code.
- It's light enough to read like white on a phone.

**Stills** (taken from the final MP4):
- `$WORK/typetest/look1_testimony_03.2s.png`
- `$WORK/typetest/look2_casefile_20.2s.png`
- `$WORK/typetest/look3_years_23.5s.png`

**Files** (all untracked):
- `gfx/typetest.html`: the page.
- `gfx/typetest_build.sh`: `prep|render|mux|clean|all`; about 10 min total.
- The two font folders above.

Scratch frames are deleted. The other modified gfx files in the tree belong to other agents; I didn't touch them. I didn't edit `gfx/fonts/README.md` because it's a shared file, so it doesn't list the new fonts yet.

**What I checked:**
- **Fern sheets:** I studied 9 contact sheets: text on phone screens and filmed documents, browser-window case cards, hexagon nodes with sans labels in depth, typed quotes beside dimmed interviews, particle words, and 0.1-0.4 s hook cuts.
- **Stills:** checked at full size, and the whole film every 0.5 s at 480x270.
- **Frame-to-frame scan:** every jump is either a planned cut or a planned move; no snaps.
- **Caption bounds:** measured on all 261 testimony frames, y 120-876 and x 136-968, clear of Tim.
- **Crop:** the crop maths keeps the C-SPAN bug, the nameplate, the water bottles and the red-striped shirt out of every frame.
- **Red:** none in the design. The only reddish pixels are Dawn's skin tones in the photo.
- **Photo:** the crop excludes the uniform's wings pin.
- **Audio:** the testimony is at -16.1 LUFS.

I didn't watch it in real-time playback; I checked stills, frame sequences and measurements only. There was also no independent reviewer, because I had no way to start one.

**Still weak:**
1. The testimony footage is 720p cropped 1.6-2.7x, so it's soft. The grade and grain hide this on a phone but not on a large screen.
2. Looks 2 and 3 are silent. The motion is timed for sound hits, but I made no sound design; the premium feel would rise a lot with it, and it could be offered as a separate version.
3. The case file still reads partly as a UI template. The photo is a soft re-photographed print, which shows in its close-up. The struck-through words beside LIFE are small (about 36 px) in the wide shot.
4. In the years look:
   - Whips between nodes are 0.4-0.6 s of mostly empty dark.
   - The "later" stop has an empty left half, because it deliberately has no year.
   - The closing side-on view is clean but plain, and holds only about 0.9 s.
   - Nodes are evenly spaced so "later" implies no date, but viewers may still read the spacing as time.
5. In the testimony, the first 0.3 s is just "There" on its own. Dimmed earlier lines (46%) are faint on a phone, and the small waveform under the captions may be judged clutter.
6. Word sync comes from ASR times shifted onto measured speech onsets. I verified it on the level envelope, not by ear.

Memory used: the no-labels, no-black-transitions and check-before-reporting notes shaped these choices. Nothing new to save.
