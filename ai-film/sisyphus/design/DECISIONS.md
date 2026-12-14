# SISYPHUS: decisions

Settled with the author, or proposed and marked so. Started 12 December 2026. The author's screenplay and visual bible is `TREATMENT.md`; where this file and the bible disagree, the bible wins until the author says otherwise.

## The brief

| Decision | Choice |
| --- | --- |
| What | *SISYPHUS*, a silent hybrid-media short by Osita Miles: live action, then 2D brush ink, then abstract ink, then live action again. The author's screenplay and visual bible, revised draft, December 2026 (`TREATMENT.md`). |
| For | The Figma Weave challenge run with Contra ("New movie to work... In figma weave", 12 December 2026, with the link `contra.com/community/topic/figmaweavechallenge`). |
| Challenge rules, as found | Everyone starts from the same ball of clay: the clay image is the opening shot, and it may be cropped, recoloured, placed in a new environment or reinterpreted. Up to 3 entries per person. Source assets must be credited. Prizes $25,000 in all: the top three films, plus special prizes including Most Inventive Workflow and Best Transformation. Entrants get 4,000 free Weave credits. **Entries close 13 December 2026, 11:59 pm PT (07:59 UTC, 14 December).** Read from web search results quoting Contra's guidelines page and a post on X; `contra.com` itself is blocked by this environment's network, so the full guidelines have not been read here. |
| Length, frame, rate | 90 s (88 s of picture, a 2 s title), 16:9, 1920×1080, 24 fps (the author's bible). |
| Process | The D-Word's process ("Same process"): the author generates every take in Weave from packages written here; this session writes the bible, take plan, reference prompts, StillsLab and FrameThrower references per take and the AUTEUR prompts, then does the intake, free fixes, edit, sound, grade and title. |
| Dialogue | None. No voice-over, no narration, no lyrics (bible, non-negotiables). |
| Branch | `ccr-0244e8fe-7z8rbw`, not a `sisyphus` branch: this cloud environment allows pushes to that branch only (as for The Weight of Heaven). The production stays there until the author signs it off. |

## Sources and rights

| Decision | Choice |
| --- | --- |
| The clay image | The challenge's supplied image (1536×864, a reddish clay ball centred on a pale ground), as it appears on page 1 of the author's PDF. It opens the film untouched. Kept locally (`out/source/clay.png`), not committed: it is the challenge's asset. Credited in the submission. |
| The author's PDF | Not committed: it holds six stills from Jankovics's *Sisyphus* (1974) and the clay image. Its text is in `TREATMENT.md`. |
| Jankovics's *Sisyphus* | The author's study reference ("adapt the grammar, not the shots"). The stills and `398102.mp4` are visual study only, never attached to a generation, never committed. No drawing, ending or soundtrack is reproduced. |
| StillsLab and FrameThrower | Study only, as on every film (`REFERENCES_STILLSLAB.md`, `REFERENCES_FRAMETHROWER.md`). |
| Finishing outside Weave | The bible asks to "verify external finishing permissions with the organisers". Not yet confirmed: the rules found do not say. **Open: the author to check.** The plan below finishes here (edit, sound, title) unless the rules forbid it. |

## Picture

| Decision | Choice |
| --- | --- |
| Generation | **Two beats on HappyWan, 45 s each** (the author, 12 December: "We will use HappyWan and 2 beat if 45s each"). Beat 1 is shots 01–06 (0:00–0:43), beat 2 is 07–13 (0:43–1:28); each holds its shots as hard cuts in one generation (`SHOTS.md`). Before them, one 12 s test of the two changes of medium (`prompts/TX_media-switch.md`). The per-shot packages V01–V13 stay as the fallback for a shot that fails. (Replaces: one node per shot, short takes, matched endpoint stills.) |
| Video model | **HappyWan** (Alibaba, 8 December 2026: up to 45 s in one pass, cuts inside one generation, up to 50 reference images, start/end frames, extend; prompts up to 25,000 characters, as fal's API lists them). What Weave's node accepts, and its cost, the author reads in Weave. |
| Image model | **Proposed:** the picker's strongest editing model (Nano Banana Pro or GPT Image, whichever Weave offers) for the reference stills and the three endpoint frames, because the endpoints are edits of a frame that already exists. |
| First frames | Reference images for both beats, the same four sheets in the same order (R03, R01, R05, R06), so the man is the same man in both. Beat 1 adds the clay image as Image 1 (and as its start frame if the node takes one); beat 2 adds beat 1's last frame as Image 1 and the clay image as Image 6 for 13's composition. R04 and K01–K13 are not needed on HappyWan. |
| Light | One light plan for every live take, written before any prompt (`BIBLE.md` §2): flat overcast day, the brighter sky upper screen-left, soft shadows falling down and to the right, the same hour in every take. |
| Screen axis | Ascent left to right, descent right to left, the fall to the left; the foot of the slope at frame left, the ridge at upper right (bible). |
| The ink | Pure black ink (#111111) on white paper (#FFFFFF), no colour, no grey wash; the boulder white inside a weighted black stroke. Free work after: each ink take forced to black and white in code (no colour drift), and its cadence re-timed to holds under load and bursts on ones (`BIBLE.md` §5). |
| Grade | Live takes graded to one look in code (TWELVE's free grade, built for this film's palette), grain over the live sections only. Ink takes black and white. |
| Free fixes before paid ones | As on every film: watermarks, colour, stray marks, timing and joins are fixed here for free; the author re-generates only what must be drawn again. |

## The author's direction (12 December)

| Decision | Choice |
| --- | --- |
| Direction | The author's cinematic direction, sent 12 December, leads the bible (`BIBLE.md` §0): ancient, oppressive, intimate, timeless; not a mythology action film. |
| References | *The Northman* and Jankovics's *Sisyphus* dominant; *The Turin Horse* for pacing and the descent; *The Revenant* for physical suffering; *The Green Knight* for composition; *The Red Turtle* for wordless storytelling. Study only (`REFERENCES_DIRECTION.md`); StillsLab has *The Revenant* among these, FrameThrower has *The Northman*, *The Green Knight* and *The Red Turtle*; *The Turin Horse* is in neither. |
| Camera | The author's lens and movement table (`BIBLE.md` §0): 50 mm locked, 35 mm dolly back, 35 mm lateral track, 85 mm restrained handheld, 100 mm macro push-in, fixed profile in the drawing, 35 mm static impact, 50 mm static, 24 mm locked extreme wide, 35 mm rear medium-wide, 50 mm locked return. The look of an ARRI Alexa 35 with spherical primes, 180° shutter, subtle organic grain. |
| Palette | Obsidian #111211, Slate #494E4B, Ash #797B76, Rust #9C4C39, Clay #B86A51, Dust #B9AA91; the animation pure black ink and white. |
| Changes to the plan | Shot 12 becomes a rear medium-wide (from behind him, the track leading past the stone to the ridge). 05 is a 100 mm macro with no horizon. 03 tracks alongside him. 06 gains a second and 07 loses one, so the beats split at 0:43. |

## Sound

| Decision | Choice |
| --- | --- |
| The sound | Made here, no score by default (bible). Breath, grit, scrape, impact, footsteps and wind: the takes' own sound kept as a guide, effects made locally with Stable Audio, the wind one continuous bed with no seams at the cuts. `SOUND_BIBLE.md`. |
| The breath | The film's performance. **Open, for the author:** made here (Stable Audio and the takes' own breaths), or recorded by the author on a phone (a few minutes of effortful breathing, a caught inhale, one long exhale), which would be truer. |
| Loudness | −16 LUFS integrated, true peak no higher than −1.5 dBTP on the delivered file (`ai-film.md` §7). |

## Titles and credits

| Decision | Choice |
| --- | --- |
| Title | `SISYPHUS`, centred, off-white on black, 2 s (1:28–1:30), made here in code (bible). No other on-screen text. |
| End credits | The author's standard (every credit Osita Miles, "Made with free credits from …", "In association with …", "A Cines Production") meets the bible's rule "Use only the title card after the final image". **Open, for the author:** credits after the title (outside the 90 s), or none on screen and the credits in the Contra submission. Proposed: none on screen; the credits, the clay source and the sound sources in the submission text. |
| Submission | The film, the original clay image and the complete Weave workflow (bible: "Retain the original image and the complete Weave workflow for submission"). The workflow is planned to read clearly for the Most Inventive Workflow prize (`WEAVE_WORKFLOW.md`). |

## 14 December: three generations, one per medium

| Decision | Choice |
| --- | --- |
| The test | The 12 s media-switch test (`prompts/TX_media-switch.md`, t1) cut cleanly live → ink → live. The author: "I don't like the cinematography... And where is the cel animation before the hand drawn ink...!?" |
| A colour cel stage | The author chose "Colour cel, then ink": live → 2D colour cel → black brush ink → abstract ink → live. Cel 0:33–0:42, ink 0:42–0:50, abstract and the drawn fall 0:50–0:59. A colour cel model sheet (R07, an edit of R06) is made first. The drain from colour to line at 0:42 is done here in code. |
| The beats split by medium | The author: "we will separate my beat... We use our normal auteur prompt for live action and cel auteur prompt for cel". L1 live 0:00–0:33 (33 s), C1 cel/ink/abstract 0:33–0:59 (26 s, the 2D template), L2 live 0:59–1:28 (29 s). Independent, so they can run at once; the eye at 0:33 and the impact at 0:59 are matched in the edit (scale and position). Replaces B1 and B2, which stay as written. |
| Cinematography | The author named light and colour, the eye close-up, and framing and camera moves. In L1 and L2: a low grey sky with shape, never white; the light from the upper left falling behind him, the near side of his face in shadow with a rim; muted, never orange skin; layered haze; the author's own lens and movement table (05 a 100 mm push-in, which the test had locked); something in front of the subject; never square-on; the stone rough and a head taller than him. |
| Films named in Influences | The author's template names films and directors in Influences; the test and the beats described them without names. L1, L2 and C1 now name them (The Northman, The Revenant, The Turin Horse, The Green Knight, The Red Turtle, Jankovics's Sisyphus), each with its purpose, "grammar, never imitation". The author asked "Did you include the reference..."; to be confirmed. |
| The ink looked 3D; the change was not fluid | The author: "the transition of live action to ink was bad... It wasn't fluid... the ink was made like live action looking 3D instead of being drawn". In the test the stone was shaded for volume and the eye hatched like an engraving. C1 is now one continuous flat drawing with no cuts (colour cel, the colour draining and the line turning to brush at 8–10 s, the ink, the reduction, the fall), its style lock forbidding shading, hatching, volume and modelled light, with a line that boils between drawings. R07's prompt says the same. The live-to-cel change at 0:33 is a 4 s bridge, TB1, made from L1's last frame and C1's first (start and end frames), or built here for free if the node has no end frame. The ink-to-live change at 0:59 stays the bible's hard cut on the impact. |
| The live-to-cel join (TB1) | **A registered match cut on the eye, made here for free**, not a generated bridge. L1's 100 mm push-in carries on digitally over its last 1.5 s until the live iris sits where C1's drawn iris opens, at its size; then a straight cut. The author's standing taste is a straight match cut with the object in the same place on both sides, and it needs no extra take or seconds. A Weave bridge stays possible if they want the change to happen on screen. |
| C1 | t1 kept: colour cel, the drain, flat black ink, the reduction and the fall all in one drawing. Its ink is already pure (no ink pass). |
| Sound | Made here from the 35 local effects (`tools/mix.py`), on the sound bible's cue sheet; the breath is made here too, pending the author's ear (the bible's option 2). −16 LUFS, −1.5 dBTP. |
| L2 | t1 kept; graded down a stop toward L1 (gamma 1.25, colour 0.88) so the stone and the light match the climb. |
| Cut v1 | 90.125 s: L1 (shot 01 fixed) 0:00–0:33, the eye match cut, C1 0:33–0:59, the impact cut, L2 0:59–1:28, the title 1:28–1:30. Sound made here, −16.0 LUFS, true peak −2.0 dBTP, no clipped samples. |
| Sound (revised) | The author on v1's locally made sound: "why is the sound different!? And weird!?", then "use the original audio from the generated video". **Cut v2 uses the takes' own Weave sound**, laid end to end on the picture's clock with 20 ms joins (`tools/mix_takes.py`), master −19.9 LUFS (the takes are dynamic; at −16 the limiter would crush the fall), true peak −1.8 dBTP, no clipped samples; the title is silent. The author also offered the 1974 film's soundtrack: not used, as it is Jankovics' film and a real performer's voice, and copying it would risk the entry. |
| C1 2D look | The author on v2: the cel and ink "still looking 3D", do as The D-Word did. **Cut v3: C1 on strict twos** (each drawing held two frames, 12 drawings a second), bilateral flat fills on the colour cel, pure black #111111 on white from frame 250 with the threshold blended in over 234–250 (`tools/c1_2d.py`). The d-word `--full` pass mottled the flat sky and paper, so it is not used. The author then asked for pencil line shading in the ink (`tools/c1_hatch.py`), which replaces the bible's "no hatching" for C1. |
| Stone scale | In L1's wides (0:10–0:18) and early C1 (0:37–0:40) the stone is shoulder high, smaller than the bible's (a head above him), so he can read as a giant. Not designed; the model drifted. A free fix (cut out and enlarge the stone) would look worse; **the author: "leave it as it is"**. Listed for Codex as a known issue. |
| Media in the repo | The author asked for the takes and cuts in the repo so Codex can keep working on the 2D, and said yes knowing the repo is public. The account's LFS budget is spent, so `media/` holds ordinary git files, each under 100 MB (the cuts re-encoded at 7.5 Mb/s). Not committed: the 1974 film and study stills, the clay image (origin unclear), the song. |
