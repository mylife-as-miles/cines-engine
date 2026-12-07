# YouTube description

Paste the text inside the box into YouTube's description field. The chapter lines are rewritten from the
narration's word times by `python3 tools/make_captions.py` (after any change to the narration). Edit their titles
in that tool.

Before posting:

- **Narration credit:** confirm it. The credit says "the author's recording". If someone else voiced it, name
  them on the "Narration" line and in the how-it-was-made line. If it is a synthetic voice, say so there and see
  "Altered or synthetic content" below. Then delete the bracket.
- **Music:** the author asked for the episode's own music, composed in code as in *TWELVE* and *The D-Word*,
  so there is no Lyria and no SynthID line (`design/DECISIONS.md`, "Music"). The score is played by TWELVE's
  sampler and the Fluid R3 GM soundfont. Two of the sample libraries are CC BY 3.0, which asks for credit where
  the video is published, so the description names them, worded as in *The D-Word*'s README. Once the Sound
  agent has written `audio/CREDITS.md`, keep only the instruments the score really uses.
- **Sound effects:** check the line against `audio/CREDITS.md` too. It should say which effects are new and
  where they come from. The line below follows the series library, as credited in *Your Mum Discovers WhatsApp*
  (`audio/CREDITS_whatsapp.md`).

```text
It is Tuesday, and your entire life starts next Monday. Not today. Today is too messy.
Meet Monday you: he wakes at five, reads ten pages, answers every email, and he has never once arrived. Here is why, and the ten-minute trick that starts the thing today.

0:00 Your life starts Monday
0:21 Meet Monday you
0:54 Monday arrives
1:17 A quick pause
1:27 The preparation trap
1:50 Why you do it
2:17 The fix: three steps
3:01 Monday you arrives
3:19 Tell me

What is the one thing you keep starting next Monday? Drop it in the comments. I am collecting them.

How this was made: animated in code, frame by frame, to the author's narration, with music composed in code for this video.

Written by Osita Miles
Narration: the author's recording [credit to confirm]
Animated and mixed with Claude
Music: composed in code for this video. Piano: Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0). Double bass: tonejs-instruments by Nicholaus P. Brosowsky (CC BY 3.0), recorded by Versilian Studios. Cello and upright piano: VSCO 2 Community Edition by Versilian Studios (CC0). Other instruments and stings: the Fluid R3 GM soundfont by Frank Wen (MIT).
Sound effects: made in code with earshot from public-domain recordings and CC0 instrument notes; Stable Audio 3.0 Small (Stability AI Community License); CC0 recordings from Freesound and BigSoundBank.
Font: Nunito (SIL Open Font License)

#procrastination #nextmonday #animation
```

## Tags

For YouTube's tags field (under 500 characters; this list of 20 is 439, or 456 counted YouTube's way, with
quotes round each tag of more than one word). Tags are for search, so they
carry the phrases people type ("start on monday", "not lazy", "10 minute rule"), and the series' other titles.
The video, captions and description stay in British spelling.

```text
your entire life starts next monday, starts next monday, i will start next monday, start on monday, next monday, why monday never arrives, procrastination, why you procrastinate, how to stop procrastinating, perfectionism, fear of failure, you are not lazy, 10 minute rule, start before you are ready, pov animation, animated explainer, relatable animation, beyond the ordinary, your mum discovers whatsapp, what if you said no to everyone
```

## Upload settings

- **Title and thumbnail:** see `publish/titles.md`. Run the three thumbnails in Test & Compare under title 1.
- **Captions:** upload `publish/captions.srt` as English. The `.vtt` has the same text and timing, for players
  that want WebVTT. There are 78 captions, phrase by phrase:
  - at most two rows of at most 42 characters (the longest is 39), each held at least 1.2 s, and none faster
    than 15.3 characters a second;
  - the brain's lines ("Today is not a real Monday. The week has already started badly." and "Let's do next
    Monday.") and Monday you's "Finally." in quotation marks;
  - British spelling ("colour-coded", "pyjamas"), and numbers to ten in words ("wakes up at five", "ten pages",
    "ten minutes"); "14 domain names" and "40 videos" stay figures.

  `publish/captions.txt` is the plain transcript, one caption a line (" / " marks a line break), and the source
  the tool builds the captions from.
- **Audience:** not made for kids. "Made for kids" turns off comments, which this video asks for.
- **Category:** Comedy (Film & Animation also fits).
- **Language:** English, for the video and the captions.
- **Altered or synthetic content:** no, if the narration is a real person's recording. The picture is clearly
  animated, and the description says how it was made. Switch it on only if the voice is a synthetic copy of a
  real person.
- **Brands:** none. The video site, the shop, the domains (invented names) and the meditation app on screen are
  all made up, and the title, narration and tags name none, so the description needs no not-affiliated line.
- **Chapters:** YouTube reads them from the description.
  - The first is at 0:00, and each lasts at least 10 s. The shortest, "A quick pause", is exactly 10 s (1:17 to
    1:27); "Tell me" runs 3:19 to the end, with the end screen, 17 s.
  - Each starts on the second in which its first word's voice begins, so no word is cut when a viewer jumps to it.
    They match `design/SEQUENCES.md`.
- **End screen:** 3:28.8 to 3:36.8 is the clean end-screen ground: the narration ends at 3:28.8 (208.84 s), and
  the video runs 3:36.8. The last caption ends at 3:29.2. Link the series' latest video, *Your Mum Discovers
  WhatsApp*, or its first, "What If You Said No to Everyone for 7 Days?", and add a subscribe button.
- **Playlist:** add it to the series playlist after *Your Mum Discovers WhatsApp*.
- **Pinned comment:** `publish/pinned_comment.md`.
