# Motion Graphics

Product launches, ads, explainers and kinetic type. The pictures are made with [Cinetic Studio 3.1](https://github.com/Leonxlnx/cinetic) (Leon Lin, MIT; a copy ships with the skill): words that arrive as the voice says them, video playing inside a word, type along a path, lines that rewrite themselves. cines-engine adds the voice, the score and the mix, checked claims and disclaimers, legible captions, and clean layers composited over footage or previs.

Each job gets its own folder, started with:

```sh
python3 .claude/skills/cines-engine/scripts/new_production.py motion-graphics <slug> "<Title>"
C=.claude/skills/cines-engine/scripts/cinetic/cinetic
$C setup                                            # once per machine
$C run motion-graphics/<slug>/film/film.py sheet    # look
$C run motion-graphics/<slug>/film/film.py movie    # render and mix into out/
```

`design/plan.json` holds every word, time, colour and sound; `film/film.py` draws; `design/DECISIONS.md` and `design/COPY.md` keep the look and the wording, claims and disclaimers the client approved; `audio/`, `tools/` and an ignored `out/` complete it. Client footage and logos are not committed unless the client allows it; keep a note of where they live instead.

How to make one: `.claude/skills/cines-engine/references/cinetic.md`, then `motion-graphics.md` beside it. A finished example: `.claude/skills/cines-engine/assets/cinetic/teaser.py`.
