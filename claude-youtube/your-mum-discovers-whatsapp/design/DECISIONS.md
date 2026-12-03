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
