# Crownfall: Princes Without Kingdoms: decisions

Settled with the author, or proposed and marked so. Started 15 December 2026. The author's screenplay and visual bible is `SCREENPLAY.md`; where this file and the bible disagree, the bible wins until the author says otherwise.

## The brief

| Decision | Choice |
| --- | --- |
| What | *Crownfall: Princes Without Kingdoms*, a two-minute live-action AI short by Osita Miles. Four rooms in four periods of the Crownfall world (Korvenia, Solforiz, Aethelgard, KWIND-15) intercut on one held breath and a four-note phrase whose fourth beat is left for a living voice. The author's screenplay and visual bible, shooting draft 01, sent 15 December 2026 with "New film we will be working on...". |
| For | Higgsfield's weekly challenge, round WCC #8. The author's link: `higgsfield.ai/generate/@screaming_pen_lol/wcc-8-osita-miles`. Their Higgsfield workspace (private, ultra plan) holds a project named "WCC#8 · Osita Miles" (`28fc854f-07cf-44e1-bcda-3f6df00f73d9`), empty on 15 December; the connector lists it but cannot open its details ("Project not found"), which suggests a contest project. |
| Rules, as found | **WCC #8's own brief was not found.** Higgsfield's contests page lists "Weekly challenges: One theme, one week. Credits for the winners." with no round shown; the help centre (updated 18 November 2026) says each round is "a new brief with a new technical focus every week, judged by the Higgsfield team", and for all contests: entries are made inside a contest project in Cinema Studio, within the contest window; generations from before the contest opened don't count; "AI images or video from other platforms can't appear in your entry as they are"; traditional tools (Blender, After Effects, DaVinci Resolve, Premiere, Photoshop) are allowed unless used to generate new AI imagery; third-party IP without authorisation is prohibited; the Weekly Challenge lets the one film be replaced until the deadline; entrants are 18 or over. The guidelines page on `higgsfield-ai.notion.site` is blocked by this environment's network. **Open: the round's brief, length limit, required model, audio rules and deadline.** |
| Length, frame, rate | 2:00 exactly, 2,880 frames; 21:9 at 2520×1080; 24 fps (bible). Titles and credits stay outside this cut (bible, page 13). |
| Look | One photoreal live-action look across all four periods, natural skin, fine grain. Every person, including people in photographs and reflections, waist-up or tighter (bible, page 15). |
| Process | Every shot generated in the challenge project (bible). Each paid call waits for the author's go on its full package (references, the exact prompt in the author's AUTEUR template, model, settings, cost), one candidate. Edit, lettering, grade, score and mix are made here. |
| Branch | `ccr-0244e8fe-7z8rbw`, not a production branch: this cloud environment allows pushes to that branch only, as for SISYPHUS and the RUN:TIME cut of *King of Kings*. |

## Sources and rights

| Decision | Choice |
| --- | --- |
| The author's PDF | Not committed. Its text is `SCREENPLAY.md`. |
| The concept plates | The PDF holds two composite images: the four faces (1774×887) and the four inserts (ring and horn, the playbook photograph, the crown on wool, the key and amber lamp; 1915×821). Extracted locally to `out/plates/`, not committed. The bible calls them "planning references". **Open:** where they were made, and whether they may be attached to generations under the round's rules (other platforms' AI images may not appear "as they are"). |
| StillsLab galleries | Study only, as on every film: grammar, geometry and light. No film is named in a prompt and no frame is copied. |
| *King of Kings* | The bible: this audience "is a separate incident in Cael's reign. It leaves the ending of *King of Kings* intact." The RUN:TIME cut's Cael (`ai-film/crownfall-runtime/prompts/refs/R01_cael_identity.md`): about 45, short dark hair greying at the temples, short beard, grey eyes, a carved black stone shell, a blood-red mantle, the right forearm bandaged. This bible's plate: longer damp dark hair, a beard, a cinder cloak, a dented steel shoulder plate, linen at the right wrist and heel of the hand. **Open: which Cael.** |

## Picture (from the bible)

| Decision | Choice |
| --- | --- |
| Korvenia, the Lover | 85 mm, her in the left third; the brass horn enters from the right just below her lips; a low oil lamp warms her cheek; the eclipse puts a fine violet edge on the braids. Silver-threaded braids, pleated ivory neck, one plain gold band with the nick at the top. |
| Solforiz, the Actor | 100 mm, cutting into the forehead, the left half of the frame an empty wing; brass footlights from below; red velvet takes the spill. One broken stroke of ivory greasepaint under the right eye, never repaired; ash linen high on the throat; the playbook aged at the fold. |
| Aethelgard, Cael | A level 65 mm portrait; a vertical edge of smoked glass near the lens at frame right steals one reflected eye; cold dusk on the dent in the shoulder plate. Bare head, cinder cloak, damp hair; linen at the right wrist and heel of the hand, fingers free; the crown on folded wool within reach, never worn. |
| KWIND-15, Sisyphus | A locked 75 mm square to the face, both eyes in focus, eyeline just below the lens; one soft green source under the glass, an amber pinprick in each pupil. Worn graphite collar, close crop, copper grid behind; three faders and a fourth for the microphone; a brass key worn smooth. Shots 01 and 25 share one master framing. |
| Lettering | "Breathe. Begin." (shot 06) and the receiver's two lines, LOOPBACK / NO EXTERNAL RESPONSE (shot 24), are set here as precise lettering in the finish (bible, page 15), not drawn by the model. |
| Shot 25 | Generate 01:45–01:55, then continue that clip to 02:00 by video-to-video (bible). Cinema Studio 4.0 offers a `video_extension` mode for this. |

## Sound (from the bible)

| Decision | Choice |
| --- | --- |
| The score | 96 BPM, 4/4, 48 bars (exactly 120 s); the phrase D4, A4, E4, with beat four left for a live A3; one beat is 15 frames. The Lover's live low A at 01:11:21, Sisyphus's at 01:56:21. Each room's part as the bible gives it (`SCREENPLAY.md`, page 14). **Proposed:** build it in code to the frame, as TWELVE's score was, unless the round's rules require Higgsfield audio. |
| Voices | Recorded separately (bible): the man on the records at three ages (one performer), the Lover's held note, the Prompter, the Attendant, Cael, the Actor, the house laugh, Sisyphus's hum and last breath. **Open: who voices them.** |
| The model's sound | A guide track only; effects and room tone are rebuilt here (the author's standing taste). |

## Budget

| Decision | Choice |
| --- | --- |
| Balance | 185.83 credits on 15 December 2026 (private workspace, ultra plan). |
| Quotes, 15 December | Nothing sent; `estimate_video_cost` only. Cinema Studio 4.0, `omni_reference`, 21:9, 10 s: 30 credits at 480p, 70 at 720p. Seedance 2.5 at 480p, 10 s: 30. So about 3 credits a second at 480p and 7 at 720p (HappyWan Prime 720p was 3 a second on 13 December). |
| What the film needs | 120 s of picture at 3 credits a second is 360 credits before any handle, test or retake, and every insert under 4 s still costs a 4 s minimum. The balance covers about 60 s. **Open: the author's call** (more credits, a shorter cut, or fewer generated seconds). |
