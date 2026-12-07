# Packaging: POV: Your Entire Life Starts Next Monday

Everything that goes up with the video, beside the master and the thumbnails. The model is the last episode's
packaging (`claude-youtube/your-mum-discovers-whatsapp/publish/`).

| File | What it is | Made by |
| --- | --- | --- |
| `captions.srt` | English captions for YouTube: 78, phrase by phrase | `python3 tools/make_captions.py` |
| `captions.vtt` | the same text and timing as WebVTT | the same |
| `captions.txt` | the caption text, one caption a line (" / " is a line break), with the style notes; the source of both | by hand |
| `chapters.txt` | the nine chapters, from the narration's word times | `tools/make_captions.py` |
| `description.md` | the description to paste (hook, chapters, closing question, credits, hashtags), the tags, and the upload settings | by hand; the tool rewrites its chapter lines |
| `titles.md` | eight titles, the top three paired with thumbnail ideas, and which title to run the Test & Compare under | by hand |
| `pinned_comment.md` | the pinned comment: the closing question, three openers and a ten-minute challenge | by hand |

## Rebuild

After any change to the narration (`python3 tools/vo_edit.py`, which rewrites `audio/vo/words.json`):

```sh
python3 tools/make_captions.py --check --list   # the checks, and every caption with its times; nothing written
python3 tools/make_captions.py                  # writes captions.srt/.vtt, chapters.txt and the description's chapters
```

The tool takes each caption's times from its words, starts it 0.1 s before the voice (measured on
`out/vo/narration.wav`), and stops with the place to fix if the words in `captions.txt` no longer match the
narration. It fails if a caption is under 1.2 s, over 20 characters a second, over two lines of 42 characters,
overlaps the next, or if a character line has lost its quotation marks; or if a chapter is under 10 s.

## What was checked

- **Words:** every caption's words match `audio/vo/words.json` (the tool's alignment), and were compared with a
  second, independent hearing of the whole take (Whisper medium.en); see the notes in `captions.txt`.
- **Timing:** 78 captions from 0.00 to 209.22 s, 1.20 s to 6.10 s each, the fastest at 15.3 characters a second,
  the longest line 39 characters; no caption changes in the middle of a word, and no voice goes uncaptioned.
- **Character lines** in quotation marks: the brain's "Today is not a real Monday. The week has already started
  badly." and "Let's do next Monday.", and Monday you's "Finally."
- **Chapters:** nine, the first at 0:00, each starting on the second its first word's voice begins and lasting at
  least 10 s ("A quick pause" is exactly 10 s, 1:17 to 1:27). They match `design/SEQUENCES.md`.
- **Brands:** none named in any file here; the domains in the thumbnail notes are invented.

## Open, for the author

- **Narration credit:** "the author's recording [credit to confirm]" in the description.
- **Music and effects lines:** follow the series; confirm them against `audio/CREDITS.md` once the Sound agent has
  written it (no Lyria take has been requested yet).
- **Spelling:** the captions are British, as the series' ("colour-coded", "pyjamas"); the brief and Whisper write
  the American. One line in `FIXES` in the tool changes it back.
- **Monday you's design:** the thumbnail notes assume option A (the gold-and-cream tracksuit), as the build does.
