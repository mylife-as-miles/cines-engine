# The graphic language: one world, one thread

Asked for by the author on 1 January 2027 after watching the finished parts: "you're no longer creative on how you present the whole stuff ... You show some footage
inside the television, you show some footage in some way ... you even create the motion graphic for her, like in a card format ... Whereby those motion graphics want
to make it unified and make it better and great." Studied for it: our own Hunt film, Cinetic 3.1, and the three films in the author's inspiration folder.

## What the three reference films have in common
- **A world that never changes its rules.** Every clip, page, map and photograph lives in one designed space; the camera travels between them. Ours were rooms, one after another.
- **Real material is never simply shown full frame.** It plays on a screen, lies as a card, hangs in a browser window, grows out of a map.
- **One line leads from thing to thing** (a timeline, a route, a link), and the eye follows it through the cut.
- **The picture changes its kind every few seconds**: a 3D room, a page, a face, a number, a map.

Not taken: their logos, their labels and source lines, their mannequins, red danger colours, anything that looks like the television programme.

## Serious first
The author, the same evening, while these scenes were being filmed: "don't make it too much on everything. It should still be serious. It should be a serious dark stuff too,
that feels dark and also lively to this too ... since it's a crime channel." So everything below is held back: one idea at a time; the ground is nearly black with a deep colour
in it, and the recording is the light; (this darker ground waits for the author's yes: `DARK=1`); type at two thirds of its first size; the thread is thin; no swinging pictures, no number wheels, no sound for every move.
What lives is the recording itself, its light on the dark, smoke that hardly moves, and a slow camera. Brightness of a picture: 24 to 75 on average.

## The rules here
1. **Cards.** Every real thing is a flat card with a thickness and a shadow, in one space (`gfx/story/kit.py`). Recordings are cropped and placed, never graded, redrawn or slowed.
   A frozen picture is the recording's own.
2. **The ground is a dark cloth with a deep colour,** lit by whatever plays on the card in front of it. Blue: the night and the police. Cold green: his planning, his interview.
   Deep green: the court. Amber: Maria and those who waited for her.
3. **The thread.** One gold thread runs through the film. It comes out from behind a recording and carries its voice; it is the journey on Maria's card, it ties two cups,
   it holds the camera's pictures, it joins two times, it goes to her father's empty chair. **Gold is hers and theirs: while he speaks the thread turns cold.**
4. **Words only when they are said,** each at the moment it is heard. Running words light and small (54), the one phrase that matters heavier and a little larger (75 to 120), his words in a quiet cold colour.
   Archivo. No labels, no sources, no names nobody has spoken, except Maria's surname on her card.
5. **Maria's photograph**: whole, with its white border, straight, full colour, the camera only comes closer. Never on a tilted card, never beside him.
6. **A number that is a picture**: "3.35" opens into the ward, "3.42" into the arrest. Twice in the film, no more.
7. **Two cameras, two cards**: where the recording has two views of one minute, both stand in the space and the camera goes between them.

Two looks stay as they were: the record's own pages (serif, lamp, oak) and the board with pins. They are objects in the same story, and the thread on the board is the same thread.

## The scenes
| Scene (`gfx/story`) | Row | What happens |
| --- | --- | --- |
| half_past | 0.01 | 3.35 is a window on the ward, then the ward |
| no_idea | 0.04 | The landing becomes a card, he sits on the card beside it |
| check_out | 0.06 | The officer's own voice |
| maria | 1.01 | Her card, and the journey from Romania |
| sisters | 1.02 | The thread ties one cup to the other |
| the_night_she_died | 1.03 | Real headlines cover her kitchen; the same word is marked in all of them; the thread clears them away |
| better_life, her_father | 1.04, 1.05 | Words over the finished rooms |
| locker | 2.08 | The yard's camera; three of its moments hung on the thread |
| tape | 2.24b (new) | "Why would you bring tape with you?" |
| attacked | 2.25, 2.26 | Two cameras, one minute |
| under_arrest | 3.17 to 3.19 | Two times on one thread; seven minutes; 3.42 opens into the arrest |
| no_comment | 4.03 | The interview on a screen in a dark room |
| stand_up, life, take_down | 4.10 | The sentence by the judge himself |
| nightmare | 4.09 (new) | The judge on what Maria walked into |
| the_rest_of_their_lives | 4.13b (new) | The detective, for the people who waited |

`scenes.py still NAME SECOND out.png` draws one picture, `scenes.py film NAME` the whole scene. `edit/sofar.py` joins them with the finished shots and makes the sound.
Word times come from a speech recogniser and were set by hand where it misheard; the words follow what is said and the broadcaster's own subtitles.
