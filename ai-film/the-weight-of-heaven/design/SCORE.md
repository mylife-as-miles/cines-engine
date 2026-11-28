# The Weight of Heaven: the string theme

**Package, v1. Nothing generated. Waiting for the author's Go.** Built on the author's words of 28 November: asked whether the film is Arrival's kind or Dune's, then "So do it mean we need a song like max Richter nature of daylight", then "Yes prepare the music package".

## What it is for

The film has two kinds of stretch. The montages run on the song (`design/SONG.md`), as the author asked. The hall is the other kind: two people, low voices, one of them coming to understand. In cut v29 the hall plays over the song's chorus and choir held 17 to 25 dB down, and the song runs out at 4:12. A slow piece for a few strings sits under talk without being held down, and gives the scenes that follow something to stand on.

So: **the song for what the music carries, a string theme for where people talk.** One piece, bought once, cut into the film as the song was.

## The reference, and what was learned from it

The author named Max Richter's *On the Nature of Daylight*. What its makers and the record say (sources at the foot):

- It is written for **five string players**: two violins, one viola, two cellos.
- It is built on a **ground bass**: one bass line and its chords repeat, and the melodies are laid over it and change.
- Richter calls it a strict piece of old counterpoint, meant to be felt and not noticed. It is slow and has no drums and no voice.
- It was recorded in 2003 for *The Blue Notebooks* (2004). In *Arrival* it is not part of the score: it is laid over the opening and the ending.

What that means here: few instruments, heard close; one repeating sequence, so the piece can be cut anywhere without a seam; nothing that marks time against the actors; layers that enter one by one, so that an entry can be put on a moment of the picture.

**The piece is to be its own.** The prompt names no composer, film or piece, and Richter's recording is not used.

## Where it lies in the film

`design/boards/SCORE_map.jpg` (`tools/score_map.py`) shows it against cut v29.

| Film time | Picture | The music |
| --- | --- | --- |
| 1:59 – 2:27 | The descent, the yard | The song, as now |
| 2:27 – 3:20 | The hall: the treaty, the shutters, "The marriage bell.", Karst's figures | The song held down, as now; it leaves under "Every bell is a mountain now." |
| **3:21** | **Her bare hand on the shard** | **The strings enter**: cellos and viola only, low and soft |
| 3:25 – 4:04 | "I did not read it." … "That will carry you." … the terms | The low strings, under the talk |
| **4:05** | **"No. We would have you come down."**, then her silence | **The violin enters** as she hears it |
| 4:09 on | The truce (not made yet); she walks out | The piece at its fullest, then thinning to one held note |

The piece is asked to be about three minutes, with a minute of low strings before the violin. Its entries will not fall on these seconds by themselves: the piece is slid along the film until the violin's entry lies on her silence after "come down", and it is faded in at the hand from inside the low opening. Because the sequence repeats, any stretch can be lengthened or shortened by a bar.

**Also to be shown, at no cost:** the same piece laid from the hall's first wide (2:34), so that strings carry the whole hall and the song ends with the yard. The author hears both and chooses.

Each is a new cut beside cut v29, which is not changed.

## The key

The song was asked for in D minor and came back in **E-flat minor** (measured on 28 November: E-flat minor fits every section of it; standard tuning; about 86 beats a minute). The theme is asked for in E-flat minor at half the song's pace, so that one can leave as the other enters. If it comes back in another key, the hand-over is made in a silence instead of an overlap; a piece for strings is not to be shifted in pitch by more than a semitone.

## How it gets made

| | |
| --- | --- |
| Model | Google's Lyria 3 Pro as fal hosts it: `fal-ai/lyria3/pro`. The family that made the song (Lyria 3.5 on the author's Gemini key), so the two should sound of one world. The Gemini key itself is at its monthly cap (lesson 181); fal is not |
| Price | **$0.08 for the piece** (fal's model page, read 28 November: "Your request will cost $0.08 per audio") |
| Inputs | The prompt only (fal's schema, read the same day: a prompt of up to 5,000 characters; no length, no seed, no negative prompt). Length is asked for in the prompt, as the song's was |
| The prompt, exactly as it will be sent | `prompts/score/THEME_demo1.txt` (1,923 characters) |
| Command | `python3 tools/fal_music.py --name THEME_demo1 --prompt prompts/score/THEME_demo1.txt` |
| Comes back as | `audio/score/THEME_demo1.mp3` (MP3, 44.1 kHz, up to three minutes), with an inaudible maker's watermark (SynthID) |

One take. Spend so far about $102.45; after it about $102.53.

If the model cannot make it (it sings, or drums come, or it is an orchestra and not five players), the next thing to try is ElevenLabs Music on fal, which has a switch for no vocals and takes a plan of timed sections: fal lists it at $0.60 to $0.80 a minute, so about $1.80 to $2.40 for three minutes. That would be a new package.

## What is checked when it comes back (all here, at no cost)

- Length, loudness, peak.
- **Nothing sung:** the model returns any words it sang; `tools/hear.py`; and a look at the voice band.
- **No drums:** the share of the sound that is struck against the share that is bowed.
- **Key and pace:** against E-flat minor and 43 beats a minute.
- **Its shape:** where each layer enters, so that the violin's entry can be laid on its moment.
- Then both cuts, each checked as cut v29 was: every line still heard over the music, levels, joins.
- **What cannot be checked here:** whether it is good. That is the author's ear.

## Decided here, for the author to overrule

- **Where it enters:** on the hand (3:21). The other place (the hall's first wide) is shown beside it.
- **Five players, not an orchestra.** The reference is five; the hall is two people in a bare room.
- **No voice at all.** The song has the voices; the theme is what is left when they stop.
- **Not built from the song's hymn tune.** I said the theme might be; this model takes words only, so a tune cannot be handed to it. The two share a key and a pace. If the author wants the hymn in the strings, that is a later step with a model that takes a melody.

## Not checked

- The terms for commercial use of Lyria's output through fal, beyond fal's "Commercial use" badge. To be read before any release, with the song's.

## Sources

- Wikipedia, "On the Nature of Daylight": https://en.wikipedia.org/wiki/On_the_Nature_of_Daylight
- Wise Music Classical, the work's page: https://wisemusicclassical.com/work/48218/On-the-Nature-of-Daylight--Max-Richter
- PIN-UP, interview with Max Richter: https://www.pinupmagazine.org/articles/max-richter-interview
- fal, "Best text to music APIs 2026": https://fal.ai/learn/tools/best-text-to-music-apis-2026
- fal, Lyria 3 Pro: https://fal.ai/models/fal-ai/lyria3/pro
- fal, ElevenLabs Music: https://fal.ai/models/fal-ai/elevenlabs/music
