# Brain Dose Episode 02: "Is Your Past Really Controlling You?" (The Relief Machine)

16:9 animated essay, 24 fps, target 8:23, 973 narrated words. Script: `script/Brain_Dose_Ep02_Draft_02.pdf`
(text: `script/Brain_Dose_Ep02_Draft_02.txt`; pages 1-7 production script, 8 vocal and sound plan, 9 sources,
10-11 the clean recording copy). Review: `design/REVIEW_draft02.md`.

## Locked by the author (16 December 2026)
- The narration is recorded as written in draft 02. The Hofmann line stays: "avoidance can protect you."
- Scoreless: no music. The only melody in the film is the boat song. Fan, motor, lab tone, taps, the laugh, the cry.
- Nora and Ellie are fictional. Ellie is never heard (taps, the baby, a transcript).
- Not yet confirmed: that Lovibond's stimuli were coloured squares. The line is recorded as written.

## Who owns what
| Role | Owns |
|---|---|
| Director (orchestrator) | `design/`, `src/ep02_common.js`, `src/sync.js`, `src/render_ep.js`, `src/ep02_act_template.html`, `kit/ep02_kit.js`, `out/`, this file; commits and pushes |
| Sound | `audio/`, `tools/` (the narration, the sound library, the mix, the mux) |
| Cast: Nora | `kit/nora.js`, `kit/sheets/nora/` |
| Cast: family | `kit/family.js`, `kit/sheets/family/` |
| Sets | `kit/sets.js`, `kit/sheets/sets/` |
| Machine and phone | `kit/machine.js`, `kit/sheets/machine/` |
| Research and props | `kit/research.js`, `kit/sheets/research/` |
| Act directors 1-5 | `src/ep02_act<N>.html`, `design/cues_act<N>.json` |

Read in this order: this file, `design/STORY.md` (what the film is, every word on screen), `design/LOOK.md` (what each
colour means), `design/KIT_PLAN.md` (who builds which piece, and the rules for kit files), `design/PIPELINE.md` (how
Episode 01 was built: the kits' APIs, rendering, the quality rules), then the script rows you are working on.
Requests between owners: `design/REQUESTS.md`.

## Rules
- Paid requests need the author's go, relayed by the director. Every request is written to a ledger before anything
  else; a refusal (cap, quota, rate limit, payment) stops the run and is never retried.
- Keys stay in the environment: the session's network proxy adds them. Never write a key to a file or a message.
- Nothing about the author or the project goes into a request to an outside service beyond the text to be spoken.
- Agents never commit. Never show real apps, brands or logos. No music.
- Earlier episodes' files are read-only: import their tools, never edit them, and prove they still give the same output
  if you touch anything they share.
- One Chromium at a time across the whole team: every command that opens Chromium goes through
  `/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh <command>`. Never run a
  render, a full-length mix and a Whisper or earshot batch at the same time (4 cores, 15 GB, no swap).
- Disk is short (about 5 GB free): delete previews and stills you no longer need; never write renders outside `out/`.
- Time comes from the narration (`src/vo_timing.js`, written by `node src/sync.js`): hang every beat on a word or a
  hold, never on a typed second. Until the recording lands the timing is provisional and says so.
- One Chromium at a time across the whole team: every command that opens Chromium goes through
  `/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh <command>`. Never run a
  render, a full-length mix and a Whisper or earshot batch at the same time (4 cores, 15 GB, no swap).
- Disk is short (about 5 GB free): delete previews and stills you no longer need; never write renders outside `out/`.
- Time comes from the narration (`src/vo_timing.js`, written by `node src/sync.js`): hang every beat on a word or a
  hold, never on a typed second. Until the recording lands the timing is provisional and says so.
