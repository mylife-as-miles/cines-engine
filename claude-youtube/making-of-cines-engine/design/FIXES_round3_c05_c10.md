# Fixes, round 3: C05–C10 (The Weight of Heaven), fixer c05_c10

Review: design/REVIEW_round2_r2_c05_c10.md, plus the coordinator's items from the whole-film review (commit f0356321).
Files changed: film/seq/C05_woh_story.js … C10_edit.js and film/mk_b.js (new `MKB.withheld`; no existing MKB signature changed).
tools/media/b.sh is unchanged. Scratch files are in out/fix3/c05_c10/ (originals: *.orig.js).

Checked:
- Every changed beat rendered at full size, and the key ones at 480 px wide (montages in out/fix3/c05_c10/c06 … c10).
- Strips `node tools/strip.js C05..C10 1 out/fix3/c05_c10/strip_<ID>.jpg`, rendered last, after every edit. They show no FILM warnings and no placeholders.
- `node --check` passes on every edited file.

## Findings

| Finding | Verdict | What changed |
|---|---|---|
| C05-1 high: the hero cuts the film | Confirmed, fixed | Timeline shot: the author's chair (MK.chair, bottom left). On "cut", MK.cursorTap rises from the chair back, takes the bar's end and drags it to 6:40 by "forty". The hero stands clear at x 1760 and only watches (think, then surprised, then proud; no finger anchor). "14:05" stays up, struck through on "cut" and dimmed once "6:40" lands, so the bar is never unlabelled. |
| C05-2 medium: REFUSED floats | Confirmed, fixed | The rounds shot lands a "NO" stamp on the chair (MK.chair o.stamp, on "wrong"). The word REFUSED is gone. |
| C05-3 low: the note floats | Confirmed, fixed | The note drops onto the chair's seat on "note" (MK.chair o.note). |
| C05-4 low: small terminal lines | Confirmed, fixed | Beats and shots terminals at px 46; "42 beats" and "26 generations" are lit. |
| C05-5 low: "brings it down" not shown | Confirmed, fixed | On "brings it down" the underside still of Orison replaces the collar still and sinks under a falling orange arrow. |
| C06-1 medium: the toy beat | Confirmed, fixed | The table is replaced by a tabletop diorama: the still scaled into a cardboard box with tilt-shift blur bands, raised saturation and a key light; the author's chair with a light pool and a note. On "toy" the hero slides in and shrugs. |
| C06-2 medium: Q14 reason can't be read | Confirmed, fixed | Shots 3–5 are ringed from "person", 0.3 s apart. On "reason", shot 2 gets a gold outline, a card at 52 px reads "A person in every frame but shot 2.", and a dashed leader ends inside shot 2. Shot 1 has no ring. |
| C06-3 low: the hero points at the chair | Confirmed, fixed | Open shot: think, then hands_clasped, looking up at the heading. The same fix is in the C07 studio shot (hands_clasped on "attach") and C10's last studio shot (hands_clasped, looking up at the shelf). |
| C06-4 low: the critics stand still | Confirmed, fixed (and the coordinator's item 1) | The three critics are MK.reviewer windows (LIGHT, FRAME, CUT; s 1.6) holding their work. The 240 frames are an MKB.withheld padlock card. On "said" the HALL/YARD chips turn red one by one, and a thumbs-down drops on each window with a shake. |
| C06-5 low: the hero plays an actor | Confirmed, fixed | The rules shot uses a stranger figure, not the hero. |
| C07-1 high: APPROVED with no chair | Confirmed, fixed | The YES stamp lands on MK.chair (green) on "approved", and the casting frame turns green. The sheet rises from the chair back. The stamp reads YES, not APPROVED: MK.chair's stamp box (240 px, 70 px type) can't hold APPROVED. |
| C07-2 medium: the hero holds the casting list | Confirmed, fixed | The hero no longer holds it. The casting still arrives on "cast", with the chip CASTING STILL. |
| C07-3 medium: empty lower halves | Confirmed, fixed | One-candidate shot: the chair takes the note on "rule". bell_a grows to the middle, and "the first batch: 2 each, $3.60" at 52 px fills the lower half on "pairs". Flat shot: the reference and the take are staggered with a curved arrow on "gave", filling the frame. |
| C07-4 low: the relit BEFORE doesn't match | Confirmed, fixed | The full image is shown at its true ratio, BEFORE fades out, and the $0 tag lands on "free". |
| C07-5 low: a chip overlaps the crop | Confirmed, fixed | The crop sits where its frame closed, and the chip moved to (1330, 420), clear of the crop and the copy card. |
| C08-1 medium: VOICE DNA is grey bars | Confirmed, fixed | The real paragraph from the prompt files (Serath, the full text to "never a whisper"), 42 px on a 1000 px card with her face and name. The alto line is lit in teal and wrapped at the lit weight, so it fits. The card flies into each of the five prompt cards. |
| C08-2 low: margin breaches | Confirmed, fixed | The pushes on the template shots are removed (they took the template to x ≈ 40). The FINAL STATE hero moved to x 1690, clear of the panel. |
| C08-3 low: an empty lower half | Confirmed, fixed | Look shot: the box, the equals sign and the photo on "section"; the picture row on "picture" (y 750) and the feeling row (y 850). |
| C08-4 low: the panel nearly prints the narration | Confirmed, fixed | The panel quotes the rule the author set (34 px header strip, "RULES THE AUTHOR SET"). The five things it names (PEOPLE, PLACES, OBJECTS, LIGHT, SOUND) are 58 px chips from "names", at y 440, clear of the hero. |
| C09-1 medium: the package opens on a bare band | Confirmed, fixed | Pack shot: the studio dims and the envelope opens. The references and the document fly out of its mouth, and the envelope shrinks away on "storyboard". The hero reacts (hands_clasped, then hand_mouth). |
| C09-2 low: grey bars on the review card | Confirmed, fixed | The verdict card has real text: "Verdict:" plus "Send after changes." at 64 px. Three findings at 42 px: full-face picture → from the collar down; a clashing reference → the plain from the air; metres for the camera → fractions of the frame. A right-aligned "10 FINDINGS" chip. The reviewer is an MK.reviewer window (coordinator item 1). |
| C09-3 low: "Exhausted balance" is small | Confirmed, fixed | The fal terminal is px 48, with "Exhausted balance." lit in red. |
| C09-4 low: sparse frames | Confirmed, fixed | One-take shot: a bigger frame, and the author's ruling comes from the chair (a cursor from it strikes the take on "out"; the take greys). Moved shot: the plug scales up, a cursor from the chair drags its head home, the meter grows (px 120), and the MAGI-2 chip is 72 px. |
| C09-5 low: the approval tick isn't on the chair | Confirmed, fixed | The tick pops on MK.chair's back (o.tick) on "approved". The asked/got bars show the "× 2". The IMAGES ONLY chip is gone. |
| C10-1 high: the three looks can't be told apart | Confirmed, fixed | The same crop of the seal frame (its paper and seal: the board row with the most contrast) is shown three times side by side: Orison White, Bell Iron, Illuminated Vellum. One panel lands on "grade", one on "three" and one on "looks", each with its name at 56 px. |
| C10-2 medium: verdict quote and tally | Confirmed, fixed | Two clearly different rows. ASKED FOR is a cream, orange-edged card holding the real Stable Audio prompt at 48 px (it lands with the orange outline on the bell_landing_big tile). HEARD AS is the ear-model terminal (px 48) on "ear": "heard as:", then lit "a colossal weight landing", then "98 % · pass" (check.json `delivered`, p 0.977). The ticks start on "checked" and the "22 PASS · 3 FAIL" chip (60 px) is up by 544.2. The shot now runs to "song" (546.16): the chip holds about 2 s and the fully typed verdict about 1.4 s. The sleeves shot starts on "song", with STRING THEME on "string". |
| C10-3 medium: grade chips print the narration | Confirmed, fixed | BUILT IN CODE and NO OTHER FILM'S FRAMES (and the cross) are gone. On "code", each panel gets its look's flag from tools/grade_bell.py (`--look orison / belliron / vellum`, mono, 48 px). The voice carries "no other film's frames". |
| C10-4 medium: the closing can is tiny | Confirmed, fixed | The can lands on the shelf at s 0.42 (was 0.2). On "thirty-two" a "CUT 32 · 5:15" chip at 56 px appears under it. The author's note lands on the chair on "later". The hero no longer points: hands_clasped, looking up at the shelf. The handbook is back on this shelf, the shelf width is fixed so it doesn't jump when the can lands, and the push is anchored near the top so the book stays inside the margin. |
| C10-5 low: margin and overlap in the ear-model shot | Confirmed, fixed | The grid starts at x 120 (98 at the end of the push, now 1.02). "25" fades out fully on "checked" before the tally chip arrives. |
| S-1 low: the chair back floats | Not handled | Per the task: the shared MK.chair is being fixed separately. |

## Other changes made along the way

- **Narration-printing chips removed:**
  - AT MOST 8 · IN ORDER (C07)
  - ONE CANDIDATE (C07)
  - CASTING · AN ORIGINAL PERSON (C07)
  - IMAGES ONLY (C09)
  - BUILT IN CODE and NO OTHER FILM'S FRAMES (C10)
  - C10's STABLE AUDIO · LOCAL · FREE is now STABLE AUDIO · $0 (the name plus the cost).
- **More author decisions on the chair, beyond the findings:**
  - C10: the ask for local effects is a note on the chair, on "asked".
  - C10: the pause of the cut so far is a cursor that rises from the chair, which sits in a warm pool of light. To make room, the monitor rect is now [160, 80, 1500, 653].
- **Terminals:** C05 beats and shots, C06's end terminal, C07's study terminal and C10's cut script each have their line that matters lit. In C10 that line, "v32 = v31 + Q14", is also enlarged as a 56 px chip on "rebuilt".
- **Pictures moved onto their word:**
  - C10: the $0 tag on "free", PAINTED OUT on "painted", the drifting cloud on "made to drift" (the clip's `from` is set to match), and the effects on "effects".
  - C06: the heading slides in on "four words".
  - C08: the template on "template".
  - C07: the casting still on "cast".

## The coordinator's items

- **Reviewers are MK.reviewer windows.** C06's three critics (LIGHT, FRAME, CUT) and C09's reviewer, each with role chips. No c.fig with MK.REVIEWERS remains in C05–C10.
- **The orange wipe goes only into chapter cards.** Each chapter's opening shot (C05–C10) keeps its wipe into the card. Every other wipe is now a cut: C06 camera, reels, critics and copy; C07 spotlight, study and copy; C08 sent and copy; C09 one-take and copy; C10 grade, sleeves and copy. In-board moves stay slides.
- **Chapter cards at the default size.** Every card in C05–C10 is the default (x 960, y 200, scale 0.62). Where a layout collided, the layout moved:
  - C06 and C09 shelves to x 64.
  - C07 Q01 board to y0 250.
  - C10 cut-script terminal to y 300.
- **"Not shown" uses a padlock card.** C06's 240 frames use the new `MKB.withheld(g, x, y, w, h, {label, lockS, shut, a, px})`: a frosted card with a padlock and its label at 48 px. It matches C07's padlock card. No grey hatching remains in C05–C10.
- **The laptop is 600×375 in studio wides.** The C06, C07, C08 and C09 studio laptops use the default size (C08's cx is 520).

## Left for a later round

- **C09's two studio shots have no handbook on the shelf.** With the default card at (960, 200), the shelf's thumbnails plus the book reach x ≈ 550 and the card starts at x ≈ 438. A lower shelf collides with the package on the desk. The shelf is at x 64 with w 360, and the book is left out. A later round could rearrange that studio (for example, the package off-centre) and put the book back.
- **The C10 grade looks are real and close in tone.** Side by side the differences show: Orison is the whitest, Bell Iron greyer and cooler, Vellum warmer. On a phone they are still subtle. A stronger read would need a picture with more colour, or a sampled paper-tone swatch under each panel.
- **C10's toy-shot clip rect changed**, and the cloud clip now has `from`. Re-run `node tools/inserts.js` before the next full render so out/inserts.json matches. I did not run it because it is a shared file.

## Needed in shared files (not edited)

- **`MKB.withheld` is ready to promote** to film/mk.js as `MK.withheld`. Its signature is `(g, x, y, w, h, {label, lockS, shut, a, px})`.
- **MK.chair o.stamp:** the stamp box is fixed at 240 px with 70 px type, so a long word (APPROVED) overflows. It needs an auto-width box or `maxW`.
- **MK.chair o.note:** only grey bars. An option for a short readable line (for example "later", or "Remove what is not good.") would let a note carry its words without a separate caption.
- **MK.STUDIO's shelf and book:** with the default book (s 0.4), the book's top sits at about y 67. Any push on a studio wide takes it into the 60 px margin unless the push is anchored near the top, as C10 now does.
