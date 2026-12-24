# port:sound

*Helper report, 2026-12-03 23:16 UTC*

## files

- /home/user/cines-engine/claude-youtube/521-days-missing/audio/tools/mix.py
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/tools/sfx_gen.py
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/tools/score_synth.py
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/cues.json
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/SOUND_PLAN.md
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/SCORE.md
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/LISTEN.md
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/score/placements.json
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/score/check.json
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/score/{pulse,drone,tick,rhythm,high,cautious,forward,handoff,swell,neutral,piano,last}.flac
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/sfx/plan.json
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/sfx/check.json
- /home/user/cines-engine/claude-youtube/521-days-missing/audio/sfx/{amb_meeting_room,amb_lake_dusk,amb_canyon_river,amb_house_night,amb_basement_hum,amb_bedroom_fan,amb_office_night,amb_desert_wind,amb_courtroom,sfx_clock_tick,sfx_car_pass,sfx_gravel_arrive}.flac
- /home/user/cines-engine/claude-youtube/521-days-missing/out/audio/test_ch01_02.m4a
- /home/user/cines-engine/claude-youtube/521-days-missing/out/audio/test_ch01_02.json
- /home/user/cines-engine/claude-youtube/521-days-missing/out/audio/earshot.log

## how_to_run

All commands run from /home/user/cines-engine/claude-youtube/521-days-missing. PY means $WORK/voice/.venv/bin/python. Any Python with numpy works for mix.py; the mixer uses ffmpeg for decoding and loudness.
- To mix the whole film: `PY audio/tools/mix.py --m4a out/audio/mix.m4a`. It reads design/edit/EDL.json when that file exists. Until then it builds the voice clock from audio/vo/scratch/lines.json plus the holds in audio/cues.json "clock".
- To mix a stretch: add `--lines 01.01-02.08`.
- Other options: `--edl PATH`, `--voice DIR` (to drop in another narrator), `--beds picture` (takes each shot's room from its stage once the shot plan exists), `--stems`, `--mute beds,effects,score`, and `--keep-wav`. Without `--keep-wav`, the WAV is deleted after the AAC encode to save disk.
- The report is written beside the output as <name>.json.
- To rebuild the proof: `PY audio/tools/mix.py --lines 01.01-02.08 --out out/audio/test_ch01_02.wav --m4a out/audio/test_ch01_02.m4a`.
- To remake the sounds: `PY audio/tools/sfx_gen.py gen|finish [id...]` (Stable Audio through audiocpp_cli with 2 threads, run under nice) and `PY audio/tools/sfx_gen.py synth_tick` for the clock.
- To check the sounds and the score with earshot: `/home/user/leonxlnx/earshot/.venv/bin/python audio/tools/sfx_gen.py check` and `.../python audio/tools/score_synth.py --check`.
- To remake the score: `PY audio/tools/score_synth.py [cue...]`.
- The editor should copy the holds in audio/cues.json "clock" (02.07 0.5, 03.02 0.8, 03.03 0.8, 06.07 1.5, 07.01 0.6, 07.02 0.6, 09.05 2.0, 12.05 1.05, plus a 12 s tail) into design/edit/cut.json.

## proved_by

The proof is out/audio/test_ch01_02.m4a: 148.9 s of chapters 01 and 02 (the scratch narration, the beds, one effect and the working score). The AAC file is 48 kHz stereo at about 253 kb/s.
- Loudness: -14.2 LUFS integrated, measured twice: by the mixer, and again on the m4a with ffmpeg ebur128 run on its own.
- True peak: -2.0 dBTP in the WAV and -1.9 dBTP after the AAC encode, inside the -1.5 ceiling.
- Loudness range: 2.3 LU.
- Quietest and loudest minute: 2:00-2:29 at -14.3 LUFS and 0:00-1:00 at -14.1 LUFS.
- Digital silence: none.
- Stem measurements, with the score and beds each mixed alone (400 ms RMS):
  - The music sits about 26 dB under the voice (about -42 against -17 dBFS), and the beds sit at about the same level.
  - Both stop-downs (the drop at "Among Us", 15.9-17.0 s, and the half beat after 02.07, 136.0-136.8 s) take the score to exact zero, while the room stays.
  - In the few long gaps the music is only 1.2 dB above its level under the voice. That is expected: lines 0.45 s apart are held as one duck so the music does not pump.
- The mixer also ran on the assembler's design/edit/EDL_test_ch01.json, once in script bed mode and once in picture bed mode. Both gave -14.1 LUFS, an AAC true peak of -2.0 / -1.9 dBTP, and no digital silence.
- Tuning: the strongest spectral peaks of every score cue are within 7 cents of equal temperament at A=440.
- earshot, for the score: no cue is heard as drums, voice or choir (each at most 2%, and 9% choir only for the last chord).
- earshot, for the sounds (forced choice):
  - Pass: meeting room 98%, lake 99%, river 98%, house 89%, basement 99%, office >99%, wind 99%, courtroom retake 95%, car 78%, gravel third take 99%, clock 98%.
  - The bedroom fan fails: both takes are heard as an aircraft engine. It is flagged in LISTEN.md.

## not_done

- Nothing has been judged by ear. audio/LISTEN.md lists what a person needs to check, with times in the proof: whether the one-beat drop at Among Us can be heard with music this low, the overall score level, whether the tick texture reads as a countdown, the fan, the far car, the swell, and where the last note falls.
- Only chapters 01-02 were mixed and measured. Chapters 03-12 are fully placed in the data but have never been rendered. Their stop-downs (04.07, 06.07, 08.02-08.03, 09.05 swell, 12.05 silence, last-note decay) are untested, apart from the anchor maths.
- There is no design/edit/EDL.json yet, so the mix uses the voice clock built from lines.json. The holds this plan asks for are not in any cut until the editor copies them across.
- The beds follow line anchors (script mode). The picture mode (stage_beds) works but waits for the shot plan; design/SHOTPLAN.md was not read because it did not exist.
- The real score is not generated. The Lyria package in SCORE.md (10 cues, USD 0.80 planned, 1.28 at most) needs the author's go and a Gemini key.
- audio/CREDITS.md was not written; the task did not name it. The Stability AI Community License note is in plan.json.
- Word positions inside 01.02 (Among Us) and 04.07 (the last sentence) were estimated from pauses in the scratch takes; no ASR model was available in the venvs. They need re-measuring with the final voice.

## problems

- The script's audio notes quote two lines that the read does not contain. For "Then she was gone" I used the end of 02.07. For "But the search did not stop" I followed the task and put the silence before 04.07's last sentence. The other reading would be a silence before 03.08, "Still, the search had not stopped." This is flagged for the author in SCORE.md and LISTEN.md.
- Placed effects are down to two: the far car (02.08) and patrol cars on gravel (09.01). The courtroom door was dropped after three Stable Audio takes, which earshot heard as a drum (99%), a gunshot (>99%) and an explosion (96%); no file was kept. The Stable Audio clock take had no tick, so I synthesised one in numpy. It is made but not placed, because the score's ticking texture is chapter 2's ticking and two tickings fought. Its use in ch 12 would clash with the piano's 60 bpm.
- Stable Audio's room tones swelled and knocked: the fan had knocks 17 dB above its level, the office had one, and the courtroom rose and fell over 28 dB. sfx_gen.py now rides every bed toward its median level, computed circularly so the loop still matches. The fan still has one 6 dB dip.
- The bedroom fan bed reads to earshot as an aircraft engine in both takes. I kept it for the ear to judge.
- With the scratch read's 0.45 s pauses, the music cannot rise between lines without pumping. The author's "a little up between lines" only happens in holds and between chapters unless the cut leaves longer breaths.
- One earshot check ran while the machine's memory was tight, and the kernel killed a process for lack of memory. I did not start it and cannot tell whose it was, possibly another agent's render. My own jobs all finished. Load average was 9-10 throughout, from the Blender agents.
- Disk: about 3.6 GB free at the end. audio/score is 56 MB and audio/sfx is 34 MB of FLAC. The raw takes, the proof WAV and the stems were deleted.
- No memory notes were used. Nothing new was learned that belongs in memory beyond what is in these files.
