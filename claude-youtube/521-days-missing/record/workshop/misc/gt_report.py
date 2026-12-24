import json
O = "out/stages/game_table/"
def cam(name, beat, variant, graded=True):
    raw = O + f"final_{name}.png"
    return {"name": name, "beat": beat, "graded_path": O + f"final_{name}_graded.png" if graded else raw,
            "raw_path": raw, "variant": variant}
cams = [
    cam("ring", "01-07, 06-01 (+ chapter super), 10-08, 11-01: the ring of ten under the lamp",
        "lamp on, haze on; three-quarter, level 26 mm with lens shift; ring and pendant right of centre, black space left for the super"),
    cam("ring_out", "04-07: one pawn alone just outside the pool at the edge of the dark, the ring soft behind",
        "the girl's sage pawn moved out of slot 6 (slot left empty); low 50 mm f/2, three-quarter, never square-on"),
    cam("shadow", "01-09, 06-02, 11-03: close on the hidden-role pawn, its shadow falling the wrong way",
        "70 mm f/5.6, focus on pawn_4; neighbours soft before and behind"),
    cam("two", "06-03, 06-05, 10-09, 11-04: two pawns turned toward each other a little way out of the ring (+ amber thread in the comp)",
        "slots 6 and 7 empty, the pair 4.7 cm either side of a point outside the ring; table clear between them; writes two_positions.json"),
    cam("top", "05-16, 11-02: straight down on the ring, a graphic circle",
        "lamp mesh hidden from this camera only, no haze, no cards; the odd pawn's shadow is the one spoke pointing inward"),
    cam("pair", "01-08 insert (added camera): two pawns close, their lamp shadows",
        "85 mm f/5.6, two ring neighbours from the side; replaces the shot plan's crop from a 2560 ring plate"),
    cam("chain_0", "06-08, 07-05: the chain unlit (LIT=0); base plate for LIT 1/2/3/0001 comps (01-06, 01-27, 07-06 to 07-08, 10-10)",
        "pendant off, ring cleared; faint cold fill and edge only"),
    cam("chain_4", "07-09, 07-13: all four lit (LIT=4); top plate for the comps",
        "each piece in its own cold pool with an amber rim; same camera, lens and seed as chain_0 and the mattes"),
]
for k, w in enumerate(("GIRL", "OTHER PLAYER", "PARENT", "FBI"), 1):
    cams.append(cam(f"chain_matte_{k}", f"matte for LIT comps: piece {k} ({w})",
                    "white on black, not graded: the raw PNG is the deliverable (graded copy deleted); "
                    "piece silhouette 255, pool 255 with a soft edge, everything else 0", graded=False))
report = {
    "stage": "game_table",
    "date": "2026-12-20",
    "status": "done: 8 beauty finals (raw + graded) and 4 mattes at 1280x720, 64 spp; two_positions.json and chain_positions.json written",
    "renders_used": "4 shoot.py runs (2 previews of 9 cameras each, 1 final run of 12, 1 re-run of chain_4 + 4 mattes) = 35 frames in all. If the brief's 16 counts frames rather than runs, this run went over it.",
    "code_changed": True,
    "files": ["scenes/stages/game_table.py", "scenes/stages/game_table_set.py", "scenes/stages/game_table_mats.py"],
    "cameras": cams,
    "positions": {
        "two": O + "two_positions.json",
        "chain": O + "chain_positions.json",
        "chain_word_anchors_px_1280x720": {"GIRL": [173.12, 452.68], "OTHER PLAYER": [484.37, 452.68],
                                            "PARENT": [795.63, 452.68], "FBI": [1106.88, 452.68]},
        "two_base_centres_px_1280x720": {"two_girl": [438.42, 462.65], "two_other": [831.24, 467.81]},
    },
    "comp_formula": "LIT_k = chain_0 + sum(matte_i for lit i) * (chain_4 - chain_0); checked on the graded frames in display space for 1000, 1100, 1110 and 0001: each reads as intended",
    "not_checked": [
        "No LIT=1/2/3/0001 frame was rendered through the `chain` camera; the comps were only checked in display space on graded PNGs, not in linear light.",
        "No chapter super, amber thread or chain words were laid over the plates; only the pixel positions were overlaid and they land on the pawns and the clear table.",
        "Not viewed at 1920x1080 or under the edit's push/drift moves.",
        "The hidden-role shadow was judged only in shadow and top; in ring and pair it is too small to read and was not meant to.",
        "No side-by-side against the prize film's boards beyond the first look at them.",
    ],
}
open("scenes/agent_loop/reports/game_table.json", "w").write(json.dumps(report, indent=2) + "\n")
print("ok")
