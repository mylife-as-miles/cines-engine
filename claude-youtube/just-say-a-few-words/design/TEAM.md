# The team: POV: Someone Says Just Say a Few Words

Five agents work in parallel, each owning its files; the orchestrator relays requests and commits snapshots. Read, in this order:
1. the channel bible, `.claude/skills/cines-engine/references/beyond-the-ordinary.md`, and the review checklists in `claude-youtube.md` beside it;
2. `design/brief.md`, `design/DECISIONS.md` and `design/SEQUENCES.md` (the beat plan; every beat anchored to a spoken word);
3. `film/FILM.md` (the engine and the kits' contract; it still describes *Starts Next Monday*, whose engine this is).

**Paths.**
- **This production:** the worktree is `/home/user/cines-fewwords` (branch `just-say-a-few-words`); the production is `claude-youtube/just-say-a-few-words/`, and all paths below are relative to it.
- **The narration:** `out/vo/narration.wav` (206.98 s); words in `audio/vo/words.json` (529 words; don't edit, rebuild with `python3 tools/vo_edit.py`).
- **Another team is building *Starts Next Monday* at the same time** in `/home/user/cines-monday/claude-youtube/starts-next-monday/`. You may read it for reference (its sequences, `film/monday.js`, its sound tools as they appear), but never edit anything there.
- **Copied from Monday:** `film/seq_monday/` holds Monday's sequences for reference, and `film/monday.js` its staging.

## Who owns what

| Agent | Owns | Writes |
| --- | --- | --- |
| Characters | `kit/pov.js`; `src/SHEET_cameos.html`, `src/SHEET_wedding.html`; `frames/chars_*` | the wedding cast and outfits, the child, new poses and held props, the casting sheet |
| Sets | `kit/sets.js`; `src/SHEET_sets.html`, `src/SHEET_cards.html`; `frames/sets_*` | the reception hall, the desert road, THE CLOCK, every card and screen |
| Engine | `film/` (all), `tools/film.js`, `strip.js`, `frame.js`, `export.js`, `shoot.js`, `cuesheet.js`; `frames/film_*` | the sequences Q01–Q11, staging (`film/fewwords.js`, the `FW` namespace), stand-ins, previews |
| Sound | `audio/` (except `audio/vo/`), `tools/build_mix.py`, `lyria.py`, `sfx_*.py`, `synth_sfx.py`, `score_*.py`, `ears.py`, `listen_mix.py`, `cues_draft.py` | the sound map, effects, the score composed in code, the mix |
| Packaging | `publish/`, `tools/make_captions.py` | captions, chapters, titles, description, pinned comment, tags |

Never edit a file you don't own. If you need something from another agent, write it at the bottom of `design/REQUESTS.md` (`- [ ] to <Agent> from <Agent>: <what>, <why>`) and carry on with a stand-in. Check that file when you start and between milestones, and tick what you've done. The orchestrator also relays.

**Do not commit or push.** The orchestrator commits snapshots.

## The contract between the kits and the engine

The engine calls these names; the kits add them (or report a different name in `design/REQUESTS.md`). Until a piece exists, the engine draws a labelled stand-in, so nobody waits. Everything from *Starts Next Monday* is already in the kit: the nude brain (`brain`, `tone: 'nude'`), `monday_you`, `fear`, `alarmClock`, `trap`, `stepCard`, `subscribeButton`, `commentJar`, `timer`, `labelTag`, `scales`, and so on. Reuse before adding.

**Characters, `kit/pov.js`** (list everything new in `POV.FEATURES`):
- Wedding outfits on the series' faces (`outfit: 'wedding'` or per-role ids; Characters chooses and documents):
  - the MC (`boss`: tux, bow tie, hand mic);
  - the bride (`sis`: white gown, veil);
  - the groom (`coworker`: suit, boutonniere);
  - Uncle (`dad`: suit);
  - guests' smart clothes for `friend`, `aunt`, `cousin`, `mum` and `stranger` (the waiter: waistcoat, tray).
- The hero stays in his hoodie, as always.
- `POV.figure(g, 'child', o)`: a new small guest, about five, in party clothes; `expr: 'stare'` (wide, unblinking) and `pose: 'wave'`; holds a spoon.
- The teacher, for the 2009 flashback: a look on an existing face (cardigan, chalk), or a new `teacher`.
- Hero poses: `stand_up` (rising from a chair), `jelly` (wobbling legs, `wob` 0..1), `hold_mic` (both hands on a mic), `mic_talk` (one hand, gesturing), `trudge` (walking, exhausted, with a water bottle), `sit_eat` (seated at a table, fork to mouth, `bite` 0..1), `raise_glass`, `three_steps` (counting on fingers, `n` 1..3), `heart_pound` (a thumping heart on the chest).
- Crowd poses usable on any guest: `clap`, `laugh`, `cheer`, `mouth_along` (talk with no voice), `turn_head` (`look` follows a point), `check_watch`, `yawn`, `lean_in`.
- The brain: `pose: 'hold_card'` (a blank or "OPENING" card) and `walk_out` (with his mug).
- Held props (`POV.PROPS`): `mic`, `micStand`, `plateRice` (`{steam 0..1, cold}`), `fork`, `tray`, `glassRaise`, `waterBottle`, `phoneSplash`.

**Sets, `kit/sets.js`** (list everything new where the kit lists its pieces):
- `SETS.speechClock(g, o)`: the running gag, a big countdown card: a round stage clock with a digital readout `o.secs` (180 → 0), a red sweep, `o.paused` (a pause badge), `o.red` (the red zone from 1:30), `o.done` (0:00, a bell). It reads at phone size: digits at least 120 px tall at 1080p.
- `SETS.weddingHall` and `weddingHallFront` (or `partyHall` dressed for a wedding with `wedding: true`):
  - an arch of flowers, a head table with the couple, a three-tier cake, round guest tables, a dance floor and a mic stand at the front;
  - `aisle` (0..1: the aisle stretched long for the dolly-zoom gag);
  - anchors for your table, your seat, the child's seat, the mic, the head table, the cake and the doors.
  - The cake can take a face (`cakeFace`).
- `SETS.desertRoad`: a flat desert road to the horizon, a sign MIC 40 KM, heat shimmer.
- `SETS.school` with `sepia` (the 2009 flashback); `SETS.kitchen` with a sink, for the splash.
- **Cards:**
  - `mistakeCard` (`{n}`: red, MISTAKE 1/2/3);
  - `panicLabel`;
  - `lifeRing` (RESCUE PLAN);
  - `photocopier` (`{k}`: identical speeches spitting out);
  - `speechBubbleRow` (`{n, ticked}`: four identical bubbles);
  - `numberTag` (`{n}`: #5);
  - `lyricBar` (`{text, k}`: a karaoke bar);
  - `fewWords` (`{n, cross}`: A FEW WORDS = 3);
  - `endlessScroll`;
  - `flashbackFrame` (`{year}`: sepia);
  - `exitDoor` (`{open}`);
  - `tumbleweed`;
  - `applauseMeter` (`{k}`);
  - `wordCounter` (`{n}`);
  - `stopwatch` (`{secs}`);
  - `earlyBadge`;
  - `bulletCollapse` (`{k}`: ten points into one);
  - `nameTags`;
  - `bellRing`;
  - `basketPhone` (all eggs in one basket);
  - `heartThump`.
- **Reuse:** `stepCard`, `subscribeButton`, `commentJar`, `trap` (bait: the mic), `weekCalendar`, `timer`, `pauseIcon`, `plain`, `party`/`partyHall`.

**Sound** names every cue the engine places (`S.cue`, `S.bed`) in `audio/sound_map.json`. The fixed ones:
- the running gag: `clock_card` (the clock swinging in) and `clock_tick` (its bed);
- the others: `bell`, `mic_feedback`, `chair_scrape`, `clap_crowd`, `crowd_laugh`, `cheer`, `tumbleweed`, `cricket`, `door_shut`, `splash`, `photocopier`, `heartbeat`, `stamp`, `pop`, `whoosh`, `wipe`, `ding`, `spotlight`.

## Rules

- **Deterministic:** no `Math.random` or `Date`; use `FILM.rng(seed)` and `POV.rng`.
- **The look:** the channel's line, 5 px ink on a full figure at 1080p, warm orange with teal accents, Nunito, and text at least 44 px tall. The brain stays nude; lavender belongs only to Fear (unused here).
- **No real brands** anywhere.
- **International:** no region-specific dress, food styling or money. The rice is a plain plate of rice.
- **One Chromium at a time across both teams:** run every headless Chromium job through `/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh <command>`, and long renders in the background. The other team shares the lock, so expect to wait.
- **Disk is very tight** (about 5 GB free for both teams):
  - no 4K;
  - delete temporary renders, and `out/export_tmp` after joining;
  - previews at half scale unless a full-size frame is needed;
  - keep audio as FLAC;
  - `out/` is gitignored.
- **Python for speech or audio analysis:** `/home/user/leonxlnx/earshot/.venv/bin/python`.
- **No paid generation of any kind.**
- **Look at your work:** render it, look at full-size frames, and fix what you see before reporting.

**Report back** in under 250 words: what you made (names and paths), what you checked and how, what is still a stand-in, and the requests you made.
