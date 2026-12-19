# Capture scouting: My Legacy, the Chronicles Library, and the game on a phone

Scouted 19 Dec 2026 against Crownfall `claude/ecstatic-volta-9z6dfh` at `5397ab15`, in this cloud session: headless
Chromium with software WebGL2 (SwiftShader through ANGLE), 4 cores, no GPU. The scripts are in `tools/scout/`. The
stills are in `out/capture/{legacy,chronicles,mobile}/`. The run logs (events, load times, errors, and any Quest or VR
text found on screen) are in `out/capture/logs/`. The contact sheet is `out/capture/scout-sheet.jpg`.

The game repository was not edited. `git status` was clean before and after every build. The only writes were the
git-ignored `main game/dist-bacuch/` and a Bacúch checkout in the session scratchpad (`BACUCH_DIR`).

**Timing caveat.** Every load time below was measured on SwiftShader. A real GPU loads and draws many times faster.
Read the numbers as an upper bound, and as a guide to which places this machine can film.

## At a glance

| Place | Reachable here now? | Load on SwiftShader | Motion worth video | Best still | Needs |
| --- | --- | --- | --- | --- | --- |
| Main menu (Home, Play) | Yes, `:5405` | 1–7 s | Sorcerer idle, motes, tab swings | `legacy/desktop-02-menu-play.png` | Nothing |
| **My Legacy: Bacúch edition** | Yes, built into the ignored `main game/dist-bacuch/`; serve it (§2.3) | **6 min** at the mobile profile; Ultra did not open in 13 min | Village life, chimney smoke, eagle flight, time-lapse | `legacy/bacuch-mobil-1920-20-shot-4.png`, `-shot-9.png` | A GPU machine for Ultra finals; a CC BY credit line |
| House Ealdholt village (Elderbloom) | Out of the trailer (decision of 19 Dec: My Legacy is the Bacúch edition only). Not downloaded. | n/a | n/a | none | n/a (§2.4 kept for reference) |
| Chronicles: the Atlas | Yes, Home → Chronicles | 38–40 s (11 s on the phone) | The pop-up book opening | `chronicles/desktop-20-chronicles-atlas.png` | Nothing |
| **Chronicles Library entrance** | Yes | 96 s real time; a held frame 3–7 s | **A designed 6.8 s push through the doors** | `chronicles/sharp-22-entrance-held-3065.png` | Nothing |
| **Library walk and a book** | Yes | Seconds once inside; 4.5 s per sharp frame | A free camera, a book taken down, leaves turning | `chronicles/sharp-23-hall-nave-from-doors.png`, `sharp-26-book-in-hand.png` | Nothing |
| Phone (Pixel 7, iPhone 15 Pro Max) | Yes | Menu 5 s, Atlas 11 s, match 5 min | Same as desktop | `mobile/pixel-7-10-chronicles-atlas.png`, `pixel-7-33-match-in-play.png` | A generic phone frame for the composite |

The Bacúch preview server used here (`:4290`) has been stopped. The `:5405` dev server is still running, as asked.

---

## 1. Main menu (the setting for every other place)

- **Reach:** `http://127.0.0.1:5405/` (dev server, `main game/`). Tabs: Home · Play · Showcase · Settings. Play is the
  default tab. Home holds the **My Legacy**, **Chronicles** and **Herald Board** tiles.
- **Best graphics:** settings live in `localStorage['crownfall.main-game.preferences']` as JSON. The scripts seed
  `{quality:'ultra', automaticGraphics:false, renderScale:100, frameLimit:0, fullscreen:false, motion:true}`
  (`main game/src/settings-types.ts`: quality is `low|medium|high|ultra`, where `ultra` is Extra High; automatic
  graphics is off by default; render scale is 50–100). Places with no Extra High of their own (Chronicles, the hall)
  read `ultra` as High (`threeLevelQuality`).
- **Films that cover the menu:** `crownfall.opening.seen` makes startup play the short title sequence instead of the
  whole opening, and Escape skips it (`tools/scout/lib.mjs` seeds both flags). `crownfall.legacy.ealdholt-opening.seen.v1`
  stops the House Ealdholt film from playing before My Legacy (automation skips it anyway unless `?opening=legacy`).
- **Load:** from a warm dev server the menu is ready in 1–7 s. The animated sorcerer arrives a few seconds after the
  static cards.
- **Motion:** the sorcerer idles, teal motes drift, and the tabs swing panels in. That is good idle motion for a
  backdrop. Record it in real time (it is light) or under a virtual clock.
- **Stills:** `legacy/desktop-02-menu-play.png`, `legacy/desktop-03-menu-home.png`.
- **Judgement:** clean and on-brand. The Play tab (four painted cards plus the sorcerer) is the stronger frame. Home is
  good as the doorway shot into My Legacy or Chronicles: its My Legacy tile (the king on his throne) and Chronicles
  tile (the painted map) are the cut points. No Quest or VR text on either. `desktop-01-opening-titles.png` is only
  the title film under its Enter/Esc hint. Use the film file (`public/video/crownfall-opening-titles.mp4`) instead.

## 2. My Legacy

### 2.1 What "My Legacy" opens depends on the build

| Build | My Legacy opens | Needs |
| --- | --- | --- |
| Dev server or release build, no village installed (this session's 5405) | The preserved **Legacy screen**, the stylised "Bannerhold" diorama with founding, heraldry and landmarks | nothing |
| Dev server with the private village configured | The **House Ealdholt village** (Elderbloom model, `AethelgardPreview`, inherited mode) | private release `elderbloom-village-2026-11-06` |
| Release build made after `npm run assets:village:install` | The same village, bundled in `dist/legacy/elderbloom/` | the same release |
| **Bacúch edition** (`npm run build:bacuch`, mode `bacuch`) | `./bacuch/`: the House Ealdholt interface over **Bacúch 1565**'s own renderer | the public Bacúch repo (MIT), no Elderbloom |

`main game/src/App.tsx` (`enterLegacy`) leaves for `./bacuch/` in mode `bacuch`. Otherwise `legacy/LegacyLayer.tsx`
chooses the village or the Legacy screen through `shared/legacy/aethelgard/visit-route.ts`.

### 2.2 The old Legacy screen: removed from this production

A plain dev build with no village opens an older, stylised Legacy screen. It is not My Legacy, and on 19 Dec the
author asked for it to be removed: its stills and the scout code that filmed it were deleted, and the trailer shows
only the Bacúch edition.

### 2.3 The Bacúch edition (new, merged 18 Dec as PR #33)

**What it is.** A Crownfall desktop edition in which My Legacy opens **Bacúch 1565** (github.com/Simon8425/Bacuch-1565,
pinned at `15221dc8`). It is a real Slovak village of 1565, drawn in real time by its own WebGL2 renderer with a
Rust/WASM core (not three.js). The terrain comes from a LiDAR scan of the actual valley, and the mountains from
satellite height data. Crownfall lays the House Ealdholt interface over it (`src/legacy/aethelgard/BacuchPreview.tsx`,
`observer/BacuchHud.tsx`, `src/bacuch/*`): 100 residents in 20 homes from Crownfall's own crowd kit, daily routes, a
market and local trades, fires with bucket chains and repairs, a bandit raid layer, **eagle flight** (G; M for the
large map; click the map to fly there), and five composed views (overview, churchyard, well, lakeside, riverside). It
needs no Elderbloom download.

**Build and serve (done here).**

```sh
cd /home/user/crownfall
flock <lock> env BACUCH_DIR=<clean Bacúch checkout at 15221dc8> npm run build:bacuch   # without BACUCH_DIR: fetches into ./.bacuch (ignored)
cd "main game" && npx vite preview --outDir dist-bacuch --port 4290 --host 127.0.0.1 --strictPort   # preview:bacuch uses 4173
```

The Bacúch repo is public, and the session's git proxy serves anonymous reads, so the build fetched it by itself. It
does not use Git LFS: its 440 MB of game data is in parts under 50 MB, joined by `tools/data.mjs`. The build took about
4 minutes of work once it held the lock: Vite 3 s, the data join, the Bacúch page build, texture packs with sharp, and
the House interface bundle. Output: **1.5 GB** in `main game/dist-bacuch/` (1.0 GB checkout). The build notes "beech.bin
is not in git (its licence does not allow sharing): the game runs without the young beeches".

**Reach.** `http://127.0.0.1:4290/` → Home → My Legacy → the page moves to `/bacuch/`. Its loading screen reads MY
LEGACY / HOUSE EALDHOLT over a still of the Bacúch valley at dusk, with stages such as "Gathering the village" and
"Lighting the hearths". The village opens straight onto the world: no banner ceremony. A house with no save is founded
at once under the first Aethelgard arms.

**What happened on this machine** (`tools/scout/bacuch.mjs`, logs `out/capture/logs/bacuch-*.json`):

- **Ultra (`?profil=ultra`): did not open.** After 13 minutes it was still on "Lighting the hearths 86 %". That is
  Bacúch's warm-up: baking its world light and first frames in software. The run stopped at its budget
  (`legacy/bacuch-ultra-1920-99-error.png` is that loading screen).
- **Mobile profile (`?profil=mobil`): opened in 5 min 56 s** with 100 residents in 20 homes and no errors. Bacúch's own
  timings add up to 410 s; the largest are world light 28 s, trees 20 s, models 15 s, ground 13 s. It renders at
  **800×450** and upscales to the window (temporal anti-aliasing, about 1 M triangles, 292 draws). **One held frame
  (`__sk.advance(1)`) takes 3.2 s.** A Crownfall view or a Bacúch composed shot took 60–125 s to settle.
- On a real GPU, Ultra should load in well under a minute and render at full resolution. **Film the finals on a GPU
  machine.** This one can only make mobile-profile tests.

| Still | What it shows | Verdict |
| --- | --- | --- |
| `legacy/bacuch-*-01-loading-4s/30s.png` | MY LEGACY / HOUSE EALDHOLT over the painted valley at dusk, "Gathering the village" | **Good title card.** Hide the bar and the Home button, or take only the art (`src/bacuch/valley.webp`). |
| `legacy/bacuch-mobil-1920-02-arrival-ui.png`, `-10-view-overview.png` | The village from above: thatched and shingled roofs, smoking chimneys, lanes, market stalls, garden plots, with the full House Ealdholt HUD (clock 09:06 Day 1, time 1×/4×/16×, sky, bandits, Follow a villager, map, tool bar) | **Strong.** It reads as a real place. The HUD is handsome and shows the game systems, so keep one "with interface" shot. |
| `legacy/bacuch-mobil-1920-10-view-churchyard.png` | Through the lychgate: a wooden church, a robed priest, a woman and a child walking in | **Strong human moment.** Faces are simple up close, but fine at trailer pace. |
| `legacy/bacuch-mobil-1920-10-view-lakeside.png` | (named lakeside, shows the **market**) striped awnings, a weaver at a frame, potters, traders, a fenced yard in the foreground | **Very good:** a busy, living village. |
| `legacy/bacuch-mobil-1920-10-view-riverside.png` | The mill: millstone, barrel, cart, two villagers talking, a child sweeping | **Good.** It is a close, quiet beat. |
| `legacy/bacuch-mobil-1920-20-shot-9.png` | Bacúch's "The whole valley": the castle on its hill, the church, the strip fields, smoke over the roofs, forest all round | **Best establishing shot.** |
| `legacy/bacuch-mobil-1920-20-shot-4.png` | "From the castle": the village in its valley under clouds, the church tower, rolling wooded hills | **Best wide.** It looks like a real Slovak valley because it is one (LiDAR terrain). |

All Bacúch stills here still carry the HUD. The clean-plate CSS in the first version of the script did not reach the
House interface, which lives under `#root`. It is fixed in `tools/scout/bacuch.mjs`: hide `#root *`, then show
`#root .ealdholt-world, #root .ealdholt-world *` again (that subtree holds the canvas), and hide Bacúch's `#caption`,
`#controls`, `#help`, `#keys`, `#foot`, `#shotName` and `#credits`. The fix is untested here. The SwiftShader runs
were too long to repeat for it. No Quest or VR text appeared.

**A recording caveat seen in these runs.** `__sk.hold(true)` stops Bacúch's loop, but the House clock went on
(09:06 → 10:20 while held). The residents' routes run on Crownfall's own clock, and `observed.clock` drives the raid
and fire layers. For frame-exact video, also install the page virtual clock (`virtualClock` in
`tools/scout/library-sharp.mjs`). Step it by the same 1/30 s as `__sk.advance(2)`, so that the people and the valley
move together.


**The capture seam (for video).** The Bacúch renderer has its own: `window.__sk` (Bacúch `src/core/99-main.js`).

- `__sk.hold(true)` stops the real-time loop. `__sk.advance(n)` draws *n* frames of exactly 1/60 s each. This is a
  ready-made virtual clock: hold, then advance 2 frames and screenshot, per 30 fps frame.
- `__sk.shot(i, hour)` goes to Bacúch's composed view *i* (1–9: The green, The high road, Below the castle, From the
  castle, St Nicholas, The bridge and the mill, The open field, The ford, The whole valley) and renders until settled.
- `__sk.view(pos, target, fov, hour)` aims a free camera (y = null stands it 1.7 m above the ground). `__sk.time(t)` and
  `__sk.clock(v)` set the animation time and the village clock. The T key steps an hour, and H hides Bacúch's own text.
- Crownfall's five views are buttons: `[data-ealdholt-tool="views"]`, then `[data-ealdholt-view="…"]`. The eagle is
  `[data-ealdholt-tool="eagle"]` or G. `window.ealdholt` exposes `{households, people, economy}` once the village is
  live (`src/bacuch/main.mjs`).
- Quality: `?profil=ultra|stredny|mobil`, or `localStorage['bacuch-nastavenia'] = {"profil": …}`. On SwiftShader it
  picks `mobil` by itself. Add `?rest=0` to stop it resting the GPU between slow frames. Ultra draws every pixel, with
  temporal accumulation that builds the picture over frames: give a held frame several `advance` steps.
- Residents are drawn inside Bacúch's passes (Crownfall's `src/bacuch/renderer.mjs` hooks them), but their routes
  and the House clock run on Crownfall's clock, not Bacúch's. See the recording caveat below.

**Licences (Bacúch edition).**

- Bacúch code and its own generated content: **MIT**, © 2026 Simon8425 (LICENSE, shipped in `dist-bacuch/bacuch/`).
- Terrain: **ÚGKK SR DMR 5.0, CC BY 4.0**. Mountains: **Copernicus DEM GLO-30** (© DLR e.V. 2010–2014, © Airbus Defence
  and Space GmbH 2014–2018, provided under COPERNICUS by the EU and ESA). Land cover: **ESA WorldCover 2021, CC BY 4.0**.
  Photo textures: Poly Haven and ambientCG, CC0. Trees: ProcThreeTree (MIT). Fonts: OFL. (Bacúch `CREDITS.md`.)
- Bacúch's **church paintings were "generated with Google Flow"**: AI-generated pictures inside its church. Bacúch's
  own README screenshots were partly AI-upscaled. This does not touch our captures, but the author may want to know
  before a church-interior shot.
- Residents: MakeHuman CC0, Poly Haven CC0, Crownfall's own work MIT. Motion: **100STYLE, CC BY 4.0** (needs credit)
  and NVIDIA MotionBricks output (NVIDIA Open Model Agreement). Also House Ealdholt (MIT), Copper Acorn (Apache-2.0),
  ThreeUI, three.js (MIT). All of these are shipped beside the build.
- **Trailer credit line, suggested:** "My Legacy village: Bacúch 1565 by Simon8425 (MIT). Terrain © ÚGKK SR, CC BY 4.0;
  Copernicus DEM © DLR e.V., © Airbus; ESA WorldCover, CC BY 4.0. Motion: 100STYLE (Mason, Starke, Komura), CC BY 4.0."
  Nothing in these terms forbids AI review of frames.
- The build copies the full soundtrack, including **"La Fêlure Demeure"**, into `dist-bacuch/bacuch/audio/`. The
  trailer does not use it (DECISIONS: track 3 waits on its Suno plan). Capture muted.

### 2.4 The House Ealdholt village (Elderbloom): needs the private release

- **Not present locally.** There is no `private-assets/`, no `main game/.env.development.local`, and no Elderbloom
  file anywhere on this machine (the only local trace is the git tag `elderbloom-village-2026-11-06`). Port 5405 shows
  the Legacy screen.
- **The release is reachable from here.** `gh api repos/mylife-as-miles/crownfall/releases/tags/elderbloom-village-2026-11-06`
  lists 12 assets (a pre-release in a private repo). A HEAD request for one asset with `Accept: application/octet-stream`
  answered **302 to release-assets.githubusercontent.com**: the session proxy authorises the download. `gh auth status`
  calls GH_TOKEN invalid, but the proxy adds the credential. Nothing was downloaded. (The v5 capture report said this
  release could not be fetched. That is no longer true.)
- **What it would take** (about 238 MB for all 12 assets; the desktop route needs about 176 MB: the 174 MB GLB, a
  2.1 MB pond HDR and metadata):
  1. `gh release download elderbloom-village-2026-11-06 -R mylife-as-miles/Crownfall -D private-assets/elderbloom`
     (in the Crownfall root; `private-assets/` is git-ignored). Prefer this to `npm run assets:village:install`. That
     script fetches with Node's `fetch` and a Bearer token from `GH_TOKEN` or the git credential, and Node does not go
     through this session's HTTPS proxy unless told to (`NODE_USE_ENV_PROXY=1`). The token here is also not valid on
     its own.
  2. `npm run assets:village:install -- --verify-only` checks every SHA-256 against `scripts/private-village-release.json`
     and writes `installation.json`.
  3. Either `npm run assets:village:configure` (writes the ignored `main game/.env.development.local` with
     `VITE_ELDERBLOOM_PREVIEW_URL=http://127.0.0.1:4188/` plus the pond probes; the dev server's village service on
     4188 then starts with Vite; the running 5405 server must restart to read it), or a separate release-style build:
     `npm run build` (copies the GLB into `main game/dist/legacy/elderbloom/`), served on its own port.
  4. Shoot with `?ealdholtFilm=1` (dev only). It exposes `window.__ealdholtFilm` (`take`, `pose`, `clock`, `state`,
     `render`) in `src/legacy/aethelgard/village-view.ts`: camera pose, the sky's minute, animation seconds and
     residents' time per frame, plus a settle check. That is a full virtual clock. The finished pipeline is
     `claude-game/crownfall-ealdholt-opening/tools/shoot.mjs`. It hard-codes a Windows `PLAYWRIGHT_FROM` path (set
     that env var), and it needs `out/ground.json` from `tools/ground.mjs`. It also takes free poses (`--scout scout.json`).
- **Licence: Fab Standard License with NoAI.** The village may be rendered locally and shipped inside the game
  (creator, 13 Nov, `docs/licensing/ELDERBLOOM_RELEASE_USE.md`). **No village frame or model may go to any AI or outside
  service.** That has a practical consequence for this pipeline: **an agent must not open Elderbloom frames with its
  image-reading tool**, because that sends the picture to a model. Judge those frames by human review or by numeric
  checks (histograms, black-frame and difference tests), keep them under a separate folder
  (`out/capture/legacy/elderbloom/`, which `tools/scout/sheet.py` skips), and never put them in a sheet an agent reviews.
  The same applies to the existing film below, and to `main game/public/assets/legacy/ealdholt-loading.webp` (a still
  from that film). No frame of either was opened in this scouting.
- **The finished film:** `main game/public/video/crownfall-ealdholt-opening.mp4` (also in `out/footage/films/`):
  1280×720, 30 fps, 30.0 s, H.264 + AAC, drawn by the game's own renderer. Before dawn over the woods, a low run through
  the lanes and over the pond, a climb through the trees, a spiral round the church, and the HOUSE EALDHOLT title in
  gold (`public/video/SOURCES.md`). Usable as reference, or as footage at 720p (v5 used 4.6 s of it at 0.8×). The
  1080p master is **not** on this machine: `claude-game/crownfall-ealdholt-opening/` holds the tools but no `out/`. A
  1080p re-shoot needs the private release (step 1–4). The low run's camera follows FIRST BLOOM (Leonxlnx), which
  states no licence: "reuse to be confirmed with its author".

## 3. The Chronicles Library

- **What it is.** Chronicles opens on **The Atlas**: a real-time 3D pop-up book whose open pages are a painted relief map
  of the four powers (Korvenia, Aethelgard, Kwind-09, Solforiz, the Scorched Caliphate, the Sump-Levels), with markers.
  The other tabs, *The Interregnum* (a timeline) and *The Laws of the Gambit* (articles), are text lists. Top right,
  **THE CHRONICLES LIBRARY** is the encyclopedia, built as a library: **227 books (about 270,000 words)** on shelves by
  power (Aethelgard, Korvenia, Solforiz, Kwind-09, Between the Powers, Sources) (`docs/chronicles/ENCYCLOPEDIA.md`).
  Opening it plays an **entrance** in real-time three.js (`src/chronicles/library/hall/`): carved doors under THE
  CHRONICLES LIBRARY lintel, statues in niches, lanterns, the doors swing in on dust and lamplight, the hall's
  chandeliers light one by one, and the view walks in down a red carpet. Then you **walk the hall** (WASD, mouse, R/F
  look up and down, Shift hurry), aim at a book to see its card, press **E to take it down** and read it in your
  hands, turning its leaves, or press Tab for the list view.
- **Reach.** Home → Chronicles (`.home-tile[aria-label="Chronicles"]`). There is no direct URL outside the Quest
  embedding (`questDesktopScreen` needs `embedded=1`, which is ruled out). The library button is
  `.chronicles-encyclopedia-open`. Hovering or focusing it builds the hall ahead of the click
  (`library/hall/index.ts` `prepareHall`; `hallStatus()` reads `ready`). Without a built hall, the entrance falls back
  to CSS doors. The first entry plays the `full` entrance and later entries the `short` one (reduced motion: `still`).
  Selectors: `.enc-room[data-walk]` while walking, `.enc-room[data-holding]` with a book in hand, `.enc-shelf` (a
  shelf in the list; in the hall, clicking it walks you there).

- **Load (SwiftShader, 1920×1080):** the Atlas book is open **38–40 s** after the Home tile click (11 s on the
  phone, which draws far fewer pixels). Hovering or focusing the library button builds the hall in **3.3 s**. The
  first entrance of a session (`full`) lasts **6.8 s of its own clock**: `.ent[data-timing]` = 700 doors, 1,100
  opening, 3,611 hall, 1,400 arrival. Later visits play the shorter `short` style. On this machine the entrance took
  **96 s** of real time from the click to the walk (122 s on the phone), because each frame advances its clock by at
  most `MAX_STEP`. With a book aimed, E puts it in your hands in a few seconds.
- **Motion:**
  - **The Atlas** opens as a pop-up book. Its relief map rises out of the pages. It is a short, ready-made move.
  - **The entrance** is the best designed camera move outside the chess match. The camera pushes through the
    carved doors as they swing open and the lamps come on one by one. It also has its own sound.
  - **The walk** is a free first-person camera, so any dolly can be posed (see §5).
  - **The book** opens its cover and turns its leaves, by key or by dragging.
- **Stills (real time):**

| Still | What it shows | Verdict |
| --- | --- | --- |
| `chronicles/desktop-20-chronicles-atlas.png` | The Atlas: the pop-up map book, the three tabs, the CHRONICLES LIBRARY button | **Strong.** Rich colour, reads at a glance. A cut point. |
| `chronicles/desktop-22-library-entrance-01200 … 14000.png` (6) | Carved doors under the lintel, statues in niches, lanterns; the doors open on a chandelier-lit hall full of dust | **Strong composition, soft pixels.** The hall drops to 35 % resolution on slow frames. "ENTER · GO STRAIGHT IN" sits at the bottom (hide `.ent-skip`). |
| `chronicles/desktop-23-library-hall.png` | Arrival pose: the Aethelgard bookcase, candles, a brass shelf plaque, two jewelled tomes, an aimed-book card | **Good, but dressed in UI:** top bar (breadcrumb, search, Chronology, Notebook, Return to the Atlas), a faint section list on the left, the key-hint bar, and the card. |
| `chronicles/desktop-24-library-walk.png`, `-25-library-shelf.png` | Three seconds of W: close to the Houses-and-lineages shelf; readable spines ("House Lashwyn", "House Iseribald"…); card "Rookeries and the Wyrm-Geld" | **Good close-up.** 25 is nearly the same frame as 24 (the shelf click sent the visitor where they already were). |
| `chronicles/desktop-26-library-book-in-hand.png` | The book held open: a crimson cover with the crown, "From the shelves of Aethelgard, shelf mark 610"; the title page "Rookeries and the Wyrm-Geld", *Disputed*, *Working proposal*, "Years 3–33 · 6 min read" | **Strong insert.** It says "a real library you can read" in one frame. The text is soft at this resolution. |
| `chronicles/desktop-27-library-book-page.png`, `-28-…page2.png` | Two-page spreads of dense text with headings and red cross-links | **Usable only in motion** (a page turn). As a still the text is too small and soft to read. |

**Sharp stills: both capture seams tested** (`tools/scout/library-sharp.mjs`, logs `library-sharp-1.json` and
`run-library-sharp-1.txt`). The real-time stills above are soft because on slow frames the hall drops to 35 %
resolution. Both seams that a recording would use give **full 1920×1080, clean frames**:

| Still | How | Verdict |
| --- | --- | --- |
| `chronicles/sharp-22-entrance-held-0272.png` | `.ent[data-hold]=272`, the doors still shut | Good. The Atlas interface still shows faintly over the facade: that is the designed cross-fade, so start a clip after about 500 ms or use it as a dissolve. |
| `…-held-1362.png` | The doors swinging in on a chandelier, the rose window, dust in the light spilling down the steps | **Hero frame.** |
| `…-held-2180.png` | At the threshold: the steps, the lanterns, the hall glowing beyond | **Strong.** |
| `…-held-3065.png` | Through the doorway down the nave: the red carpet, chandeliers, the nation banners (Solforiz, Between the Powers, Sources, Kwind-09), the gallery | **Hero frame: the Chronicles shot.** |
| `…-held-3950.png`, `-4904.png` | Inside, down the carpet: the banners of all four powers, the globe, the reading desk, the end wall of books | **Hero frames.** |
| `…-held-5857.png`, `-6607.png` | The arrival turn to the Aethelgard case, its brass plate, red spines with readable titles | **Very good** close-ups. |
| `chronicles/sharp-23-hall-nave-from-doors.png` | Virtual clock plus `crownfall:library-place` `{x:0, z:-1.8, yaw:0, pitch:0.06}` | **Hero frame**, the symmetrical nave. |
| `…-hall-nave-chandeliers.png` | `{x:0, z:-5.5, pitch:0.3}`: tilted up to the chandeliers, the rose window, the gallery banners | **Strong.** The vault above the ribs is plain black. |
| `…-hall-bay-three-quarter.png` | `{x:-2.6, z:-6, yaw:-0.75}`: the gallery and the Kwind-09 and Korvenia bays at three-quarter, the rose window at left | **Strong**, with depth. |
| `…-hall-back-to-the-doors.png` | `{x:0, z:-24.5, yaw:π}`: from the far end, back to the doors, with the hourglass desk and globe in front | **Good.** The open doors read as a black hole, so use it as an end-of-scene frame. |
| `chronicles/sharp-25-shelf-korvenia.png` | Virtual clock, at the Korvenia case: purple spines with readable titles ("House Corvaille", "Le jeu des Rois Morts", "Veiled Succession") | **Very good** insert. |
| `chronicles/sharp-26-book-in-hand.png` | Virtual clock, second run (`SHARP_ENTRANCE=0 SHARP_VISTAS=0`, log `run-library-sharp-book.txt`): at the arrival pose, E takes "Grain, Roads and Iron". The crimson cover with the crown ("From the shelves of Aethelgard, shelf mark 830"), the title page with *Recorded* and *Working proposal*, "64 BF – Year 33 · 6 min read" | **Hero insert.** Sharp and readable, with no chrome. |
| `chronicles/sharp-27-book-page.png` | ArrowRight: the first spread, "The seam of barley", "What the land yields", with red cross-links (wyrm-geld; Coin, Chit and Memory) | **Strong.** The text is now crisp enough to read in a 1 s hold. |

Under the virtual clock a drawn 1080p hall frame costs **4.2–5.2 s** on this machine. A held entrance frame costs
3–7 s. Undrawn steps (`__skipDraws`) cost about 0.06 s.


- **Quest or VR:** none found on any Chronicles screen.


## 4. The game in a mobile browser

**How the phone build works.** On a phone, `main game/src/MobileLandscape.tsx` loads the whole desktop game into
`iframe[data-crownfall-desktop]` (the same URL plus `display=desktop`) and scales it to fit. On the Pixel 7 the frame
lays out at **1726×720** (it widens to the phone's 2.4:1) and is shown at `scale: 0.5`. Every control lives inside
that frame. That is why `page.getByRole('button', {name: 'Local Duel'})` never matches on the page itself. Use
`contentFrame()` and touch taps aimed through the frame's bounds, as `tools/scout/mobile.mjs` and the game's
`scripts/boot-helpers.mjs` do. Devices are Playwright's named devices with their own deviceScaleFactor, which is not
overridden.

**Pixel 7 landscape** (viewport 863×360 CSS, screen 915×412, DPR 2.625, Chromium, touch; stills 2265×945 px; log
`out/capture/logs/mobile-pixel-7-menu-chronicles-match.json`). From a warm dev server: the menu is ready in 5 s, the
Atlas in 11 s, the library walk 122 s after the tap, and the match is ready 302 s after Start match (SwiftShader).

| Still | What it shows | Verdict |
| --- | --- | --- |
| `mobile/pixel-7-01-menu-play.png` | The Play tab at 2.4:1: Classic, Local Duel, Chapters, Online Duel, the lesson buttons, the sorcerer large at right | **Very good.** The wide layout suits a phone frame. The faint "Not now" sits on the sorcerer's hand again. |
| `mobile/pixel-7-02-menu-home.png` | My Legacy, Chronicles and Herald Board tiles, the sorcerer | **Very good.** |
| `mobile/pixel-7-10-chronicles-atlas.png` | The pop-up map book, crisp at phone density | **Excellent:** the best phone still. |
| `mobile/pixel-7-11-chronicles-entrance.png` | The library facade: lintel, doors, statues, lanterns; "ENTER · GO STRAIGHT IN" | **Strong** (hide the hint). |
| `mobile/pixel-7-12-chronicles-library.png` | The arrival at the Aethelgard case, with its card and the full walk chrome | **Good but busy.** |
| `mobile/pixel-7-30-match-setup.png` | Local Duel: the Eclipse and Violet Night cards, Aethelgard vs Solforiz, the clock choices | **Clean UI shot.** |
| `mobile/pixel-7-32-match-board.png` | The Eclipse board, both armies, the match HUD (players, Undo, Flip board, Sound, Resign, Rematch, Back to Play, Moves) | **Good.** The arena rocks at the top edge are coarse. |
| `mobile/pixel-7-33-match-in-play.png` | After 1. e4 e5, a Solforiz pawn's line under the board: "You're a terrible liar." | **Good:** the talking pieces read even on a phone. A thin light focus outline runs round the frame's edge, so crop 2 px. |
| `mobile/iphone-15-pro-max-01-menu-play.png`, `-02-menu-home.png` | iPhone 15 Pro Max landscape (viewport 814×380, DPR 3, the iOS Safari user agent, drawn by Chromium; stills 2442×1140 px). The frame lays out at 1542×720 at scale 0.528. | **Very good.** These are the same menus at 2.14:1. Rendered by Chromium with an iPhone profile, not by WebKit, so this is not proof of Safari behaviour. |

Notes from the phone runs:
- **The keyboard hints** (Q/E, Enter/Esc, WASD) show on the emulated phone. Playwright's touch emulation did not switch
  the game to touch prompts. Check on a real phone before filming. A trailer composite may want them hidden anyway.
- **The match opening is skipped under automation.** `MatchExperience.tsx` drops it when `navigator.webdriver` is
  set, unless the URL has `?opening=match`. This matters to the chess rig as well.
- **Automation pitfall, fixed:** in the first phone run, Playwright's `hover()` and an element `scrollIntoView` on the
  library button scrolled the game document sideways. The phone showed a 209-px strip of the picture and dark
  everywhere else (those stills were deleted; the log is `logs/old/run-mobile-pixel7-scrolled.txt`). The script now
  taps without scrolling, prepares the hall by focus, and checks both documents' scroll before every shot. The rerun
  needed no reset. This is a capture artefact, not seen with plain taps. The game's own `scrollIntoView({inline:
  "center"})` in `Encyclopedia.tsx` (seeking a book in the list view) could in principle do the same on a phone.
  That is untested.
- **My Legacy on a phone** (the Bacúch edition) was not filmed: the dev server on 5405 is not the Bacúch build. In the
  Bacúch build, `enterLegacy` calls `window.location.assign("./bacuch/")` from inside the frame, so Bacúch would load
  inside the scaled desktop frame. That is untested on a phone. Battlefield history being desktop-only was expected
  and not checked.
- No Quest or VR text on any phone screen.

**For a phone frame composited later:**
- **Pixel 7:** a 2400×1080 panel (20:9) is 915×412 CSS px at 2.625. In Chrome, landscape, the page gets 863×360 (the
  still above, 2265×945 px). Tapping Local Duel asks for **fullscreen** on Android, so in a match the game fills the
  whole 915×412. For a faithful fullscreen frame, keep the named device and set only `viewport: {width: 915, height:
  412}` (DPR stays 2.625 → 2402×1082 px).
- **iPhone 15 Pro Max:** a 2796×1290 panel is 932×430 pt at 3×. Safari on iPhone has **no document fullscreen**, so its
  bars stay. In landscape the safe area is inset about **59 pt left and right** (the Dynamic Island side and the
  rounded corners) and **21 pt at the bottom** (the home indicator). Playwright's landscape viewport, 814×380, is
  already 932 − 2×59 wide.
- The page uses `viewport-fit=cover`, and `.desktop-viewport` is padded by `env(safe-area-inset-*)`. Playwright reports
  0 for every inset, so the emulated stills have no padding. In the composite, place the still inside the safe
  rectangle and fill the side bands with the page's near-black background. There is no web manifest, so the game
  always runs in the browser, never as an installed app.
- Draw a **generic** phone (rounded rectangle, punch-hole camera), not a branded Pixel or iPhone render, and never one
  made with a generative tool from our frames. Leave the HUD in for the match shot: it proves the full game runs on a
  phone.


## 5. How to record each place as video

Software WebGL cannot draw these places at 30 fps, so record them **frame by frame**. Step a clock, take a
screenshot, then join the frames with ffmpeg. Real-time recording (Playwright `recordVideo`, or a screencast) gives
stutter here and is only good for checking framing. On a machine with a real GPU, real-time capture with OBS works for
everything except the shots that need a controlled camera.

| Place | Clock | How |
| --- | --- | --- |
| Menu (sorcerer, motes, tab swings) | Virtual | Install `initScript()` from `main game/scripts/verify-cinematic-replay.mjs` with `addInitScript`. It replaces `performance.now`, `requestAnimationFrame`, the timers and `AudioContext.currentTime`. Then call `__clock.go()`. Per output frame: `__clock.step(1000/30)`, flush, screenshot. Copied in `tools/scout/library-sharp.mjs` (`virtualClock`, `steps`). |
| Chronicles Atlas (the book opens) | Virtual | Install the clock before the Home tile click. Step undrawn (`__skipDraws`) while the assets load and `.chronicles-stage` reaches `data-book-state="opening"`. Then draw and save every step until it reads `open`. |
| Library entrance (6.8 s on the first visit) | **Held**, or virtual | **Held:** set `.ent[data-hold]` to *k* × 33.3 ms for *k* = 0…204. Wait for the redraw (`.ent` regains `data-travel`), then take the screenshot. A held frame is drawn once at full resolution, and the pose and the dust are functions of that time, so each frame comes out the same every time. Hide `.ent-skip`. Proven in `library-sharp.mjs` (§3). The entrance's own sound is lost this way, which does not matter under the trailer's music. |
| Library walk (dolly down the nave, past the cases) | Virtual | `window.__hallChecks = true`. Per frame: dispatch `crownfall:library-place` with `{x, z, yaw, pitch}` on your camera path, step one drawn frame, take the screenshot. Under the virtual clock every frame "takes" 16.7 ms, so the hall's dynamic resolution stays at full. Hide the walk's chrome with the CSS in `library-sharp.mjs`. The hall runs along −z: x ±4.5 m, z from −1 (just inside) to −27.4 (the far end), eye 1.6 m above a 0.48 m floor, chandeliers at y 4.7, the gallery at 3.2 (`hall-geometry.ts`, `hall-layout.ts`). |
| Book taken down, leaves turning | Virtual | Aim at a book (stand in front of a section, or click its shelf in the list), press E, and step until `.enc-room[data-holding]`. ArrowRight turns a leaf. A scripted mouse drag across the book turns it under the pointer for a slower, controlled turn. |
| Bacúch village, eagle flight | Bacúch's own | `__sk.hold(true)`. Per 30 fps frame: set the camera (`__sk.view(pos, target, fov, hour)`) or let the eagle fly, then `__sk.advance(2)` and take the screenshot. Hide Crownfall's HUD with CSS and Bacúch's own text with H. See §2.3 for the cost on this machine. |
| Elderbloom village | Its own (`?ealdholtFilm=1`) | `window.__ealdholtFilm` plus `crownfall-ealdholt-opening/tools/shoot.mjs`, rendered locally. Review by humans only (NoAI). |
| Phone | Virtual, **inside the frame** | The game runs inside `iframe[data-crownfall-desktop]`. `addInitScript` also runs there, so take the clock from the frame (`contentFrame().evaluate(() => __clock…)`), not from the page. Screenshot the page at the device size and composite the phone around it later (§4). |

**Recording cost on this machine** (drawn frames at 1920×1080): the library hall and its entrance cost about **4.5 s a frame**: a 4 s shot at 30 fps
(120 frames) takes about 9 min, and the whole 6.8 s entrance (204 frames) about 15 min. Bacúch at the mobile profile
costs 3.2 s per `advance(1)` (800×450), so about 6.3 s per 30 fps frame and 13 min per 4 s. **Ultra does not load
here at all.** The phone's menu and match were not timed per frame. Anything at Ultra, and every Bacúch or Elderbloom
final, belongs on a GPU machine. The library and its entrance can be finished here, overnight if need be.


## 6. Licence limits in one place

| Place | Whose and what licence | Trailer use | May an agent look at frames? |
| --- | --- | --- | --- |
| Menu, match, Chronicles Atlas | Crownfall's own work (the map is the creator's painting) | Yes | Yes, for review. Never to a generative service (DECISIONS). |
| Chronicles Library hall | Crownfall code. Surfaces: Poly Haven **CC0**. Rug, runner, rose window, book covers, manuscript pages, guardian statue and candlestick: the creator's own *Astra – The Great Library*, used with permission (21 Nov). The 2D art there is **AI-generated** per its README (`public/assets/chronicles/library/sources.json`). | Yes | Yes, for review. Same rule. |
| Bacúch edition | Bacúch **MIT** (© 2026 Simon8425). Terrain **CC BY 4.0** (ÚGKK SR). Copernicus DEM (© DLR, © Airbus). ESA WorldCover **CC BY 4.0**. Residents CC0/MIT. Motion **100STYLE CC BY 4.0** plus NVIDIA MotionBricks (Open Model Agreement). Church paintings **AI-generated** ("Google Flow"). | Yes, **with the credit line** in §2.3 | Yes. Nothing forbids it. |
| House Ealdholt village (Elderbloom) and its 30 s film | **Fab Standard License + NoAI**. The creator allows rendering it and shipping it in the game (13 Nov). The film's low-run camera came from FIRST BLOOM, which has **no stated licence**. | Rendered locally, yes. Confirm the FIRST BLOOM camera with its author or re-shoot with our own path. | **No.** No AI, no outside service, no agent image review. Humans or numeric checks only. |
| Music in the builds | The Bacúch build copies the whole soundtrack, including **"La Fêlure Demeure"** (Suno) | **Excluded** for now (DECISIONS) | n/a. Capture muted. |

The rule for Quest and VR holds everywhere: no headset, no `?embedded=1`, no VR buttons. None of the screens scouted here
showed Quest or VR text (each run's log has a `quest` list, and all are empty). The Chronicles URL route that skips the
menu needs `embedded=1`, so it is **not** used. Always enter through the Home tile.


## 7. Recommended trailer moments outside the chess match

In trailer order, after the chess beats. My Legacy in this trailer is the Bacúch edition only (19 Dec). The production
clips filmed from these recommendations are in §8.

1. **The doorway: the Home tab** (`legacy/desktop-03-menu-home.png`). Hover, then click the My Legacy tile and the
   Chronicles tile. This is a 1 s bridge from the chess menu into the other two worlds. It films easily (it is light).
2. **My Legacy reveal: the Bacúch valley wide** (`bacuch-mobil-1920-20-shot-4.png` "From the castle",
   `-shot-9.png` "The whole valley"). A slow push over the smoking roofs, or the **eagle flight** (G) swooping down
   the valley. This is the strongest new image in the game outside the board. Shoot the final at Ultra on a GPU
   machine with `__sk.hold/advance` and the virtual clock. Clean plate, then the HOUSE EALDHOLT title.
3. **The living village** (`-view-lakeside.png` market, `-view-churchyard.png`, `-view-riverside.png` mill). Three
   1.5 s cuts of people at work, and one shot **with the HUD** (clock, 1×/4×/16× time, Follow a villager, Lure
   bandits) to say "this is your house and your people". If the time allows, a time-lapse of the sun crossing the
   valley (the HUD's 16× "fleet" button, or Bacúch's `__sk.clock` for the sky alone) would be a striking transition.
4. **The Chronicles Library entrance.** The carved doors swing open, the chandeliers light one by one, and the camera
   pushes down the carpet. It is a designed 6.8 s camera move with sound, and it renders frame-exact at full resolution
   through `.ent[data-hold]` (`chronicles/sharp-22-entrance-held-*.png`). **The best Chronicles shot.**
5. **A book taken from the shelf** (`desktop-26-library-book-in-hand.png`). The cover opens, then a leaf turns. Pair it
   with a super ("227 books · 270,000 words"). Shoot it on the virtual clock so it stays sharp.
6. **The Atlas opening** (`chronicles/desktop-20-chronicles-atlas.png`). The pop-up book unfolds its painted map. Use
   it as a 1–1.5 s cut before the library, or as the Chronicles title card.
7. **Phone frame:** the menu and a match inside a phone mockup, for the "plays in the browser, even on a phone" beat
   (§4).

**Avoid:** the dense two-page text spreads as
still frames; any real-time screen recording from this SwiftShader machine (it is soft and stuttery); the
**"La Fêlure Demeure"** track bundled into the Bacúch build.


---

## 8. Production shots (24 fps), 19 Dec

Each shot is a PNG sequence in `out/capture/<place>/<shot>/f%05d.png`, kept, and an MP4 next to it
(`tools/scout/encode.sh`: libx264, crf 16, yuv420p, 24 fps). The phone's 2265x945 frames lose one column and one row in the
MP4 (yuv420p needs even sizes). Seconds per frame is wall time on this machine (SwiftShader, 4 cores, no GPU): the
drawing plus the grab. Boot time is not included. Every frame was checked with `tools/scout/framediff.py` (change from
frame to frame, which flags pops and frozen frames) and by looking at sheets of frames.

| Shot | File | Frames (s) | s per frame | Problems and notes |
| --- | --- | --- | --- | --- |
| Library entrance push | `out/capture/chronicles/library-entrance.mp4` | 164 (6.83) | 3.78 | Clean: everything but the entrance hidden, black behind it, no "press" hint. Each frame is held sharp (`.ent[data-hold]` = k/24 s) at full resolution, so it is deterministic. It fades up from black over f0–f7, as the game does. There are no pops; the fastest change is the turn to the bookcase at f133. The composition is the game's own: at the start the lintel sits high, and a 2.39:1 crop would cut the CHRONICLES LIBRARY inscription. |
| Library nave dolly | `out/capture/chronicles/library-nave.mp4` | 108 (4.50) | 4.97 | Virtual clock plus `crownfall:library-place` each frame: z from −2.0 to −7.2, pitch from 0.10 to 0.17, a 0.3 m rise. Linear, so it cuts in and out at any point. The canvas is a full 1920x1080 on every frame, with no dynamic resolution drop. The change per frame is even (median 5.6, max 6.0): no pops. The nearest chandelier touches the top edge, and a 2.39:1 crop would take its top. |
| Book taken down, a page turned | `out/capture/chronicles/library-book.mp4` | 110 (4.58) | 4.04 | The arrival pose. E is pressed at f6, the book is in the hands at f51, and ArrowRight is pressed at f77. **At f43–46 the plain pages switch to the typeset reading spread** (the game's reading layer comes in, and the left page turns red) in two steps: cut around it (f0–42 is the take-down, and f47–109 is reading plus the page turn). The f27→28 step is the cover swinging open. |
| Chronicles Atlas opening | `out/capture/chronicles/chronicles-atlas.mp4` | 90 (3.75) | 0.90 | Only the Atlas canvas is shown (UI hidden, dark ground). The book is closed until f3 and opens with an ease-out to about f46, then settles. **At f75 the map's 3D markers appear in a single frame** (the game shows them once the book can be used): trim at f74 if unwanted. |
| Bacúch: the whole valley and the castle | `out/capture/legacy/bacuch-valley.mp4` | 120 (5.00) | 3.04 | Bacúch view 9 pushed a tenth of the way in and craned down 6 m, with the castle on its hill. The interface is hidden; the fix is confirmed by `legacy/bacuch-clean-test.png`. Mobile profile, drawn at 904x509 and scaled up to 1920x1080 by the temporal pass, so it is softer than the library. 09:10, a morning haze that lifts a little over the shot. No pops (median change 0.6). Residents walk at 1.15 m/s, the right pace. In this run the virtual `Date.now` returned fractions of a millisecond, and the village store refused them (100 page errors, "Population time and generation must be safe nonnegative integers"). The residents still walked normally, and the fix (whole milliseconds) went into the village run. The village took 9.4 min to load. |
| Bacúch: a low move through the village | `out/capture/legacy/bacuch-village.mp4` | 96 (4.00) | 3.8 | A slow sideways move along the market fence at eye height (1.8 m), from Crownfall's lakeside view, fov 53. Residents walk through the market at 1.15 m/s and the fence slides past in the foreground. The interface is hidden. Mobile profile at 904x509, as in the valley shot, so it is just as soft. 09:08 in the game. No population errors once `Date.now` was rounded. No pops (median change 4.35, highest 5.25). One resident jumps 0.8 m between f94 and f95 (19.8 m/s), but the jump is not visible in frame. If it shows in the edit, drop the last frame. The village took 6 min to load. |
| Phone: a capture in a Local Duel (Pixel 7) | `out/capture/mobile/phone-capture.mp4` | 108 (4.50) | 2.7 | The real phone screen with the interface on. Eclipse with the full look package (ultra, 1920x800 drawing buffer, `look: true`). 1. e4 d5 are played off camera, and 2. exd5 at f8. **The duel camera triggers on a phone**: a camera cut at f25 (the one large change, by design), then "Skip fight" and the subtitle "Wait, wait! I'm not ready to die!" The blow lands in the game's grey slow motion at f66–69. **Blood from f72: end the shot by f71** (violence rule in DECISIONS). No keyboard hints, no focus outline. The first drawn frame took 140 s (shaders). |
| Phone menu still | `out/capture/mobile/pixel-7-menu-clean.png` | 1 | — | 2265x945, the Play tab. No Q/E chips, no Enter/Esc hints (`showHints: false`, plus `.controller-hints` hidden), no focus outline. For the phone-frame composite. |

**How the clocks were held.**
- **Library entrance:** the entrance's own hold seam.
- **Nave, book and Atlas:** a virtual clock over `performance.now`, timers and `requestAnimationFrame`, stepped 1/24 s
  per frame.
- **Phone:** the chess rig's harness, `tools/capture/harness.mjs`, in the game's frame, stepped as three steps of
  1/72 s per frame with only the last drawn. The phone's dynamic resolution aims at 60 fps and would cut the picture to
  78% at a steady 24.
- **Bacúch:** every page clock is virtual, including `Date.now` (which the village store reads), and the scene is held.
  Each frame steps Crownfall's clock by 1/24 s, places the camera, and draws one picture with `__sk.turn(1/24)`. Both
  sides keep the same time, and the residents walk at their real pace.

**Scripts.**
- `tools/scout/shots-library.mjs` (`SHOTS=entrance|nave|book|atlas`; resumes by frame number)
- `tools/scout/shots-bacuch.mjs` (`MOVES=valley|village`, `PX=`)
- `tools/scout/shots-phone.mjs`
- `tools/scout/encode.sh`
- `tools/scout/framediff.py`

Run logs: `out/capture/logs/run-shots-*.txt` and `shots-*.json`.
