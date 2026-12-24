# Study anymachine, anywreck, anykit, anyscene

*Helper report, 2026-11-26 06:56 UTC*

I read all four repos. I didn't change any repo files. I ran one test of anywreck on a box I made myself, and everything it wrote went to the scratchpad.

**1. anymachine: modelling props part by part** (`PIPELINE.md` Part 2, `hardsurface/NOTES.md`, `hardsurface/rig2_blender/kit/README.md`)
- **Part list first.** It goes in the script's header comment. Each real part (shell half, frame rail, hinge knuckle, handle tube) is its own mesh, touching its neighbours where the real ones would be welded or sewn.
- **Two kinds of geometry.** Anything that changes the outline is real geometry. Anything under about 8 mm (rivets, stitching, zip teeth, the handbag's lining seam) is built as `detail=True` and only baked into the normal map.
- **Fixed conventions.** Metres, long side along X, front facing −Y, origin at bottom centre. `b.stats()` reports triangles and the size error against the intended dimensions, which must stay under 5 mm. Budgets are 1,500–4,000 triangles for a prop and up to 6,000 for a big piece. Edges get one-segment chamfers; no hidden faces and no n-gons.
- **Review step.** Render the six reference directions under flat light, put them beside the reference as `review.jpg`, and list the differences. Plan a second pass, because the first is always plainer than the reference.
- **Wear.** `b.wear()` is a tiled paint texture plus chipped edges, rust in crevices, grime runs and decals. It is baked to colour, normal and occlusion/roughness/metal maps.
- **Where to start.** The helper kit is `hardsurface/dugout_blender/props_hand/_common/hs.py`, with `rig2_blender/kit/equipment/_eq.py` (`tail()`) on top. `equipment/waste_skip/build.py` is a good worked example, and its sagging-tarpaulin height-field `zt()` is a starting point for a slumped leather holdall.
- **GPU and paid parts.** The reference sheets come from GPT Image on fal, which is paid, so we'd use photos instead. The bake is already set to CPU in `hs.py`; the GPU farm was only for full 2048 bakes. Locally, use `--nobake` or `--size 1024 --spp 8`. The tile textures are already in the repo (`_tex/out`).
- **Running it with our bpy module.** The build scripts import `bmesh` before `bpy`, which fails there, so they need the launcher below. They also write their output beside themselves, so copy the kit into the scratchpad first. Pass `--noreview`, because the review step tries to start the Blender program, which we don't have.

**2. anywreck**
It runs on our CPU with the bpy module, with one fix. `wreck.py` imports `bmesh` before `bpy`, so running it directly stops with "No module named 'bmesh'". I wrote a small launcher that loads bpy first and then runs wreck.py unchanged:
```
P=$WORK
$P/bpyenv/bin/python -I $P/wrecktest/bpyrun.py /home/user/apekshik/anywreck/pipeline/wreck.py -- \
  --input case.glb --output out/case_s40.glb --report out/case_s40.json \
  --severity 0.4 --seed 7 --profile /home/user/apekshik/anywreck/profiles/steel_crate.json --tris 6000
```
- **Test result.** A 0.48 × 0.25 × 0.70 m bevelled shell with three dents took **55 s**. The surface stretched by 0.8%, inside the repo's 3% limit. The docs state no run time. My test ran without `--tris` and produced 112k triangles; I've added `--tris` to the command above so the output stays near the prop budget.
- **Inputs.** It needs a file (.glb .gltf .obj .fbx .stl .blend). It resets the scene, so it can't work on a mesh in a live scene: save the object to a .blend and pass `--object NAME`. The mesh must be a closed volume. Open sheets are refused, assemblies of rigid parts smear, and nothing tears.
- **Dependencies.** Only bpy and numpy; no keys or network. Skip `gpu_prefs.py`, which is set up for Nvidia GPUs only.
- **Rust is not baked into textures.** It comes out only as per-vertex `_wear` and `_damage` attributes, so our shaders must read them (`turntable.py` shows how).
- **Which profile fits:**
  - Scuffed steel benches, scanner housing: `steel_crate.json` or `lockers.json`.
  - Rusty bars: none fits (`shelf_rack.json` is marked as outside the method). Do a wear-only run with `--severity 0 --wear 0.7`.
  - Hard-shell suitcases: write a new profile with `"material":"thin"`, crush and bend 0, rust 0, high edge wear and grime.
  - Soft leather: the simulation treats it as sheet metal, so it doesn't fit.

**3. anykit: cohesion rules to adopt** (`agent/KIT.md`, `agent/PROMPT.md`)
- **One style paragraph** covering era, palette, materials, wear and level of detail, pasted into every prop's script header and material preset.
- **One invented maker** on every label, tag and stencil. No real brands, which matters for the handbags.
- **Real scale.** Look up each prop's real height or dimensions before modelling.
- **Check everything together.** Review all props on one sheet under the same camera and light, and redo the outliers.
- **Lineup render.** `kit/tools/present.py --only lineup --samples 32` puts every prop on a neutral ground with labels and an automatic scale bar. It reads `kit.json` and `items/<id>/<id>.glb`, and works on CPU, just slowly.
- **Critic rubric** (`agent/kit_builder.py` lines 120–150). Score 1–10 on cohesion, reference fidelity, brief, mesh quality, texture quality, assembly, scale and labels, and list up to five fixes. It passes when **no score is below 6 and the average is at least 7**, with at most 8 rounds. The repo's version calls the Claude API, which costs money, so we'd apply the rubric ourselves.

**4. anyscene: light, haze, grade, checks** (`SKILL.md`, plus the scenes' `lights.py`, `haze.py` and `grade.sh`)
- **Lighting.** Real fixtures first; fills last and weak (6–18 W), hidden from camera, glossy and transmission rays. Area lights shine along local −Z. Set `emission_sampling="NONE"` on dense glowing meshes, and re-check exposure after each new light.
  - Cold fluorescent tube (mission-control scene): colour (0.82, 0.93, 1.0), a 0.54 × 1.12 m area light just under the lens, 70 W on and 14 W dim. World colour (0.003, 0.004, 0.007), exposure −0.35.
  - Dark night interior (Tokyo scene): one 13 W tube at 0.06 × 1.2 m, AgX with "Medium High Contrast", exposure 0.95.
- **Haze.** Use uniform (homogeneous) volumes only: a noise-textured volume cost 22 s a frame against 4 s without haze. Density 0.014 for the room plus 0.032 above 2.35 m, or 0.018 in a single layer. Anisotropy 0.35, `volume_step_rate=4`, motion blur off on volumes.
- **Grade.** Grade in ffmpeg, not Blender. The Tokyo cool-night grade:
  `curves=r='0/0.03 0.25/0.235 0.6/0.63 1/0.98':g='0/0.035 0.25/0.25 0.6/0.62 1/0.97':b='0/0.055 0.25/0.28 0.6/0.61 1/0.94',hue=s=0.88,rgbashift=rh=-1:bh=1:edge=smear,vignette=angle=PI/4.6`
  Add `noise=alls=5:allf=u` for stills and `alls=7:allf=t+u` for clips. Use libx264 instead of nvenc, and the OIDN denoiser instead of OptiX. The look presets (clean, cinematic, gritty, vintage) are only names; the repo doesn't define them.
- **Checks:**
  - Mesh overlap against furniture, with the prop lifted 3 mm.
  - Prop-to-prop clashes.
  - Nothing floating more than 1 cm; drop props again after every move.
  - `pipeline/grounding.py` (`--tol 0.01 --prefix --all --fix --report`), which needs the .blend already open. Its default maximum gap is 0.6, not the 2 that SKILL.md shows.
  - Low stills from 30 cm off the floor.
  - Camera kept at least 0.45 m from surfaces.
  - Frame count checked before encoding.
- **Critic** (`builder/scene_builder.py` lines 98–122). Scores layout, props, screens/signage, materials, lighting, atmosphere, plausibility and composition; same pass bar (nothing below 6, average at least 7); also calls the API.

**5. Licences.** All four are MIT, © 2026 Apekshik Panigrahi, with identical LICENSE files. Keep that notice in anything we copy. anykit's example image is AI-generated. anyscene's generated assets aren't in the repo.

Your memory note on paid generation agrees with the brief: show the author everything and wait for approval before any paid generation.

Files are in `$WORK/wrecktest/`:
- `bpyrun.py`
- `make_case.py`
- `out/case_s40.json`
