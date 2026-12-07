# The team: POV: Your Entire Life Starts Next Monday

Five agents work in parallel, each owning its files; the orchestrator relays requests and commits snapshots. Read, in this order:
1. the channel bible, `.claude/skills/cines-engine/references/beyond-the-ordinary.md`, and the review checklists in `claude-youtube.md` beside it;
2. `design/brief.md`, `design/DECISIONS.md` and `design/SEQUENCES.md` (the beat plan; every beat anchored to a spoken word);
3. `film/FILM.md` (the engine and the kits' contract).

**Paths.** The worktree is `/home/user/cines-monday` (branch `starts-next-monday`); the production is `claude-youtube/starts-next-monday/` (below, all paths are relative to it). The last episode, for reference, is `claude-youtube/your-mum-discovers-whatsapp/`. The narration is `out/vo/narration.wav` (208.84 s); words in `audio/vo/words.json` (474 words; do not edit, rebuild with `python3 tools/vo_edit.py`).

## Who owns what

| Agent | Owns | Writes |
| --- | --- | --- |
| Characters | `kit/pov.js`; `src/SHEET_cameos.html`, `src/SHEET_monday.html`; `frames/chars_*` | the new cast, poses, outfits, held props, the casting sheet |
| Sets | `kit/sets.js`; `src/SHEET_sets.html`, `src/SHEET_cards.html`; `frames/sets_*` | the new sets, the ARRIVALS board, every card and screen |
| Engine | `film/` (all), `tools/film.js`, `strip.js`, `frame.js`, `export.js`, `shoot.js`, `cuesheet.js`; `frames/film_*` | the sequences Q01–Q10, staging, stand-ins, previews |
| Sound | `audio/` (except `audio/vo/`), `tools/build_mix.py`, `lyria.py`, `sfx_*.py`, `synth_sfx.py`, `score_*.py`, `ears.py`, `listen_mix.py`, `cues_draft.py` | the sound map, effects, the music plan, the mix |
| Packaging | `publish/`, `tools/make_captions.py` | captions, chapters, titles, description, pinned comment, tags |

Never edit a file you don't own. If you need something from another agent, write it at the bottom of `design/REQUESTS.md` (`- [ ] to <Agent> from <Agent>: <what>, <why>`) and carry on with a stand-in. Check that file when you start and between milestones, and tick what you've done. The orchestrator also relays.

**Do not commit or push.** The orchestrator commits snapshots.

## The contract between the kits and the engine

The engine calls these names; the kits add them (or report a different name in `design/REQUESTS.md`). Until a piece exists, the engine draws a labelled stand-in, so nobody waits.

**Characters, `kit/pov.js`** (list everything new in `POV.FEATURES`):
- `POV.figure(g, 'monday_you', o)`: the idealised hero (DECISIONS: option A, a gold-and-cream tracksuit, a headband, a glint, a gold rim light). `monday_you.b` and `monday_you.c` are the other two options, for the sheet. Options: `glow` (0..1, the rim light), `dotted` (true: a dotted outline, the IMAGINARY gag), `unzip` (0..1: the tracksuit opens, and Fear is inside at 1).
- `POV.figure(g, 'brain', o)`: a small pink brain with arms and legs (about 0.45 of the hero's height at the same `s`), a cardigan and a mug; very calm, half-lidded eyes. `outfit: 'cardigan' | 'bodyguard'` (sunglasses, earpiece, black suit), `hold: 'mug' | 'sip'`, and poses `stand`, `wave`, `nod`, `tuck` (tucking a duvet with both hands), `arms_wide`; `talk` works.
- `POV.figure(g, 'fear', o)`: a small, nervous lavender creature, shy and sweet, not scary; `pose: 'wave' | 'stand'`.
- The hero: `outfit: 'pajamas'`, `hat: 'grad_cap'`, `glasses: 'reading'` (also for the brain), and the poses `juggle`, `brace` (braced for a blast, eyes squeezed), `strike` (Monday you's hero pose), `spring` (leaping out of bed), `drink` (a glass), `whiteboard` (drawing with a marker, arm up), `touch_gate`.
- Held and handled props in `POV.PROPS`: `alarmClock` (`{time, ring 0..1, face true}`, a face that can look), `ringLight`, `gymClothes`, `shoebox` (`{open}`), `trainers`, `suitcase`, `cereal`, `leaf`, `cricket`, `marker`.

**Sets, `kit/sets.js`** (list everything new where the kit lists its pieces):
- `SETS.arrivals(g, o)`: the running gag, a split-flap ARRIVALS board card. `o.rows` = `[{who, time, status, strike}]` with MONDAY YOU first and a few filler rows (invented: TUESDAY YOU, NEW YEAR YOU, SUMMER BODY…); `o.flip` (0..1 per row or a single number: the flap animation of the status cells, deterministic from the caller's time); `o.reason` (an optional second line, DUE TO MONDAY). Letters at least 44 px tall; it reads on a phone.
- `SETS.arrivalsHall` and `arrivalsHallFront`: a red-carpet arrivals hall; `carpet` (0..1, unrolling), a welcome table with five item anchors, velvet ropes, a board on the wall; anchors in `anchorsSet`.
- `SETS.museum` and `museumFront`: a gallery with a glass case on a plinth (an anchor for a figure inside), a bench, frames; `glow` (0..1).
- `SETS.desk` and `deskFront`: a home desk corner, `night` or `evening`, a lamp, a window, a door with a spot for shoes (anchors).
- `SETS.living`: add `mess` (0..1: laundry, takeaway boxes, dishes, cables) and a wall `calendar` slot (an anchor) if it lacks them.
- `SETS.street`: add a front gate (`gate: true`, an anchor), or a new `SETS.gate`.
- Cards (each with big text, sunburst or flat backing as the kit does): `timer` (`{secs}`, 10:00 counting), `inbox` (`{n}`), `legend` (a plinth plate: LEGEND), `checklist` (`{items, ticked}`), `videoGrid` (`{n}`: a generic video site, no logo or red play button), `domainCard`, `cart`, `appDownload` (`{k}`), `receiptLong` (`{len}`), `progressBags` (`{k, label}`), `reminder` (`{when: 'MON' | 'NOW', strike}`), `pauseIcon`, `scoreCards` (`{turned}`), `bigBlock` (`{k}`: WRITE THE BOOK shrinking to a small cube), `typedLine` (`{text, k}`), `heroBadge`, `stepStone`, `trap` (a cage trap with a notebook as bait). Reuse what exists: `stepCard`, `subscribeButton`, `commentJar`, `scales`, `vault`, `dreamBubble`, `calendar`, `stamp`, `theatre`, `bedroom`, `plain`.

**Sound** names every cue the engine places (`S.cue`, `S.bed`) in `audio/sound_map.json`. The engine names cues freely; Sound maps each name to a file. The fixed ones: `board_flap` (the board's entrance and every status flip), `alarm_ring`, `record_scratch`, `stamp`, `pop`, `whoosh`, `wipe`, `tick`, `ding`, `unzip`, `cash`, `cricket`, `zip_lock` (the vault), `spotlight`.

## Rules

- **Deterministic:** no `Math.random` or `Date`; use `FILM.rng(seed)`, `POV.rng`.
- **The look:** the channel's line, 5 px ink on a full figure at 1080p, warm orange with teal accents, Nunito, text at least 44 px tall. Monday you's gold must not read as yellow highlight; Fear's lavender only on Fear.
- **No real brands** anywhere: no logos, sites, apps, shops or registrars. Invented names only (for example `mondayme.io`).
- **International:** no region-specific dress or money.
- **One Chromium at a time across the team:** run every headless Chromium job through `/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh <command>`, and long renders in the background.
- **Disk is tight** (about 6.5 GB free): no 4K, delete temporary renders, previews at half scale unless a full-size frame is needed; `out/` is gitignored.
- **Python for speech or audio analysis:** `/home/user/leonxlnx/earshot/.venv/bin/python` (it has torch, librosa, transformers).
- **No paid generation:** no Lyria or other paid requests until the orchestrator says the author has approved.
- **Look at your work:** render it, look at full-size frames, and fix what you see before reporting.

**Report back** in under 250 words: what you made (names and paths), what you checked and how, what is still a stand-in, and the requests you made.
