# Scratch narration and voice plan

*Helper report, 2026-11-27 20:29 UTC*

I've voiced the whole scratch narration (101 lines, 12:00.0 total, every chapter inside its pace target) and written the voice plan. Nothing paid was generated and no paid service was called.

**Scratch voice: Kokoro `am_michael`.** I auditioned three voices on the cold open at speed 1.0:

| Voice | earshot vs "a calm male documentary narrator speaking with quiet intensity" | earshot vs "robotic" (lower is better) | Kokoro's own grade |
|---|---|---|---|
| `am_michael` | z 5.8 (best) | z 4.9 (best) | C+ |
| `bm_lewis` | z 5.4 | z 5.5 | D+ |
| `bm_george` | z 4.6 | z 5.6 | C |

`am_michael` also has a mid-low pitch with more movement than `bm_george`, which was the flattest. I used the earshot install the other agent set up without changing it.

**Lengths and pace.** Pace here is words ÷ (voice + the ordinary 0.35 s gaps). It leaves out the marked beats and silences.

| Ch | Length | wpm (target) | Speed |
|---|---|---|---|
| 00 | 1:35.3 | 161.3 (150–165) | 0.97 |
| 01 | 1:32.0 | 159.9 (150–165) | 1.03 |
| 02 | 0:44.3 | 164.7 (150–165) | 0.98 |
| 03 | 0:55.6 | 163.8 (150–165) | 0.98 |
| 04 | 1:07.3 | 158.4 (150–165) | 1.00 |
| 05 | 1:02.2 | 156.3 (150–165) | 0.98 |
| 06 | 0:57.8 | 150.6 (150–165) | 1.05 |
| 07 | 1:24.7 | 131.2 (120–135) | 0.88 |
| 08 | 0:55.2 | 124.2 (120–135) | 0.78 |
| 09 | 1:45.5 | 131.1 (120–135) | 0.81 |

- **Total:** 12:00.0, of which 10:51 is voice and 1:09 is pauses (including the 15 s montage hold after the cold open, and 2 s at the end).
- **Overall:** 159.1 wpm in chapters 00–06 and 129.7 in 07–09.
- **Re-renders:** chapter 07 first came out at 138.2 and was re-voiced at 0.88. Chapter 09 came out at 135.0, right on the edge, and was re-voiced at 0.81 (0.79 overshot to 120.7).
- **Level:** the file is raw, −27 LUFS, true peak −2.7 dBFS; the mix sets levels.
- **Assembler:** `tools/assemble.py` can read the `lines.json` as it is.

**Lines that may sound wrong.** I can't listen, so I had all 101 lines transcribed back by speech recognition and compared with the script. They match it except for:
- **Baiyun** (03_04): Kokoro read it "BAY-yun", so I added a phoneme hint ("bye-YOON"); the words are unchanged, and the hint is recorded in that line's `say` field. It is now heard as "bayou". This is the one name to listen to.
- **Hunt, Qingdao, Guangdong, Reuters and all the dates** came back correct.
- **Guangzhou** is not in the version 2 narration.
- **Small ones:** 06_04 "Dawn" heard as "Don" (the American voice's vowel); 04_01 "she is led" heard as "she has led"; 00_04 "led" heard as "let".

**Voice plan (`audio/VOICE_PLAN.md`).**
- **Recommendation:** ElevenLabs `eleven_v4`, George, with Brian as the alternate, decided by the author's ear. Gemini TTS is the fallback.
- **Why George:** the per-line previous/next text keeps 101 lines sounding like one reading. George is the house's proven long-form narrator (Crownfall). Brian is one of the most heard stock voices on YouTube.
- **Script count:** 1,689 words, 9,477 characters.
- **Package:** about 15,200 characters: a cold-open audition in both voices (2,256), the full read (9,477), two extra takes of the 27 lines that carry the film (2,052) and a 15% retake reserve.
- **ElevenLabs cost:** about 15,200 credits, roughly 15% of the Creator plan's month, or USD 1.22–4.56. It's unknown whether the previous/next context text is billed; if it is, the worst case is about 67,000 credits (USD 5–20). The first request's cost header will show this, and generation stops there if so.
- **Gemini cost:** about USD 0.25 for the whole package.
- **Gates:** Gate 1 is the cold-open audition only (2,256 credits, USD 0.18–0.68). Nothing is sent until the author says "go".
- **Pricing source:** web search only; `elevenlabs.io` is outside this session's network allowlist, so check the account's plan and balance before Gate 1.

**Things you should know:**
- Your work-in-progress snapshot committed interim scratch files, including chapter 07 at its old speed. The `audio/vo/scratch` folder is 76 MB of WAVs and isn't in `.gitignore`. I didn't commit anything.
- The voice choice should go into `DECISIONS.md` (sound.md asks for it); I couldn't edit `design/`.
- The machine was very heavily loaded by other agents (load average 30–40 on 4 cores), so I ran a second Kokoro process for chapters 06–09 to finish sooner.
- From memory: the author's rule of showing everything and waiting for "go" before any paid generation shaped the two gates in the plan.
- Possibly worth saving (learned here): on this machine Kokoro needs Python 3.12, and the spaCy model has to come from huggingface.co because github.com release downloads are blocked.

Files are in `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/audio/`:
- `VOICE_PLAN.md`
- `vo/scratch/narration_scratch.wav`
- `vo/scratch/lines.json`
- `vo/scratch/<chapter>_<nn>.wav` (101 files)
- `vo/scratch/audition/` (the three cold opens and `audition.json`)
- `vo/tools/` (scripts to re-voice and re-measure)
