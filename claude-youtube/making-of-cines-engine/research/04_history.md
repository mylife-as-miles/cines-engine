# 04 · The whole git history of cines-engine

Research for the making-of explainer. Read with `git log --all`, `git show` and `git log -G` only. No branch was switched, nothing was committed, nothing paid was called.

**Snapshot.** 1,803 commits across all refs, from 5 Nov 2026 17:35 UTC to 3 Dec 2026 14:46 UTC. The last 5 (from `d6566114`, 3 Dec 14:35) are this making-of video's own commits. Without them: 1,798. All times below are UTC. The brief said "about 557 commits"; no single ref or obvious union has 557 (main has 245, the current branch 447, main + current branch 641).

---

## 0. The history in ten lines

1. 1,803 commits in 29 days, on 18 of those days. November: 1,625. December (to the 3rd): 178.
2. 21 productions (20 with work, plus this making-of) in 4 of the 6 studios. Motion Graphics and Claude Blender have no production folder.
3. Busiest day: 27 Nov, 571 commits. 522 of them are one film: the Dawn Hunt documentary, with Claude and Codex working side by side.
4. The Dawn Hunt documentary (*The Prize That Became a Prison*) is the biggest production by far: 890 commits, half the repo. It is not merged and not finished.
5. Only 6 productions are merged into `main`: the Crownfall set (by PR #1), *Long Distance*, and the four POV explainers.
6. The skill (`.claude/skills/cines-engine`) was born on 19 Nov (`ddc72309`), two weeks after the first film. 20 commits changed it. It now differs on each branch: no branch has all of it.
7. Two Claude models sign the commits: Claude Opus 5.5 (985 trailers) and Claude Fable 5.2 (230). Most of *The Weight of Heaven* is Fable 5.2 (191 of 224).
8. 538 commits are authored "Osita Miles". Two are the author's (the GitHub initial commit and the PR #1 merge). The other 536 (27–29 Nov) are Codex's, committed under the author's name (see §6).
9. Seven Claude Code sessions made the work (seven `Claude-Session` trailers). One more film's first commit came from the author's own GitHub account.
10. The AI films moved from the author generating (Higgsfield, 19 Nov) to Claude generating on fal (21 Nov), to Higgsfield again when fal's balance ran out (29 Nov), to CapCut for contest entries (30 Nov – 2 Dec).

---

## 1. Refs (branches)

`git for-each-ref` shows 2 local branches and 19 remote branches. The local `main` is stale (at `b2f384dc`, 19 Nov). The working branch is `ccr-0244e8fe-7z8rbw`.

| Ref | Tip | Tip date | Commits reachable | Only on this ref | What it holds | Session tag* |
| --- | --- | --- | ---: | ---: | --- | --- |
| origin/main | `44ad09fb` | 1 Dec 15:00 | 245 | 0 | The six studios, the skill, merged films | VKxaGp |
| origin/ccr-0244e8fe-7z8rbw (current) | `179e5502` | 3 Dec 14:46 | 447 | 396 | *The Weight of Heaven*, *TWELVE*, *The D-Word*, `ai-film/MAGI2.md`, this making-of | KZmAJH |
| origin/ccr-1ecbd2a4-3qp65v | `47a49e82` | 30 Nov 20:00 | 987 | 936 | Dawn Hunt film (`prize-that-became-a-prison`), `noir-kit`, Tripo skill | hnhmjY + Codex |
| origin/ccr-a1ca9fd6-0m96vq | `5311d647` | 1 Dec 06:30 | 197 | 146 | *My Name Is Oren*, *Crownfall: King of Kings* storyboard, 4 extra skill references | 9W7e51 |
| origin/ccr-b7fe0462-ldjyjo | `0d7cc68a` | 1 Dec 14:18 | 149 | 19 | *The Forest on the Wall* | N4uLv2 |
| origin/ccr-b63ea410-arj1je | `74cde0c9` | 3 Dec 12:11 | 252 | 7 | *TTK BGS combat* | qXRcBc |
| origin/claude-studios (= local main) | `b2f384dc` | 19 Nov 01:04 | 51 | 0 | The studio reorganisation and first skill | VKxaGp |
| origin/one-too-many | `e77224e9` | 5 Nov 17:46 | 2 | 0 | *One Too Many*, moved in whole | VKxaGp |
| origin/autopilot | `d8beac32` | 7 Nov 13:00 | 53 | 0 | *Autopilot* | VKxaGp |
| origin/crownfall-credits | `60b737a0` | 8 Nov 14:12 | 55 | 2 | Crownfall end credits | pBHSsJ |
| origin/crownfall-intro | `0443c569` | 9 Nov 06:45 | 28 | 0 | Crownfall opening (a second root commit) | pBHSsJ |
| origin/crownfall-prologue | `9d48fafb` | 9 Nov 20:08 | 44 | 0 | Crownfall prologue | pBHSsJ |
| origin/crownfall-arena-skies | `faf23d26` | 9 Nov 20:36 | 45 | 0 | Two sky panoramas | pBHSsJ |
| origin/crownfall-ealdholt-opening | `e5e32971` | 13 Nov 08:25 | 47 | 0 | House Ealdholt opening (merged as PR #1) | author + pBHSsJ |
| origin/long-distance | `14b500aa` | 27 Nov 09:04 | 128 | 0 | *Long Distance* | VKxaGp |
| origin/seven-days-of-no | `cf49fe7e` | 28 Nov 16:26 | 163 | 0 | *Seven Days of No* | VKxaGp |
| origin/firstborn | `66f08611` | 28 Nov 20:24 | 160 | 0 | *Firstborn in an African Home* | VKxaGp |
| origin/youve-changed | `090f8b49` | 30 Nov 15:53 | 219 | 0 | *You've Changed* | VKxaGp |
| origin/i-told-one-person | `e30e2c11` | 30 Nov 18:20 | 220 | 0 | *I Told One Person* | VKxaGp |

\* The last six characters of the `Claude-Session` trailer. Full ids are left out on purpose.

**Two root commits.** `123d8191` "Initial commit" (author, 5 Nov 17:35) and `0ee2a3aa` (Crownfall intro, 8 Nov 17:39). The second has no parent: it copied in all the earlier films (630 files). That is how *One Too Many*, *Autopilot* and the Crownfall credits reached `main` (through PR #1) as files, while their commits stayed on their own branches.

**Merges.** 51 in all:
- 1 pull request: PR #1, `0872c456`, 13 Nov 10:07, merged by the author.
- 5 production merges by Claude on `main`: `730a3bf6`, `e2109e9f`, `2bbf429d`, `f6106367`, `99cd4d2f`.
- 44 "Merge branch 'ccr-1ecbd2a4-3qp65v'" pulls (27 Nov 08:36 – 28 Nov 15:12), from Claude and Codex pushing to the same branch at once.
- 1 remote-tracking merge on the current branch, `5c813ff1` (1 Dec 06:10).

---

## 2. Dated timeline

### 2.1 Productions, in the order they were made

"Commits" counts non-merge commits that touch the production's folder (before 19 Nov the folders were under `films/`). The studio-move commit `ddc72309` is left out.

| # | Production | Folder | Started | Last commit | Commits | Merge into main | Deliverable / state |
| ---: | --- | --- | --- | --- | ---: | --- | --- |
| 1 | *One Too Many* | `claude-film/one-too-many` | 5 Nov 17:46 (`e77224e9`, moved in whole from another of the author's repos) | 5 Nov | 2 | Files via PR #1 `0872c456` (13 Nov) | 14:54 film; single-page player + MP4; thumbnails, poster |
| 2 | *Autopilot* | `claude-film/autopilot` | 5 Nov 18:07 (`25146e99`) | 7 Nov 13:00 (`d8beac32`) | 52 | Files via PR #1 | 11:27 director's cut, 10:26 YouTube cut, player, thumbnails |
| 3 | Crownfall: end credits | `claude-game/crownfall-credits` | 8 Nov 13:51 (`48addf4a`) | 8 Nov 14:12 (`60b737a0`) | 3 | Files via PR #1 | 3:02 credits film |
| 4 | Crownfall: opening, "The Seven That Remained" | `claude-game/crownfall-intro` | 8 Nov 17:39 (`0ee2a3aa`) | 9 Nov 06:45 (`0443c569`) | 28 | PR #1 | 4:01 narrated opening |
| 5 | Crownfall: prologue, "The Name They Buried" | `claude-game/crownfall-prologue` | 9 Nov 09:17 (`8c507cea`) | 9 Nov 20:08 (`9d48fafb`) | 16 | PR #1 | About 5:36; the creator set its visuals aside ("parked") |
| 6 | Crownfall: arena skies | `claude-game/crownfall-arena-skies` | 9 Nov 20:36 (`faf23d26`) | same | 1 | PR #1 | Two 4096×1280 sky panoramas for the game |
| 7 | Crownfall: House Ealdholt, "My Legacy" opening | `claude-game/crownfall-ealdholt-opening` | 13 Nov 08:21 (`a1332ec5`) | 13 Nov 08:25 (`e5e32971`) | 2 | **PR #1 `0872c456`, 13 Nov 10:07** | 30 s in-game opening |
| – | Studios + skill | `.claude/skills/cines-engine`, six studio folders | 19 Nov 00:56 (`ddc72309`) | – | – | on main | The handbook (§2.2) |
| 8 | *My Name Is Oren* | `ai-film/my-name-is-oren` | 19 Nov 05:20 (`5eaa098c`) | 1 Dec 06:30 (`5311d647`) | 136 | Not merged (ccr-a1ca9fd6) | Q01–Q13 cut, v12 graded (79 shots, QA passed `b2bd2211`); Q14+ in progress |
| 9 | *Long Distance* | `claude-film/long-distance` | 23 Nov 19:47 (`68cd8517`) | 27 Nov 09:04 (`14b500aa`) | 77 | **`730a3bf6`, 27 Nov 09:04** | 8:37 1080p master (locked cut 4) |
| 10 | Crownfall: *King of Kings* storyboard | `claude-game/crownfall-king-of-kings` | 24 Nov 08:10 (`617da117`) | 24 Nov 13:08 (`b21100f5`) | 10 | Not merged (ccr-a1ca9fd6) | Animated storyboard v1, 7:56, 76 shots |
| 11 | *The Weight of Heaven* | `ai-film/the-weight-of-heaven` | 25 Nov 08:36 (`4102c691`) | 30 Nov 12:38 (`d0f65c0f`) | 224 | Not merged (ccr-0244e8fe) | Cut v32 + Q15 takes; film on hold since 30 Nov |
| 12 | Dawn Hunt film: *The Prize That Became a Prison* (+ `noir-kit`) | `claude-youtube/prize-that-became-a-prison`, `claude-youtube/noir-kit` | 26 Nov 06:27 (`5fcd0cb0`) | 30 Nov 20:00 (`47a49e82`) | 890 (354 Claude, 536 Codex) | Not merged (ccr-1ecbd2a4) | Animatic v3.7 (about 12–13 min, `b98e0faa`), stages, GPU renders, thumbnails; not finished |
| 13 | *The Forest on the Wall* | `ai-film/the-forest-on-the-wall` | 27 Nov 21:15 (`fb96715c`) | 1 Dec 14:18 (`0d7cc68a`) | 19 | Not merged (ccr-b7fe0462) | About 48 s wordless Christmas film; Shot 1, G2 and G3a made, G3b/G3c being prepared; not finished |
| 14 | *What If You Said No to Everyone for 7 Days?* (*Seven Days of No*) | `claude-youtube/seven-days-of-no` | 28 Nov 14:01 (`5009c02c`) | 28 Nov 16:26 (`cf49fe7e`) | 34 | **`e2109e9f`, 29 Nov 06:17** | 225.5 s POV explainer, captions, thumbnails |
| 15 | *Firstborn in an African Home* | `claude-youtube/firstborn` | 28 Nov 17:55 (`bc052f4b`) | 28 Nov 20:24 (`66f08611`) | 30 | **`2bbf429d`, 29 Nov 08:37** | 409.5 s POV explainer |
| 16 | *TWELVE* | `ai-film/twelve` | 30 Nov 12:43 (`ef60fc0d`) | 1 Dec 15:03 (`ec1abc44`) | 62 | Not merged (ccr-0244e8fe) | "Completed and parked" 1 Dec; contest entry (Contra, "4K for Seedance 2.5") |
| 17 | *You've Changed* | `claude-youtube/youve-changed` | 30 Nov 13:38 (`017b96e6`) | 30 Nov 15:53 (`090f8b49`) | 22 | **`f6106367`, 1 Dec 14:59** | 278.6 s POV explainer |
| 18 | *I Told One Person* | `claude-youtube/i-told-one-person` | 30 Nov 15:54 (`ca20708a`) | 30 Nov 18:20 (`e30e2c11`) | 23 | **`99cd4d2f`, 1 Dec 14:59** | 214.5 s POV explainer |
| 19 | *The D-Word: Employee of Eternity* | `ai-film/d-word` | 1 Dec 15:26 (`3ebc2860`) | 3 Dec 08:37 (`c412dbb2`) | 103 | Not merged (ccr-0244e8fe) | Final v4, about 8:44 (`72640274`, 2 Dec); a Seed Audio re-voicing package waits for the author's go |
| 20 | Project TTK: BGS combat (sound, score, voice, cutscene) | `claude-game/ttk-bgs-combat` | 3 Dec 09:23 (`b3b6c5be`) | 3 Dec 12:11 (`74cde0c9`) | 7 | Not merged (ccr-b63ea410) | Round 2 of sound and score in progress |
| 21 | *How We Make Films with Claude: cines-engine* (this video) | `claude-youtube/making-of-cines-engine` | 3 Dec 14:35 (`d6566114`) | 3 Dec 14:46 (`179e5502`) | 5 | – | Research notes and chapter plan |

### 2.2 The skill: every change and what it taught

20 commits changed `.claude/skills/cines-engine`. A 21st installed a second skill (Tripo).

| Date | Commit | Branch(es) | Change | What it taught / added |
| --- | --- | --- | --- | --- |
| 19 Nov 00:56 | `ddc72309` | all | **Six studios and the cines-engine studio skill.** 23 files, +2,821 lines | `films/` split into six studios. SKILL.md routes a job to its studio; shared way of working (decisions first, look before building, deterministic builds, look at your work, independent critic subagents, sound, review, delivery). One reference per studio, written from the productions. `sound.md` (Stable Audio on CPU, earshot, Gemini TTS, ElevenLabs, Lyria, cue-sheet mix, loudness), `environment.md`, `external.md`. Tools: `new_production.py`, `contact_sheet.py`, `canvas_render.js`, the FloWell graphics template, anyshot's camera rig (camrig) for Blender. |
| 19 Nov 01:04 | `b2f384dc` | all | **One branch per production, the AI Film templates, Agent Reach.** +1,265 | Rule: each production on its own branch until signed off, then merge, then update the skill. The author's four AI-film templates (environment, three-panel character sheet, prop, AUTEUR video prompt). `research.md`: web search, then Agent Reach (read-only CLI for YouTube, Reddit, GitHub, X). 2.35:1 is generated at 21:9 and matted. |
| 19 Nov 13:47 | `32eb9148` | Oren only | AI Film lessons "in progress" from *My Name Is Oren* | A running `LESSONS.md` per production; twelve outside repos (ideas only). |
| 24 Nov 23:14 | `b3ec2da3` | Oren only | Sound bibles | New `score-and-sound-design.md`: a sound bible is required in every film bible (spotting, motifs, feeling as musical controls). |
| 24 Nov 23:44 | `d941c2ea` | Oren only | Film-scoring craft and Foley direction | Leitmotif payoff, writing to picture, spotting lists, stems and M&E, rights ledger. |
| 25 Nov 00:17 | `01318663` | Oren only | `color.md` | Generated video is Rec.709; match to a hero shot (ASC CDL in ACEScct); OpenEmulsion looks; measured QA. |
| 25 Nov 00:21 | `844ce0f5` | Oren only | `editing.md` | Murch's order, 30/180° rules, J/L cuts, joining generated takes, OpenTimelineIO / FCP XML / EDL handoff. |
| 25 Nov 00:58 – 04:16 | `7c0813e3`, `6cc542be`, `c1c0225f`, `372d4eaa` | Oren only | Small notes | Word-for-word dialogue check with faster-whisper; paint-outs on local contrast; face QA at a confident threshold; on-screen words built in code; Netflix-style subtitles. |
| 26 Nov 10:29 | `d21336cd` | Dawn Hunt only | Tripo Studio MCP skill installed (`.claude/skills/tripo-studio-mcp`, 7 files, `skills-lock.json`) | Instructions for Tripo's 3D-generation connector; nothing generated without the author's go. |
| 27 Nov 09:06 | `89b94b8d` | main | **What Long Distance taught** | Grain and Gloss look, staging grammar, casting by ear, designed silences, a late sparse score cut from one take, 5.5 Mbps cap for grain encodes. |
| 29 Nov 06:18 | `cf8ede1a` | main | **What Seven Days of No taught** | POV explainers in code: word-anchored kits, eyelines, phone-size text, **an agent team**; Lyria key matching, tuning maths, explainer effect levels. |
| 29 Nov 08:38 | `ff28a26c` | main | **What Firstborn in an African Home taught** | The next video in a series keeps its look; what reviewers catch in kit-drawn explainers; alternating beds; audible impacts, no silent cues. |
| 29 Nov 21:33 | `f1449592` | Oren only | `composition.md` | Twelve composition rules from the author's "Art of Composition" reels; how to write each in a video prompt. |
| 29 Nov 22:00 | `ad7c474c` | Oren only | One line | MAGI-2 first-and-last-frame can turn a generator glitch into a story beat. |
| 29 Nov 23:54 | `d44ff144` | current | Pointer to `ai-film/MAGI2.md` (Fable 5.2) | How MAGI-2 is used here: a still first, then one take that moves it; nothing paid without a Go. |
| 1 Dec 15:00 | `44ad09fb` | main | **What You've Changed and I Told One Person taught** | Cameo casting sheets; a counterpart when the script makes "you" someone else; one running-gag card; **building two at once in worktrees**; uncertain captions; sounds that read as themselves; -2.0 dBTP before AAC; guarded merges; colour-aware pixel diffs. |
| 1 Dec 15:40 | `4739ed3e` | current | 2D AUTEUR template (`auteur-video-prompt-2d.md`, 146 lines) | The live-action template rewritten in 2D cel terms (model sheet, layout, painted background, timing on twos). |
| 1 Dec 18:17 | `678fd0e4` | current | One line in `sound.md` | Lyria 3.5 sings anything inside a lyric line, stage directions too; cut songs to length by whole bars. |

**The skill now forks.** Lessons were written on the branch where they were learned, and only `main` got the "what X taught" commits:

| Ref | Files | Lines | Has |
| --- | ---: | ---: | --- |
| origin/main | 28 | 4,224 | All "what X taught" lessons (`claude-youtube.md` 188 lines) |
| current branch (ccr-0244e8fe) | 29 | 4,213 | 2D template, Lyria lesson, MAGI2 pointer; not the YouTube lessons |
| ccr-a1ca9fd6 (Oren) | 32 | 4,898 | `color.md`, `editing.md`, `composition.md`, `score-and-sound-design.md` (371 lines); not on any other branch |
| ccr-1ecbd2a4 (Dawn Hunt) | 28 + 7 Tripo | 4,065 | Only the 19 Nov skill, plus the Tripo skill |

Union across branches: 33 files in the cines-engine skill, plus the 7-file Tripo skill. Biggest files: `prop-reference.md` 623 lines, `camrig.py` 588, `claude-game.md` 467, `claude-film.md` 381–393, `environment-reference.md` 361. `SKILL.md` itself is 71–73 lines. The production lessons are much bigger than the skill: *The Weight of Heaven* `LESSONS.md` holds 274 lessons, *My Name Is Oren* 73, and neither has been folded into the skill yet.

### 2.3 Day by day

| Day | Commits | Productions with commits |
| --- | ---: | --- |
| 5 Nov | 37 | Initial commit; *One Too Many* moved in; *Autopilot* (35) |
| 6 Nov | 12 | *Autopilot* finished, thumbnails, revised cut |
| 7 Nov | 4 | *Autopilot* YouTube cut |
| 8 Nov | 29 | Crownfall credits, Crownfall intro |
| 9 Nov | 18 | Crownfall prologue, arena skies |
| 13 Nov | 3 | House Ealdholt; PR #1 |
| 19 Nov | 34 | The studios and the skill; *My Name Is Oren* starts (32) |
| 21 Nov | 15 | *Oren* (move to fal) |
| 23 Nov | 28 | *Oren*; *Long Distance* starts |
| 24 Nov | 98 | *Long Distance* (58), *Oren* (30), *King of Kings* (10) |
| 25 Nov | 57 | *The Weight of Heaven* starts (43); *Oren* |
| 26 Nov | 99 | *The Weight of Heaven* (53); Dawn Hunt starts (50) |
| 27 Nov | 571 | Dawn Hunt (522, Claude + Codex); *Weight of Heaven* (35); *Long Distance* merged; *Forest* starts |
| 28 Nov | 387 | Dawn Hunt (283); *Seven Days of No* (33) and *Firstborn* (30) both made in one day |
| 29 Nov | 96 | *Weight of Heaven* (50, MAGI-2 arrives); Dawn Hunt GPU renders |
| 30 Nov | 137 | Six productions in one day: *TWELVE*, *Oren*, Dawn Hunt, *You've Changed*, *I Told One Person*, *Weight of Heaven* (put on hold) |
| 1 Dec | 108 | *TWELVE* finished; *D-Word* starts (45); *Forest* |
| 2 Dec | 57 | *D-Word* (final v1 to v4) |
| 3 Dec | 13 | *D-Word* Seed Audio package; *TTK* starts; this making-of |

---

## 3. Counts

**By month.** November 1,625. December 178 (to 3 Dec 14:46).

**By author name.** Claude 1,264 (incl. making-of). "Osita Miles" 538 (2 by the author, 536 Codex, §6). The author's GitHub account 1 (`a1332ec5`, House Ealdholt).

**By co-author model (trailer).** Claude Opus 5.5: 985. Claude Fable 5.2: 230. Fable 5.2 appears on:
- 2 Crownfall commits, 9 Nov (`9d48fafb` painterly finish, `faf23d26` arena skies);
- 8 Dawn Hunt coordination commits, 27 Nov 01:56–06:13 (the Claude–Codex contract `11bf23bd` among them);
- the current session from 25 Nov 21:03 (`58d08c97`) to 1 Dec 00:43: 191 of the 224 *Weight of Heaven* commits, 28 of the 62 *TWELVE* commits, and `d44ff144` (MAGI2.md). From 1 Dec 00:47 (`e3ae1f4d`) the trailers are Opus 5.5 again.

**By session** (Claude-Session trailer, last six characters):

| Session | Commits | First – last | Work |
| --- | ---: | --- | --- |
| VKxaGp | 295 | 5 Nov – 1 Dec | *One Too Many*, *Autopilot*, the skill, *Long Distance*, the four POV explainers and their merges into main, 47 Dawn Hunt "lead" commits |
| pBHSsJ | 48 | 8 – 13 Nov | The five Crownfall films |
| 9W7e51 | 146 | 19 Nov – 1 Dec | *My Name Is Oren*, *King of Kings*, 11 skill commits (sound, colour, editing, composition) |
| KZmAJH (current) | 390 | 25 Nov – 3 Dec | *The Weight of Heaven*, *TWELVE*, *The D-Word* |
| hnhmjY | 309 | 26 – 30 Nov | Dawn Hunt film, noir kit, Tripo |
| N4uLv2 | 19 | 27 Nov – 1 Dec | *The Forest on the Wall* |
| qXRcBc | 7 | 3 Dec | *TTK BGS combat* |

**Productions per studio.**

| Studio | Productions | Which |
| --- | ---: | --- |
| Claude Film | 3 | *One Too Many*, *Autopilot*, *Long Distance* |
| Claude Game | 7 | Crownfall credits, intro, prologue, arena skies, House Ealdholt opening, *King of Kings* storyboard, TTK BGS combat |
| AI Film | 5 | *My Name Is Oren*, *The Weight of Heaven*, *The Forest on the Wall*, *TWELVE*, *The D-Word* |
| Claude YouTube | 6 (+ `noir-kit`) | Dawn Hunt film, *Seven Days of No*, *Firstborn*, *You've Changed*, *I Told One Person*, this making-of |
| Motion Graphics | 0 | FloWell is only in the skill (§5) |
| Claude Blender | 0 | Blender was used in the Dawn Hunt film, filed under Claude YouTube |

**Commits by studio and month** (non-merge, by files touched): AI Film 384 Nov + 162 Dec; Claude YouTube 1,000 Nov; Claude Film 79 Nov; Claude Game 11 Nov + 7 Dec; old `films/` folder 101 Nov.

---

## 4. Each production in brief

**1. One Too Many** (5 Nov, moved in). Six friends at a party, and one guest too many who is never drawn. Animated entirely in code (Canvas 2D, Web Audio), "Negative Space" cut-paper look, 14:54, 249 dialogue lines. Sound: the Dispatcher's voice in Gemini TTS, a Lyria 3.5 score, CC0 Freesound recordings placed with opus-sound-layer, a Stable Audio tension layer, earshot QA. Lesson: three looks were pitched and scored by three independent judges; Negative Space won 125.5 to 113 and 107.

**2. Autopilot** (5–7 Nov). Daniel leaves his phone by the kettle and drives his daughter toward nursery on the hottest day; "the film lets the audience make his mistake with him". Canvas 2D, Look C "Through Glass", 11:27 (10:26 YouTube cut). Voices: Gemini TTS, British voices chosen by ear. Music: 15 Lyria 3.5 cues on one felt-piano figure. Effects: Stable Audio 3.0 Small, checked with earshot. Lesson: three "look agents" drew the three looks at once (`ac4cfd21`, the first agent team in the history); the YouTube cut rebuilds the sound on the new clock instead of chopping it.

**3. Crownfall end credits** (8 Nov). 3:02 credits film for the author's game *Crownfall: Aethelgard*, drawn in Canvas 2D, scored to the author's own track "Sanguis et Terra". Lesson: every credit comes from data gathered across the game repo's 13 branches; nothing is credited that the data does not record (Codex is credited, confirmed by the creator).

**4. Crownfall opening "The Seven That Remained"** (8–9 Nov). A narrated chronicle that begins as a book and ends as a world, 4:01, Canvas 2D. Narration: Kokoro `bm_lewis` as the working voice, then ElevenLabs "George" (`fd67be89`). Music: the author's game soundtrack. 33 designed sounds from Stable Audio, checked with earshot (`135efaaf`).

**5. Crownfall prologue "The Name They Buried"** (9 Nov). About 5:36 of painted tableaux in Canvas 2D; four agents drew the eight scenes (`3bfc19de`). ElevenLabs voices (George narrates, Harry is Cael, Lily the voice in the dark); in-world lines in Old Aethel and High Drakonic, subtitled. Lesson: a painterly shader pass was built, then parked off by default when the creator set the visuals aside.

**6. Crownfall arena skies** (9 Nov). Two 4096×1280 panoramas (Eclipse, Violet Night) painted in code from seeded noise; the game adds stars and moving cloud. No sound. Lesson: no tall thin towers on the skyline, because one crossed by cloud read as a cross.

**7. House Ealdholt "My Legacy" opening** (13 Nov). A 30 s film shot inside the game's own village through a development hook, with first-bloom's fast camera. Its first commit came from the author's GitHub account, not a cloud session; the soundtrack (Stable Audio 3.0 Small music and 14 effects, -16 LUFS, no voice) was made by Claude. Lesson: earshot heard a doorbell in the first five church bells; the sixth take, with a "deep, low toll" prompt, passed.

**8. My Name Is Oren** (19 Nov – 1 Dec). The first AI film: from the author's eight-page screenplay, a hungry ex-officer and a care android on a street of polite machines. Seedance 2.5 (the author's first take on Higgsfield, then Claude on fal), reference stills, MAGI-2 on Higgsfield for fixes; grade with OpenEmulsion. Sound: the model's own dialogue, Gemini TTS voices for the over-black opening, Lyria 3.5 cues and a Lyria 3 Pro song "Slow Down", Stable Audio beds, Demucs. Lesson 39: Seedance 2.5's voices speak about 1.8× natural speed whatever the prompt says, so pace comes from the edit.

**9. Long Distance** (23–27 Nov). 8:37 Claude Film: a man talks every night to the girlfriend on his phone, until the real woman knocks. Canvas 2D, "Grain and Gloss". Voices: Gemini TTS `en-us-varo` and `en-us-tova`. Music: a sparse Lyria 3.5 score, one felt-piano motif heard twice. Three rounds of independent director's reviews. Lesson: decide the score last, cut it from one take, and cap grainy encodes at 5.5 Mbps.

**10. Crownfall: King of Kings storyboard** (24 Nov). From the author's fifth-draft screenplay and visual bible: a 76-shot list and a 3D board engine with nine sets, rendered as an animated storyboard (7:56) with a pulse track. Research agents studied Villeneuve on StillsLab and FrameThrower. Lesson: every line of dialogue is copied character for character and checked by script.

**11. The Weight of Heaven** (25–30 Nov). An AI film about a floating kingdom brought down by the admiral sent to save it. Covered in `01_weight_of_heaven.md`. In this history: 224 commits, 191 signed by Fable 5.2; 64 locked references (Seedream 5.5 and Nano Banana Pro on fal); Seedance 2.5 takes on fal, then Higgsfield, then MAGI-2; a song from Gemini's music model; its own sound library and choir. On hold since 30 Nov (`d0f65c0f`).

**12. Dawn Hunt film, The Prize That Became a Prison** (26–30 Nov). A true-story investigative documentary from the author's locked 2,015-word script. Blender 5.3 run headless from Python, MakeHuman bodies finished as matte statues, 26 Tripo props, real archival media, kinetic text, Depth Anything parallax, GPU renders on Higgsfield. Narrator: Kokoro `am_michael`, chosen after auditions of ElevenLabs, Gemini and a designed voice; Lyria score; CC0 effects. Built by Claude, Codex and a third "lead" Claude at once, with critic loops. Lesson: the author rejected still plates and the serif type ("It's boring"), so hero moments became truly animated.

**13. The Forest on the Wall** (27 Nov – 1 Dec). A wordless Christmas film of about 48 s for CapCut's "4K for Seedance 2.5" challenge: a girl, a wooden reindeer and its shadow. The author made the references and Shot 1 in CapCut; later takes ran on Higgsfield Seedance 2.5 as 10–20 s generations that continue from the last frame. Lesson: the model gave a herd of identical reindeer that hid hers, so the film keeps one reindeer.

**14. What If You Said No to Everyone for 7 Days?** (28 Nov). A 3:45 POV explainer, animated in code in the author's flat-cartoon style. The author's own narration; four Lyria 3.5 beds transposed into one key; 36 effects. Made by an agent team on owned files, with three independent reviews (7.2, 7.0, 7.4). Lesson: anchor every shot and sound to a spoken word, so a re-timed take re-times the video.

**15. Firstborn in an African Home** (28 Nov). 6:50 POV explainer, second in the series, same look and hero, a new family drawn "with warmth and dignity". The author's narration (word times from Whisper); five Lyria 3.5 takes in E-flat; 68 effects. Reviews: 7.3 fail, then 7.8 pass. Lesson: alternate the beds by chapter, and no silent cues.

**16. TWELVE** (30 Nov – 1 Dec). A one-shot, about 2:55 film for Contra's "4K for Seedance 2.5" challenge, re-planned as six 30 s takes. References on Nano Banana Pro (Higgsfield); takes from MAGI-2, Seedance 2.5 720p and a CapCut take; the child's song tried on ElevenLabs Music, then sung by MAGI-2. Own score from recorded cello, bass, organ and piano plus local Stable Audio; a *Prisoners* grade. Lesson: take 4 was refused by the content filter four times and was never made.

**17. You've Changed** (30 Nov). 4:39 POV explainer, third in the series: you said no once, and now everyone says "you've changed". The author's narration; four Lyria takes in E-flat; 52 new effects. Reviews 7.4 fail, then 7.7 pass. Lesson: a cameo casting sheet re-casts the series' existing characters in the new roles (role, played by, look), so the series keeps one cast.

**18. I Told One Person** (30 Nov). 3:35 POV explainer, fourth: a secret tracked like a parcel. Built at the same time as *You've Changed*, in worktrees. The author's narration; five Lyria takes in E-flat; 22 new effects. Reviews 7.55 narrow pass, then 7.7. Lesson (now in the skill): limit at -2.0 dBTP before the AAC encode; the final measured -1.8 dBTP after AAC.

**19. The D-Word: Employee of Eternity** (1–3 Dec). A 2D cel-animated office comedy in Hell. Covered in `02_d_word.md`. In this history: 103 commits; StillsLab and FrameThrower references; the author's CapCut takes plus MAGI-2 redraws, then a cel pass in code; a Lyria 3.5 intro theme; final v4 keeps the takes' own voices after a re-voicing was rejected.

**20. Project TTK: BGS combat** (3 Dec). Sound for a boss fight in another game: effects from Stable Audio checked with earshot, an original sampled score "like D-Word and TWELVE", Fish Audio voices for 24 lines, re-directed cutscenes. Agents (Foley, Composer, Casting, Director) work until independent reviewers score every axis 8.5 (the author: "until it's AAA level"). Round 1 scored under 8.5 on all five axes (`2f83d457`).

---

## 5. Tools, services and ways of working: where they first appear

"First mention" is the first commit whose text or files contain the name. "First real use" is the first commit that used it on a film.

| Name | First mention | First real use | Notes |
| --- | --- | --- | --- |
| **StillsLab** | `617da117` 24 Nov (King of Kings research: Villeneuve director page and essay) | `58d08c97` 25 Nov (*Weight of Heaven* Q02 restaged from about 230 Villeneuve frames); `a6b1c6ce` 1 Dec (*D-Word* galleries) | Read through the web; its search is "not reachable from here" (behind a browser check, `5231fd17`). |
| **FrameThrower** ("the references plugin") | `617da117` 24 Nov (cited as "Framethrower, director page") | `f1d68b30` 1 Dec, *D-Word* `REFERENCES_FRAMETHROWER.md`: "Pulled … with the FrameThrower connector, which the author connected" | The phrase "references plugin" is not in any commit. It is called a connector. |
| Plugins / connectors | `ddc72309` 19 Nov: "Higgsfield is an MCP connector" | Tripo connector `d21336cd` 26 Nov; Higgsfield used by Claude 28–29 Nov; FrameThrower 1 Dec; Google Drive uploads 30 Nov (`4b815afe`) | `4102c691` (25 Nov): the Higgsfield connector was not connected in that session; fal was. Lesson 5 of *Oren*: "never assume a connector". |
| **Seedance** (2.5) | `ddc72309` 19 Nov | `4c6e5d11` 19 Nov (reference kit); first take Q01 t1, generated by the author on Higgsfield, logged `d139a048` 19 Nov 14:59 | Main video model of every AI film. |
| **Kling** | `ddc72309` 19 Nov | **Never used** | Listed in the handbook only. |
| **fal** | `ece30aaf` 21 Nov (*Oren*: "move generation to fal", `tools/fal_run.py`) | same | Seedream 5.5 references on fal `f7f784ed` 25 Nov. Balance exhausted 29 Nov (`c8db7640`). |
| **Higgsfield** | `ddc72309` 19 Nov | Author's takes from 19 Nov. Claude's first: Blender GPU calibration renders on a Higgsfield RTX PRO 6000, 28 Nov (plan `e85b2cd7`, result `479ba82c`, 120.4 credits); first video take `1f0bb087` 29 Nov 11:03 (after fal ran out) | Also Blender Cycles GPU renders: 16 shots, 257.52 credits (`b0e793b5`). |
| **MAGI-2** (Sand AI, on Higgsfield) | `ef0acfef` 29 Nov 13:04 | `120e9cb0` 29 Nov 15:21 (*Weight of Heaven* Q14A: gunports open between two frames) | `d44ff144` writes `MAGI2.md` for another model. Used on *Oren*, *TWELVE*, *D-Word*. |
| **CapCut** | `fb96715c` 27 Nov (*Forest on the Wall*) | *TWELVE* (30 Nov, "You generate in CapCut"); *D-Word* take 1 `cffd1f01` 1 Dec | End cards: "CapCut presents" (`2c81f4e3`), "Made with free credits from @CapCut" (*D-Word*). |
| Seedream 5.5 / Nano Banana Pro | Seedream `d3e2c109` 19 Nov; Nano Banana `6cf369bc` 25 Nov | `f7f784ed` / `6cf369bc` 25 Nov | Image models for reference stills. |
| Tripo (3D) | `d21336cd` 26 Nov | `881dc6e0` 26 Nov (27 props package) | Dawn Hunt only. |
| **Kokoro** | `0ee2a3aa` 8 Nov (Crownfall intro working voice `bm_lewis`) | same; Dawn Hunt narrator `am_michael` decided `706e2e0d` 28 Nov | Local, Apache-2.0, free. |
| **ElevenLabs** | `0ee2a3aa` 8 Nov (narration tool) | `fd67be89` 8 Nov ("George" narrates the Crownfall intro) | Voice Design for Dawn Hunt `1a416195` 28 Nov; ElevenLabs Music for *TWELVE*'s child's song (set aside). |
| **Gemini** | `e77224e9` 5 Nov (*One Too Many*'s Dispatcher, Gemini TTS) | `d22a9699` / `ed3c7418` 5 Nov (*Autopilot* voices) | Also "watching" checks of takes (`c71c210a`, `fc3dfa03`, 28 Nov) and the music model (`d8cc49d7`). |
| **Lyria** | `e77224e9` 5 Nov | `870a2032` / `71ec6240` 5 Nov 22:27 (*Autopilot*'s score) | Lyria 3 Pro for sung songs: *Oren*'s "Slow Down" `faaa1f20` 25 Nov. |
| **Stable Audio** (3.0 Small) | `e77224e9` 5 Nov | `6ae86a32` / `c404ce49` 5 Nov (*Autopilot* effects, local) | Runs on CPU through audio.cpp ("Soundbox"). |
| **earshot** | `e77224e9` 5 Nov | `c404ce49` 5 Nov 21:18 (checks of *Autopilot*'s generated sounds) | Ear-model listening checks on every sound and take. |
| **Demucs** | `ddc72309` 19 Nov | `177d24a7` 24 Nov (*Oren*: Q10's voice stem separated) | |
| **Whisper** | `8468d167` 19 Nov (lesson 23: needs huggingface.co) | `4a176c64` 21 Nov (Whisper on fal for word times); faster-whisper locally `7c0813e3` 25 Nov | Captions in the explainers (`42f109be`, 28 Nov). |
| Seed Audio | `d29fbb83` 2 Dec | Package only (`c412dbb2`, waiting for go) | |
| Fish Audio | `b3b6c5be` 3 Dec | TTK BGS voices | |
| Codex | `48addf4a` 8 Nov (credited in Crownfall credits) | `11bf23bd` / `a65eb966` 27 Nov 01:56–02:02 | §6 |
| **Agent teams** | `ac4cfd21` 5 Nov ("the three look agents' work") | Crownfall prologue "four agents draw" (`3bfc19de`, 9 Nov); *King of Kings* research and shot-designer agents (24 Nov); Dawn Hunt builders, fixers and critics (26–28 Nov); "Made by a team of agents" in the explainers (28 Nov) | "An agent team" enters the skill in `cf8ede1a` (29 Nov). |
| **Workflow** (Workflow-tool script) | `stage_loop.js` committed `e5e34592` 27 Nov 01:38 | Run from `44c935d7` 26 Nov 13:49 | "Build each stage with an agent, then critique and fix it in a loop until it reaches a fern / professional bar (max 3 critiques)". The only Workflow script in the history. |
| **Independent reviews / critics** | `ddc72309` 19 Nov (critic subagents in the skill; from *One Too Many*'s three judges) | *Long Distance* `d27acec1` 23 Nov (looks), `2676c4dd` 24 Nov (rough cut 1); *Weight of Heaven* five reviews `6762992b` 25 Nov; sound audit `71143894` 26 Nov (average 3.7/10) | Every explainer: a fixed rubric, pass at about 7.5. |
| Worktrees | `44ad09fb` 1 Dec | *You've Changed* and *I Told One Person* built at once, 30 Nov | |
| Agent Reach (research CLI) | `b2f384dc` 19 Nov | – | |
| Dreamina | `4c6e5d11` 19 Nov | Assumed at first as the author's platform for *Oren* | |
| Blender | Crownfall credits data `60b737a0` 8 Nov; skill `ddc72309` | Dawn Hunt (Blender 5.3 headless) from 26 Nov | Decision "Blender only" `4093e3c1` 28 Nov. |

---

## 6. What the other research topics might miss

- **The Dawn Hunt documentary is half the repo.** 890 commits on branch ccr-1ecbd2a4: three agents at once (Claude, Codex, a "lead" Claude), mailboxes in `coordination/`, 61 saved critiques, a Workflow loop, 26 Tripo props, Blender stages, real archival media, a Kokoro narrator, GPU renders on Higgsfield. It is not finished and not merged.
- **Codex worked in this repo.** The contract `11bf23bd` (27 Nov 01:56) splits files between "CLAUDE" (stages, critic) and "CODEX" (the shared kit, kit engineer); a third agent "LEAD" joined about 05:55. Codex committed under the author's git name: 536 commits from `a65eb966` (27 Nov 02:02, "Bootstrap Blender on Python 3.13") to `520900e8` (29 Nov 22:00). They read like "Publish …", "Request … review", "Reply to Claude …". The Crownfall credits data also notes that some commits under the creator's name are Codex's.
- **Two Claude models.** Fable 5.2 signed most of *The Weight of Heaven* and half of *TWELVE*; Opus 5.5 signed the rest.
- **Contests drove three films.** *Oren* lesson 4 lists the 1 Billion Summit and the Higgsfield Talent Contest. *The Forest on the Wall* and *TWELVE* were made for the "4K for Seedance 2.5" challenge (CapCut / Contra), closing 1 Dec 07:59 UTC.
- **Crownfall is the author's game.** Five Claude Game films came in four days (8–13 Nov), before the skill existed; one is shot inside the game's renderer. They reached `main` through the only pull request (#1).
- **Before the repo.** *One Too Many* was made in another of the author's repositories and moved in whole (311 files). The FloWell ad (oil-field flow assurance, 84 s) exists only as the source of the Motion Graphics method in the skill.
- **The POV explainer series.** Four videos in three days (28–30 Nov), all merged into `main`, all with the author's own narration, all reviewed on a fixed rubric, two built at once in worktrees.
- **Unfinished work on side branches.** *My Name Is Oren* (Q01–Q13 of 22 done), *King of Kings* storyboard, *The Forest on the Wall*, TTK BGS combat.
- **The noir kit.** `claude-youtube/noir-kit` is a shared character and set system "so the channel has one recognisable look", meant for more than one documentary.
- **The repo is public.** `c26ae651` (28 Nov) keeps BOOM Library sounds out of git because their licence forbids sharing.
- **Small moments worth a shot:** "fal refused the request, the account's balance exhausted" (`c8db7640`); MAGI-2 "refused by the content filter, not charged" (`0cbd3e3e`); the colour fix "worst patch 2.7 levels, was 40" (`f8e0707e`); "Q14 v2 rejected by the author; why, and lesson 68" (`09e7bfca`); the author's "No not like this…" ending the illustrated-style test (`d0f65c0f`).

---

## 7. Not found, or open

- **"The references plugin"**: not in any commit message, file or branch. The files call FrameThrower "the FrameThrower connector" (1 Dec) and quote the author as "i have flame throwers connected".
- **Kling**: never used on any film.
- **557 commits**: no ref matches. The full count is 1,803 (1,798 before this video's commits).
- **Motion Graphics and Claude Blender**: no production folders in any branch.
- **No Workflow scripts** other than `stage_loop.js`.
- **Exact running times** of the Dawn Hunt animatic v3.7 and *Oren*'s v12 cut are not in the commit messages (v3 was 12:39; *Oren*'s Q01–Q13 v6 cut was 314.67 s).
- **Who made the first *Oren* references**: the commits log them as candidates; the take logs show the first video take was the author's on Higgsfield. The image tool for the first casting stills is not stated in the commit messages.
