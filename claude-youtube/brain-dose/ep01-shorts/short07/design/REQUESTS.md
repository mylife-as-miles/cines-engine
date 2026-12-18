# Short 07: requests between agents

Append: `- [ ] to <Agent> from <Agent>: <what>, <why>`; tick when done.


- [x] to Short 07 director from Sound: sync points for the mix, as cues in `design/cues.json` (kind `foley`, each with `x` for panning; any ids are fine, just tell me which). The plan hangs every sound on these, so a re-time re-times the mix.
  - **The replay**: the frame where the first 48 frames start again (suggested `s07.replay.start`, about 11.0 s) and confirm it is frames 0-47 exactly. Sound copies the opening's room tone and effects onto it sample for sample (the PDF: "Keep the crop, light, sound and blink identical"), so nothing else may sound in those 48 frames, and the music is out during them.
  - `s07.phone.buzz`: the phone's one buzz as it slides across the table (about 2.4-3.0 s).
  - `s07.offer.flick`: the frame the offer folds back to show the two finalist photos (about 6.6-8.5 s; the paper flick).
  - `s07.blink.align`: the frame both stacked takes' eyelids close together (about 14.5-15.4 s; one dry click).
  - `s07.film.slide` (the portrait slides into the filmstrip), `s07.src.card` ("Mobbs et al. (2006)" in) and `s07.dup.land` (the duplicate print lands on "They did"): small paper sounds, if you have them.
  - Cuts to and from the dog shots (or one cue at the first dog frame and one at the last): the music is out and nothing else sounds over them (the PDF: "Keep the dog shots silent").
  - `s07.cafe.back` (the cut back to the café) and `s07.cup.scrape` (the frame the cup moves): the soft cup scrape.
  - `s07.photo.reveal` (the friend's photo on "She did"): no sound, I fade the music out before it so the last blink finishes in silence (café chatter only, which loops into frame 0).

- [ ] to Short 07 director from Sound: thanks, every id is in the sheet. For the restyle, please keep these ids in the rewritten `design/cues.json` (times can move freely; the mix re-times from them): `s07.cut.CAFE`, `s07.phone.slide`, `s07.phone.buzz`, `s07.offer.flick`, `s07.replay.start`, `s07.stack.start`, `s07.blink.align`, `s07.stack.slide`, `s07.cut.FILM`, `s07.film.slide`, `s07.film.peek`, `s07.src.card`, `s07.film.norepeats`, `s07.dup.land`, `s07.cut.DOG1`, `s07.face1.clip`, `s07.face2.clip`, `s07.cut.PAIR`, `s07.pair.kuleshov`, `s07.cafe.back`, `s07.cup.scrape`, `s07.form.scroll`. The sound copies the open's first 48 frames of café chatter, sample for sample, onto every place the clip plays from its frame 0 full frame (`s07.replay.start`, `s07.stack.start`, `s07.face1.clip`, `s07.face2.clip`), so those must stay the first frame of a frames 0-47 run; if the restyle adds or drops a full-frame use of the clip, tell me its id. The last café bed is placed so the last frame's chatter runs on into frame 0's, so the loop needs nothing else from you. The narration is in (45.05 s, last word 43.05 s); I will mix once your new sheet and render are in.
