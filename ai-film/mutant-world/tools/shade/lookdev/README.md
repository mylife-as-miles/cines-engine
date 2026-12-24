# Look development for the shade pass (20 December 2026)

The code for the three looks built in parallel for master v3, and a speed-line prototype. None of the looks passed its blind review (3, 3, 3 and 2 out of 10 against a bar of 8). What held up across every round became `../shade.py`. These files are kept as the record of what was tried; `design/LESSONS.md` (entry 9) says what went wrong and why.

## Where these came from

All of this lived on the RAM disk (`/dev/shm/mw/`) and was lost when the container restarted between 20 and 24 December. On 24 December it was rebuilt from the session log, by replaying each file write and edit the agents made, in order. Changes an agent made with shell commands (a `python` or `sed` patch, or joining files) were not replayed, so some files are not their final versions.

| Path | Look | How complete |
| --- | --- | --- |
| `look_a/shade.py` | A, cel shadow and ink | An early round: the last whole-file write, 14:49 UTC. The agent then changed it with shell patches through round 8; that final version is `../shade.py`, which is complete. |
| `look_a/dev/` | A | The agent's small test scripts: sharpness, drafts, grids, the subtitle debugging that led to `subs.protect2` (`ssdbg.py`, `subs_proposal.py`) |
| `look_b/shade.py` | B, pen hatching | An earlier round, before 15:02 UTC. The first 5 of its 10 recorded edits apply; the last 5 were made against a version changed by a shell patch and do not. Its final round is not recoverable. |
| `look_b/sheets.py`, `sheet_orig.py` | B | Its before-and-after sheet builders |
| `look_c/shade.py` | C, flat cel repaint | `_head.py` and `_tail.py` joined, with 2 of the 6 recorded edits; the rest were made after a shell change. `_head.py` and `_tail.py` are the agent's own two halves, complete as written. |
| `look_c/*.py` | C | Its probes and visualisations: crisp-edge and material maps, motion, the smear scan it used, sheets |
| `speed/speed.py` | — | A prototype: a smeared whip-pan repainted as three flat dusk tones streaked along the camera's motion, with ruled ink speed lines. It kept 2465's rocks, but on 2954 it wiped out the car park and the figure, so it was not used. |

The scripts read master v2 through `../../framefix/lib/frames.py` at its session path (`/dev/shm/mw/lib`) and write to `/dev/shm/mw/...`; change those paths to run them again. Each agent's brief and reports are in `design/shade_pass/agents/`, and the reviewers' own files are in `design/shade_pass/reviews/`.

## The other recovered pieces of the shade pass

- `../smear/`: the smear map that wrote `../smear_ranges.json`.
- `../scan/`: the first blur scan, which undercounted the smear (LESSONS, entry 8).
- `../ink/make_sheets.py`: the ink agent's review sheets.
- `../review_overview.py`: the whole-film overview sheet.
- `../../framefix/fix_catch/dev/`: the catching palm's mask and review steps.
