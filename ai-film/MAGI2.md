# MAGI-2: how this studio uses it

A handover for another model. It is written from one production, *The Weight of Heaven* (scene Q14, five shots, 29 November 2026, and the wide of scene Q15, 30 November). Everything here was observed on that film; where something was tried once, it says so. The full record is in `ai-film/the-weight-of-heaven/prompts/Q14.md` and `prompts/Q15.md` and `LESSONS.md` (lessons 215 to 262).

## 1. What it is, as it stands on the author's account

| | |
| --- | --- |
| Model | `magi_2` (MAGI-2, Sand AI), on Higgsfield, through the Higgsfield tools (`generate_video`, `estimate_video_cost`, `jobs_wait`, `media_upload`, `media_confirm`, `balance`) |
| Length | 4 to 30 s, whole seconds |
| Size | 1080p only. The author's rule for every other model is 480p drafts, never 1080p; for MAGI-2 the author said "Use Magi 2..1080" |
| Shape | 21:9 on this film (it also offers 16:9, 4:3, 1:1, 3:4 and 9:16). At 21:9 it returns 2206 x 946 at **25 frames a second** (4 s is 106 frames, 5 s is 130, 6 s is 154) |
| Inputs | **Either** a first frame (role `start_image`, with an optional last frame, `end_image`) **or** reference media (`image_references`, up to ten; it also lists `video_references` and `audio_references`). A first frame cannot be combined with reference media. Always read the model's entry (`models_explore`, action `get`, `magi_2`) before a call: parameters change |
| Sound | on by default; keep it on |
| Prompt rewriting | `enhance_prompt`: keep it off |
| Seed | optional; none was set on this film |
| Price | quoted 2.5 credits a second (4 s is 10, 5 s is 12.5, 6 s is 15). Across five of the six takes the balance fell by exactly the quote. Across the other (quoted 10) it fell by 21.43, on a day when it was also falling with nothing sent: another session spends on the same account (section 2) |
| Time | a take renders in a few minutes (two to six, timed on Q14) |

## 2. The rule that comes before any call

**Nothing paid is generated without the author's explicit Go.** Show the whole package first: the sketch, the references in the order they are attached, the exact prompt, the parameters, the quote. One take. An approval covers only the package that was shown; if it changes, show it again. "Continue" is not a Go.

With every cost, give the quote and what the balance actually did (a reading before and a reading after). Other sessions spend on the same account: when the balance has moved and you have sent nothing, look at the account's newest jobs (`show_generations` with `size: 1` or `2`, the `type`, and `only_completed: false`) before you send anything, and tell the author what you found.

## 3. The method: a still first, then MAGI-2 moves it

MAGI-2 holds a first frame very well and takes its whole look from it. So the picture is settled in a still, which costs 2.5 credits, before a take, which costs 10 to 15, is bought.

1. **Design the shot.** Name one composition for it, keep a person in the frame or say why not, and say what else in the frame is alive. Draw a placement sketch in code (flat shapes; it is never sent to a model).
2. **Make the still** on Seedream 5.0 Pro (`seedream_v5_pro`, `aspect_ratio: "21:9"`, `resolution: "2k"`, `count: 1`, images with role `image_references`), with the author's ENVIRONMENT REFERENCE PROMPT template, every section.
   - Crop each reference to what you want drawn. An image model draws what a reference shows: a location sheet with sky, a road and green hills brings all three; a costume sheet with a face brings the face to the camera.
   - Say what is wanted, not what is not. A word for an absence draws the thing ("a ship floating on water" in a list of things to avoid is still a ship on water).
   - Put the frame in the state the take starts from: the action not yet done.
3. **Check the still at three to four times life size**, part by part, against what was asked. Write an asked / came-back table.
4. **Mend it free, on a copy, if one thing is wrong.** Keep the still untouched beside the copy. Examples from Q14: four spears shortened so that sky shows between their heads and a hull; a far ship lifted 60 px so that its keel clears the horizon (a ship on the horizon line reads as moored); the ground seen through a gunport put further down with haze. Cut a thing out by its outline, never by its brightness (a pennant taken by brightness came out torn in three). Compare the mended thing with the original side by side before you pass it.
5. **Write the take's prompt from the still as it actually came back**, not as it was asked for (the author's AUTEUR VIDEO PROMPT template, first-frame mode). See section 4.
6. **Have an independent reviewer read each package before the author sees it.** On this film every review found blockers that were free to fix.
7. **Send it** (section 5), wait with `jobs_wait`, download, and read the balance.
8. **Measure the take before you describe it** (section 6).
9. **Finish it here, free** (section 7).

## 4. Writing the take's prompt

MAGI-2 does what the first frame shows and one small thing the words ask. Write for that.

- **Everything is "exactly as @Image 1".** Describe the frame as it is: who is where, what they wear, what is behind them. Then say what is different by the last frame.
- **One small action, with clock times.** "At 1.5 s he makes one chalk stroke ... At 3.5 s he makes a second stroke ... and is still to the end." Two actions with a gap fit in five seconds; three would crowd it (the reviewer's point; three were never sent).
- **Ask for half the movement you want, and leave twice the clearance.** For things near the camera it gives about twice what is asked, and early. A hull asked to hang "lower in the frame by a twentieth of the frame's height" by the last frame came down a tenth, most of it in the first half of the shot. A limit in words ("no farther") is a direction, not a stop. Small far things go the other way: two far ships sank a third of what was asked.
- **Say what is seen, not what must not happen.** "His head keeps the angle it has in the first frame, the peak of his cap toward the far ship, first frame to last" in place of "he does not look down"; "we see only the back of his head, his left ear and the line of his cheek" in place of "he does not turn round". Naming the nod invites it.
- **Give the first second to stillness** ("For the first second and a half nobody moves"). Asked for a second or a second and a half, it began to move at 0.6 to 1.0 s; anything that must come before the action needs that second.
- **Say what else is alive**, each thing slowly: the cloud moves from left to right, a pennant streams, mist drifts. A sky that is told to hold, or that is the same in a first and a last frame, does not move at all.
- **One fixed camera, said twice**: in the camera line ("one fixed camera, planted") and by naming the fixed things: "The ship's side, the slate, the horizon and the far ship stay where they are in the frame from the first frame to the last." When everything in a frame sinks together, name what stays, or it may come back as the camera tilting up.
- **Do not name what you will add afterwards.** The signal lamp of Q14's third shot is in neither the still nor the prompt: the prompt speaks of a sailor marking a slate, not of a signal, so nothing is lit by the model.
- **No speech was ever asked of it on this film.** Its sound was asked for as a short list of plain sounds ("Wind. A short dry scrape of chalk on stone with each stroke. Cloth. A timber creaking.") with "No speech and no voice of any kind. No narration. No music or singing. No bell."

A whole prompt as sent: `ai-film/the-weight-of-heaven/prompts/sent/Q14E_v2_first-frame.txt`.

## 5. The call

Upload the first frame (`media_upload`, a `PUT` of the file to the address it returns, then `media_confirm` with type `image`), ask for the quote, then:

```json
{
  "model": "magi_2",
  "duration": 5,
  "aspect_ratio": "21:9",
  "resolution": "1080p",
  "generate_audio": true,
  "enhance_prompt": false,
  "count": 1,
  "medias": [{"value": "<the uploaded frame's media id>", "role": "start_image"}],
  "prompt": "<the whole prompt, word for word>"
}
```

Read the balance just before the call. If the session's worker restarts, check the account's job list before sending: a repeated message is not a second Go, and nothing must be sent twice. Save a record of the job (id, parameters, files, quote, balance before and after).

After the call, read the job back from the account's list (`show_generations`, `size: 1`, `only_completed: false`) before you say how it was sent. The service's answer to a first-frame submission has listed the frame under `reference_images`; the job itself had it as `start_image`, and the take opened on it.

**The ways in, and what is known of each here** (this table is The Weight of Heaven's; TWELVE, The D-Word and My Name Is Oren later used reference images, a video reference and an audio reference: see the cross-film table at the end of `.claude/skills/cines-engine/references/ai-film-twelve.md`).

| Way in | Used here | What it did |
| --- | --- | --- |
| First frame, no last frame | five takes | Holds the picture the author approved and leaves everything in it free to move. This is the one the method rests on |
| First and last frame | one take | Given two frames that differed in one thing (ten gunports shut, then open), it did that thing in order, bow to stern, close to the written times. But whatever is the same in both frames does not move: the sky was the same pixels in both, and the author said it felt like "pictures" |
| Reference images, no first frame | not sent on this film | Packaged once beside a first-frame version of the same shot (`prompts/sent/Q14B_v3_reference.txt`); the author chose the first frame. Sent later on other films: TWELVE's singing test, C5 and take 5; The D-Word's T01 (three references, four lines word for word, in sync) and intro (ten); Oren's dialogue. Given raw sheets for six shots at once, Oren's close-ups invented their own places and light: a still made for the shot holds better than the raw sheets |
| Video reference | not on this film | A remake, never an upscale (TWELVE takes 1 and 2: in time, but a ghost, a new grade, invented shots after about 18 s; The D-Word: kept the reference's off-model cast). 30 s at most (30.04 s failed, uncharged) |
| Audio reference | not on this film | Holds the voice (Oren: median pitch within 6 Hz); say in the prompt that it is the voice only |

## 6. Checking a take

Measure, then look, then say what came back beside what was asked.

- Frame count, size and rate.
- **Where the still sits in frame 0.** Match features between the still and frame 0 before you measure anything. In two of four first-frame takes the still sat a little smaller in the frame (about 0.699 across and 0.687 down, where a plain fit is 0.707 and 0.712), from the top left corner, with a strip of the model's own along the right edge and the bottom. Boxes scaled plainly from the still were 17 px off their targets. Anything laid into a take afterwards is placed by the take's own frame 0.
- **Is the camera fixed?** Follow a few hard-edged things through the take by their edges (a wall, a rail, a far ship) and report how far each moves.
- **When does the action happen?** Time it by the frames in which it happens, laid side by side and looked at, not by the first pixels that change. (A chalk stroke was first timed by the chalk stick's own white on the slate, 0.7 s before the stroke was drawn.)
- Hands and faces in close crops, at several frames.
- The sound: its level, and a speech model run over it to confirm that nobody speaks.

## 7. Finishing a take here

- **25 frames a second into a 24-frame film:** a wordless take can show every frame at 24 a second (each take runs 4 % longer) with its sound slowed by the same 4 %, nothing dropped. A take with speech goes to 24 fps by dropping frames (`fps=24`), which keeps the words at their own speed and in sync (TWELVE, The D-Word).
- **Lay in what the model should not be trusted with.** A light that must flash on cue is added afterwards on the take's own frames, timed to the action the take gave (Q14's lamp: `tools/lamp_q14e.py`). A light is far easier to add to 130 frames than to paint out of them.
- **Mend by editing** when the fault is small and local: two stray ships painted out of a sky; a still sky made to drift.
- **Sound.** The author prefers effects made here (local Stable Audio, the film's own sound foundry) to the model's own. Treat the take's sound as a guide track, and say plainly which sounds in a cut are still the model's. One exception so far, at the author's word: the take's own chalk, which was in time and read as chalk when no made sound did.

## 8. What it did on this film, in one table

| Asked | Came back |
| --- | --- |
| Hold the first frame and the camera | Held, every time: fixed things stayed within a pixel or two |
| One small action by a near figure | Done, in the order asked and near the times asked: a lean, five heads rising one after another, two chalk strokes |
| A set amount of movement, near the camera | About twice as much, early, then a hold |
| Small far things asked to move | Less than asked: two far ships sank a third of what was asked |
| Clock times | Kept in order, not to the second: strokes asked at 1.5 s and 3.5 s came at 2.0 s and 3.9 s; a drive asked at 1.0 s came at 0.9 to 1.2 s and a look asked at 4.0 s at 3.9 to 4.5 s |
| People straining at a thing that must stay still (five at a locked wheel) | The thing stood: a shudder of half a degree at the drive, then within 0.01 degree of its place to the end. The prompt said where the hands and boots stay, and gave the wheel one anchor in the picture ("the pale handle at the very top of the wheel points straight up, on the centre line, from the first frame to the last") |
| A head turned "a little" by someone seen from behind | A three-quarter face, twice the turn asked, and a face of the model's own: design a turn so that double is still right, and expect a face that is turned into view to differ from its sheet |
| Stillness between two actions | A slow settling, not a stillness |
| A far crowd reacting | Hardly stirred. Give a crowd's reaction to a few near people from behind: they do react |
| A far ship holding its place | Within half a pixel over five seconds |
| People seen only from behind | Held in all three takes with people near the camera |
| Sound without voices | No words found in any of the five takes (by a speech model; the takes' sound was not judged by a person) |

## 9. Mistakes made here, so that they are not made again

| Mistake | What to do instead |
| --- | --- |
| A take sent between two frames with the same sky: the author said it felt like "pictures" | Say what moves in the sky, or move it by editing |
| Spear heads standing against a hull in a first frame whose action was the hull coming lower. The reviewer caught it before the take and the spears were shortened in the still; the hull then came down twice as far as asked and still reached the shortened points | Run the action through the first frame, look at every edge that will cross another, and leave twice the clearance |
| A lit lamp planned in the still and the take | Leave it out of both and lay it in afterwards |
| A reference crop that was mostly an army, when only a wall was wanted | Crop to the one thing; put the rest in words |
| "Signal", "count", "weir", "gates" in a prompt | Words draw things: a count draws numerals, a weir with gates draws a water mill |
| A balance that fell with nothing sent, treated as a mystery | Look at the account's newest jobs: another session was spending |
| A push against a fixed thing written as "their arms lock straight" and "their boots slide back" (caught in review, not sent) | The first pushes the thing; the second comes back as walking in place. Write what stays planted: "their backs sink a hand's breadth and their heads go down between their arms; their hands stay exactly where they are on the timber, and their boots stay where they are in the grit" |
| A still asked for a forty-foot wheel with hands on its handles | People who hold a thing set its size: it came back twenty feet, with the action begun. Take the size the hands give, or keep the hands off it in the still |

## Where the records are

`ai-film/the-weight-of-heaven/prompts/Q14.md` (every package, review and take of the five shots) · `prompts/Q15.md`, `prompts/sent/Q15A_v2_first-frame.txt` (the wide of Q15: the locked wheel) · `prompts/sent/Q14A_v4.txt` (first and last frame), `Q14B_v3_first-frame.txt`, `Q14C_v2_first-frame.txt`, `Q14D_v2_first-frame.txt`, `Q14E_v2_first-frame.txt` (take prompts as sent) · `prompts/refs/PLATE_Q14*.txt` (still prompts as sent) · `tools/first_frame_q14a.py`, `first_frame_q14c.py`, `first_frame_q14d.py`, `first_frame_q14e.py` (the free mends) · `tools/cloud_drift_q14a.py`, `paint_out_q14b.py` (mends of takes) · `tools/lamp_q14e.py` · `edit/film_v32.md` (the scene in the film) · `LESSONS.md`, lessons 215 to 262.
