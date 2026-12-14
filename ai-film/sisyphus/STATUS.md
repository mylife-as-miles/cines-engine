# SISYPHUS: status

Started 12 December 2026 for Contra's Figma Weave challenge; entries close 13 December 2026, 11:59 pm PT (07:59 UTC on 14 December).

- **Written:** the bible, take plan, Weave workflow, sound bible and decisions; the six reference prompts (R01–R06), the five start/end stills (K01, K06, K09, K11, K13) and the thirteen video packages (V01–V13).
- **Made here:** the title card (`out/title/S14_title.mp4`, 2 s, black with off-white Cormorant Garamond); the intake, ink and effects tools (tested on a test clip).
- **12 December, later: the film moves to HappyWan, two beats of 45 s** (the author), with the author's cinematic direction leading the bible. Written: `prompts/TX_media-switch.md` (12 s test), `prompts/B1_the-climb.md` (shots 01–06), `prompts/B2_the-fall-and-return.md` (07–13). The prompt sheet for the phone: https://claude.ai/artifact/9JZXgkhTdPRXgAF8YsgDxa (`tools/prompt_sheet.py`). The 35 effect takes are made (`audio/gen/`).
- **Waiting on the author:** the five stills (R01, R02→R03, R05, R06), then the 12 s test, then the beats; the open questions in `design/DECISIONS.md` (Weave's models and costs, finishing outside Weave, the breath, end credits, start frames).
- **Next:** intake of each take as it arrives; the K06 and K09 measures; the ink pass on 06–08; the live grade; the mix; the assembly at 1920×1080, 24 fps; the submission text.

## Final state, 14 December 2026

- **Entered.** The author submitted the entry on Contra before the deadline (the challenge page showed "Entry submitted" with about 7 minutes left). The film, the description and its credits, the social post (#FigmaWeaveContest and #FigmaWeaveChallenge, tagging @figmaweave) and the public Weave workflow link are the author's to have added; this session drafted the X caption and the Contra description.
- **The cut:** v5, `media/cut/SISYPHUS_v5.mp4`. L1 (live, shot 01's clay-to-stone fix), C1 (cel into ink), L2 (live, graded toward L1), the title. 2,163 frames, 90.125 s, 1920×1080, 24 fps. Sound: the takes' own Weave audio (`tools/mix_takes.py`), unchanged since v2.
- **How C1 got there:** v3 put it on strict twos with flat fills and pure ink (`tools/c1_2d.py`); v4 added pencil hatching on the stone (`tools/c1_hatch.py`); v5, by Codex on `codex/sisyphus-v5` and merged here, draws the ink over the live eye before the cel colour spreads, weights the brush ink, re-hatches without v4's shimmer and matches the drawn rollback to the live stone (`tools/c1_v5.py` and `tools/v5_*.py`). Checked here: only C1's frames differ from v4, the sound is bit-identical, no stray frames.
- **Left as it is, by the author:** the stone's scale in L1's wides (shoulder high, not the bible's head above him).
- **Not done:** the handbook update. The way of working merges a production to `main` and writes its lessons into the skill only when the author says the film is complete.
