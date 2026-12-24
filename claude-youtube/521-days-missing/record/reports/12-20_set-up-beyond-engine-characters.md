# Set up Beyond Engine characters

*Helper report, 2026-12-20 19:33 UTC*

## Phase 3 + V2 cast: report

All seven characters are built, haired, dressed, posed, saved and rendered in both looks.
- **V2 priorities are done:** teen `sit_floor` (hood down, hair showing, phone in her hands), parent `call_hold` and her standing pose, and agent_a, agent_b and agent_c.
- **deputy and mother** were nearly done, so I finished them, but they still have known flaws (listed under gaps).
- **Nothing was committed or pushed.** Beyond Engine source is unchanged (`git status` is clean). I stopped every process I started, including the vite backend on 5848 and its npm parent. Disk has 9.2 GB free.

### Cast sheets (`$S/beyond/cast_sheet/`, where $S = $WORK)
- `$WORK/beyond/cast_sheet/cast-film-editor.png` and `.../cast-film-stone.png`: every character at the film's angle.
  - Teen: from behind, a little to one side, at both the call and call_wide cameras.
  - Parent, deputy and mother: from behind.
  - agent_a: three-quarter, plus an "over" view from behind.
  - agent_b: low front three-quarter.
  - agent_c: three-quarter.
- `.../cast-reference-editor.png` and `.../cast-reference-stone.png`: front views, for the author only. The teen appears only as a flat black silhouette.
- `.../cast-checks.png`:
  - **Teen face check:** enlarged from each film camera's own position with a long lens. Only hair, nape and the rim of the ear show, at both cameras. No face.
  - **Teen hands:** a view from above and behind shows the phone in her hands, attached and resting.
  - **Parent `call_hold`:** from behind, the phone is hidden by her head. In the reference view, both hands hold the phone and hand, forearm and sleeve join visibly.
  - **Parent standing:** the hand holding the phone to her right ear joins the sleeve.
- The single renders are in `.../cast_sheet/renders/`.
- Rendering used Cycles at 32 samples with OIDN denoising.
- Every render went through `flock /tmp/cines_render.lock nice -n 10`, one batch per lock hold.
  - Non-render Blender runs (building, saving, the numpy previews) ran at `nice -n 19` outside the lock.
  - The lock is heavily contended by the stage shoots: I waited about 70 and about 60 minutes for my two holds.
  - The first batch came out overexposed, so I lowered the lights and re-rendered everything except the silhouettes, which don't depend on lighting.

### Character files (contain Epic data; outside Git): `/home/user/BeyondEngine/Projects/521-cast/` (1.7 GB)
- `editor/*.glb`: the editor exports, plus `build-report.json`.
- `<cid>-<pose>.blend` (rig and hair curves kept) and `<cid>-<pose>-posed.glb` (pose applied, static mesh plus the held phone).
- Character-pose pairs: teen-sit_floor, teen-stand, parent-call_hold, parent-stand, agent_a-seated, agent_b-stand, agent_c-stand, deputy-seated, mother-stand.
- glTF has no form for strand hair, so the men's posed GLBs carry only the scalp cap; use their .blend files for the hair.
- teen `sit_edge` (old plan, not in V2) was not saved.

### Build scripts for you to commit (no Epic data; all untracked): `/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast/`
- Existing files: `assemble.py`, `beyond_rig.py`, `build_editor.cjs`, `cast_spec.json`, `groom.py`, `poses.py`, `preview.py`, `tailor.py`.
- New this session: `sheet.py` and `compose_sheet.py`.
- Usage:
  - `$BPY -I assemble.py -- <cid> <pose>` builds and saves a character.
  - `flock /tmp/cines_render.lock nice -n 10 $BPY -I sheet.py -- <cid> <pose> <editor|stone|silhouette> <out> [shots]` renders it.
  - `python3 compose_sheet.py <renders> <out>` lays out the sheets.
- `sheet.py` refuses to frame the teen from the front unless the look is `silhouette`.

### Settings per character (all on the editor's "asian" base body; face = an editor face preset × mix, plus offsets)
- **teen:** 163 cm, Masc/Fem 1.7, Muscle -0.7, Fat -0.7, shoulders 33.5.
  - Face: iris ×0.6 (faceWidth -6, chinLength -8, noseLength -10). Melanin 5.
  - Hair: Silk preset #2a1b14.
  - Clothes: editor hoodie #2f3237; Blender relaxed trousers #1e2024; plain shoes #151617.
- **agent_a:** 180, age 45, M/F -1.85, Muscle 0.55, Fat 0.35, shoulders 43.5.
  - Face: orion ×0.7 (nose +8, eyes -10, mouth +4).
  - Hair: curves #2b2420, 32 mm.
  - Clothes: suit #2c2e33, shirt #e6e7e6, tie #1b1e25, dress shoes.
- **agent_b:** 168, age 34, M/F 1.55, Muscle -0.1, Fat -0.55, melanin 48, olive 15.
  - Face: noa ×0.8 (cheekbone +10, jaw -4).
  - Hair: Ponytail #1d1916, length 85.
  - Clothes: women's trouser suit #1f2534, blouse #d8dbe1.
- **agent_c:** 185, age 56, M/F -1.9, shoulders 43. After aging: Fat -1.4, Muscle 0.1 (this removes the belly the aging profile adds).
  - Face: ari ×0.8 (faceWidth -10, cheekVolume -15).
  - Hair: grey curves #8d8c89, 26 mm.
  - Clothes: suit #5a5d63, open-collar shirt #cdd3da.
- **parent:** 165, age 44, M/F 1.35, Fat 0.35, melanin 28, warmth 10.
  - Face: lena ×0.8 (noseWidth +6).
  - Hair: Waves #4a3a2e, length 92.
  - Clothes: cardigan #6b6966, top #c9c7c2, trousers #3a3d44, house shoes #4a4540.
- **deputy:** 178, age 33, M/F -2, Muscle 0.95, shoulders 45, melanin 62.
  - Face: kai ×0.8 (jaw +30, noseWidth +12).
  - Hair: curves #1c1917, 12 mm.
  - Clothes: uniform shirt #2b3038 (collar, placket, plain pockets, no insignia), trousers #1f2228, belt #101010.
- **mother:** 162, age 46, M/F 1.6, melanin 15, pheo 30.
  - Face: mira ×0.7 (eyes -6, chin +6).
  - Hair: Ponytail #2f2620, length 70, volume -10.
  - Clothes: coat #3c3b3a, top #34302e, trousers #2a2c30.

**Height check in Blender** (standing poses; the top of the body includes about 1.2 cm of sole):

| Character | Blender (cm) | Editor (cm) |
|---|---|---|
| teen | 164.9 | 163.7 |
| parent | 166.7 | 165.5 |
| agent_b (contrapposto) | 168.6 | 168.5 |
| agent_c | 186.9 | 185.7 |
| mother | 163.7 | 162.5 |
| agent_a (exported seated only) | – | 180.7 |
| deputy (exported seated only) | – | 178.7 |

### Hair
- **Women:** editor presets: Silk for the teen, Ponytail for agent_b and the mother, Waves (shoulder length) for the parent.
- **Men:** Bob and Silk groomed to 35 read as bowl cuts, so I used Blender hair curves on the exported head.
  - 30k strands, Principled Hair BSDF, bone-parented to `head`, plus a dark scalp cap.
  - In Cycles this reads as a short men's crop.
- **Brows and lashes** come from the editor for everyone.

### Where the clothes came from
- **Teen hoodie:** editor preset "Washed hoodie", with the colour set in the editor. I checked its textures: 16 tiles of 128 px, all plain weave or rib with normal maps. No print, logo or text.
- **Everything else:** built procedurally in Blender from the exported body (`tailor.py`):
  - shells taken from the body;
  - collars, lapels, plackets and cuffs;
  - plain procedural fabric with no image textures;
  - weights copied from the source body vertices.
- **Canvas high-tops:** not used. Their source (`src/clothing/night/highTops.js`) is procedural with flat colour regions (toe cap, foxing stripe, eyelets) and has no logo, patch or text region. The shape is the classic canvas high-top silhouette.
- **No cloth solver:**
  - NeDO's setup clones from GitHub.
  - The companion has no Linux route.
  - The code is GPL-3.0 (weights Apache-2.0); NeDO-Metal's licence couldn't be checked.
  - There were no garment files to import.
- MakeHuman clothes were not used.

### Fixes this session
**Cloth (`tailor.py`):**
- Weights are taken from each vertex's own source body vertex. This removed the sheets stretching from the parent's hands to her lap.
- Outer layers are lifted clear of the trousers' waistband. This stops the waistband showing through jackets and the cardigan.
- The chest centre line now follows the spine. The editor's "sitting" export leans the upper body up to 15 cm sideways, which had pushed agent_a's V and tie off centre.
- The cardigan's back neck now covers the top's neckline at the nape.
- Toes are masked inside the shoes. Toe tips had shown through the shoe toes as bright dots.
- Trouser hems now follow the shin.

**Poses (`poses.py`):**
- Teen `sit_floor`: soles and seat now meet the same floor. She had been floating 7 cm up.
- Parent `call_hold`: the phone is higher and she now looks at it.

### V2 discrepancy
- The shot plan's `basement_room.call` says: hood up, phone propped on the crate with its back to camera, hands hidden.
- Your message said: hood down with hair showing, phone in her hands.
- I followed your message. The phone is a blank dark slab held low in both hands, parented to `hand_r`, with its back turned from her and hidden by her body from behind.
- Hood-up and propped-phone variants were not built.

### Remaining gaps
- **Parent:**
  - The Waves hair cards render with pale streaks in the editor look; they read as grey strands. The stone look flattens them.
  - In `call_hold` the phone sits at mouth-to-eye height, not fully at eye level, but it is hidden by her head from behind.
  - The cardigan hem is bulky over the stool.
- **Teen:** the Silk cards look sparse and noisy on her right side when her head bows, at 32 samples.
- **agent_b:** the trouser hem gapes at the back of her bent left ankle. The contrapposto export pose is baked into the rest pose, and the hem-weight change didn't fix it.
- **Procedural clothes:** lapel and V edges and hems are ragged, collars are rough, and agent_c's jacket shoulders are bulky.
- **deputy:** no visible collar at the open V; the belt stands off his back when seated.
- **mother:** a ragged seam across the coat at the waist.
- The GLBs are uncompressed: the bpy module lacks the Draco and meshopt libraries (informational only).

### Licences and rules
- Epic data is used under the UE EULA (accepted 20 Dec 2026) and stays outside Git.
- No paid or online generation was used, and no provider keys were entered.
- The teen is never shown from the front except as a silhouette.
- I deleted three Phase-2 scratch images that showed the teen's face: `$S/beyond/out/teen-editor.png`, `teen-capture-threeQuarter.png` and `test-teen-hair-preview.png`. If my Phase-2 report pointed you to any of them, they are gone. `teen-capture-back.png` is kept.

### For memory (learned this session, not from memory)
`/tmp/cines_render.lock` can have a queue of eight or more stage shoots, each holding it for about 10 minutes. Queue a single batch under one flock with a long background timeout.
