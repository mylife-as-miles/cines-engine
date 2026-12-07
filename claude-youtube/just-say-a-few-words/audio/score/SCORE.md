# The score: POV: Someone Says Just Say a Few Words

The music is composed in code for this video, note by note, on the narration clock. There is no Lyria, no other music model and no paid request, and it quotes no existing tune.

- **Written by** `tools/score_compose.py` → `audio/score/score_events.json` (the sampler part) and `audio/score/score_gm.json` (the General MIDI band, the sections, the stop-downs, the master lane).
- **Rendered by** `tools/score_build.py` → `out/score.wav` (214.98 s, 48 kHz stereo) and 18 stems in `out/score_stems/*.flac`. The sampler part is played by `tools/score_render.py` from TWELVE's bank, read in place (`ai-film/twelve/audio/score/bank/`); the band by fluidsynth with FluidR3_GM.
- **Mixed by** `tools/build_mix.py`, which plays `out/score.wav` whole under the voice (`audio/sound_map.json`, `beds.music`).

```
/home/user/leonxlnx/earshot/.venv/bin/python -I tools/score_build.py      # composes, checks, renders, masters (about 55 s)
```

## The rules it keeps

- **Every time hangs off a spoken word.** `on(phrase)` is where a phrase starts, snapped to the narration's envelope; `pause_after()` and `pause_before()` are the breaths around it. Re-time the voice and the score follows.
- **All in E-flat major** (C minor is its relative), so the effects library stays in tune. 99.0 % of the note-time is diatonic; the few chromatic notes are named chords (C7, G7, the trap's C–E-flat–G-flat).
- **Leads play only in the narrator's breaths:** the clarinet, muted trumpet, bassoon, vibraphone, xylophone and organ licks are squeezed into pauses.
- **The music stops dead where the jokes land.** These are the clock's own pauses:

| Stop-down | Cut | Back | The line in the silence |
|---|---|---|---|
| silence | 50.18 | 54.06 | "And then nothing, Silence. The brain has left the building." |
| pause | 78.26 | 79.29 | "Quick pause." |
| nobody | 95.50 | 97.66 | "Why? Nobody asked." |
| pause_clock | 117.85 | 119.66 | "Okay, pause the clock." |
| rice | 192.63 | 194.42 | "The rice is cold." |

## The plan, section by section

Each section is a whole number of bars, its tempo fitted so that it starts on its phrase.

| # | Section | Time (s) | Meter, tempo | What it does |
|---|---|---|---|---|
| 1 | the wedding | 0.00–8.53 | 4/4, 112.5 | A warm Afro-pop groove: the kalimba hook, highlife guitar, congas and shaker, a bouncing bass. |
| 1 | the MC calls you | 8.53–14.69 | 4/4, 116.9 | "Please come and say a few words": the band drops to a pizzicato tick-tock, marimba off-beats, a plucked bass and the shaker. |
| 1 | the preview | 14.69–23.76 | 4/4, 105.8 | "the panic, the three mistakes, a rescue plan": the groove again, lighter. |
| 2 | the walk | 23.76–36.84 | 4/4, 110.1 | A comic tension in C minor (C minor and G7, with A-flat): timpani every bar; from "Everyone claps", 16th-note pizzicato, congas and shaker. |
| 2 | the 40 km trudge | 36.84–40.40 | 4/4, 134.8 | Half time, heavy feet. |
| 2 | the microphone | 40.40–50.21 | 4/4, 122.3 | Arrival; the brain's calm clarinet; a clarinet "good evening"; a snare and timpani roll on "And then nothing," into the stop. |
| 3 | mistakes one and two | 54.06–78.29 | 4/4, 118.9 | Cheeky: a walking bass, the muted trumpet in the breaths, one honk for mistake 1, two for 2; the copy lick (muted trumpet, then clarinet), the karaoke organ, a xylophone on "a few words", the trap's brass hit. |
| 4 | the subscribe vamp | 79.29–88.31 | 4/4, 106.4 | A light vamp, and "Okay, back to the clock." |
| 5 | one minute 30 | 88.31–92.32 | 4/4, 119.7 | The red zone: three honks for mistake 3. |
| 5 | the flashback waltz | 92.32–95.53 | 3/4, 112.1 | "the year 2009": a celesta waltz. |
| 5 | the life story | 97.66–111.59 | 3/4, 129.2 | It drags on: the waiter's tiptoe, a bassoon, a xylophone tick-tock, a glockenspiel ping. |
| 5 | the rice is getting cold | 111.59–116.86 | 3/4, 102.5 | The waltz sags into C minor, slower and thinner: the cello, a muted trumpet's wah-wah-wah-waaah. |
| 6 | the rescue plan | 119.66–150.55 | 4/4, 93.2 | Steady and sincere (E-flat, B-flat/D, A-flat, B-flat …). A layer joins at each step: the marimba at step one, the kalimba hook at step two, congas and cello at step three. A vibraphone B-flat5 on "One."; a cadence on "That is the whole secret." |
| 7 | the demo speech | 150.55–179.19 | 4/4, 92.2 | A gentle lift: an upright-piano pulse, the grand once a bar, the shaker; the kalimba hook and cello from "So to the couple", the marimba from "Congratulations", horns after "enjoy the rice", a marimba run into "Back to the wedding". |
| 8 | back to the wedding | 179.19–192.66 | 4/4, 106.9 | The groove comes home; the bass beats a heart for "heart pounding"; a pizzicato landing after "and sit". |
| 9 | you were great, and the close | 194.42–209.98 | 4/4, 108.0 | The warm arrival chord, horns in the breath, the groove home under the question (guitar from the first bar, marimba and congas from the third), A-flat to B-flat, and the final E-flat chord at 209.98 s with a glockenspiel after it. It rings out on the end screen. |

## The checks

`score_compose.py` prints `checks: all clear` or the problems found. It checks:
- the key and the diatonic share (at least 97 %);
- the last chord is E-flat;
- nothing sounds after the end;
- each section starts on its phrase;
- each stop-down holds its line and lasts at least 0.8 s;
- the leads play only in breaths;
- the honks count one, two, three.

Last run: 2861 GM notes and 841 sampler notes (cello 14, grand 57, upright 770); the last sound at 214.48 s of 214.98; 99.0 % diatonic; `checks: all clear`.

`score_build.py` prints `render checks: all clear`. Last run:
- −22.2 LUFS, true peak −3.0 dBTP (peak-limited; the target is −20);
- all five stops at −240 dBFS;
- the key as heard: E-flat major (0.97);
- the voice band under speech: 23.1 dB median under the voice, 14.7 dB at the worst 5 %, before any ducking.

## How it was heard

Every section was matched and described with earshot (`tools/ears.py`), and fixed where it read wrong:

| Section | Read at first | What changed | Read after |
|---|---|---|---|
| The MC | "orchestral film trailer" | The held bass and timpani roll became a pizzicato and marimba tick-tock, a plucked bass and the shaker. | Cheerful, relaxed |
| The demo speech | "sad solo piano", 94 % | An upright pulse, a brighter grand, the shaker, a major progression. | "Cheerful relaxed" 97 %, sad under 1 % |
| The rescue plan | 42 % sad | A brighter progression, the shaker from the start. | Cheerful, 99 % |
| The walk | 77 % cheerful | Tonic and dominant in C minor, timpani, 16th-note pizzicato. | Tense: 64 % from the claps, 98 % at the mic |
| The close | "mysterious" | The groove from bar 1, with guitar. | "Celebratory and joyful" |

No section is heard as a pad. In the finished mix (`tools/listen_mix.py`), every chapter reads as "a person talking over soft background music" (93–99 %), and the end screen as "warm, gentle music ending on a final chord" (98 %).

## Credits

| What | Source | Licence |
|---|---|---|
| Grand piano (57 notes) | **Salamander Grand Piano V3** by Alexander Holm (npm `@audio-samples/piano-velocity4`, `-8`, `-12`), via TWELVE's bank | CC BY 3.0 |
| Upright piano (770 notes) | **VSCO-2-CE** (Versilian Studios Chamber Orchestra 2, Community Edition), recorded by Sam Gossner and Simon Dalzell, via TWELVE's bank | CC0 1.0 |
| Cello section (14 notes) | **VSCO-2-CE**, as above | CC0 1.0 |
| The General MIDI band | **FluidR3_GM** by Frank Wen, played by fluidsynth 2.3: kalimba, marimba, clean electric guitar (highlife), acoustic bass, pizzicato strings, clarinet, bassoon, muted trumpet, trumpet, trombone, French horn, brass section, vibraphone, glockenspiel, xylophone, celesta, orchestral harp, drawbar organ (the karaoke organ), timpani and the GM percussion kit | MIT |
| The room | TWELVE's `room` (0.8 s), made in code | — |

**Not used:** the bank's **tonejs-instruments** samples (contrabass, organ, trumpet; CC BY 3.0, by Nicholaus Brosowsky, from VSCO 2). No note of the score plays them: the bass is General MIDI acoustic bass, and the organ and trumpets are FluidR3_GM's.
