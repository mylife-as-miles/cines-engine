# Short 04, "Why Anger Is Contagious": the team

A standalone Brain Dose Short about emotional contagion, built the way Short 03 was.
- **Format:** 9:16 at 1080×1920, 24 fps, drawings on 2s. The target is about 83 s and 171 spoken words.
- **Cast:** Sam, the visitor and the research participants.
- **Started:** 2026-12-14.

Four agents work in parallel, each owning its files. The orchestrator relays requests and commits snapshots.

## Read first, in this order

1. **The author's script**, which is locked:
   - `script/Brain_Dose_Short_04_Why_Anger_Is_Contagious_Expanded_Research.pdf`;
   - its text, `.txt` beside it (`pdftotext -layout`);
   - the clean narration, `script/Brain_Dose_Short_04_Expanded_Research_Voiceover.txt` (171 words, verbatim).

   Page 1 is the beat plan:
   - timecodes (provisional until the narration is recorded);
   - the narration;
   - the animation direction.

   Page 2 has:
   - the curiosity loops;
   - visual continuity;
   - the research notes;
   - the two source cards;
   - the evidence guardrails.
2. **`ep01-shorts/README.md`:** the Shorts' rules and how 01–03 were made. Short 03 is the model, because it is also standalone. Its page, kits, render tool, cues and captions are in `short03/`.
3. **The Ep01 production bible:** `../ep01/bible/sheets/*.png` (Sam's proportions, the colour and type sheet 07, the movement sheet 09).
4. **The kits Short 03 builds on**, all read-only:
   - `../../pop-test/kit/pop_people.js` (POPP);
   - `pop_world.js` (POPW);
   - `../kit/bd_research.js` (BDR: source cards and the research look).

Paths are relative to `claude-youtube/brain-dose/ep01-shorts/`. The worktree is `/home/user/cines-pop` (branch `pop-style-test`).

## Who owns what

| Agent | Owns | Makes |
|---|---|---|
| Short 04 director | `short04/src/`, `short04/design/` (except this file and `REQUESTS.md`, which are shared), `short04/tools/`, `short04/out/` | The board, staging, cameras, timing (every beat hung on a word), the cue sheet `design/cues.json`, the caption plan `design/captions.json`, the picture renders |
| Short 04 cast | `short04/kit/people.js`, `short04/kit/cast_sheet/` | Sam's new business, the visitor, the research participants, the city passers-by, the cast sheet |
| Short 04 sets | `short04/kit/world.js`, `short04/kit/world_sheet/` | The tea table, the terracotta sphere, the research canvas and faces, the city, the door, the replay machine (conveyor), the memory frame and split, the results, the labels, the two source cards, the world sheet |
| Sound | `audio/`, `tools/vo_shorts.py`, `tools/foley_shorts.py`, `tools/mix_shorts.py` (any new sound tool in `tools/`), `short04/audio/` | The narration, effects, music and mix, and the listen checks |

**Never edit:**
- anything in `short01/`–`short03/`;
- `kit/` (the Shorts' shared kits);
- `../ep01/`, `../kit/` or `../../pop-test/`.

Everything new is additive. Sound's tools are shared with Shorts 01–03: extend them so that 01–03 rebuild exactly as before (new ids, new branches, nothing changed for `short01`–`short03`).

**Requests:** if you need something from another agent, add it at the bottom of `short04/design/REQUESTS.md` as `- [ ] to <Agent> from <Agent>: <what>, <why>`. Carry on with a stand-in meanwhile. Check the file when you start and between milestones, and tick what you've done.

**Do not commit or push.** The orchestrator commits snapshots.

## The look (from the PDF, page 2)

- **Style:** flat editorial Pop. Forest #23432F, ochre #D8A84E, paper #FAF6EC.
- **Anger:** muted terracotta #C4553D. The anger is the sphere, and anything angry takes its colour.
- **Line and timing:** Sam's proportions as in the bible; 2.75 px ink lines at 1080p; on-twos character timing with selective holds.
- **Framing:** re-stage everything for 1080×1920; never centre-crop.
- **Banned colours:** no #F8CC00 (Ep01's shoe yellow); no lavender (Future Sam's); no glow blue #86CFEA (the phone's).
- **Safe zones:**
  - text sits inside x 60–950, y 240–1500;
  - the top 240 px and bottom 420 px are app chrome;
  - the right 130 px rail from y 1000 down holds the app's buttons.
- **Captions:** TikTok-style burned-in captions come last, 1–3 words at a time. So the director plans a caption band in `design/captions.json` (Short 03's file is the model) that never covers a face, a card or a citation.

## The story (page 1; the timecodes are provisional)

| PDF time | Narration | Picture |
|---|---|---|
| 00:00–00:07 | Someone walks in angry. They don't say a word. So why are you angry too? | **Cold open / loop 1.** A large terracotta sphere enters frame first, jostling Sam's tea. The visitor puts it in his arms without a word. Sam's posture changes. A cup rattle and a dry thud; no intro. |
| 00:07–00:18 | In one experiment, people watched faces turn angry or happy. Those who saw angry faces felt angrier, even during a demanding memory task. | **Evidence [1].** Match the sphere to a face on a cream research canvas. Neutral faces turn angry or happy while a participant remembers a password. Source card [1]. |
| 00:18–00:25 | That's emotional contagion. But why can the anger stay long after the person's gone? | **Reveal / loop 2.** People pass spheres through a city, under the label EMOTIONAL CONTAGION. Back to Sam alone, still holding the sphere. A door click. |
| 00:25–00:33 | Sometimes, you keep replaying what happened. That's anger rumination. Each replay can give the feeling a second life. | **The replay machine.** The handoff repeats on a conveyor, and every pass makes another sphere. The label is ANGER RUMINATION. Mechanical clicks speed up. |
| 00:33–00:45 | In 2008, researchers Rebecca Ray, Frank Wilhelm and James Gross conducted two studies in which participants recalled an experience that had recently made them angry. | **Evidence [2], the setup.** The three researchers' names, 2008 and the source card. On a cream canvas a participant recalls an incident that made them angry, and a memory frame opens into two paths. |
| 00:45–00:54 | Some were instructed to dwell on the experience, while others were asked to reinterpret it from a different perspective. | **Evidence [2], the conditions.** A vertical split: RUMINATION and REAPPRAISAL. Both sides show the same recalled event: one repeats it, the other reframes it. No sample sizes. |
| 00:54–01:08 | The researchers found that those who dwelled on the experience felt angrier, continued thinking about it more persistently, and showed greater physiological signs of stress than those who reinterpreted it. | **Evidence [2], the results.** Three qualitative findings for the rumination condition, revealed one by one: more anger, more persistent thinking, greater sympathetic nervous system activation. No invented numbers. The source card stays visible. |
| 01:08–01:16 | That's cognitive reappraisal. Try asking: what would this look like to someone outside the argument? | **Reframe / loop 3.** Sam steps off the conveyor and watches the same incident from the side. The label is COGNITIVE REAPPRAISAL. The spheres stop multiplying. A brief active hold. |
| 01:16–01:23 | You can still disagree. You just don't have to inherit their mood. | **Payoff.** A match cut to the opening tea shot. Sam sets the sphere on the table, and the cup gives a quiet clink. A hard cut, with no celebration and no spoken call to action. The last frame loops back to the first. |

**Sound** (from the PDF): a calm, conversational baritone, 150–155 WPM on explanatory beats, with brief active pauses. A dry thud, the conveyor's rhythm, and a final cup clink.

## Evidence guardrails (binding)

**On-screen text comes from the script only:**
- the three labels: EMOTIONAL CONTAGION, ANGER RUMINATION, COGNITIVE REAPPRAISAL;
- RUMINATION / REAPPRAISAL on the split;
- the researchers' names and 2008;
- the three findings, in the script's plain words;
- the two source cards.

Source cards, exactly as page 2 gives them:
- **[1]** Kelly, J. R., Iannone, N. E., & McCarty, M. K. (2016). Emotional contagion of anger is automatic: An evolutionary explanation. *British Journal of Social Psychology, 55*(1), 182–191. doi:10.1111/bjso.12134
- **[2]** Ray, R. D., Wilhelm, F. H., & Gross, J. J. (2008). All in the mind's eye? Anger rumination and reappraisal. *Journal of Personality and Social Psychology, 94*(1), 133–145. doi:10.1037/0022-3514.94.1.133

**The optional graphic for [1]:** the group means 2.53 (angry faces) and 2.05 (happy faces) on anger/irritation.
- Show the full 1–7 scale, labelled as group means.
- Don't invent change over time.
- Use it only if it reads at phone size and doesn't crowd the beat. It is the director's call.

**Things never to show:**
- an invented number or sample size;
- a brain diagram;
- a logo, brand or real app;
- an intro logo, chapter cards, or a spoken or written call to action;
- a victory pose.

**What the metaphors are:**
- The sphere and the conveyor are fictional metaphors.
- The observer question is a research-inspired suggestion, not a guaranteed fix.
- Reappraisal is not excusing mistreatment: Sam still disagrees and doesn't apologise or smile it away.

**Acting:**
- Sam never looks to camera.
- The visitor is silent, with no mouth movement on any word.
- People are international and plain, with no region-specific dress.

## The narration (paid)

- **Voice:** Quiet Essayist (US), Ep01's and Shorts 01–03's voice.
- **Requests:** Sound may run `plan` (no request) and prepare everything. It sends no TTS request until the orchestrator relays the author's go, and never retries after a cap or quota message.
- **Before the narration exists:** the director times everything on the PDF's provisional grid, as Short 03 did (`tools/retime.js`), then re-times to `short04/audio/vo/words.json` when it lands.
- **Cue ids:** stable, so Sound's mix plan follows any re-time.

## Rules

- **Deterministic:** no `Math.random`, `Date` or `performance.now`; seeds are constants.
- **One Chromium at a time,** shared with every team. Run each headless Chromium job through `/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh <command>`, and long renders in the background.
- **Disk is tight** (about 3 GB free):
  - delete temporary renders and preview spans you no longer need;
  - keep audio as FLAC;
  - `out/` and `audio/gen/` are gitignored.
- **Python for audio analysis:** `/home/user/leonxlnx/earshot/.venv/bin/python`.
- **No paid generation** of any kind, beyond the narration after the go.
- **Look at your work:** render it, look at full-size frames and at 480 px wide, and fix what you see before reporting.

**Report back** in under 250 words:
- what you made (names and paths);
- what you checked and how;
- what is still a stand-in;
- the requests you made.
