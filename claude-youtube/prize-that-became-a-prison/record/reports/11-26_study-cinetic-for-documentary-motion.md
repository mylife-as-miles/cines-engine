# Study cinetic for documentary motion

*Helper report, 2026-11-26 06:56 UTC*

I read the repo without changing anything or running any of its code. The only commands I ran checked this machine's Node, ffmpeg, Python packages and browsers.

**Caveat:** cinetic is built for product launch films, and several of its checks would reject our film: one-word lines and questions ("YES", "WHEN?"), lines over 7 words or wrapped (quotes), capitals except on 1–2-word labels, and any statement that fades out. Take its numbers, not its checks.

**1. Devices** (frames at 60 fps)
- **Date card:** the `calm` canonical reveal (copy-and-type.md §8). Each word fades in over 28 f on `E.snapOut` and rises a third of the line height over 22 f, 11 f apart. Quieter is `dv-ink-in-place` (type-arrivals.md): no movement, 38 % opacity on frame 1, full by 20–32 f.
- **YES → WHEN?:** the `erode` preset (`dv-erode-and-rise`, TypePresets.tsx). It holds 54 f, the old letters leave every 3 f through a 10 px smear, and the new letters rise 0.45 em, 20 f each, 6 f apart. The alternative is `redact`: a box hops one word every 2 f.
- **Typed quote:** `TypeOn kind="human"` (`dv-typing-human`): 30 characters a second in runs, pauses at commas, the last word slower. Hold it at least 72 f afterwards, and count characters from `Math.round(frame)`.
- **Highlighter:** emphasis `marker` (devices/type-emphasis.md): a 1.12 em bar with 0.14 em side padding that wipes on in 10 f on `E.snapOut`.
- **2014 → 2026:** `fx/Roll`. Either `dv-rolling-digits` (12 f per change, fast then slowing) or `dv-stepped-tail-counter` (steps of 2,2,2,2,2,4,6 f, landing on the cue), with fixed-width digits.
- **Route:** `fx/DrawPath`: a long route draws in 48–60 f on `E.strongInOut`, 2.5 px wide. Dashes are 12/10 and revealed through a mask so they never slide, with a 6 px dot riding the end, never brighter than the type. `cam-lead-follow` (library/camera.md) keeps the camera on it: lag 0.08 a frame, peak 12.5 px/f.

**2. Type and contrast** (copy-and-type.md §6–7, brand-and-color.md §9)
- Inter loads through `opsz.css`, and every size from 32 px up gets the display cut.
- Calm sizes, as px / weight / tracking in em: line 84/450/0 (leading 1.2), display 160/500/−0.01, hero 200/500/−0.01, giant 640/500/+0.02 (once per film).
- Story lines are at least 72 px, and nothing under 36 px stays sharp for more than 6 f.
- Lines run up to 61–84 % of the frame width, about 28 characters at 84 px. Past about 44 characters it cuts words rather than wrapping. Figures are fixed-width.
- Near-black stage (`inkStage`): ground at OKLCH lightness 0.06–0.23, never #000. Type at 0.92–0.99. Accent at 0.63–0.85 with chroma 0.07–0.16, no neon.
- Contrast: statements 7:1, secondary lines 3:1, small text 4.5:1. Over photos, anything under 4.5:1 fails. Gradients are pre-rendered with dither so they don't band.

**3. Motion** (motion-tokens.md, timing-grid.md §9, finishing.md §2)
- Nothing moves on a linear curve except colour changes, counters and constant drifts. Arrivals use arrive curves (`glideOut`, 34 f) and exits use leave curves.
- Duration is 0.5 s plus 1.6 ms per px travelled, the camera 0.9–3 s, and the slowest move at least 3× the fastest. Zooms run in log space, nothing scales up from zero, and type never overshoots.
- No change happens in a single frame (glide it over 16 f).
- Every move lands below 10 % of its peak speed before a cut. At most 2 main moves per 3 s, ordinary moves up to 25 px/f, and under 90 px/s while text is read.
- A line holds max(52, 36 + 7 × words) frames after it finishes arriving. During that hold the frame keeps a 0.3–1 px/f drift or a 1–3 % creep. 2.5 s with nothing changing fails, and staggers vary by at least 15 %.
- Motion blur is off by default. When on, it is a 180° shutter above about 12 px/f, and anything faster than 60–80 px/f should be redesigned. Sub-frames are averaged outside the browser (`accumulate.py`).

**4. Running it headless here**
- **HyperFrames:** 0.8.79 (Apache-2.0); the repo verified it with Chromium 141.
  - It needs npm registry access for `npx hyperframes@0.8.79`, gsap 3.14.2 and Inter.
  - Set `HYPERFRAMES_NO_TELEMETRY=1` and `HYPERFRAMES_SKIP_SKILLS=1`; its `init` command installs its own agent skills into ~/.claude/skills.
  - `hf-finish.sh` looks for the browser in a path that doesn't match this machine's (/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell). Without `HYPERFRAMES_BROWSER_PATH` set to that, it downloads its own.
  - No GPU only matters for WebGL. Moving our draw(t) pages to GSAP isn't worth it.
- **Usable on our own MP4/PNG output without the engine:**
  - `forensics.py` with `--cuts`, `--freeze-ok` and `--pace calm`, plus `measure-speed.py`; both need opencv.
  - `accumulate.py --uniform K --in-fps` for motion blur from frames rendered at K× the frame rate.
  - `sheet.py` and `probe.py`.
- **This machine:** Node 22.23.5, ffmpeg 6.1.1 with libx264, Python 3.13 with numpy and Pillow. Missing: opencv-python, scipy, soundfile, pyloudnorm, librosa.

**5. Licence**
- MIT, © 2026 Leonxlnx.
- **Don't reuse:**
  - docs/brand (cinetic's own mark).
  - The Tessel example's look.
  - Logos fetched by `logos.mjs` (other companies' trademarks).
  - The Burst portraits in content-people.json (their own licence).
  - Music, sound-effect and footage catalogue entries (links only, each with its own licence).
- Fonts are OFL-1.1 and Phosphor icons are MIT; keep their notices.

Files:
- /home/user/leonxlnx/cinetic/LICENSE
- /home/user/leonxlnx/cinetic/skills/cinetic/SKILL.md
- /home/user/leonxlnx/cinetic/skills/cinetic/references/copy-and-type.md
- /home/user/leonxlnx/cinetic/skills/cinetic/references/motion-tokens.md
- /home/user/leonxlnx/cinetic/skills/cinetic/references/hyperframes-engine.md
- /home/user/leonxlnx/cinetic/skills/cinetic/references/devices/type-arrivals.md
- /home/user/leonxlnx/cinetic/skills/cinetic/assets/remotion-starter/src/fx/TypePresets.tsx
- /home/user/leonxlnx/cinetic/skills/cinetic/assets/remotion-starter/src/fx/DrawPath.tsx
