# GPU package 2: real camera moves and animated beats (29 Nov 2026)

Status: **rendered, 29 Nov 2026.** The author approved all 16 shots with a 315-credit ceiling. The run spent **257.52 credits**. All 16 shots are in `out/gpu_pkg2_results/mp4/` (1080p, BT.709, grade A, CRF 14) and each has been checked. See "Run report" at the end.

Two tars unpack into one folder, `gpu_pkg2/`, and render in one run on one RTX PRO 6000 (98 credits per GPU-hour, two Cycles processes per card):

| Tar | Size | sha256 |
| --- | --- | --- |
| `out/anim_beats/prize_beats_gpu.tar` | 237 MB | `7d2bea0a30d53aa9699b4f3272af406bbe4dc50640e5f5ee2e751116037888da` |
| `out/anim_moves/prize_moves_gpu.tar` | 162 MB | `91d7adb79ebcdd2280bb2bbb0db41a54de49574994be5642e8f44ce216071041` |

They share one file, a reference copy of `scenes/anim_tests/common.py`, and the two copies are identical. Both manifests check out after unpacking.

**Dry run (29 Nov).** I ran the combined runner here on the CPU at 480x270 with 4 spp, on one frame each of B7, B4, B5b and M5:
- all four rendered through `render_queue.py` from the merged lists;
- each was at the right frame number, and none had a missing texture.

## Shots, in render order

The runner renders in the order of the lists, and anything past the ceiling is not rendered. A shot that doesn't render keeps its current 2.5D move in the cut.

| # | Id | What | Where in the cut | Frames | Credits | Running total |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | M5 | Pool of light: crane and tilt down the beam through haze and dust, to the letter | 07-14, 05-04, 05-06 (25 s) | 212 | 10.0 | 10.0 |
| 2 | M6 | Prison gate: crane down from 8 m to eye level in falling rain | 07-18, 08-17 (17 s) | 260 | 33.3 | 43.3 |
| 3 | M2 | Gene at the table: 1 m truck along the end wall, his striped shadow opens | 07-08, 07-10, 08-01, 08-08, 08-13 (21 s) | 188 | 25.0 | 68.3 |
| 4 | B7 | The cell door swings shut; the camera pushes in | beat | 128 | 23.6 | 91.9 |
| 5 | B4 | Dawn walking in the Hong Kong rain | beat | 96 | 26.5 | 118.4 |
| 6 | B1 | Hands typing the reply | beat | 116 | 11.3 | 129.7 |
| 7 | M4 | The empty chair: slow push | 08-16, 08-16b (14 s) | 260 | 9.4 | 139.1 |
| 8 | M7 | Dawn on her bunk: push | 00-26, 07-05b (7 s) | 140 | 9.6 | 148.7 |
| 9 | M8 | The two bags: push with a 4.5° arc | 00-23, 09-14, 09-20 (14 s) | 140 | 5.1 | 153.8 |
| 10 | B5a | Bags along the belt from above | beat | 140 | 15.7 | 169.5 |
| 11 | B5b | Bags out through the strip curtain | beat | 128 | 15.9 | 185.4 |
| 12 | B2 | The walk to the check-in scale | beat | 116 | 12.1 | 197.5 |
| 13 | M1 | Empty visiting booth: truck past the glass | 05-05, 09-09, 09-10, 09-11 (23 s) | 212 | 45.0 | 242.5 |
| 14 | B3 | Dust in the corridor light | beat | 96 | 23.5 | 266.0 |
| 15 | B6 | The officer lifts the tote | beat | 128 | 15.4 | 281.4 |
| 16 | M3 | Gene in his chair: slow push (drop first: its 2.5D push already reads) | 07-11b, 08-03, 08-06, 08-14 (15 s) | 140 | 14.3 | 295.7 |
| | | Kernel builds, box setup, uploading the tars and collecting results | | | about 18 | **about 314** |

Not in the run:
- **M6U** (+24 credits) is a separate crane up for 07-01. M6's rain cannot be played backwards, so 07-01 keeps its current move unless this is approved.
- **B5c** (+15) is the bags going away down the tunnel. It was dropped earlier to fit the budget.

### How the costs were estimated

- **Method.** Each blend was measured on this machine's CPU at its final settings. That time was scaled by the ratio between the CPU measurement and the real RTX PRO 6000 frames in the 28 Nov calibration (`scenes/anim_moves/estimate.py`, `scenes/anim_beats/estimate.py`).
- **Beats.** They are on the calibration's own ratios, so the upper bound is only 150.
- **Moves.** They use the conservative ratio: 158 credits including kernels. The calibration's best ratio would make them 113.

### Camera speed of the moves

The camera speed is the share of the frame width the camera moves per second, measured on the previews with `shot_motion.py`:

| | Speed |
| --- | --- |
| fern's CIA film, median | 3.23 %/s |
| animatic v3.1, overall | 4.30 %/s |
| The eight moves | 2.15 to 4.42 %/s |
| M5 | 3.39 %/s, up from its current 0.12 |

On dark shots with parallax, the homography fit reads high. The builder gives a similarity fit as well: M6 measures 2.80 and M8 0.45 that way.

## Proposed run

1. **Rent.** Rent one RTX PRO 6000 with a short auto-pause.
2. **Upload.** Upload both tars and check their checksums.
3. **Probe each shot.** Render one frame of every shot first, and keep the frames. Compare each with its local preview still, and re-forecast the run from the real per-frame times.
4. **Run.** Render in the order above and stop at the approved ceiling. Each shot is encoded with grade A, BT.709, at CRF 14 as soon as its frames are done.
5. **Collect and stop.** Collect the MP4s and stop the box.

**Spend so far is 120.41 credits.** The author's budget for the whole film is 300-500.

| Ceiling for this run | Covers at the estimates | Film total at most |
| --- | --- | --- |
| 285 (recommended) | Shots 1-14. B6 and M3 render only if the real times come in under the estimate. | about 405 |
| 315 | All 16 | about 435 |

## Things to judge on the GPU frames, not on the previews

The previews are every third frame at 640x360 and 8-12 samples, so the moves look stepped in the review reel. Only the full-rate GPU frames will show:
- whether the moves are smooth;
- the weight of the door slam;
- the slap-back of the curtain strips;
- the rhythm of the walks;
- the rain streaks;
- the motion blur.

## Decisions flagged

- **M5's letter.**
  - The stage had no letter, so the builder added an unfolded handwritten sheet. Its writing is illegible, so it carries no invented text.
  - 07-14's line is "And in this handwritten letter, she refused the surgery."
  - In the chapter 5 uses (05-04, 05-06), the cut ends before the letter comes into view.
- **M1.** The empty stool on the inmate side sits below the counter. No visitor-side eye height shows it.
- **B6.** The lift is 7 cm and may read too small. That is one reason it is near the bottom of the order.
- **B1.** It is built on the evidence-table laptop, but 01-20 uses the kitchen laptop. Use it only where the evidence laptop is the subject.
- **Shots longer than their move.** Three shots in the cut are longer than the move rendered for them:

  | Shot | Its length | The move's body |
  | --- | --- | --- |
  | 07-14 | 14.3 s | M5, 8 s |
  | 08-16 + 08-16b | 13.8 s | M4, 10 s |
  | 08-17 | 11.2 s | M6, 10 s |

  The edit takes up the difference with a straight cut to another angle, inside the existing rules. The moves are not stretched.

## Run report (29 Nov 2026)

**Spend: 257.52 credits, against the 315 ceiling.** The film's GPU total is now 377.93 (120.41 before this run).

| Box | When (UTC) | Credits | How it ended |
| --- | --- | --- | --- |
| e69f7106 | 06:16-06:38 | 35.60 | `runtime_failed`, with no cause in the platform log. Its frames survived on /workspace. |
| 55d070ef | 09:23-11:39 | 221.92 | Stopped by me after all 16 shots were uploaded. |
| Five start attempts | 02:28-09:07 | 0 | No RTX PRO 6000 was free, so each start failed. |

**What went wrong, and what to do next time:**

- **The first box crashed.** Its frame times rose from 5.4 to 6.9 s per worker just before it died, and the resumed box rendered the same shot at 3.4 s. A local test of 25 M6 frames held steady at about 670 MB. The memory log on the second box peaked at 4.2 GB per Blender process, with ample RAM. So the crash was on the platform's side, not in the scenes.
- **`run_gpu.sh` exited at 09:42.** It is likely `set -e` with pipefail in `encode_ready`, where `ls -t | head` can take a SIGPIPE. The render workers kept going, but nothing was encoded or uploaded until `finisher.sh` replaced the loop at 11:00. Fix before reusing it: drop `pipefail`, or take the newest frame without a pipe.
- **Upload links expired early.** Higgsfield's presigned upload links say 24 h, but their temporary credentials expired after one to two hours, and the lifetime varies from link to link. Issue links in small batches just before each upload. Never pre-issue them at package time.

**Measured GPU seconds per frame** (two workers on one RTX PRO 6000), against the estimate:

| Shot | M5 | M6 | M2 | B7 | B4 | B1 | M4 | M7 | M8 | B5a | B5b | B2 | M1 | B3 | B6 | M3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Measured | 1.57 | 3.37 | 4.46 | 3.42 | 8.24 | 2.66 | 1.33 | 2.98 | 1.27 | 2.84 | 3.00 | 2.77 | 6.10 | 8.45 | 4.02 | 2.70 |
| Estimated | 1.6 | 4.6 | 4.7 | 5.8 | 8.9 | 2.5 | 1.2 | 2.3 | 1.1 | 3.3 | 3.6 | 2.8 | 7.7 | 7.8 | 3.5 | 3.5 |

**Checks on every MP4** (`scratchpad check_clip.py`):

- **Camera steps:** even from frame to frame. The largest change in camera step on any camera move is 0.40 px at 480 px wide.
- **Flicker:** none.
- **Intended spikes:** the brightness jump in B5b is the curtain strips parting. The step at B2's end is the camera turning to the counter.
- **B7:** the door slam settles with no ghost of the open door.
- **M5:** the letter's handwriting stays illegible.

**Next:** cut the clips into the animatic in place of the 2.5D plate moves listed per shot above, and measure the film again.
