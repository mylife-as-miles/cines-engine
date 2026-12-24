# Frame fixes for the FOOTHOLD master

Code for the free, local repairs spliced into the master. The patches they build are
taken from the film's own frames, so they are not committed; the scripts rebuild them
from master v2. Paths point at the working copies used in the session (`/dev/shm/mw/...`
and the scratchpad); change them to run elsewhere.

| Path | What it does |
| --- | --- |
| `lib/frames.py` | Reads master frames by index as RGB arrays; frame log, subtitle windows, holds |
| `lib/subs.py` | `protect(idx, original, drawn)`: copies the burned-in subtitle back from the original. `protect2` re-letters it over a graded frame with no fringe (used by the shade pass) |
| `fix_grip/` | Master v2: frame 452 holds 451. `pull.py` and `crops.py` cut the frames and crops looked at, `splice.py` and `check.py` put the GOP back with `../splice_gop.py` and check it |
| `seg.py FIRST LAST module.py out.mp4` | Encodes frames FIRST..LAST of the master, through `module.apply` where the index is in `module.FRAMES`, with the master's x264 settings. Splice the result in with `../splice_gop.py` |
| `fix_catch/` | Master v2.1: the catching palm at frame 2722. `build_patch.py --fresh` redraws the palm into `catch_2722_patch.png`; `fix_catch.py` applies it |
| `fix_hole/` | Master v2.1: Lucy and her oil taken out of the view through Gaku's palm hole, frames 2175–2196. `dev/` builds a clean plate of the field from the shot's own frames (`step_plate*`, `step_median`), aligns it to each frame (`step_align`, `align`, `slit_al`, `slit2195*`), matches blur (`step_blur`), cuts the hole and finger-gap masks (`holemask`, `gap`, `gapfix`, `build`) and writes one patch per drawing (`make_assets`); `test_mod` and `sheets` check the result. `fix_hole.py` applies the patches and restores the subtitle |

Master v2.1 was made from v2 with two splices: `seg.py 2175 2222 fix_hole/fix_hole.py seg_hole.mp4`,
then `seg.py 2691 2723 fix_catch/fix_catch.py seg_catch.mp4`, each put in with `splice_gop.py`.
