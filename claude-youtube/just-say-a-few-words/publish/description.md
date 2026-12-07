# YouTube description

Paste the text inside the box into YouTube's description field. The chapter lines are rewritten from the
narration's word times by `python3 tools/make_captions.py` (after any change to the narration). Edit their titles
in that tool.

Before posting:

- **Narration credit:** confirm it. The credit says "the author's recording", as the channel's credits do until
  the author names the voice (`beyond-the-ordinary.md`, "Credits"). If someone else voiced it, name them on the
  "Narration" line and in the how-it-was-made line. If it is a synthetic voice, say so there and see "Altered or
  synthetic content" below. Then delete the bracket.
- **Music:** the episode's own music, composed in code as on *Starts Next Monday* (`design/DECISIONS.md`,
  "Music"), so there is no Lyria and no SynthID line. The score is written as data and played by TWELVE's sampler
  (grand piano, upright piano, cello) and by fluidsynth on the Fluid R3 GM soundfont (the band: kalimba, marimba,
  guitar, bass, brass, woodwinds, organ, percussion), as `tools/score_compose.py` lists them today. The Salamander
  piano is CC BY 3.0, which asks for credit where the video is published, so the description names every library,
  worded as in *The D-Word*'s README. Once the Sound agent has written `audio/CREDITS.md`, keep only the
  instruments the final score really uses (and add the double bass, "tonejs-instruments by Nicholaus P. Brosowsky
  (CC BY 3.0), recorded by Versilian Studios", if it joins).
- **Sound effects:** check the line against `audio/CREDITS.md` too. It follows the series library's own credits
  (`audio/CREDITS_whatsapp.md`), which this episode's effects start from.

```text
You are at a wedding, eating rice, minding your own business. Then the MC says your name: "Please come and say a few words." You have three minutes, and the clock starts now.
The panic, the three mistakes everyone makes, and a rescue plan you can use at any event for the rest of your life: three steps, under 90 seconds.

0:00 The MC says your name
0:23 The walk to the mic
0:54 Mistakes one and two
1:18 A quick pause
1:28 Mistake three: the life story
1:57 The rescue plan
2:30 How it sounds
2:59 Back to the wedding
3:17 Tell me

What is the worst just-say-a-few-words moment you have ever had? Drop it in the comments. I am collecting them.

How this was made: animated in code, frame by frame, to the author's narration, with music composed in code for this video.

Written by Osita Miles
Narration: the author's recording [credit to confirm]
Animated and mixed with Claude
Music: composed in code for this video, played by TWELVE's sampler and fluidsynth. Grand piano: Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0). Upright piano and cello: VSCO 2 Community Edition by Versilian Studios (CC0). Every other instrument (kalimba, marimba, guitar, bass, brass, woodwinds, organ, percussion): the Fluid R3 GM soundfont by Frank Wen (MIT).
Sound effects: made in code with earshot from public-domain recordings and CC0 instrument notes; Stable Audio 3.0 Small (Stability AI Community License); CC0 recordings from Freesound and BigSoundBank.
Font: Nunito (SIL Open Font License)

#wedding #publicspeaking #animation
```

## Tags

For YouTube's tags field (under 500 characters: this list of 21 is 437, or 459 counted YouTube's way, with quotes
round each tag of more than one word). Tags are for search, so they carry the phrases people type the night before
an event ("asked to say a few words", "impromptu speech", "what to say in a speech"), and the series' other titles.
Add "your entire life starts next monday" once *Starts Next Monday* is out, in place of "short speech" (it fits
under 500 that way).

```text
pov someone says just say a few words, just say a few words, say a few words, asked to say a few words, impromptu speech, surprise speech, wedding speech, speech at a wedding, how to give a speech, short speech, public speaking tips, fear of public speaking, stage fright, what to say in a speech, wedding mc, pov animation, animated explainer, relatable animation, beyond the ordinary, i told one person, what if you said no to everyone
```

## Upload settings

- **Title and thumbnail:** see `publish/titles.md`. Run the three thumbnails in Test & Compare under title 1.
- **Captions:** upload `publish/captions.srt` as English. The `.vtt` has the same text and timing, for players
  that want WebVTT. See `publish/README.md` for what they hold and how they were checked:
  - character lines in quotation marks: the MC's "Please come and say a few words.", the brain's "Don't worry, I
    have an opening.", and your own "Good evening.", "The previous speaker said everything I wanted to say.", "Let
    me take you back to the year 2009." and the demo speech, from "Good evening. Last week my phone fell into
    water" to "enjoy the rice.";
  - US spelling ("kilometers"), and numbers to ten in words ("Mistake one", "Ten seconds", "not ten points").

  `publish/captions.txt` is the plain transcript, one caption a line (" / " marks a line break), and the source
  the tool builds the captions from.
- **Audience:** not made for kids. "Made for kids" turns off comments, which this video asks for.
- **Category:** Comedy (Film & Animation also fits).
- **Language:** English, for the video and the captions.
- **Altered or synthetic content:** no, if the narration is a real person's recording. The picture is clearly
  animated, and the description says how it was made. Switch it on only if the voice is a synthetic copy of a
  real person.
- **Brands:** none. The phone, the mic, the venue and every card on screen are made up, and the title, narration
  and tags name none, so the description needs no not-affiliated line.
- **Chapters:** YouTube reads them from the description.
  - The first is at 0:00, and each lasts at least 10 s. Mistakes one and two share a chapter, because mistake two
    alone is under 10 s. The shortest, "A quick pause", is exactly 10 s (1:18 to 1:28); "Tell me" runs 3:17 to the
    end, with the end screen, 18 s.
  - Each starts on the second in which its first word's voice begins, so no word is cut when a viewer jumps to it.
    They match `design/SEQUENCES.md`.
- **End screen:** 3:27 to 3:35 is the clean end-screen ground: the narration ends at 3:27 (206.98 s), and the
  video runs 3:35 (214.98 s). The last caption ends at 3:27.4. Link the series' latest video (*Starts Next Monday*
  once it is out, else the latest episode published), and add a subscribe button.
- **Playlist:** add it to the series playlist after the latest episode.
- **Pinned comment:** `publish/pinned_comment.md`.
