# The D-Word: 2D cel animation from video models

Case file for `ai-film.md` (read that first). What *The D-Word: Employee of Eternity* taught, with the tools and numbers, so the next 2D film starts where this one ended.

*The D-Word: Employee of Eternity* (`ai-film/d-word/`, 1–2 December 2026): an 8:44 adult comedy in 2D cel animation, a 30 s intro, fourteen scene takes of about 30 s, a title card and a 70 s credit roll. The author made the fourteen takes in CapCut from packages written here; Claude made the test, intro and title card on MAGI-2 and redrew a few cuts there; everything else is free code. Record: `STATUS.md`, `design/DECISIONS.md`, each package's take log. Paths are under `ai-film/d-word/`.

## Planning

- **The bible** (`design/BIBLE.md`): the look in the author's designs (dark-brown line, flat colour with soft cel shading, painted backgrounds in warm mauves, browns and reds); **one painted light plan for every take**, written before any prompt (ceiling panels the key, lava a red-orange rim, lamps, monitors and phones small sources; only the machines' red lights change); composition rules (nobody looks out at the viewer; from Act IV hold on Stan after everyone leaves; early layouts repeated with a changed meaning). Loneliness comes from staging, not the grade: "Don't suddenly desaturate everything."
- **The voice bible** (`design/VOICE_BIBLE.md`): immutable Voice DNA per character and a **line book numbered L01–L62**, each line tied to its take. Lines written here are marked "(proposed)" until the author approves; an unapproved line stays out of the take (take 1 played its proposed lines as wordless chatter).
- **The take plan** (`design/TAKES.md`): fourteen takes, each one 30 s generation holding a whole scene with its cuts inside, so "a scene plays whole, lines on screen, at its own pace"; columns take, film time, place, action, lines (L##), references (3 to 10).
- **One package per take** (`prompts/K##_<name>.md`): the dialogue word for word with L numbers, "each said once, in this order"; "Choices of mine, for the author to overrule"; references in @Image order; settings (`CapCut · 16:9 · 30 s · sound on`) and the free work planned after; **"What CapCut got wrong before, named in the prompt"** (every take's faults become later negatives: Ron's animal muzzle, a Stan–Gary mix, black nails, anyone drawn twice); the filter risk; "Inspiration for each cut (study only, never attached)", where the StillsLab and FrameThrower frames enter; the prompt on `.claude/skills/cines-engine/assets/ai-film/auteur-video-prompt-2d.md`; the take log. Each opens "straight on from" the last take's last frame.
- **One short test first:** `prompts/tests/T01` (8 s, MAGI-2, 20 credits) proved the style, two characters on model and four lines in lip sync. T02 (the swear) and T03 (the finger) were never needed: both passed, unbleeped, in real takes.

## References

- `refs/`: `C##` characters (C00 lineup, C01–C06 sheets, C07 clerks, C08 Stan's acting poses), `E##` places, `P##` props, `X01` title art; originals in `refs/sheets_as_sent/`.
- **Cleaned of labels, free:** `tools/clean_sheet_labels.py <in_dir> <out_dir>` fills titles and captions (small dark marks on almost-plain paper) with the paper colour, so the model is not shown words to copy; prop writing (poster, plaques, badge, screens) stays. The cleaned set went to a Drive folder for the author to attach in CapCut.
- **Read sheets for traps:** C08 draws a laptop and a gold cup where the film has a monitor and a horned-skull trophy (both put in the negatives); C07's first clerk is green like Stan (clerks kept small and away from him).
- **The film's own frames become references** where takes drew a place unlike its sheet: `E07`, `E08`, `E10` are the last frames of takes 9, 11 and 12, `E09` take 2's drawer insert, replacing `E06` "for the corner as the film has drawn it". A model addition that kept returning (a real skull on Stan's desk) stayed for continuity.

## References per take: StillsLab and FrameThrower

How to use both tools: `research.md`. On this film: the author's StillsLab galleries and scene table (1 December, "dont forget"): *Paperman* for corporate framing, *Fantastic Mr. Fox* for deadpan and blocking, *Perfect Blue* for isolation, *Arcane* for restrained faces, the *Spider-Verse* films for comic timing and framing, *Your Name* for the phone, *Totoro* for stillness. Most galleries were looked at whole (Arcane 890 of 1,825 frames), picks were chosen per take, and what is *not* taken was said (Hell stays bright whatever Stan feels; not Paperman's black and white, not Perfect Blue's darkness). FrameThrower's animation library gave movement and acting per beat (Hozuki's Coolheadedness, Heaven's Design Team; the author's Western TV references, BoJack Horseman, Archer, Inside Job and Helluva Boss, were not in it, so the nearest titles were named as nearest and weak searches written down as weak). Each `prompts/K##_*.md` carries `| Cut | StillsLab | FrameThrower (animation library) |`: the gallery and frame with what it does ("Fantastic Mr. Fox 17 (a toothy grin held too long, the eyes not joining in)"), and the title, episode, caption and View link with the search's "all results" grid. Picks made from captions alone (K06, when the image host refused) are marked "open the links before relying on any one of them". Files: `design/REFERENCES_STILLSLAB.md`, `design/REFERENCES_FRAMETHROWER.md`, `design/BIBLE.md` (early compositions repeated with a changed meaning).

## Who made what, and what it cost

| Picture | Made by | Higgsfield credits |
| --- | --- | --- |
| Fourteen scene takes (take 2 twice) | the author in CapCut, references in the package's order (K01 says "CapCut/Seedance"; the model is not otherwise recorded) | none (CapCut's free credits) |
| T01 test, 8 s, three references | MAGI-2 | 20 |
| Intro picture, 20 s, ten references, seven cuts | MAGI-2 | 50 |
| Animated title card, 4 s, `X01` as first frame | MAGI-2 | 10 |
| Take 2: three cuts redrawn on model (Runs C, D, F; E failed) | MAGI-2 | 45 |
| Take 3: both wides, one frame each mended by an image edit (GPT Image 2.6, high, 2k, 2 credits), then MAGI-2 first-frame 4 s and 7 s | GPT Image + MAGI-2 | 31.5 |

156.5 credits on picture (balance 1,015.34 → 858.84), each after the author's Go. Paid redraws only for what had to be drawn again (an off-model cast, a Stan–Gary figure, Karen twice); 87.5 credits of take-2 packages went unrun because the author re-rolled in CapCut for free. Take 7's paid-only faults (hands through each other, dark nails, a startled reaction, a second table) were shown as stills (`out/checks/K07_err*.png`) with advice to accept; the author: "Proceed".

## Intake of a take

CapCut takes arrive 1280×720, 24 fps, 30.04 s (721 frames). Logged before any fix:

1. **Words:** Whisper small per cut with word times, base as a second opinion. It invents "Thank you for watching" over near-silence: settle doubts on the signal (voicing, level, each speaker's pitch) or ask for a listen.
2. **Cuts** from 64×36 thumbnails (mean change over about 22), against the plan.
3. **Every character** at full size and 2–3× per cut against the sheets: hair, horns and tips, tails, nails, teeth, glasses, lanyards, eyes; nobody twice; no clerk that reads as a principal.
4. **Writing, props, sound:** garbled letters, doubled props, banned music (take 7's C-major bed, found from its spectral lines).
5. The last frame saved (`out/frames/K##_last_frame.png`) for the next package.

**An independent second check of the cel output** found what the first missed in takes 6–12: looks out at the viewer (6, 8, 11, 12), fangs (6, 11), marks the cel pass itself inked (cork grain as dashes, an underscore on a nameplate), a snatch that did not read and a second table (7).

## The free fixes, in order

`tools/fix_k##.py` on the CapCut take → watermark out → `tools/cel_look.py IN OUT --full --no-grade` → second check → fixes on the cel output, worked out once per drawing and laid on both frames of its hold so the twos stand (`fix_k06.py`, `fix_k07_v2.py`, `fix_k08_v2.py`). In-betweens yuv444p; every version kept (`K04_cel.mp4`, `_v2`, `_v3`).

**Watermark** ("CapCut AI", top left):
- `tools/remove_watermark.py IN OUT 0 0 0.16 0.07 --grow 2 --pix-fmt yuv444p`: the mask is what stays sharp in the median of the frames' edges in that box, the letters' counters filled (left out, each became a dark dot), grown 2 px; OpenCV inpainting; about 3,150 px. It smudges where the mark crosses a drawn edge.
- Where that showed, **un-blend**: seen = picture × (1 − a) + white × a (a < 0 in the dark halo), the picture recovered from each cut's held background (`fix_k05.py clean`; `tools/clean_mark.py` on takes 8 and 9), each pixel limited to what the mark could have moved (an unlimited tidy erased faint thin lines).
- The clean fix, never tried: a CapCut export without the mark.

**The cel pass** (`tools/cel_look.py`; the author: "try to make T01 more hand drawing like cel... You can remove some frames etc and draw on it"):
- **Strict twos:** re-timed by picture time to 24 fps (MAGI-2's 25 too), each drawing held exactly two frames, restarting at every cut (mean grey change over 20 at 320×180), taken from the middle of its hold so mouths keep up; sound untouched. Fast action the cut finder splits falls to ones.
- **Fills:** bilateral filter (7, 14, 5). **Ink:** drawn lines (L under 72 and 16 below their 11 px neighbourhood, pieces of 60 px or more, dilated 2×2) inked again in the sheets' dark brown (RGB 38, 24, 28) at 0.9.
- **`--full`** (every take): the whole frame redrawn on twos, but where the source changed by under 8 (Lab, largest channel) since the drawing on screen, that drawing stays (mask opened 3×3, grown 7×7, feathered 9×9), so still areas are dead still. libx264 crf 14, preset slow, `-sws_flags bicubic+accurate_rnd+full_chroma_int`.
- **`--layers SPEC.json --twos`** (T01, the intro; `tools/I00_layers.json`): one still plate per cut (the cut's median, inked once), each character a cel over it, boil (0.8 px) on new cels only. Not for takes: a character who never leaves his place is mixed into the median (wall showed through Gary's face).
- **Set aside:** T01's first pass on twos and threes with painted backgrounds (`--paint-bg`); boil on held cels ("it's flicking... Not smooth"); the "now" grade (saturation ×1.28, gamma 0.86, a quarter of the mauve cast out), chosen on T01, later dropped; flat shading afterwards (`tools/toon_shade.py`), which broke faces into islands and turned eye whites blue: the flat look must be in the drawing the model is given.

**Colour: the takes keep their own.** On take 2 the author said "I prefer the original color". `--no-grade` matches each cut back to the take with per-channel gains (clipped 0.9–1.1) measured through the same final encode. Found then: every OpenCV-to-yuv420p re-encode in the tools darkened the picture about 2 L, three times over on take 2 (the recorded cause is that conversion). Fixed in every tool by yuv444p in-betweens and accurate conversion (commit `e1a06e00`); take 2 now within L −0.9 of the CapCut take, the intro and take 1 rebuilt. It recurred in take 6's fix pass (1.1–1.4 code values darker in Y): `tools/unbias_k06.py` removes each frame's median difference per plane and keeps the local fixes.

**Never re-run the cel pass for a small fix.** Fed input that differed only by encode noise, it flipped ink across a whole wide (about 1,800 px a frame). Take 4's last round laid the fixed pixels into the existing cel file in YUV, re-encoded frames 0–80 only and copied the rest packet for packet once the SPS/PPS matched (`fix_k04.py --splice-clerk`).

**Per-take fixes** (each tool's header has its measurements):

| Fault | Fix | Tool |
| --- | --- | --- |
| Stan's horns cream (intro) | cream touching the top of a search box mapped to the sheet's dark horn, shading kept | `recolour_horns.py` |
| A counter garbled, counting up | digits redrawn in Inter Display ExtraBold fitted to the model's own 024, down on twos to 000 | `fix_counter.py` |
| Stan cheering where he must not move | his frame-0 drawing held in his zone, falling papers let through | `fix_k04.py` |
| Green clerks that read as Stan | hue to the floor clerks' tan or a muted red-brown (a pale tone read as Gary) | `fix_k04.py`, `fix_k09.py` |
| Stray nameplate, sign letters, a red shape; a wrong clock hand | filled from their surroundings; the hand redrawn on the take's own ticks | `fix_k04.py`, `fix_k05.py`, `fix_k12.py` |
| A four-frame flash of another layout; a peg drawn twice | the cut's first drawing; `P02`'s empty hole drawn | `fix_k07.py`, `fix_k07_v2.py` |
| Karen dissolving as she exits; her tail swinging in a still look | her last whole drawing slid on at her pace (21 px a drawing); the tail held | `fix_k08.py`, `fix_k08_v2.py` |
| Looks out at the viewer; fangs | irises moved toward the other character in every drawing; teeth repainted (takes 6, 8; 11's and 12's logged, not recorded as fixed) | `fix_k06.py`, `fix_k08_v2.py` |
| Phone ghost thumbs, wrong clock, "Sun Men"; a name typed as "Stanni"; badges "GOↄ", "BCLC"; plaque letters | the take's own clean drawings of a held screen; `P06`'s mark and `P07`'s lettering laid in, riding the drawer (SIFT) | `fix_k10.py`, `fix_k11.py`, `fix_k12.py` |
| Stray tails | a clean plate of the held background over the tail's colours | `paint_out_tail.py`, `fix_k11.py` |

**Splices.** `tools/splice_takes.py SPEC.json OUT --pix-fmt yuv444p` lays cuts from another take or a redraw into a base take (`at`, `src`, `frames`; `"src_fps": 25` picks MAGI-2 frames by time), sound from base or source with 0.06 s equal-power crossfades, `base_tail` letting the base's sound die away. Take 2 is three splices (`tools/K02_splice.json`; the author: "I prefer the drawer... Of the first", and of its chatting cut, "This is wrong unlike the other that got the characters wrong"); take 3 two (`tools/K03_splice.json`; "Redraw both wides: 31.5"). Redraws keep the base take's sound: MAGI-2's held stray voices.

## Title card and credits

- **The intro** (`prompts/I00_intro.md`; "Generate the intro like this and the duration will be 30s") follows the author's own teaser: one cut per character on the song's lines, the floor, the animated title, then "Created by" and "Written and Directed by / Osita Miles" in cream on dark red (`tools/assemble_intro.py`). Its looks out at the viewer are the film's only ones, because the teaser has them.
- **The title card** (`prompts/I01_title-card.md`): `X01` as MAGI-2's first frame, "Title lands, then still" (a squash-and-stretch drop settled by 0.8 s, the city behind alive); the lettering held, so the planned mend (the art's lettering laid back over) was not needed.
- **End credits** (`tools/make_end_credits.py`): the title art 4.0 s, then a 70.0 s roll in the intro's Inter fonts, cream and brass on deep plum, with character stills from the takes; silent, scored at assembly; to the author's credits standard (`ai-film.md` §8).

## Assembly and the cuts

- `tools/merge_parts.py OUT parts…`: parts to 1920×1080 (Lanczos, in YUV), 24 fps, straight cuts, each part's sound to −16 LUFS by gain (a fast limiter only where it would clip; `loudnorm` lifted take 2's chatter into words), 15 ms fades; one encode, libx264 crf 14, preset slow.
- `tools/assemble_film.py edit/cut_final.json OUT`: the film from a cut file (candidate files per part, the newest that opens; `"status": "pending"` and a black placeholder until the last takes come), each part encoded once into a cache and joined by `concat -c copy`.
- **The finals by stream copy:** intro and takes 1–12 as one merge; takes 13–14 and the credits encoded at the merge's exact x264 settings (identical SPS/PPS); concat demuxer, `-c copy` (`out/cuts/parts/list_v4.txt`); the sound from `tools/final_fast.py --audio-only`, muxed on.
- **v1**: the whole film, 524.4 s, some take fixes not yet in. **v2:** the same picture, the takes' own effects and background voices lowered between lines so the music leads (the author: they fought it, "especially the part whereby Stan is lonely"; `tools/shape_bed.py`). **v3:** 42 lines re-voiced, the fixed takes folded in (K01 v2, K04 v3, K06 v3, K07 v2, K08 v2, K09 v3, K12). **v4, the film** (`out/cuts/D-WORD_final_v4_old-voices.mp4`): "This new voices are bad... Pls I prefer the old"; the takes' voices back, the picture fixes kept.

## Sound

The takes' own CapCut voices are the film's voices (v4). The Lyria theme (with lyrics) carries the intro, cut bar-exact; the score cues A and B (Acts IV–VI and the credits) are written in Python (`tools/score_compose.py`) and played by TWELVE's sampler (`../twelve/tools/score_render.py`); eight stings after the last lines of five takes are free (fluidsynth with FluidR3_GM, and cuts from the theme; `audio/stings/STINGS.md`); the announcer through a PA speaker made in code (`tools/pa_voice.py`), the takes' beds lowered between lines so the music leads (`tools/shape_bed.py`), in the finals the music ducked by a sidechain compressor keyed on the dialogue's speech band (`tools/final_fast.py`: threshold 0.04, ratio 20, attack 300 ms, release 1500 ms, a limiter at 0.84; how deep it went was not measured). The designed envelope, 25 dB under lines and 17 dB between them, is in `tools/assemble_film.py` and was used only for the music preview. Commands and numbers: `sound.md` §12 and §13.

## MAGI-2 on a 2D film (adds to `ai-film/MAGI2.md`)

- At 16:9: 1920×1080, 25 fps, a few frames over the asked length (20 s gave 20.24).
- **Reference images without a first frame work in 2D** (`MAGI2.md`'s table, written on The Weight of Heaven, has them as not sent on that film): T01 (three) spoke four lines word for word in sync, on model; the intro (ten) put six cut points within 0.12 s of the written times. Faults: a layout not as asked, a fang, Stan's horns cream and a lanyard, a stray voice, the floor wide almost still.
- **A video reference with the sheets**, to redraw a CapCut cut on model: Run C held; Run E, the same route, kept the reference's off-model cast.
- **A first frame assembled here from on-model pieces** (Run F: Run C's last drawing with `P07`'s trophy cut in) held faces where the video reference lost them; take 3 did the same from an image-edited frame.

## Mistakes not to repeat

| Mistake | Next time |
| --- | --- |
| The "now" grade on the intro and take 1 before the author saw the takes' own colours | Keep the takes' colours; offer a grade as stills side by side |
| Re-encodes darkening about 2 L each, unseen until the author saw take 2; again in take 6's fix | yuv444p between tools, accurate conversion, mean L, a, b against the input after every tool |
| Boil on held drawings: flicker | No boil on a hold; measure flicker against the source |
| Flat shading added afterwards | Put the look in the reference frame |
| Re-running the cel pass for a local fix | Fix the cel output per drawing, or splice the pixels in and stream-copy the rest |
| Inpainting across drawn edges; then a tidy that erased faint lines | Ask for an unmarked export; else un-blend, limited to what the mark could change; check thin lines at 3–8× |
| A clerk recoloured into another principal's palette | The background clerks' tone, checked against every principal in the layout |
| First checks missed eyes, teeth, nails and the cel pass's own marks | An independent second check of the cel output, with that list |
| A paid video-reference redraw kept the off-model cast | First-frame mode from an on-model drawing made here |
| "Indistinct chatter" still gave clear words (take 1) | Whisper over all chatter; muffle words free (`tools/fix_k01_chatter.py`) |
| Takes 13 and 14 went into the final after a quick clean, with no take log | Log every take, even against a deadline, and say what was not checked |
| 42 lines re-voiced on measurements, delivered unheard | One line, old beside new, to the author before any batch |

**Next time:** the chain above, in order, from bible to credits; nothing paid that a free fix can reach.
