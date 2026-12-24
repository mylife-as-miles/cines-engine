# Prepare the GPU calibration shots

*Helper report, 2026-11-28 08:10 UTC*

## Animated calibration test: built, previewed and packed (nothing rented, nothing committed)

All three shots are built from code, previewed on the CPU here and packed for the GPU box. Your three new requirements are in: `--engine EEVEE|CYCLES` with a frame range, BT.709 encodes, and the box's Blender at `/workspace/blender/...`. The lean test is `./run_gpu.sh lean`: frames 35-82 of each shot, in Cycles and then Eevee, two processes per GPU.

The production folder is `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/`; paths below are relative to it.

### What each shot shows and how it is built
Each shot has its own build script and shares `scenes/anim_tests/common.py`. The stage builders are imported unchanged.

**A, typing (`shot_a_typing.py`).** The `evidence_table` stage in its Ch 02 state, the beat of the `laptop` and `screen` plates.
- The laptop is moved to the table's front edge, and its keycaps are split into 60 objects that can travel. Dawn (`people.dawn()`) sits on a plain chair.
- Typing is solved rather than keyed by eye: 20 seeded keystrokes, each a lift, a strike, a hold and a release, plus the right thumb on the space bar.
- Each frame the wrist is fitted exactly, the forearm turned so the palm faces down, and each finger's curl solved so its pad sits on its key.
- A key moves only as deep as the finger pushes it (1.4 mm of travel). Resting pads sit within ±0.01 mm of the key tops.
- Camera: 50 mm at f/2.8, from low at the front right, pushing in 7 cm.

**B, the walk to the scale (`shot_b_walk.py`).** The `checkin_hall` stage with its cast. No motion capture: the walk is procedural on Dawn's own Rigify rig, so no licence is needed.
- Feet: IK, planted for each stance. The foot rocks on the heel, lies flat, then rises on the ball with the toe kept flat. Each swing follows a smooth path.
- Hips: 1.0 m/s with a natural bob, sway, turn and drop, lowered on any frame where a leg could not otherwise reach.
- Left hand carries the black duffel, a damped pendulum swinging up to about 7°. Right hand pulls the case.
- The case follows the hand like a towed two-wheeler, tilting 38-42°. Its handle is pulled out 30 cm and its grip slimmed to about 20 × 17 mm.
- The grips are solved once: each handle is laid across the palm and every finger and thumb curls until it touches.
- Camera: 32 mm tracking alongside her. She starts as a silhouette against the night windows and walks into the lit island; the agent and the scale come into frame.

**C, the corridor (`shot_c_corridor.py`).** The `detention_corridor` stage in its `corridor` camera state.
- The camera dollies 1.2 m at 0.25 m/s, 28 mm at f/4.
- The haze is thicker (0.0042) with a still noise texture.
- A shaft of light from the near cell's barred window crosses the corridor, in denser air that exists only inside the beam, so the bars cut it into slats.
- 5,100 seeded dust motes drift slowly, about half of them in that beam.
- The visitation room door swings softly shut between 1.4 s and 4.2 s, and the warm light from its gap fades with it.

### Checks
- **B feet:** a planted heel or ball moves at most 5.5 mm while planted (limit 20 mm), and no planted point sinks more than 0.2 mm into the floor.
- **B intersections:** none between Dawn and the duffel, the duffel and the case, or anything and the queue posts. The one contact left is the right thumb tip, about 2 mm into the case's grip.
- **A hands:** a 1-2 mm whole-hand jump appeared in the first preview at frame 68. It came from the shared arm fitter, which answers in 0.5° steps; I replaced it with an exact solve. The hand now moves at most 0.31 mm per frame.
- **Previews:** every frame was checked for missing, black and flat frames and for sudden jumps; none remain.
- **What I did not do:** I looked at contact sheets, frame differences and these numbers, not at real-time playback.
- **Repeatability:** two builds of C gave identical results, including every dust point. A rebuilt to the same fingerprint before its last fix. B was not rebuilt twice.

### Previews (640x360, BT.709)
- `out/anim_tests/preview_A.mp4`: frames 35-82 only (2 s, the lean-test range), from the shipped file. Cycles, 12 samples.
- `out/anim_tests/preview_B.mp4`: all 116 frames, Cycles, 8 samples.
- `out/anim_tests/preview_C.mp4`: all 116 frames, Cycles, 8 samples. It was rendered just before the haze texture was made still (it had drifted about 5 cm/s); motion is otherwise the same.
- Clay frames: `out/anim_tests/clay/{A_typing,B_walk,C_corridor}_clay_0058.png`.
- Eevee was tested on one frame of each shot. Eevee 5.3 crashed with motion blur on the cast's hair, so `render.py` turns the hair into a plain mesh before Eevee renders.

### Time per frame here, at preview settings
| Shot | Samples | Seconds per frame | Conditions |
| --- | --- | --- | --- |
| A | 12 | 31.9 | 2 threads, moderate load |
| B | 8 | 17.3 | 2 threads, moderate load |
| C | 8 | 38.5 | 4 threads, heavy load from other renders |

Measured cost of one final frame (1920x1080, 128 samples) on this machine's CPU:

| Shot | Sampling (CPU-seconds) | Per-frame scene work (CPU-seconds) | On this 4-core box |
| --- | --- | --- | --- |
| A | 2,794 | 24 | about 12 min |
| B | 2,193 | 12 | about 9 min |
| C | 5,893 | 5 | about 25 min |

The per-frame scene work is mostly single-threaded: Dawn's body, clothes and hair are re-evaluated at render subdivision for each motion-blur step.

### Estimate on one RTX PRO 6000 (1920x1080, 128 samples)
| Shot | Cycles, one process per GPU | Cycles, two processes per GPU | Eevee, one process | Eevee, two processes |
| --- | --- | --- | --- | --- |
| A | 13-15 s | 6-8 s | 11-14 s | 6-7 s |
| B | 7-9 s | 4-5 s | 6-8 s | 3-4 s |
| C | 7-10 s | 5-7 s | 3-5 s | 2-3 s |

How I got these numbers:
- **GPU sampling.** I divided the measured CPU-seconds by about 1,000-1,500 CPU-thread-seconds per GPU-second. That ratio comes from Blender Open Data scores I remember, not checked: opendata.blender.org is blocked from this session.
- **Result for sampling alone:** A 1.9-2.8 s, B 1.5-2.2 s, C 3.9-5.9 s (C's volumes may run up to about 8 s).
- **Scene work on the box's CPU.** I assumed it is about twice as fast per core as this machine's: A about 10-12 s, B 5-6 s, C 2-3 s.
- **Write-out.** Denoising and writing add about 0.5 s.
- **What dominates.** For the character shots it is that CPU work, not the GPU, and Eevee does not remove it. Two processes per GPU let one prepare while the other renders, which is why `run_gpu.sh lean` uses them by default.
- **Uncertainty:** ±40%. The test will replace these numbers.

**The lean test** (288 frames) comes to about 24 minutes of rendering, plus about 10 minutes of start-up (kernel loading, Eevee shader compiling, scene loading) and about 5 minutes of setup. That is about 40 minutes of box time, roughly 65 credits (range 50-80).

**What the 300-500 credit budget buys:** 3-5 GPU-hours.
- That is about 2,000-3,500 frames in Cycles or 3,000-5,500 in Eevee: roughly 1.5-4 minutes of 3D animation.
- The plan's 8:20 of 3D (about 14,000 frames) would need about 20 GPU-hours, around 2,000 credits.
- The biggest saving would be lighter characters (subdivision 1, fewer motion-blur steps) wherever a figure is small in frame.

### Package for the GPU box
- **Tar:** `out/anim_tests/prize_anim_test_gpu.tar`, 85.4 MB, 41 files, with `MANIFEST.sha256` inside and `.sha256` beside it. It holds the three self-contained .blend files with textures packed in, `render.py`, `encode.py`, `check_gpu.py`, `run_gpu.sh`, `RUN_ON_GPU.md`, `grade_A.txt`, and the build code under `source/`.
- **Tested from an unpacked copy:** shot C rendered and encoded correctly. `render.py` exits with code 3 instead of using the CPU when no OptiX card is found (tested here), and when Eevee would draw with a software renderer.
- **`RUN_ON_GPU.md`:** uses `/workspace/blender/blender-5.3.0-linux-x64/blender` and the `apt-get` list for each new box. Steps: check the card, optional timed frames, `lean`, encode.
- **`encode.py`:** uses the same grade and BT.709 settings as `gfx/doc_composite.py`; I checked the strings are identical.

### Still weak
- **A:**
  - The thumbs' angles sit at the edge of the range I searched, so they may look stiff.
  - The pinkies rest on the row below the home keys.
  - Strokes are home-row keys plus the space bar only.
  - The stone hands are close to white under the screen light at exposure -2.1.
  - The blank keyboard is mirrored left to right; it cannot be seen.
- **B:**
  - The stride reads long and the knees stay a little bent: the hips are lowered on 61 of 116 frames.
  - There is little arm swing, because both hands carry a bag.
  - The duffel's own strap loops lie on the bag, which hangs about 3 cm under the fist. This is on her far side and mostly hidden.
  - The thumb meets the grip by about 2 mm.
  - The case wheels do not turn, and the agent is static.
- **C:**
  - The beam is a cheat: a 9 kW spotlight inside the cell, with denser air only inside the beam.
  - The dust is 1-3 px at 1080p and hardly reads at preview size.
  - The 8-sample preview shows blotchy, noisy walls.

### Findings for the shared code
- `setkit.render` never manages to set the "AgX - Base Contrast" look: its check always fails, so every render of the film uses AgX with look "None". My files match the film.
- An animated value inside a volume's material makes Cycles rebuild the volume every frame: 25 CPU-seconds a frame in C. Static textures avoid it.
- `rigged.fit_wrist` answers in 0.5° steps, which makes hands jump in animation. `arm_newton` in `shot_a_typing.py` is an exact replacement.

Both container restarts were out-of-memory events. Eevee on this machine's software renderer peaked around 5 GB, so I now run one Blender process at a time with 2 threads.

Files are in `scenes/anim_tests/`: `common.py`, `shot_a_typing.py`, `shot_b_walk.py`, `shot_c_corridor.py`, `render.py`, `encode.py`, `check_gpu.py`, `run_gpu.sh`, `RUN_ON_GPU.md`, `package.py`, `measure_cpu.py`, `check_frames.py`. Outputs and logs are under `out/anim_tests/` (git-ignored). Nothing was committed, and no GPU or Higgsfield tool was used.
