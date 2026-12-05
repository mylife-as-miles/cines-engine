# Research 03: cines-engine as a system

For the explainer "How we made our films with Claude, and how to build your own cines-engine", by Osita Miles.
Written 3 December 2026. Facts only, each with its source.

- **Reference state:** `origin/main` (tip `44ad09fb`, 1 Dec 2026). Read with `git show origin/main:<path>`.
- **Also read:** this branch `ccr-0244e8fe-7z8rbw` (the AI films TWELVE, THE D-WORD, The Weight of Heaven; not merged into main), and, where named, other unmerged branches.
- "(memory)" marks a fact taken from the session's saved notes about the author, not from the repo.
- "(branch)" marks something that exists only on an unmerged branch.

---

## 0. The system in ten lines

- One git repo, `cines-engine`. Six "studios" (folders), one folder per production inside them.
- One Claude Code skill, `.claude/skills/cines-engine/`, is the handbook. Claude Code loads it for any video job.
- The skill holds a router (`SKILL.md`), one reference per studio, shared references (sound, environment, research, outside libraries), three scripts and some templates.
- Every production keeps its own `README.md`, `design/DECISIONS.md`, `tools/`, `audio/` and an ignored `out/` for renders.
- Picture is built in code where possible (canvas, a JS film engine, Playwright, ffmpeg). AI Film uses video models through connectors.
- Sound is half the work: local Stable Audio, earshot to "listen", Lyria for score, TTS voices or the author's own voice, a cue-sheet mixer, loudness checks.
- Fresh subagents review cuts on fixed rubrics with pass bars. Agent teams build the POV explainers in parallel.
- One branch per production. When the author signs off, it merges into `main` and the skill is updated with what it taught.
- On main: 12 production folders, 245 commits, 5 Nov to 1 Dec 2026 (`git log origin/main`).
- Source of the structure: commit `ddc72309` "Six studios and the cines-engine studio skill" (19 Nov 2026).

---

## 1. What it is

### 1.1 The root README (`origin/main:README.md`)

- "Films, trailers and videos made with Claude, by Osita Miles."
- Every production lives in its own folder inside one of six studios, "with its own README, its design decisions, its tools and its sound".
- Working rules stated there:
  - One branch per production, named after its slug, branched from `main`. It merges when complete; then the skill is updated.
  - Folder: `<studio>/<slug>/` with `README.md`, `design/DECISIONS.md`, `tools/`, `audio/`, ignored `out/`.
  - Renders, generated audio and large outputs stay out of git (`out/`, `audio/gen/`).
  - Private game assets and client footage are never committed.
  - Each production's README credits its sounds, voices and fonts.

### 1.2 The six studios (root README table; studio READMEs)

| Studio | Folder | What it makes |
| --- | --- | --- |
| Claude Film | `claude-film/` | Short films animated entirely in code: HTML canvas, a JS film engine, frame capture, voice, score, full mix. No image or video generators make the picture. |
| Claude Game | `claude-game/` | Trailers, openings, prologues, credits, skies and in-engine films for games made with Claude (Crownfall). |
| Claude YouTube | `claude-youtube/` | Videos made for YouTube "the Claude Film way": long-form, Shorts, chapters, captions, thumbnails, post copy. |
| Motion Graphics | `motion-graphics/` | Product launches, ads, explainers: supers, captions, data cards, end cards, disclaimers designed in code and composited over footage. |
| AI Film | `ai-film/` | Films made with video generation models (Seedance and others), with the whole paperwork: treatment, shot list, reference sheets, prompts, takes, edit, sound. |
| Claude Blender | `claude-blender/` | Animation made by Claude driving Blender from Python (`bpy`), rendered headless. |

### 1.3 Every production folder on `origin/main`

| Studio | Folder | One line | Finished deliverable | Source |
| --- | --- | --- | --- | --- |
| Claude Film | `claude-film/one-too-many/` | The first film. "Negative Space" look: six friends as ink cut-paper silhouettes; the extra guest is never drawn. | 14:54 film, 12 sequences, 249 lines; one-page player `player/one_too_many.html` + `.mp3`. | its `README.md`; `references/claude-film.md` |
| Claude Film | `claude-film/autopilot/` | "Through Glass" look: a father, a phone by the kettle, the hottest day of the year. | 11:27 director's cut + 10:26 YouTube cut; player `player/autopilot.html` + `.mp3`; thumbnails. | its `README.md` |
| Claude Film | `claude-film/long-distance/` | "Grain and Gloss" look: a man, a flat furnished for two, a girlfriend who lives in his phone. No narration. | 8:37 master (`out/long_distance_1080p.mp4`, sent to the author, not in git); thumbnails a–f. Merged 27 Nov (`730a3bf6`). | its `README.md` |
| Claude Game | `claude-game/crownfall-intro/` | Crownfall opening "The Seven That Remained": a narrated chronicle that begins as a book and ends as a world. | 4:01 film; two 1280×720 game files (`tools/game_cut.sh`); the game plays it. | its `README.md`; `references/claude-game.md` §0 |
| Claude Game | `claude-game/crownfall-prologue/` | Story-mode prologue "The Name They Buried", painted tableaux. | Parked work in progress (~5:56); no README, only `LOOK.md`. | `claude-game/README.md`; `LOOK.md` |
| Claude Game | `claude-game/crownfall-arena-skies/` | Two sky panoramas for the chess arenas, painted from seeded noise. | `out/sky-eclipse.webp`, `out/sky-violet.webp` (4096×1280), copied into the game. | its `README.md` |
| Claude Game | `claude-game/crownfall-credits/` | End credits gathered from all 13 Crownfall branches, scored to the author's "Sanguis et Terra". | 3:02 MP4 (`tools/export.js`). | its `README.md` |
| Claude Game | `claude-game/crownfall-ealdholt-opening/` | House Ealdholt "My Legacy" opening, shot inside the game's own three.js village. | 30 s, 900 frames at 30 fps; 1280×720 game file installed by `tools/install_in_game.mjs`. Merged as PR #1 (`0872c456`). | its `README.md` |
| Claude YouTube | `claude-youtube/seven-days-of-no/` | "What If You Said No to Everyone for 7 Days?" POV explainer, flat-cartoon look. | 3:45 (225.5 s) 1080p; captions, chapters, titles, 3 thumbnails. Merged `e2109e9f`. | its `README.md` |
| Claude YouTube | `claude-youtube/firstborn/` | "Firstborn in an African Home", second in the series. | 6:50 (409.5 s) 1080p; 140 captions; 3 thumbnails. Merged `2bbf429d`. | its `README.md` |
| Claude YouTube | `claude-youtube/youve-changed/` | "You've Changed", third in the series. | 4:39 (278.6 s) 1080p; captions; thumbnails. Merged `f6106367`. | its `README.md` |
| Claude YouTube | `claude-youtube/i-told-one-person/` | "I Told One Person", fourth: a secret tracked like a parcel. | 3:35 (214.5 s) 1080p; captions; thumbnails. Merged `99cd4d2f`. | its `README.md` |

- `motion-graphics/`, `ai-film/` and `claude-blender/` hold only a `README.md` on main. No production of theirs is merged yet.
- The Motion Graphics method comes from the FloWell ad (84 s), which has no folder in the repo (`references/motion-graphics.md` line 3).

### 1.4 Work that exists only on unmerged branches

| Branch | Production | State |
| --- | --- | --- |
| `ccr-0244e8fe-7z8rbw` (this one) | `ai-film/twelve/` | Completed 1 Dec 2026 for Contra's "4K for Seedance 2.5" challenge; parked (`ai-film/twelve/STATUS.md`). |
| this branch | `ai-film/d-word/` (THE D-WORD) | 2D cel-animated AI film in progress; intro approved; running cuts in `out/cuts/` (`ai-film/d-word/STATUS.md`). |
| this branch | `ai-film/the-weight-of-heaven/` | ~14 min AI film; long review and sound history (`README.md`, `LESSONS.md`). |
| this branch | `ai-film/MAGI2.md` | How the studio uses the MAGI-2 video model on Higgsfield. |
| `ccr-1ecbd2a4-3qp65v` | `claude-youtube/prize-that-became-a-prison/`, `claude-youtube/noir-kit/` | A noir documentary built in Blender; Tripo skill installed (`d21336cd`). |
| `ccr-a1ca9fd6-0m96vq` | `ai-film/my-name-is-oren/`, `claude-game/crownfall-king-of-kings/` | In progress; external.md extended with more sound libraries. |
| `ccr-b7fe0462-ldjyjo` | `ai-film/the-forest-on-the-wall/` | In progress. |
| `ccr-b63ea410-arj1je` | `claude-game/ttk-bgs-combat/` | In progress (3 Dec 2026). |

### 1.5 The skill: `.claude/skills/cines-engine/`

Files on main (`git ls-tree -r origin/main .claude`):

| Path | Lines | What it is |
| --- | --- | --- |
| `SKILL.md` | 73 | Router and shared way of working. Its `description` makes Claude load it for any video job "even if 'skill' or 'cines-engine' is never said". |
| `references/claude-film.md` | 393 | How One Too Many, Autopilot, Long Distance were made: phases, engine, every tool, sound, QA, a new-film checklist. |
| `references/claude-game.md` | 467 | The five Crownfall productions: painted in code, sky textures, in-engine shoot, no-GPU capture. |
| `references/claude-youtube.md` | 188 | Formats, a YouTube cut of a film, long-form, the POV explainer method, Shorts, captions, thumbnails, packaging. |
| `references/motion-graphics.md` | 106 | Graphics pages over footage, plan JSON, legibility, upscaling text repair. |
| `references/ai-film.md` | 115 | Higgsfield tools, treatment → shot list → references → auteur prompts → takes → edit → sound → finish. |
| `references/claude-blender.md` | 108 | bpy as a module, scene scripts, camrig, CPU rendering. |
| `references/sound.md` | 127 | The shared sound pipeline (section 4 below). |
| `references/environment.md` | 36 | The container: 4 cores, ~15 GB RAM, no swap, no GPU; headless Chromium; encoding; memory rules. |
| `references/research.md` | 57 | How to look things up: web search, then Agent Reach; privacy rules. |
| `references/external.md` | 38 | Seven outside skill libraries and where each idea landed. |
| `scripts/new_production.py` | 62 | Starts `<studio>/<slug>/` with README, DECISIONS, the studio's folders, `.gitignore`. |
| `scripts/contact_sheet.py` | 53 | Contact sheet of a video (even or chosen times, or one crop at full size). |
| `scripts/canvas_render.js` | 45 | Renders a graphics page frame by frame with Playwright → PNG stills, alpha `.mov` or `.mp4`. |
| `scripts/blender/camrig/` | — | Blender camera rigs from a `shots.json`, vendored from anyshot (MIT). |
| `assets/gfx_template.html` + `assets/plan_example.json` | — | Supers, route bar, captions, product title, end card, notice card, all from one JSON plan. |
| `assets/ai-film/*.md` | — | The author's own prompt templates: environment reference, character sheet, prop reference, auteur video prompt. |
| `THIRD_PARTY.md` | 16 | Licences of the outside work adapted. |

- This branch adds `assets/ai-film/auteur-video-prompt-2d.md` (2D cel version) and an `ai-film.md` line on MAGI-2 (branch). It lacks main's later lessons in `sound.md`, `claude-youtube.md` and `claude-film.md` (it forked at `b2f384dc`, 19 Nov).
- `SKILL.md` differs between main and this branch only by two Git lines on main (guarded merges, colour-aware pixel diffs).

---

## 2. The way of working

### 2.1 The eight steps (`SKILL.md` "The way of working")

1. **Brief and decisions first.** Restate the brief (what, for whom, length, aspect, deliverables, deadline). Ask only what cannot be decided. Record every settled choice in `design/DECISIONS.md` (a two-column table, Decision | Choice, with the reason).
2. **Start the branch and the folder.** `git checkout -b <slug> origin/main`, then `python3 .claude/skills/cines-engine/scripts/new_production.py <studio> <slug> "<Title>"`.
3. **Look before building.** Style frames, keyframes, a board or test stills. Let the author choose between two or three looks before any long render.
4. **Build in code, deterministically.** Time is a parameter, random numbers are seeded, assets have paths.
5. **Look at your work.** `scripts/contact_sheet.py` on the render (and crops of the smallest text), listen to the hardest moments, `ffprobe` for frame count and duration. "Never claim a full watch you did not do."
6. **Sound is half the film.** `references/sound.md`.
7. **Deliver and document.** Send the file (under 400 MiB), update README and DECISIONS, commit source not renders.
8. **When the author says it is complete: merge to `main`, then update the skill.** "The skill always describes finished, accepted work."

### 2.2 DECISIONS in practice

- Skeleton: `# <Film>: decisions` / "Settled with the author." / `| Decision | Choice |` (`references/claude-film.md` §1).
- Example rows, `claude-youtube/seven-days-of-no/design/DECISIONS.md`: Format, Voice (the author's recording is the narration and the clock), Voice edit (a slate read into the take is cut at 108.20–113.30 s, confirmed by the author), Look, Build, Sound, Captions, End screen, Music.
- Autopilot's rows: Ending, Daniel's V.O., Radio presenter, Scene dialogue, Emily, Restraint, YouTube cut, Look, Frame, On-screen text, Subtitles, Title, Build (`references/claude-film.md` §1).

### 2.3 Look before building: real examples

- Autopilot: three looks drawn as the same three moments, one board: `claude-film/autopilot/frames/BOARD_looks.jpg`. The author chose C, "Through Glass", with three changes (`README.md`).
- One Too Many: three pitches scored by three independent judges; Negative Space won 125.5 to 113 and 107 (`design/judges.json`; board `frames/BOARD_three_looks.jpg`).
- Long Distance: five Gemini TTS voices per role auditioned as reels (`audio/audition/him_1..5.mp3`, `her_1..5.mp3`); the author picked.
- POV explainers: cast sheets and set sheets before sequences (`frames/SHEET_*.png`, `frames/SET_*.png`); cameo casting sheet before building (`src/SHEET_cameos.html` in You've Changed and I Told One Person).

### 2.4 Principles the productions taught (`SKILL.md`)

- The author's taste decides; offer real alternatives.
- Restraint carries emotion (Autopilot never shows the inside of the car at the end).
- Text is part of the picture (subtitles name their speaker; captions legible on a phone).
- Upscalers rewrite text: upscale the clean picture, then add graphics.
- Fix the cause, cut nothing silently (a YouTube cut rebuilds the soundtrack on its new clock).
- Honesty: sources, "illustrative" where it is, notices for AI visuals, no real likeness or voice without consent.
- Speed under deadline, quality otherwise.

### 2.5 Independent reviews by subagents

Rule (`SKILL.md` "Review before the author sees it"):
- One or two fresh subagents see only frames and a contact sheet: "picture alone first".
- They score a fixed rubric for the studio, name at most five fixes, most damaging first, and pass or fail against a stated bar.
- The lower score counts. Fix what they agree on. Stop when two rounds do not improve; tell the author what is still short.
- Origin: MengTo's "blind judges, lower score counts" (`references/external.md` "Where each idea landed").

Real scores:

| Production | Rubric | Scores | Source |
| --- | --- | --- | --- |
| Seven Days of No | Hook, Clarity, Staging, Acting, Motion, Look fidelity, Text legibility, Sound, Ending; bar 7.5, nothing under 6 | 7.2 fail → 7.0 fail → 7.4 fail; shipped with what was short said plainly; author signed off | `claude-youtube/seven-days-of-no/design/REVIEW_preview2.md` |
| Firstborn | same family | 7.3 fail → 7.8 pass | `claude-youtube/firstborn/design/REVIEW_preview1.md`, `REVIEW_preview3.md` |
| You've Changed | same | 7.4 fail → 7.7 | `claude-youtube/youve-changed/design/REVIEW_preview1.md`, `REVIEW_preview2.md` |
| I Told One Person | same | 7.55 → 7.7 | `claude-youtube/i-told-one-person/design/REVIEW_preview1.md`, `REVIEW_preview2.md` |
| Long Distance | director's review, fixed rubric | three rounds; picture locked as cut 4; the looks were reviewed too | `claude-film/long-distance/design/REVIEW_looks.md`, `REVIEW_cut1.md` … `REVIEW_cut3.md` |
| One Too Many | three reviewers merged | type raised 18–26 px → 48 px, per-sequence gains | `claude-film/one-too-many/design/film_review.json` |

Panels on the AI films (branch):
- The Weight of Heaven, sound audit of cut v8: five reviewers worked independently from one brief (music editor, effects supervisor, design against Villeneuve, storytelling against Cameron, re-recording mixer). Average 3.7/10. "Nobody has heard this track": every finding is a measurement, a listening model's report, or an inference (`ai-film/the-weight-of-heaven/edit/reviews/I_bell_v8_sound_review.md`).
- The same film, hall cut v22: three critics (cinematography, composition, direction), each given ~240 frames of Dune, Blade Runner 2049 and Arrival to measure against (`edit/reviews/hall_v22_critics.md`).
- The author asked for these panels: "audit this whole stuff ... Have them review it, criticize it" (same file; also memory).

### 2.6 Agent teams (multi-agent orchestration)

- POV explainers were "made by a team of agents working in parallel on owned files (characters, sets, engine, sound, packaging, thumbnails), coordinated and reviewed by the orchestrator" (`claude-youtube/seven-days-of-no/README.md` and the three later READMEs).
- One shared team note gives paths, rules and who owns what. "The orchestrator relays requests between agents, commits snapshots and runs the reviews" (`references/claude-youtube.md` §3).
- Snapshot commits from the team, e.g. `9d9d2ea9` "Seven days of no: work in progress from the team (engine and sequences, sets, character kit, music takes and effects)", `233c8497` "Firstborn: work in progress from the engine and sound agents".
- Fix rounds go to named agents: "Sent as fix round 3 to the Characters, Engine and Sound agents" (`REVIEW_preview2.md`).
- Claude Film looks: "Three agents work in parallel, one per look" (`references/claude-film.md` §1 phase 3). Shared kit files are "never edit" because parallel agents use them.
- Two productions at once: each in its own git worktree, `git worktree add -b <slug> /home/user/cines-<x> origin/main` (`references/claude-youtube.md`).
- Not found: the word "Workflow" as a named tool or script. The repo records agent teams, fresh reviewers and critic panels, not a workflow file.

### 2.7 Git rules (`SKILL.md` "Git")

- One branch per production. Push after each working session.
- "Completed means the author said so."
- Merge from a worktree on `main`, guarded: `test "$(git branch --show-current)" = main && git merge --no-ff origin/<slug>`.
- Check "unchanged" with a colour-aware pixel diff.
- Pattern on main: a merge commit, then a "Skill: what X taught" commit:
  - `730a3bf6` merge Long Distance → `89b94b8d` skill.
  - `e2109e9f` merge Seven Days → `cf8ede1a` skill.
  - `2bbf429d` merge Firstborn → `ff28a26c` skill.
  - `f6106367` + `99cd4d2f` merges → `44ad09fb` skill.

---

## 3. Other skills, outside libraries, and connectors

### 3.1 Skills in `.claude/skills/`

- On main and on this branch: only `cines-engine`.
- `tripo-studio-mcp` exists only on branch `ccr-1ecbd2a4-3qp65v` (commit `d21336cd`, 26 Nov 2026).
  - Installed with Tripo's own installer: `npx skills add Tripo-Developer/Tripo-Studio-MCP --skill tripo-studio-mcp -a claude-code --copy`, pinned in `skills-lock.json` (commit `28c4c37`).
  - Instructions only, for the Tripo Studio MCP connector (text or image to 3D, rigging, export). Tripo generation spends credits; nothing generated without the author's go (commit message).
  - Used for props: `claude-youtube/noir-kit/props.py` loads "Tripo GLBs" into Blender scenes (branch).

### 3.2 Outside skill libraries (`references/external.md`, read Nov 2026, all MIT except notes)

| Repo | What it is | Used for |
| --- | --- | --- |
| `Leonxlnx/earshot` | "Ears for coding agents": describe, match, rank, find, timeline, critique, measure; 252-sound coded SFX bank; CLI, Python API, MCP server; ships its own skill | Sound in every studio |
| `Leonxlnx/cinetic` | One skill for 15–90 s motion films; timing grid on music bars, 2D camera and easing, Shorts re-layout | Motion Graphics, Claude Film craft, Shorts |
| `apekshik/anyshot` | AI cinematographer for Blender: `camrig`, previews, grading | Vendored as `scripts/blender/camrig/` |
| `apekshik/anyscene` | Photoreal Blender sets from a brief; validators; an independent critic; making-of reels | Claude Blender, making-of structure |
| `scottstts/Threejs-Awesome-Graphics-Agent-Skills` | 24 three.js skills (camera, bloom, grading, skies, water) | Claude Game (GPL examples never copied) |
| `MengTo/Skills` | 184 designer skills; frame from one clock, cues timed to spoken words, Playwright + ffmpeg, blind judges | Explainers, making-of films, reviews |
| `Panniantong/agent-reach` | Read-only CLI for YouTube, Reddit, GitHub, X and clean page reading | Research (`references/research.md`) |

- "Adopt the mechanism, not the taste": cinetic's bans (no serif, no orange…) are someone else's house taste (`external.md`).
- More libraries were added on unmerged branch `ccr-a1ca9fd6-0m96vq` (sound and score: snowfrost/skill-movie, badgids/Story-Film-Skills, SJY051/music-composition, calesthio/generative-media-skills, FME-24, MTG/freesound; and repos read for *My Name Is Oren*) (branch).
- Clones present in this container under `/home/user/`: `MengTo/Skills`, `apekshik/anyshot`, `Gianluca-Improta/cinekive`, `badgids/Story-Film-Skills`, `jtydhr88/screenwriting-skills`, `snowfrost/skill-movie`, `taohuahuangxiaoxie/video_skills`, `wuwangzhang1216/DirectorSKILL` (dated 26 Nov). The sound tools (earshot, audio.cpp, Soundbox, opus-sound-layer) are not cloned in this container now.

### 3.3 Connectors, services and "plugins" the productions used

| Service | Kind | What it did | Where it is recorded |
| --- | --- | --- | --- |
| **Higgsfield** | MCP connector (`mcp__Higgsfield__*`) | Image, video and audio generation: `models_explore`, `generate_image`, `generate_video`, `estimate_video_cost`, `jobs_wait`, `media_upload`, `upscale_video`, `reframe`, `sync_so`, `separate_stems`. Models: Seedance 2.0/2.5, Kling, Cinema Studio, MAGI-2, Seedream. | `references/ai-film.md` §1; `SKILL.md` "Keys"; `ai-film/MAGI2.md` (branch); TWELVE and D-Word `STATUS.md` credit ledgers (branch) |
| **FrameThrower** | MCP connector (cinematography reference library; film, animation and commercials) | Movement, acting and staging references for THE D-WORD's beats from its animation library. "These are references ... not inputs for generation." | `ai-film/d-word/design/REFERENCES_FRAMETHROWER.md`, `design/DECISIONS.md` lines 15–17, `design/TREATMENT.md` line 308 (branch). The author: "i have flame throwers connected". |
| **Google Drive** | MCP connector | Reference images uploaded to the author's Drive folder for TWELVE (35 images) and D-Word (19 sheets). Uploads over ~3.1 MB a file were refused; copies at JPEG q90–92 went through. | `ai-film/twelve/design/DECISIONS.md` line 25; `ai-film/d-word/STATUS.md` (branch); memory |
| **ElevenLabs** | API key in the environment or a proxy-injected network secret (not an MCP in the repo's tools) | `eleven_v4` TTS. George (`JBFqnCBsd6RMkjVDRZzb`): Crownfall narrator. Brian (`nPczCjzI2devNBz1zQrb`): FloWell. ElevenLabs Music tried for TWELVE's child song, set aside. | `references/sound.md` §6; `claude-game/crownfall-intro/tools/narrate_elevenlabs.py`; `ai-film/twelve/design/DECISIONS.md` lines 19, 23 (branch) |
| **Gemini** | API key or proxy-injected secret on `generativelanguage.googleapis.com` | (1) TTS `gemini-3.8-flash-tts` (Autopilot, Long Distance, OTM's dispatcher). (2) Lyria 3.5 score (~USD 0.08 a cue). (3) "Listening witness" checks on AI-film mixes. | `references/sound.md` §6–7; `claude-film/autopilot/tools/vo_tts.py`, `tools/lyria.py`; `ai-film/the-weight-of-heaven/audio/I_bell_v5_cues.md` "The listening witness (Gemini, fallible)" (branch) |
| **fal** | API (fal.ai) | Seedream / Nano Banana stills and Seedance takes for The Weight of Heaven when Higgsfield was not connected; later the fal balance ran out and takes moved to Higgsfield. | `ai-film/the-weight-of-heaven/README.md` (`tools/fal_seedream.py`), `design/DECISIONS.md` line 131 (branch); memory (29 Nov) |
| **Tripo Studio** | MCP connector + skill | 3D props as GLB | branch `ccr-1ecbd2a4-3qp65v` |
| **Agent Reach** | local CLI | Research beyond built-in web search; YouTube subtitles blocked from cloud addresses | `references/research.md` |

- "The references plugin": **not found** in any file, commit or branch. FrameThrower is called "the FrameThrower connector" in the docs, and the author wrote "flame throwers". Confirm the phrase with the author before using it on screen.
- Gemini checks cost money on the author's key, which has a monthly cap; it answered HTTP 429 once on 28 Nov 2026. Local Whisper is the free word check (`ai-film/the-weight-of-heaven/LESSONS.md` lessons 181–182, branch; memory).

---

## 4. The sound stack, with commands and one real example each

Principle (`references/sound.md` intro): "Claude cannot hear; earshot and measurements are how it listens, and the author's ears decide." Every sound is named on the film's clock, made or found, checked by ear-model and by ear, placed from data, mastered to the deliverable's loudness.

### 4.1 Install (a fresh container has none of it) (`sound.md` §1)

```sh
# earshot (MIT): ears on CPU (CLAP + AudioSet tagger)
git clone https://github.com/Leonxlnx/earshot ~/leonxlnx/earshot && cd ~/leonxlnx/earshot \
  && python3 -m venv .venv && .venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu \
  && .venv/bin/pip install -e ".[mcp]" && .venv/bin/earshot doctor --load
# audio.cpp: Stable Audio on CPU
git clone https://github.com/0xShug0/audio.cpp ~/0xshug0/audio.cpp && cd ~/0xshug0/audio.cpp \
  && scripts/build_linux.sh --backend cpu --target audiocpp_cli
# Soundbox: model manager + CLI over audio.cpp (install weights before running)
git clone https://github.com/HamSanders/soundbox ~/hamsanders/soundbox   # npm install, build per its README
node server/dist/cli.js model install audiocpp-stable-audio-3-sfx       # ~1.6 GB GGUF; and ...-small-music
# opus-sound-layer: 1,139-sound CC0 library, cue-sheet mixer, QA
git clone https://github.com/Bodila51/opus-sound-layer ~/bodila51/opus-sound-layer && uv run scripts/sfx.py kit
```

- Env vars the tools read: `EARSHOT`, `EARSHOT_THREADS`, `AUDIOCPP_CLI`, `SOUNDBOX_CLI`, `SOUNDBOX_AUDIOCPP_BIN`, `SOUNDBOX_DATA_DIR`, `SOUND_LAYER_MIX`, `UV_NATIVE_TLS=1` behind the proxy.

### 4.2 Plan sounds on the clock (`sound.md` §2)

- Code films: each sequence names its sounds: `S.bed(name, t0, t1)`, `S.cue(name, t)`, `S.silence(t0, t1)`, `S.duck(t0, t1, level)`.
- `node tools/cuesheet.js out/cuesheet.json` dumps every one on the global clock. `audio/sound_map.json` maps names to files, levels and alignment (`peak`, `start`, `end`); `null` is silent on purpose. "Nothing is placed by hand."
- Example: Autopilot's cue sheet had 72 beds, 199 cues, 4 ducks (`references/claude-film.md` §4).
- "The author wants few, quiet effects": the Crownfall intro's 33 effects were "too many and too loud"; later films sit −11 to −24 dB under the voice.

### 4.3 earshot: how Claude "listens" (`sound.md` §4)

| Command | What it does | Real example |
| --- | --- | --- |
| `earshot match FILE "a car door closing" --alts …` | Verdict strong / plausible / weak / no match; z against 322 descriptions | Autopilot `car_door_close.wav` → "strong (z +4.1; would rank #1 among 322)"; `cable_click.wav` "a small plastic click" → "no match (z −0.5)", so a CC0 latch from One Too Many replaced it (`claude-film/autopilot/audio/gen/check.json`, `gen/picks.json`) |
| `earshot rank "<description>" a.wav b.wav c.wav --json` | Picks the best of several takes | Autopilot refrain "My phone was on the counter." re-voiced 3× per line; L049 ranked against "a frightened man speaking fast and out of breath, gasping": V10c 6.7 beat the old take 3.4 (`claude-film/autopilot/audio/vo/refrain_v2.json`) |
| `earshot find FILE "<distinct element>"` | Finds the best window in a long take | One Too Many cue M03: "a mellow electric piano jazz trio …" found at 4.23 s, z 6.45 (`claude-film/one-too-many/audio/score/windows.json`, `tools/score_window.py`) |
| `earshot describe FILE` | What it sounds like, in words | Autopilot score: breakfast and mirror cues read "sad" (75 % / 72 %), so they were regenerated bright (`references/claude-film.md` §4; `audio/score/check.json`) |
| `earshot timeline FILE --video V` / `sheet` | Listening transcript of a whole mix, synced to cuts | Weight of Heaven I_bell v5: "−18.9 LUFS … one gap, 24.50 s … the landing lands 23 ms after its cut"; it tagged a lift as "spacebar press / camera shutter click" (`ai-film/the-weight-of-heaven/audio/I_bell_v5_cues.md` line 192, branch) |
| `earshot critique FILE --video V` | Scorecard against professional launch films | Listed in `sound.md` for motion graphics; no recorded run found in production files |
| `earshot measure FILE` | LUFS, true peak, LRA, tempo/key, no models | Weight of Heaven: "true peak −2.1 dBTP, −18.9 LUFS, LRA 12.3 LU" (same file, line 190, branch) |

- Batches: each CLI call loads models (20–40 s), so tools use the Python API in one process: `tools/ears.py JOBS.json OUT.json` with ops `match`, `rank`, `describe`, `find`, `realness` (`claude-youtube/seven-days-of-no/tools/ears.py`).
- Pass rule in the game tools: beats every alternative in the forced choice and z ≥ 3, or ≥ 60 % of the choice and twice the best alternative (`claude-game/crownfall-ealdholt-opening/audio/sfx_sa/check.json`).
- Limits: rates TTS voices "robotic"; misses pianissimo score under loud beds → `audio/LISTEN.md` for a human.
- Another use: proving no singing in score takes. "earshot finds no singing in any take" (`claude-youtube/youve-changed/audio/README.md`).

### 4.4 Stable Audio 3.0 Small on CPU (`sound.md` §3)

Commands:
```sh
audiocpp_cli --task gen --family stable_audio --backend cpu --threads 2 \
  --duration-seconds D --seed S --num-inference-steps 8 --guidance-scale 1.0   # with stable-audio-3-small-sfx-q8_0.gguf
node $SOUNDBOX_CLI run audiocpp-stable-audio-3-sfx "<prompt>" --duration <s> --seed <n> --out take.wav
# music: model audiocpp-stable-audio-3-small-music
```

- Speed: 14–23 s a sound via audio.cpp (Autopilot `gen.log`); ~1 min via Soundbox (OTM `tension.py`); 62.2 s for one 6 s bed (Ealdholt `sfx_sa/plan.json`).
- Prompts: concrete texture, source and space. One seed per sound; retakes move the seed by +1000.
- The text encoder ignores negation: "no music" can bring music in. Describe what you want instead.
- Cannot do tiny foley well (clicks, taps, latches, fabric, creaks): use CC0 recordings or earshot's coded bank.
- Finishing a take: 48 kHz (soxr); trim onset (first 1 ms frame within 40 dB of peak, cut 3 ms early, 2 ms de-click); peak −1 dBFS; 0.15 s raised-cosine fade-out; 24-bit WAV; reject takes under −70 dBFS.
- Records: raw takes ignored; chosen ones committed as FLAC with `plan.json` (model, licence, prompt, seed, trim, gain) and `check.json`.
- Licence: Stability AI Community License (free under USD 1M revenue).

Real examples:
- Effect, Autopilot `audio/gen_plan.json`: `car_door_close`: "a family car door closing with a solid thunk, outdoors on a quiet driveway, close perspective, no music", 3 s, seed 7 → earshot "strong, z +4.1".
- Effect, House Ealdholt `audio/sfx_plan.json`: `L03_launch`: "a fast airy whoosh, a sudden rush of air passing close, short, no impact", 2 s, seed 513, peak at 4.62 s, −13 dB, check "a whoosh", not "an explosion / an engine / a scream".
- Music, House Ealdholt: "an epic medieval fantasy film cue: a quiet dark drone and a lone low horn, then a sudden drum hit and fast driving war drums …", 32 s, seeds 601–604. Seed 602 chosen: the only one with the film's shape (quiet under the watch, hit at 4.5 s, build from 8 s, full under the title strike at 26.75 s) (`audio/music/pick.json`).
- Seven Days: a door retake moved seed 7 → 1007 (`audio/gen_plan.json` `door_a`/`door_b`).
- Author preference for AI films: effects made locally with Stable Audio rather than the video model's own audio (memory, 26 Nov 2026).

### 4.5 opus-sound-layer: CC0 library, cue-sheet mixer, QA (`sound.md` §8–9)

```sh
uv run ~/bodila51/opus-sound-layer/scripts/sfx.py kit                 # build the 1,139-sound CC0 library
uv run ~/bodila51/opus-sound-layer/scripts/mix.py audio/cues.json --out out/audio
uv run ~/bodila51/opus-sound-layer/scripts/qa.py out/<film>.mp4 --audio out/audio
```

- `mix.py` places each effect by peak or start, levels it in its own band against the bed, adds one shared room, ducks the bed under the voice (9 dB in the films), masters (−18 LUFS, −2 dBTP limiter in Claude Film).
- `qa.py` checks offset, loudness, true peak, voice over bed, silences, sync per frame, audibility of every hero sound, music dips.
- Real example, Autopilot: loudness −18.20 LUFS against −18, true peak −2.16 dBTP, bed 13.6 LU under the voice (`claude-film/autopilot/audio/README.md`).
- Real example, One Too Many: offset 0 samples, −18.17 LUFS, −1.86 dBTP; one fail shown: a dispatcher landing "stands out by 0.2 dB" (`claude-film/one-too-many/audio/reports/qa-report.json`; picture `qa.png`).
- Lesson: the mixer's "just audible" levelling buried story beats (the scream, the kitchen crash), so those were played at a designed level.

### 4.6 Lyria for score (`sound.md` §7)

- Call: POST `v1beta/interactions` with `{"model": "lyria-3.5", "input": prompt}`; MP3 base64 in the `model_output` step; ~USD 0.08 a cue; SynthID watermark. Tool: `tools/lyria.py`.
- Prompt shape: "instrumental film-score cue, about N seconds … No drums, no vocals, no choir. In tune at A = 440."
- Quirks: returns 60–90 s whatever you ask; ignores timestamps (window with earshot `find`); drifts 0 to +36 cents (retune); some prompts blocked (reword, do not retry); comes back in any key.
- Key matching: pick the key needing the smallest shifts; rubberband keeps tempo. Series key: E-flat across the POV videos, so pitched effects stay in tune.
- Tuning maths fix: `librosa.estimate_tuning(..., bins_per_octave=36)` × 1200/36, not × 100.
- Real example, Seven Days `audio/score_plan.json`, take T2 (main bed): "Instrumental background music for a light, friendly animated explainer video, about 90 seconds. Warm, cozy and playful. A softly plucked ukulele and a fingerpicked nylon-string guitar … C major, moderate tempo around 100 BPM … No vocals, no singing, no humming, no choir … In tune at A = 440." Result: T2 chosen (C major, +0.3 cents, LRA 5 LU); T1 rejected (came back in E). T3 moved down 2 semitones for the "hush" bed. Budget: at most 8 requests.
- Lyria also sings (branch): it sings anything inside lyric lines, so "(group shout)" came out sung on THE D-WORD (`sound.md` on this branch, §7).

### 4.7 Voices

| Voice route | How | Real example |
| --- | --- | --- |
| **The author's own voice** | The recording is the narration and the clock; used whole | All four POV explainers (`seven-days-of-no/design/DECISIONS.md` "Voice"; `firstborn/tools/vo_edit.py` "the take is used whole (401.5 s)") |
| **Kokoro** (local, Apache-2.0, free) | `kokoro-onnx`; `narrate_kokoro.py <kokoro-v1.0.onnx> <voices-v1.0.bin> [--voice bm_lewis]` | Crownfall intro working voice `bm_lewis` to time the cut before the final read (`claude-game/crownfall-intro/narration/working/lines.json`). `am_michael` became the **final narrator** of *The Prize That Became a Prison*: chosen by the author over six Gemini voices, "I prefer the current voice with Kokoro" (branch `ccr-1ecbd2a4-3qp65v`, `design/DECISIONS.md` line 34; commits `521de8d7`, `706e2e0d`, 28 Nov 2026) |
| **Gemini TTS** `gemini-3.8-flash-tts` | Line as text, direction in a `speech_metadata` annotation so it is never spoken; 24 kHz mono; `tools/vo_tts.py LINES.json OUT --voice <id>` | Autopilot's Daniel `en-gb-training-10`, radio `en-gb-podcaster-3`; Long Distance `en-us-varo` / `en-us-tova` (both READMEs) |
| **ElevenLabs** `eleven_v4` | `POST /v1/text-to-speech/<voice_id>`, `mp3_44100_192`; `previous_text`/`next_text` so lines flow; the proxy adds the key | Crownfall intro narration by George, chosen by the creator for the game (`claude-game/crownfall-intro/README.md`, commit `e0b131f`) |

- Rule: voice early; take lengths set the timing. Three takes of any line that carries the film, ranked with earshot, chosen by ear.
- A child's voice that would sound wrong stays as type on screen (Autopilot's Emily).
- Treatments: radio (HP 320 Hz, LP 3.4 kHz, 1.6 kHz peak), phone line (300 Hz–3.4 kHz), cold reverb (RT 2.4 s).

### 4.8 Demucs (stem separation)

- Command: `uv run --with demucs …`; `htdemucs --two-stems vocals` (`sound.md` §1, §6).
- Real example 1, I Told One Person: Demucs found voice-like passages hidden in two Lyria takes (T2 at 26–42 s and 82–94 s): the vocal stem sat 2–14 dB under the accompaniment there against 25–39 dB elsewhere; no window touches them (`claude-youtube/i-told-one-person/audio/README.md`).
- Real example 2, THE D-WORD (branch): `htdemucs_ft` split all fourteen takes into voice and background, so old lines could be re-spoken without losing the room; leak 19–48 dB under (median 37); ~66 s a take on CPU (`ai-film/d-word/audio/voices/SEPARATION.md`, `tools/separate_dialogue.py`).

### 4.9 Whisper word timings

- Whisper small.en via `transformers`, in 25–28 s windows with overlap; duplicate words at window seams dropped (`claude-youtube/i-told-one-person/tools/whisper_words.py`; `firstborn/tools/vo_edit.py`).
- Output: `audio/vo/words.json` = `[{w, t0, t1}]`, the clock the whole video is anchored to.
- Seam rule: drop a repeated word only when it starts inside the previous one; a looser rule cost Firstborn two real "You"s.
- Uncertain words: when three Whisper models agree on nonsense, check phonemes, caption the best reading, record it in DECISIONS, ask the author to listen (`references/claude-youtube.md`).
- Also the free word check on AI-film takes: `tools/hear.py` (branch, `LESSONS.md` lesson 182).

### 4.10 Loudness targets (`sound.md` §8)

- YouTube/web: −14 LUFS, −1 to −1.5 dBTP; set the limiter to −2.0 dBTP because AAC adds ~0.3 dB.
- Game films: −16 LUFS. Claude Film masters: −18 LUFS, −2 dBTP, then a −3 dBFS sample-peak hold before AAC.
- Mux: `-c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart`.
- Never run a long mix, a render and an earshot/Stable Audio batch together (15 GB RAM, no swap; Autopilot ran out of memory).

---

## 5. The Claude Film engine and the POV explainer kits

### 5.1 The engine (`references/claude-film.md` §2; `claude-film/autopilot/film/`)

- `FILM.renderAt(t)` draws any instant. Never `Math.random` or `Date`; seeded `OTM.rng(seed)`. The exporter renders frame i at `t = i/24 + 1e-4`.
- Timeline: `FILM.seq({id, title, dur, setup(), lines, sound(S), shots:[{at, name, draw(c, st, lt)}]})`; sequences back to back.
- Draw context `c`: 1920×1080 world `c.g`, quarter-res emissive buffer for halation, `c.camera({x,y,zoom,rot})`, `c.cache(...)` for static layers (memory budget 72 frames).
- Characters animate on twos (`FILM.twos`); camera, light and type on ones.
- Kits: `kit/otm.js`, `kit/figures.js` (shared, "never edit"), a look kit (`kit/look_c.js`), `film/rig.js` (Autopilot's is 213 KB), `film/sets/*.js` with views and anchors.
- Harness: `film/index.html` (dev player), `film/headless.html?only=Q05` (for tools).

### 5.2 How a frame becomes a film

- Capture: Playwright Chromium, each frame `page.evaluate(t => { FILM.renderAt(t); return canvas.toDataURL('image/jpeg', 0.93) })`, piped as `image2pipe` into ffmpeg (`libx264`, CRF 18, yuv420p).
- Workers: one browser + one encoder per worker on contiguous frame ranges; segments joined with `ffmpeg -f concat -c copy`.
- Command: `node tools/export.js out/<film>_picture.mp4 --workers 3 --no-audio` (also `--from --to --only Q03 --scale 0.5 --crf --maxrate --no-join`).
- Then the mix (`uv run tools/build_mix.py --mix --mux`) is muxed over the picture.
- Looking: `tools/strip.js Q05 1` (contact sheet + ms per frame), `tools/frame.js`, `tools/set.js`, `tools/board.js`.
- Player: `tools/bundle.py` inlines everything into one page that plays the final MP3 as the clock (~2.5 MB page, MP3 under 16 MB).

### 5.3 Render times (measured, from the files)

| Production | Frames / length | Time | Source |
| --- | --- | --- | --- |
| Autopilot | 16,488 frames (11:27) | ~27 min on 3 workers; ~3.4 fps per worker | `references/claude-film.md` §2 |
| Long Distance | 8:37, paper grain | ~40 min on four cores | `claude-film/long-distance/README.md` |
| Seven Days of No | 225.5 s | ~2.5–3 min on 3 workers (31 MB at CRF 20) | `film/FILM.md`; `README.md` |
| Firstborn | 409.5 s | ~10 min on 4 workers | `README.md` |
| You've Changed / I Told One Person | 278.6 s / 214.5 s | ~7–8 min on 4 workers | `references/claude-youtube.md` |
| A full mix (Seven Days) | — | ~40 s | `seven-days-of-no/audio/README.md` |

- Frame budget: under 60 ms (OTM) or 80 ms (Autopilot) a frame on a machine with no GPU.
- Grain is expensive to encode: Long Distance's first CRF 18 encode passed 40 Mbps (~2.8 GB); `--crf 20 --maxrate 5.5M` gave 360 MB.

### 5.4 POV explainers: the *Seven Days of No* method (`references/claude-youtube.md` §3; `claude-youtube/*/film/FILM.md`)

- **The narration is the clock.** The author's take, used whole. Whisper gives word times (`audio/vo/words.json`); `tools/film.js sync` writes `film/words.js`.
- **Every time is a word.** `FILM.W('Monday')`, `W('no', 3)`, `W('no', {after: t})`, `Wend(...)` for the end of a word, `FILM.span(first, last)` for a spoken line. A re-timed take re-times the video.
- A sequence, from `seven-days-of-no/film/FILM.md`:
  ```js
  const { W, Wend } = FILM.from(FILM.W('Monday'));
  FILM.seq({ id: 'Q02', title: 'Monday: the boss', from: W('Monday'),
    sound(S) { S.cue('footsteps', W('walks'), { n: 4 }); },
    shots: [{ at: W('your boss'), draw(c) { c.set('office', {}); c.fig('boss', { x: 1300, y: 962, pose: 'hold_clipboard' }); } }] });
  ```
- **Kits before sequences.**
  - `kit/pov.js` (`POV.figure(g, who, opts)`): a posable rig; parts drawn from joint angles or IK; ~12 expressions, ~20 poses, props; age and outfit dot-ids (`hero.kid`). 295 KB by I Told One Person.
  - `kit/sets.js`: `SETS.office(g, opts)` returns `{floorY, anchors, tint, ...}`; `<set>Front` draws what stands in front of figures. 651 KB by I Told One Person.
  - Later videos copy the kits and add to them; old sheets must still render pixel-identical.
- **Eyelines are the acting**: `turn`, `look`, `lookAt` relative to facing; the first review found who-looks-at-whom unreadable.
- **Phone text**: letters at least 44 px tall at 1080p (~64 px font for titles); check frames scaled to 480 px wide.
- **Something changes every 4–8 s**; no frame holds still (breath, seeded blinks, slow push).
- **Sound**: Lyria beds in one key; story effects 12–15 dB under the voice; pops 20 dB+ under (57 became 25); effects panned to their x on screen; a burst lands at the end of its word; check the mix is stereo.
- **End screen**: 8 s after the last word.
- **Export**: picture `--no-audio` at CRF 18 capped at 12 Mbps, then mux. Masters: 75 MB (3:45), 242 MB (6:50), 137 MB (4:39), 108 MB (3:35).
- **Packaging**: `publish/` holds `.srt`/`.vtt` captions (`tools/make_captions.py`), `chapters.txt`, `titles.md` (8 options), `description.md`, `pinned_comment.md`; three thumbnails for YouTube Test & Compare.

### 5.5 The Kokoro `am_michael` narrator decision: what the repo says

- It is **not** a POV-explainer decision on main. The POV explainers use the author's own recorded voice.
- It is the narrator of *The Prize That Became a Prison*, a noir documentary on branch `ccr-1ecbd2a4-3qp65v`:
  - First a scratch voice: three Kokoro auditions on the cold open, `am_michael` chosen as timing guide (`audio/vo/scratch/audition/audition.json`; `audio/VOICE_PLAN.md`: "a timing guide, not a proposal for the final voice").
  - Then final, 28 Nov 2026: the author heard it against six Gemini voices and chose it: "I prefer the current voice with Kokoro"; "Kokoro-82M is Apache-2.0, runs locally and costs nothing. It is a stock synthetic voice, not a likeness of anyone" (`design/DECISIONS.md` line 34).
  - The ElevenLabs/Gemini voice plan was costed (~15,200 ElevenLabs credits) but nothing paid was generated (`audio/VOICE_PLAN.md`).

---

## 6. How to build your own cines-engine: a recipe

Distilled from the repo. Each step names the files to copy or study.

1. **Make one repo, organised by kind of video.**
   - Folders per studio, one folder per production inside.
   - Look at: `README.md` (root), `claude-film/README.md`, `ai-film/README.md`.
2. **Write a skill that routes every video job.**
   - `.claude/skills/<name>/SKILL.md` with a `description` broad enough to load on any video request.
   - A table: "the job → the studio folder → the reference to read".
   - Look at: `.claude/skills/cines-engine/SKILL.md`.
3. **Write one reference per studio, from finished work only.**
   - Phases, tools with exact commands, numbers that worked, lessons.
   - Shared references: sound, the machine, research, outside libraries.
   - Look at: `references/claude-film.md` §7 (new-film checklist), `references/claude-youtube.md` §3, `references/environment.md`, `references/research.md`, `references/external.md`.
4. **Ship small scripts with the skill.**
   - A folder starter, a contact sheet, a page renderer.
   - Look at: `scripts/new_production.py`, `scripts/contact_sheet.py`, `scripts/canvas_render.js`, `assets/gfx_template.html`.
5. **Write down the way of working.**
   - Brief → DECISIONS → branch → look before building → build deterministically → look at your work → sound → deliver and document → merge → update the skill.
   - Look at: `SKILL.md` "The way of working" and "Git".
6. **Build picture in code where you can.**
   - Frame = f(t), seeded randomness, Playwright capture to ffmpeg, workers.
   - Look at: `claude-film/autopilot/film/engine.js`, `film/FILM.md`, `tools/export.js`; for explainers `claude-youtube/seven-days-of-no/film/FILM.md`, `kit/pov.js`, `kit/sets.js`.
7. **Install the sound tools and give Claude "ears".**
   - earshot, audio.cpp + Soundbox (Stable Audio 3.0 Small), opus-sound-layer, Demucs, Whisper.
   - Look at: `references/sound.md` §1 (install lines), `claude-film/autopilot/tools/sfx_gen.py`, `sfx_variants.py`, `build_mix.py`; `claude-youtube/seven-days-of-no/tools/ears.py`, `vo_edit.py`.
8. **Connect generation services, and keep keys out of the repo.**
   - Higgsfield (MCP), Gemini (TTS, Lyria), ElevenLabs, FrameThrower for references, Google Drive for sharing.
   - Keys as environment variables or proxy-injected network secrets; scripts never print them.
   - Quote cost first; nothing paid without the author's go.
   - Look at: `SKILL.md` "Keys, privacy and private assets", `references/ai-film.md` §1, `ai-film/MAGI2.md` §2 (branch).
9. **Keep DECISIONS for every production.**
   - Two columns, the reason, reversals, the file that implements it.
   - Look at: `claude-youtube/seven-days-of-no/design/DECISIONS.md`, `claude-film/autopilot/design/DECISIONS.md`.
10. **Review with fresh subagents.**
    - Picture alone first, fixed rubric, pass bar, at most five fixes, lower score counts, stop after two flat rounds.
    - Look at: `SKILL.md` "Review before the author sees it", `claude-youtube/seven-days-of-no/design/REVIEW_preview2.md`, `ai-film/the-weight-of-heaven/edit/reviews/` (branch).
11. **Split big jobs across an agent team.**
    - Each agent owns files (characters, sets, engine, sound, packaging, thumbnails); one team note; an orchestrator relays and commits snapshots; worktrees for two productions at once.
    - Look at: `references/claude-youtube.md` §3 "A team of agents", "Building two at once".
12. **Deliver, document, merge, then teach the skill.**
    - README (watch, how built, layout, credits), `audio/CREDITS.md`, `audio/LISTEN.md`.
    - Merge on main, then a "Skill: what X taught" commit.
    - Look at: commits `cf8ede1a`, `ff28a26c`, `44ad09fb` (`git show <hash> --stat`).

Machine limits to respect (`references/environment.md`): no GPU; 4 cores; ~15 GB RAM; one heavy job at a time; long jobs in the background; files to the author under 400 MiB.

---

## 7. Visual material (showable)

Committed on main; extract with `git show origin/main:<path> > file` (most are not in this branch's working tree):

- **Look boards:** `claude-film/autopilot/frames/BOARD_looks.jpg`; `claude-film/long-distance/frames/BOARD_looks.jpg`; `claude-film/one-too-many/frames/BOARD_three_looks.jpg`; losing looks `claude-film/one-too-many/alt-looks/*.jpg`.
- **Style doctrine sheet:** `claude-film/one-too-many/frames/SHEET_negative_space.jpg`, `frames/S01_cast.jpg`.
- **POV kit sheets:** `claude-youtube/seven-days-of-no/frames/SHEET_cast.png`, `SHEET_poses2.png`, `SHEET_fix3.png`; style frames `SF1_office.png`, `SF2_living.png`, `SF3_street.png`; sets `frames/SET_*.png` (13).
- **Series growth:** `claude-youtube/firstborn/frames/SHEET_family.png`, `SHEET_family_adds.png`, `SHEET_review1.png`; `claude-youtube/i-told-one-person/frames/SHEET_cameos.jpg`, `SHEET_heroine.jpg`, `SHEET_told.png`, `SHEET_youve_changed.png`.
- **Thumbnails:** `claude-youtube/*/thumbs/thumb_a|b|c.jpg` and `thumbs/SHEET_thumbs.jpg`; `claude-film/autopilot/frames/THUMB_youtube_*.jpg`; `claude-film/long-distance/frames/THUMB_youtube_a..f.jpg`.
- **Sound QA picture:** `claude-film/one-too-many/audio/reports/qa.png`.
- **Whole films playable in a browser:** `claude-film/autopilot/player/autopilot.html` + `.mp3`; `claude-film/one-too-many/player/one_too_many.html` + `.mp3` (in this branch's working tree too).
- **Hear the casting:** `claude-film/long-distance/audio/audition/him_1..5.mp3`, `her_1..5.mp3`.
- **Score takes:** `claude-film/autopilot/audio/score/M*.mp3`; `claude-youtube/*/audio/score/T*.mp3`.
- **Author's style references** (theirs; ask before showing): `claude-youtube/seven-days-of-no/design/refs/*.jpg`.

Local files in this container (not in git):
- `claude-game/crownfall-arena-skies/out/sky-eclipse-preview.jpg`, `sky-violet-preview.jpg` (and the 4096×1280 `.webp`).
- THE D-WORD cuts: `ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4`, `D-WORD_voices_before_after.mp4`, `D-WORD_preview_takes1-12_music.mp4` (branch).
- TWELVE takes: `ai-film/twelve/out/takes/drafts/TAKE*_final.mp4`, `TAKE1_IV_before_after.mp4`, `TAKE2_photo_before_after.mp4` (branch).
- The Weight of Heaven review cuts, boards and stems: `ai-film/the-weight-of-heaven/out/review/` (4.9 GB; branch).
- Renders of the main productions (Autopilot, Long Distance, the POV explainers) are not in this container: they were sent to the author and are git-ignored.
- Diagrams: none in the repo (no `.svg`). A pipeline diagram would have to be drawn.

---

## 8. Not found, or to confirm

- **"The references plugin"**: no file, commit or branch uses this phrase. The docs say "the FrameThrower connector". Confirm with the author.
- **A named "Workflow" tool or script** for orchestration: not in the repo. What is recorded: agent teams with owned files and an orchestrator; fresh-reviewer rounds; reviewer panels.
- **Kokoro `am_michael` for the POV kits**: not found. It is the final narrator of *The Prize That Became a Prison* (unmerged branch), not of the POV explainers, which use the author's voice.
- **`earshot critique`**: documented in `sound.md`, but no recorded production run found.
- **Motion Graphics, AI Film, Claude Blender productions on main**: none merged; FloWell has no folder.
- **Sound tool clones** (earshot, audio.cpp, Soundbox, opus-sound-layer) are not present in this container now, so commands above were not re-run here.
- **ElevenLabs as an MCP connector**: the repo uses the REST API with a proxy-injected key; no MCP use recorded.
- Crownfall prologue: no README and no game delivery recorded (`references/claude-game.md` §0).
