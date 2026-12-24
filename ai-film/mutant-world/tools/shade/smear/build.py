import json, sys
sys.path.insert(0, '/dev/shm/mw/lib')
import frames

MONO = {328, 360, 1156, 1669, 2488, 2917, 3081}
R = [
 # grade 3
 (722, 725, 3, "Throw: Lucy's head and jacket a shaggy smear, no face", None),
 (2336, 2343, 3, "Whip end, Gaku catches the oil leg: Lucy's head a dark ball, oil and bodies streaked", None),
 (2370, 2375, 3, "Rolling recovery: the roll is one smear, Lucy a red blob", None),
 (2426, 2439, 3, "Fence roll: Gaku ghosted behind the mesh, Lucy a blob", None),
 (2458, 2461, 3, "Wire recoil: Gaku's arm smeared, Lucy's face and hands smeared", None),
 (2469, 2473, 3, "Shoulder drive: Lucy a ghost smear against the sky", [1300, 300, 1920, 650]),
 (2538, 2541, 3, "City reveal close: Lucy's jacket and hand are mush", None),
 (2557, 2595, 3, "Tram window smash, carriage and oil hook: brush-stroke streaks, glass as smeared sheets, Lucy's face featureless, ghost figure", None),
 (2596, 2599, 3, "Exit through the glass: Lucy a blob in oil streaks", None),
 (2692, 2701, 3, "Under the rail start: Gaku's head and torso a smear, Lucy a ghost", None),
 (2714, 2721, 3, "Turn below the rail: Gaku's trousers no line work, hands tan blobs with no fingers", None),
 (2750, 2753, 3, "Gaku reverses the throw: bodies smeared, Lucy's head smeared", None),
 (2850, 2851, 3, "Chest wound end: Gaku's body mush, Lucy's face streaked", None),
 (2876, 2883, 3, "Office window: Lucy and Gaku are blobs", None),
 (2890, 2891, 3, "Office window: both figures smeared", None),
 (2894, 2899, 3, "Downward hammer start: Gaku's head and arms a ghost", None),
 (2908, 2911, 3, "Downward hammer: the two bodies one smeared mass", None),
 # grade 2
 (0, 47, 2, "Opening track: the lying figure a dark smeared mass under grass motion streaks", None),
 (392, 419, 2, "Ground slide: Lucy's head a mush (right of frame)", [1200, 750, 1920, 1080]),
 (736, 737, 2, "Lucy enters as a motion smear", None),
 (2162, 2174, 2, "Standoff: Gaku's arm and hand smeared, Lucy at the right edge a smear", None),
 (2201, 2207, 2, "Fist closing: knuckles double-exposed", None),
 (2223, 2240, 2, "Cleaver forms: Lucy's fingers ghosted and doubled", None),
 (2344, 2369, 2, "First heel hook and recoil: Gaku's upper body and head smeared (top of frame); Lucy readable", [0, 0, 1920, 560]),
 (2376, 2388, 2, "Fence approach: Lucy partly smeared", None),
 (2489, 2496, 2, "Shoulder flash and release: Gaku ghosted, Lucy a red streak", None),
 (2542, 2556, 2, "Tram exterior: Lucy small and smeared, background soft", None),
 (2600, 2606, 2, "Exit into the sky: Lucy small, oil streaks", None),
 (2652, 2659, 2, "Recoil and aerial tumble: Lucy a dark ghost, Gaku smeared", None),
 (2685, 2691, 2, "Rail underside passes the lens: soft beam, tan ghost of Gaku", None),
 (2702, 2713, 2, "Under the rail: Lucy's jacket has no line work", None),
 (2722, 2723, 2, "Second heel hook: catching palm drawn but its edges and the legs smeared", None),
 (2746, 2749, 2, "Gaku reverses the throw (lead-in): edges of both bodies smeared", None),
 (2754, 2757, 2, "Gaku reverses the throw (tail): edges smeared", None),
 (2848, 2849, 2, "Chest wound end: bodies soft, edges smeared", None),
 (2852, 2858, 2, "Chest wound end into the glass: figures soft and streaked", None),
 (2860, 2875, 2, "Office window: figures ghosted silhouettes through the glass", None),
 (2884, 2889, 2, "Office window: readable but soft, edges smeared", None),
 (2892, 2893, 2, "Office window: readable but soft", None),
 (2900, 2907, 2, "Downward hammer: Gaku's face missing, bodies readable", None),
 (2912, 2915, 2, "Downward hammer end: Lucy's body a red blob, face readable", None),
 (3013, 3039, 2, "Survivor knocks: face and hand behind the cracked glass a soft blob", [700, 150, 1500, 600]),
 (3160, 3163, 2, "Contact: Lucy smeared on impact", None),
 # grade 1
 (48, 79, 1, "Opening: foreground grass motion streaks", None),
 (726, 731, 1, "Throw follow-through: red streak (close to a drawn smear shape)", None),
 (2175, 2181, 1, "Palm hole: debris streaks", None),
 (2462, 2468, 1, "Whip pan: sky and ground streaks, no subject", None),
 (2497, 2509, 1, "Pier fracture: dust smear", None),
 (2536, 2537, 1, "Wide city: soft background", None),
 (2660, 2684, 1, "Aerial tumble: background soft and streaked", None),
 (2758, 2780, 1, "After the throw: background reflections smeared", None),
 (2916, 2948, 1, "Floor and jacket: painterly, no line work in the background", None),
 (2949, 2962, 1, "Down the facade: streaks, Lucy tiny", None),
 (2963, 2978, 1, "Pipe spray street: background smear", None),
 (2979, 3012, 1, "Street collapse: painterly smear", None),
 (3040, 3085, 1, "Shield and uppercut: background oil soft", None),
 (3146, 3159, 1, "Moving roof: background smear", None),
]

out = []
for s, e, g, w, box in R:
    seg = []
    cur = None
    for f in range(s, e + 1):
        if f in MONO:
            if cur: seg.append(cur); cur = None
            continue
        if cur is None: cur = [f, f]
        else: cur[1] = f
    if cur: seg.append(cur)
    for a, b in seg:
        out.append({"start": a, "end": b, "grade": g, "what": w, "where": box})
out.sort(key=lambda d: d["start"])
for x, y in zip(out, out[1:]):
    assert x["end"] < y["start"], (x, y)
assert out[-1]["end"] < frames.N_FRAMES
json.dump(out, open('/dev/shm/mw/smear/smear_ranges.json', 'w'), indent=1)
cnt = {1: [0, 0], 2: [0, 0], 3: [0, 0]}
for d in out:
    cnt[d["grade"]][0] += 1
    cnt[d["grade"]][1] += d["end"] - d["start"] + 1
print(len(out), cnt, sum(v[1] for v in cnt.values()))
