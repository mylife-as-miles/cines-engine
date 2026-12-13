# One More Christmas · Reference sheets

Twelve prompts for the 2D cel reference sheets the film's shots will be made from: four for the characters, four for the props and four for the places. **Nothing has been generated.** Each file is an approval package for the author: what the sheet is for, the references to attach in order, the model, settings and quote, my choices to overrule, the traps, the prompt, and what to check before the sheet goes to a video model.

All prompts are written on the author's templates in `.claude/skills/cines-engine/assets/ai-film/` (`character-sheet.md`, `prop-reference.md`, `environment-reference.md`). Their order and headings are kept. The blocks the templates say to swap (title, palette, lighting, camera) carry this film's bible. The photographic words are said in 2D terms, as the author ruled for 2D films on 1 December 2026. Every prompt asks for flat local colour with one cel-shadow shape, a clean dark-brown line (#2B1B17), gouache-like painted backgrounds, the bible's hex palettes (PDF page 8), 16:9, and **no lettering, numbers or labels drawn on any sheet**. Characters stand on plain warm paper (#DCD4C6). Props stand on the prop template's mid-grey (#808080). No film is named in any prompt: the influences go in as principles, in words.

## The sheets

Shots are the edit map's 01–15 (bible PDF, page 10).

| Make | Sheet | File | What it is for | Shots |
|---|---|---|---|---|
| 1 | **C01** Gingerbread | `C01_gingerbread_sheet.md` | The 2D master: front, 3/4, profile and back; six expressions (neutral, fear, realisation, resolve, eyes closed, restrained smile); a scale bar in head heights. Three white candy buttons with red-pink rims, icing only at the face, wrists and ankles, no fingers or toes. | all but 03, 04 |
| 2 | **C02** Reindeer officers | `C02_reindeer-officers_sheet.md` | The four as a lineup; the lead officer at 3/4, from behind, running, gesturing (shot 09) and a neutral head. Plain badges, no weapons. | 02, 05, 09, 10 |
| 3 | **C03** Reindeer child and family | `C03_reindeer-child_sheet.md` | The child (smaller, soft tan, antler buds, muted green scarf, no uniform): front, 3/4, reaching, seated, grateful smile; the family group with both parents. | 07, 08, 09, 10, 13, 14, 15 (parents 07, 10, 15) |
| 4 | **C00** Lineup | `C00_lineup.md` | Everyone side by side to scale: officer, Gingerbread, child, father. The scale table every other sheet uses (H = his height). | 02, 07, 08, 09, 10, 13, 14, 15 |
| 5 | **P01** Platter and picture card | `P01_platter-and-picture-card.md` | The oversized white porcelain platter with a thin gold rim, its glass dome, and the picture card of him on its little easel. | 03, 04, 10, 11, 12, 13, 14 |
| 6 | **P03** Chair | `P03_chair.md` | The plain wooden chair sized to him; all the hall's chairs are this design. | 10, 13, 14, 15 |
| 7 | **P02** Red gift | `P02_red-gift.md` | The small red box with a single gold ribbon and one bow. | 07, 08, 10, 13, 14 |
| 8 | **P04** Cookies and the bite | `P04_cookies-and-bite.md` | The ordinary, faceless gingerbread biscuits on their tray, and the bitten one (the bite reads; nothing graphic). | 03, 05 |
| 9 | **E01** Village side street | `E01_village-side-street.md` | The trailer's last street, painted in 2D at the same angle: the lamp post with no lantern, the bakery's warm window at the right, the snow cart he hides behind. | 01, 02, 05 |
| 10 | **E03** Gate and banquet hall | `E03_gate-and-hall-exterior.md` | One readable geography: the open gate to the pine forest on the left, the hall's lit doors and steps on the right; the round-topped window with the golden lamp outside it. | 06, 07, 08, 09, 15 |
| 11 | **E04** Banquet hall interior | `E04_banquet-hall-interior.md` | At serving-table height: the platter on its low table, the empty chair, the child's place with the gift, the feast table, and the window with snow and the golden lamp. | 10, 11, 12, 13, 14 |
| 12 | **E02** Bakery window | `E02_bakery-window.md` | Through the bakery's glass: the counter of ordinary biscuits, and beyond it the empty platter under its dome with the picture card. | 03, 04, 05 |

**No X01 title art.** The author's templates have no title-card template, and the bible wants no explanatory title at the cut. A title card, if the film needs one, is set in type over a frame later, for free.

**Background villagers** (the baker, the customer, the families at the feast) have no sheet: they are drawn in the takes on the parents' build from `C03`, in aprons and muted winter knits, never navy and never the child's green. If they drift off model, a `C04` villagers sheet is one more prompt (2 credits).

### Which sheets each shot attaches

| Shot | Place | Characters and props |
|---|---|---|
| 01 | E01 | C01 |
| 02 | E01 | C01, C02, C00 |
| 03 | E02 | P04 (the villagers on C03's build) |
| 04 | E02 | P01 |
| 05 | E02 | C01, P04 |
| 06 | E03 | C01 |
| 07, 08 | E03 | C01, C03, P02, C00 |
| 09 | E03 | C01, C02, C03, C00 |
| 10 | E04 | C01, C02, C03, P01, P02, P03, C00 |
| 11, 12 | E04 | C01, P01 |
| 13, 14 | E04 | C01, C03, P01, P02, P03, C00 |
| 15 | E03 (the window, closer) | C01, C03, P01, P03 |

The parallel CapCut takes (`prompts/K01`–`K03`) attach trailer stills for now. Once these sheets are approved, the sheets go in their place.

## The order, and why

Characters first, and each approved before anything that uses it; then the props; then the places. This follows the bible's own generation priorities (page 10: "1. Approve cel character masters and scale. 2. Establish the gate/hall and platter/chair geometry. 3. Produce the transition and final table sequence first").

1. **C01** first and alone. Every other sheet attaches it, for his identity or for the line and colour language. Nothing else is made until it is approved.
2. **C02**, then **C03**. The child is drawn as the officers' species, so C03 attaches the approved C02.
3. **C00**, built **free first**: cut the approved figures out of C01–C03 and stand them on one paper ground at the heights in its scale table (±5 %). The paid prompt is used only if the poses have to change.
4. **P01** and **P03** (the platter and chair geometry, priority 2), then **P02** and **P04**. Each attaches C00 or C01 for size and style.
5. **E01**, the place closest to the trailer, sets the painted look. Then **E03**, which matches E01's paint. Then **E04**, which needs E03's window and the platter, chair and gift. **E02** comes last, because it shows E01's shop, the platter and the biscuits.

One candidate per sheet. A sheet that misses is refused at approval and mended for free first (cropping, flipping, painting out a stray mark), before any second paid try.

## Models and cost

Prices quoted with `estimate_image_cost` on 13 December 2026, for one 16:9 image **without references attached** (attaching them may change the price). Read the balance before and after C01 to see the real price with seven references attached.

| Sheets | Model | Settings | Quote | Why |
|---|---|---|---|---|
| C00–C03, P01–P04 | GPT Image 2.6 (`gpt_image_2_6`) | 16:9 · quality high · 2k · 1 | **2 credits** each (quote `kIbQtAH48a3E0IJ2fm7mYA`) | These sheets live or die on counts and small placements: three buttons, four icing zigzags, no fingers, one ribbon, three chair slats, faceless biscuits. GPT Image 2.6 holds counts and clean flat line on a plain ground best of the models the studio has used, takes up to 16 references, and mended a D-Word frame at these settings. |
| E01–E04 | Nano Banana Pro (`nano_banana_pro`) | 16:9 · 2k · 1 | **2 credits** each (quote `X5mIs7yOk-sFtg6OZ352BA`) | Painted plates that must keep a reference frame's layout (E01 continues the trailer's 29.50 s frame) and carry several approved sheets at once. It takes up to 14 references, and the studio has made sheets with it. |

**Total: 12 sheets × 2 = 24 credits**, or **22** if C00 is built free. Add 2 credits if C01 has to be split into a turnaround and an expressions sheet.

Since both models cost the same, the author can use one model throughout. Other prices quoted the same day: GPT Image 2.6 at medium 2k 1.75, at xhigh 2k 3.5, at high 4k 3.25; Nano Banana Pro at 4k 4; Seedream 5.5 at 2k 1.5 (the platform suggests it for "character sheet"); Nano Banana 2.1 at 2k 2 (suggested for "new cartoon or illustrated character"); **Nano Banana 3 at 2k 0.75**, the cheapest. The studio has not tried any of these for sheets, and with one candidate per sheet the first try should go to a model we know. If the author wants to save money, Nano Banana 3 is worth one test on a place plate (E01): all four places on it would cost 3 credits instead of 8.

## Preparing the trailer frames

The references cite trailer frames by time. Run these from `ai-film/one-more-christmas/` once the author approves (they are free, and nothing here has been run into the production folder yet). Each line takes one frame and crops it as its sheet says (`crop=width:height:x:y`, on the 1920×1080 frame):

```bash
mkdir -p refs/src
f() { ffmpeg -loglevel error -y -ss "$1" -i source/trailer.mp4 -frames:v 1 ${3:+-vf crop=$3} "refs/src/trailer_$1_$2.png"; }
# C01 Gingerbread
f 3.00 C01 1100:1080:400:0      # front, fear, three buttons, wrist zigzags
f 4.50 C01 1040:1020:440:60     # smile, brows, crown dusting
f 8.50 C01 1000:1080:300:0      # eye construction at 3/4
f 16.50 C01 600:860:660:95      # full body, front, proportions
f 19.00 C01 620:810:700:90      # full body, the bible's identity frame
f 28.25 C01 460:490:280:300     # 3/4 running, thickness
f 14.50 C01 800:820:560:180     # eyes squeezed shut (pink-lit: shape only)
# C02 officers, C03 child (species), C00 scale
f 22.50 C02 850:450:870:350     # the four, cropped to the group (also C03 @Image 4)
f 25.50 C02                     # the four, second angle (full frame)
f 27.50 C02                     # two faces close (full frame)
f 27.50 C03 820:600:980:200     # the nearer officer's face only
f 29.25 C02                     # from behind (full frame; also C00 @Image 5)
f 28.50 C00                     # Gingerbread beside the lamp post (full frame)
# Props: the WANTED poster at 12.50 s, with its words cut away
f 12.50 P01 340:395:1195:365    # the portrait inside its box
f 12.50 P04 155:130:1175:795    # the bitten-cookie icon
# Places (full frames)
for t in 29.50 30.00 28.25 20.00 22.50; do f $t E01; done
f 8.50 E02; f 16.50 E03
```

Frames go up with Higgsfield's `media_upload` (free) only after the author approves the sheet that uses them, and the `@Image` numbers follow each file's order.

## After a sheet is approved

- Save it as `refs/<file name>.png` (for example `refs/C01_gingerbread_sheet.png`). Then fill in its take log: model, settings, real cost, and the author's verdict.
- Before any sheet goes to a video model, clean off the scale bar, guide lines and any stray marks or letters with the D-Word's `tools/clean_sheet_labels.py` (free). Video models copy writing into frames.
- Check each place plate against the trailer or against its neighbour, as its "Before it goes to a video model" section says.

## Identity risks seen in the trailer

- **The buttons.** In close-ups they are white domed candy with a red-pink rim. Under the police light (12.5, 14.5, 18.0, 21.0 s) they read solid red-pink, and the bible says "red buttons". Wherever the prompt is loose, a model will paint them solid red or add a fourth. All colour references are taken from the frames that are not pink-lit.
- **The icing.** It sits only on the face (brows, disc eyes, one mouth line), as a zigzag across each wrist and across each ankle. The specks on his shoulders are snow, not icing. Models add fingers, toes, icing outlines and bow ties.
- **Thickness and proportions.** He is about 2⅔ heads tall and about a fifth of a head width thick. A 2D profile tends toward a paper-flat figure or a round plush toy.
- **The officers read meaner in the trailer than the bible wants.** They have scowling brows, a holster-like pouch, a garbled "POLICE" on the cap badge (27.5 s), and noses that glow red in the chase. The sheets ask for firm faces that are not menacing, a plain pouch, a plain shield badge and no letters. The red light belongs to the take, not to the sheet.
- **Scale is never shown in one frame.** It is measured against the lamp post's plinth: an officer stands about 0.7 H to the top of the cap and 0.85–0.9 H to the antler tips. C00 fixes it; every two-character shot depends on it.
- **The child against a fifth officer.** Without the green scarf, the buds and the smaller, softer build, a model draws a little officer. C03 bans navy and caps for the whole family.
- **The trailer's pink wash and saturated red shopfronts.** They pull every plate toward magenta. The prompts keep the bible's palette, with Police red only in small accents.
- **The lamp post has no lantern** at 28.25–30.0 s. E01 keeps it bare and unlit; the only lit lamp is the hall's (E03, E04).

## Open points for the author

- **The snow cart.** E01 loads it with snow over a tarp and no gifts, so it does not compete with the child's red gift. The trailer's cart (18–20 s) and take `K01` carry red and green presents.
- E01 makes the shop at the right edge of the trailer's last frame the **bakery**: one street, no new geography.
- **E04 is painted with no figures.** The families are drawn in the takes.
- **The lead officer** carries no extra mark. A gold badge is the option if he must stand out from the other three.
