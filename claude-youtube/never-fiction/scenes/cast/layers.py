"""Which of Beyond Engine's garments our own ones replace, and which are worn over ours. Plain Python: every step of the
pipeline reads it, in the solver's environment and in Blender's."""

REPLACES = {"trousers": ("oxfordTrousers", "cargo", "berryFlares", "paddockFlares"), "top": ("knitCrew", "longTee", "tourTee"),
            "coat": ("oxfordCoat",), "hoodie": ("hoodie",), "shirt": ("checkShirt",), "jacket": ("motoJacket",)}
OUTSIDE = ("hoodie",)
UNSEEN = {"jacket": ("knitCrew", "longTee", "tourTee")}            # a jacket closed up to the neck: what is under it gives the drape its body and is then left out


def called(g):
    """g: what the package says about a garment. The names it goes by."""
    return {g.get("id"), g.get("type"), g.get("name")}


def replaced(g, names):
    return any(t in called(g) for n in names for t in REPLACES.get(n, ()))


def left_out(g, names):
    """Not in the finished file: replaced by ours, or worn under a closed jacket where nobody can ever see it."""
    return replaced(g, names) or any(t in called(g) for n in names for t in UNSEEN.get(n, ()))


def over_ours(g):
    return bool(called(g) & set(OUTSIDE))
