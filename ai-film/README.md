# AI Film

Films made with video generation models (Seedance and others): the entire workflow kept with the film, so it can be repeated and improved. The treatment, the shot list, the reference stills and character sheets, every prompt and its settings, which take was chosen and why, the edit, the sound and the finish.

Each film gets its own folder: `ai-film/<slug>/` with a `README.md`, `design/` (treatment, `DECISIONS.md`, `SHOTS.md`), `prompts/` (one file per shot, with every generation's model, settings, seed and result), `refs/` (reference stills, if they may be committed), `edit/` (the edit list), `tools/`, `audio/` and an ignored `out/` for the generated clips.

How to make one: `.claude/skills/cines-engine/references/ai-film.md`.

How MAGI-2 is used here (a still first, then one take that moves it; written for another model to pick up): `MAGI2.md`.

## Films

| Film | Folder | State | Read first |
| --- | --- | --- | --- |
| The Weight of Heaven | `the-weight-of-heaven/` | Live action on Seedance 2.5; on hold at cut 32 while other films were made | `README.md`, `LESSONS.md` |
| TWELVE | `twelve/` | Live-action short for Contra's "4K for Seedance 2.5" challenge; completed 1 December 2026, open for later changes | `STATUS.md` |
| The D-Word: Employee of Eternity | `d-word/` | 2D cel-animated comedy, 8:44; final v4 (2 December 2026) | `STATUS.md` |

What each taught, in the handbook: `.claude/skills/cines-engine/references/ai-film-weight-of-heaven.md`, `ai-film-twelve.md`, `ai-film-d-word.md`.
