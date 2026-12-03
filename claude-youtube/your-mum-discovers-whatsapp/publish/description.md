# YouTube description

Paste the text inside the box into YouTube's description field. The chapter lines are rewritten from the
narration's word times by `python3 tools/make_captions.py` (after any change to the narration). Edit their titles
in that tool.

Before posting:

- **Narration credit:** confirm it. The credit says "the author's recording". If someone else voiced it, name
  them on the "Narration" line and in the how-it-was-made line. If it is a synthetic voice, say so there and see
  "Altered or synthetic content" below. Then delete the bracket.
- **Sound effects:** check the line against this video's `audio/CREDITS.md` once the Sound agent has written it.
  It should say which effects are new and where they come from. The line below follows the series library, copied
  from *I Told One Person* (`audio/CREDITS_i_told_one_person.md`).
- **Music:** the line follows the series (Lyria 3.5, with SynthID). Check it against `audio/CREDITS.md` too.

```text
Your mum has just discovered WhatsApp, and your phone will never be the same again.
The 6 a.m. glitter rose, the lemon-water forward, "Call me" with no reason, the nine-minute voice note and four minutes of typing: the five messages every mum sends, and what each one really means.

0:00 Mum discovers the app
0:16 Message one: the rose
0:45 Message two: the forward
1:12 Message three: call me
1:40 A quick pause
1:50 Message four: the voice note
2:32 Message five: typing
2:50 Let me translate
3:23 Three small things
3:47 Keep one

What is the funniest message your mum has ever sent you? Drop it in the comments, exactly as she sent it. I am collecting them.

How this was made: animated in code, frame by frame, to the author's narration, with music generated with Lyria.

Written by Osita Miles
Narration: the author's recording [credit to confirm]
Animated and mixed with Claude
Music: generated with Lyria 3.5 (Google DeepMind); the audio carries a SynthID watermark.
Sound effects: made in code with earshot from public-domain recordings and CC0 instrument notes; Stable Audio 3.0 Small (Stability AI Community License); CC0 recordings from Freesound and BigSoundBank.
Font: Nunito (SIL Open Font License)

WhatsApp is a trademark of its owner, Meta. This video is not affiliated with or endorsed by WhatsApp or Meta; the chat app on screen is made up.

#mum #familychat #animation
```

## Tags

For YouTube's tags field (under 500 characters; this list is 390, or 412 counted
YouTube's way, with quotes round each tag of more than one word). Tags are for search, so they also carry
the American spelling "mom", which many viewers type. The video, captions and description stay British.

```text
your mum discovers whatsapp, mum on whatsapp, mom on whatsapp, mum messages, funny mum messages, funny mom texts, mum voice note, mum is typing, good morning messages, glitter rose, call me, have you eaten, family group chat, parents and technology, relatable family, pov animation, animated explainer, beyond the ordinary, i told one person, you've changed, what if you said no to everyone
```

## Upload settings

- **Title and thumbnail:** see `publish/titles.md`. Run the three thumbnails in Test & Compare under title 1.
- **Captions:** upload `publish/your_mum_discovers_whatsapp.en.srt` as English. The `.vtt` has the same text and
  timing, for players that want WebVTT. CAPTION_STATS `publish/captions.txt` is the plain transcript, one caption a
  line (" / " marks the line break), and the source the tool builds the captions from.
- **Audience:** not made for kids. "Made for kids" turns off comments, which this video asks for.
- **Category:** Comedy (Film & Animation also fits).
- **Language:** English, for the video and the captions.
- **Altered or synthetic content:** no, if the narration is a real person's recording. The picture is clearly
  animated, and the description says how it was made and that the music is generated. Switch it on only if the
  voice is a synthetic copy of a real person.
- **The app's name:** it is in the title, the narration, the captions and the tags, because it is what the video
  is about. It is never on screen, and the thumbnails must not show its logo, icon or green. The last line of the
  description says the video is not affiliated with or endorsed by its maker.
- **Chapters:** YouTube reads them from the description. CHAPTER_STATS
- **End screen:** END_STATS Link the series' latest video, *I Told One Person*, or its first, "What If You Said
  No to Everyone for 7 Days?", and add a subscribe button.
- **Playlist:** add it to the series playlist after *I Told One Person*.
- **Pinned comment:** `publish/pinned_comment.md`.
