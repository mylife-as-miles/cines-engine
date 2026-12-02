# THE D-WORD: the score for Acts IV-VI and the end credits

Two cues, free and local, made the way TWELVE's score was made: a note list written in Python
(`tools/score_compose.py`) and played by TWELVE's sampler (`../twelve/tools/score_render.py`, its bank in
`../twelve/audio/score/bank`, credits for every sound in that bank's `CREDITS.md`).

| File | Length | Starts at | Ends at |
| --- | --- | --- | --- |
| `cueA_somewhere-to-be.wav` | 124.21 s | K08 + 26.00 s | the end of K12 (cut by take 13's alarm) |
| `cueB_ending-and-credits.wav` | 86.35 s | K14 + 19.00 s (provisional: take 14 is not delivered yet) | the end of the credits, a final chord ringing out |

Both are 48 kHz stereo 24-bit, levelled to -18.0 LUFS integrated (true peak -2.1 and -1.2 dBTP), with no ducking.
The entrances from nothing are written into the files (a slow master rise), so lay them in at 0 dB at the
times above and duck only for the dialogue.

## The theme

The intro song's vocal hook, in its own key, C minor (the Lyria take's chroma: C minor, r = 0.88). Transcribed
roughly from the song's centre channel by a harmonic-salience pitch track (a plain pYIN track could not hold the
voice over the band), then set by ear-proxy against the chords:

- A "Ron's on the phone, / Chaz is laughing on his own": Ab Bb F Eb | G C D Eb D C
- B "Stan's the boss with a heart of stone": C Eb D Bb | B Ab G
- C "Nine to five forever, that's how eternity goes": Bb D Eb F | C Eb G

Slowed from 120 to 64 BPM (a bar is 3.75 s), on a soft grand piano with room between the notes; the left hand
is sparse, rolled chords around Ab major 7, F minor 9, C minor 7 and G sus. Strings (a cello section in two
voices, the contrabass only in the credits) join with slow bows. No swells; the loudest moment of cue A is
take 11, and even there it stays soft.

## Cue A, "somewhere to be" (takes 9-12)

Times from the file's start, then from the start of the take they fall in (takes 30.04 s each, back to back).

| File s | Take time | What plays |
| --- | --- | --- |
| 0.00 | K08 + 26.00 | silence; the master rises from -32 dB to full over 11 s |
| 0.60 | K08 + 26.60 | a low open fifth, C and G, barely there, under "That's depressing." and Karen leaving |
| 4.04 | K09 + 0.00 | Ab and Eb in the left hand; the cue still rising (full at K09 + 7.0) |
| 8.10 | K09 + 4.06 | the tune, phrase A, solo piano |
| 19.35 | K09 + 15.31 | phrase A, second half |
| 26.85 to 34 | K09 + 22.8 to K10 + 0 | G sus held, one high D: the hold on Stan |
| 38.10 | K10 + 4.02 | phrase B (the phone), with more room; a two-note echo at K10 + 15.3; B again at K10 + 19.0, stopping on Ab, unresolved |
| 64.35 | K11 + 0.23 | the strings join, softly (2.5 to 3 s bows): two cello voices; the left hand moves one note a beat (the busywork, lightly); the tune A again |
| 79.35 | K11 + 15.23 | phrase C, rising to G, then falling F, Eb, D |
| 94.35 | K12 + 0.18 | thinning: the cellos let go; single piano notes; the master eases down 3 dB |
| 101.85 | K12 + 7.68 | Ab and Eb low, a quiet cello thread under the drawer |
| 105.60 | K12 + 11.43 | the tune's first two notes, Ab, Bb, unanswered (the badge) |
| 113.10 | K12 + 18.93 | the held, unresolved chord (Ab major 9 over Ab, the cellos on Ab and Bb, very soft), to the end |
| 124.21 | K12 + 30.04 | the end of the file; take 13's alarm cuts it (give the cut 20 to 40 ms) |

## Cue B, the ending and the end credits

File 0 is K14 + 19.0 s, chosen so the first note lands at K14 + 20.0 under "I don't know." If take 14 comes in
with the line elsewhere, slide the whole cue so that file 1.0 s sits on the start of "I don't know." (the tune's
first note is at file 2.9 s and should follow the line, not cover it).

| File s | Take time | What plays |
| --- | --- | --- |
| 1.00 | K14 + 20.0 | a low open fifth, C and G, at -20 dB inside the file (well under the line) |
| 2.90 | K14 + 21.9 | the tune, phrase A, solo piano, after the line; the cue grows gently (full at file 20 s) |
| 8.50 | K14 + 27.5 | phrase A, second half, over C minor add 9, through the hold |
| 11.04 | the black | (if take 14 is 30.04 s) nothing lands on the cut: the music does not mark it |
| 12.25 | the black, the title | the C held over Ab major 9, ringing under the title card (about 11.0 to 15.0) |
| 15.04 | the credits start | |
| 16.00 | credits + 0.96 | the fuller arrangement: piano with the tune A, A, B, C; the cellos and the contrabass under it (bars 4-11) |
| 46.00 | credits + 31.0 | the cellos take the tune, an octave down; the piano answers above (bars 12-15) |
| 61.00 | credits + 46.0 | the turn: Bb sus, held for one bar |
| 64.85 | credits + 49.8 | the swing tag: the intro's own tempo, 120 BPM, swung eighths, piano alone with a walking left hand and light off-beat stabs: the hook, then B, then C, then two stabs for "The D-Word!" |
| 78.85 | credits + 63.8 | the final chord, C major (the minor theme's hopeful end), piano, cellos and contrabass, clean |
| 86.35 | credits + 71.3 | the end of the ring-out |

### Trimming and lengthening cue B

The credits were planned at about 70 s (file 15.04 to 85.04). The cue is built in whole bars so it can be cut
on bar lines:

- Shorter by 15.0 s: take out file 46.00 to 61.00 (the cellos' tune, bars 12-15), a 0.3 to 0.5 s crossfade.
  E flat major 9 then goes straight to the B flat sus turn; the swing tag and the final chord move to 49.85
  and 63.85.
- Shorter by 30.0 s: also take out file 31.00 to 46.00 (phrases B and C, bars 8-11); bar 7's A flat goes to the
  turn.
- Longer by 15.0 s: repeat file 46.00 to 61.00 once.
- The swing tag (file 64.85 to the end) is the clean ending section: it starts from the held turn, so it can be
  moved as one block to wherever the credits need their last 21.5 s.

## The ducking rule for the mix

The author's standing rules: the music carries on under the dialogue; about 25 dB under its full level while
anyone speaks, about 17 dB under between lines; every move slow (more than 1 s ramps, starting about 0.4 s
before a line), never heard pumping; gaps between lines shorter than about 2.5 s stay at -25 dB rather than
bouncing up; no cutting picture to the beat. Then check every line's clarity with the music in (a word-level
transcript of each take's dialogue with and without the cue: the same words).

Full level: cue A's full level should sit so that, between lines, the piano is clearly heard but well below the
room sound and the dialogue; cue B at full level is the end-credits music and may sit as loud as the intro song's
tail. The cues were written to be soft already (cue A's loudest moment is take 11; the hold and the black in
cue B are quiet), so the -25 / -17 dB rule is applied on top of that.

Specific moments: take 8's "That's depressing." sits over cue A's first second, when the cue is still 30 dB
down, so nothing more is needed there. In cue B, "I don't know." (about K14 + 20 to 21) sits over a single low
fifth at -20 dB inside the file; duck it by the full 25 dB anyway.

## How it was made

1. `python -I tools/score_compose.py` writes `audio/score/cueA_events.json` and `cueB_events.json` (notes, master
   automation, reverb).
2. `python -I ../twelve/tools/score_render.py audio/score/cueA_events.json <raw.wav>` (the same for B): the
   Salamander grand piano (CC-BY 3.0, Alexander Holm), the VSCO-2-CE cello section (CC0), the VSO2 contrabass
   (CC-BY 3.0, via tonejs-instruments), in TWELVE's dark stone church reverb with small sends.
3. Each raw render was measured with ffmpeg's `ebur128` and given one gain to -18.0 LUFS integrated (cue A
   +10.5 dB, cue B +5.2 dB); no limiter, no compression.

Checks run here (local): integrated loudness and true peak (above); chroma (both cues sit in C minor / A flat);
no clicks (largest sample step 0.047); the note onsets of the first 14 s fall where the plan puts them. Not yet
listened to over the picture, and not yet mixed with the dialogue.
