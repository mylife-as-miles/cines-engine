import lake_town_first as F
F.film = lambda render, path, *a, asked="", exposure=-0.4, **k: render(path, *a, exposure=exposure, **k)
