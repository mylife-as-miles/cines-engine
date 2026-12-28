# Sound: voices, score, effects, earshot, mix

Every studio's soundtrack is built the same way: name every sound on the film's own clock, make or find each sound, **check it by ear-model (earshot) and by ear**, place it from data rather than by hand, and master to the deliverable's loudness. Claude cannot hear; earshot and measurements are how it listens, and the author's ears decide.

Contents: 1 Tool setup · 2 Plan sounds on the clock · 3 Effects: Stable Audio · 4 earshot · 5 Other sources · 6 Voice · 7 Score · 8 Mix and loudness · 9 QA · 10 Credits and licences · 11 Lessons · 12 Score and sound made in code · 13 Sound for AI films

For [pencil animatics](animatics.md), keep the cue sheet, source takes and stems. Test absolute silence after AAC encoding.

## 1. Tool setup (a fresh container has none of this)

Keep tools outside the repo, at these paths (the films' tools default to them; env vars override):

| Tool | Get it | Path / env var |
| --- | --- | --- |
| **earshot** (MIT) | `git clone https://github.com/Leonxlnx/earshot ~/leonxlnx/earshot && cd ~/leonxlnx/earshot && python3 -m venv .venv && .venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu && .venv/bin/pip install -e ".[mcp]" && .venv/bin/earshot doctor --load` | `~/leonxlnx/earshot/.venv/bin/earshot` (in this container `~` is `/root`), `EARSHOT`, `EARSHOT_THREADS` |
| **audio.cpp** (Stable Audio on CPU) | `git clone https://github.com/0xShug0/audio.cpp ~/0xshug0/audio.cpp && cd ~/0xshug0/audio.cpp && scripts/build_linux.sh --backend cpu --target audiocpp_cli` | `build/linux-cpu-release/bin/audiocpp_cli`, `AUDIOCPP_CLI`, `SOUNDBOX_AUDIOCPP_BIN` |
| **Soundbox** (model manager and CLI over audio.cpp) | `git clone https://github.com/HamSanders/soundbox ~/hamsanders/soundbox`, `npm install` and build per its README; install weights **before** running (it prompts for the download and declines with stdin closed): `node server/dist/cli.js pull audiocpp-stable-audio-3-sfx` (and `…-small-music` for music; older versions said `model install`) | `SOUNDBOX_CLI`, `SOUNDBOX_DATA_DIR` (default `~/.soundbox`; the SFX GGUF is about 1.6 GB) |
| **opus-sound-layer** (CC0 library, cue-sheet mixer, QA) | `git clone https://github.com/Bodila51/opus-sound-layer ~/bodila51/opus-sound-layer`; `uv run scripts/sfx.py kit` builds the 1,139-sound CC0 library | `SOUND_LAYER_MIX` |
| Demucs (stem separation) | `uv run --with demucs …` or a venv; `htdemucs --two-stems vocals` | — |
| fluidsynth + FluidR3_GM (General MIDI soundfont) | `apt-get install fluidsynth fluid-soundfont-gm` (installed here in December 2026); `mido` for writing MIDI is not: `uv run --with mido …` | `/usr/share/sounds/sf2/FluidR3_GM.sf2` |

Check disk before installing (torch, weights and Blender together run to several GB). If `uv` fails on TLS behind the proxy, set `UV_NATIVE_TLS=1`.

## 2. Plan sounds on the clock

- In code films, each sequence **names** its sounds — `S.bed(name, t0, t1)`, `S.cue(name, t)`, `S.silence(t0, t1)`, `S.duck(t0, t1, level)` — and a cue-sheet dump (`node tools/cuesheet.js out/cuesheet.json`) lists every one on the global clock. A sound map (`audio/sound_map.json`) maps names to files, filters, levels and alignment (`peak`, `start`, `end`); `null` is silent on purpose. Nothing is placed by hand. (`claude-film/autopilot/audio/README.md`)
- In game films and motion graphics, the plan is JSON on the film's clock: `{id, prompt, dur, seed, at|peak, gain|level, in, out, check, not}` (`claude-game/crownfall-ealdholt-opening/audio/`).
- Place effects on frames computed from the animation (contact, settle, velocity peak), not on guesses. Roughly one effect a second at most, never two within 150 ms; sub hits once or twice a film.
- **The author wants few, quiet effects.** The Crownfall intro's 33 effects were "too many and too loud"; later films sit −11 to −24 dB under the voice.

## 3. Effects (and music) with Stable Audio 3.0 Small, on CPU

- Via audio.cpp directly: `audiocpp_cli --task gen --family stable_audio --backend cpu --threads 2 --duration-seconds D --seed S --num-inference-steps 8 --guidance-scale 1.0` with the SFX GGUF (`stable-audio-3-small-sfx-q8_0.gguf`); 14–23 s a sound here. Or via Soundbox: `node $SOUNDBOX_CLI run audiocpp-stable-audio-3-sfx "<prompt>" --duration <s> --seed <n> --out take.wav`. Music: model `audiocpp-stable-audio-3-small-music`, one take per seed (House Ealdholt: 32 s, seeds 601–604, picked by its loudness shape against the picture).
- **Prompts**: concrete texture, source and space — "a fast airy whoosh, a sudden rush of air passing close, short, no impact". The text encoder ignores negation, so "no music" can *bring* music in: describe what you want instead (Autopilot's prompts ended "no music"; the game tools later found it counter-productive). 2–11 s, one seed per sound; retakes move the seed by +1000 or follow a written retry ladder.
- **Finish each take**: resample to 48 kHz (soxr), trim the onset (first 1 ms frame within 40 dB of the peak, cut 3 ms early, 2 ms de-click), peak-normalise to −1 dBFS, 0.15 s raised-cosine fade-out, 24-bit WAV; reject near-silent takes (< −70 dBFS). audio.cpp writes 44.1 kHz and generates 6 s past the asked length, then truncates.
- **What it cannot do well**: tiny foley — clicks, taps, latches, fabric, creaks. Use CC0 recordings or earshot's coded bank for those.
- Raw takes stay out of git (`audio/gen/*.wav`); chosen sounds are committed as FLAC with a `plan.json` (model, licence, prompt, seed, trim, gain) and `check.json`. Tools to copy: `claude-film/autopilot/tools/sfx_gen.py`, `sfx_variants.py`; `claude-game/crownfall-ealdholt-opening/tools/stable_sfx.py`, `listen_sfx.py`, `music.py`.
- Licence: Stability AI Community License (free under USD 1M annual revenue); say so in the credits.

## 4. earshot: how Claude listens

earshot (github.com/Leonxlnx/earshot, MIT, v1.0.0 here in December 2026) runs locally on CPU (CLAP and an AudioSet tagger). It ships its own skill (`skills/earshot/SKILL.md` in its repo) — read it for the full command set. The commands used here:

| Command | Use here |
| --- | --- |
| `earshot match FILE "a car door closing" --alts "a gunshot" "a door knock"` | Check a generated sound; verdict strong / plausible / weak / no match, z against 322 descriptions. |
| `earshot rank "<description>" a.wav b.wav c.wav --json` | Pick the best of several takes (sound variants; three VO takes of a line against "a man whispering, broken, almost no voice"). |
| `earshot find FILE "<distinct element>"` | Find the best window in a long take (placing a Lyria cue's best 40 s). |
| `earshot describe FILE` | What it sounds like, in words (score mood checks: "sad" breakfast cues were regenerated bright). |
| `earshot timeline FILE --video V` / `sheet FILE -o x.png` | A listening transcript / annotated picture of a whole mix, with sync to picture cuts. |
| `earshot critique FILE --video V` | Scorecard against professional launch films, with timestamped fixes (motion graphics, launches). |
| `earshot measure FILE` | LUFS, true peak, LRA, tempo/key, no models. |
| `earshot make "<the request in words>" -o x.wav`, or `earshot make --sound <design id> --n N --seed S [--pitch C5\|440] [--voice marimba\|harp\|felt_piano\|…] -o x.wav` | A sound made in code from words or from a catalogue design id (`earshot sounds` lists them); with `--n` above 1 it writes `x_1.wav` … `x_N.wav`. `--pitch` takes a note or Hz, `--voice` names the instrument of a tonal sound, `--dur` sets seconds (v1.0; `earshot make --help`). The explainer's `es()` wrapper in `claude-youtube/making-of-cines-engine/tools/synth_sfx.py` uses the `--sound` form. |
| `earshot sfx list` / `sfx render ID -o x.wav --dur --apex` / `kit init|render|check` | 252 sounds made in code, rendered by id and aimed at the picture; the `launch` kit preset places roles against the music and the cut. Good for UI pops, knocks, swishes, risers in motion graphics. |

- Each CLI call loads models (20–40 s): for batches use the Python API (`from earshot import api`; `api.describe`, `api.match(text, alts=[...])`) or `earshot mcp`.
- **Pass rule** used in the game tools: the check beats every alternative in the forced choice and is z ≥ 3, or holds ≥ 60 % of the choice and twice the best alternative. A fail is evidence, not a veto: the ear decides.
- **Limits**: it rates TTS voices nearer "robotic" in forced choice and misses pianissimo score under loud beds; list those moments in `audio/LISTEN.md` for a human.

## 5. Other sources

- **CC0 recordings**: opus-sound-layer's library (`sfx.py browse/search/add` with waveform and spectrogram sheets); Freesound CC0 (scraped search; it and its CDN refused one build machine); One Too Many's committed recordings (`claude-film/one-too-many/audio/sfx/`) are reusable by any production (`otm/<name>` in Autopilot's sound map).
- **Synthesised**: sounds that are synthetic in life (alarms, chimes, ringtones, UI) in numpy (`claude-film/autopilot/tools/synth_sfx.py`); beds like tinnitus or heat shimmer from filtered noise.
- **The author's own music** (Osita Miles's tracks in the Crownfall films): match bytes and SHA-256 to the game's copies, credit as such.

## 6. Voice

Voice early: take lengths fix subtitle holds and beat timing, so voice the script before the engine or the edit is built. Audition two to four voices with the author and record the choice in DECISIONS.

- **ElevenLabs** (`ELEVENLABS_API_KEY` in the environment, or a network secret on `api.elevenlabs.io` injected by the proxy — the script never sees the key): `POST /v1/text-to-speech/<voice_id>` with `model_id: eleven_v4`, `output_format: mp3_44100_192` (PCM needs a Pro plan; this account is Creator). Voices used: **George** `JBFqnCBsd6RMkjVDRZzb` (British storyteller: Crownfall narrator, House Ealdholt trailer), **Brian** `nPczCjzI2devNBz1zQrb` (FloWell). Send `previous_text`/`next_text` per line so the reading flows; tempo 1.06 suited the narrator; audio tags like `[whispers]` go in the text for v4; a cast maps speakers to voices with their own stability and style (`claude-game/crownfall-prologue/narration/script.json`). Tools: `claude-game/crownfall-intro/tools/narrate_elevenlabs.py`, the prologue's version for casts.
- **Gemini TTS** (`gemini-3.8-flash-tts`; `GEMINI_API_KEY`/`GOOGLE_API_KEY`, or a network secret for `generativelanguage.googleapis.com`): POST `v1beta/interactions` with the line as text and the direction in a `speech_metadata` annotation, so the direction is never spoken; 24 kHz mono. Voices chosen by ear: Daniel `en-gb-training-10`, radio presenter `en-gb-podcaster-3`, dispatcher `en-gb-concierge-5`. Tool: `claude-film/autopilot/tools/vo_tts.py LINES.json OUT --voice <id>`.
- **Kokoro** (local, Apache-2.0, `bm_lewis`) for working voice before the final read.
- Three takes of any line that carries the film, ranked with earshot, then chosen by ear. Re-voicing after a review: each repetition of a refrain goes deeper than the last (Autopilot's "My phone was on the counter.").
- Treatments: radio (HP 320 Hz, LP 3.4 kHz, a 1.6 kHz presence peak, soft saturation, −8 dB); phone line (300 Hz–3.4 kHz, compression, soft clip); a cold reverb for a voice from nowhere (FFT convolution, RT 2.4 s, wet 0.42).
- **Word times of any take**, for captions, supers and kinetic type: `scripts/cinetic/cinetic words take.wav words.json --script script.txt` (faster-whisper on this machine, free, about 5 s per 30 s of speech, within about 0.05 s of the approved timings of *Your Mum Discovers WhatsApp*). It keeps the script's spelling and prints where the voice said something else. ElevenLabs' `/with-timestamps` JSON can be used as it is (`cinetic.md` §3).
- A child's voice or anything synthetic that would sound wrong stays as type on screen (Autopilot's Emily).
- Replacing a voice in someone's video: separate it with Demucs (`htdemucs`, two stems), keep the accompaniment as the effects bed.
- **In AI films the takes' own voices are usually the film's voices** (TWELVE, The D-Word). A paid re-voice is tested on one line, old beside new, for the author's ear before any batch: The D-Word's 42 re-voiced lines matched their references better by every number and were rejected ("This new voices are bad... Pls I prefer the old"). Never change a voice's speed unasked. PA, phone and radio voices made in code: §12.

## 7. Score

- **Lyria 3.5** (Gemini key; POST `v1beta/interactions` with `{"model": "lyria-3.5", "input": prompt}`; the MP3 comes base64 in the `model_output` step; about USD 0.08 a cue; SynthID-watermarked). Prompts: "instrumental film-score cue, about N seconds … No drums, no vocals, no choir. In tune at A = 440." Quirks: it returns roughly 60–90 s whatever you ask and ignores timestamps in the prompt (window each take with earshot `find`), takes drift 0 to +36 cents (measure and retune), some prompts are blocked (reword neutrally, do not retry), connections drop mid-response (retry). Lyria 3.5 also sings: give lyrics with timestamps and it places the lines close to them, but it sings anything written inside the lyric lines, stage directions included ("(group shout)" came out sung as "Group shout!" on THE D-WORD, 1 Dec 2026), so put directions in the style text, never in a lyric line; and it still runs long (57 s for a 30 s request), so cut it to length by whole bars. Plan in `audio/score_plan.json` (motifs, key map, arc, cues with start/end, level, prompt, why); `audio/SCORE.md` is its readable form. Tools: `claude-film/*/tools/lyria.py`, `score_check.py`, `score_window.py`, `score_place.py`. For a sparse score, cut every cue from one chosen take of several (`takes` and a cue's `take` in `claude-film/long-distance/audio/score_plan.json`) so the cues share instrument, key and room.
- **A score made in code** (a note list in Python, played by a sampler built from CC0 and CC-BY recordings, with synthesised textures and a modelled church): TWELVE's whole score and The D-Word's cues A and B. §12 has the method.
- **Stable Audio Music** for game cues and beds (§3); **Higgsfield** `generate_audio` is another option (quote cost first).
- One piece shaped to an edit works for ads: a low problem, a lift where the product enters, a peak on the proof, thinning before the end card, a resolve.
- Licensed human tracks are the house rule in some launch-film traditions (cinetic); here the author's own music or generated scores are both used — follow DECISIONS.

## 8. Mix and loudness

- **Beds**: normalise each to its map level, loop with 0.6 s equal-power crossfades from a seeded offset (keep the seed when re-cutting, or untouched scenes change), an air floor (noise LP 900 / HP 60 at −60 LUFS) so nothing is digitally dead.
- **Ducking**: music under the voice only where they compete — AI films: the music leads and carries on under dialogue, lower while anyone talks (the author's ask, WoH 28 Nov); the depth and speed were found by test, about 25 dB under full while anyone speaks and 17 dB between lines, moves over a second (§13); code-film beds: 9 dB bed duck in the cue-sheet mixer; narrated games: −19 dB, lines closer than 1.4 s merged, attack 0.45 s, release 1.1 s; ads: target 12 dB under the voice's one-second level, at most 10 dB, 60 ms attack, 450 ms release at 1 ms control rate (`cines.under_voice` in a Cinetic film script does this one). Stop-downs (the music stopping for a beat) often beat ducking.
- **The cue-sheet mixer**: `uv run ~/bodila51/opus-sound-layer/scripts/mix.py audio/cues.json --out out/audio` places each effect by peak or start, levels it in its own band against the bed, adds one shared room, ducks under the voice and masters. Story beats the "just audible" levelling would bury are played at a designed level instead.
- **Loudness targets**: YouTube, social and web −14 LUFS, true peak −1 (to −1.5) dBTP; AI films −16 LUFS, −1.5 dBTP on the delivered file (§13); game films −16 LUFS, −1 to −1.5 dBTP; Claude Film masters −18 LUFS with a −2 dBTP limiter, then a −3 dBFS sample-peak hold before AAC (the encode overshoots bright transients by about 1.5 dB). Two-pass `loudnorm` (measure, then apply linear) for short pieces.
- Mux with `-c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart`.
- Never run a long mix, a render and an earshot or Stable Audio batch at the same time on this machine (15 GB RAM, 4 cores, no swap): Autopilot's mix and render together ran out of memory.

## 9. QA

- `uv run ~/bodila51/opus-sound-layer/scripts/qa.py out/<film>.mp4 --audio out/audio` checks offset, loudness, true peak, voice over bed, silences, sync per frame, audibility of every hero sound and music dips; explain accepted fails in the audio README.
- earshot `timeline`/`sheet` on the final mix; `ebur128=peak=true` to confirm loudness; listen notes in `audio/LISTEN.md` for what only a human can judge.

## 10. Credits and licences

`audio/CREDITS.md` lists every sound with source and licence (CC0 with Freesound IDs, Stable Audio community licence, Lyria with SynthID, ElevenLabs and Gemini voices, the author's tracks). Do not put credits in the picture unless the author asks. CC-BY sample banks (Salamander Grand, tonejs-instruments) must be credited wherever their notes are used: TWELVE's bank lists them in `audio/score/bank/CREDITS.md`, but The D-Word's end credits, whose cues use that bank, do not name them yet (raise it with the author before the film is published).

## 11. Lessons

- Crowd walla read as chanting — cut it. Title typing read as footsteps — replaced.
- `np.convolve` with a 24,000-tap window took half an hour a take; use running sums.
- Put every sound decision in data (the sound map, the plan) so a re-cut or a re-time rebuilds the mix instead of chopping it.
- Keep the score a hook in the mix (an empty `score_plan.json` builds the film without music): *Long Distance*'s author chose a sparse score after the mix was locked, and only the bed changed. Silences the story needs go in the plan too, so no cue lands on them.
- **Measuring tuning:** `librosa.estimate_tuning(..., bins_per_octave=36)` returns a fraction of a bin, and a bin is 1200/36 cents. Multiply by 1200/36, not 100; the old `score_check.py` read drift three times too large.
- **Transposing Lyria takes into one key** (*Seven Days of No*):
  - Lyria's takes come back in whatever key they like.
  - Pick the key needing the smallest shifts across the takes.
  - Use rubberband to keep the tempo; plain resampling is fine for a semitone or two where a slower, warmer take helps.
  - Re-pitch any pitched effects into that key too.
- **Explainer effects for phone speakers:**
  - Story effects 12–15 dB under the voice; pops 20 dB or more under, and thinned out.
  - Pan each effect to its x on screen.
  - Land a burst at the end of its word.
  - The first *Seven Days* mix was mono by mistake: check the channel count and the mono downmix every time.
- **Impacts and silent cues** (*Firstborn*): the review found the gavel and the stamps inaudible and 18 cues silent.
  - Every on-screen sound action gets a sound. Leave a cue silent only when the silence is the joke.
  - Impacts sit about 9 dB under the voice as heard.
  - Where an impact falls on a stressed syllable, move it up to 0.16 s off the syllable rather than lowering it.
  - `build_mix.py` needs `pyloudnorm`, which the earshot venv lacks, so run it with `uv run`.
- **Sounds that must read as themselves** (*You've Changed*, *I Told One Person*):
  - A phone ring is a synthesised mobile ringtone burst; a doorbell-like ding read wrong.
  - A gavel is one wooden bang with a short room tail; a rattle read as a typewriter.
  - A bird's wing flutter pitched up reads as a record scratch. Keep the wings at their natural pitch and add short tweets on the landing.
  - Chalk strokes and other textures go in the pauses, not under the words.
- **Loudness after the encode:** a limiter at −1.5 dBTP came out at −1.2 after AAC. Set it to −2.0 so the uploaded file stays at or under −1.5.
- **One key across a series:** keeping the Lyria takes in E-flat across videos keeps the effects library's pitched sounds in tune with no re-pitching.
- **What *Your Mum Discovers WhatsApp* taught:**
  - Lyria won't hold one note: two takes asked for a held note came back as melodies. Build a hold in code, and lay a Lyria line on top.
  - A suspense hold under a comic beat must read as playful. A drone read half as horror; a game-show "thinking" hold (a ticking pulse, a soft tremolo, a staccato clarinet and bassoon) read as comic suspense.
  - A chime that announces a spoken word ("Message") lands just before the word, never on it.
  - Let the music come up 2–4 dB in narration pauses of 0.6 s or more, and duck back under the next word, so the bed doesn't sit flat for four minutes.
  - A repeating notification is a short original two-note pop; a single bright ding read as a doorbell.
  - Short effects that vanish under the voice (a kettle, a meow, a cheer) go in the nearest pause and up to the impact level. Check the cheer by ear: earshot rarely picks it out.

## 12. Score and sound made in code

When a cue must follow the picture to the frame, carry the film's own material and stay out of the voices' band, write it as data and render it here, free. TWELVE's whole score was made this way and The D-Word's cues reuse its renderer.

### TWELVE: the score as data (`ai-film/twelve/`)

1. **Material from the film, methods from references.** The carol the child sings (Austin 1909, public domain) gives two cells:
   - **PARTRIDGE**, G A F E. Its fifth note, the home C, is held back until the music box plays C5 as the ring is seated.
   - **RINGS**, the G/F♯ semitone.

   `design/SCORE_REFERENCES.md` takes methods from Prisoners, Eyes Wide Shut, Longlegs and Get Out: "We take their methods, never their notes." Still owed: checking the carol's notes against IMSLP's Novello score.
2. **Film time.**
   - In `tools/score_compose.py`, `BEAT` is in film seconds. It is re-timed from `edit/beats.json` (`{"no_t4": true, "t5": 91.29, "t6": 120.29}`) when that file exists.
   - `VOICES` lists `(start, end, who)` for every line.
3. **Events and beds.**
   - Notes use `ev(t, dur, inst, note, vel, attack, release, gain_db, pan, rs, **kw)`.
   - Textures use `bed(inst, t0, t1, gain_db, fade_in, fade_out, note=None, reverse=None, rate=None, **kw)`.
   - `python tools/score_compose.py [--key N]` writes `audio/score/score_events.json`. `--key` transposes, with octave floors for bass, cello and sub.
   - The score has six sections, about 60 notes in 3 minutes and 10 beds. It has no drums, hits or crescendo (`audio/score/SCORE_PLAN.md`).
4. **Automation.**
   - An `ALL` lane dips 6–7 dB under lines (5 dB under singing), with 1.0–1.4 s moves.
   - It has designed cuts to −120 dB at the white, the corner, the soft sound and 2:56.
   - Per-instrument lanes cut the reverb tails at the same points.
5. **Checks in code.** The script prints `checks: all clear` or the problems it found. It fails on any of these:
   - sound after 2:56;
   - a note below MIDI 59, or the sub, near the phone buzzes;
   - a `child_*` bed over a line not in `APPROVED_OVER_LINES`;
   - the home note sounding other than once, on the music box;
   - a music box under the child;
   - from take 4 on, anything but the sub between MIDI 55 and 90 (196–1480 Hz) under speech.
6. **The bank.** It lives in `audio/score/bank/` (154 files, 82 MB, committed: 151 samples with `bank.json`, `CREDITS.md` and `demo_events.json`). Rebuild it with `python tools/score_bank.py --vsco DIR --tonejs DIR --salamander DIR [--only samples,beds,child,radio]`. Every file is levelled to −20 dBFS RMS. Sources:
   - **VSCO-2-CE (CC0):** cello and upright piano, from npm `@minicut/music-samples-1/-2`, SHA-checked.
   - **tonejs-instruments 1.1.0 (CC-BY 3.0):** contrabass, organ, trumpet.
   - **Salamander Grand V3 (CC-BY 3.0):** from npm `@audio-samples/piano-velocity4/8/12`, every minor third from C2 to C7, with a fitted stretch-tuning curve.
   - **Stable Audio beds** (`audio/gen/score/sa_plan_*.json`):
     - bowed steel sheet, seeds 31 and 32;
     - crotale, seed 81;
     - bowed cymbal, seed 12;
     - winter wind, seeds 51–53, chained into a 45 s loop with the right channel half a loop late;
     - fluorescent hum, seeds 41 and 42.

     Rejected: the tam-tam, which was heard as a gong struck, and the music model's organ drone, a fixed A–E♭–D cluster.
7. **Synths and room** (`tools/score_dsp.py`).
   - **Sampled notes** are extended by 0.6 s crossfaded stretches of their own loop region.
   - **`music_box_note`** builds a tine from:
     - clamped-bar modes 1, 6.267, 17.55 and 34.39 × f0, as beating pairs;
     - a 2 ms pluck at 2.5–9 kHz, with the pin click 12 ms before it;
     - a wooden body at 310–3600 Hz;
     - a fixed detune of up to ±11 cents per tine;
     - a t60 of 0.9–3.2 s.
   - **`sub_drone`** is two sines 0.11–0.23 Hz apart, plus the octave at −26 dB, a ±18 % drift and an LP at 140 Hz.
   - **`church_ir`** is image-source reflections in a 42×17×16 m nave to the 5th order, plus an octave-band noise tail (lows about 5.2 s).
   - **Presets:** `church` (5.2 s), `church_far` (6.0 s) and `room` (0.8 s).
8. **The production's own voice as score.** These textures come from the child's takes (`T01_girl_voice.mp3`, `CHILD_C5_t1.mp4`):
   - a ghost at half speed, with pitch kept by phase vocoder;
   - the take reversed at 2/3 speed;
   - slow tape;
   - a 24 s grain-cloud smear;
   - "whisperise" (a cepstral envelope on noise);
   - "hum" (a vowel freeze).

   **The radio band** is "Silent Night" for four brass instruments, in B♭ at dotted crotchet = 48. It runs as a jittered 20 s loop through `tools/radio_far.py IN OUT VOICE_END MUSIC_END` (300–3400 Hz, about 0.7 s corridor).
9. **Render and mix.**
   ```
   python tools/score_render.py audio/score/score_events.json <score.wav> --stems <dir>
   python tools/mix_takes.py <score.wav> <out_dir> --score_lu 11
   python tools/assemble_film.py <cut.json> <out.mp4> --score <score.wav>
   ```
   - Gain is vel^1.5.
   - Each stem is its dry signal plus its own convolution, then its lane, then `ALL`.
   - If the mix goes above −1 dBTP, it is turned down, never up.
   - Output is 24-bit, 48 kHz, and the stems sum to the mix.

   The first mix put the score 11 LU under the dialogue, at −20.0 LUFS and −1.8 dBTP overall.

**What earshot heard, and the fixes now in the code:**

| Heard as | Cause | Fix |
|---|---|---|
| "ambient synth pad" | 3 s fades, 0.5 send | 1.2 s attacks, recorded bow lift, send 0.3 |
| "an airplane overhead" | E1 beating about 5 Hz against the F♯1 sub | bass to E2, in bow strokes |
| organ as pad | not recorded | an octave over the bass; attack 0.1, send 0.3, dry 0.8 |
| "orchestral stab" | soft-bow cello swelling 12 dB | full-bow samples, `lp_hz` 2400 |
| words masked | radio band at −20 | −31 |
| trailer | sub at −16 | −21 |

Still open (`STATUS.md`): the radio band and the organ under the grief partly read as a pad.

**Other TWELVE tools**
- **`remove_held_music.py IN OUT FROM TO`** strips the model's held music (whatever holds about 0.75 s above 250 Hz). Skip it where it blurs words.
- **`phone_voice.py IN OUT --from S --to S`** builds the far side of a call:
  1. cleaning;
  2. a 300–3400 Hz send;
  3. GSM → μ-law → GSM through ffmpeg (`--codec gsm-tandem|gsm|opus|none`);
  4. an earpiece (HP 450, peaks at 1.1 and 2.8 kHz, 2–3 % distortion);
  5. street reflections.

  L08 used `--codec gsm --drive 0.6`. Whisper then heard "the song" for "the whole song".

### The D-Word (`ai-film/d-word/`)

**Cues on TWELVE's renderer** (`audio/score/SCORE.md`):
- **Theme:** the intro song's vocal hook, taken by a harmonic-salience pitch track on the centre channel because pYIN failed. The key is C minor by chroma (r = 0.88).
- **Tempo:** slowed from 120 to 64 BPM, so a bar is 3.75 s.
- **Humanising:**
  - onset jitter N(0, 8 ms);
  - chords rolled over 45 ms;
  - top notes ×1.08;
  - legato 1.15.
- **Entrances** are written into `ALL`: A from −32 dB over 11 s, B from −26 dB over 20 s.

Build with `python -I tools/score_compose.py`, then `python -I ../twelve/tools/score_render.py audio/score/cueA_events.json <raw.wav>`. Each cue gets one gain to −18.0 LUFS, with no limiter. The cues are written in whole bars and laid in at 0 dB.

**Stings** (`audio/stings/`):
- `src/make_stings_midi.py OUTDIR` writes the MIDI with mido: 120 BPM, swing 2/3, GM brass, sax, bass, piano and timpani.
- Render each with `fluidsynth -ni -q -g 0.7 -r 48000 -R 1 -C 0 -F out.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 in.mid`.
- `finish_stings.py RAWDIR THEME.mp3 DSTDIR` trims at zero crossings and normalises to about −16 LUFS short-term, with peaks at or below −3 dBFS.
- 5 of 8 stings were used, at −6 to −10 dB, each placed after the last word. Move a sting later, never earlier.

**PA voice** ("Make the announcer voice seem like it's from a broadcast"): `tools/pa_voice.py IN.mp4 OUT.mp4 T0-T1[,...]`.
- band 380–3600 Hz with a lift at 1.3–2.6 kHz;
- tanh drive at k = 2.2;
- echoes at 95, 190 and 310 ms, at −8, −14 and −20 dB, alternating L/R;
- a band-limited 1.4 s reverb at −11 dB.

**Bed shaping:** `shape_bed.py IN OUT`. Under K08–K12 the bed sits at −14 dB, with lines padded 0.4 s at full level and 0.6 s ramps.

**Removing what the model added:**
- `fix_k07_v2.py` subtracted fitted sinusoids to remove a faint C-major bed (−31 to −36 dBFS) that the model laid under "no music".
- `fix_k01_chatter.py` muffled clear words in background chatter.

**Final mix:** the finals (v1–v4) were mixed by `final_fast.py`, which ducks the music with a sidechain compressor keyed on the dialogue's speech band (300–3400 Hz): `sidechaincompress=threshold=0.04:ratio=20:attack=300:release=1500:knee=4`, then `alimiter` at 0.84 (v2–v4 ran it with `--duck-thr 0.04 --music-db 4 --sting-db 4`). How deep that ducking went was not measured. That was a deadline shortcut. The designed envelope is in `assemble_film.py`, used only for the music preview (`edit/cut_final.json`); next time use it for the film:
- −25 dB under speech and −17 dB between lines (`duck.speech_db`, `duck.between_db`);
- gaps under 2.5 s held;
- 1.2 s ramps that finish before the line.

### The explainer and WoH

**The explainer's synth effects** are in `claude-youtube/making-of-cines-engine/tools/synth_sfx.py`.
- Building blocks:
  - `bell(f, dur, decay, partials)`, `glass` and `glide`;
  - `swept_air`, a band-pass whoosh;
  - `buzz_pulse`, odd harmonics of 175 Hz with a 31 Hz rattle.
- `KEY = 2**(3/12)` moves C-major sketches into E♭.
- `es()` wraps `earshot make`.
- `varispeed` changes pitch and speed together: a sneeze raised 4 semitones reads as a child's.
- `sfx_gen.py` prompts say what is wanted, never "no music".
- `build_mix.py` ducks with a 0.35 s attack and 0.9 s release and masters to −14 LUFS at −2.2 dBTP, so the 256k AAC stays under −1.5.

**WoH's effects tools:**
- `tools/sfx_make.py` uses four sources:
  - Stable Audio through audio.cpp (`--threads 2`, float32, counting clamped samples);
  - numpy synthesis;
  - CC0 files;
  - `earshot make`.
- Two choir candidates' first takes read to earshot as a synthesizer pad; the second wordings name "human voices", "a cappella", a monastery choir or closed-mouth humming (`CHOIR_B` in `tools/sfx_make.py`). Whether those passed is not recorded there.
- `foundry_v9.py`: the same prompt and seed at another length gives a different sound, and a take's first second is never used.
- `stretch.py IN OUT --stretch 8 --window 0.25 --tape -12` (Paulstretch):
  - stretched wind became "a synthesizer pad";
  - the stretched bell, with its stroke first, read as "a bell struck far away and ringing on" (LESSONS 159).
- Word checks run locally: `/root/leonxlnx/earshot/.venv/bin/python tools/hear.py file [openai/whisper-small]`.

## 13. Sound for AI films: what the three films taught

**Voices come from the takes.** TWELVE ("We work with voice Bible") spoke every voice in its take from the Voice DNA, both sides of a call in one take.

The D-Word re-voiced its lines with Seed Audio 1.5 on Higgsfield:
- The prompt was `@Audio 1, <delivery>: "<line>"`, at 0.32–0.88 credits a line; 17.76 credits were spent in all.
- Whisper heard all 42 lines, and the WavLM match rose from 0.86 to 0.90.
- The author said: "This new voices are bad... Pls I prefer the old". The new takes are kept in `audio/voices/new/`.
- The pipeline is kept: `separate_dialogue.py` (Demucs `htdemucs_ft`) and `lay_in_voices.py` (rubberband, formants kept).

Better numbers are not a better voice. Before batching any paid voice replacement, send one test line beside the old one for the author to hear (2 Dec). Never change a voice's speed unasked: WoH 92 restored a Hierophant line slowed to 0.84.

**Directions get read aloud.**
- The video model read its sound notes aloud (WoH 114).
- Lyria sang "(group shout)".

**The child's carol (TWELVE):** ElevenLabs Music at 40 s (5.82 credits, 3 of 5 parts back), then 60 s (8.72 credits): "The song doesn't work". Lyria refused it (not reworded). A 4 s MAGI-2 take with sound on: "This was great".

**The take's own sound is a guide track.**
- Generate with sound on (WoH 8, 25).
- Plan to keep the take's voices and rebuild its bed and effects locally. "No drone, no boom" did not stop the drone (WoH 166).
- The models add music under "no music".
- 26 Nov: "there's some sound that [the video model] generated that I do not like, that I prefer you generate with your own stable audio" (WoH `edit/reviews/I_bell_v8_sound_brief.md:33`).

**The Sounds of Dune** (WoH `LESSONS.md`):
- one recordist's perspective per shot;
- no trailer hits or whooshes on cuts;
- real recordings first, generated sound last;
- a vast place is quiet, so no wind by habit;
- at a turn, take sound away.

**BOOM's free Cinematic Series sampler** (667 sounds, 96 kHz/24-bit, 2.3 GB) is $0.00, but only the author can check it out. It is free to use without credit; keep the raw files out of the repo.

**Stable Audio cannot make** gloved applause or a steady wind (WoH 35). Test every placed effect by forced choice with several listeners, on clips with a 0.25 s fade-in; an abrupt start is heard as "a sharp metallic impact" (WoH 158).

**Music leads.** For these films this replaces §8's 9 dB. The D-Word v2 note was: "the background voice or effect outshadowed the music ... Especially the part whereby Stan is lonely".

What the author asked (WoH, 28 Nov, `edit/film_v27.md`): "I want the background music to continue, but now the volume should reduce whenever they are talking ... It helps to stitch things together". The numbers are not the author's; they were set in cut v27 (`edit/film_v27.md`, `tools/combine_film_v27.py`) and tested over three builds (WoH 167):
- At 22 dB under full, two soft lines scored 3 of 5 with a listening model; at 25 dB, every line scored 5.
- 17 dB under full where nobody speaks, and 13 dB under where something is seen without words.
- Moves of 0.5 s "pump" to both listening models; moves of 1.4 s don't.
- Go down 0.9 s before a line and back up 0.8 s after it; lines under 2.6 s apart are held down together.
- Roll off above 1.2 kHz under voices.

The D-Word's `assemble_film.py` uses the same numbers (−25/−17 dB, gaps under 2.5 s held); its finals used a sidechain compressor instead (§12).

**Music montage** (27 Nov): the normal edit with music carried over it. The music enters softly under the end of the previous scene and rises slowly, with no beat cutting (`below_montage.py` was rejected).

**Lyria 3.5:**
- `lyria_theme.py` POSTs `{"model":"lyria-3.5","input":PROMPT}` to `v1beta/interactions`, with the lyrics timestamped. Send one request; if it is blocked, report it rather than retry.
- `gemini_song.py` saves the raw response first.
- It sings every line: demo 1 ran 3:03 at −12 LUFS.
- Asked for E♭ minor, it returned E major, which was lowered by speed (5.6 %).
- Cut its mistakes by whole bars located with Whisper (`audio/theme/take1_edit.json`):
  - a bar at 120 BPM is 1.997 s;
  - "Group shout!" sat at 21.66–22.90 s;
  - crossfades of 0.025 s.
- Open: WoH's Richter-style theme A or B; Lyria's commercial terms (unchecked).

**A named reference gets no stand-in.** If the free tool cannot make that kind of music, say what it needs and its price, then wait (27 Nov; WoH 140, the Arcane montage).

**Panel audits** (WoH): one brief to five reviewers (music editor, effects supervisor, design against Villeneuve, story against Cameron, re-recording mixer). Each layer was played alone on the film's clock (`stems_v8.py`) and scored per axis out of 10, with every fault tagged by owner. The average was 3.7, and the sound was rebuilt as v9.

**Gemini key checks** cost money against a monthly cap. Use local Whisper for words (28 Nov).

**Loudness: one target for AI films, settled 5 December.** The author left it to this session ("Do what suit"). From the next film on, master at **−16 LUFS integrated, true peak no higher than −1.5 dBTP, measured on the delivered file after the AAC encode**. Why −16: the films go online, where YouTube turns loud uploads down to −14 but never turns quiet ones up, so TWELVE at −20 plays 6 dB under its neighbours. −16 keeps 2 LU more room for quiet drama than −14, and needs little limiting for a mix built with the dialogue at the front. It is also where The D-Word (−15.3) and the game films (−16) already sit. Get there with gain first, and a true-peak limiter only for what gain alone would clip; if more than about 3 dB of limiting is needed, lower the music under the dialogue rather than squeeze the whole.

The finished films keep the levels they were delivered at:

| Film | Loudness | Peak |
|---|---|---|
| TWELVE | −20.0 LUFS | −1.8 dBTP |
| D-Word v4 | −15.3 LUFS | −1.3 |
| WoH v32a | −19.6 LUFS | −1.9 dBTP |
| Explainer | −14 LUFS | −2.2 dBTP ceiling |

The explainer is a YouTube video, not an AI film, and keeps YouTube's −14. TWELVE's `assemble_film.py` normalises to −20 LUFS; for a new film made with it, change its target to −16.

**Credits for sample libraries go in the video's description** (settled 5 December): Salamander Grand Piano and tonejs-instruments are CC BY 3.0, which asks for credit where the film is published, and the author keeps source credits off the picture. TWELVE's and The D-Word's READMEs each hold a line ready to paste, naming only the libraries that film's cues used (read the cue events for the instruments); CC0 and MIT sources are credited there too, though they do not require it.

### The Weight of Heaven's mixing lessons (numbers are `ai-film/the-weight-of-heaven/LESSONS.md` rows)

Mixing:
- **Hierarchy is measured** [34]. The biggest event must measure biggest: the bell's stroke now sits 7 LU over the loudest line (it was 0.2 under). A bell needs its own partials: a 48 Hz hum alone reads as a gong and vanishes on a phone, so check a phone-band version too. Use one long pass of a choir, never a looped phrase.
- **A model's drone comes out with a ruler** [50]. At each frequency, subtract the level the track holds for most of two seconds, high-pass what is left, lay a clean bed under it, and mute it where the design asks for silence.
- **Removing a fault is not designing its absence** [58]. With the drone gone the valley had no low end; decide what the world sounds like without it.
- **Quiet needs a floor** [67]. Hold a bed about 17 dB down rather than at zero; digital silence is heard as the sound switching off.
- **A room-tone loop shorter than the scene is heard** [156]. Make room tone as noise shaped to the take's own spectrum.
- **Lay a spiky sound by its peak, or tame it first** [253]. The armies' gear, set by its average level, came out 30 dB over; hold its knocks to 13 dB above its own level. Close each shot's made sound at its cut, in its own buffer.

Joins and cuts:
- **Check a join at the scale of a fault** [56]. Read levels in 5 ms steps, not 100 ms: that found a 20 ms hole, an 82 ms gap, a one-sample click and a notch inside a word. Fades laid end to end leave holes, so overlap them.
- **Music does not wait for the picture** [57]. Never pause a cue when the film leaves a place and resume it from the same bar. Keep it on the film's clock and change its perspective, or cut it on its own breaths.
- **A struck bell needs its first second** [59]. Cut 0.42 s after the blow, it stopped reading as a bell (91 % to 57 %). Hold a struck sound across the cut, then let it fall.
- **Know where each cue ends** [191]. Write its last second in film time in the cut's notes as soon as it is laid.

Sounds in company:
- **A sound that passes alone can fail in company** [61]. The hoe and the child's steps together read as "a sword drawn". Test in the combination they play in, and lower the lesser one until both survive.
- **A miss in the full mix does not say which layer is at fault** [62]. Test a sound on its own world's layers when another world's tail lies over it.
- **What enters beside a sound changes what it is** [63]. The stroke read as a doorbell with the valley's air under it. Bringing the air in 0.8 s later and ducking the cathedral's air 6 dB gave the bell back.
- **A short window of a sound is another sound** [84]. Two far bells in 2.3 s read as a doorbell; over ten seconds they read as church bells. Say which stretch was tested.

Voices:
- **A voice paragraph does not set pitch** [80]. Asked for a reedy tenor and a bass-baritone, the model gave two voices within a semitone. Measure pitch on every take.
- **Measure voice continuity** [180]. Measure pitch phrase by phrase (librosa's `pyin`). Ask a model only as a same-speaker forced choice with a control pair.
- **A slowed voice is another voice** [92]. Offer a time-stretch as a sample to hear. Clean a deep voice lightly or not at all.
- **Check the finished mix with the speech model** [190]. Every line was right in its take, but in the mix Whisper heard "fall" as "full". Run `tools/hear.py` on every cut.

Listening models:
- **A listening model asked about a drone will find one** [85]. Ask what is heard, not whether a named thing is there, and settle it by measurement.
- **The phrase can lose, not the sound** [254]. "Wind across an open plain" lost to "white noise hiss" while the model's own first words were "a gust of wind". Ask what it hears before asking it to choose. Test a single knock in its place as well as the row.

### Mistakes not to repeat

- Cutting a montage to the beat.
- A stand-in for a named reference.
- A paid re-voice batched before one line was heard.
- A voice slowed unasked.
- Directions inside voiced text.
- Music sunk under a lonely stretch.
- 0.5 s duck moves.
- A sidechain compressor where the envelope belonged.
- Long fades and big sends, which read as a pad.
- A bass beating against the sub, which reads as an airplane.
- A take's first second used in a bed.
- Paulstretch on air.
- An unfaded test clip.
- Silent takes.
- Gemini used for word checks.
