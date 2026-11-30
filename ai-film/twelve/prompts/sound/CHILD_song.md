# The child's song (the film's clock from 1:29 to 2:48)

The author, 30 November: "Make it here". One take, one voice, in the order the film uses it; the gaps are set in the edit and clips G to L are cut to her. Generate: ElevenLabs Music v2.5 on Higgsfield (`elevenlabs_music_v2_5`), custom lyrics, 40 seconds, one candidate. Quoted 5.82 credits.

The carol is traditional and its tune is out of copyright.

What is uncertain, said before it is bought: a music model may add an instrument, may give an older voice than five, and may not keep the carol's own tune. It is one take at about 6 credits to find out. If it fails on the tune, the fallback is a real child's recording, which the pack asked for in the first place.

Style prompt:

```text
A cappella, one voice only. A small English girl of five singing alone in a quiet living room, close and dry, no reverb. She sings the traditional English carol "The Twelve Days of Christmas" to its traditional tune, with great care, a little flat, slowly, taking breaths in the wrong places. No instruments at all, no accompaniment, no harmony, no second voice, no choir, no percussion, no intro, no outro. Home recording, natural room quiet.
```

Lyrics:

```text
[a five-year-old girl, singing alone, unaccompanied]
three French hens, two turtle doves, and a partridge in a pear tree.

[pause]
On the fourth day of Christmas my true love sent to me
four calling birds, three French hens, two turtle doves, and a partridge in a pear tree.

[pause]
On the fifth day of Christmas my true love sent to me

[long pause, then whispered, counting slowly on her fingers, not sung]
A partridge... two turtle doves... three French hens... four calling birds...

[pause, then sung at the top of her voice, each word held]
Five... gold... rings!
```

## Takes

- t1, 30 November, on the author's "Go, one take": job `daa4e62d-57e8-4a3b-a469-8e90e413821e`, ElevenLabs Music v2.5, 40 s, quoted 5.82 credits. `out/audio/CHILD_song_t1.mp3` (40.05 s, stereo). **Incomplete: three of the five parts.** Measured here and heard by a local speech model, not by ear:
  - 0.5 to 6.3 s: the end of the third day ("three French hens, two turtle doves, and a partridge in a pear tree").
  - 7.7 to 21.8 s: the whole fourth day.
  - 27.0 to 34.2 s: the count ("a partridge, two turtle doves, three French hens, four calling birds"), voiced at her singing pitch, so sung or spoken, not whispered.
  - **Missing: "On the fifth day of Christmas my true love sent to me", and "Five... gold... rings!"** After 34.2 s the take is silent.
  - One voice at a median of 329 Hz, a child's range; nothing under 180 Hz and digital silence between the phrases, so no instrument plays under her. Whether she sounds five and whether the tune is the carol's own cannot be measured here: the author's ear decides.
