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
| Generation | In Weave, by the author. One node per shot, short takes (4–10 s), with matched endpoints for the three transitions (bible: "Generate compatible endpoints rather than relying on a single uncontrolled style-morph clip"). Node map: `WEAVE_WORKFLOW.md`. |
| Video model | **Proposed, for the author to overrule:** one model for the whole film, so the takes read as one film. Search results show Weave offering Kling 3, Kling O1, Veo 3.1 and Seedance 1.5 among others; the node picker could not be read from here. First choice Kling 3 (start and end frames, 3–15 s, reference images, sound); Veo 3.1 the alternative. The author confirms what the picker offers and what each node quotes. |
| Image model | **Proposed:** the picker's strongest editing model (Nano Banana Pro or GPT Image, whichever Weave offers) for the reference stills and the three endpoint frames, because the endpoints are edits of a frame that already exists. |
| First frames | The handbook keeps first-frame stills for wides and objects (`ai-film.md` §2 rule 9). This film's bible asks for matched endpoints at its transitions, so first frames are used for: the clay image (shot 01), the profile wide (03), the eye drawn in ink from the live take's last frame (06), the live boulder at the moment of impact (09), the walk-back wide (11) and the return to the opening frame (13, from K13: the opening frame as stone with him already set at its left, so 12 joins it). The close shots with his face and hands (02, 04, 05, 10, 12) come from the references. **For the author to confirm.** |
| Light | One light plan for every live take, written before any prompt (`BIBLE.md` §2): flat overcast day, the brighter sky upper screen-left, soft shadows falling down and to the right, the same hour in every take. |
| Screen axis | Ascent left to right, descent right to left, the fall to the left; the foot of the slope at frame left, the ridge at upper right (bible). |
| The ink | Pure black ink (#111111) on white paper (#FFFFFF), no colour, no grey wash; the boulder white inside a weighted black stroke. Free work after: each ink take forced to black and white in code (no colour drift), and its cadence re-timed to holds under load and bursts on ones (`BIBLE.md` §5). |
| Grade | Live takes graded to one look in code (TWELVE's free grade, built for this film's palette), grain over the live sections only. Ink takes black and white. |
| Free fixes before paid ones | As on every film: watermarks, colour, stray marks, timing and joins are fixed here for free; the author re-generates only what must be drawn again. |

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
