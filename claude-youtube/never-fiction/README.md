# The Murder That Was Never Fiction

A film by Osita Miles for the YouTube channel False Floor; the third one. In production, January 2027.

In December 2025 a student who had copied a television killer murdered a stranger. Her name was Maria Saceanu. He had
planned it for weeks. It lasted five hours and twenty minutes, because of four people he had never thought about: her
partner, a friend of hers, another guest in the house, and the man or woman who owned it. The film tells his night once,
then tells the same night again without him, and ends with her father. About ten minutes.

People will click because of the television show. They should leave remembering Maria.

## Where it stands

| Part | State |
| --- | --- |
| Facts | Done: the judge's published remarks read in full, every public claim checked (`design/FACTS.md`, `design/RESEARCH_RECORD.md`) |
| Real footage and voices | Catalogued with rights (`archive/CATALOGUE.md`); the files themselves are not here yet |
| Script | The final words in `script/script.json`, readable in `script/THE_SCRIPT.md`; the three versions they came from in `script/treatments/`. Nothing is recorded until the author says yes to them |
| Shot plan | `design/SHOTPLAN.md`, made from the script by `script/tools/shots.py` |
| Packaging | Titles and thumbnail hooks in `design/PACKAGING.md`, description with chapters, help lines and sources in `design/DESCRIPTION.md` |
| Places, people, graphics, music | Being built |

## How it is built

Read `design/BRIEF.md` first (the rules of this film), then `design/DECISIONS.md`. The method is the channel's:
`../false-floor/README.md`, `../false-floor/HOW_WE_MAKE_VIDEOS.md`, and what went wrong before, `../false-floor/MISTAKES.md`.

```sh
python3 script/tools/clock.py script/script.json --write          # seconds for every line, from the narrator's real pace
python3 script/tools/script_md.py script/script.json script/THE_SCRIPT.md
node script/tools/script_pdf.cjs script/script.json out/script/THE_SCRIPT.pdf --png out/script/pages
python3 script/tools/shots.py                                     # script -> design/SHOTPLAN.md, and checks itself
$BPY -I scenes/shoot.py -- <place> <camera> <out.png> --res 960x540 --spp 24
```

Nothing paid was used: no rented graphics card, no paid picture, voice or music generator.

## Layout

| Path | What it is |
| --- | --- |
| `design/` | the brief, facts, research record, decisions, shot plan, packaging |
| `script/` | the script as data, the three versions it came from, and the tools that time it and print it |
| `archive/` | what real footage, voices and photographs exist, who owns them, what may be shown |
| `scenes/stages/` | one file per place, built in Blender with Python, each with one visible light |
| `scenes/cast/` | the people: recipes for Beyond Engine, sewing patterns, the cloth solver, hair |
| `gfx/` | the evidence table, the title, the photograph's light, captions and sound waves |
| `audio/` | the music as code, the narrator's settings, effects |
| `out/` | pictures, sound, films. Never in Git |

## What is not in Git, on purpose

The repository is public. Footage, the police photographs, every sound file, every render, and everything made from
Epic's MetaHuman data (bodies, hair, measurements) stay out. Private people in this story are not named in any file.
