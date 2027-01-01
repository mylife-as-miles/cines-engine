# How we make videos

The method behind Osita Miles's documentaries made with Claude, as it stood after two films:

| Film | Length | What it is made of |
| --- | --- | --- |
| [*The Prize That Became a Prison*](../prize-that-became-a-prison/) (version 3.8) | 14:49, 188 shots | Blender sets with matte statue figures, motion graphics, real testimony, photographs and documents |
| [*521 Days Missing*](../521-days-missing/) (second version) | 6:56, 115 shots | Blender places with full-color characters, motion graphics, ten real voices, news pictures, water from the author's film *Watershed* |

Both are 1080p at 24 frames a second. To start a new episode use [the brief and checklist](README.md). What went wrong,
and the rule that came out of each case, is in [MISTAKES.md](MISTAKES.md).

## 1. The order of work

| # | Stage | What comes out | Who decides |
| --- | --- | --- | --- |
| 1 | **Brief** | what, for whom, how long; a two-column decisions table that every later session reads first | the author |
| 2 | **Fact-check** | each claim against its sources; disputed and alleged things marked; suggested wordings | the author, on wordings |
| 3 | **Narrator** | one test line, then every line. The finished takes set the clock of the film | the author, by ear |
| 4 | **Real material** | a catalogue of clips, voices, photographs and records: source, rights, what may be shown | the author |
| 5 | **Direction** | two or three written treatments, judged; one shot plan with an entry for every shot and the narration words it covers | the author |
| 6 | **Look** | still frames of the same three moments in each look | **the author, before any long render** |
| 7 | **Build** | sets, cast, graphics pages, footage cuts, each checked as pictures before it is animated | the author, on characters |
| 8 | **Cut** | an edit list made from the timed narration, so a changed line moves its own shots | |
| 9 | **Sound** | narrator, real voices, music, effects, room tone, one mix measured for loudness | the author, by ear |
| 10 | **Review** | a reviewer that sees only the frames lists faults, worst first; they are fixed and it looks again | |
| 11 | **Deliver** | full HD file, phone copy, description, chapters | the author watches |
| 12 | **Package** | titles and thumbnails, when asked ([handbook section 9](../../.claude/skills/cines-engine/references/claude-youtube.md)) | the author |

Send finished parts as they are ready. A piece the author can watch today is worth more than a whole film described.

## 2. How the helpers are organised

One lead session keeps the decisions table, talks to the author and merges the work. Helpers each own one thing.

- **Builder and critic.** A builder makes a set or a reel; a fresh critic scores the frames against a written bar and
  names at most five faults; the builder fixes. Stop after three rounds, or when two rounds do not improve, and say
  plainly what is still short.
- **A reviewer who knows nothing.** For a whole cut, give a new helper only the frames. Ask what each beat says without
  the words. A reviewer handed the makers' view tends to agree with it.
- **A judge panel** for directions: separate treatments written independently, judges scoring them on retention,
  truthfulness and what can actually be built, then one plan that keeps the best of each.
- **One render at a time.** Renders queue behind a lock. On a four-core machine, two helpers at once is the practical
  limit. A full round of five sets took six to eight hours and several million tokens.
- **Commit source as it is written.** The machine is temporary: its scratch folder can vanish, and a restart stops
  every helper. Anything only there is not saved.

The workflow scripts that ran these rounds are kept in each film's `record/workflows/`.

## 3. Craft: what the films taught

**Pace**
- The reference documentaries hold a shot for about 4 to 5 seconds. An average of 3.4 seconds felt rushed, and 2
  seconds under slow narration felt worse.
- Give each chapter a breath of about 7 seconds, its title over a moving establishing picture, with the sound kept up.
- Do not show the same picture twice. A film that cuts slowly and repeats itself is tiring.

**Camera and picture**
- Something must move. A still with a slow push reads as a still. Use a real camera move in the 3D scene, or footage.
- Do not warp a flat picture with guessed depth: faces stretch. Take the depth from the 3D set itself, or move a
  real camera.
- One visible light source, real places, small quiet type. Glossy floating objects read as an advertisement.
- Check at the size and crop the film uses, on a phone too. Dark rooms vanish on a phone.
- A hand in close-up needs its forearm and a reason to be there.

**Sound**
- About -14 LUFS for YouTube.
- Never speed a narrator up by stretching the audio; the voice changes. Shorten pauses, or use the voice model's own
  speed setting.
- Music enters softly, one piece played through, lower under speech and up in the pauses. It starts with the title
  card, not before it, and lasts as long as the card.
- A real voice carries captions and a sound wave, and whole sentences in their own order.

**Story**
- Open on the most chilling ordinary fact, in the present tense; hold the question; put the title after the hook.
- Plant a line early and pay it near the end.
- Real material carries the middle third: testimony, documents, the actual email, on screens inside the sets.

## 4. Tools

| Job | *The Prize That Became a Prison* | *521 Days Missing* |
| --- | --- | --- |
| 3D | Blender 5.3, driven by Python | the same |
| People | MakeHuman bodies (CC0) finished as matte statues ([`noir-kit`](../noir-kit/)); props from Tripo | Beyond Engine characters with their own hair and sewn clothes (their data stays out of Git) |
| Camera moves | Cycles on rented GPUs for hero shots | a camera moved through each finished still, using the set's own depth (`tools/dolly.py`) |
| Graphics | HTML canvas pages, `draw(t)`, rendered with Playwright | the same, plus 3D graphics pages in real places |
| Narrator | Kokoro `am_michael` (runs locally, free) | the same |
| Music | Lyria | written as code, played with the MuseScore General SoundFont |
| Effects | Stable Audio Small SFX and earshot, made locally | the same |
| Edit, mix, delivery | Python and ffmpeg | the same ([`tools/`](../521-days-missing/tools/)) |

Cloth is the usual trap: a garment made for another body will not sit right, and no amount of patching fixes it. Use
clothes made for the body, or sewing patterns with a cloth solver, and say early if neither is possible.

### Light and surfaces from formulas (1 January 2027)

The author's finds, all read and tried on our own pictures. We take methods and functions, never their pictures; no credits on screen; the notices stand in each production's `gfx/THIRD_PARTY.md`.

| Source | What it gives us | Where it is used |
| --- | --- | --- |
| gokayfem/imprint-chroma (MIT) | Lamps and lit windows that spread a little and stay warm; grain that follows brightness | `never-fiction/edit/halo.py`, `edit/grain.py`, on every drawn shot, never on real photographs or footage |
| gokayfem/glsl-studies (MIT) | Living flame, drops that run, paper that bends and lets light through, twisted yarn, letters pressed into paper, height maps for asphalt, slabs, plaster, brick | `tools/glsl_still.js` draws them here for free |
| gokayfem/shader-skills (MIT) | The functions behind the studies, with explanations: mist, soft shadows, noise | Read when one of our own surfaces is written |
| gokayfem/video-light-transfer (MIT) | One film's changing light drives a lamp in another | `never-fiction/scenes/tv_light.py`: a television's light measured from a film of our own |
| gokayfem/imprint-glsl (the author's, used with their leave) and imprint-panels (MIT) | Small print that neither crawls nor shimmers on a moving surface | The record on the table. In our own sets the camera is known, so nothing has to be tracked |

Distance fields (SDF) are for surfaces, mist and worn edges, and, with people, for the FIT of the clothes: cloth is pushed out of the body along the field. People themselves stay Beyond Engine's; a person built from formulas looks like clay.

## 5. How the author likes to work

Read this before the first answer of a new production.

- **Do what was asked.** A named tool, style or reference is meant literally: study how the reference is made and match
  the method, with no substitutes. If it costs money, say the price first.
- **Price and package before paid work.** Show the prompts, settings and cost and wait for a yes. One candidate, no
  extra takes. Test anything untried on a short piece.
- **Documentaries are serious.** Not an advert. Full color, 3D graphics set in real places, real archival media, no
  on-screen labels or source credits.
- **Characters** are made with Beyond Engine, with real hair, eyebrows, lashes and garments, and are never shown
  undressed.
- **Transitions** are straight cuts and match cuts, with titles over establishing shots. No fades to black, no
  dissolves, no black cards.
- **Scenes play whole.** No trailer-style recutting, no montage cut to the beat.
- **Look before reporting.** Open pictures enlarged and in sequence. After a fix, have someone fresh look again. Before
  removing something that looks like a fault, check it was not designed that way.
- **"Use your edit"** means a free local edit, not a new generation.
- **Files must play on a phone:** MP4 with AAC sound, with PCM masters kept.
- **Say the state plainly and often.** What is done, what is not, how long it will take.

For films made with video-generation models (the [`ai-film`](../../.claude/skills/cines-engine/references/ai-film.md)
studio) the same rules hold, and also: no 1080p video takes unless the author names the model; prompts for stills use
camera language; use the approved reference pictures; no AI upscaling of 2D takes; keep the model's own sound as an
option beside local effects; test one voice line before a batch; do not attach previs to the generation. A finished
CapCut film ends with credits naming Osita Miles, "Made with free credits from @CapCut.", an "In association with" line
and "A Cines Production".

## 6. Where everything is

| Path | What it holds |
| --- | --- |
| `false-floor/` | this page, the next-episode brief, the mistakes log, the public privacy check |
| `521-days-missing/`, `prize-that-became-a-prison/` | each film's script, decisions, research, tools, sound plans |
| `*/record/` | the working record: helpers' reports, one-off scripts and workflows, as they were run |
| `noir-kit/` | the shared 3D kit: cast, sets, props |
| `.claude/skills/cines-engine/` | the production handbook Claude reads at the start of video work |

Renders, audio, news clips, photographs and character geometry are not in Git: the repository is public and much of it
belongs to others. The author holds the delivered files.
