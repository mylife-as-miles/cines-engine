# POV: Someone Says Just Say a Few Words: decisions

Settled with the author, or proposed and open to them. Started 2026-12-07.

| Decision | Choice |
| --- | --- |
| Channel | Beyond the Ordinary: the series' "POV" format, made alongside *Starts Next Monday* (the author: "Start workin on the second video on the side... Spawn multiple agents for it"). |
| Format | Long-form YouTube, 1920×1080, 24 fps, about 3:35: the 206.98 s narration and an 8 s end screen. |
| Voice | The author's recording (`pov-someone-says-just-say-a-few-words.mp3`, 24 kHz mono, 384 kb/s), kept as `audio/vo/voice.mp3` and used whole as the narration and the clock. Word times: Whisper small.en via `tools/whisper_words.py`, with doubtful passages re-heard by whisper-large-v3-turbo. |
| Build | In code on the series engine, every shot anchored to a spoken word, by a second team of five agents (Characters, Sets, Engine, Sound, Packaging; Thumbnails once the picture exists). The kit, engine and tools are copied from *Starts Next Monday*'s last commit. |
| "You" | The series hero, unchanged: the script never genders "you". |
| The brain | *Starts Next Monday*'s brain returns, in nude (#DDAE8F): "Your brain says, don't worry, I have an opening", and "The brain has left the building". |
| Cast | From the series' international faces first, in wedding clothes, on a casting sheet: the MC, the bride and groom, Uncle, the four earlier speakers, the staring (later waving) child, the waiter, the primary school teacher, the guests. New characters only where no face fits (the child). |
| Running gags | **The clock**: a big countdown card, 3:00 → 2:30 → 1:30 → PAUSED → 0:00, with the same entrance and tick every time. **The rice**: your plate, steaming at the start, watched by everyone in mistake three, cold at the end. **The child**: staring in the panic, waving in the payoff. |
| Music | Its own music, composed in code, as on *Starts Next Monday* (the author's direction for that episode: "Just the way it was done in twelve and D word"). The score is written as data on the narration clock and played by TWELVE's sampler, with GM instruments and stings through fluidsynth. All in E-flat: a warm, playful wedding-party groove with a light Afro-pop touch; a tense, comic panic; steadier and sincere from the rescue plan; it ends on its own chord. No paid requests. |
| Captions | US spelling (the author, for *Starts Next Monday*). |
| Master | 1080p24 H.264 at CRF 18, capped at 12 Mbps; AAC 320 kbps stereo; −14 LUFS, limiter at −2.0 dBTP (≤ −1.5 after AAC); `+faststart`. |
