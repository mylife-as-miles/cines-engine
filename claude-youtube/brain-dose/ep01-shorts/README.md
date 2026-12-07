# Brain Dose: the first three Shorts

The locked scripts are in `script/`: the author's PDFs, and `pdftotext -layout` of each. Started 2026-12-06.

| Short | Title | Target | Cast | Team |
|---|---|---|---|---|
| 01, the specialness spiral (Ep01 companion) | Stop Saving the Good Stuff for Later | 48 s, 108 words | Sam, the guard | Look (director), World, Characters, Sound |
| 02, resource slack (Ep01 companion) | The Illusion of Future You | 54 s, 123 words | Sam, Future Sam | Look B (director), Short 02 props, Characters, Sound |
| 03, gaze aversion (standalone) | Why Eye Contact Makes Your Mind Go Blank | 48 s, 103 words | Sam, a conversation partner, an examiner, inner-office workers | Short 03 director, Short 03 cast, Short 03 sets, Sound |

All three are 9:16 at 1080×1920, 24 fps, with drawings on 2s.

## Who owns what

| Path | Owner |
|---|---|
| `short01/` (src, design, tools, out) | Look |
| `short02/` (src, design, tools, out) | Look B |
| `short03/` (src, design, tools, out) | Short 03 director |
| `kit/shorts_people.js`: new poses for Shorts 01 and 02, extending POPP through its public API, loaded after `pop_people.js` | Characters |
| `kit/shorts_world.js`: new props for Short 01, extending POPW the same way | World |
| `short02/kit/world.js`: Short 02's props | Short 02 props |
| `short03/kit/people.js`: Short 03's new cast, Sam's new poses and the giant eyes, extending POPP the same way | Short 03 cast |
| `short03/kit/world.js`: Short 03's four sets and their props | Short 03 sets |
| `audio/`, `tools/` and each `shortNN/audio/`: narration, effects, mix, checks | Sound |

`pop-test/kit/pop_people.js` and `pop_world.js` stay as Ep01 v2.1 uses them. A change there must be additive or opt-in,
with 0 px proofs on all five acts.

## Rules (from the PDFs and the Ep01 bible)

Short 03 is standalone: the Ep01 colour roles below bind Shorts 01 and 02. Short 03 uses its own page 2:
- slate or plum for the conversation;
- BDR source cards and cream research accents;
- 2.75 px ink lines at 1080p;
- no #F8CC00 at all;
- the arithmetic hold is 2.0 s at most;
- the inner office is a metaphor, never a brain diagram.

- **Narration:** clean narration only. Timing notes, directions and citations are never read aloud. Calm baritone, 150–155 WPM on explanatory beats. Quiet Essayist (US), as on Ep01.
- **Staging:** re-stage vertically using the bible's safe zones and approved rigs; never centre-crop. Text sits inside x 60–950, y 240–1500. The top 240 px and bottom 420 px are app chrome, and the right 130 px rail from y 1000 down holds the buttons (bible sheet 07).
- **Colour:** forest #23432F, ochre #D8A84E, paper #FAF6EC.
  - Full-chroma shoe yellow #F8CC00 appears only on the shoes. The crown jewels are muted ochre, brass and terracotta.
  - Lavender is for Future Sam only. Glow #86CFEA is for the phone notification only.
- **Acting:** stamping belongs only to the guard; direct-to-camera looks belong only to Future Sam. Tuesday is not a victory, with no victory pose. Future Sam is one month ahead, not older, and calm (no squash or smears).
- **Never:** an intro logo, a spoken call to action, motivational delivery, chapter cards, logos or brands, or a real app shown.
- **On-screen text** comes from the script only: the labels, card texts and source cards it names.
- **Captions** (the author's request, 2026-12-07): TikTok-style burned-in captions of the narration, 1–3 words at a time, with the spoken word highlighted.
  - They are timed from `shortNN/audio/vo/words.json` and placed per `shortNN/design/captions.json`.
  - They stay inside the text safe zone, and never cover a face, a card or a citation.
  - They never use #F8CC00, glow blue or lavender.
  - The uncaptioned cuts are kept as `shortNN_clean.mp4`, and `.srt`/`.vtt` files are made for upload.
  - Owner: Captions (`tools/captions.*`).
- **The claim:** the advice is research-inspired, not a proven clinical intervention.
- **Timing:** the PDF's timecodes are provisional. Cues are data, re-timed to the recorded narration once it exists.
- **Delivery:** H.264 yuv420p bt709 with AAC 48 kHz; −14 LUFS integrated, ≤ −2.0 dBTP on the AAC.

## Delivered (2026-12-07)

Timed to the recorded narration (Quiet Essayist US, 96 of 102 approved requests). Each Short hard-cuts about 1.1–1.2 s after its last word, so it loops tight.
The renders stay local in `shortNN/out/` (gitignored); the mixes and stems are committed as FLAC in `shortNN/audio/`. `audio/README.md` has the rebuild steps.

| Short | File | Length | Loudness | True peak (AAC) | Music |
|---|---|---|---|---|---|
| 01 | `short01/out/short01.mp4` | 46.250 s, 1110 frames | −14.0 LUFS | −2.23 dBTP | Ep01 E2, then E1's downbeat as the button |
| 02 | `short02/out/short02.mp4` | 55.000 s, 1320 frames | −14.0 LUFS | −2.25 dBTP | Ep01 R4 cloud A and C, then birdsong |
| 03 | `short03/out/short03.mp4` | 46.833 s, 1124 frames | −14.0 LUFS | −2.22 dBTP | Ep01's R2, the author's pick. The code score (`tools/score_short03.py`) is kept as an alternate, `short03_alt_score.mp4` |

For each Short, the video stream is byte-identical to its checked silent picture, and Whisper hears the narration word for word with 0-frame sync.

### Round 2 (2026-12-07): outside-review fixes and captions

**Review notes.** Each director checked every note against full-size frames and fixed the real ones. Lengths, word-locked beats and cue ids stayed the same.
- **01:**
  - The lacing hips now stay on the bench.
  - A half-rise on standing.
  - The source card is two lines at y 316, with 36 px type.
  - A heel-click hook from frame 0, with sound.
- **02:**
  - A hand-size phone, which rings on each buzz.
  - The book held at the chest.
  - A teetering stack on a small cloud.
  - The merge no longer clips through Sam.
  - A push-in on the fall.
- **03:**
  - The sleeve sits on the shoulder.
  - The wall eye is now the partner's pair, with brows.
  - The knees are 76 px apart.
  - The bubble-drop in-betweens.
  - The 4.5 s and 2.25 s still stretches are broken up.
  - The source cards are at y 292, 1.15× bigger.

**Files.** `shortNN.mp4` is now the **captioned** delivery, burned from the lossless `shortNN_part.mkv`. Its AAC is stream-copied from `shortNN_clean.mp4`, which is the uncaptioned delivery and Sound's home.
- Every captioned file's audio is byte-identical to its clean file's: −14.0 LUFS, −2.2 dBTP.
- The subtitles for upload are `shortNN.srt` and `.vtt`.
- **Short 03's music:** the author chose Ep01's R2 over the code score. So `short03.mp4` and `short03_clean.mp4` carry R2 (AAC md5 29a3d784…), and the code-score versions are kept as `short03_alt_score.mp4` and `short03_alt_score_clean.mp4`.
- The caption tool is `tools/captions.py`, and placement is set in `shortNN/design/captions.json`.

## Release (proposed in the PDF, not promised)

1. Episode 01 first.
2. Short 01 about 24 h later.
3. Short 02 48–72 h after Short 01.

Each Short links the episode as its Related Video.
