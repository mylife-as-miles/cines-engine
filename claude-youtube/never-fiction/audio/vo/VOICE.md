# The Murder That Was Never Fiction: the narrator's voice

Checked 1 January 2027. Nothing of the script is recorded. That waits until the author has said yes to the words.

The voice is **Kokoro `am_michael` at speed 1.0**, the narrator of the last two films. It runs on this machine and costs nothing.
The one file made so far is the test the author has: `out/vo/test/NARRATOR_TEST_v2.mp3`, 40 seconds.

## Record the whole script

```sh
bash audio/vo/tools/setup_voice.sh             # once on a new machine
bash audio/vo/tools/record_script.sh --dry     # records nothing: lists every name and number, and how it will be said
bash audio/vo/tools/record_script.sh           # records, joins, makes the MP3, listens back to it twice
```

- It reads `script/script.json` and records the rows of kind `n` (narrator) and `q` (written words the narrator reads), one take per row.
- **After a change in the words, run the same command again.** Only the rows that changed are recorded. The old take goes to
  `out/vo/lines/old/`.
- Add `--also 2.11,3.08` for real-voice rows the narrator must read because the recording never reached us.
- The same words always give the same take, sample for sample. To get a different reading, change the words or the punctuation.
- On the shared machine, put the `heavy` queue in front of the last command.

| File | What it is |
| --- | --- |
| `out/vo/lines/3_02.wav` | one row as the voice made it, 24 kHz, no treatment |
| `out/vo/lines/narration.wav`, `narration.timing.json` | every row end to end with its pauses, and where each one starts |
| `out/vo/narration.mp3`, `.wav` | the copy to listen to, with the treatment below |
| `out/vo/lines/lines.json` | every row's words, length, pause and sounds |

## The order of joining

1. **Trim.** Each take keeps 20 ms before its first sound and 80 ms after its last, with 10 ms fades.
2. **Pauses.** After each row comes its own `after` from the script, or 0.45 s if it has none.
3. **High-pass** at 70 Hz, at 48 kHz.
4. **De-esser**, on the narrator's whole track.
5. **Gain**, one for the whole track.
6. **Peak limiter** at 0.79, at 48 kHz and again at 192 kHz.

`listen_copy.py` does steps 3 to 6 for the copy to listen to, at -16 LUFS. In the film the mixer does them, with its own loudness:

```python
from deess import deess             # audio/vo/tools/deess.py
voice, _ = deess(voice, 48000)      # the narrator only, mono: after the high-pass, before the gain and the limiter
```

Never stretch the voice, and put no compressor or equaliser on it. The music and the real voices do not go through the de-esser.

## The de-esser

This voice's strongest s is almost as loud as its vowels, which stings on a phone.

| Setting | Value |
| --- | --- |
| Band turned down | 4.3 to 12 kHz, nothing else |
| Starts when | the s comes nearer than 8.7 dB to the vowels; at -16 LUFS that is -22 dB |
| Most it takes off | 6 dB, at 6 to 1 |
| Attack, release | 1.5 ms, 50 ms, looking 4 ms ahead |

| Measured in the test file | Before (v1) | After (v2) |
| --- | --- | --- |
| Loudest s, at 2.6 s ("hospital") | -14.7 dB | -20.1 dB |
| How far that is under the vowels | 0.6 dB | 6.3 dB |
| Average of all 57 s sounds | -27.5 dB | -28.3 dB |

The word recogniser wrote the same words for both, and the sound recogniser heard no s turn into a "th". Over every take made so
far (564 s, 611 s sounds), one s ended 5.5 dB under the vowels and the rest 6.4 dB or more. `listen_copy.py` prints LOOK if any is
nearer than 6 dB.

## How the names are said

These hints are in the `SAY` table of `tools/vo_kokoro.py`. They change how a name is said, never which word is said. "Heard" is what a
recogniser of sounds and a recogniser of words made of it, in sentences that are not the script's.

| Name | Said | Hint | Without the hint | Heard |
| --- | --- | --- | --- | --- |
| Maria | muh-REE-uh | `məɹˈiə` | MAH-ree-uh ("Mario") | Maria |
| Saceanu | suh-CHAH-noo | `səʧˈɑnˈu` | say-SAH-noo | right in 11 of 12 sentences |
| Ina | EE-nuh | `ˈinə` | in-AY ("An ace") | Ina |
| Suci | SOOCH, one syllable | `sˈuʧ` | SOO-sigh ("Seuss") | "Sooch", "Such" |
| Emi | EM-ee | `ˈɛmi` | the same | "Emmy" |
| Tividale | TIV-i-dale | `tˈɪvɪdˌAl` | the same | Tividale |
| Worcester | WUUS-ter, as in "wood" | `wˈʊstəɹ` | the same | Worcester |

- **Right with no hint:** Samantha Lewis, Benjamin Day, Dexter, Romania, the West Midlands, Mr Justice Bryan, Dudley.
- **In the table but no longer in the script:** Redditch, Worcestershire (WUUS-ter-shur), Wolverhampton (wul-ver-HAMP-tun), Birmingham
  (BUR-ming-um), Micra (MY-kruh), Nissan, Airbnb, allege.
- **The end of Saceanu.** The first hint, `səʧˈɑnˌu`, is the one in the test the author has. It was right there, but at the end of a
  sentence its last sound weakened to "noh" (10 of 12 test sentences). The hint above keeps "noo" and leaves the stress on CHAH: the
  last syllable stays 10 to 25 dB softer. In the middle of a line the two sound almost the same.
- **Possessives** ("Maria's") get the right ending by themselves.
- **No word in the final script has to be guessed.** The pronunciation of all 73 rows was read through on 1 January 2027, and every
  word that can be said two ways came out right: "read out", "the record", "the wounds", "he used that".

## Numbers and times

The voice reads some digits wrongly: 999 as "nine hundred ninety-nine", 12.50am as "twelve point five am", 3.42 as "three point four
two". The recorder puts these into words before the voice sees them: "nine nine nine", "twelve fifty in the morning", "three
forty-two". Years are right as digits. Write dates as "the fourth of December": "4 December" comes out as "four December".
The script already writes its times in words, which is the safest way. All of these were heard right: "three thirty-five", "ten
twenty-two", "twelve fifty", "about two twenty", "about two forty", "more than a hundred and seventy", "twenty-five years and eight
months", "the twentieth of December, 2025".
