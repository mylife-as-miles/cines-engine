# verify:narration

*Helper report, 2026-12-03 23:52 UTC*

**works:** True

## checked

- Read AGENT_BRIEF.md, DECISIONS.md, VOICE.md, vo_kokoro.py and asr_check.py.
- Words: all 91 lines in scratch/lines.json have the same id, order and text as design/script/script.json, character for character. The word count is 1,903. Each 'say' string with its pronunciation hints removed is the script text again, so no narration word was changed.
- Files: every one of the 91 line WAVs exists, is 24 kHz mono 16-bit, and is within 1.5 ms of its lines.json duration.
- narration.wav, searched sample by sample: every line file sits in it bit for bit at its timing_scratch.json t0 (offset error 0 samples, t0 rounding at most 0.5 ms), with a 0.45 s pause after each line. My rebuild script reproduced the delivered narration.wav byte for byte and timing_scratch.json value for value, before I changed anything.
- Loudness with ffmpeg ebur128: -27.2 LUFS integrated, LRA 2.9 LU, sample peak -3.4 dBFS, true peak -3.4 dBTP. This matches the claim before and after my fix. No line clips (the loudest peaks at -3.4 dBFS). No line has digital silence inside it longer than 50 ms. No line starts or ends abruptly: there is a 10 ms fade, 20 to 100 ms of lead-in and 90 to 320 ms of tail. No line is near Kokoro's token limit (the longest is 372 phoneme characters, one chunk each).
- Pronunciation: all 11 Oregon lines carry ˈɔɹɪɡən in their phonemes, and the Boise hint is in 10_02, as claimed.
- Re-record command, run as documented (vo_kokoro.py with --voice am_michael into a temporary folder): it ran offline with 2 threads in 18 s for 3 lines. It left the delivered lines.json untouched (same md5). The durations and phonemes match the delivered records.
- asr_check.py, run as documented on 6 lines (02_04, 06_07, 07_08, 10_02, 10_04, 12_01): it reproduced the reported differences ('are led', 'listen', 'Harmal', '521'). The full asr_report.json matches the claim: WER 0.0093 and the 11 lines listed.
- 02_04 slur, measured on my own with word timestamps and 2.5-8 kHz band energy: 'allege' runs 0.66-1.14 s and ends in a fading vowel with 0-2% high-band energy and no affricate burst. A 0.54 s gap follows before 'he'. The claim is confirmed.
- Girl's name: I compared every proper noun in VOICE.md, both tools, lines.json, lines_in.json, timing_scratch.json, asr_report.json and vo.log against the script's words. Nothing outside the script is a person's name (the extras are Kokoro, Apache, Baiyun, Qingdao, Guangdong, 'Harmal' and log words). All file names are numbers only.
- Paid calls and downloads: both tools use only local Kokoro and faster-whisper, with no API keys or HTTP. vo.log shows one free, unauthenticated Hugging Face Hub check on the first run. The model cache files are dated 26-28 Nov, so nothing new was downloaded. There is no picture, so nothing in this delivery could copy a real game.
- Not checked: nobody has listened by ear, me included. I did not run the whole-film ASR again (only the 6 lines plus the 2 new takes). I did not judge picture, since the narration delivery has none. I measured the other agent's two-chapter test mix (out/audio/test_ch01_02.m4a: -14.2 LUFS, true peak -1.9 dBTP, 148.95 s) but did not review it.

## faults

- **severity:** major
  
  **where:** audio/vo/scratch/02_04.wav (line 02.04, 'Prosecutors allege he had met the girl...')
  
  #### what
  
  The take drops the end of 'allege', so it is heard as 'Prosecutors are led. He had met the girl...'. This loses the legal attribution that DECISIONS.md requires for an unconvicted man, and the line plays as a statement of fact. The default reading əlˈɛʤ does this every time. Trial readings showed that spelling the affricate as d + ʒ (əlˈɛdʒ) gives an audible burst (about 90% of the energy in 2.5-8 kHz for 60 ms), and ASR hears 'allege'.
  
  **fixed:** True
- **severity:** minor
  
  **where:** Fix details (what I changed)
  
  #### what
  
  (1) In audio/vo/tools/vo_kokoro.py, SAY['a'] gains 'allege': '[allege](/əlˈɛdʒ/)', with a comment. (2) I re-recorded 02_04 and 02_06, the only lines with the whole word 'allege', using the documented command into a temporary folder, then copied them into audio/vo/scratch. 02_04 went from 10.366 to 10.339 s and 02_06 from 7.053 to 7.150 s. ASR reads both word for word. (3) I merged their two records into scratch/lines.json. (4) I rebuilt scratch/narration.wav (now 766.002 s, still -27.2 LUFS and -3.4 dBTP) and timing_scratch.json with the same layout the deliverer used. A sample search confirms every line is at its t0 and the text still matches the script. (5) VOICE.md: added the hint row, rewrote the 02_04 entry as fixed, total 766.0 s, speech 725.1 s, chapter 02 speech 78.9 s, and WER 0.009 before, 0.008 after. (6) In out/vo_check/asr_report.json I replaced the two lines and set overall_wer to 0.0082, with a note. The old takes, lines.json and timing are kept in out/vo_verify/orig/.
  
  **fixed:** True
- **severity:** minor
  
  **where:** audio/vo/scratch/02_04.wav, about 1.30-1.58 s
  
  #### what
  
  After the fix there is still a 0.28 s gap between 'allege' and 'he' where the script has no comma (it was 0.54 s). This is a slight hesitation, not a lost word. Someone should check it by ear. If it bothers the author, the remedy is a different voice, or trimming the gap in the edit.
  
  **fixed:** False
- **severity:** minor
  
  **where:** out/audio/test_ch01_02.m4a (the sound agent's two-chapter test mix)
  
  #### what
  
  This mix was built from the old 02_04 and 02_06 takes. From 02_05 onward, lines now start up to 0.07 s later (02_04 is 0.027 s shorter, 02_06 is 0.097 s longer). mix.py takes its clock from scratch/lines.json, so re-running it picks this up. Until then the test mix still has the 'are led' slur.
  
  **fixed:** False
- **severity:** minor
  
  **where:** audio/vo/scratch/narration.wav
  
  #### what
  
  All 91 pauses are digital zero (0.45 s each, 41 s in total). That is normal for a raw voice stem, but the final mix must keep room tone or a bed under every gap so the film never drops to digital silence.
  
  **fixed:** False
- **severity:** minor
  
  **where:** audio/vo/scratch/vo.log
  
  #### what
  
  The log is stale. It is from the first full run and ends 'assembled ... 766.82 s', which is not the current file. It also shows one free, unauthenticated Hugging Face Hub request, so the claim of no network use was not literally true, although nothing was downloaded.
  
  **fixed:** False
- **severity:** minor
  
  **where:** audio/vo/tools/vo_kokoro.py line 86; audio/vo/tools/asr_check.py line 13
  
  #### what
  
  Both of these were already disclosed by the deliverer. vo_kokoro.py writes lines.json with only the lines it was given, which is a trap if someone re-records straight into scratch/. asr_check.py's number table lacks 15, 17, 30, 39 and 521, so those numbers show up as false differences.
  
  **fixed:** False

## rule_breaches

