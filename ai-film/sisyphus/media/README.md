# SISYPHUS: media

The author's takes and the cuts, kept in the repo so the 2D section (C1) can be worked on outside the session that made them. These are ordinary git files, not git LFS: the account's LFS budget is used up. Every file is kept under GitHub's 100 MB limit, so the cuts are re-encoded copies, not the masters.

Everything here is 1920×1080 at 24 fps.

## What is here

| File | What it is | How it was made |
| --- | --- | --- |
| `takes/L1_t1.mp4` | L1, live action, film time 0:00–0:33. The clay, the hands, the climb, the foot, the eye. | The author's take in Figma Weave (HappyWan reference-to-video), as delivered. Prompt: `prompts/L1_the-climb-live.md`. |
| `takes/L1_t1_fix.mp4` | L1 with shot 01 fixed: the clay becomes the stone without the take's ghost dissolve. 793 frames. This is the version the cut uses. | `tools/fix_l1_clay.py`: a push-in that carries the clay to the stone's size and place (frames 20–92), plus a soft wipe from the upper left (56–100). From frame 100 it is the take, untouched. The sound is the take's. |
| `takes/C1_t1.mp4` | C1, the drawn section, film time 0:33–0:59, as delivered. 625 frames, one continuous drawing, no cuts. Colour cel 0–180, the colour drains 180–250, black brush ink from 250, the reduction, then the fall. | The author's take in Weave (HappyWan). Prompt and take log: `prompts/C1_the-drawn-struggle.md`. |
| `takes/L2_t1.mp4` | L2, live action, film time 0:59–1:28. The impact, the aftermath, the walk back, the return, again. 697 frames; cuts at frames 120, 265, 456 and 576. | The author's take in Weave (HappyWan), ungraded. `tools/assemble.py` grades it toward L1: gamma 1.25 on each channel, colour 0.88. Prompt: `prompts/L2_the-fall-and-return-live.md`. |
| `takes/TX_t1.mp4` | An early 12 s media-switch test (live → ink → live). Not in the film. | The author's take in Weave. Prompt: `prompts/TX_media-switch.md`. |
| `cel/C1_2d.mp4` | C1 made to read as hand-drawn 2D: strict twos, flat fills, and pure ink from frame 250. Same length and sound as the take. | `tools/c1_2d.py`. |
| `cel/C1_2d_hatch.mp4` | `C1_2d` plus pencil hatching on the stone's shadow crescent, found and tracked per drawing so the strokes travel with the stone. Lit from the upper left, so the crescent never falls on the man. | `tools/c1_hatch.py`. |
| `cut/SISYPHUS_v2.mp4` | **The approved cut.** Picture: L1 fixed, the eye match cut, C1 as delivered, the impact cut, L2 graded, the title. Sound: the takes' own Weave sound. | `tools/assemble.py`, then the mux with `out/cut/mix_takes.wav` (`tools/mix_takes.py`). Re-encoded here at about 7.5 Mb/s to fit under 100 MB. |
| `cut/SISYPHUS_v3.mp4`, `cut/SISYPHUS_v4.mp4` | v2 with C1 replaced by the 2D pass (`v3`: `C1_2d`; `v4`: `C1_2d_hatch`). Same sound as v2. | As v2, with `--c1` pointing at the new C1. Re-encoded in the same way. |
| `cel/C1_v5.mp4` | Cel and ink with a drawn eye transition, held poses, tapered hatching and a camera move into the live roll. 625 frames, original C1 audio. | `tools/c1_v5.py` and `tools/v5_*.py`. |
| `cut/SISYPHUS_v5.mp4` | Full v5 cut. The new drawing starts at frame 793 and the live rollback resumes at 1418. | Run `python3 tools/c1_v5.py` from `ai-film/sisyphus/`. The output in `out/v5/` uses v2's live shots, title and audio directly. |
| `refs/R06_t1.webp` | The ink model sheet: Sisyphus, the stone and the slope in black brush ink. | Generated from `prompts/refs/`. |
| `refs/R07_t1.webp` | The colour cel model sheet: an edit of R06. | Generated from `prompts/refs/R07_cel_sheet.md`. |

## What is not here, and why

- **Jankovics's *Sisyphus* (1974) and the study stills from it.** That is someone else's copyrighted film. It was studied for its grammar only (the load, weighted strokes, subjective scale), and its frames and sound must never be copied into this film or committed.
- **The clay source image.** Its origin is not clear, so it stays out until the author says otherwise.
- **The song, the sound effect sources, and everything in `out/`** (renders, intake sheets, the mix WAV, the title card). `out/` and `audio/gen/` are gitignored.
- **The master files.** The cuts here are re-encoded copies. The takes are the files as received.

## The film's clock

| Part | Film time | Frames |
| --- | --- | --- |
| L1 (live) | 0:00.000–0:33.042 | 793 (0–792) |
| C1 (cel, then ink) | 0:33.042–0:59.083 | 625 (793–1417) |
| L2 (live) | 0:59.083–1:28.125 | 697 (1418–2114) |
| Title | 1:28.125–1:30.125 | 48 (2115–2162) |
| **Total** | **90.125 s** | **2163** |

The two joins:
- **0:33, the eye match cut.** Over L1's last 36 frames, `assemble.py` pushes in digitally about a fixed point, so that the live iris (831, 427) lands where C1's drawn iris opens in its first frame (958, 552), at 2.8 times the size. Then a straight cut. A new C1 must keep its first frame's iris at (958, 552) and at the same size, or the join breaks.
- **0:59, the impact.** A hard cut from the drawn stone striking the slope to the live stone hitting the ground.

## Rebuilding the cut with a new C1

A new C1 must stay **625 frames at 24 fps**, so that the sound stays in sync. Run these from `ai-film/sisyphus/`:

```bash
# the title card (2 s), made once
python3 tools/make_title.py out/title/S14_title.mp4

# the picture
python3 tools/assemble.py --l1 media/takes/L1_t1_fix.mp4 --c1 NEW_C1.mp4 \
    --l2 media/takes/L2_t1.mp4 --title out/title/S14_title.mp4 --out out/cut/picture.mp4

# the sound: either rebuild the approved mix from the takes' own sound...
python3 tools/mix_takes.py --parts media/takes/L1_t1_fix.mp4 media/takes/C1_t1.mp4 media/takes/L2_t1.mp4 \
    --title-len 2.0 --out out/cut/mix_takes.wav
#    (needs numpy, scipy and pyloudnorm)
# ...or take it straight from the approved cut, whose clock is the same:
#    use media/cut/SISYPHUS_v2.mp4 as the second input below and map 1:a.

# the mux
ffmpeg -i out/cut/picture.mp4 -i out/cut/mix_takes.wav -map 0:v -map 1:a -c:v copy \
    -c:a aac -b:a 256k -ar 48000 -movflags +faststart out/cut/SISYPHUS_new.mp4
```

Check the result before using it:
- `ffprobe -count_frames` gives 2163 frames.
- The two joins look right at full size (frames 792/793 and 1417/1418).
- The loudness is unchanged (about −19.9 LUFS, true peak −1.8 dBTP).
