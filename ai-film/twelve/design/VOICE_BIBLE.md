# TWELVE: voice bible

How the film sounds when people speak and sing, and when they do not. Built on the production draft of the screenplay (29 November 2026). Everything here is a proposal until the author approves it; once approved, each speaker's **Voice DNA** paragraph is copied unchanged into every auteur video prompt in which that voice is heard (the template's VOICE DNA block).

The line book, every spoken and sung line with its clip, speaker, film time and delivery, is `audio/lines.json` (24 lines, 8 voices).

Why this file exists: the author, 30 November, when I asked whether the voices that are never seen should be made here or in CapCut: **"Have you forgotten the workflow... We work with voice Bible"**. I had written those voices as "laid in the edit". That was not the author's workflow, and a take that hears only half a telephone call tends to fill the other half with words of its own.

---

## 1. Principles

1. **Few words.** The screenplay has 114 spoken words in 2 minutes 55; the news voice added on 1 December brings it to 140. No voice explains what the picture shows.
2. **No music.** The only tunes in the film are a brass band on a cheap radio at the top, and a small child singing a carol alone.
3. **Every voice but two comes through something.** A crowd, a loudspeaker, a telephone, a window, a television. Only the Mother and Daniel are heard from their own mouths. The thing a voice comes through is part of its sound and is written in every prompt (section 6).
4. **Both sides of a conversation are in the same take.** Where the script gives Anna words, they are in that clip's prompt, at their times, in her voice. In clip F the script gives her none: there Daniel answers a voice we do not hear, and the prompt says so.
5. **Read the line as written.** No added words, no ad-libs, no names that are not in the script. The dashes are cut-offs: a corner, a camera turning away.
6. **Each phrase is said once.** Every prompt says so in its own words.
7. **Nobody performs.** The Mother's grief is not theatre; the Detective does not orate; the child is not a singer.
8. **One word.** The reporters' line "Four nights, four dead" is the script's. It is the only place in any prompt of this film where that word stands, and it stands only inside the quotation.

---

## 2. The voices

| Code | Voice | Lines | Heard |
| --- | --- | --- | --- |
| C01 | THE DETECTIVE | 2 | Never from his mouth: a loudspeaker behind us (F), a television behind glass (J) |
| C02 | DANIEL | 8 | From his mouth, on the telephone to his wife (F, G, H, I) |
| C03 | THE MOTHER | 2 | From her mouth, at the rope (E) |
| C05 | THE CHILD | 5 | Never seen singing: through the telephone (G), from the lit window (H, I), a whisper beside us (K), the top of her voice from the house (L) |
| C06 | ANNA | 5 | Only ever through a telephone: at his ear (G, H), from the snow (K) |
| V01 | THE REPORTER | 1 | One clear voice out of the crowd below the steps (D) |
| V02 | THE PRESS | 1 (three shouts) | A wall of voices in front of the steps (D) |
| V03 | THE NEWSREADER | 1 | A television that is never seen, in the corridor, over the Detective's face (take 1). Added on 1 December at the author's word; not in the screenplay |

The Father, the Young Officer, the officers behind glass and the families never speak a word that can be made out.

---

## 3. Voice DNA (immutable)

Each paragraph describes a sound: accent, age, pitch, pace and manner. What a voice does at one moment is in the line book, and what it comes through is in section 6. Copy each paragraph unchanged into every prompt where the voice is heard.

**DANIEL (C02).** In use since clip F; unchanged. Plain modern British English with no strong regional colour. A man of forty with a warm mid-range voice, unhurried, close to the phone: he speaks quietly because he is speaking to his wife, with a smile that can be heard. He never projects. When he is afraid the voice drops lower and flatter and loses all its breath of laughter; it does not rise.

**THE MOTHER (C03).** In use in clip E; unchanged. Plain British English. A woman in her sixties, a low voice that has not been used for days: it starts quiet and shaking, held in; when it breaks it is hoarse and torn, pushed out on one breath, cracking on the last word. Never shrill, never theatrical.

**THE DETECTIVE (C01).** Proposed. Plain British English with no strong regional colour. A heavyset man in his mid-fifties with a low, heavy baritone, hoarse from four nights without sleep. He speaks slowly. He does not shout and he does not give orders: he asks.

**ANNA (C06).** Proposed. Plain British English with no strong regional colour. A woman in her late thirties with a light, warm voice, soft and amused, speaking low so as not to disturb a child in the next room. She is only ever heard through a telephone: small and thin, close to the ear.

**THE CHILD (C05).** Proposed. Plain British English. A girl of five with a small, high, thin child's voice, light and breathy, untrained. She sings alone, with no instrument and no other voice, slowly and with great care, one word at a time, a little under the note. Never an adult's voice, never a trained singer, never a choir.

**THE REPORTER (V01).** Proposed. Plain British English. A woman in her thirties with a clear, firm mid-range voice and a broadcaster's diction, pitched to carry across a crowd without shouting.

**THE PRESS (V02).** Proposed. Three different reporters shouting across a crowd in British English, each cut off by the next: a man, a woman, a second man. Urgent and competing; none of them is the Reporter.

**THE NEWSREADER (V03).** Proposed. Plain British English, a broadcaster's received pronunciation. A man in his fifties with an even, measured baritone, unhurried and without feeling, as a bulletin is read. Heard only from a television that is never seen: small, boxed, a little thin.

The accent is my reading of the script's own words ("pavement", "jumper", "pyjamas"); the generation pack says only "in English, neutral accent". One word here changes it everywhere.

---

## 4. Line book, with delivery

Full text and direction for each line are in `audio/lines.json`. Film times are the plan's.

| Line | Clip, film time | Who | Words | How |
| --- | --- | --- | --- | --- |
| L00 | A (take 1), 0:03 to 0:10 | The Newsreader | "The fourth in four nights, and police say they are no closer to an arrest. The detective leading the inquiry is expected to speak within minutes." | From a television out of sight, over the Detective's face as he walks, as the news plays over the face in Athena's opening. Not in the screenplay: the author, 1 December, to my offer of a news voice: "You can add it"; the words are mine, for the author to change |
| L01 | D, 0:27 to 0:31 | The Press | "Detective!" / "Four nights, four dead!" / "What about the presents?" | Three voices over each other out of the wall of voices; the last one the clearest |
| L02 | D, 0:35 | The Reporter | "Is it true he's promised twelve?" | Alone, in the quiet his raised hand has made. Level; she wants an answer |
| L03 | E | The Mother | "Answer her." | Quiet, shaking, held in |
| L04 | E | The Mother | "Mine was the second. Answer her!" | It tears out of her on one breath; the last word cracks |
| L05 | F | Daniel | "I know. I know it's Christmas Eve." | To his wife, his eyes still on the steps |
| L06 | F | Daniel | "Yeah, I'm coming home. I'll be there soon." | Smiling |
| L07 | F, 1:09 to 1:15 | The Detective | "Please. Listen to me. If a present comes to your door tonight --" | Through a loudspeaker, behind us and shrinking as we walk away; cut off by the corner in the middle of the sentence |
| L08 | G, 1:21 | Anna | "She won't sleep. She's singing the whole song to the tree." | Small, from his phone; amused |
| L09 | G | Daniel | "All twelve days?" | A breath of laughter |
| L10 | G, 1:27 | Anna | "She's on three. Listen." | She holds the phone out to the room |
| L11 | G, 1:29 to 1:36 | The Child | "...three French hens, two turtle doves, and a partridge in a pear tree." | Sung, tiny, a long way off, through the phone |
| L12 | G | Daniel | "I can hear her." | Quiet; it is the one time somebody says listen and somebody does |
| L13 | H, 1:41 to 1:54 | The Child | "On the fourth day of Christmas my true love sent to me: four calling birds, three French hens, two turtle doves, and a partridge in a pear tree." | Sung whole, thin, in the air from the lit window, no longer from the phone |
| L14 | H | Daniel | "Somebody's left us a present." | Pleased and puzzled |
| L15 | H, 1:45 | Anna | "Who?" | From his phone |
| L16 | H | Daniel | "Doesn't say. There's just a V." | Amused |
| L17 | H, 1:53 | Anna | "We don't know a V." | From his phone; light |
| L18 | I, 1:57 to 2:02 | The Child | "On the fifth day of Christmas my true love sent to me --" | Sung, clear, behind glass. She breathes in before it, and stops after it: she has lost her place |
| L19 | I | Daniel | "Anna. Listen to me --" | Very low, flat, no laughter left; the camera leaves before he finishes |
| L20 | J, 2:15 to 2:21 | The Detective | "He can promise what he likes. I promise you this: there will not be a fifth." | From the television, behind glass. Too firm: a man who needs it to be true |
| L21 | K, 2:25 to 2:36 | The Child | "A partridge... two turtle doves..." / "...three French hens..." / "...four calling birds..." | Whispered, not sung: counting back to her place, a finger for each; close and dry, as if beside us |
| L22 | K, 2:31 | Anna | "Listen to what? ... Daniel? ... Daniel." | Tiny, from the phone lying in the snow; small and unsure |
| L23 | L, 2:45 to 2:48 | The Child | "Five... gold... rings!" | Sung at the top of her voice, full and bright. The picture and every sound cut on her last note |

---

## 5. Sounds people make that are not lines

- **The station (A to C):** telephones behind glass, low urgent voices with no word clear, shoes on a hard floor.
- **The wall of voices (D):** fifty people shouting at once; it falls away when he lifts his hand.
- **The Detective at the microphones (D):** he draws breath and opens his mouth, and no sound comes. His breath, close.
- **The families (E):** a shove, cloth, a camera knocked aside; no shout, no scream. "It is not a riot. It is grief with nowhere to go."
- **Daniel (I):** a breath held when the singing stops, and let go.
- **The Child (I):** one breath in before the fifth day. Then her silence, from 2:02 to 2:25, which is what he hears.
- **The gate (J):** behind us, one small soft sound, like something dropped in snow. Nobody cries out.
- **The glove (L):** no voice, no breath: leather, one small click.

---

## 6. What each voice comes through

| Place or thing | Clips | Its sound | In the prompt |
| --- | --- | --- | --- |
| The corridor | A to C | Hard and bright, a short slap off glass and vinyl | No clear word from anyone |
| The steps, heavy snow | D, E | Open air deadened by snow: dry, close, no echo | The Reporter and the Mother are near and clear; the Press is a wall |
| The loudspeaker | F | Amplified, hard-edged, a slap off the buildings round the square; smaller with every step; gone at the corner | The Detective's line comes from behind the camera, never from a mouth in the picture |
| The telephone at his ear | F, G, H | Small, thin, no bass, a little hiss; very close | Anna's words are heard by us as he hears them; her mouth is never seen |
| The telephone held out to a room | G | The Child a long way off inside the small thin sound | Tiny; Daniel stops talking to listen |
| The street after the corner | G | Hush: every sound loses its top; his boots are the loudest thing | Voices low |
| The lit window | H, I | Behind glass and across a garden: thin, a little muffled, in the air | The Child is not in the picture; the singing comes from the house |
| The television, behind glass | J | A small boxed speaker, thin, a murmur that clears as the camera reaches the glass | The Detective's mouth is on the screen, small |
| The telephone in the snow | K | Smaller still: a tiny voice from the ground | Anna |
| Beside us | K | Close and dry, no room at all | The Child's whisper travels with the camera |
| The house, at the end | L | Full and bright, from inside the house, over the snow's quiet | The Child, at the top of her voice |

---

## 7. How the voices get made

- **In the take, by the video model, from this bible**, as on the author's other film: the speaker's Voice DNA in the prompt's VOICE DNA block, the exact words in [DIALOGUE] with their time and what they come through, each phrase once. This holds for the voices whose mouths are never seen as much as for Daniel and the Mother. Nothing is recorded with a separate voice tool and laid in afterwards unless the author says so.
- **Designed, never cloned.** No real person's voice.
- **Daniel is one man over four clips** (F, G, H, I). The same paragraph in each; where the tool takes an audio reference, his voice from F is given to G, H and I.
- **Two men in one clip** (F: Daniel close, the Detective on the loudspeaker). A paragraph of words does not set pitch, and two voices of one sex tend to come back as one. The loudspeaker separates them; measure both on the take.
- **The Child's song.** Two takes from a music model (ElevenLabs) are set aside: the author, 30 November, **"The song doesn't work"**. The author's next step: **"We can test with 4s on magi to see if she can sing"**: one 4-second take on MAGI-2 of the Girl singing one phrase (`prompts/tests/T01_girl-sings.md`). Where her five sung and whispered parts are generated is decided after that test is heard.
- **Every take is checked before it is judged as picture:** its words transcribed by more than one model, each voice's pitch measured, and anything added, repeated or missing reported plainly.

---

## 8. What this changes in the clips

| Clip | Was | Becomes |
| --- | --- | --- |
| D | "No word from the press can be made out"; the shouts and the question laid in the edit | The Press (L01) and the Reporter (L02) are spoken in the take |
| F | The Detective's loudspeaker line laid in the edit | L07 is spoken in the take, from behind the camera |
| G | Anna's two lines laid in the edit | L08 and L10 are spoken in the take, from his phone |
| H | Anna's two lines laid in the edit | L15 and L17 are spoken in the take, from his phone |
| J | The Detective's television line laid in the edit | L20 is spoken in the take, from the television |
| K | Anna's line from the snow laid in the edit | L22 is spoken in the take, from the phone in the snow |
| G, H, I, K, L | The Child's parts laid in the edit | Decided after the MAGI test |
| A, B, C, E | No change | Nobody is heard in A, B and C; the Mother's lines were always in E |
