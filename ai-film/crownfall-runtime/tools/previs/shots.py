"""Crownfall: King of Kings, RUN:TIME cut. The shot table for the 3D previs and the animated storyboard.

One row per shot, in film order. Times are film seconds. The text comes from the shot-by-shot
breakdowns in prompts/B1_the-war.md and prompts/B2_the-fleet.md; when a beat's prompt changes,
change the row here (and the staging in previs.py) and rebuild.
"""
FPS = 24
W, H = 1280, 544          # the picture, 2.35:1
FILM = 90.0
SONG_IN, SONG_OUT = 0.7, 76.0

SHOTS = [
    dict(code="B1-1", name="Cael alone", start=0.0, dur=5.0, lens=50,
         cam="God's-eye, straight down · slow drift up the lane",
         what="Night. Cael walks alone up the lane between his army's black blocks, his crimson mantle a long red line."),
    dict(code="B1-2", name="The war from above", start=5.0, dur=6.0, lens=40,
         cam="God's-eye, straight down · slow drift along the diagonal",
         what="Both armies pour into the lane and meet along its whole length; the bombardment falls unevenly; the blocks break into knots."),
    dict(code="B1-3", name="The descent", start=11.0, dur=4.0, lens=28,
         cam="Oblique aerial · slow controlled descent",
         what="Sinking toward the fighting: single soldiers, green banners going down, smoke columns, the burning city on the horizon."),
    dict(code="B1-4", name="Among them", start=15.0, dur=6.0, lens=24,
         cam="Ground level, shoulder height · restrained hand-held track",
         what="With Aethelgard's runners: silhouettes close to the lens, men in smoke, two explosions, the burning terraces and the Crown beyond."),
    dict(code="B1-5", name="The last salvo", start=21.0, dur=7.0, lens=85,
         cam="Behind Cael's raised right hand · locked off",
         what="Beyond his open hand, the Crown. The guns fire as one; fire blooms inside the ring; the hand comes down."),
    dict(code="B1-6", name="The city burns", start=28.0, dur=5.0, lens=40,
         cam="Close behind Cael at shoulder height, looking up at the city · locked off",
         what="His head and shoulders dark at the bottom of frame; he does not move. Every tier burns; the green banners burn from the bottom and fall."),
    dict(code="B1-7", name="The last of them", start=33.0, dur=5.0, lens=35,
         cam="Forecourt, eye height, facing the arch · locked off",
         what="Liora, green stole streaming, brings the last civilians down the great stair to the arch, the boy at her robe."),
    dict(code="B1-8", name="The fall", start=38.0, dur=6.0, lens=40,
         cam="Extreme wide from far out on the plain · locked off, held",
         what="The whole city small under an empty sky. The Crown tilts and slides down; the upper terraces go with it; the night begins to thin."),
    dict(code="B2-1", name="The shadow", start=44.0, dur=6.0, lens=40,
         cam="Static wide, eye height, facing the ruin · locked off",
         what="Dawn. A vast shadow slides across both armies; the fighting stops; the captain lowers his blade and looks up."),
    dict(code="B2-2", name="The fleet", start=50.0, dur=10.0, lens=50,
         cam="Low on the plain behind the army · slow upward tilt",
         what="The first ship comes out of the haze above the ruin; then dozens more, rank on rank, mirrored, until the sky is full."),
    dict(code="B2-3", name="The ward", start=60.0, dur=7.0, lens=28,
         cam="Forecourt, low, looking up past the arch · locked off",
         what="The arch gives; Liora flashes the mirror four times; a pillar of pale light falls from the ship's lens; the stones stop above their heads."),
    dict(code="B2-4", name="His face", start=67.0, dur=4.0, lens=85,
         cam="Close-up, eye height · locked off",
         what="Low sun on his face. Only his eyes move: up, along the fleet, down to the pillar of light."),
    dict(code="B2-5", name="The shaking hand", start=71.0, dur=5.0, lens=100,
         cam="Extreme close-up · almost static",
         what="His open hand trembling, the bandage near-black; beyond it the ruin, the pillar of light, the fleet."),
    dict(code="B2-6", name="The captain", start=76.0, dur=2.5, lens=50,
         cam="Medium close, from in front of the two men · locked off",
         what="The captain looks along the ranks, then at his king. The song has stopped."),
    dict(code="B2-7", name="The closed hand", start=78.5, dur=2.0, lens=100,
         cam="Extreme close-up, as the shaking hand · locked off",
         what="He forces the fingers shut; the shaking stops; the fist holds steady against the fleet."),
    dict(code="B2-8", name="The banners", start=80.5, dur=6.0, lens=35,
         cam="Wide, on the axis of the lane, a little above head height · locked off",
         what="The bound banners open down both rows, enormous blood-red silk; the cry is taken up; Cael does not turn."),
    dict(code="T", name="Title", start=86.5, dur=3.5, lens=None,
         cam="Title card", what="CROWNFALL: KING OF KINGS."),
]

# Spoken lines: (film start, film end, who, words). Shown below the picture, never inside it.
LINES = [
    (76.0, 78.5, "THE CAPTAIN", "“We started this. Let’s end this.”"),
    (79.0, 80.5, "CAEL, off-screen", "“Raise the banners.”"),
    (81.8, 82.6, "THE STANDARD-BEARER", "“Vael-bryna!”   (subtitle: Burn the sky!)"),
    (82.6, 86.5, "THE SOLDIERS, ragged", "“Vael-bryna!”   (subtitle: Burn the sky!)"),
]


def shot_at(t):
    for s in reversed(SHOTS):
        if t >= s["start"] - 1e-6:
            return s
    return SHOTS[0]


assert abs(sum(s["dur"] for s in SHOTS) - FILM) < 1e-6
