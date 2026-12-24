# check:narration

*Helper report, 2026-12-03 23:07 UTC*

## files

- /home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/tools/vo_kokoro.py
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/lines.json
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/narration.wav
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/01_03.wav (and 02_03, 02_04, 02_08, 03_02, 03_05, 06_05, 08_02, 08_09, 09_01, 09_03, 10_02 .wav, re-recorded)
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/timing_scratch.json
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/VOICE.md
- /home/user/cines-engine/claude-youtube/521-days-missing/out/vo_check/asr_report.json

## how_to_run

Run from /home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/tools with HF_HUB_OFFLINE=1 OMP_NUM_THREADS=2 ASR_THREADS=2 PYTHONPATH=<scratchpad>/voice/.venv-asr/lib/python3.12/site-packages <scratchpad>/voice/.venv/bin/python. To re-record lines: vo_kokoro.py <subset_in.json> <tmp_dir> --voice am_michael, then copy the wavs into ../scratch and merge their records into lines.json. Write to a temp dir because the tool overwrites lines.json with only the lines you ran. To check: asr_check.py ../scratch/lines.json ../scratch --out <report.json>. narration.wav and timing_scratch.json were rebuilt from the files on disk (each line followed by its 0.45 s pause).

## proved_by

**Pronunciation.** I added two hints to the SAY table in vo_kokoro.py:
- Oregon: `[Oregon](/ˈɔɹɪɡən/)`. It was `ˈɔɹəɡˌɑn` (OR-uh-gahn) and is now OR-ih-gun.
- Boise: `[Boise](/bˈYsi/)`. It was `bˈYzi` (BOY-zee) and is now BOY-see.

I re-recorded 12 lines: the 11 with Oregon (01_03, 02_03, 02_04, 02_08, 03_02, 03_05, 06_05, 08_02, 08_09, 09_01, 09_03) and 10_02 for Boise. Their new phonemes in lines.json show the hinted readings. These were already right from the phonemes and got no hint: Harmel `hˈɑɹmᵊl`, Huntington `hˈʌntɪŋtᵊn`, Ontario `ɔntˈɛɹiO`, Logan Canyon `lˈOɡən kˈænjən`, [home town] `ɡˈɑɹdən sˈɪTi`, Among Us `əmˈʌŋ ˌʌs`, FBI `ˌɛfbˌiˈI`, plus Utah and Idaho.

**Round trip.** asr_check.py ran over all 91 lines on disk. The overall word error rate is 0.009 over 1,942 words.
- Number spellings, not errors: 01_03, 02_03, 04_07, 09_01, 09_03, 12_01.
- Name spelling: 10_04 heard "Harmal".
- Four real differences: 01_05 "person's", 02_04 "are led", 04_01 "set", 07_08 "listen". I re-recorded each once with the same text and the recogniser gave the same result, so the original takes stay. I measured them with word timestamps and band energy:
  - **02_04 is a real slur and remains.** In "Prosecutors allege he…" the take drops the final "-dge" of "allege". High-frequency energy after the vowel is 1–2%, against a burst of about 56% in "alleges" in 03_03. A 0.5 s pause follows where the script has no comma. The phonemes are correct (`əlˈɛʤ`).
  - 07_08 and 04_01 are ordinary connected speech: the -ed runs into "to", and the d in "said" is devoiced.
  - 01_05 is the "s" of "search" running back onto "person".

**Pace** (no speeds changed). Overall 157 words a minute over speech time (161 counting numbers as spoken), 149 including pauses.

| Chapter | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wpm | 161 | 154 | 158 | 157 | 172 | 161 | 162 | 157 | 145 | 141 | 160 | 170 |

- **29 lines faster than 175.** Most are under 3 s and swing widely. The long ones that matter are 06_07 (194), 12_03 (191) and 12_04 (179).
- **11 lines slower than 135.** Most are slow only because the script writes numbers as digits and joins words with em dashes. Counted as spoken, only 08_09 (120), 09_01 (126) and 11_03 (133) are truly slow.

Every line's length and rate are in VOICE.md and lines.json.

**Files.** lines.json durations now match the files on disk. narration.wav is 765.933 s at 24 kHz, -27.2 LUFS integrated, sample peak -3.4 dBFS. timing_scratch.json has 91 entries with t0 taken from sample counts.

Kokoro ran offline with 2 threads at nice 10. No paid calls and no downloads. No narration words were changed.

## not_done

- 02_04's swallowed 'allege' is not fixed. One re-record with the same text gave the same slur. Fixing it needs the author's or lead's choice: a phoneme hint that stresses the ending, or a different voice.
- I measured with the recogniser and band energy; nobody has listened to any line by ear.
- I did not mix or set loudness for the narration. It is the raw read at -27.2 LUFS.
- I did not change the pace of flagged lines, as instructed.

## problems

- vo_kokoro.py overwrites lines.json with only the lines it was given, so a partial re-record into the scratch folder would erase the other lines' records. I recorded into a temporary folder and merged the results.
- asr_check.py's number table does not cover 521, 15, 17, 30 or 39, so these show up as differences when they are only spelling.
- Splitting on spaces undercounts words joined by em dashes and numbers written as digits (for example 06_04 and 12_02), so those lines look slower than they are. VOICE.md gives both counts.
- One stray Artifact call with /dev/null was refused and did nothing.
