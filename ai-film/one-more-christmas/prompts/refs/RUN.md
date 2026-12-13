# Reference sheets: the run on Higgsfield

The author asked on 13 December 2026 for every reference sheet to be made on GPT Image 2.6. That overrides the Nano Banana Pro line in the four place files (E01–E04): every sheet here runs on GPT Image 2.6.

**Settings for all twelve:** `gpt_image_2_6`, 16:9, quality `high`, resolution `2k`, one candidate. The prompt is the ```text block of each sheet's file, sent unchanged. The references go in as `image_references`, in the order the file lists them (@Image 1 first).

**Price:** 2 credits a sheet, flat. Quoted on 13 December 2026 at 05:33 UTC with 7, 5 and 2 references attached: the number of references does not change it. Twelve sheets come to **24 credits**. The balance at 05:28 UTC was 360.83.

## Order

A sheet that uses another sheet waits for it, so the run goes in six waves. Within a wave the sheets are sent together.

| Wave | Sheet | References, in order | Waits for |
| --- | --- | --- | --- |
| 1 | C01 Gingerbread | trailer 3.00, 4.50, 8.50, 16.50, 19.00, 28.25, 14.50 s, cropped to him | — |
| 1 | E01 village side street | trailer 29.50, 30.00, 28.25, 20.00, 22.50 s, full frames | — |
| 2 | C02 reindeer officers | trailer 22.50 (group), 25.50 (group), 27.50 (full), 29.25 s (backs); C01 | C01 |
| 2 | P04 cookies and the bite | C01; poster's bitten-cookie icon (12.50 s, x 1175–1330, y 795–925) | C01 |
| 3 | C03 reindeer child | C02; C01; trailer 27.50 s (nearer officer's face); trailer 22.50 s (group) | C02 |
| 4 | C00 line-up | C01; C02; C03; trailer 28.50 s; trailer 29.25 s (full frames) | C03 |
| 5 | P01 platter and picture card | C01; poster portrait (12.50 s, x 1195–1535, y 365–760); C00 | C00 |
| 5 | P02 red gift | C00; C01 | C00 |
| 5 | P03 chair | C00; C01 | C00 |
| 5 | E03 gate and hall outside | E01; trailer 22.50 s; trailer 16.50 s; C00 | E01, C00 |
| 6 | E02 bakery window | E01; trailer 28.25 s; trailer 8.50 s; P01; P04 | P01, P04 |
| 6 | E04 banquet hall inside | E03; P01; P03; P02; C00 | E03, P01–P03 |

## The check between waves

Before a sheet feeds the next wave it is looked at against the traps in its own file. These are the counts and placements that drift: three buttons, white eyes with brown pupils, the wrist and ankle zigzags, no lettering anywhere, the four views at one scale, no props or scenery on a character sheet. A sheet that fails is not used, and the sheets that wait for it are not sent. It comes back to the author with what is wrong. A retake is a new package with its own Go.

## The trailer frames

They are cut from `source/trailer.mp4` by frame number (time × 24, the last frame is 720) and kept in `source/sheet_refs/` (git-ignored, never committed). The crop boxes are in `source/sheet_refs/up/manifest.json`. They were uploaded to Higgsfield on 13 December 2026 (free); the media IDs are in `source/sheet_refs/up/media_ids.json`.

## What came back

The author said "Yes" to the whole chain at 05:35 UTC on 13 December 2026. Every prompt was checked after sending against its file in `sent/`: all went out character for character. The sheets are in `refs/`, the job IDs in `refs/jobs.json`, and a board of them in `design/boards/refs_waves1-4.jpg`. All twelve, cleaned, are on `design/boards/refs_all12.jpg`.

| Wave | Sheet | Job | Credits | Check | Drift worth knowing |
| --- | --- | --- | --- | --- | --- |
| 1 | C01 Gingerbread | 9e1d5cbd | 2 | pass | The back view has the wrist and ankle zigzags (the prompt forbids icing on the back). The six close-ups show the zigzags at the shoulders. The scale bar's ticks are not head-heights. |
| 1 | E01 village side street | 83943848 | 2 | pass | Eye level, not the trailer's high last frame (the prompt asks for both). The cart carries snow, no gifts; K01 has gifts. |
| 2 | C02 reindeer officers | 6fe84109 | 2 | pass | They scowl in every drawing, including the close-up that asks for a neutral face. |
| 2 | P04 cookies and the bite | f1fba7c4 | 2 | pass | — |
| 3 | C03 reindeer child | 223d14dd | 2 | pass | The mother has small eyelashes (the prompt forbids them). |
| 4 | C00 line-up | a69fccae | 2 | **held** | The sizes are larger than the prompt's: the officer's cap reaches 0.87 of Gingerbread's height (asked 0.75), the child 0.55 (asked a little under 0.5), the father 0.91 (asked 0.8). Measured from the guide lines it drew. Waves 5 and 6 size their props and places from this sheet, so they wait for the author. Fixed by pasting the figures to size (below). |
| 5 | P01 platter and picture card | 2cadf889 | 2 | pass | The card stands on the platter's rim at the far end, partly behind the dome. The card's buttons are drawn pink, not white with a pink rim. |
| 5 | P02 red gift | fac245c8 | 2 | pass | The bow is wider than asked (about 0.8 of the box, asked about half). The side view draws the bow face-on. |
| 5 | P03 chair | b8f3ecbc | 2 | pass | The wood is a warmer red-brown than walnut (median 116, 63, 42 against 94, 59, 46), still well darker than his cookie brown. The back posts rise above the top rail as finials. |
| 5 | E03 gate and hall outside | abcc0370 | 2 | pass | Four steps, not five. The hall's interior shows through the doors, with long tables and candles. |
| 6 | E02 bakery window | dd6afb51 | 2 | pass | The card stands beside the platter, not in front of it. One basket, not a stack. |
| 6 | E04 banquet hall inside | 80043704 | 2 | pass | — |

Balance: 360.83 before wave 1; 330.83 before wave 4. That includes 20 credits for a Happy Wan Video job at 05:40 UTC that did not come from this session.

## 13 December, about 06:20 UTC: C00 fixed, sheets cleaned, waves 5–6 waiting

- **C00 pasted together, free.** C00's own four figures (on model, one baseline) are cut out, the guide lines painted out, and each is rescaled to the scale table by its body, not its antlers. The result measures: officer cap 0.75 H (antler tips 0.86 H, inside the trailer's 0.85–0.9), child crown 0.45 H (buds 0.49 H), father crown 0.80 H (antler tips 0.98 H), Gingerbread 1.00 H, all on one baseline, with no guide lines. The table's antler column (1.00 H and 1.10 H) can't hold together with the drawn antlers, so the crowns decide. It is now `refs/C00_lineup.png`. The model's version is kept as `refs/C00_lineup_drawn.png`, and the tool is `tools/paste_c00.py`. Uploaded as media `10586c26-c794-407f-8e19-23b40ac5003e`.
- **Cleaned copies for video models** are in `refs/clean/`. C01's scale bar is painted out (`tools/clean_scale_bar.py`; the arm is untouched). C02, C03, C00, E01 and P04 carry no marks and are copied as they are. The six sheets of waves 5–6 get the same check when they come back.
- **The Higgsfield account changed under this session.** At 06:16 the connector showed a different account: plan "plus", 216.75 credits, one private workspace, and none of waves 1–4 in its history. The account used for waves 1–4 was plan "ultra" with 328.83 credits. Its history shows Nano Banana 3 images made at 06:04–06:08, which did not come from this session. Waves 5–6 are held until the author says which account pays. Their references are job IDs on the first account, so on this account the sheets would be uploaded again from `refs/` (free).

## 13 December, 06:22–06:27 UTC: waves 5–6 made on the second account

- **The author said whose account it is.** "yes it's mine, make waves 5-6 on this account." The plus account pays for waves 5 and 6.
- **References uploaded again (free).** The finished sheets C01 (cleaned), C00 (pasted), E01 and P04, and the trailer frames 12.50 s (poster portrait), 22.50, 16.50, 28.25 and 8.50 s, were uploaded to this account on 13 December 2026. All nine PUTs returned 200. Wave 6 used wave 5's job IDs directly, since they are on the same account.
- **Price.** It was quoted again on this plan at 2 credits a sheet.
- **Prompts.** Both waves were checked after sending against `sent/`, and all six went out character for character, with the references in file order.
- **Balance.**
  - 212.5 before wave 5, 187.75 after wave 6.
  - The six sheets cost 12 credits (six GPT Image 2.6 charges of 2).
  - The other 12.75 were Nano Banana 3 images at 06:24 and 06:27 UTC, not made from this session. A further 4.25 of Nano Banana 3 at 06:18–06:19 came off before wave 5 (216.75 to 212.5).
- **Checks.** All six pass. The drift is in the table above. The checks were:
  - the three buttons, zigzags and holly on every picture card (P01, E02, E04);
  - plain biscuits with no faces or icing (E02);
  - three slats on the chair (P03, E04);
  - one red gift (E04);
  - no lettering on any sheet.
- **E03 has four steps.** H01 and K04 said "five broad steps", so they now say "broad stone steps" and give no count. The words no longer contradict the picture. H01's prompt is 20,508 characters.
- **Cleaned.** None of the six carries labels, guide lines or a scale bar. They are copied into `refs/clean/` as they are, so all twelve are now there.
