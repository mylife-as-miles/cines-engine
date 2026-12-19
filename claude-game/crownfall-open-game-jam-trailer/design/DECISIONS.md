# Crownfall: Open Game Jam trailer: decisions

Settled with the author. Started 2026-12-19. Rows marked *(to confirm)* are this session's reading of the request, not
yet confirmed by the author.

| Decision | Choice |
| --- | --- |
| Brief | An epic, cinematic trailer for Crownfall, made for Open Game Jam. Asked for on 2026-12-19: "make a trailer for crownfall with cines engine, previous trailer and cinematic 3 ... so epic and cinematic for open game jam". |
| References | The previous trailer: v5 (86.3 s, Crownfall repo branch `trailer-v5`, `films/crownfall-meta-vr-2026/v5/`), with v1–v4 in its history. "Cinetic 3" is **Cinetic v3** (github.com/Leonxlnx/cinetic, MIT, commit `ba59853`): Cinetic Studio, a motion-design skill for coding agents (direction, lettering, compositing effects, scoring, pace and export review). The author linked it on 2026-12-19. |
| Method | cines-engine's way of working (brief, looks first, deterministic build, review, deliver) with Cinetic Studio's direction and tools for the cut, the lettering, the transitions, the score fit and the pace and export checks. |
| Studio | Claude Game: the picture is the game's own (the creator's GPU captures on branch `trailer-captures`, the game's films in `main game/public/video/`), with new in-engine captures where they add something the old trailers could not show. |
| Branch | `claude/ecstatic-volta-9z6dfh`, the branch this session may push to, instead of a branch named after the slug. |
| Music | The creator's soundtrack, as the earlier trailers used it, except track 3 ("La Fêlure Demeure", tagged "made with suno") until the author says which Suno plan made it: this trailer is published outside the game. |
| Spending | No new paid generation (voice, music, pictures, video) without the author's go on the full package. Voice reuses the paid stems already made for v5 and the films. |
| Private material | Game footage and the Elderbloom village stay out of git and are never sent to a generative service. Renders live in the ignored `out/`. |
| Ambition | "The best game teaser or trailer ever made" (author, 2026-12-19). Quality over speed: new recordings, looks chosen by the author before the long renders, independent reviews before delivery. |
| Focus | The chess game first. Then the new My Legacy (the Bacúch edition and the House Ealdholt village) and the Chronicles library (author, 2026-12-19). |
| Material | New recordings made from the current game. The delivered v5 MP4 (2:10.38) is lost; the creator's GPU captures on `trailer-captures` and the game's films remain available as supporting material. |
| Platforms | Desktop and mobile, all in the browser. Nothing about Meta Quest or VR: no Quest shots, words, end card or VR-like float labelled as VR (author, 2026-12-19). |
| Jam deadline | The OpenGame Game Jam #1 closes 2026-12-19 07:59 UTC and its rules exclude pre-existing games (`research/open-game-jam.md`). The author did not choose the fast tonight-only option, so this trailer is made for quality, for Crownfall's OpenGame page and other showcases. *(to confirm)* |
| Lettering | Crownfall's established gold serif title look (Cinzel, forged gold), timed and placed with Cinetic's rules (one place to read, a few words at a time). Confirmed by the author on 2026-12-19: "Gold serif is fine, go ahead". |
| Length, aspect | 16:9, 1920×1080 or more, at least 24 fps, under 100 MB for the OpenGame page (up to 2 min allowed; 60–90 s planned), titles and logos at most 25% of the running time, no more than 3 flashes a second. |
| Cadence | 1920×1080 at 24 fps. All existing captures and the game's films are 24 fps, and the 24 fps proof passes Cinetic's `--strict-cadence` check (a 60 fps conversion fails it). New virtual-clock captures are rendered at 24 fps to match (`research/cinetic-playbook.md`). This session's choice. |
| Loudness | −16 LUFS integrated, −1.5 dBTP, stereo: the cines-engine and OpenGame standard, not Cinetic's −15/−14. |
| Score | *Sanguis et Terra* as the bed (one of the creator's six, "composed by Osita Miles", authorized for Crownfall): its 63.30 s drop and 121.70 s re-entry carry the cut. *Le Roi Muet*'s 112.65 s slam (after a real silence) is the option for the title. Track 3 stays out. The Lyria songs (7–26) are AI-made with SynthID; OpenGame allows AI audio, but they are not planned (`research/footage-log.md`). This session's choice, to be heard by the author in the first cut. |
| Wyvern credit | Keep the creator's earlier rule: no on-screen credit; the CC BY 4.0 credit for "Zagmatorah - An Ancient Dragon" by Seth Santos goes in the video description and the submission text. |
| Violence | Cut each kill on or before the blow, never on the gore that follows (take 04 after 4.2 s, takes 02/02b after the kills). Keeps the trailer fit for showcases that ban graphic violence (Chroma Awards). This session's choice. |
