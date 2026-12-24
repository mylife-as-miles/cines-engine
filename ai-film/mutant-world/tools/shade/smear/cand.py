"""Final eye-checked list (v3). Writes cand.json and smear_ranges.json.
Tuple: start, end, grade, smeared parts, what, where (full-res box or None), worst frame (or None), crop centre (or None)."""
import json
R = [
 # ---- grade 3: like 2560 / 2716, no line work left on the figures
 (2336, 2342, 3, "body,face,oil", "Catch of the oil leg: Gaku's torso and Lucy's head smeared into the oil, no line work", None, 2338, None),
 (2370, 2375, 3, "body,face,oil", "Rolling recovery: Lucy a red blob, Gaku soft, oil streaked", None, 2374, None),
 (2426, 2439, 3, "body,face", "Fence roll: Lucy a red-black blob in the net; Gaku a ghost behind the mesh at the start", None, 2438, None),
 (2470, 2473, 3, "body,face", "Shoulder drive: Lucy and the copy she hits are red and tan ghosts against the sky", [1050, 300, 1750, 820], 2473, None),
 (2489, 2496, 3, "body,face,oil", "Shoulder flash and release: Lucy a red smear trailing oil streaks; Gaku and the copies have no line work", None, 2494, None),
 (2557, 2595, 3, "body,face,glass,set", "Tram smash and oil hook: carriage brush streaks, glass smeared sheets, Lucy's face featureless, poles warped", None, 2560, None),
 (2693, 2702, 3, "body,face", "Under the rail: Gaku's head and torso a smear (2694), Lucy a ghost (2700-2702)", None, 2694, None),
 (2714, 2721, 3, "body,hands", "Turn below the rail: Gaku's trousers no line work, hands tan blobs with no fingers", None, 2716, None),
 (2750, 2752, 3, "body,face", "Gaku reverses the throw: both bodies mush, Lucy's head smeared", None, 2751, None),
 (2850, 2851, 3, "body,face", "Chest wound end: Gaku's body mush, Lucy's face streaked", None, 2850, None),
 (2874, 2883, 3, "body,face,glass", "Office window: Lucy and Gaku one blob bursting through the glass", None, 2878, None),
 (2890, 2890, 3, "body", "Office window: Lucy a smeared mass", None, 2890, None),
 (2894, 2896, 3, "face,body,oil", "Downward hammer start: Gaku's face featureless, Lucy smeared in the debris", None, 2894, None),
 (2908, 2911, 3, "body,oil", "Downward hammer: the two bodies one smeared mass", None, 2911, None),
 (2950, 2953, 3, "set,body", "Down the facade: set a soft wash with no lines, Lucy a smudge", None, 2952, (1260, 440)),
 # ---- grade 2: soft, but the pose reads
 (722, 725, 2, "body,face", "Throw: Lucy's jacket shaggy, trousers without line work, head lost", None, 725, (950, 480)),
 (736, 737, 2, "body", "Lucy enters as a feathered motion smear (top left)", [0, 0, 700, 400], 736, None),
 (2162, 2174, 2, "body", "Standoff: figures small and soft, Lucy at the right edge a smear, Gaku's arm smeared", None, 2174, (1650, 620)),
 (2343, 2369, 2, "body,face", "First heel hook and recoil: Gaku's head and torso soft, lines broken; Lucy smeared at the end", None, 2352, None),
 (2376, 2385, 2, "body,face", "Fence approach: Lucy's head and upper body a smear (2378), Gaku soft", None, 2378, None),
 (2458, 2461, 2, "face,oil,set", "Wire recoil: oil legs streaked, Lucy's face soft, mesh smeared", None, 2459, (900, 400)),
 (2538, 2541, 2, "hands,body", "City reveal close: Lucy's hand a bloody mush, jacket soft", None, 2540, None),
 (2554, 2556, 2, "glass,body", "Tram exterior: windows smeared, Lucy small in the broken window", None, 2556, None),
 (2596, 2599, 2, "oil,set,body", "Exit through the glass: oil a smeared mass, Lucy small and soft", None, 2596, None),
 (2652, 2659, 2, "body,face", "Recoil and aerial tumble: Lucy soft with legs ghosted, Gaku's head soft", None, 2658, None),
 (2703, 2713, 2, "body", "Under the rail: Lucy's jacket has no line work, oil soft", None, 2713, None),
 (2722, 2722, 2, "body", "Second heel hook: catching palm drawn, the body and legs below it smeared", [0, 300, 900, 1080], 2722, (450, 700)),
 (2748, 2749, 2, "face,body", "Gaku reverses the throw, lead-in: Lucy's head a dark ball, bodies soft", None, 2749, None),
 (2753, 2757, 2, "body", "Gaku reverses the throw, tail: Lucy's jacket a red smear; Gaku lined", None, 2754, None),
 (2848, 2849, 2, "hands,body", "Chest wound: Lucy's jacket and hand soft, Gaku's hand smeared", None, 2849, None),
 (2852, 2858, 2, "body,glass", "Into the glass: figures small, soft and streaked", None, 2858, None),
 (2860, 2873, 2, "body,glass", "Office window: figures ghosted silhouettes through the glass", None, 2866, None),
 (2889, 2889, 2, "body", "Office window: Lucy's upper body soft", None, 2889, None),
 (2891, 2893, 2, "body", "Office window: Lucy's legs smeared, Gaku soft", None, 2891, None),
 (2897, 2907, 2, "body,oil", "Downward hammer: Gaku's back and the oil soft, Lucy small", None, 2907, None),
 (2912, 2914, 2, "body,face", "Hammer end: Lucy's jacket a red smear, face soft but readable", None, 2913, None),
 (2954, 2955, 2, "set", "Down the facade: ledge and pipe a soft wash, no lines", None, 2954, None),
 (3087, 3089, 2, "set,oil,body", "Vertical speed moment drawn as smear: set and oil legs streaked through, arm readable", None, 3087, None),
 (3160, 3163, 2, "body,face,hands", "Contact: Lucy soft on impact, face and hands smeared", None, 3162, None),
 # ---- grade 1: mild
 (0, 79, 1, "set", "Opening track: foreground ground and grass motion-streaked; figure lined", None, None, None),
 (392, 419, 1, "body", "Ground slide: Lucy's hair and jacket noisy, not lined", [1200, 750, 1920, 1080], None, None),
 (726, 731, 1, "body", "Throw follow-through: red streak, close to a drawn smear shape", None, None, None),
 (2175, 2181, 1, "set,hands", "Palm hole: debris and grass streaks over the palm", None, None, None),
 (2201, 2207, 1, "hands", "Fist closing: knuckles drawn twice in the motion", None, None, None),
 (2223, 2240, 1, "hands,body", "Cleaver forms: far hand and jacket soft in the motion", None, None, None),
 (2462, 2469, 1, "set", "Whip pan: sky and ground streaks, no figure", None, None, None),
 (2497, 2509, 1, "set", "Pier fracture: dust smear", None, None, None),
 (2536, 2537, 1, "set", "Wide city: soft set", None, None, None),
 (2542, 2553, 1, "set,body", "Tram approach: set in a soft haze, Lucy small and soft", None, None, None),
 (2600, 2606, 1, "oil,set", "Exit into the sky: Lucy small but lined, oil streaks", None, None, None),
 (2660, 2684, 1, "set", "Aerial tumble: set soft and streaked", None, None, None),
 (2685, 2692, 1, "set,body", "Rail passes the lens (intended blur); tan smear of Gaku's arm at the bottom", None, None, None),
 (2746, 2747, 1, "body", "Gaku reverses the throw: edges soft", None, None, None),
 (2758, 2780, 1, "set", "After the throw: reflections in the set smeared", None, None, None),
 (2884, 2888, 1, "body", "Office window: Lucy lined, edges soft", None, None, None),
 (2944, 2949, 1, "set", "Floor into the facade whip: set a soft wash", None, None, None),
 (2962, 2962, 1, "oil", "Down the facade: oil legs smeared on one frame", None, None, None),
 (3013, 3039, 1, "glass,face,hands", "Survivor knocks: face and hand behind the cracked glass soft", [700, 150, 1500, 600], None, None),
 (3085, 3086, 1, "oil,body", "Uppercut: oil and the figure behind soft", None, None, None),
 (3090, 3090, 1, "set", "Tower: base motion-blurred", None, None, None),
 (3146, 3159, 1, "set", "Moving roof: set motion smear, Lucy lined", None, None, None),
]
MONO = {328, 360, 1156, 1669, 2488, 2917, 3081}
cand, final = [], []
for s, e, g, parts, w, box, worst, crop in R:
    assert not any(f in MONO for f in range(s, e + 1)), (s, e)
    d = {"start": s, "end": e, "grade": g, "what": w, "where": box, "smeared": parts.split(',')}
    if worst is not None: d["worst"] = worst
    final.append(dict(d))
    if crop: d["crop"] = list(crop)
    cand.append(d)
cand.sort(key=lambda d: d["start"]); final.sort(key=lambda d: d["start"])
for x, y in zip(final, final[1:]):
    assert x["end"] < y["start"], (x, y)
json.dump(cand, open('/dev/shm/mw/smear/cand.json', 'w'), indent=1)
json.dump(final, open('/dev/shm/mw/smear/smear_ranges.json', 'w'), indent=1)
n = {1: [0, 0], 2: [0, 0], 3: [0, 0]}
for d in final:
    n[d["grade"]][0] += 1; n[d["grade"]][1] += d["end"] - d["start"] + 1
print(len(final), n, sum(v[1] for v in n.values()))
