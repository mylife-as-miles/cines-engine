# Pop Test: decisions

Settled with the author. Started 2026-12-05.

| Decision | Choice |
| --- | --- |
| Channel | A third test channel, separate from Beyond the Ordinary, the Zine Test and the Stitch Test. |
| Look | The author's reference: Lobster Studio's *Shameless and more* (kisto.app; the cast image and frames of its preview in `design/refs/`). We take the style only. Big flat fields of saturated colour (butter yellow, bubblegum pink, violet). Rubbery, stretched characters: long limbs, big hands and feet, small heads, bold everyday outfits. Thin black line on only some parts, and some body parts drawn as outline only. Single-weight line-drawn backgrounds on flat colour. A retro hand-lettered script title with stacked, striped drop shadows. Bouncy frame-by-frame motion with squash and smear frames. Nothing of the reference's characters, scenes, title, story or lettering is used. |
| Build | All in code (Canvas 2D): a character rig with frame-by-frame poses, a line-drawn world, lettering, style frames and a 10 s animated test, made by a team of agents. |
| First step | A style test: three style frames and a 10 s animated test with sound, plus concepts for a first video, for the author to judge. |
| Narrator voice | **Quiet Essayist (US)**, a voice designed with Gemini voice design in `gemini-3.8-flash-tts`, id `voice_6hu17124neiz`, stored in the Gemini project until about 2027-12. The author picked it over the GB version on 2026-12-06. It was designed from the author's brief: a calm, articulate man in his late 20s to early 30s; a warm, slightly dry baritone (median pitch about 90 Hz) with subtle texture; an observant essayist over coffee; unhurried (about 2.1 words a second); crisp but not broadcast-polished; zero hype; downward endings. The description, ids and tool are in `audio/voice/voices.json` and `tools/design_voice.py`, and the audition reels are in `audio/voice/`. |
| Channel | The look is being weighed for **Brain Dose**, the author's visual-psychology channel. The author shared outside reviews (Gemini, ChatGPT) on 2026-12-06. Both back the look. Gemini raised three watch-outs: the calm narrator against the candy palette, the drift toward corporate Memphis, and planning 16:9 and 9:16 from the start. |
