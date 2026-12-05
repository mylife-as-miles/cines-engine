# The Weight of Heaven: a live-action AI film, take by take

Case file for `ai-film.md` (read that first). Numbers in brackets are rows of the film's own `ai-film/the-weight-of-heaven/LESSONS.md`, where each lesson has its evidence.

*The Weight of Heaven* (`ai-film/the-weight-of-heaven/`) is the author's live-action AI film from their own screenplay and Visual Bible: planned at 6:40, 2.39:1, made 25 to 30 November 2026, on hold since. `LESSONS.md` holds 274 numbered lessons (cited below in brackets), the critics' standard and two composition studies; `design/DECISIONS.md` holds every ruling of the author's, dated. This part covers the picture: sound and score are in `sound.md`, reference research (StillsLab, the composition studies) in `research.md` and `ai-film.md` §3b, MAGI-2 in `ai-film/MAGI2.md`.

## Workflow as practised

**Before any video**: the script numbered by `tools/parse_script.py`, 42 beats (`design/BEATS.md`) and 26 generations Q01–Q26 (`design/SHOTS.md`), as *My Name Is Oren* did; then the whole reference set, locked in one day: 64 images in `refs/` (13 locations, 20 props, 6 ships, 12 character sheets, 7 supporting, 6 crowds), one candidate each once the author asked for one, prompts and verdicts in `prompts/refs/`, about $10.89. `tools/env_prompts.py`, `prop_prompts.py` and `char_prompts.py` fill the templates with the film's blocks. With no actors, each principal was first cast as an original person in a casting still, and the sheet made from that still.

**The approval package, for every paid step** (the author's rule, 25 November: nothing is generated until they have seen everything and said Go; mature form in `prompts/Q13.md`, `Q15.md`):
- `prompts/Qnn.md`: a shot table (time, composition, picture, line, what else is alive); a geography line and one light plan; the steps with model and quote; frames studied; "What no take has returned yet"; sound; "What the independent review changed"; "Against the critics' standard"; "Decided here, for the author to overrule"; "Known risks"; then the take log.
- The prompt as it will be sent, `prompts/sent/Qnn_vN.txt`: the author's AUTEUR VIDEO PROMPT, every section.
- Board `design/boards/Qnn_board.jpg` (`tools/board_qnn.py`) and animatic `out/review/Qnn_animatic.mp4` (`tools/animatic_qnn.py`): sketches, or the film's own set-up frames run forward and back with mouths closed; lines in a band under the picture, never on it.
- The references in @Image order on one sheet, `design/boards/Qnn_refs.jpg` (`tools/refs_board.py`); the exact call; the quote and a balance reading.
- A cold independent review before the author sees it (`edit/reviews/Qnn_v1_prompt_review.md`), given the prompt, the references at full size, the lessons and earlier takes; verdict send, send after changes, or do not send. Nearly every one found blockers that were free to fix [75, 164].

A Go covers only the package shown; if it changes, show it again [112]. A message repeated after a restart is not a second Go: read the service's job list first [208]. Build the board and animatic yourself; hand out only independent, checkable jobs (a grade, a sound library, a review) and check a delegated build within minutes [36]. Make a scene's joining shot first, and show every new shot in place after the film's last shot, never bare [225].

**Previs is for the author only.** The Oren board (`tools/board/board.html`, `animatic.js`, `CLEAN=1` for a block-out) went to Q02 and Q03 as a reference video and the takes copied its centred frames and flat light: "Pls don't do that again", "Only use image references" [38]. Words alone still drift; the answer is sharper words and better images [17]. The board is still where staging is tested, and its physics must be right, because the take obeys what the author approved there: Q02A's basket flew to head height and turned over because the block-out drew it so ("not natural and not real physics"). Build motion from mechanics: a cause (her toe catches her hem), a ballistic path under one stated gravity (Orison's slow fall, about 1 m/s²), a contact where the object really is, follow-through, and a reaction 0.3 to 0.5 s later; distances in metres [26].

**One candidate, one take, 480p, sound on.** Nothing is completed to 1080p; MAGI-2 alone renders 1080p, on "Use Magi 2..1080". A take made silent without asking was bought twice ("Why silent") [25]. Anything the model has not yet returned on the film is bought alone first, 4 to 6 s: a new hand action cost $1.10 alone against $4.63 inside its scene [146, 170].

**Route and prices.** fal to 28 November, `tools/fal_run.py` (`bytedance/seedance-2.5/us/reference-to-video`, task `reference`, 21:9, `draft=true`, sound on; images in order are @Image 1, 2...): $0.2205 a second at 480p ($0.473 at 720p, $1.164 at 1080p); a reference video is billed for its seconds too [23]. On 29 November fal answered "Exhausted balance"; nothing was retried and no other service tried until the author said "Now use higgsfield instead" [200]. There: `seedance_2_5`, `omni_reference`, 480p, `draft: true`, 21:9, sound on, `image_references` in order (`media_upload`, PUT, `media_confirm`); the same prompt returned the same quality [201, 204]. Quoted 3 credits a second; plan on about 4.7 [207]. Seedream 5.0 Pro stills (2.5) and MAGI-2 (2.5 a second) matched their quotes when nothing else was spending. Other sessions spend on the account: give the quote with readings before and after, and read `show_generations` (size 1 or 2, `only_completed: false`) when the balance surprises [202, 240, 251]. Totals: about $102.45 on fal, about 267 credits quoted on Higgsfield. The author's Gemini key, used for listening checks, has a monthly cap [181]: check words free with `tools/hear.py` (local Whisper), take by take, and over a joined file from the first voice; `openai/whisper-small` before believing a doubtful word [182, 193, 271].

**Take logs**, under each package: the author's words of approval; job id, seed, length, images, quote and balance; `out/takes/Qnn_tN.mp4`, `out/jobs/Qnn_tN.json`; an "Asked | Came back" table (words by transcript, cuts against plan, faces beside the film's frames, which half of the frame and facing which way, camera drift in pixels, pitch); a plain verdict. A cold viewer who can retell the story is necessary, not sufficient: set the take's frames beside the director's frames it claims to follow [37, 40]. When one fault is found, look for its twin [233]. `refs/crops/` holds crops as attached, `refs/frames/` first and set-up frames cut from takes, `refs/relit/` relit references.

**Cuts.** `I_bell_v1`–`v9`, then `film_v10`–`v32`, each its own script `tools/combine_film_vNN.py` (run with `/root/leonxlnx/earshot/.venv/bin/python`) writing `out/review/film_vNN.mp4`, `edit/film_vNN.edl.json` and `edit/film_vNN.md` (what changed, what was checked, what is open). Each copies the last cut's picture stream and changes only what is named, so any old cut can come back (v25 restored v22). An open choice is built both ways (v30–v32, strings A and B).

**Where it stands.** Cut v32 is 5:15.2 (Q01–Q14). Q15's three takes are made; the author rejected its wide and paused the film (`out/review/film_so_far_with_Q15.mp4`). A drawn-style test was refused ("No not like this....") and is not part of the film (`prompts/refs/STYLE_TEST.md`). Q16–Q26 are not made. Takes, renders and job records live only in the ignored `out/` (8.1 GB on the machine that made them): a fresh clone has none, and the ids in the take logs are the way back (how long fal keeps results is not known). To resume, read the last rows of `DECISIONS.md`, Q15's verdict, `edit/film_v32.md`, `LESSONS.md` from 147, and `MAGI2.md`. Commit and push before every stop, say every few steps what is being done, and check any summary written from memory against the records before pushing it [131, 258].

## Prompting rules learned (Seedance 2.5 unless marked)

**Timing**
- An action needs its own time, at least a bar (about 3 s), written as start state and end state with times [1: "the chains fall slack" in 2.9 s came back still].
- The last shot is squeezed: climax early in its shot, end on a cheap quiet tail, no line the scene cannot lose in it [3, 16, 113: asked 3.2 s, got 0.54; 144].
- A start-frame opening lingers (6.7 s for 5.7; 6.9 for 2.9): give it nothing to do, trim it [4, 11]. Never reopen on the previous sequence's last shot [21].
- A pause asked in words is taken long (2.9 s): give it seconds or leave it to the edit [96]. A line written for a take's first shot starts at once (asked at 0.8 s, came at 0.1): put a scene's first line in its second shot [107].
- Give the busiest shot the fewest words and the most time, or its own take: the frontal run from the dust, with the fewest instructions per second, was the best shot below Orison at first try [44, 53]. Where a shot stands decides more than its set-up: one that lost its words as the last shot of a 25 s take held three phrases as the first shot of a 13 s one [187].
- The model keeps its own clock: it cuts about 0.7 s after the last word; first words come 0.5 to 2.6 s after a cut; "one breath" is 1.4 to 2.1 s. Make interruptions in the edit [195].
- Budget lines from measurement (2.6 to 2.9 words a second, syllables counted, a breath before); a new voice gets two spare seconds; a cue is something seen, not a time stamp [70, 74, 129, 265].
- Count repeated actions in frames; board, animatic and prompt carry the same numbers [129, 211: "nine lids by 4 s" was fifteen times walking pace].

**Staging and camera**
- A move needs direction, distance and what slides past ("a slow drift" came back locked off) [5]. Say who faces camera and what is in front [6]; name where a crowd stands [7].
- Two consecutive shots of one framing merge: change size or angle [15].
- Place each person once: described in [CAM] and again in [BLOCK], he was drawn twice [45].
- A lock that matters to a frame goes in that shot's [CAM], not only the global locks [46].
- Words give side and size, not position: "beside the door" came back centred in it; draw and attach what must be off-centre [108, 145].
- Tie a fixed camera to the picture: "the opening's edge keeps its place behind his ear" held to a pixel; "planted" crept 31 px [267, 270].
- An image model fills every opening with a view: say what is seen through each door, or have none [132]. A dim face goes beside a bright opening, not before it [269].
- Light can change inside a shot when each reference is named for its part of it [145].
- Depth before symmetry: Q15's wide, square on, far, centred, people in a row, measured perfect and read as "just toy" [272].
- An eye-level master makes a plain shot. For an aerial or any camera unlike the reference's, make a still for that camera with the moving subject in it, then ask the take only to move what is there [118, 124, 125]. For people, use the approved sheets and locations: made-up first frames gave the take their flat light ("But why didn't you [use] the reference instead!? Cause this looks bad...") [136, 137].

**References and scale**
- The reference beats the words on size and kind; people set scale; a held thing is drawn at the holders' size (a door-sized hammer came back a sledgehammer twice; a forty-foot wheel, twenty) [2, 12, 20, 257].
- The smallest recognisable thing sets a view's scale: "lines of men too small to see" came back as six people 30 px tall [235].
- Whatever an attached image shows comes back: open each at full size, list what is in it, crop to the one thing; asking the model to ignore the rest fails [105, 111, 115, 234, 264].
- Prop sheets: one view, labels off, the view the sheet's own brief describes; writing softened (`tools/soften_warrant_writing.py`) [196, 210].
- The state a reference shows beats the words, capitals or not: edit the reference into the state first, one change per edit, then measure what else the edit changed [213, 214, 223, 236].
- The take takes its light from the plate: relight a flat reference (`tools/relight_ref.py`); write exposure as a decision; measure which side each reference face is lit from and write the light as the frames have it [41, 44, 179].
- Crop a place reference at the size and height it has behind the head [263, 268].
- A frame from an earlier take brings its set-up and faces back, but is copied whole: attach it only when the shot is that shot again [94, 105, 187].
- Run the action through the first frame and look at every edge it will cross [243]. Count what a reference shows before a line depends on it; a row cut by the frame's edge comes back completed [197, 205].
- References: seven is the most that held; the talk method held with five; eight plus a first frame lost every line [146, 163].
- Write "the view of @Image N" from the image, and a take's prompt from its still as it came back [124, 185].

**Performance and speech**
- A face beside a page looks at the page: hands below the chin, or name where the eyes are [13].
- A listener's mouth stays shut when the prompt says whose voice it is and where it comes from [95, 106]. Give the hard word to the listener: it lands on them, and comes off a visible mouth [71].
- A close shot from a sheet comes back in the sheet's stance: write it so, and design the wide's last pose to cut with it [266]. A Voice DNA paragraph describes a sound, not a habit, and does not set pitch: two voices of one sex came back within a semitone [72, 80, 97].
- Talk that came back word for word six takes running: four phrases a take, set-ups from the film's frames, each phrase with its seconds, every line on its speaker, nothing in the directions that could be said aloud [163, 178, 189, 204]. Show the author the speaker's take before laying a line over someone else [169].
- Actions come back bigger: give an upper limit as well as a size; a fall completes itself, so cut before it or write another ending [135, 137].
- Contact: say in picture terms where the moving thing stops ("a hand's breadth above the paper; the palm never comes lower") and give it an exit [171, 203].
- Say what is seen, not what must not happen: "we see only the back of his head, his left ear and the line of his cheek", not "he does not turn" [242].

**Words, text and props**
- Words draw: "mirror" mirrored her face, "a slab" was a block; "rings", "floats", "a machine", "signal", "count", "weir", "gates" all have pictures. Read every noun and verb; keep the scene intent unstageable [48, 52, 73].
- A named light source is drawn (a wire-caged lantern for the film's brass lamp): write "warm light from the right", or attach the film's lamp [206].
- An invented sentence is built from the prompt's own words: search the prompt for each word of the lines and reword hits outside them [144, 198].
- Read each kept line against what was cut round it: a trim can leave an answer or a coined word hanging [138, 186]. Spell invented names one way [109].
- Write a process's before and after plainly (the wax pool, the ring pressed, lifted clean, the mark left) [14].

**Sound in takes** (method in `sound.md`): keep it on. The model lays a drone and music whatever the prompt says, and with nobody speaking it read the AUDIO DESIGN aloud: write a silent take's sound as short lists of sounds [8, 79, 114, 166, 188].

**Model behaviour**
- A still landscape first frame comes back still: life needs something that travels and no "exactly this image" lock [134]. "Trembling" gives nothing: state a small motion's size [78].
- A first frame is obeyed faults and all, so it must be photographable [51]; it is matched in look, not pixel (17 px off): register before any match [88, 152].
- Some takes hold one frame in four: put a flow midpoint into the jump; never drop the hold [155].
- Seedance 480p 21:9 returns 992 × 432 at 24 fps; MAGI-2, 2206 × 946 at 25.
- When a take is wrong, name what in the request caused it before changing the method [222]; a new model does not retire the lessons about method [209].
- Read each prompt against `assets/ai-film/auteur-video-prompt.md` section by section, for what each is for. FINAL STATE is the feeling left behind, not the last picture: it was hollow for about thirty prompts before the author asked "Are you still using this my prompt!?" [39, 274].

## References on this film

"Villeneuve for the camera, Cameron for the storytelling", from the Visual Bible (the author, 25 November): a human anchor, the held wide, designed frames, soft natural sources; every impossible thing built on a real mechanism, cause then effect. Method only, never a frame. Studied on StillsLab's Villeneuve pages (*Dune*, *Dune: Part Two*, *Blade Runner 2049*, *Arrival*: about 230 frames for Q02, then per package after "Look at arrival and dune frames even blade runners"); a review also used Cameron's *Titanic*. Each package has a table "What recurs in his frames | In Qnn". When Q07's aerials rode along the ground ("look at dune or blade runner in stills"), the study showed what they lacked (haze in layers, emptiness, one big shape, directed light), and a plate was made for each shot's camera [115, 118]. Two composition studies (the Odyssey reel and the Art of Composition reels) are in `LESSONS.md`, "Composition"; how to use them is in `research.md`. FrameThrower was not used on this film. Files: `prompts/Q02.md`–`Q07.md`, `edit/reviews/Q07_reel_critics.md`.

## The critics' standard on this film

On 28 November three critics (light, frame, direction), each with every frame and about 240 frames of the two Dunes, Blade Runner 2049 and Arrival, none seeing the others, scored the yard and the hall 3.5 to 5 of 10 (`edit/reviews/hall_v22_critics.md`). The author: "And pls learn all of this critics cause we will use it in all future scenes". The rules are in `ai-film.md` §5; the full list with its measurements is `LESSONS.md`, "The critics' standard". What §5 leaves out:
- **Light**: exposure targets written in stops and measured on each take; every light source of the scene seen in its wide.
- **Frame**: compose in the generation: the takes are 992 px wide, and a 1.3× push loses four pixels in ten.
- **Cut**: a match cut is generated for the join, then measured (the eye within a few hundredths of the frame, the tilt within a few degrees); no slow motion under about 70 %, and none on limbs or faces.
- **Machine tells**: also a figure whose frame difference is near zero (a still man in a moving shot).

**Use**: every package carries "Against the critics' standard", one line per rule, with the reason for any rule broken on purpose. The faults were mostly in the prompts' own words ("almost square to us") [147], so the words are checked first. It is necessary, not sufficient: Q15's wide met "a frame with size" on paper [272].

**Not for re-cutting.** Cuts v23 and v24 re-cut the hall on the critics' "free fixes"; a score rose from about 4.5 to 6, and the author: "this is just so rushed as if it's a trailer ... I love how the council own part was so natural, so direct ... this is money we are spending here". Cut v25 put the old cut back [161]. A criticised cut stays, and the criticism goes into the next takes; a re-cut is only a second version beside the untouched one. Check each fix against the reference frames and the author's words: one critic's fix was the next one's fault [153].

## Edit and finish on this film

- **Scenes play whole**: each take at its own length and speed, each line on its speaker; the council, made so, was "so damn good" [139, 161]. "I prefer the old version" means restore it exactly, then ask nothing [162]. New ideas go as separate versions [160]; a slowed voice or regraded face only as a sample first ("Pls restore back Hierophant voice"; of a wall fix, "what did you do") [91, 92].
- **Edit before paying**: cut from paid clips first (movement I and Q08 were finished so); before a re-cut, make a sheet of every twelfth frame of every take, used or not [30, 139, 151]. A shot that repeats another can go; say what the story loses [110].
- **Joins**: scenes sharing an image join by a straight cut on it, the object in the same place, the sound cut with the picture; no fade, black card or dissolve ("The transition of the cups should be a cut... Put the positions of the cup in the same place") [86, 93]. Register on matched features; match level and grain measured after encoding [152]. Without a travelling shot, open the new place on its wide [168]. Nothing from an earlier scene goes into a later one unasked [142].
- **Supers** sit on the establishing wide, on its darkest plain part, softly shaded [87].
- **Finish order**: the cut with nothing moving the frame; the grade (per shot, `tools/grade_bell.py`, `grade/README.md`); pushes, shakes, fades; grain once; the 2.39:1 matte (8 rows top and bottom at 992 × 432); sound (`tools/finish_bell.py`) [32]. A grade learned from a shot that exists graded and ungraded is never put on faces outside its fit; on a white film match like for like, not whole-frame statistics [33, 82, 91]. MAGI-2's 25 fps plays frame for frame at 24, 4 % longer.
- **Free fixes first** ("Fix with edit"; "No I mean free edit": code here, not a paid edit mode): `tools/paint_out.py` (a small static thing out of a locked shot) [47]; `paint_out_q14b.py` (out of a moving shot: hold the picture on the rigid thing, and its cut-out is what never changes; fill sky along its bands) [227–232]; `cloud_drift.py`, `cloud_drift_q14a.py` (map where the take is alive over the whole frame, add movement only where dead, add the change not the layer) [98–101, 218–220]; `vfx_q03b_s1.py` (a wrong event rebuilt from the take's clean plate) [54]; `mend_q11_hand.py` (slow only what goes wrong; a hand at rest about a second) [173, 174]; `lamp_q14e.py` (lights on a beat laid in, never generated) [247]; `first_frame_q14c/d/e.py` (mend the still before the take) [244, 248]; `fix_q07_t1.py` (a locked landscape stretched by interpolation; never limbs or faces) [116, 149]; `fog_q07.py`, `haze_q14b.py` (laid-in layers travel) [121]; `fix_q04_t1.py` (skin told by warmth; no mask edge on hair; GrabCut from a drawn outline where colour fails) [81, 90, 133]; `fix_q03a_t2.py` (a set element put back along an edge) [49]; haze makes far look far, as a grade [239]. Editing cannot mend a design or camera position, or make still men move: answer "can you fix it in the edit" shot by shot, yes, partly or no, and show it [122, 226]. Before offering a fix across the film, measure the other shots' cameras: survey first, offer second [102].
- **Verify every edit**: look at the piece alone (cut-out, mask, tracker's find) before rendering on it; enlarge four times at several moments, including where nothing should change; difference two frames for direction of travel; compare with the take side by side at full size [89, 126, 128, 238, 248]. Test the built file; never rebuild one being judged [154]; patch `&&` build [148]; `ffprobe` frames after muxing sound (`-shortest` cut four) [177]. What the author wants gone ends on the last frame showing none of it, checked in the finished file [157].
- **Measure before carrying light or motion into a mend.** Measure whether a light plays on a surface before carrying it there: matching a slowed part's brightness to the picture around it, the take's own moving shadows fooled the match and the hand darkened 4.5 % over a second; the lamp's flare lifts the paper 1.6 % and the skin not at all, so the mend carries it onto the paper only [176]. Measure soft movement such as cloud by finding its shapes again: phase correlation and optical flow both read 0 px for a sky that had moved 78 px; a band-passed patch of the first frame (5 px minus 28 px), searched for in the last, found it [220].
- **Open the design sheet before removing an "artefact"**: the cutter's "stilts" were its landing skids [127].
- **Hands at the cut's framing**: every hand and limb at the framing and push the cut uses, at the start and end of each move; better, compose in the generation and do not push in (the critics' 14a: the takes are 992 px wide, and a 1.3× push cut Serath at the shins).
- **A fresh reviewer after fixes**, who has seen neither the first version nor the reviews: fixes leave marks (a grade box's halo, a blur that made a miniature, a glow that never changed) [123]. A watching model counts only if it tells a known-good and known-bad control apart [175]. Watch every take at speed, and every second frame of each action at full size, before describing it [273].

## Mistakes not to repeat

- 25 Nov: two candidates per prop sheet; a take made silent without asking.
- 25–26 Nov: the previs attached as a block-out video; fal's block-out format sent instead of the author's template.
- 26 Nov: a dissolve and a black card between scenes; a voice slowed, every face regraded, a wall lifted through a mask that ringed a head.
- 26 Nov: a take started on a Go given before review changed the package (the session's check stopped it).
- 27 Nov: new stills in place of approved references for a scene of people (Q08, about $10.67, nothing kept); designed skids painted out; smoke laid in running downward.
- 27 Nov: eight references and several untried things in one 25 s take (every line replaced by one invented sentence).
- 28 Nov: two scenes re-cut on critics' notes, then a multiple-choice reply to "I prefer the old version"; a fall the author had to ask three times to remove.
- 29 Nov: MAGI-2 run between two frames with the same sky ("You just feel like pictures and this moving").
- 30 Nov: Q15's wide designed square and symmetrical, then judged by its numbers; FINAL STATE written as a picture for thirty prompts.

## Where this film differs from `ai-film.md`

- §3 "Say what must not happen": keep the template's [NEGATIVE] lock, but do not rely on it ("No speech", "no drone", "his head up off the ground" all failed); write actions and limits as what is seen [114, 137, 166, 242].
- §3 start and end frames, §3a "STATE OUT ... is the first-frame anchor of the next", §4 chaining: a shot opened on a given frame lingers on it and is matched in look, not pixel; trim it, register it on matched features, and never reopen on the previous sequence's last shot [4, 11, 21, 88, 152].
- §3 camera language: on this film the camera is locked or barely moving (the critics' standard), and a move that is asked for needs direction, distance and what slides past [5].
- §3a matte and §6 conform: this film mattes to 2.39:1 and stays at the takes' size throughout (992 × 432, 24 fps, 48 kHz; bars of 8 rows top and bottom); MAGI-2's 2206 × 946 takes are scaled to the film's height, the sides trimmed.
- §6 edit list: one script per cut, `tools/combine_film_vNN.py`, writing `edit/film_vNN.edl.json` and `edit/film_vNN.md`, not a single `edit/edit.json`.
