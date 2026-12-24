# port:assembler

*Helper report, 2026-12-03 23:07 UTC*

## files

- /home/user/cines-engine/claude-youtube/521-days-missing/tools/assemble.py
- /home/user/cines-engine/claude-youtube/521-days-missing/tools/make_cut.py
- /home/user/cines-engine/claude-youtube/521-days-missing/tools/composite.py
- /home/user/cines-engine/claude-youtube/521-days-missing/tools/type.html
- /home/user/cines-engine/claude-youtube/521-days-missing/tools/page_render.js
- /home/user/cines-engine/claude-youtube/521-days-missing/tools/README.md
- /home/user/cines-engine/claude-youtube/521-days-missing/gfx/test_signal.html
- /home/user/cines-engine/claude-youtube/521-days-missing/design/edit/test_cut.json
- /home/user/cines-engine/claude-youtube/521-days-missing/design/edit/EDL_test_ch01.json
- /home/user/cines-engine/claude-youtube/521-days-missing/design/edit/EDL_test_ch01.md
- /home/user/cines-engine/claude-youtube/521-days-missing/out/film/test_ch01_720p.mp4
- /home/user/cines-engine/claude-youtube/521-days-missing/out/film/test_ch01.mp4
- /home/user/cines-engine/claude-youtube/521-days-missing/out/film/test_ch01_vo.wav
- /home/user/cines-engine/claude-youtube/521-days-missing/out/film/sheets_test_ch01/every2s_01.jpg
- /home/user/cines-engine/claude-youtube/521-days-missing/out/film/sheets_test_ch01/cuts_01.jpg
- /home/user/cines-engine/claude-youtube/521-days-missing/out/film/sheets_test_ch01/checks.json
- /home/user/cines-engine/claude-youtube/521-days-missing/out/film/shots/

## how_to_run

Run from /home/user/cines-engine/claude-youtube/521-days-missing with GFX=$WORK/gfxenv/bin/python (it has numpy 2.5 and OpenCV; nothing was missing). Node and Playwright are found through `npm root -g`.
- Build the cut from the plan: `$GFX tools/make_cut.py [--plan design/shotplan.json] [--overrides design/edit/overrides.json] [--out design/edit/cut.json]`
- Run the edit: `$GFX tools/assemble.py time|render|join|review|sheets|all [--cut design/edit/cut.json] [--only id,id] [--force] [--jobs 1|2] [--silent]`
- Re-run the proof: `$GFX tools/assemble.py all --cut design/edit/test_cut.json`. It takes about 5 minutes. The screen composite is the slow shot, at about 0.6 s a frame.
- Look at a type or graphic page as a still: `node tools/page_render.js <page.html> still <mode> <t> out.png [--hash ...] [--plan p.json] [--bg plate.png]`

tools/README.md lists every cut and shot field, the layer fields, the type modes and their parameters, how to add a gfx page, the override rules, and what is cached where.

Defaults:
- `render` runs 1 job (2 at most), with x264 on 2 threads.
- Shots are cached in out/film/shots/<id>.mp4. Each has a .json beside it holding a hash of its parameters, the grade's text, and the size and time of every file it was made from.
- Outputs are design/edit/EDL_<name>.json and .md, out/film/<name>.mp4 with the narration underneath, out/film/<name>_720p.mp4, and out/film/sheets_<name>/.

## proved_by

I ran the proof with `assemble.py all --cut design/edit/test_cut.json`. It covers lines 01.01 to 01.04 with 0.6 s of silence before the first line: 42.62 s, 1023 frames, 5 shots.

There were no frames under out/stages/ yet, so the shots use stand-in frames from the last film:
1. void_stage/pool, pushed in 4 %, with the super "NOVEMBER 1, 2026" in the dark area to the left of the light beam. It enters at 0.3 s and leaves at 01.01@0.45.
2. void_stage/divide, push 2 % and drift right 2 %, with the day counter between the two pools. It counts to 521 and lands at 01.01@0.95 ("five hundred twenty-one days"); DAYS rises under it after.
3. void_stage/bags, push 3 % and tilt down 1 %, with gfx/test_signal "link" as an alpha layer: an amber line draws between two nodes, then fades before the cut.
4. void_stage/cell_dawn, push 3 % and drift left 2 %, with the large quiet word OREGON in the black area on the right at 01.03@0.64.
5. tim_desk/monitor (the only stand-in with a corners file) as a screen composite: gfx/test_signal "screen" pinned onto the monitor and following a 4 % push.

What the proof showed:
- **Frame counts.** Each shot rendered exactly its edit-list count (122, 146, 133, 287, 335). The master and the 720p copy both have 1023 frames against 1023 in the edit list.
- **Format.** The 720p copy is H.264 tagged BT.709 throughout. Its audio is AAC at 48 kHz, 42.625 s, the same length as the picture.
- **Narration timing.** The silences in the 720p copy match the clock: speech starts at about 0.69 s (line start 0.6 s plus the wav's own lead-in), and the gap after 01.01 runs 9.51 to 10.07 s against 9.60 to 10.05 on the clock.
- **Luma check.** No black frames and no one-frame spikes. Each shot's first and last frames read 11.4/11.8, 10.5/10.8, 19.0/19.6, 23.2/24.0 and 31.1/30.2 (mean luma, 0-255): no black and no flash.
- **Other jumps.** A frame-difference scan found large jumps only at the 4 cuts, plus multi-frame runs where text animates in or out (6 to 8 frames each) or the counter's digits change. Nothing pops in a single frame.

What I looked at and fixed:
- From the first contact sheets and cut frames:
  - The super was set all heavy, and overlapped the top of the beam. I changed it to the last film's date style (year heavy, month and day light), made it smaller, and moved it into the dark area to the left of the beam.
  - The counter held only about 0.8 s on 521. I moved the cuts so it lands on the words and holds about 1.5 s before it leaves.
  - The amber link was still on screen at the cut. Graphics layers now fade out 6 frames before the cut, as type does, unless a layer sets "hold".
  - The screen's contents were too dim, so I raised its backlight (tex_gain 2.2).
- After the re-render I read full-resolution frames from the master: frames 14, 60, 112, 190, 222, 252, 320, 395, 600, 640, 700 and 900. I also read the every-2 s sheet and the frame-by-frame sheet around each cut: no black frames, no labels in the picture, cuts on whole frames.

I also tested pieces the proof does not use, then deleted those outputs:
- A plan run through make_cut twice gave a byte-identical cut (same md5).
- An override was applied, and one for an unknown shot id was reported.
- Missing frames, a missing graphic and a missing photo each rendered as a plain dark ground with nothing on it.
- A ground shot with type, and a full-frame gfx shot, rendered correctly.
- A `page` shot: a generic test PDF I made, pinned on the last film's evidence_table page plate. It shows the marker writing under the phrase (I looked at the last frames).

## not_done

- The proof uses the last film's frames as stand-ins: there were no frames under out/stages/ yet. No frame, corners file or grade from this film's own stages has been through the tools.
- design/shotplan.json does not exist yet. make_cut.py was tested only on a plan I wrote to match the given shape. Two guesses in it should be checked against the design team's real plan. The first is how a dial maps to a frame name: I used <cam>_<dial> when such a frame exists. The second is what `gfx` means for each kind: a gfx page name or 'name:mode', or a path for photo, PDF and image.
- The page composite has no focus band, rack focus or push toward the marked phrase from the last film's doc_composite.py. The plate's generic move (with `c` and `z` for framing) is used instead.
- No SRT subtitles (the last film wrote one; the task did not ask for it).
- No music or effects mix: join only lays the narration lines at their clock times (one track, peak limited to 0.98), which is what the task asked for. A real mix would replace that wav.
- I did not listen to the audio. I checked its placement with silencedetect only.
- No EBU R128 loudness measurement and no earshot check.

## problems

- Type look: decision needed. The task calls look B the approved one, and look B on the last film's boards (type_looks.jpg, place_supers.jpg) is the Cormorant cinema serif. But the last film's final gfx/type.html says the three looks and the serif were retired (28 Nov) for one Archivo system, and that is what its film shipped with. tools/type.html does both: look `sys` (Archivo, the default) and look `B` (Cormorant, lining figures), set per layer with params look=B. The proof uses Archivo. Please confirm which the author wants; changing the default is one line.
- Accent colour: decision needed. The last film set every date and year in a cold cyan. This film's DECISIONS allows one colour, amber, only on the signal, so I made all story type ink-only. If the author wants an accent on dates, it is not there.
- Grade versus amber: decision needed. A screen composite goes through scenes/shoot.py's GRADE with the plate (hue=s=0.55 plus curves), so the amber glow on the monitor reads dull, almost olive. Blender's own amber screens get the same grade. If amber should stay vivid, the graphics team and the lead need to decide whether signal layers sit after the grade (they do now as overlay layers) and whether screen contents should too.
- Disk: about 4.0 GB free at the end. The proof's outputs come to 82 MB under out/. I deleted my scratch folders, the test EDLs and test shots, and the rasterised test page in /tmp.
- Shared cache folder: all cuts share out/film/shots/, keyed by shot id. Two cuts that use the same id will re-render over each other (correctly, through the hash, but wastefully). The test cut uses t01-* ids. A plan whose ids collide with the test's is fine, but repeated alternation between two cuts with shared ids will churn.
- The screen composite is CPU-heavy, about 0.6 s a frame with OpenCV limited to 2 threads. A film with many screen and page shots will spend most of its render time there.
- The test graphic and the scratch PDF contain only generic placeholder text, with no names. gfx/test_signal.html is a pipeline test page, not a design, and the graphics team may delete it once a real page exists.
- Memory used: I relied on the notes indexed for the author's films without opening them. That the author wants no on-screen labels and no black or dissolve transitions came from the index lines; DECISIONS.md and the brief already state the same rules. Nothing new needs saving.
