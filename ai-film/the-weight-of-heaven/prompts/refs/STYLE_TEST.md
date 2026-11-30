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

Not judged by the author yet.
