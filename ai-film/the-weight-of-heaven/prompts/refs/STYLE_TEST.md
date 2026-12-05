# Style test: the film in a drawn style

The author (30 November), with seven pictures of illustrated portraits and character art: "I want to experiment something.... I want to see The weight of Heaven in this artstyle... Show me the first character in this artstyle..." The film itself is paused at the author's word; this is a look test beside it.

The author's seven pictures are kept outside the repository (`out/review/style_test/`). Three of them carry an illustrator's signature. They are two looks: five halftone comic portraits (hard planes of colour, ink line, dots and hatching, violet light) and two softer painted pictures. The test is built on the first.

## Take 1: Serath's sheet (C01), redrawn

On the author's "Go (Recommended)". Seedream 5.0 Pro, 16:9, 2K, one candidate; the prompt word for word (`prompts/refs/STYLE_C01_serath.txt`: the author's character-sheet template, every section, changed only where a drawn style needs it). References, in order: `refs/CHAR_C01_serath.jpg` (her approved sheet: who she is, what she wears, the layout), then the author's fourth, sixth and seventh pictures as style only, their bottom strips cropped away so that no signature or app icon went to the model. Job `f57b1ec5-43cb-48aa-875c-73907bf4d56e`. Quoted 2.5 credits; the balance read 1,971.38 before and 1,968.88 after: 2.5. `refs/candidates/STYLE_C01_t1.jpg` (2720 x 1536; full size `out/refs/STYLE_C01_t1.png`), record `out/jobs/STYLE_C01_t1.json`.

| Asked | Came back |
| --- | --- |
| Her sheet's three panels, the same layout, on mid grey | as asked: front with the head left out, rear, face close-up, equal thirds, no dividers |
| Serath exactly: face, age, grey in her cropped hair, the lines of her face; the white coat, gloves, boots, the gold collar | all held. It is plainly her, at fifty-five; nothing of the style pictures' faces, hair or jewellery came across |
| The style of the author's pictures | **about half of it.** There: a firm dark ink outline, halftone dots on the cheek and the coat, hatching on the brow, a violet edge of light down one side. Not there: the flat, hard-edged planes of colour, the simplified nose and lips, the larger eyes and heavy graphic brows, the saturated violet light across the shadow side. Set beside one of the author's pictures it is a realistic painted portrait with ink lines, not that graphic look |
| No signature, watermark or lettering | none |

Why it stopped half way, as I read it: her source is a photograph, and the prompt told the model to keep her "exactly as she is" and "not reinterpret". The style in the author's pictures is a reinterpretation: it simplifies a face. The two instructions pull against each other and the photograph won.


## Take 1, edited here, free (30 November)

The author, on take 1, with seven pictures (five of the first set and two new ones): "You can use your edit to make it match.... The combination of these..." I took "your edit" for the image model's edit mode, wrote an edit instruction (`prompts/refs/STYLE_C01_serath_edit.txt`), uploaded the pictures and went to send it at the quoted 2.5 credits. The author stopped the call: **"No I mean free edit"**. Nothing was generated and nothing charged (the balance read 1,968.88 before and after). That instruction was never sent.

So the take is restyled here, by arithmetic on its own pixels: `tools/style_edit_c01.py` -> `refs/candidates/STYLE_C01_t1_edit.jpg` (full size `out/refs/STYLE_C01_t1_edit.png`); the take stays untouched beside it. Side by side with two of the author's pictures: `out/review/style_test/STYLE_C01_compare.jpg`.

| What the author's pictures have | What the free edit does | How far it gets |
| --- | --- | --- |
| Flat, hard-edged planes of colour | each material's tones cut into a few flat steps and laid over the smoothed painting | part way: the coat and the hair are flat planes now; the face keeps most of its modelling, because flattening it destroyed her eyes |
| A dark ink line | the take's own ink made heavier, and an outline round the whole figure | there |
| Halftone dots and hatching in the shadows | a dot screen in one middle shadow step of the skin and the cloth, hatching in the deepest | there, kept off her eyes and lips |
| Violet light on the shadow side, a lilac edge | the shadow tones turned toward violet-blue, lit skin warmer and fuller, a lilac band inside the left-facing outline | there |
| Simplified, graphic faces: larger eyes, a nose and lips drawn as planes, heavy shaped brows | nothing | **not there, and no filter gets there**: those are drawing decisions. Her face is still a realistic portrait |

Four builds. The first cut everything into hard steps and drew a line wherever tone changed: a woodcut, her eyes black, the grey gone from her hair. The second was clean and flat and read as a poster filter, with a white speck on her nose. The third laid the flat steps over the painting; the fourth keeps the take's own drawing where it is small and exact (eyes, lips, the collar's catch) and removes two stray patches. Each was looked at beside the take and beside one of the author's pictures before the next.

Not judged by the author yet.

## An environment, edited here, free (30 November)

The author: "Let's try for an environment". The film's first, the cathedral (`refs/ENV_E01_cathedral.jpg`), restyled here by arithmetic on its own pixels, with no model and no credits: `tools/style_edit_env.py` -> `refs/candidates/STYLE_E01_cathedral_edit.jpg` (full size `out/refs/STYLE_E01_cathedral_edit.png`); the reference itself is not changed. The two one above the other: `out/review/style_test/STYLE_E01_cathedral_before_after.jpg`.

What it does: the tones are spread (the reference is photographed in soft even light: lit marble L 71, shaded marble L 68, hardly apart) so that lit stone goes to a cream white; the tones are cut into seven flat steps laid over the smoothed picture; shadow steps turn lilac, then violet-blue; an ink line is drawn where the picture's own forms have an edge, heavier at the strong edges; halftone dots in the middle shadow step and hatching in the deepest (the bell).

**It takes the look far better than her face did.** A place has no eyes to lose: the arches, columns, banners and the bell read as drawn, in ink, with flat washes of cream, lilac and violet.

What to know:

- It is a filter: the tone shapes in the haze and the clouds are soft blots, not shapes someone chose, and the petals are small inked ovals.
- It changes the film's colour. The bible's palette is cool and muted (marble, cloud, slate, basalt); this puts violet in every shadow.
- Four builds. The first two turned the whole white hall violet (the shadow rule was set by the picture's own darkest and lightest tones, and most of this picture is a middle grey). A rule to keep the petals as white flecks also whitened every highlight and broke the line beside them, and was taken out.

Not judged by the author yet.


## The cathedral, drawn on, free (30 November)

The author, quoting the caveat above back: "It is a filter, not a drawing. The tone shapes in the haze and clouds are soft blots that nobody chose, and the petals are small inked ovals... **But can you draw on it!?**"

Yes, with code: not a hand moving, but every shape built on purpose instead of left by the arithmetic. `tools/style_draw_env.py` -> `refs/candidates/STYLE_E01_cathedral_drawn.jpg` (full size `out/refs/STYLE_E01_cathedral_drawn.png`). The filter-only picture stays untouched beside it. The two one above the other, then three close views side by side: `out/review/style_test/STYLE_E01_cathedral_drawn_sheet.jpg`. No model, no credits.

| The three things named | What is drawn in their place |
| --- | --- |
| Clouds: soft blots | The sky and cloud seen through the arches and the far opening are painted out (found by colour: the marble is warm, the air is cool; the nave shut out by a hand-drawn outline) and **one cloud sea** is drawn behind every opening, to one horizon: nine banks of cloud, each a single shape heaped from round heads of different sizes, lit along its top, in pale violet shade below, halftone in the deepest shade; inked along its silhouette only, heavy on the side away from the light and thin toward it, the line lifted here and there where the light is full on it. Far banks are smaller, paler and thinner in line. The banks are kept low behind the bell so that it hangs against clear sky |
| Haze: soft blots | A flat step of tone is kept only where the reference has a form to hang it on (a change of more than 0.16 L a pixel close by). Where it has none (under the vault, down the nave, the floor) the tone is one clean fall, with no steps and no screens. Dark soffits keep their steps and hatching |
| Petals: small inked ovals | The reference's own petals are painted out first (each hole filled straight down, column by column, so a pier's edge runs on through it). Then a petal is drawn at each place, in the shape the reference's own have: a leaf pointed at both ends, one edge arched and the other nearly straight, cream, a crescent of shadow along the under edge, a short crease from the base, a line heavy underneath and light on top. **62 petals**: 46 found by rule (small, bright, compact, brighter than everything round them) and 16 placed by hand from the reference, four of them in shade because they are seen against the sky |

How it was got to, each build looked at beside the filter-only picture and at two to three times size beside the reference:

- **The first cloud sea was a pile of scales.** Hundreds of same-sized heads, each outlined: a ball pit, not clouds. Redrawn as a few large banks, each one shape, with line on the silhouette only. A drawing needs fewer, larger, chosen shapes.
- Long thin lines inside the banks read as scratches: now short, and in the lit plane only. The shade was a sky blue; it is the building's own violet, paler. A straight edge across the shade at the right of the frame came from the canvas's own border: the sea is drawn with a margin and cut down.
- The first cloud behind the bell touched the bell's clapper: a tangent. The banks stay low there now. One petal sat on a cloud head's line: moved 12 px.
- **The petal finder took 19 things for petals that are not**: drape ends, column bases, a baluster, the sky through the loops of the bell's crown. Each find was looked at in the reference (`out/review/style_test/_petal_found.jpg`) and those are listed in the tool and left out. A first try with a plain "small bright thing" rule had marked 613.
- The first petals read as beans: a seam down the whole length and half the petal in shade. The reference's petals, looked at close, are pointed leaves; they are drawn so now.
- Painting the largest petal out with a general fill pinched the pier under it into a waist. Filling straight down fixed it.
- I had the second largest petal 100 px off (2762 for 2664: an addition slip reading a ruled crop). Found when the finder marked a "petal" where I had none.

What it still is not:

- **The building itself is the filter's**: its planes and its line. The mottled patches on the piers and the far wall are still shapes nobody chose, and the line is an edge detector's, of one weight, doubled along the flutes. A step that merged unsupported patches was tried and changed half a per cent of the building; it was taken out.
- The clouds and petals are designed shapes placed by rule and by a random seed, not composed by an eye: no head was put where it is because it looks best there, except behind the bell.
- This is one still. In a moving shot the sea would have to hold still and the petals travel; neither is built.

Not judged by the author yet.

## A scene, edited here, free (30 November)

The author: "I want to test something... Pick one of the scene in the film". Picked: the council scene (Q04, the film's frames 1443 to 2065, 25.9 s, six shots: the chalice, the freckled woman, the wide of the rotunda, the Hierophant, the bald man, Serath at the balustrade). It has every kind of picture in it: an object, three close faces, a wide, a figure against sky.

`tools/style_edit_scene.py 1443 2066 Q04` -> `out/review/style_test/STYLE_Q04_scene.mp4` (the restyle alone) and `STYLE_Q04_scene_beside.mp4` (the film above, the restyle below), drawn at twice the film's size, the film's own sound under both. Lighter copies of each for a phone: `..._light.mp4`. This is the filter only, shot by shot; nothing is drawn on it. No model, no credits.

Checked in motion and at full size:

| | |
| --- | --- |
| Cuts | the restyle's five cuts fall on the film's own (frames 84, 137, 276, 339, 487) |
| Steady | each shot changes less from frame to frame than the film itself (ratios 0.24 to 0.62), except the wide, which equals it (1.06). Inside each close face the same: 3.5 against the film's 4.7, 1.9 against 2.3, 2.0 against 2.9. Nothing boils |
| Serath's turn | her head changes more than the film's (3.8 against 3.1): hard edges moving, not flicker. The two follow each other (correlation 0.98), and three neighbouring frames at the worst moment are the same picture |
| Length | 622 frames; the range asked for was 623. One frame short at the end |

**Four renders.** Each fault was found by looking at full size, not by the measurements, which were good every time:

1. Hatching over every eye socket; a pale face turned dark red. Not sent.
2. Eyes kept, skin evenly treated. But **the freckled woman's cheek broke into brown and pale blotches with wavy edges**: the patch-making smoothing used for walls and cloth, on freckled skin in close-up. On a face the smoothed picture is now the film's own, softly blurred. Not sent.
3. Her cheek clean. But **Serath's face in the last shot came out violet**: the rule "only the dark side of a face turns violet" judged dark on the picture's scale, and a dark-skinned face in shade was all shadow. The Hierophant's was dulled by the same rule. Dark now means darker than that face's own tone, taken from the skin round it. Not sent.
4. Her face its own dark brown through the whole turn (the b of it stays between +8 and +10 once she shows it). Sent.

What it is, looked at as a picture beside the film:

- **Places and things take it; faces do not become drawings.** The chalice, the rotunda and the figures at a distance read as inked and flat. The three close faces are photographed people under soft paint with a scratchy line round the eyes and the folds: an edge detector's line, not a drawn one.
- Black hair comes out violet-blue and hatched: the style's shadow rule on anything dark that is not skin.
- The far city and the cloud behind Serath break into the same soft blots the cathedral's clouds did before they were drawn. The bell tower is nearly lost.
- The colour is the style's, not the film's: violet in every shadow, cream where the film is cool grey.

Not judged by the author yet.

## The author's verdict; on hold (30 November)

On the council scene, sent last: **"No not like this...."** Then: **"Let's hold on this for now. We have another movie to work on... We will continue weight of Heaven later."**

Not approved, and stopped here. What exactly was wrong was not said, and is not guessed at in this record: when the film is taken up again, ask before building anything on this test. The drawn cathedral was sent one message earlier and has no verdict of its own.

Spent on the whole experiment: 2.5 credits, the one still of Serath. Everything after it was made here, free.
