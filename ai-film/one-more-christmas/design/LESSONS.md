# One More Christmas: what went wrong, and what it taught

Written on 24 December 2026 from the production's own record (`DECISIONS.md`, `REVIEWS.md`, `CAPCUT_RUN.md`,
`prompts/refs/RUN.md`, the take logs in `prompts/K04_wanted.md` and `K05`, the commits). Times are UTC on 13 December.
The whole film was made in under three hours against a competition deadline. That explains some of these mistakes; it
excuses none of them.

## The mistakes, most costly first

### 1. The author's 45 s became 26 s + 19 s

- **What happened.** The author set the film's new footage as 45 s beats. At 06:11 Claude moved the beats from the
  HappyWan take (H01) to CapCut. Seedance 2.5 in CapCut could not make 45 s in one go, so Claude split H01's 45 s into
  two short takes: K04 at 26 s and K05 at 19 s. H01 listed this under "Choices of mine, for the author to overrule". It
  was not the author's choice, and it cut the film to half the length the author wanted.
- **What it cost.** The split stood for 37 minutes, from 06:11 until the author corrected it at 06:48, with the deadline
  at 07:59. It also cost the author's trust: "Please follow what I told you to do next time... follow my 45-second
  line." The author set each beat to 45 s, 90 s of new footage in all. The fix took two commits, because the first one
  left the old "(19 s)" in the notes.
- **The rule.** The author's numbers stand: length, cut count, aspect, credits, deadline. When a tool cannot meet one,
  meet it another way. A 45 s beat in CapCut is two clips of about 22 s joined in the edit, which is exactly what the
  author did. If no way exists, ask; never shrink the number and list it as "a choice of mine". After changing a
  number, search the folder for the old one.

### 2. The first cut ended on the wrong idea

- **What happened.** In beat 1's last 1.3 s (43.83–45.1 s), he turned his back to us and walked to the open gate and
  the forest. Read picture alone, that is an escape, the opposite of the story: he chooses to go back to the table.
- **How it was caught.** The picture reviewer, a fresh agent that saw frames only, gave "Verdict: FAIL as it stands."
- **The fix.** `tools/recut_beat1.sh` holds frame 1048 for the last 34 frames: him facing us while the officer gestures
  to the hall. The bakery and gate shots are pushed in so the bite and the gift read. The score was rebuilt on the new
  clock rather than cut.
- **The rule.** The last image decides what a film says. Review every cut picture alone before the author sees it, and
  check that the last image says the story's choice.

### 3. The generated clips drifted off the bible

- **The take log for beat 1 records three faults:**
  - a tall, full-size reindeer officer at about 6–7 s, not the small chubby design;
  - the police glow turning pink there and at about 22 s;
  - the officer standing in front of the gate instead of behind him.
- **The reviewer added three more:**
  - the final officer scowls;
  - the charging officers' faces glow red;
  - there is no separate customer in the bakery.
- **In beat 2,** the wide of the hall is small and far away.
- **What was fixed, for free.** Only the pink: `selectivecolor` in `tools/edit_beat1.sh` pulls it back to the bible's
  police red (#C64B58). The others are in the film.
- **The rule.** Expect drift in every long generated take, and plan the free fixes before the clips come back: a
  recolour, a push-in, a hold, a paint-out. A model that scowls on its reference sheet scowls in the film (C02 scowled
  in every drawing, the neutral close-up included). Catch that on the sheet, not in the cut.

### 4. Reference sheets came back wrong in sizes and counts

- **What came back wrong.**
  - C00, the line-up, drew everyone too big: the officer at 0.87 of his height (asked 0.75), the child at 0.55 (a little
    under 0.5 asked), the father at 0.91 (0.8 asked).
  - E03 drew four steps where the prompts said five.
  - Smaller faults are listed in `prompts/refs/RUN.md`: a bow too wide, buttons drawn pink, eyelashes on the mother.
- **What was done.**
  - C00 was held, so the later waves that size their props from it waited.
  - Then C00 was pasted to size by hand, for free (`tools/paste_c00.py`, by the bodies and not the antlers).
  - For E03, the prompts were changed to "broad stone steps" with no count, so the words no longer contradict the
    picture.
  - Then the author ruled "no more image generations": the twelve sheets are final.
- **The rule.**
  - Check every sheet against its own list of traps before the next wave uses it.
  - Measure sizes; don't trust them by eye.
  - When the picture is final and disagrees with the prompt, change the words, not the picture.
  - Give video models clean copies, with no labels, guide lines or scale bars (`refs/clean/`).

### 5. The paying account changed under the session

- **What happened.** At 06:16 the Higgsfield connector showed a different account: another plan, other credits, none
  of the earlier waves in its history. Neither account's balance matched this session's spending alone; other jobs
  were running on them.
- **What was done.** Waves 5 and 6 were held until the author said "yes it's mine, make waves 5-6 on this account." The
  references were uploaded again (free) and the price quoted again.
- **The rule.** Read the balance and the account before every paid wave and after it. When either changes in a way
  this session did not cause, stop and ask whose it is.

### 6. The route changed three times in an hour

- **What happened.** The route went from three CapCut takes (K01–K03) to one HappyWan take (H01, 05:47), back to CapCut
  (06:10), then to two 45 s beats (06:48). H01 would have made the entry invalid, because the rules require CapCut Video
  Studio with Seedance 2.5 4K. That warning was written into the package, and the author moved back to CapCut.
- **The rule.**
  - Read the competition's rules from its own page first (`design/COMPETITION.md`).
  - Write any rule a route breaks at the top of its package.
  - Keep every abandoned package as written, because the next route reuses most of it.

### 7. Sound faults at the join

- **What happened.** Clip 2's own sound started hard at the join, a small spike. The cut measured −17.1 LUFS, 1.1 LU
  short of the −16 target.
- **The fix.** A 10 ms fade-in on every clip's sound at a join, and a measured make-up gain under a limiter: −16.2 LUFS,
  peak −1.8 dBFS.
- **The rule.** Fade every join's sound. Measure the loudness of each deliverable after encoding. The record gives
  sample peak only; the handbook's check is true peak after AAC (earshot), and that was not run on the film.

### 8. "4K" that is an upscale

- **What happened.** CapCut delivered 1920×1080 clips. The entry agent flagged this, since the contest is about "4K".
- **What was done.** The 4K files are lanczos upscales and were described that way. The explainer shows the 4K frame
  as no better and no worse than the 1080p.
- **The rule.** Say what a file is. An upscale is an upscale.

### 9. The last step was left to the last minutes

- **What happened.** The entry needed a public post with the tags and the CapCut project link. In the last minutes the
  author was asking how to make the CapCut link public. Whether the entry was submitted is not recorded.
- **The rule.** Under a deadline, plan the submission first and rehearse it: the accounts, the links that must be
  public, the tags and the credits. Then finish the work.

## What worked, and should be kept

- **Three agents in parallel on the cut** (picture alone, sound, entry text), each a fresh agent with an 8-minute limit
  and its own scratch folder. Their fixes went in within five minutes. The author asked for this ("Have multiple agents
  to work on this"). Under a deadline, do it without being asked.
- **Writing the score while the clips were being made,** timed to the planned cuts, then moving it to the real cuts when
  the clips came back (`tools/score_beat2.py`). The score was ready the minute beat 2 landed.
- **Free fixes first:** the recolour, push-ins with the CapCut mark laid back over them, holds, and the hand-pasted
  line-up. No paid regeneration was needed after the sheets.
- **One package per beat in the author's template,** with a take log that records what each clip got right and wrong.
  The log made the edit decisions, and later the explainer, quick and honest.
