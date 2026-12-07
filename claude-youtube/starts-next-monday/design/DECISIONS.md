# POV: Your Entire Life Starts Next Monday: decisions

Settled with the author, or proposed and open to them. Started 2026-12-07.

| Decision | Choice |
| --- | --- |
| Channel | Beyond the Ordinary (the author: "This is for beyond the ordinary channel"). |
| Format | Long-form YouTube, 1920×1080, 24 fps, about 3:37: the 208.84 s narration and an 8 s end screen. |
| Voice | The author's recording (`pov-your-entire-life-starts-next-monday.wav`, 24 kHz mono), kept losslessly as `audio/vo/voice.flac` and used whole as the narration and the clock. Word times: Whisper small.en via `tools/whisper_words.py`; the doubtful passages re-heard with whisper-large-v3-turbo. `tools/vo_edit.py` writes "Monday you" (heard as "MondayU"), restores "drinks" (water), "Due to Monday" (heard "Do to"), "One." and "color-coded". |
| Build | In code on the series engine, every shot anchored to a spoken word, by a team of five agents (Characters, Sets, Engine, Sound, Packaging; Thumbnails once the picture exists). The author asked for it: "Have multiple agents to work on this". |
| "You" | The series hero, unchanged (the narration says "him"). He wears his teal hoodie as **Tuesday you**, the real you, so "the hero was whoever started first" lands on the channel's own hero. Pajamas only on "Tonight, in your pajamas" and the "Except you" beat. |
| Monday you | New: the idealised hero, his own head and face, a little taller and broader. The author picked **option A** from the casting sheet (`frames/chars_monday_sheet.jpg`, 2026-12-07): a gold-and-cream tracksuit, a headband, a glint on his head and a gold rim light. The tracksuit unzips to show Fear inside. B (the caped gym hero) and C (the sharp executive) stay in the kit as `monday_you.b` and `.c`. |
| New cast | **The brain**: a small, calm pink brain in a cardigan with a mug of tea (and sunglasses and an earpiece as the bodyguard). **Fear**: a small, nervous lavender creature, revealed inside Monday you's outfit on "fear in a nicer outfit". The `stranger`, `friend`, `coworker` and `mum` react. All international. |
| Running gag | **The ARRIVALS board**: a split-flap board tracking MONDAY YOU, always with the same entrance and flap sound. EXPECTED MON 05:00 → DELAYED → POSTPONED, DUE TO MONDAY → … → ARRIVED (Tuesday crossed in). The brain's calm "let's do next Monday" is the second gag. |
| Brands | None on screen: a generic video site (no logo or red play button), a generic shop, domains as invented names, a generic meditation app; the series' own subscribe button. |
| Music | **Its own music, composed in code** (the author: "Pls generate it's own music.... Just the way it was done in twelve and D word"), so no Lyria. The score is written as data on the narration clock (`tools/score_compose.py`), anchored to words, and played by TWELVE's sampler (`ai-film/twelve/tools/score_render.py` and its bank: Salamander grand, upright piano, cello, contrabass), with GM instruments and stings through fluidsynth (FluidR3_GM), as in The D-Word. All in E-flat: warm and playful, with a light Afro-pop touch; steadier and sincere from "So here is the fix"; it ends on its own chord on the end screen. Stop-downs on "Except you.", "Due to Monday.", "nothing exploded." and "Finally". |
| Master | 1080p24 H.264 at CRF 18, capped at 12 Mbps; AAC 320 kbps stereo; −14 LUFS, limiter at −2.0 dBTP (≤ −1.5 after AAC); `+faststart`. |
