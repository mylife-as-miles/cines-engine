# Sound credits: POV: Your Entire Life Starts Next Monday

Everything below is what the final mix (`out/mix.wav`) actually plays. `audio/sfx/plan.json` gives each effect's source, licence and how it was made. No real brand's, app's or shop's sound is used.

## Voice

The narration is the author's own recording (`audio/vo/voice.flac`, 24 kHz mono). It is used whole.

## Music

The score was composed in code for this video (`tools/score_compose.py`; see `audio/score/SCORE.md`). It uses no Lyria, no other music model and no paid request, and it quotes no existing tune.

**The sampled instruments the score plays.** They come from TWELVE's bank (`ai-film/twelve/audio/score/bank/`; its `CREDITS.md`):

| Instrument | Library | Licence |
|---|---|---|
| Grand piano | **Salamander Grand Piano V3** by Alexander Holm (velocity layers 4, 8 and 12, from npm `@audio-samples/piano-velocity4`, `-8` and `-12`) | **CC BY 3.0** |
| Upright piano | **VSCO-2-CE** (Versilian Studios Chamber Orchestra 2, Community Edition), recorded by Sam Gossner and Simon Dalzell, with sample cutting by Elan Hickler (Soundemote) | CC0 1.0 |
| Cello section | **VSCO-2-CE**, same credit as above | CC0 1.0 |

**Not used.** TWELVE's bank also holds the tonejs-instruments contrabass, organ and trumpet (CC BY 3.0). The score does not play them: its bass is General MIDI acoustic bass.

**The soundfont.** The score's General MIDI band is **FluidR3_GM** by Frank Wen (**MIT** licence), played by fluidsynth 2.3:
- marimba, kalimba, acoustic bass, pizzicato strings;
- clarinet, bassoon, muted trumpet, trumpet, trombone, French horn, brass section;
- vibraphone, glockenspiel, celesta, timpani;
- the GM percussion kit.

**The room.** TWELVE's `room` (0.8 s), made in code.

**Description line, ready to use:** Music composed in code for this video, played on the Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0), the VSCO-2 Community Edition upright piano and cellos (Versilian Studios, CC0) and the FluidR3_GM soundfont by Frank Wen (MIT).

## Effects new for this video

These 18 are made by `tools/synth_sfx.py --monday`. Each was checked with earshot (`audio/sfx/check.json`).

### Synthesised in code (no licence needed)

| Effect | What it is |
|---|---|
| `alarm_ring`, `alarm_ring_short` | A twin-bell alarm clock: a hammer between two steel bells, 18 strikes a second, with the hammer's buzz and the case's rattle. |
| `shrink_zip` | A slide whistle falling from 1.8 kHz to 450 Hz. |
| `juggle` | Four swishes (the library's synthesised `whoosh_2`, re-pitched), each caught by a soft clap. The clap is the library's `clap`, earshot `clap/hands`, learned from "Solo Clap" by OwlStorm, https://freesound.org/people/OwlStorm/sounds/151219/, CC0. |

### Played on FluidR3_GM (Frank Wen, MIT) through fluidsynth

| Effect | What it is |
|---|---|
| `stare_sting` | A pizzicato "dum", then a xylophone "tink". |
| `choir_ahh` | GM choir aahs on E-flat major, with a glockenspiel on top. |
| `tiny_hello` | Two soft kalimba notes. |

### earshot renders

- **The tool:** `earshot make` (github.com/Leonxlnx/earshot, v1.0.0, MIT code), seed 11.
- **The licence:** earshot's README says its renders "belong to whoever rendered it: free for any use, commercial too, without credit".
- **The sources:** its learned sounds come from CC0 recordings, credited here anyway, as `earshot/data/resyn/CREDITS.md` lists them.

| Effect | earshot design | Source recordings (CC0 1.0) |
|---|---|---|
| `board_flap`, `board_spin`, `board_tick` | `tick/key`, as 14 split-flap modules assembled in code | Made in code by earshot; no recording. |
| `record_scratch` | `record/scratch` | "record_scratch.wav" by ludvique, https://freesound.org/people/ludvique/sounds/71853/<br>"Record Scratches.wav" by filmsndfx, https://freesound.org/people/filmsndfx/sounds/369673/ |
| `unzip` | `zipper/jacket` | "Zip #7" and "Zip #8", BigSoundBank:<br>https://bigsoundbank.com/zip-7-s1862.html<br>https://bigsoundbank.com/zip-8-s1863.html |
| `cash` | `cash_register/open` | "Cash Register Purchase" by Zott820, https://freesound.org/people/Zott820/sounds/209578/<br>"old cash register open and close with a bing" by clubmydia+, https://freesound.org/people/clubmydia+/sounds/584168/ |
| `zip_lock` | `bicycle/freewheel` (the library's `vault_spin`) and `lock/latch` | "Bicycle Rear Wheel", BigSoundBank, https://bigsoundbank.com/bicycle-rear-wheel-s0140.html<br>"rpg-audio/metalLatch" by Kenney, https://kenney.nl/assets/rpg-audio |
| `gate_tap` | `gate/metal` (take 2) | "Metal barrier: Opening #3", BigSoundBank, https://bigsoundbank.com/grinding-metal-barrier-opening-3-s2357.html |
| `laptop_open` | `book/open` | "Soft Cover Book Open 4.wav" by yossirafa100, https://freesound.org/people/yossirafa100/sounds/638379 |
| `water_pour` | `drink/pour` (take 1) | "Glass of Soda", BigSoundBank, https://bigsoundbank.com/glass-of-soda-s0117.html |

### Assembled from One Too Many's committed CC0 recordings

| Effect | Recording |
|---|---|
| `footstep_echo` | Three of the library's steps in a synthesised hall. The steps are "WoodType_1_Footstep_MensDressShoe_.wav" by monte32, https://freesound.org/people/monte32/sounds/405115/ |

## Effects reused from the library

These are made for earlier videos and credited in full in `audio/CREDITS_whatsapp.md`.

**Synthesised in `tools/synth_sfx.py`** (no licence needed): `pop`, `pop_2`, `pop_3`, `whoosh`, `whoosh_2`, `click`, `ding`, `bulb`, `cloud`, `boing`, `wobble`, `wrong`, `loading`.

**earshot renders** (as above). Designs not credited to a recording are made in code by earshot.

| Effect | earshot design | Source recordings (CC0 1.0) |
|---|---|---|
| `chalk`, `chalk_stroke` | `pencil/write` | "Pencil #2", BigSoundBank |
| `crickets` | `night/crickets` | "Campaign at Night #4" by Joseph Sardin, BigSoundBank |
| `crumple` | `paper/ball` | "Ball paper #1", BigSoundBank |
| `crunch` | `apple/bite` | "Eat a Rusk", BigSoundBank |
| `curtains` | `curtain/draw` | "Open Close Curtain.wav" by shelbyshark, freesound 521218 |
| `dawn_birds` | `chirp/robin` | "Robin #5", "#7" and "#1", BigSoundBank |
| `door_pop` | `door/opening` | "Door, opening #1" and "Apartment door, opening #4", BigSoundBank |
| `gasp` | `gasp/breath` | "Male Gasp 4.wav" by jawbutch, freesound 344415 |
| `hug_rustle` | `cloth/rustle` | "rpg-audio/cloth1", "cloth2" and "clothBelt2" by Kenney |
| `lid_creak` | `door/creak` | "Creaking Door #2" and "#8", BigSoundBank<br>"rpg-audio/creak2" by Kenney |
| `play_click` | `click/mouse` | "left mouse click" by Gee-Jay, freesound 172503<br>"Raspberry Mouse, Single Click", BigSoundBank |
| `sofa_sit` | `sofa/sit` | "Leather Sofa, Sit Down, Stand Up" by Kinoton, freesound 397847 |
| `spotlight` | `switch/panel` | "Switch #5", BigSoundBank |
| `thud` | `book/place` | "rpg-audio/bookPlace1" and "bookPlace2" by Kenney |
| `vault_slam` | `whoosh/heavy`, `door/slam`, `boom/heavy`, `lock/latch` | "Deep Whoosh #6" by Kinoton (freesound 558826)<br>"Freezer closure" and "Door closures", BigSoundBank<br>"[Boom SFX] air effect 1" by waveplaySFX (freesound 264211)<br>"BOOM IMPACT 2" by XHALE303 (freesound 535592)<br>"rpg-audio/metalLatch" by Kenney |
| `drawer_close`, `shop_bell`, `subscribe_press`, `typing_taps`, `toggle_on`, `flip`, `fade_shimmer` | `close/drawer`, `bell/shop`, `switch/push`, `type/light`, `toggle/up`, `paper/card`, `sparkle/magic` | Made in code by earshot; no recording. |

**One Too Many's committed recordings** (CC0, from Freesound):

| Effect | Recording |
|---|---|
| `stamp` | "Stamp.wav" by abstraktgeneriert, freesound 213003 |
| `footsteps`, `step_1`, `step_3` | "WoodType_1_Footstep_MensDressShoe_.wav" by monte32, freesound 405115 |
| `clock_tick` | "Clock_Tick_Tock_Loop.wav" by michael_grinnell, freesound 464402 |
| `clink` | "Glass Clink2.m4a" by RoyalRose, freesound 560297 |
| `jar_drop` | the library's `card_land_2` ("Cards Sounds" by uEffects, freesound 208790) and `clink` |

**Stable Audio 3.0 Small SFX:** `camera_shutter`, generated locally for Seven Days of No. It is under the Stability AI Community License (free under USD 1M annual revenue).

**Description line, ready to use:** Sound effects made in code and with earshot (MIT), learned from CC0 recordings by BigSoundBank, Kenney and Freesound contributors (ludvique, filmsndfx, Zott820, clubmydia+, yossirafa100, monte32, abstraktgeneriert, OwlStorm and others; full list in the production's audio/CREDITS.md).

## The tools that listened

The listening checks use earshot's models, each under its own licence:
- CLAP (`laion/larger_clap_general`, Apache-2.0);
- AST (`MIT/ast-finetuned-audioset-10-10-0.4593`, BSD-3-Clause).
