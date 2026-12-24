# The Prize That Became a Prison

A documentary by Osita Miles for the False Floor channel, about 14 minutes 49 seconds: the case of Dawn Michelle Hunt,
an American who won a "prize" trip, was arrested in China with drugs in luggage she had agreed to carry, and is serving
a life sentence there. The narration says what is established and who says the rest. The channel's first film; the
current cut is version 3.8 (188 shots, 1920×1080, 24 fps).

## Watch

The rendered film is not in Git (the repository is public and the archive material belongs to others). The author holds
the delivered files.

## How it is built

- **Look:** cinematic investigative noir: Blender sets with matte statue figures, motion graphics, and real testimony,
  photographs and documents. No on-screen labels. Every choice and its reason: `design/DECISIONS.md`.
- **3D:** Blender 5.3 driven by Python; MakeHuman bodies and clothes (CC0) through [`../noir-kit`](../noir-kit/); hero
  camera moves rendered in Cycles on rented GPUs.
- **Sound:** narrator Kokoro `am_michael`; score generated with Lyria; effects made locally
  (`audio/sfx/INDEX.md`); plans in `audio/`.
- **Edit:** `design/edit/EDL_v3_8.json` is the current edit list, made by `tools/v3_8/`.
- **Method and lessons:** [how we make videos](../false-floor/HOW_WE_MAKE_VIDEOS.md) and
  [mistakes](../false-floor/MISTAKES.md).

## Layout

| Path | What it is |
| --- | --- |
| `design/` | decisions, scripts, references, style and GPU plans, boards, reviews, edit lists |
| `scenes/`, `tools/`, `gfx/` | Blender sets, edit and graphics tools, graphics pages |
| `audio/` | voice, score, effects and mix plans and tools |
| `archive/` | the catalogue of real material and its sources |
| `frames/`, `blend/`, `thumbs/` | saved frames, scene files and thumbnail work |
| `coordination/` | notes passed between sessions working at once |
| `record/` | helpers' reports, one-off scripts and workflows, as they were run |
| `HANDOFF.md` | notes for another session taking over |

## Credits

A film by Osita Miles. Real recordings, photographs and documents belong to their owners; the Congressional hearing
recording is a U.S. government work. Effects: earshot and Stable Audio 3.0 Small SFX (Stability AI Community License).
Music: generated with Lyria. Fonts: Archivo and IBM Plex Mono (OFL).
