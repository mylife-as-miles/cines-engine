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
- **The claim:** the advice is research-inspired, not a proven clinical intervention.
- **Timing:** the PDF's timecodes are provisional. Cues are data, re-timed to the recorded narration once it exists.
- **Delivery:** H.264 yuv420p bt709 with AAC 48 kHz; −14 LUFS integrated, ≤ −2.0 dBTP on the AAC.

## Release (proposed in the PDF, not promised)

1. Episode 01 first.
2. Short 01 about 24 h later.
3. Short 02 48–72 h after Short 01.

Each Short links the episode as its Related Video.
