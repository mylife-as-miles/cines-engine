# How *521 Days Missing* was made, and how to rebuild it

A film by Osita Miles for the YouTube channel False Floor. Second version, 23 December 2026: 6:56, 115 shots,
9,989 frames, 1920x1080 at 24 frames a second, one narrator and ten passages in real people's voices.

Everything was made with code on one machine with 4 CPU cores and no graphics card. No rented GPU and no paid
generator was used. Work ran from 3 to 23 December 2026.

To make the **next** episode, start with [`../false-floor/README.md`](../false-floor/README.md). This page is the record
of this one.

## 1. The order of work

| Step | What happened | Where it is |
| --- | --- | --- |
| 1 | The author wrote the script; every claim was checked against public sources, wordings were suggested, the author chose | `design/script/`, `design/FACTCHECK_V2.md` |
| 2 | Decisions written down as they were made. Read this before changing anything | `design/DECISIONS.md` |
| 3 | Narrator recorded line by line with Kokoro, voice `am_michael`, speed 1.0. The takes' lengths set the clock of the whole film | `audio/vo/VOICE.md`, `audio/vo/tools/vo_kokoro.py`, `audio/vo/timing_v2.json` |
| 4 | Research: what real footage, voices, photographs and records exist, and what may be shown | `archive/CATALOGUE.md`, `design/records/` |
| 5 | Treatments, judged, then a shot plan | `design/treatments/`, `design/shotplan_v2.json` |
| 6 | Sets built in Blender with Python, one file per place, one visible light each | `scenes/stages/`, `scenes/shoot.py`, `scenes/BRIEF_V2.md` |
| 7 | Characters made in Beyond Engine (the author's editor), clothed with real sewing patterns and draped | `scenes/cast/`, `design/CAST.md` |
| 8 | Camera moves through the finished stills, from the set's own depth | `tools/dolly.py`, `scenes/depth.py`, `design/edit/moves.json` |
| 9 | Motion graphics: canvas pages and a small 3D renderer | `gfx/`, `gfx3/`, `design/GRAPHICS_V3.md` |
| 10 | Real news footage, the two FBI photographs, the real voices with their words and sound wave | `design/edit/footage.json`, `tools/footage.py`, `tools/photo_clips.py`, `tools/voice_cards.py`, `tools/build/voices/` |
| 11 | The edit, assembled from the plan: same plan, same cut | `tools/make_cut.py`, `tools/assemble.py`, `design/edit/` |
| 12 | Music written in code for this film, effects, room tone, mix | `audio/` |
| 13 | A reviewer that had seen only the frames looked at the cut; its faults were fixed | `design/DECISIONS.md` ("Two fresh reviews") |
| 14 | Checks, then the files for the author | `tools/build/`, `design/DESCRIPTION_V2.md` |

The last round (the second version) added the title after the hook, captions and a sound wave on every real voice,
more real footage, and a rebuilt figure for the girl.

## 2. What is in GitHub and what is not

**In GitHub:** all the code, the shot plan and edit lists, the graphics pages, the sets, the character recipes, the
music as code, the sound-effect prompts, the decisions and fact-checks, and these instructions.

**Not in GitHub, on purpose** (the repository is public):

| Missing | Why | How to get it again |
| --- | --- | --- |
| The finished film files | Too large for GitHub, and they contain news stations' footage | Keep the copies you were sent |
| Source news clips `a.mp4 b.mp4 d.mp4 e.mp4 f.mp4 h.mp4` | Other people's footage; parts of it show or name the girl | `a` and `b`: your own clips (`b` is the NBC report). `d`: KOAA's report of 16 November 2026. `e`, `f`: KUTV's reports. `h`: KSL's report. Or the private rebuild kit |
| The two FBI photographs | Downloaded media is kept out | The FBI's public release, or the kit |
| Narrator and real-voice takes (`.wav`) | Audio is kept out | Narrator: record again (section 4). Real voices: `tools/build/voices/`, from the clips (section 5) |
| Music and effects (`.flac`) | Audio is kept out | Made again by the scripts |
| All renders (`out/`) | Large, made from code | Rendered again. Plan for many hours on 4 cores |
| The characters' geometry and hair | Derived from Epic's MetaHuman data, whose licence does not allow it in a public repository | Made again in Beyond Engine (section 6) |
| The water film *Watershed* | A separate project of the author's | `github.com/Leonxlnx/watershed` |

## 3. Set up a machine

Run everything from this folder, `claude-youtube/521-days-missing`.

```sh
apt-get install -y $(grep -v '^#' requirements/apt.txt)
python3.13 -m venv ~/venv-gfx && ~/venv-gfx/bin/pip install -r requirements/gfx.txt
python3.13 -m venv ~/venv-bpy && ~/venv-bpy/bin/pip install -r requirements/bpy.txt
python3.12 -m venv ~/venv-voice && ~/venv-voice/bin/pip install -r requirements/voice.txt
export GFXPY=~/venv-gfx/bin/python BPY=~/venv-bpy/bin/python
```

Node with Playwright and Chromium is needed for the canvas graphics (preinstalled in Claude Code cloud sessions).

| Outside tool | Used for | Version used |
| --- | --- | --- |
| [Beyond Engine](https://github.com/mylife-as-miles/Beyond-Engine) | characters, clothes, hair | `13a6a65` |
| [audio.cpp](https://github.com/0xShug0/audio.cpp) with Stable Audio 3 Small SFX | sound effects and rooms | `f4e28c7b` |
| [earshot](https://github.com/Leonxlnx/earshot) | a few water sounds, checking effects | `7a7f7c5` |
| [Watershed](https://github.com/Leonxlnx/watershed) | the river from the air | `f1afc12` |

Network hosts a cloud session needs allowed: the package registries, `huggingface.co` (model weights),
`cdn.unrealengine.com` (character data), and, for fetching the reports again, `www.koaa.com`, `cf.cdn.uplynk.com`,
`kutv.com`, `harvest-media-clips.sinclairstoryline.com`. Exporting a character shows Epic's Unreal Engine licence
terms once; the account owner has to accept them.

## 4. Narrator

```sh
~/venv-voice/bin/python audio/vo/tools/vo_kokoro.py audio/vo/lines_v2_in.json audio/vo/scratch/v2 --voice am_michael
$GFXPY tools/build/split_lines.py          # the two lines that play in pieces
```

`audio/vo/lines_v2_in.json` is the script as spoken: 50 lines, 782 words. The words are never changed to make a take
easier; names the model mispronounces have a phoneme hint in `SAY` inside `vo_kokoro.py`. Kokoro is not exact from run
to run, so new takes are not byte for byte the old ones. Tested on 23 December 2026: all 53 pieces came out within
0.07 s of the takes in the film.

## 5. Real voices

Put the clips in one folder and cut each passage from its source. Whole sentences, in their original order, cut only
between sentences; only level and tone are matched to the narrator.

```sh
export CLIPS=/path/to/clips; V=audio/vo/scratch/v2
(cd tools/build/voices && $GFXPY cut_set1.py ../../../$V &&
 $GFXPY cut_set2.py ../../../$V 08_04r 08_02r 06_04r 08_01r &&
 $GFXPY cut_set3.py ../../../$V 01_01r 09_03r 08_03r &&
 $GFXPY cut_set4.py ../../../$V)
```

Tested on 23 December 2026: all ten passages came out byte for byte the same as the takes in the film.

## 6. Characters

Start Beyond Engine's developer backend (`npm run dev:backend`, port 5848), then from `scenes/cast/`:

```sh
node clothes_editor.cjs                 # each person in the A pose, dressed, exported
node hair_editor.cjs <design dir>       # hair fitted to each head (designs: hair/design.py)
BPY=$BPY sh clothes.sh teen sit_bed     # cut, sew, drape, finish, assemble one person in one pose
```

`cast_spec.json` holds bodies and faces, `poses.py` the poses, `patterns/` the clothes. A pose takes about 6 to 8
minutes to drape. Everything written goes to `$CAST_OUT`, outside Git. The people are generic: no likeness of anyone
in the case, and no reference photographs. Figures are never rendered undressed.

## 7. Pictures

| Kind | Command |
| --- | --- |
| A still of a set | `$BPY -I scenes/shoot.py -- <stage> <camera> out/stages/<stage>/color_<camera>.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080` |
| Depth for a camera move | `$BPY -I scenes/depth.py -- <stage> <camera> --moves design/edit/moves.json` |
| A 3D graphic (`out/gfx3/`) | `$GFXPY gfx3/render.py v2-03-03 --size 1920x1080` |
| Canvas graphics (`gfx/*.html`) | drawn by the edit itself, through `tools/page_render.js` |
| The title's valley | `BPY=$BPY $GFXPY tools/title_valley.py` |
| News footage (`out/footage/`) | `FOOTAGE_SRC=$CLIPS $GFXPY tools/footage.py make` |
| Photographs and real pictures on our desk and screens | `$GFXPY tools/photo_clips.py <p1\|p3\|p4\|s1\|s2> <out.mp4> --layers <dir>` (`p1` v2-03-02, `p3` v2-07-05p, `p4` v2-08-06p, `s1` v2-05-09g) |
| The photographs of houses on a laptop | `$GFXPY tools/house_photos.py wide out/screens/v2-06-10h.mp4`, then `close` for `v2-06-10n` |
| The river from the air | an excerpt of *Watershed*'s published HD film saved as `out/film/clips/watershed_river.mp4`, then `tools/build/pictures/dry_river.py` |
| Crops and grades made after review | `bash tools/build/pictures/regrade.sh` |

Notes:

- The photo clips mix light layers that one Blender render makes: run the stage named in `tools/photo_clips.py`
  (`evidence_photos`, `gamer_screen`, `call_laptop`) with `LAYERS_DIR=<dir>`, and pass the same folder as `--layers`.
  With `s1` and `s2` also pass `--news <clips>/d.mp4`.
- `house_photos.py` reads three pictures from `out/screens/src/`: two of our own house renders (`house1.png`,
  `house2.png`) and one frame of the `s2` clip (`laptop_plate.png`).
- After re-rendering a figure, delete its cached light layers (`out/layers` or wherever `LAYERS_DIR` points). The
  cache does not notice that a character changed and will silently give you the old one.
- After re-rendering the window shot, run `tools/build/pictures/paint_cord.py` on its two PNGs.

## 8. Edit, sound, delivery

```sh
bash tools/build/relist.sh                       # plan -> cut -> times -> captions
$GFXPY tools/build/ready.py todo                 # which shots are left to film
bash tools/build/shots.sh v2-01-01 v2-01-02      # film shots (each waits for 2.5 GB of free memory)
bash tools/build/sound.sh                        # score, mix, check
bash tools/build/deliver.sh join                 # the whole film with the mix
bash tools/build/deliver.sh check                # length, black or frozen frames, decode errors, loudness
bash tools/build/deliver.sh phone                # 720p, under 95 MB
bash tools/build/deliver.sh full                 # full HD, under 400 MiB
```

Effects and rooms are made with `audio/tools/sfx_gen.py` (prompts in `audio/sfx/plan.json`) and
`audio/tools/foley.py`; see `audio/CREDITS.md` and `audio/SOUND_PLAN.md`.

The finished second version measured -14.1 LUFS, range 3.0, true peak -1.7 dBFS.

## 9. How far the rebuild has been tested

| Tested on 23 December 2026 from the scripts as they are here | Not run again since being tidied up |
| --- | --- |
| `relist.sh` (identical edit list), the four voice-cut scripts (identical takes), the narrator and its splitting, `ready.py`, the mix check | `shots.sh`, `sound.sh`, `deliver.sh`, `film_check.py`, `regrade.sh`, `dry_river.py`, `paint_cord.py`, and a rebuild from an empty machine |

The second group holds the same commands that made the film, with the paths changed. Expect to fix small things the
first time. Renders on another machine or another Blender version can differ slightly.

## 10. What went wrong, so it does not happen twice

- **A pose made for the floor, used on a bed, looked deformed.** Make a pose for the piece of furniture it sits on.
- **A rebuilt figure did not show up in the render.** Cached light layers. Delete them.
- **Arms bowed out and fingers splayed in the last picture.** Look at hands and arms enlarged, at the framing the film
  uses, before calling a character done.
- **Glossy, clean, floating objects read as an advert.** Real places, one visible light, a slow camera, small quiet
  type.
- **A title and captions were missing from the first version.** Compare the cut against the previous film's habits
  before delivering.
- **The disk filled during the final encodes.** `out/film/segs` and the pass logs can always be deleted and made again.
- **News clips carried the protected person's name and photographs.** Check every excerpt frame by frame, and run the
  privacy check on every text file before a commit.
