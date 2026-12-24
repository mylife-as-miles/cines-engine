# The December 2026 cloud session: its scratch source

One long Claude Code session in the cloud, from late November to 24 December 2026, made or worked on these productions: the *making of cines-engine* explainer, the handbook lessons, TWELVE, SISYPHUS, RUN:TIME (*Crownfall: King of Kings*), *Princes Without Kingdoms* (Korvenia, Solforiz, Aethelgard, KWIND-15), the Crybaby and D.V.M.N. scores and *Mutant World*.

Each production's finished source, prompts and documents are in its own folder. This folder keeps the rest: the one-off scripts, checks, prompt drafts and patch scripts that lived only in the session's scratchpad. It was saved on 24 December 2026, at the author's request ("Every single thing to GitHub"), after a container restart had already wiped the RAM disk (`/dev/shm`) where the *Mutant World* shade-pass work lived. That work was rebuilt from the session log and is in `ai-film/mutant-world/` (see its `design/LESSONS.md`).

None of these scripts is needed to rebuild a finished film. Most read or write absolute paths from the session (`/tmp/claude-0/...`, `/dev/shm/...`, `/home/user/...`) that no longer exist.

## What was left out, and why

- **Renders, takes, stills and audio.** They are too large for git, and the handbook's rule is to commit source, not renders. Every deliverable was sent to the author.
- **The author's uploaded documents** (the *Crownfall: King of Kings* screenplay drafts and visual bible, the SISYPHUS bible, pasted briefs). The productions hold the versions written for them; the originals are the author's and stay private.
- **The score transcriptions** of Crybaby and D.V.M.N. (`notes.py`, note dumps from the screenshots). The arrangements and the music belong to others: see `music/crybaby/README.md` and `music/dvmn/README.md`.
- **Web pages read for research** (Higgsfield, fal and other sites' pages, articles) and a vendored npm package. They are other people's work.
- **Signed upload links** (S3 URLs with security tokens, used to send references to the generation sites).
- Logs, caches, timestamps and conversation dumps.

## Index

| Folder or file | Production | What it is |
| --- | --- | --- |
| `beats/`, `b2_prompt.txt`, `B1_before_*.md`, `TX_prompt.*` | RUN:TIME | Drafts of the two 45 s HappyWan beat prompts and the TX test, before and after the author's direction |
| `shots/`, `txt/`, `old_build/` | RUN:TIME | The six generation prompts (G1–G6, G5R) as sent, and the builder of the fourth plan |
| `R15.txt`, `R15_check.txt`, `r15_cmd.txt`, `ref_prompts.json` | RUN:TIME | The first-ship prop reference prompt and the reference prompts R01 onwards |
| `g5r_code/` | RUN:TIME | G5R: hanging ships from the R15 sheet in the sky of the take, in stages, and the assembly |
| `bodies/` | RUN:TIME | Patch scripts for the new look of 12 December: reference bodies, night versions, take logs, the approval page |
| `shipsurvey_scripts/`, `scripts/sheet.py` | RUN:TIME | Crops and contact sheets of the author's ship sheets |
| `check_take.sh`, `check_v5.sh`, `cuts_v5.txt`, `cuts_v6.txt`, `v5_words_*.txt`, `song_words.json` | RUN:TIME | Checking a take and cut v5/v6: cut lists, the song's words heard by Whisper |
| `description.txt`, `description_v2.txt` | RUN:TIME | The contest description, two drafts |
| `sheet_test.html` | RUN:TIME | A test build of the approval page |
| `patch*.py`, `coltest.py`, `pv_test/` | RUN:TIME | Patches and tests for the Blender previs (`tools/previs/previs.py`) |
| `night_grade.py`, `tools/crown_paintout.py` | RUN:TIME | A night grade for stills; the free paint-out of the castle caps on the Crown's turrets (R05) |
| `drafts/`, `envsend/`, `envsend2/`, `kw1/`, `rev/`, `run/`, `make_env.py` | Princes Without Kingdoms | The four worlds' frames and takes as drafted and sent, the environment packages and their revision after the StillsLab study |
| `princes-casting/`, `princes-worlds/`, `shot_*.js` | Princes Without Kingdoms | The cast page and the screenshot scripts for it |
| `tools/` (but `crown_paintout.py`) | TWELVE and Princes Without Kingdoms (they import TWELVE's sound library) | Voice and sound checks: Whisper (`hear.py`, `words.py`), pitch, loudness envelopes, the child-voice and room variants, Stable Audio batches, cut finding |
| `c1/`, `l2/`, `hatch/`, `c1_prompt.md` | SISYPHUS | C1 and L2 timelines, the pencil-hatching tests on C1's ink |
| `sfzones.py`, `sfpresets.py`, `ms_presets.txt`, `presets.txt` | The scores | Reading SoundFont presets and zones while choosing instruments |
| `bin/exa.py` | Research | A small web search and page reader |
