# Label every shot in fern's CIA film

*Helper report, 2026-11-28 10:25 UTC*

I labelled all 334 shots of fern's "The Kids Who Hacked The CIA". The labels are in `$WORK/analysis/cia_labels.json`, one entry per shot with the fields you asked for; `char`, `hands` and `env` are null on shots that are not `cg3d`. I deleted my temporary sheets and frames and did not edit any project files.

**The thumbnail numbering is off by one from what you described.** There are only 333 `cut_*.jpg` files, not 334. `cut_000k.jpg` is the first frame of the shot that starts at the k-th cut time (cut_0001 is the shot at 3.88 s, matched by pixel difference). No thumbnail exists for the shot at 0.0 s; `analysis/cia/extra/t00000.50.jpg` covers it. To avoid the problem I pulled my own start, middle and end frames for every shot.

**Runtime by category** (1385.3 s, as you gave; ffprobe reads the file as 1384.93 s):

| category | shots | seconds | share | median shot |
|---|---|---|---|---|
| cg3d | 152 | 603.3 | 43.5% | 2.8 s |
| mograph | 27 | 291.6 | 21.0% | 7.7 s |
| doc_screen | 48 | 254.2 | 18.4% | 2.9 s |
| archive_video | 97 | 193.7 | 14.0% | 1.1 s |
| photo | 7 | 23.8 | 1.7% | |
| other | 3 | 18.6 | 1.3% | |

46 shots (437.6 s) have designed text. By category that is 19 mograph, 14 cg3d, 7 archive_video, 3 photo, 2 doc_screen and 1 other.

**The 3D shots:**
- 141 of the 152 shots (551.5 s) have a character in them. The 11 without one (51.8 s) are street exteriors, the Hong Kong flyover and close prop shots.
- 28 shots (43.8 s, about 1.6 s each) are hands, keyboard or close prop inserts: 22 hands on a keyboard, mouse or phone, and 6 props alone.

**The 10 most common 3D settings:**

| setting | shots | seconds |
|---|---|---|
| hacker bedroom desk | 55 | 187.4 |
| CIA HQ lobby | 18 | 49.6 |
| hacker bedroom (away from the desk) | 17 | 61.1 |
| living room (Brennan's sofa / TV) | 10 | 48.0 |
| dark red hacker room | 9 | 15.4 |
| office desk (Snowden) | 9 | 29.2 |
| police raid apartment | 8 | 19.2 |
| British terraced street | 7 | 46.2 |
| dark tunnel | 5 | 32.5 |
| spotlit void stage (sponsor) | 4 | 42.5 |

**How the 3D is used:**
- **It carries the film.** It is 65% of the opening, 61% of the rest of chapter 1 after the sponsor read and 60% of the last chapter (raid, arrest, prison). The interview-heavy stretches lean on long quote cards instead: interview audio shown as text with a waveform, up to 44 s each.
- **A few sets are reused over and over.** The three hacker-room settings make up 81 shots and 264 s, about 44% of all 3D time. The CIA-lobby phone call opens the film and comes back around 950 s and 1197 s.
- **The characters are white faceless mannequins told apart by costume.** The red T-shirt is D3f4ult, the green hoodie is Cracka, the black suit with a purple tie is Brennan, and the blue shirt is Snowden. The police, SWAT team and the dog are modelled in much more detail.
- **Coverage follows a set pattern.** A wide shot leads to an over-the-shoulder shot at the monitor, then quick hand inserts, then a reaction shot.
- **Real material is often placed inside the 3D.** News plays on monitors and TVs in the rendered rooms. Documents and tweets appear on rendered screens that the camera pushes into. Archive footage is laid over mannequins (shots 204–207). Phone screens appear in rendered hands.
- **Long 3D camera moves join scenes.** Examples are map to wireframe houses to street to bedroom window (shot 16), the Hong Kong aerial into the interview studio (186), a fisheye webcam pull-out (198), and wireframe into the living room (171).
- **The 3D also has non-literal, abstract spaces.** These include a black and red void with glowing floor lines, a dark tunnel with a low-poly figure, and a prison cell floating in black.
- **The incogni sponsor read (about 367–449 s) is built in the same style.** It uses a mannequin at a desk on a spotlit stage with floating icons, and is 54% 3D.
- **Text inside 3D shots is mostly place and date captions and name tags.** Examples are "Virginia, 2008", "2015", "D3f4ult", "Cracka", a phone number and "$1,500,000".
- **Archive footage is cut fast and partly stock.** Its median shot is 1.1 s, and about 20 of its shots are generic stock b-roll (servers, CCTV, typing, hooded hackers, prisons).

**Judgement calls:**
- **On-screen labels I left out of `text_on_screen`.** fern puts a tiny "AI generated voice" tag in the top-right of the recreated phone-call scenes and tiny source credits bottom-left on archive and document shots. I did not count either as designed text. This may matter because one of your memory notes (I saw only its index line) says never to put labels or source credits in the author's videos.
- **18 shots of 15 s or more hide cuts the detector missed** (dissolves and continuous moves). Each got the category that covers most of its frames, sampled at 12–24 points. The mixed ones are 16, 128, 137, 164, 171, 186, 198, 235, 284, 294 and 315. Shot 186 is the closest call: chat log, then map, then Hong Kong aerial, then studio, and I labelled it `cg3d`. The aerial looks like Google Earth-style 3D data rather than fern's own modelling.
- **Photos versus live footage.** I told these apart by lining up frames 1.5 s apart: a still photo lines up almost exactly, live footage does not. Shots 10, 44, 45, 210, 211, 235 and 281 came out as photos.
- **Screen-filling screens.** Screens that fill the frame went to `doc_screen`, including the sponsor's app pages and shot 255. Screens shown as a prop in a room went to `cg3d`.
- **Shot 65** is half the 3D bedroom and half a photoreal study with bookshelves. I labelled it `cg3d`.
