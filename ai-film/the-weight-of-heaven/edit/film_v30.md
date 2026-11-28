# Cut v30, two versions to compare: the string theme under the hall

Made on 28 November 2026, after the author's "Yes prepare the music package" and "Use gemini". The music piece is the only thing generated (`design/SCORE.md`); the two cuts are editing. **Cut v29 is not changed, and the author has heard neither version.**

Both are cut v29's picture, copied, 248.96 s (4:09.0). Built by `tools/combine_film_v30.py`; edit list `edit/film_v30.edl.json`.

| | File | The music |
| --- | --- | --- |
| **A** | `out/review/film_v30a.mp4` · from the end of the descent: `film_v30a_hall.mp4` | The song as in cut v29 until Karst's "Every bell is a mountain now.", where it leaves (3:18 to 3:21). **The strings enter on her hand on the shard (3:21)** and carry to the end |
| **B** | `out/review/film_v30b.mp4` · `film_v30b_hall.mp4` | The song leaves after its hit, as the yard ends (2:30 to 2:35). **The strings carry the whole hall from its first wide (2:34)** |

In both:

- The theme is `audio/score/THEME_demo1.mp3` played a semitone lower by speed alone (5.6 % slower, nothing else done to it): it came back in E major, the song is in E-flat minor, and this puts the theme on the song's key-note, in the major.
- It lies 23 dB under its own full level while anyone speaks, 6 dB higher in a gap in the talk, and 13 dB higher where nobody speaks and something is seen: the hand, and her silence after "come down" (and in B the hall's first wide, the shutters and the shard). It moves between these over more than a second.
- Each line of the last talk is treated by itself, so the strings breathe up a little between the lines; the song in cut v29 was held flat through it.
- It goes out over the last second and a half.
- Every other sound is cut v29's, to the sample.

## Checked

- Both files: 5,975 frames; the sound identical to cut v29's before the music changes (A: before 3:18; B: before 2:30); peak -1.9 dBFS.
- **Every line is heard in both mixes** by the larger of the two speech models that run here (`tools/hear.py ... openai/whisper-small`), from "We stopped carrying it." to "We would have you come down.", word for word, "Anvil Vale" apart (as ever).
- Between the lines the music and room stand at -39 to -46 dB in the voice band, against voices at -24 to -31 dB.
- **Not heard by a person or an outside model.** Whether the piece is right for the film is the author's ear.

## Known

- **The piece is in a major key.** The author's reference is in a minor one. In place it will read as warmer and more hopeful than that reference, perhaps too sweet under "I did not read it." A second take in the minor is 8 cents.
- In A the strings' first 20 seconds are low strings alone, which is what was planned for the hand. In B that opening lies under the reading of the treaty and the piece is already in its middle by the hand.
- In A the song (minor) and the strings (major) do not overlap: the song is gone a quarter of a second before the strings begin.
- The piece runs 3:05 at this speed; cut v29 uses its first 48 s (A) or 95 s (B). The rest waits for the truce.
- The small speech model heard Serath's "fall" as "full" in both mixes, as it had in cut v29; the larger one hears "fall" in all three. A 4 dB lift of that line, tried on the small model's word, was taken out again.
