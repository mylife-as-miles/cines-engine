# The Murder That Was Never Fiction: decisions

Read before changing anything. Started 1 January 2027.

| Decision | Choice |
| --- | --- |
| What it is | The third False Floor documentary (the author, 31 December 2026: "This is the new video", with two research papers on the case). YouTube, 1080p, 24 fps, about 10 to 12 minutes. No script came with it: Claude writes one from the court record for the author's yes |
| Characters | Made with the newest Beyond Engine (the author, 1 January 2027: "Use the updated version of Beyond engine"): version `a334a64` of 31 December 2026 |
| How it is made | Several helpers at once (the author, 1 January 2027: "Have a swarm of agents workin on this"). Lanes and rules in `BRIEF.md`. Nothing paid without the author's go |
| Facts | `FACTS.md`, built on the judge's own published remarks, read in full |
| Whose film it is | Maria's. The pasted research asked for it ("They should leave remembering Maria") and her family's words make it a rule |
| What is never shown | The room as he made it, the killing, wounds, a body, blood, a knife; anything of the television programme; a likeness of any private person |
| Colour | Three lights: screen, record, home. Gold belongs to Maria alone |
| Git | Branch `ccr-1ecbd2a4-3qp65v`, source only; the repository is public, so footage, photographs, audio, renders and character geometry stay out |
| Her photograph | The author, 1 January 2027: "Use her photo". The portrait released by West Midlands Police is used as it is, full colour, whole: the first time her name is spoken, at the start of her chapter, and as the last picture of the film. Never cut out, recoloured, aged or animated, never in the same frame as his. No figure or face of ours is ever made from it. The file stays in `out/` (Git never sees it) |
| Her clothes | The author, 1 January 2027: "Can you design a new outfit for her...use Pinterest", then asked for a real photo, because "Beyond Engine works better with it". Pinterest's own rules shut out automated visitors, so the guide is a set of free photographs on Pexels: one camel wool coat with a tied belt from the back, the side and the front (7237200, 7237189, 7237193, 7237185, 7237186), the way a scarf falls behind a shoulder (15889933), black hair over a collar (14699296). They guide cloth and hair only; nobody's face or body is taken from them, they are not shown in the film, and the files never enter Git. Hers is our own cut: long camel wool coat, soft cream scarf, pale rib jumper, grey wool trousers, dark leather shoes, long black hair |
| The script | Three versions were written by three helpers (the clock, Maria, fiction), read by five independent readers and one sceptic, and made into one. It lives in `script/script.json`; `script/THE_SCRIPT.md` is made from it. Nothing is recorded until the author says yes to the words |
| No father on screen | 1 January 2027: he gave the judge a statement and asked that it not be read out. The film says exactly that, once, and shows an empty table. We invent nothing about him, not even his spectacles |
| The weather | Mild and damp, never frost: the Met Office record for that weekend (`RESEARCH_RECORD.md` 16). Snow only at the imagined Romanian window |
| The headline line | Counted by script, 174 English headlines: 157 name the show, 29 name Maria (`HEADLINES.md`). Three general pieces about the show were taken out of the count, because their headlines never mention this murder; the sentence is true with or without them. The first count of twenty was too small and made her look more forgotten than she was |
| His interview | Heard, not seen: the screen stands turned away, and we leave on the detective's question. His smile is not ours to look at |
| "He smiles." (4.02) | Two words that say what we decided not to show. They stay until the clip arrives, because without them nobody could tell why the detective asks what is funny. If the clip makes that plain, they go |
| Her partner (1.06, 1.07) | He is waiting to hear from her, and that is all we say. "He knows she's going" was cut: it could be heard as if he had let her go |
| Chapter 4 | "Twelve Pages", after the judge's remarks. Her father is in them once, on page six |
| The graphic language | The author, 1 January 2027: the graphics had become lazy, "make it unified and make it better and great"; look at Cinetic, "especially version 3.1"; and three films "for inspiration". One world of cards and one gold thread: `GRAPHICS.md`. The 3D rooms stay, the graphics carry the real material |
| 0:10 to 0:18 out of the opening | The author: "Remove 00:10 to 00:18". Row 0.03 (her photograph and its sentence) is gone. "The student killed her." is gone with it, because nobody had been named; 0.04 begins at "The police are at the house now". No new words were recorded. Maria is first seen on her own card after the title |
| The three Sky News clips | The author: "Use all. The videos I gave you". His face is seen where he is arrested and where he is asked about the show. This replaces "His interview: heard, not seen". The broadcaster's banners, captions and end card are always cropped away; the police's name inside the interview picture is part of the recording and stays |
| "He smiles." | Cut from 4.02, with the sentence before it: now it can be seen |
| The sentence | The judge says it himself (4.10), instead of the narrator |
| Gold | Maria's, and of those who looked for her or answered for her: the partner, the friend, the officers, the judge, the detective. The thread turns cold while he speaks |
| How far the graphics go | The author, later that evening: "don't make it too much on everything ... It should be a serious dark stuff too, that feels dark and also lively ... since it's a crime channel." Darker grounds, smaller type, thin thread, fewer effects and sounds: `GRAPHICS.md`, "Serious first" |
| The darker ground | On hold. The author: "Wait on the darker until I watch the video". The calmer type, thread and sounds stay; `DARK=1` in `gfx/story` draws the darker look. Six frames of both were sent side by side |
