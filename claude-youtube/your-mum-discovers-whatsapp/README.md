# Your Mum Discovers WhatsApp

*Your Mum Discovers WhatsApp*, by Osita Miles. A 4:12 episode of **Beyond the Ordinary**: a narrated POV explainer for YouTube, animated entirely in code. It is the first episode set internationally.

Your mum has just discovered the messaging app, and your phone will never be the same. The narrator walks "you" through the five messages every mum sends:
1. the 6 a.m. glitter rose;
2. the forwarded health tip;
3. "Call me", which turns out to mean "Have you eaten?";
4. the nine-minute voice note;
5. four minutes of "typing…" that arrive as "OK".

Then it translates what each one really means ("I am thinking about you"), gives three small things to do back, and ends on "Keep one".

## Watch

**The video:** `out/your_mum_discovers_whatsapp_1080p.mp4`.
- 1920×1080, 24 fps, 251.6 s: the 243.6 s narration and an 8 s end screen.
- Video: H.264 at CRF 18, capped at 12 Mbps.
- Audio: AAC 320 kbps stereo at −14 LUFS.
- Renders aren't in git; it was sent to the author.

**To rebuild it:**
1. `python3 tools/vo_edit.py` writes the narration (`out/vo/narration.wav`, from the author's recording `audio/vo/voice.flac`, used whole) and its word times (`audio/vo/words.json`). The word times come from `tools/whisper_words.py`.
2. `node tools/cuesheet.js` places every named sound cue on the clock (`out/cuesheet.json`, 166 cues).
3. `uv run tools/build_mix.py` makes the mix (`out/mix/mum_mix.wav`, stems and `report.json`).
4. `node tools/export.js out/mum_picture.mp4 --workers 4 --crf 18 --maxrate 12M --no-audio` renders the picture in about 8 minutes.
5. Mux the two: `ffmpeg -i out/mum_picture.mp4 -i out/mix/mum_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart out/your_mum_discovers_whatsapp_1080p.mp4`.

**Other files:**
- **Single frames:** `node tools/frame.js ALL <seconds | w:word> out.png` renders any moment; `out/strip_ALL.jpg` shows the whole video.
- **For upload** (`publish/`):
  - captions in `your_mum_discovers_whatsapp.en.srt` and `.vtt` (94 captions, British spelling, rebuilt by `tools/make_captions.py`);
  - `chapters.txt`;
  - `titles.md`: 8 options, the top 3 paired with thumbnails;
  - `description.md`, with tags, credits and a note that the video isn't affiliated with the app's maker;
  - `pinned_comment.md`.
- **Thumbnails** (`thumbs/`, drawn by `src/THUMB_youtube.html?v=a|b|c`): A "GOOD MORNING!!!", B "CALL ME.", C "HELLO? HELLO?". All star Mum. Run them in YouTube's Test & Compare under title 1.

## How it is built

- **The look:** the channel's kits (`kit/pov.js`, `kit/sets.js`), extended for this story.
- **"You"** is the series hero, unchanged.
- **The setting is international,** at the author's request. Mum is the Seven Days `mum` (bun, round glasses, orange cardigan), "that man" is the Seven Days `stranger`, and Dad, a sister, an aunt and a cousin are new international designs (`frames/SHEET_cameos.jpg`).
- **New poses for Mum** (`frames/SHEET_mum.png`):
  - the phone at arm's length with her glasses down;
  - talking into it like a sandwich, in five voice-note variants;
  - one-finger typing;
  - lemon water;
  - the phone to her heart.

  Plus the hero's reading pose, a sofa lean-in and a chair slump.
- **The app** is a generic chat app of our own, called "Chat": cream and soft-blue bubbles, a "Shared ×999" forward tag, our own voice-note player, and orange call badges.
  - No real logo, icon, wording, green or ticks appear. Two independent reviews checked for this, and every likeness they found was replaced.
  - The narration and the title name the app.
- **New sets and screens** (`frames/SET_mum_*.png`): Mum's kitchen (with a kettle, a door and a table), the bedroom at dawn, and the app's screens: thread, group, typing, voice note, the full-screen picture view, a contact card, outgoing and incoming calls, and recording. Plus the MESSAGE cards and other cards.
- **The engine:** eleven sequences in `film/seq/`, every shot anchored to a spoken word and planned in `design/SEQUENCES.md`; `film/mum.js` holds the shared staging. The MESSAGE n card is the running gag, and Mum's chat thread grows across the video.
- **The sound:** the author's narration and four Lyria 3.5 takes in E-flat. Details are in `audio/README.md`.
  - The music: light and playful, a game-show typing hold with a cheeky clarinet, a tender bed for the last third, and a closing chord on the end screen.
  - Stop-downs after "That was the emergency" and on "OK".
  - Original effects, including a two-note message chime, with the kettle, meow and door placed in the narration's pauses.
  - Music about 15 dB under the voice; the limiter at −2.0 dBTP.
- **Reviews:** two independent reviews on the channel's rubric, each followed by a fix round:
  - preview 1 scored 7.5 and passed only just;
  - preview 2 scored 7.6 and passed;
  - its polish fixes are in the master (`design/REVIEW_preview1.md`, `design/REVIEW_preview2.md`).
- **Made by a team of agents** working in parallel on files each one owned (characters, sets, engine, sound, packaging, thumbnails), coordinated and reviewed by the orchestrator. The decisions settled with the author are in `design/DECISIONS.md`.

## Layout

| Path | What it is |
| --- | --- |
| `design/` | Brief, DECISIONS, SEQUENCES (the beat plan), the two reviews, `refs_seven_days/` (the author's style references) |
| `kit/` | `pov.js` (characters and props), `sets.js` (sets, screens, cards) |
| `film/` | Engine, shared staging (`mum.js`), the eleven sequences, player, `FILM.md`; `seq_i_told_one_person/` is kept for reference |
| `src/`, `frames/` | The casting sheet, character sheets, set tests, the thumbnails page, and their renders |
| `audio/` | Narration (`vo/voice.flac`) and word times, music takes (`score/`), effects (`sfx/`), sound map, README, CREDITS |
| `tools/` | Narration and word times, cue sheet, music, effects, mix, export, frames and strips, captions, shoot |
| `publish/` | Captions, chapters, titles, description, pinned comment |
| `thumbs/` | The three thumbnails and their sheet |
| `out/` | Renders and mixes (ignored by git) |

## Credits

- **Writing:** Osita Miles.
- **Narration:** the author's recording. Who voices it is still to be confirmed for the credits.
- **Animation and mix:** Claude.
- **Music:** Lyria 3.5 (SynthID-watermarked).
- **Effects:** made in code and from the series library; sources and licences are in `audio/CREDITS.md`.
- **Font:** Nunito (SIL Open Font Licence).
- **Not affiliated:** this video isn't affiliated with or endorsed by the app's maker.
