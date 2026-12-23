# 521 Days Missing

*521 Days Missing*, by Osita Miles: a documentary for the YouTube channel False Floor about a Utah teenager who was
missing for 521 days, and the player of an online game and the player's mother who helped get word to the FBI. 6 minutes
56 seconds, 1920x1080, 24 frames a second. Finished 23 December 2026.

The accused is presumed innocent unless proven guilty. The film never shows or names the protected child.

## Watch

The finished files (full HD, a 720p phone copy and the upload description) were delivered to the author and are not in
the repository. `design/DESCRIPTION_V2.md` has the description and chapters.

## How it is built

**[HOW_IT_WAS_MADE.md](HOW_IT_WAS_MADE.md)**: the order of work, every command, what is and is not in the repository,
and how far a rebuild has been tested. `design/DECISIONS.md` holds the choices and their reasons.

To make another episode: [`../false-floor/README.md`](../false-floor/README.md).

## Layout

| Path | What it is |
| --- | --- |
| `design/` | decisions, scripts, fact-checks, treatments, shot plan, edit lists |
| `scenes/` | Blender sets (`stages/`) and characters (`cast/`) |
| `gfx/`, `gfx3/` | canvas graphics and the 3D graphics shots |
| `audio/` | narrator, music written as code, effects, mix |
| `tools/` | the edit; `tools/build/` holds the order of work and the glue |
| `archive/` | catalogue of the real material (the media itself is not kept here) |
| `requirements/` | pinned packages |
| `out/` | renders (ignored) |

## Credits

Written by Osita Miles. Narrator: Kokoro (Apache 2.0). Music written for the film, played with MuseScore General (MIT).
Effects: Stable Audio 3 Small SFX and [earshot](https://github.com/Leonxlnx/earshot). Water from the air:
[Watershed](https://github.com/Leonxlnx/watershed). Font: Archivo. News excerpts belong to the stations that made them
(NBC, KOAA, KUTV, KSL); the two photographs are the FBI's. Full list: `audio/CREDITS.md`, `archive/CATALOGUE.md`.
