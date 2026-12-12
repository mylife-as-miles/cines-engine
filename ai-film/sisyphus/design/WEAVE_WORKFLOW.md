# SISYPHUS: the Weave workflow

This is how the author builds the film's graph in Weave, node by node, in the bible's order: source, look dev, match test, generate, finish. The graph is part of the submission (bible: "Retain the original image and the complete Weave workflow"), and the challenge has a Most Inventive Workflow prize. So the graph is laid out to read left to right as the film does:

- one row of reference stills;
- the three transitions as visible chains (live take → its last frame → an edit into the other medium → the next take);
- each node named with its code from this file.

Each node's prompt is in `prompts/`, ready to paste. Settings for every video node: 16:9, the length in `SHOTS.md`, sound on (a guide track; the film's sound is made here), the highest resolution the node offers at 16:9 (1080p if offered), one generation per run.

## On HappyWan: the graph and the order of work (since 12 December)

The author chose HappyWan, two beats of 45 s. This replaces the per-shot graph below, which stays as the fallback for any one shot that must be made again.

```
SOURCE        LOOK DEV (stills)            TEST                       THE FILM
clay image ─┬─────────────────────────────────────────────────────► B1 the climb (45 s) ── last frame ──┐
            │  R02 identity ─► R03 sheet ─┬─► TX media switch (12 s) ─►   ▲ refs: clay, R03, R01, R05, R06 │
            │  R01 boulder sheet ─────────┤                                                              ▼
            │  R05 mountain ──────────────┤                          B2 the fall and the return (45 s) ◄─┘
            │  R06 ink sheet ─────────────┘                              refs: B1 last frame, R03, R01, R05, R06, clay
            └────────────────────────────────────────────────────────────────────────────────────────────┘
```

1. **Source.** The clay image, untouched (node 0).
2. **Look dev: five stills, one candidate each** (`prompts/refs/`): R01 the boulder, R02 then R03 the man, R05 the mountain, R06 the ink sheet. R04 and the K stills are not needed on HappyWan: the beats carry their own transitions. Send me the five before any video; I check identity, the knot, the boulder, the slope's angle and the light side.
3. **The test (12 s, 480p):** `prompts/TX_media-switch.md`. It asks HappyWan for the two things it has not done for us: a hard cut from live action into black brush ink, and back. If the ink comes back grey, soft or still photographic, or the live shot after it does not match, we change the beats' wording before spending on 90 s.
4. **Beat 1** (`prompts/B1_the-climb.md`), 45 s, 1080p. Then its last frame (a frame-extract node if Weave has one; if not, send me B1 and I send the frame back within minutes).
5. **Beat 2** (`prompts/B2_the-fall-and-return.md`), 45 s, 1080p, with beat 1's last frame as Image 1. If the HappyWan node can extend a clip instead, extending B1 is the alternative (the package says what changes).
6. **Finish (here):** intake, free fixes (marks, colour, the ink forced to pure black and white and re-timed to holds and bursts, the grade and grain on the live shots), the cut at 24 fps, the sound made locally, the title, the loudness check.

**What to tell me from Weave before step 3:** what the HappyWan node accepts (reference images, a start frame, both, or a clip to extend), its prompt limit if it has one, and its quoted credits for 12 s at 480p and 45 s at 1080p. Everything else in the packages stays the same whichever way the node works.

**Budget:** 4,000 free credits. The bible's envelope (300 stills, 250 transition test, 2,600 hero shots, 650 retakes, 200 contingency) now reads: five stills, one 12 s test, two 45 s beats, and the retakes as single shots from the V packages.

## The per-shot graph (the fallback)

```
SOURCE            LOOK DEV (stills)                     MATCH TEST                          GENERATE
clay image ─┬──► K01 clay→stone (edit) ─────────────► V01 (start clay, end K01)
            │      └──► K13 he is set at the stone (edit) ─► V13 (start K13)
            │    R02 identity still ──► R03 character sheet
            │    R01 boulder sheet
            │    R05 slope master ──► K11 walk-back wide (edit) ─────────────────────────► V11
            │    R04 profile push pose (from R03+R05+R01) ──────────────────────────────► V03
            │    R06 ink model sheet
            │
            │                         V05 (refs) ─► last frame ─► K06 ink eye (edit) ─► V06 ─► V07 ─► V08
            │                                                                                      │
            │                                          V09 (start K09) ◄─ K09 live stone (edit) ◄─ last frame
            │
            └── V02, V04, V10, V12 from R03 + R05 + R01 (no start frame)
```

## The per-shot order of work (the fallback)

1. **Source.** Bring in the clay image untouched. It is node 0 and opens the film.
2. **Look dev: the six stills from the bible, plus K01.** One candidate each. Prompts are in `prompts/refs/`.

   | Node | What | From | Prompt |
   | --- | --- | --- | --- |
   | R01 | The boulder: four-view prop sheet on #808080 | the clay image (shape and hue) | `prompts/refs/R01_boulder.md` |
   | R02 | Sisyphus identity still (front, full figure and face) | text | `prompts/refs/R02_sisyphus_identity.md` |
   | R03 | Sisyphus three-panel character sheet (the author's template) | R02 | `prompts/refs/R03_sisyphus_sheet.md` |
   | R04 | Side-view push pose: the profile wide of shot 03 | R03, R05, R01 | `prompts/refs/R04_profile_push.md` |
   | R05 | Slope master: the mountain, track and ridge | text | `prompts/refs/R05_slope_master.md` |
   | R06 | Monochrome ink model sheet: man, stone and slope in black brush ink, five key poses | R03, R01 (shape only) | `prompts/refs/R06_ink_sheet.md` |
   | K01 | The clay image turned to live stone, same composition | the clay image | `prompts/refs/K01_clay_to_stone.md` |

   R01 and R05 fill the author's long environment and prop templates (about 12,700 and 9,600 characters). If a node cuts its prompt short or refuses its length, tell me the limit and I will fit the prompt to it without losing a lock.

   Send me R01–R06 and K01 before any video is made. I check them against the bible (identity, the knot, the boulder's shape, the slope's angle, the light side) and say which to keep.
3. **Match test** (bible: "Test shots 05→06 and 08→09 first. If a cut fails, repair endpoints rather than repeatedly regenerating a long sequence").
   - **V05** from the references.
   - **V05's last frame.** Use a frame-extract node if Weave has one. If not, send me V05 and I send back its last frame and the eye's measurements within minutes.
   - **K06:** V05's last frame redrawn as brush ink, the pupil on the same pixel (`prompts/refs/K06_ink_eye.md`).
   - **V06** starting on K06.
   - **V08** (it can be made before V07 for the test, starting on R06's push pose).
   - **V08's last frame.**
   - **K09:** the real stone at that place and size (`prompts/refs/K09_live_impact.md`).
   - **V09** starting on K09.
   
   I cut both pairs and send them back before the rest is made.
4. **Generate the rest:** V01, V02, V03, V04, V07 (then V08 again from V07's last frame if the test V08 does not join), V10, K11 → V11, V12, K13 → V13.
5. **Finish (here):** intake of every take (contact sheet, a look at full size, the endpoints measured), free fixes (marks, colour, the ink forced to black and white and re-timed, a grade for the live takes), the edit at 24 fps, the sound, the title, the loudness check. Then the film comes back to the author for the submission.

## Credits

The bible's envelope is 4,000 credits: 300 stills, 250 transition test, 2,600 hero shots, 650 retakes, 200 contingency. Its gate: "Check each node's quoted cost before generating." The node costs could not be read from here; Weave's pricing page is blocked in this environment. Before the match test, tell me what one video node quotes for 8 s on the chosen model, and I will fit the plan to the 4,000. If 106 s of generation does not fit, the bible's own rule applies: "shorten the edit rather than sacrifice the key transitions". The first shots to shorten are 04 and 12.

## What to send me, and how

- Every take as exported from Weave, untouched, named by its node and run (`V05_t1.mp4`, `V05_t2.mp4`).
- The stills as PNG at full size.
- Put them in a Drive folder shared with me by link, as for The D-Word. Downloads from Drive are not size-limited.
- If a node shows its quote and the credits left, a screenshot of that, so `STATUS.md` keeps the spend.
