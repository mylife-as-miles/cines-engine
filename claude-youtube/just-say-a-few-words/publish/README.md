# Packaging: POV: Someone Says Just Say a Few Words

Everything that goes up with the video, beside the master and the thumbnails. The model is *Starts Next Monday*'s
packaging (`claude-youtube/starts-next-monday/publish/` in its own worktree), whose caption tool this episode's
`tools/make_captions.py` adapts.

| File | What it is | Made by |
| --- | --- | --- |
| `captions.srt` | English captions for YouTube: 76, phrase by phrase | `python3 tools/make_captions.py` |
| `captions.vtt` | the same text and timing as WebVTT | the same |
| `captions.txt` | the caption text, one caption a line (" / " is a line break), with the style notes; the source of both | by hand |
| `chapters.txt` | the nine chapters, from the narration's word times | `tools/make_captions.py` |
| `description.md` | the description to paste (hook, chapters, closing question, credits, hashtags), the tags, and the upload settings | by hand; the tool rewrites its chapter lines |
| `titles.md` | eight titles, the top three paired with thumbnail ideas, and which title to run the Test & Compare under | by hand |
| `pinned_comment.md` | the pinned comment: the closing question, three openers and the three-step challenge | by hand |

## Rebuild

After any change to the narration (`python3 tools/vo_edit.py`, which rewrites `audio/vo/words.json`):

```sh
python3 tools/make_captions.py --check --list   # the checks, and every caption with its times; nothing written
python3 tools/make_captions.py                  # writes captions.srt/.vtt, chapters.txt and the description's chapters
```

The tool takes each caption's times from its words, starts it 0.1 s before the voice (measured on
`out/vo/narration.wav`), and stops with the place to fix if the words in `captions.txt` no longer match the
narration. It fails if a caption is under 1.2 s, over 20 characters a second, over two lines of 42 characters, or
overlaps the next; if a character line has lost its quotation marks, or anything else is quoted; or if a chapter is
under 10 s. It needs numpy for the onset check (the earshot venv has it; without numpy it skips that check and says
so).

What changed from Monday's tool: this narration's FIXES ("Mistake 1" to "Mistake one", "10" to "ten"), STARTS,
QUOTED and CHAPTERS; a character line may now run across a forced line break; quoted text must be a character line
or a phrase named as a phrase (MENTIONS: "a few words"); and a caption too short to read now borrows time from the
silence before it before it delays the next caption. (Monday's order made "Good evening." push the demo's next line
0.15 s after its voice.)

## What was checked

- **Words:** every caption's words match `audio/vo/words.json` (the tool's alignment, 529 of 529). A second,
  independent hearing of the whole take (Whisper medium.en, 28 s windows) agrees on 528 of 529. The one it drops is
  "enjoy" in "please, enjoy the rice" (170.1-170.4 s): the voice runs on unbroken there, whisper-large-v3-turbo hears
  "Congratulations, and please, enjoy the rice.", and the forced alignment places "enjoy" at 170.14-170.38 s. The
  turbo also confirms "Not 10 points, one. Step three" and "But you were great." `audio/vo/words.json`'s own fix
  ("You say your three steps", not "you're") is kept; medium.en hears "your" too.
- **Timing:** the captions' own words were forced onto the narration (wav2vec2-base-960h, CTC Viterbi alignment)
  and every caption checked against where its first and last words are spoken, and against the take's level
  contour (10 ms frames): none appears after its first word or leaves before its last word's voice dies away.
  Three word starts that Whisper had 0.17 to 0.53 s off were corrected (STARTS in the tool, each checked on the
  contour):
  - "and everyone is watching the rice" was 0.46 s early;
  - "Congratulations" was 0.52 s late;
  - a breath before "Back to the wedding" had been taken for the voice, so the caption came 0.55 s early and the
    chapter at 2:58 instead of 2:59.

  76 captions from 0.00 to 207.36 s, each 1.20 s to 4.96 s, the fastest at 17.3 characters a second, the longest
  line 41 characters. They lead the voice by 0.00 to 0.36 s, except "Step three" (2:20.96), which appears on its
  forced start, one frame after the hiss of its "S" (a breath sits in the pause before it, so the onset check
  leaves it). No voiced moment goes uncaptioned, and there are no gaps between captions.
- **Character lines** in quotation marks: the MC's "Please come and say a few words."; the brain's "Don't worry, I
  have an opening."; and yours: "Good evening." at the mic, "The previous speaker said everything I wanted to
  say.", "Let me take you back to the year 2009.", and the demo speech from "Good evening. Last week my phone fell
  into water" to "enjoy the rice.", one sentence (and one pair of marks) per caption. The only other quotation
  marks name the MC's phrase as a phrase ("a few words" in mistake two); the closing question hyphenates it, as the
  brief does.
- **Chapters:** nine, the first at 0:00, each starting on the second its first word's voice begins and lasting at
  least 10 s ("A quick pause" is exactly 10 s, 1:18 to 1:28). They match `design/SEQUENCES.md`, including 2:59 for
  "Back to the wedding" once the breath before it was set aside.
- **Brands:** none in the titles, captions, tags, pinned comment or thumbnail ideas. The description's credits name
  the music's sample libraries, as their licences ask.

## Open, for the author

- **Narration credit:** "the author's recording [credit to confirm]" in the description.
- **Music and effects lines:** the music is composed in code (no Lyria), played by TWELVE's sampler (grand piano,
  upright piano, cello) and fluidsynth (the band), as `tools/score_compose.py` lists today. The libraries are
  credited as *The D-Word* credits them. Confirm both lines against `audio/CREDITS.md` once the Sound agent has
  written it (asked in `design/REQUESTS.md`).
- **Spelling:** US, as for *Starts Next Monday* ("kilometers"). Numbers to ten in words ("Mistake one", "Ten
  seconds", "not ten points"); the clock is written as said ("Two minutes 30", "One minute 30").
- **"a few words" in quotation marks** in mistake two (You believe "a few words" means a few words), so the
  sentence parses at reading speed. Drop the marks if the author wants quotation marks kept for spoken lines only.
- **The child** is never "he" or "she" in the packaging; the fourth thumbnail idea waits on the Characters agent.
