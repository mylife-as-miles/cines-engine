import json, os, sys
R = "/home/user/cines-engine/claude-youtube/521-days-missing"
O = R + "/out/stages/canyon_river"
extra = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}

beats = {
    "road": "ch02 02.06 (02-24 wide; the 02-25 insert crops it)",
    "rail": "ch02 02.06",
    "water": "ch02 02.06 (02-27, hero: rings and the amber glow at P)",
    "water_gone": "ch02 02.07 (02-28), 08.02 (08-05): match frame for a straight cut from water",
    "away": "ch02 02.06 (02-26)",
    "water_close": "ch02 02.07 (02-29), 05.02 (05-05)",
}
variants = {
    "road": "still",
    "rail": "still",
    "water": "still (u = 0.4); amber matte final_water_matte.png beside it for compositing after the grade; corners in final_water.corners.json",
    "water_gone": "still, same framing as water; corners file holds the plate optics and P",
    "away": "still",
    "water_close": "still; refraction-corrected screen corners in final_water_close.corners.json",
}
cams = []
for n in ("road", "rail", "water", "water_gone", "away", "water_close"):
    cams.append(dict(name=n, beat=beats[n], graded_path=f"{O}/final_{n}_graded.png", raw_path=f"{O}/final_{n}.png",
                     variant=variants[n]))
cams.append(dict(name="water_seq", beat="ch02 02.06 (02-27 sequence, camera locked)",
                 graded_path=f"{O}/final_water_seq_graded.png",
                 raw_path=f"{O}/water_seq/0001.png .. 0024.png (matte/0001.png .. 0024.png, track.json)",
                 variant="24-frame sequence, 1280x720, 32 samples: rings spread, the glow sinks and dies along the "
                         "line of sight through P = (640, 403.2); raw frames, amber mattes per frame, per-frame phone "
                         "centre in track.json; final_water_seq.png is frame 1"))

report = dict(stage="canyon_river", date="2026-12-20", cameras=cams,
              changes=extra.get("changes", ""), weaknesses=extra.get("weaknesses", []),
              helper_issues=extra.get("helper_issues", []), renders_used=extra.get("renders_used"),
              disk_free_at_end=extra.get("disk"))
os.makedirs(R + "/scenes/agent_loop/reports", exist_ok=True)
with open(R + "/scenes/agent_loop/reports/canyon_river.json", "w") as fh:
    json.dump(report, fh, indent=2)
print(json.dumps(report)[:400])
