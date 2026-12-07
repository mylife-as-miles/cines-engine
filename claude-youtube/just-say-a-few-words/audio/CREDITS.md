# Sound credits: POV: Someone Says Just Say a Few Words

Everything below is what the final mix (`out/mix.wav`) actually plays. `audio/sfx/plan.json` gives each effect's source, licence and how it was made. No real brand's, app's or venue's sound is used.

## Voice

The narration is the author's own recording (`audio/vo/`), used whole.

## Music

The score was composed in code for this video (`tools/score_compose.py`; see `audio/score/SCORE.md`). It uses no Lyria, no other music model and no paid request, and it quotes no existing tune.

**The sampled instruments the score plays.** They come from TWELVE's bank (`ai-film/twelve/audio/score/bank/`, read in place):

| Instrument | Notes | Library | Licence |
|---|---|---|---|
| Grand piano | 57 | **Salamander Grand Piano V3** by Alexander Holm (velocity layers 4, 8 and 12, from npm `@audio-samples/piano-velocity4`, `-8` and `-12`) | **CC BY 3.0** |
| Upright piano | 770 | **VSCO-2-CE** (Versilian Studios Chamber Orchestra 2, Community Edition), recorded by Sam Gossner and Simon Dalzell | CC0 1.0 |
| Cello section | 14 | **VSCO-2-CE**, same credit as above | CC0 1.0 |

**Not used.** The bank's **tonejs-instruments** samples (contrabass, organ, trumpet; CC BY 3.0, Nicholaus Brosowsky) play no note. The score's double bass is General MIDI acoustic bass, and its organ and trumpets are FluidR3_GM's.

**The soundfont.** The score's General MIDI band is **FluidR3_GM** by Frank Wen (**MIT** licence), played by fluidsynth 2.3.4:
- kalimba, marimba, clean electric guitar (the highlife guitar), acoustic bass, pizzicato strings;
- clarinet, bassoon, muted trumpet, trumpet, trombone, French horn, brass section;
- vibraphone, glockenspiel, xylophone, celesta, orchestral harp, drawbar organ (the karaoke organ), timpani;
- the GM percussion kit (congas, shaker, snare, cymbals).

**The room.** TWELVE's `room` (0.8 s), made in code.

**Description line, ready to use:** Music composed in code for this video, played on the Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0), the VSCO-2 Community Edition upright piano and cellos (Versilian Studios, CC0) and the FluidR3_GM soundfont by Frank Wen (MIT).

## Effects new for this video

These 15 are made by `tools/synth_sfx.py --fewwords`. Each was checked with earshot (`audio/sfx/check.json`).

### Synthesised in code (no licence needed)

| Effect | What it is |
|---|---|
| `clock_bell` | One small bell on E-flat6. |
| `mic_feedback` | A feedback howl on E-flat7 after the library's synthesised `mic_bump`. |

### Assembled from One Too Many's committed recordings (CC0 1.0, from Freesound)

| Effect | Recording |
|---|---|
| `clock_tick_loop` | "Clock_Tick_Tock_Loop.wav" by michael_grinnell, https://freesound.org/people/michael_grinnell/sounds/464402/ |
| `chair_scrape` | "Chair Scrape mp3" by ME_Studios_Official, https://freesound.org/people/ME_Studios_Official/sounds/656682/ |
| `crowd_laugh` | "crowd_laughing.wav" by isohoo, https://freesound.org/people/isohoo/sounds/503620/ |
| `heart_pound` | "heartbeat-80bpm.wav" by loudernoises, https://freesound.org/people/loudernoises/sounds/332820/ |
| `clock_whir` | "Clock_Tick_Tock_Loop.wav" by michael_grinnell, freesound 464402 (its tick and tock, easing out) |

### earshot renders

- **The tool:** `earshot make` (github.com/Leonxlnx/earshot, v1.0.0, MIT code), seed 11.
- **The licence:** earshot's README says its renders belong to whoever rendered them: free for any use, commercial too, without credit.
- **The sources:** its learned sounds come from CC0 recordings, credited here anyway, as `earshot/data/resyn/CREDITS.md` and `earshot/data/drums/CREDITS.md` list them.

| Effect | earshot design | Source recordings (CC0 1.0) |
|---|---|---|
| `clock_card` | `chain/rattle`, `swing/creak`; with the library's synthesised `whoosh`, its `thud` (`book/place`) and a synthesised ting and wooden ticks | "Medium chain #2", BigSoundBank, https://bigsoundbank.com/medium-chain-2-s0361.html<br>"Swing, very loaded", BigSoundBank, https://bigsoundbank.com/swing-very-loaded-s1093.html<br>"rpg-audio/bookPlace1" and "bookPlace2" by Kenney, https://kenney.nl/assets/rpg-audio |
| `clap_crowd`, `clap_loud` | `clap/hands`, `applause/audience` | "Solo Clap" by OwlStorm, https://freesound.org/people/OwlStorm/sounds/151219/<br>"Applause concert bar #3", BigSoundBank, https://bigsoundbank.com/applause-concert-bar-3-s2481.html |
| `cheer` | `crowd/cheer` | "Crowd Cheering" by SoundsExciting, https://freesound.org/people/SoundsExciting/sounds/365132/ |
| `door_shut` | `door/shut` | "Apartment door, closing #3", BigSoundBank, https://bigsoundbank.com/apartment-door-closing-3-s2423.html |
| `splash` | `splash/plunge` | "Splash-eau-goudron1.wav" by rombart, https://freesound.org/people/rombart/sounds/186748 |
| `photocopier` | `shredder/paper` | "Paper shredder" by giddster, https://freesound.org/people/giddster/sounds/360488/ |
| `trap_snap` | `lock/latch`; with the library's `thud` (`book/place`) | "rpg-audio/metalLatch" by Kenney, https://kenney.nl/assets/rpg-audio<br>"rpg-audio/bookPlace1" and "bookPlace2" by Kenney |

## Effects reused from the library

These were made for earlier videos and are credited in full in `audio/CREDITS_whatsapp.md`.

**Synthesised in `tools/synth_sfx.py`** (no licence needed): `pop`, `pop_2`, `pop_3`, `whoosh`, `swell`, `ding`, `bulb` (also the sparkle), `wobble`, `phone_buzz`, `click` (the stopwatch ticks), `gulp`.

**Played on FluidR3_GM** (Frank Wen, MIT) through fluidsynth: `stare_sting` (a pizzicato "dum", a xylophone "tink") and `tiny_hello` (two kalimba notes, the child's wave).

**earshot renders:**

| Effect | earshot design | Source recordings (CC0 1.0) |
|---|---|---|
| `spotlight` | `switch/panel` | "Switch #5", BigSoundBank |
| `crickets` | `night/crickets` | "Campaign at Night #4" by Joseph Sardin, BigSoundBank |
| `tumbleweed` | `wind/window` (made in code), `step/leaves` | "Feet in leaves #2", BigSoundBank, https://bigsoundbank.com/feet-in-leaves-2-s2889.html |
| `chalk` (the calendar ringed) | `pencil/write` | "Pencil #2", BigSoundBank |
| `shop_bell`, `subscribe_press`, `typing_taps` | `bell/shop`, `switch/push`, `type/light` | Made in code by earshot; no recording. |
| `flip` (the card flip), `unroll` (the endless scroll) | `paper/card`, `tape/peel` | Made in code by earshot; no recording. |
| `yawn` | `yawn/person` | "Yawn #1", BigSoundBank, https://bigsoundbank.com/yawn-1-s1406.html |
| `play_click` (pause the clock) | `click/mouse` | "left mouse click" by Gee-Jay, https://freesound.org/people/Gee-Jay/sounds/172503; "Raspberry Mouse, Single Click", BigSoundBank, https://bigsoundbank.com/raspberry-mouse-single-click-s1735.html |

**One Too Many's committed recordings** (CC0, from Freesound):

| Effect | Recording |
|---|---|
| `stamp` | "Stamp.wav" by abstraktgeneriert, https://freesound.org/people/abstraktgeneriert/sounds/213003/ |
| `clock_tick` | "Clock_Tick_Tock_Loop.wav" by michael_grinnell, freesound 464402 |
| `clink` | "Glass Clink2.m4a" by RoyalRose, https://freesound.org/people/RoyalRose/sounds/560297/ |
| `chairs` | "Chair Scrape mp3" by ME_Studios_Official, freesound 656682 |
| `footsteps` (your walk to the mic) | "WoodType_1_Footstep_MensDressShoe_.wav" by monte32, https://freesound.org/people/monte32/sounds/405115/; "Wood Floor Classic Shoe Footstep 1_10" by Joao_Janz, https://freesound.org/people/Joao_Janz/sounds/504020/ |
| `jar_drop` (the cards dropped in the jar) | "Cards Sounds" by uEffects, https://freesound.org/people/uEffects/sounds/208790/; "Glass Clink2.m4a" by RoyalRose, freesound 560297 |

**Description line, ready to use:** Sound effects made in code and with earshot (MIT), learned from CC0 recordings by BigSoundBank, Kenney and Freesound contributors (michael_grinnell, ME_Studios_Official, isohoo, loudernoises, OwlStorm, SoundsExciting, rombart, giddster, abstraktgeneriert, RoyalRose, monte32, Joao_Janz, uEffects, Gee-Jay and others; full list in the production's audio/CREDITS.md).

## The tools that listened

The listening checks use earshot's models, each under its own licence:
- CLAP (`laion/larger_clap_general`, Apache-2.0);
- AST (`MIT/ast-finetuned-audioset-10-10-0.4593`, BSD-3-Clause).
