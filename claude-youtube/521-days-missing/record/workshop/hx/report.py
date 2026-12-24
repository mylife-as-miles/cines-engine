import json, os, sys
R = "/home/user/cines-engine/claude-youtube/521-days-missing"
O = "out/stages/house_exterior"
rf1_note = sys.argv[1] if len(sys.argv) > 1 else ""
def cam(name, variant, beat):
    raw = f"{O}/final_{name}_{variant}.png"
    g = raw.replace(".png", "_graded.png")
    assert os.path.exists(os.path.join(R, raw)) and os.path.exists(os.path.join(R, g)), raw
    return dict(name=name, variant=variant, beat=beat, raw_path=os.path.join(R, raw), graded_path=os.path.join(R, g))
B = {
 "wide": "ch03 03-01 establishing (night); ch09 09-01 (afternoon, CARS=0)",
 "approach": "ch03 03-03",
 "window": "ch01 01-14, ch03 03-05, ch04 04-08..10 split plates, ch05 05-07, ch06 06-13",
 "door": "ch01 01-22, ch02 02-11, ch03 03-04; ch09 09-02 (night) -> 09-03 (afternoon) hero match cut",
 "high": "ch01 01-13, ch03 03-07, ch05 05-04 / 05-08, ch08 08-15",
 "road_far": "ch02 02-17 (hero), ch03 03-08, ch05 05-12 (amber1), 05-01 fallback",
}
cams = []
for n in ("wide", "approach", "window", "high", "road_far"):
    for v in ("amber0", "amber1"):
        cams.append(cam(n, v, B[n] + (" | TIME=night AMBER=" + v[-1])))
cams.append(cam("wide", "afternoon", B["wide"] + " | TIME=afternoon CARS=0"))
cams.append(cam("door", "night", B["door"] + " | TIME=night"))
cams.append(cam("door", "afternoon", B["door"] + " | TIME=afternoon"))
exec(open('$WORK/hx/texts.py').read())
rep = {
 "stage": "house_exterior",
 "date": "2026-12-20",
 "status": "done: all 13 requested finals rendered at 1280x720, 64 spp, through scenes/shoot.py, each with its _graded copy; looked at every graded final",
 "renders_used": {"shoot_invocations": 12, "preview_invocations": 7, "final_invocations": 5,
                  "camera_frames": 39, "preview_frames": 24, "final_frames": 15,
                  "note": "If the brief's 'at most 16 renders' counts camera frames rather than shoot.py runs, this run went over it (39 frames). Two finals were rendered twice: road_far amber0 (near junipers fixed) and road_far amber1 (amber trim raised). One further shoot.py run was stopped while still waiting for the lock and rendered nothing."},
 "files": ["scenes/stages/house_exterior.py", "scenes/stages/house_exterior_set.py", "scenes/stages/house_exterior_mats.py",
           "scenes/stages/house_exterior_far.py", "scenes/stages/house_exterior_cars.py (unchanged)"],
 "cameras": cams,
 "registration_checks": {
  "amber0_vs_amber1": "pixel diff of the raw pairs: wide 154 px > 6/255 (all round the basement window, its ground spill and denoise specks), approach 1933 px (window and spill only), high 154 px, road_far a 5x2 px window plus a few specks; window differs across the glass, as it should (the frame is the window). No geometry or camera moved.",
  "door_night_vs_afternoon": "FFT cross-correlation of edge maps: best shift (0, 0) px",
  "wide_night_vs_afternoon": "FFT cross-correlation of edge maps: best shift (0, 0) px",
  "road_far_amber1": rf1_note,
 },
 "changes": CHANGES,
 "weaknesses": WEAK,
 "not_checked": NOTCHK,
 "helper_issues": HELP,
}
json.dump(rep, open(os.path.join(R, "scenes/agent_loop/reports/house_exterior.json"), "w"), indent=1)
print("ok")
