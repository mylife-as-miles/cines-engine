# Fix the BT.601/709 colour bug

*Helper report, 2026-11-28 10:04 UTC*

The colour fix is in and `tools/check_colour.py` passes on every path. Before the fix every encode path failed: up to 40 levels off on pure green, 10 on the cognac. After it the worst patch is 2.7 levels. I made no commits, but another session has been committing snapshots of my work as I went (cb388f2, 562db95, 064294e, 6c379cf). `tools/check_colour.py` (a docstring edit) is still uncommitted.

**Files changed** (all under `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/`)
- `gfx/doc_composite.py`:
  - New shared pieces: `TO_YUV` (`scale=out_color_matrix=bt709:out_range=tv,format=yuv420p`), `FROM_YUV`, `TAGS`, and `grade_filter_yuv()`. That function puts the BT.709 conversion just before the grain, where ffmpeg's own BT.601 conversion used to sit, so the grain still lands on the 4:2:0 planes.
  - The video encode uses these.
  - `Texture` now decodes with ffmpeg, by the file's own matrix and with accurate rounding, instead of OpenCV. OpenCV read 1-2 levels low (the cognac came back 200,98,49).
- `gfx/type_render.js`: the mp4 output converts with BT.709 before x264. The alpha `.mov` is unchanged.
- `gfx/split.py`:
  - Its graded encodes (`render_clip`, `deliver_plates`) use `grade_filter_yuv` and tag their intermediates; `deliver_one` uses `TO_YUV`.
  - The gutter is now a strip of its colour converted with BT.709. `drawbox` converts its colour with BT.601, though for this dark grey the two agree within one code value.
  - The cut-away overlay stays YUV on YUV. The docstrings are updated, and the tote fit still runs on the decoded file.
- `gfx/plate_type.py`: the graded intermediate is BT.709 and tagged. The type is still laid on in RGB (rgba over rgba, as before), but both conversions are now named.
- `gfx/montage.py`: the plate parts are BT.709 and tagged. The concat is untouched because every part is true BT.709.
- `gfx/typetest_build.sh`: its 601→709 conversion gains `flags=bicubic+accurate_rnd+full_chroma_int`. Without them it lost up to 4 levels.
- `tools/assemble.py`:
  - `RENDER_VERSION` goes from 4 to 5.
  - Plate shots without type use `grade_filter_yuv`; shots with type convert with `TO_YUV` after the overlays (the grain stays in RGB there, as before).
  - The piece re-encode reads each piece's tag: BT.709 pieces pass through bit-exact (checked by md5), and untagged canvas pieces are converted from BT.601.
  - `join_cmd` is unchanged; it joins true BT.709 shots.
- `tools/check_colour.py` (new): drives each tool's own code with flat 64×64 patches, three rows in both halves, inside a temporary sandbox. Run it as `<gfx python> tools/check_colour.py [--only …] [--keep]`; it takes about 90 s and exits 1 on any fail.

I confirmed with ffmpeg's verbose output that every filter graph still uses the same pixel formats as before; only the matrices and rounding flags changed. `in_color_matrix=auto` does read untagged input as BT.601, as you suspected.

**Error tables** (max per-channel error of a patch's mean, in 8-bit levels). The pass mark is ≤3 on ffmpeg's own decode, honouring the tags. "exact" is the same decode with accurate rounding, closer to what a player shows. For graded paths the reference is the film's grade in RGB plus the grain's own small, known bias.

Before (run on the pre-fix versions from 562db95^ / 064294e^):
```
path                          cognac 100,62,40  30   235   red green  blue |  max exact gutter
type_render.js seq             10.0   3.0      0.0  0.0  23.0  40.0  14.0 | 40.0 39.0        FAIL
canvas_render (untagged)        2.0   1.0      0.0  0.0   2.0   0.0   1.0 |  2.0  1.0        pass
typetest_build.sh mux           4.0   3.0      4.0  4.0   4.0   2.0   4.0 |  4.0  3.0        FAIL
doc_composite (plate)           3.4   2.4      2.1  1.9   9.8  20.2   6.0 | 20.2 18.9        FAIL
doc_composite (canvas tex)      4.4   3.1      2.1  2.0  10.4  20.1   6.0 | 20.1 18.8        FAIL
split clip                     10.0   3.0      2.2  1.9  23.0  40.0  14.0 | 40.0 39.0  2.5   FAIL
split fit (deliver_plates)      3.5   2.4      2.6  2.2   9.8  20.1   5.8 | 20.1 20.1        FAIL
plate_type                     10.0   3.7      2.6  2.8  23.0  40.0  14.0 | 40.0 39.0        FAIL
montage concat                 10.0   3.0      2.2  2.0  23.0  40.0  14.0 | 40.0 39.0        FAIL
assemble cache plate+type      10.0   3.5      2.1  1.9  23.0  40.0  14.0 | 40.0 39.0        FAIL
assemble cache plate            3.4   2.5      2.1  2.0   9.8  20.3   6.0 | 20.3 19.0        FAIL
assemble cache canvas piece    10.0   3.0      0.0  0.0  23.0  40.0  14.0 | 40.0 39.0        FAIL
assemble cache type_render pc  10.0   3.0      0.0  0.0  23.0  40.0  14.0 | 40.0 39.0        FAIL
assemble join                  10.0   3.5      2.0  2.1  23.0  40.0  14.0 | 40.0 39.0        FAIL
```
After:
```
type_render.js seq              2.0   2.0      0.0  0.0   1.0   1.0   1.0 |  2.0  1.0        pass
canvas_render (untagged)        2.0   1.0      0.0  0.0   2.0   0.0   1.0 |  2.0  1.0        pass
typetest_build.sh mux           2.0   2.0      0.0  0.0   2.0   1.0   1.0 |  2.0  1.0        pass
doc_composite (plate)           1.8   2.0      1.7  1.7   2.2   2.0   1.5 |  2.2  1.1        pass
doc_composite (canvas tex)      2.1   2.0      1.7  1.8   2.7   1.7   1.5 |  2.7  3.2        pass
split clip                      2.0   2.0      1.8  1.8   2.1   1.8   1.7 |  2.1  1.1  2.5   pass
split fit (deliver_plates)      1.8   1.9      2.1  1.9   2.2   2.0   1.8 |  2.2  2.2        pass
plate_type                      2.0   2.0      1.4  1.6   2.5   1.9   1.8 |  2.5  1.2        pass
montage concat                  2.0   2.0      1.7  1.8   2.2   1.7   1.6 |  2.2  1.2        pass
assemble cache plate+type       2.0   2.0      1.7  1.8   2.1   1.5   2.0 |  2.1  1.1        pass
assemble cache plate            1.9   2.0      1.7  1.8   2.3   1.9   1.5 |  2.3  1.1        pass
assemble cache canvas piece     2.0   2.0      0.0  0.0   2.0   1.0   1.0 |  2.0  1.0        pass
assemble cache type_render pc   2.0   2.0      0.0  0.0   1.0   1.0   1.0 |  2.0  1.0        pass
assemble join                   2.0   2.1      1.9  1.8   2.1   1.7   2.0 |  2.1  1.1        pass
```
Every output is tagged bt709/bt709/bt709, tv range.

**Things I could not fix, or that need your decision**
1. **`gfx/seam.html` (comment around lines 409-415) was tuned to look right through the bug.** Until now the cut-away's leather read 103,62,39 in the file (hue 21.6). It will now decode as drawn: 98,59,40 (hue 19.7, S 0.42, L 0.271). The split re-fits both totes on the file every run to 22 / 0.42 / 0.275, so the cut-away will read about 2° redder than the totes it cuts from. I didn't touch it because that's a visual call; the comment there is now out of date.
2. **Existing renders still carry the bug until they are re-rendered.** That covers `out/film/shots`, `out/film/pieces`, `out/gfx/*` and `animatic_v1*` / `animatic_v2*.mp4`; I didn't render any reels.
   - The `RENDER_VERSION` bump forces every shot to re-render.
   - Old pieces re-render only because the tool files are now newer than them, which is a file-date check. A file that was wrongly tagged can't be told from a true BT.709 one by its tags.
   - Canvas pieces are reused, which is correct: they were right all along and are now converted when the shot is cached.
   - I found nothing in the repo that makes the `animatic_v2` / fullmix files. `tools/mix.py` and the edl tools don't exist in `tools/`. `audio/tools/mix.py`, `edl_anchor.py` and `retime.py` write no video, and `style_boards.py` writes JPEGs, which are correct by their own standard.
3. **The `Texture` decoder change brightens textures slightly and alters some edge pixels.** Screen textures come out 0.2-1.5 levels brighter (the old low rounding is gone). In the email texture 0.3% of pixels, on the edges of coloured text, differ by more than 3 levels; after a screen-scale blur that falls to about 0.05%. A real `scale_overweight` still changed by 0.02 levels on average, 4 at most.
4. **One patch reads 3.2 on the "exact" decode.** It's a cognac patch in the canvas-texture `doc_composite` path, off in red. ffmpeg's decode reads 2.7 there, so it passes. I believe it is chroma loss from the two H.264 encodes in that chain (CRF 14 texture, then CRF 16 output), but I didn't confirm that for this patch.
5. **The grade's grain shifts moving shots slightly cool, and I left it.** ffmpeg's grain averages -0.5 code values per plane. On the YUV planes, where moving plates have always put it, that moves colour by about (-1.5, -0.2, -1.6) levels compared with a still graded in RGB. It's part of the grade, so I kept it, and the checker allows for it.
6. **The gutter measurement can't tell the two matrices apart.** Its luma is exact, but x264 smears the colour of a 4 px strip into its neighbours, about 2.5 levels both before and after.

**What `scenes/anim_tests/encode.py` needs** (I didn't touch it): it currently builds `-vf grade + ",format=yuv420p"`, so ffmpeg converts with BT.601 just before the grain while the file is tagged BT.709. The fix is to insert the conversion before the grain, the same as `grade_filter_yuv()` does: `grade.replace(",noise=", ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=")`, or append it at the end if the grade has no grain. Its tags, including `-color_range tv`, can stay as they are.
