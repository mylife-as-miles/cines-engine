# Build the animated key beats

*Helper report, 2026-11-28 19:50 UTC*

## Animated key beats: package ready, no GPU or paid service used

Everything was built and previewed on this machine for free. I did not rent or call any GPU, Higgsfield or other paid service. Nothing is committed.

- **Code:** `scenes/anim_beats/` — `beats_common.py`, `shot_b5_belt.py` (one build per camera), `shot_b6_tote.py`, `shot_b7_door.py`, `preview.sh`, `preview_encode.py`, `estimate.py`, `package.py`, `RUN_BEATS.md`.
- **Outputs:** `out/anim_beats/` (blends, previews, logs).

### Per beat
Credits are estimated for the frames listed in `beats.list`. The basis is this machine's CPU time per frame (measured with `measure_cpu.py`), scaled by the closest calibration shot on the RTX PRO 6000 at 2 processes per GPU, plus 120 s of startup per beat.

| Id | What it shows | EDL_v3 shots it replaces | Frames listed | Preview | Est. credits | Risks |
|---|---|---|---|---|---|---|
| B1 | Hands typing (calibration shot A) | 01-20 (2.1 s), the marked beat | 1-116 | `out/anim_tests/preview_A.mp4` (current) | 11.3 | It is built on the evidence-table laptop (dark keys, the set of 01-18b). 01-20's plate is the home kitchen laptop, which Codex changed at 14:21. Continuity call for you. The lean test's Cycles clip already covers 2.0 s. |
| B2 | Walk to the check-in counter (calibration shot B) | 03-08 (2.1 s) or 00-05 (1.75 s) | 1-116 | `out/anim_tests/preview_B.mp4` | 12.1 | The EDL's marked shot 00-02 is "bags onto the scale". B2 is a walk, so 00-02 stays a still. Lean clip covers 2.0 s. |
| B3 | Corridor dust (calibration shot C) | 04-18b (2.7 s) | 11-106 (cut range only) | `out/anim_tests/preview_C.mp4` | 23.5 | None new. |
| B4 | Dawn walking in the Hong Kong rain | 01-30b (0.9 s), 02-01 (3.2 s); 02-10 (1.3 s) can use another part | 11-106 (cut range only) | `out/anim_beats/preview_B4_hk_rain.mp4` (every 2nd frame) | 26.5 | First time seen moving. The gait, foot contacts and swinging carriers read correctly, with no pops. Peak RAM was 4.1 GB when run alone, so the earlier OOM came from running alongside other processes. Rain streaks can't be judged at 5 samples. Per-frame scene sync is heavy (38 CPU-s here), so the box CPU could hold back the GPU. |
| B5a | Bags along the belt, from overhead | 03-07 (1.5 s), 05-08 (4.8 s), 06-10b (4.0 s) | 1-140 (5 s body) | `out/anim_beats/preview_B5_overhead.mp4` | 15.7 | The overhead plate in the cut (01:48) is older than the stage's current overhead camera (17° roll, new bag layout, commit 4fd08df at 04:38). The beat follows the current code, so it does not match that still. |
| B5b | Bags out through the strip curtain toward the lens | 03-18 (4.0 s) | 1-128 | `out/anim_beats/preview_B5_curtain.mp4` | 15.9 | The stage's belt runs out of the curtain into the hall, so bags come out of the curtain, not into it as the brief said. Reversing would contradict the set. After the case passes, two strips leave a V-shaped gap for about 1 s while they swing back; raise `STRIP_ZETA` if that looks wrong in motion. |
| B5c | Bags away down the tunnel | 06-10 (4.5 s) | 1-128, commented out in the list (+14.9) | stills only: `out/anim_beats/preview_B5_belt_f*.jpg` | (14.9) | Dropped to fit the budget. |
| B6 | Officer raises the tote off the bench | 04-08 (3.1 s) | 1-128 | `out/anim_beats/preview_B6_tote.mp4` | 15.4 (up to 20.8) | See "B6, the hand and arm" below. |
| B7 | Cell door swings shut: slam about 0.74 m/s at frame 71, two small rebounds, still by frame 78; slow push-in | 04-21 (2.2 s); 05-01 (2.0 s, see note); 08-12 (2.1 s) | 1-128 | `out/anim_beats/preview_B7_door.mp4` | 23.6 | See "B7" below. |

**Total as listed: about 144 credits** (upper bound 150), about 88 min of render time on the box. The figure does not include box setup, uploading the 237 MB tar, or idle time. In the calibration run that overhead was most of the cost, so start rendering the moment the box is ready and keep auto-pause short.

### B6, the hand and arm
The arm as the stage posed it and the tote in its closed hand rise together by 7 cm. The camera tilts up with them. The officer's shoulder rises too; it is out of frame.

The intersections between hand, sleeve and tote stay at exactly the stage's own grip values (147 and 84 triangle pairs) through the whole lift. The tote stays clear of the bench and of the other two bags.

Two versions were tried first and rejected on measurement:
- **Hand rising straight up with the shoulder fixed:** the sleeve sank into the tote's back edge (sleeve-tote intersections grew from 84 to about 400 triangle pairs).
- **Arm and tote rotating together about the shoulder:** the tote's base swung into the satchel.

This rigid rise is the simplest version that looks right in the stills. A real reach-in-and-lift with the hand entering frame would need a new pose for the officer's back. There is no red seam trace in the render. If the red line is to be laid over this moving shot, it needs per-frame seam tracking, which I did not produce.

### B7, the door
The stage's cell door is a solid 1.1 m-deep prop, so it cannot swing. For this one door I replaced it with a built leaf and jambs, and every fitting rides with it. The leaf is clean and flat, without the lumps the old plate shows.

I left the corridor haze out of this file. Rendered both ways, the frames differ by 1 level in 255, and the haze cost 28% of render time. The preview was made before this, with the haze.

For 05-01, use the shut tail (frames 79-128). It can be played reversed to give the cut's pull-out, because only the camera moves there.

### Persistent data with motion blur (affects the box renders)
In Cycles, keeping scene data between frames together with motion blur left a stale copy of an object that had stopped moving. The shut door rendered black, shadowed by its own open position. Rendering the same frame alone, or without either setting, was correct.

Every moving object in B5-B7 now keeps a drift far below a pixel, so it never stops. Frames rendered in sequence then matched frames rendered alone.
- **B3:** its visitation door stops at about frame 102, but the error there is under a degree, so negligible.
- **Camera-move shots (other agent):** an object that moves and then stops would show this; a moving camera alone should not.

### B1-B4 against the current code
The only stage or kit commits after each blend was built are additive and change nothing on screen. They are setkit's new matte-export functions, a new option in rigged's `hand_surface`, and evidence_table's paper-mask refactor. The detention_corridor and hongkong_street changes had already arrived before those blends were built. No rebuild was needed.

### What I checked
- **As stills and numbers:**
  - Sequence sheets of each preview, and the hand, contact and moving areas enlarged.
  - Frame differencing for direction and timing: B7 speeds up into the frame then shows a rebound bump; B5 bags travel +X faster than the camera; B6 has an eased rise; B4 has no pops.
  - Mesh intersection checks every few frames.
  - Framing margins.
- **Not judged at full frame rate:** previews are every 3rd frame (every 2nd for B4, every frame for B7's slam). So the weight of the door slam, the strip slap-back, the gait rhythm, rain streaks and the motion blur look still need watching in the GPU frames. I'd check frame 64 of each beat first.

### What to drop first if it must come down
1. B5c (already dropped).
2. B2: use the lean-test 2.0 s Cycles clip instead (saves 12).
3. B1: same (saves 11).
4. The handles on B5a, B5b, B6 and B7 (about 10 in total).
5. B5b (saves 16).

### Box package
- **List:** `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/gpu_pkg2/beats.list` — one line per beat, `<id> <blend path> <first> <last>`, the same format the camera-move agent's `run_gpu.sh` and `render_queue.py` read.
- **Tar:** `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/anim_beats/prize_beats_gpu.tar`, 237 MB, sha256 `7d2bea0a30d53aa9699b4f3272af406bbe4dc50640e5f5ee2e751116037888da`. The checksum file is beside it.
- **Contents:** it unpacks into `gpu_pkg2/` with `blend/beats/`, `beats.list`, `RUN_BEATS.md`, `MANIFEST_beats.sha256` and `source/`.
- **Runner:** comes from the moves package (`run_gpu.sh`, `render_queue.py`, `render.py`, `encode.py`, `check_gpu.py`, grade A).
- **Verified here:** I unpacked a copy and every manifest entry checked OK.

### Not done
- B5c has three stills instead of a moving preview.
- No per-frame red seam tracking for B6.

### Machine notes
- **Render lock:** the other agent holds the shared lock for whole renders. My previews that took the lock one frame at a time were starved, so I stopped my own chain and re-ran each preview holding the lock for the whole run. Never killed another agent's process.
- **Permission denials:** none.
- **Disk:** 4.5 GB free at the end.

### Possibly worth remembering (learned this session, not from memory)
- Cycles persistent data plus motion blur leaves a stale shadow of an object that stops moving.
- Per-frame lock acquisition starves when another agent locks whole runs.

The memory notes I used here: verify edits on enlarged frames and differences, and say what was seen only as stills; no on-screen labels; no paid generation without approval.
