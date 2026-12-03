# Your Mum Discovers WhatsApp: decisions

Settled with the author. Started 2026-12-03.

| Decision | Choice |
| --- | --- |
| Channel | Beyond the Ordinary (the author: "this is for beyond the ordinary channel"). |
| Format | Long-form YouTube, 1920×1080, 24 fps, about 4:12: the 243.6 s narration and an 8 s end screen. |
| Voice | The author's recording, kept losslessly as `audio/vo/voice.flac` (from a 24 kHz WAV), used whole as the narration and the clock. Word times are in `audio/vo/words.json` (Whisper small.en via `tools/whisper_words.py`). `tools/vo_edit.py` spells "mom" as "mum", as in the title, and drops a re-transcribed closing line where two windows overlapped. |
| "You" | The series hero, unchanged: the author said "we use our main hero here again". |
| Setting and cast | **International, not African or Nigerian**, at the author's request. Mum is the Seven Days `mum` (bun, round glasses, orange cardigan), the hero's own mum. "That man is now very blessed" is the Seven Days `stranger`. Any other family (Dad, sister, aunt, cousin) are new international designs in the same style. Sets come from Seven Days: the living room, Mum's kitchen, the office and the street, plus the bedroom. |
| The app | A generic chat app on screen, with no real logo, name, icon or trade dress (no signature green, no tick marks styled like the real app). The narration and the title may name the app. |
| Build | In code, on the series engine, every shot anchored to a spoken word. Made by a team of agents, at the author's request. |
| Cast sheet | The author was sent `frames/SHEET_cameos.jpg` (you, Mum in five poses, that man, Dad, sister, aunt, cousin, the props) and asked only to confirm that "you" is the main hero; built as drawn. |
| Mum's reply | "OK", two letters, as the narration says ("For two letters"); captioned "OK". Open to the author. |
| App likeness | Removed everything the reviews flagged as the real app's: the handset-in-a-speech-bubble icon (now an orange handset badge), green call icons, the teal call screen (now warm dusk), the "Forwarded many times" label and double arrow (now a "Shared ×999" pill), and the voice note's avatar-with-mic and speed pill (now our own player). |
| Music | Four Lyria 3.5 takes (6 of 8 requests), all in E-flat. A game-show typing hold with a cheeky clarinet, built in code because the held-note takes came back as melodies. A tender bed from the translation on, with one soft note on "Keep one". Stop-downs after "emergency" and on "OK". |
| Reviews | Independent reviews on the channel's rubric (bar: mean ≥ 7.5, nothing under 6): preview 1 scored 7.5 (passed only just, eight fixes); preview 2 scored 7.6 (passed; its polish fixes were made before the master). |
| Thumbnails | Three posters starring Mum for Test & Compare under title 1: A "GOOD MORNING!!!", B "CALL ME.", C "HELLO? HELLO?". |
| Master | 1080p24 H.264 at CRF 18, capped at 12 Mbps; AAC 320 kbps stereo; −14 LUFS, limiter at −2.0 dBTP; `+faststart`. |
