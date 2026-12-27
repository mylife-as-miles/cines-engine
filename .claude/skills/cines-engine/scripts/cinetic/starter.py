"""Write the starter film into a folder: design/plan.json, film/film.py and an .gitignore for out/. Used by `cinetic new` and
new_production.py. Nothing that exists is overwritten.

    cinetic new <folder> [--vertical]
"""
import json, sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "assets/cinetic"


def write(folder, vertical=False):
    folder = Path(folder)
    files = {folder / "design/plan.json": ASSETS / "plan.json", folder / "film/film.py": ASSETS / "film.py"}
    for f in files:
        if f.exists():
            raise FileExistsError(f)
    for f, source in files.items():
        f.parent.mkdir(parents=True, exist_ok=True)
        text = source.read_text("utf8")
        if vertical and f.suffix == ".json":
            text = text.replace('"frame": [1920, 1080]', '"frame": [1080, 1920]').replace('"size": 104', '"size": 128')
            text = text.replace('[["This is where", "your first line", "lands."]]', '[["This is where"], ["your first line"], ["lands."]]')
            text = text.replace('[["Now replace it."]]', '[["Now"], ["replace it."]]').replace('[3.4]', '[3.4, 3.7]')
            assert json.loads(text)["frame"] == [1080, 1920]
        f.write_text(text, "utf8")
    ignore = folder / ".gitignore"
    if not ignore.exists():
        ignore.write_text("out/\n", "utf8")


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a != "--vertical"]
    if len(names) != 1:
        sys.exit(__doc__)
    write(names[0], vertical="--vertical" in sys.argv)
    print(f"{names[0]}/film/film.py and {names[0]}/design/plan.json are ready: cinetic run {names[0]}/film/film.py sheet")
