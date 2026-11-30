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

