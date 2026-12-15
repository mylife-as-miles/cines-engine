# Princes Without Kingdoms · the score, as asked for

## The test take's score (15 December)

The author, on seeing the 480p test take: "Then add the music to that part. Let me see how that part is. ... Add the music to that part. Even first, let me see how it will be."

- **The prompt:** `KW1_test_score.txt` (35 seconds, instrumental, 96 BPM, in D on D, A and E, shaped to the take: pad in, piano from 5 s, strings at the lean-in from 16 s, out by 33 s).
- **Lyria 3.5 through the Gemini API** (`tools/gemini_song.py`, one request, no retry): the first request asked for WAV and was refused as an invalid argument (HTTP 400, nothing made); sent again in the default format it answered **HTTP 402, "Your prepayment credits are depleted"**. Not sent again. Nothing was made or charged.
- The author then: "Use elevenlabs", "With eleven music". **Eleven Music** (`eleven_music_v2_5`, one take, the same prompt with "35 seconds long", priced at 449.9 ElevenLabs credits, about 8 US cents): the generation **failed, "Insufficient funds"**. Not sent again.
- **What the author was shown instead:** a stand-in made in code, free (`tools/standin_score.py`: a low D pad, a felt-piano-like D4, A4, E4 every two beats from 5 s, a string swell with the one major third at 16 to 23 s, D and A to finish), laid under the take's own effects by `tools/mix_take.sh` (the take's steady hum notched out, its clicks held under a ceiling, the sum mastered and re-measured after AAC). Measured: stand-in stem −14.7 LUFS, peak −3.0 dBFS, nothing clipped; the mixed MP4 −16.0 LUFS, true peak −2.0 dBTP. earshot hears the stem as "a warm analog synth pad" and "ambient synth pad music". It shows where a score sits against the clicks; it is not the film's score.
- **Still needed for the real score:** credit on one of the two services (the Gemini prepayment in AI Studio, or the ElevenLabs account), then one request.
