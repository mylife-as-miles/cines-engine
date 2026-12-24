# Build sound waves and captions

*Helper report, 2026-12-23 06:33 UTC*

Task: the sound wave and word captions for the six real voices (#52). They are built and tested on the finished shots. `cut_v2.json` and `EDL_v2.json` are unchanged, and nothing is committed.

**Files:** `gfx/voice.html`, `tools/voice_cards.py`, `tools/voice_words.py`, `design/edit/voice_cards.json`

**After every `relist.sh`** (it wipes the layers):
1. `python3 tools/voice_cards.py --apply design/edit/cut_v2.json`
2. `$S/gfxenv/bin/python tools/assemble.py time --cut design/edit/cut_v2.json`
3. Film the shots step 1 names (14 now).

**New voices** (need `"real": true` in `timing_v2.json`), before step 1:
- `python3 tools/voice_words.py 01.01r 09.03r 08.03r`
- Add side, pages and veil per shot in `voice_cards.json`.
- `python3 tools/voice_cards.py` alone prints "LOOK" warnings.

**Measured on the frame grid:** all 172 words appear within 0.05 s of their set times. Last words stand at least 0.79 s. Words hold still over every cut except 08-01b/c, where they move on purpose.

**Weak:**
- Word times were read from spectrograms, not by ear.
- In 08.04r, "I am so proud" brushes the orange lamp as it leaves.
- In 06.04r, words cross the mother's back.
- In 06.05r, the wave touches her fingers.
- Automatic line breaks are only a fallback.

**Sheet I looked at:** `$WORK/title/cards/final.jpg` (phone size: `final-phone.jpg` beside it)
