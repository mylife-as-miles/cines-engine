# Episode 02: the shot plan (director)

The board in words: for each script row, what the picture does and which kit pieces do it. The script's own
"PICTURE / SOUND" column is the authority; this file settles what it leaves open, so five act pages make one film.
Lines are `audio/vo/script.json` ids; "hold" is the silence after a line (`EP.hold(id)`), where picture and sound play
without narration. An act director may split or merge shots inside a row; the events, their order and what they hang
on do not change. Timing: every event hangs on the word named here.

## Continuity (all acts)
- **The bedroom master** is one camera: the wide of `bedroom`. Every bedroom shot is that master or a push on it
  (`cams`), so the chair, the bed, the blind and the bedside table never swap sides. "The original bedroom angle"
  (row 35) is the master exactly as it first appears in row 2.
- **Nora** sits on the chair facing the phone on its stand until row 35, when she moves the phone to the pillow and
  sits on the bed beside it. She is alone in every bedroom shot: the class appears as desks, never as children in her
  room, until row 10 ("bring your old audience with you"), where the children sit at the desks for that one row.
- **The Relief Machine** first appears in row 11, on the bedside table, and stays there in every later bedroom shot
  (small, within her reach). Its close shots are in `machineSpace`. It never touches Nora. Its motor is heard only
  after a delete (row 10) and never in rows 32-34.
- **The phone** shows the recorder while she records and plays back, the message screen when Ellie is the subject.
  Words on it are read only in close shots.
- **Two taps** are always the same rhythm (Sound sets the spacing; picture takes it from `EP` once Sound publishes
  it: until then two taps 0.32 s apart): Ellie's thumb, the heel on the slats, the count-in.
- **Screen direction**: the past enters from the side of the room away from the bed (the desks slide in from there
  and leave under the bed). Tickets always travel from the machine towards the person.
- **No dissolves.** Cuts and match cuts only. A match cut holds the matched shape in the same place and size for the
  last drawing of one shot and the first of the next.
- No row is one frozen drawing: something small lives in every shot (the fan, a breath, the record dot, a drift).

## Act 1 (rows 1-7)
| Row | Line | Picture |
|---|---|---|
| 1 | head, `N01a` to "in public." | Black, then the record light alone (`recLight`), large, steady, in a night field. |
| 1 | `N01a` "When she was twelve" | **Match cut**: the light is the red button on a slate uniform (`nora12`'s `button`, same place and size). Pull back, on 2s: Nora at twelve at the front of the classroom, the class at their desks. |
| 1 | hold after `N01a` (3.8 s) | She sings the six notes (3.33 s; `EP.SONG`): a mouth shape on each syllable. On "me" one child laughs: the boy in the second row. She stops, mouth open. |
| 1 | `N01b` "Someone laughed." | Close on her face at twelve (`noraFace` 12), stopped on the "me" mouth. Nothing else moves. |
| 2 | `N02a` | **Match cut** on the mouth: `noraFace` 28, same place and size. Then cut to the bedroom, medium: Nora at 28 on the chair, the phone on its stand, the recorder's red dot. |
| 2 | hold after `N02a` (3.8 s) | She sings the same six notes. On "me" the same laugh. She stops; her eyes go to the room behind her. |
| 2 | `N02b` | "She reaches the exact same note. And hears that laugh again." stay on her. "The room is empty.": cut to the wide master. One chair. One person. |
| 3 | `N03` | Medium from the master: she holds the phone, her thumb over the bin icon. On "sixteen years ago" a school desk slides into the empty floor behind her and stops. On "for you today?" the close-up: thumb over the bin (`noraHand` round `phone` recorder, stopped). No title card. The fan ticks. |
| 4 | `N04` | "Cut back two minutes": the phone, close, message screen: `ELLIE • little sister`, one voice-message bubble. On "nine days" her thumb comes to the play mark; on "has been this." it presses. |
| 4 | hold after `N04` (3.0 s) | Ellie's kitchen: Ellie with the baby on her shoulder; her thumb taps the phone twice; the baby, very awake, cries. Cut back to Nora's phone as she pauses it: the bubble stops part-way. |
| 5 | `N05` to "to sleep." | The message screen: the text bubble `Still awake? Can you send the boat song?`. |
| 5 | `N05` "Nora plays back her first attempt. Listen carefully." + hold (3.0 s) | The bedroom, medium: phone in her hand, recorder screen; she presses play on "plays back". In the hold the trace runs under a playhead for "car-ry me" (1.78 s): a bus light crosses the blind, the fan ticks, she breathes. No laugh; she waits for it. |
| 6 | `N06` | The paper waveform (`wavePaper`), tracked left to right. "the bus going past": a tiny bus crosses a peak. "the fan doing that thing": the next peak becomes a wobbling fan blade. "the exact spot where somebody laughed": the track reaches the flat stretch and stops. "didn't pick it up.": hold on flat paper. |
| 7 | `N07a` | The master: the single desk becomes a classroom's worth of desks behind her (they slide in row by row on "the boy in the second row"). Then the close-up `gapSmile`, alone on moss, on "the gap between the front teeth". Hold it through "if you paid her." |
| 7 | `N07b` | **Match cut**: the gap is the space between two slats of her blind (`slatGap`). Pull back from the blind to the master with the desks, on "a room like this?". |

## Act 2 (rows 8-12)
| Row | Line | Picture |
|---|---|---|
| 8 | `N08` | A spool of recording tape (`tape`) unwinds across the bedroom floor; the camera follows it backwards to the small desk. On "Sigmund Freud" a book stands on the desk: `SIGMUND FREUD • PSYCHOANALYSIS`. On "a very small desk." a close shot of the desk and the book, on moss. |
| 9 | `N09a` | Cream. On "twenty-two people" the 22 outlines arrive in a count the eye can follow. Source card A. |
| 9 | `N09b` | "a distressing image that kept coming back": one pencilled self-portrait card, unchanged, while three plain rooms change behind it. "Most of those images": the word `most`. Hold. |
| 10 | `N10a` | The master: the desks behind her, and for this row the class sitting at them, looking at her back. |
| 10 | `N10b` + hold (1.5 s) | Medium on Nora, the children gone, the desks still there: thumb over `DELETE`. In the hold: the tap; the desks retract under the bed; **her shoulders drop**; a motor starts (cue). |
| 11 | `N11` "There. Her shoulders drop a good two inches." | The master, wide: replay nothing; simply hold on her lowered shoulders, with the empty floor where the desks were. On "two inches" a small pencil tick beside her shoulder marks the old height (a plain mark, no numbers). |
| 11 | `N11` "If we only ask..." | Cut on the first tooth of the brass gear (`gear`, large). Then `machineSpace`: the deleted trace (`wavePaper`) feeds into the printer; a ticket prints. On "two seconds ago." the bedroom, medium: the machine on the bedside table, its arm offering the ticket; she takes it with her thumb over the print. |
| 12 | `N12a` | The desk, close: a second book slides in beside the first: `ALFRED ADLER • TELEOLOGY`, landing on "teleology." |
| 12 | `N12b` | The classroom, the boy's desk in the second row: on "do for Nora right now?" a sealed envelope marked `TAKE 1` sits just out of his reach; on "impossible for anybody to laugh" it drops into a box; on "that take." the latch closes. Nobody reaches for it. |

## Act 3 (rows 13-21)
| Row | Line | Picture |
|---|---|---|
| 13 | `N13` | `machineSpace`: on "this little machine" the printer swivels to face us. On "sing the next note" it steps out of frame and the six note marks (`sixNotes`) stand alone on forest, the seventh slot empty. |
| 13 | hold after `N13` (4.8 s) | A dot crosses the six notes, one per syllable (3.33 s). It reaches the empty seventh slot and waits there for one full second. Nothing else moves. |
| 14 | `N14` + hold (1.5 s) | On "off the hook." the machine slides a ticket towards us. In the hold it turns face up: `RELIEF`. |
| 15 | `N15a` | "Reveal the casing": the machine with its casing open: tension winds up (`casing`), a tap (her thumb on the phone, a small inset at the frame edge), release. Once more on "when she deletes a take", the thumb moving earlier, before the tension is full. |
| 15 | `N15b` | The ticket, close: `NEGATIVE REINFORCEMENT` set along its edge, letter by letter, landing on the words. |
| 16 | `N16` | The machine rotates slowly ("Welcome to the Relief Machine"). "There's no coin slot.": its plain side. "what, exactly, is she paying with?": the inspection hatch opens on one square button. The motor becomes a lab tone (cue). Push in on the button. |
| 17 | `N17` + hold (1.3 s) | Cream (through the button: a cut on the push). One coloured square lights on "this square". The lab button on "A button can stop it." In the hold: the button, alone, for a second. |
| 18 | `N18` | "You do.": the button goes down. "No shock.": the square goes dark, nothing happens. "Did the button save you? Or was the shock never coming?": two identical screens turn round; one has a loose cable; they turn back and look the same. |
| 19 | `N19` | Source card B, with room for the five names as they are read. "which coloured squares predicted a shock": the squares, then one (burnt) followed, repeated in two rows. |
| 20 | `N20` | "One group could still press the button.": top row, a finger presses. "The other couldn't.": lower row, the square comes and goes on its own. No shock mark in either row. |
| 21 | `N21` | "nobody had a button.": the button is removed. Hold on the square through "Who still expected a shock?". "The people who'd been able to press it.": a shock mark in the top row's thought bubble. "The others had seen what happened when they did nothing.": an empty bubble below. Last drawing: the square begins to fold (it completes in Act 4). |

## Act 4 (rows 22-31)
| Row | Line | Picture |
|---|---|---|
| 22 | `N22` | The fold completes: the square is the phone's `DELETE` (recorder, close). "an impeccable track record": the machine stamps a seal on her ticket. "nobody has ever laughed at a recording she's deleted.": the price prints under the seal: `One chance to find out.` The bedroom, medium: she pockets the ticket without looking. |
| 23 | `N23a` + hold (3.2 s) | The six notes again on forest; the dot sets off. On "me" (2.5 s in) the seal stamp comes down on the figure and cuts it off. |
| 23 | `N23b` | "You've been here for five minutes.": the stamped figure, held. "Have you heard the next note?": the ticket flips to its back: a choir photograph with a gap in the second row. |
| 24 | `N24a` | Daytime Nora, standing. "turned down solos": a solo invitation is held out; she steps aside; a ticket slips in between her and it. "design their posters": the choir poster; she steps aside; another ticket. |
| 24 | `N24b` | The birthday kitchen: the family round the cake, singing; she steps aside, camera up; a third ticket. "hold the camera": flip through three birthdays (three variations of the same group, a cut each). |
| 25 | `N25` | "somebody hands her the camera": a hand reaches in with the camera before she has moved. "She hasn't even asked.": she takes it. "that's a relief, too.": her relieved smile, held a beat too long. Then pull out: the tickets, upright, are bars across the room. |
| 26 | `N26` | The bars do not move. Behind them and Nora: "avoidance can protect you.": the laughing class; "one small design flaw": the birthday kitchen; "It works in every room.": the empty bedroom. Her feet and the bars' feet sit on each floor (`floorY`). |
| 27 | `N27` | "feel calm to sing?": the recorder, close: her pulse flashes on it. "Let's ask a karaoke machine.": `machineSpace`: the Relief Machine shuffles aside (one squeak, a cue) and the karaoke console stands beside it. |
| 28 | `N28a` | Cream: source card D; the console's score display opens: the 0-100% axis. |
| 28 | `N28b` + hold (2.0 s) | Each bar's label as its group is named: `EXCITED`, `ANXIOUS`, `NO STATEMENT` (the bars stand in the chart's order: excited, no statement, anxious). On "the highest average score" the three bars rise to `80.52%`, `69.27%`, `52.98%`; `113 students · one song · one study`. The hold: nothing moves but a slow drift; let it be read. |
| 28 | `N28c` | "Did they feel less anxious?": the display closes. |
| 29 | `N29` | The question stays: How anxious did you feel? "no clear difference": `No clear difference in reported anxiety`. "A slightly awkward finding for a machine selling relief.": `machineSpace`: the sales arm, holding out a ticket, lowers it and tucks it under the counter. |
| 30 | `N30` + hold (1.5 s) | The phone's `draft` screen (ours, not Nora's): ruled lines, a cursor pulsing beside `SEND`. "when you close it?": the draft closes. In the hold: the machine offers its ticket to us. |
| 31 | `N31` | The message screen, close: the space for a reply, empty. On "keep closing it?" Nora's thumb goes to Ellie's message. |
| 31 | hold after `N31` (2.0 s; the act ends half-way through it) | She replays it: two taps (the bubble's trace shows them). The act's last drawing is the second tap. |

## Act 5 (rows 32-36 and the final take)
| Row | Line | Picture |
|---|---|---|
| 32 | from the cut | **Match cut** from the tap: the bunk-bed room, close under the slats: a small heel resting against wood. |
| 32 | `N32a` + hold (1.1 s) | The bunk room, wide: Ellie at six in the bottom bunk, one foot up against the slats; Nora at ten asleep above. In the hold: the heel knocks twice; Nora rolls over, smiling into her pillow. |
| 32 | `N32b` + hold (1.1 s) | "That was the play button.": stay. In the hold: two more knocks; Nora opens one eye. |
| 32 | `N32c` | "Occasionally, it was also the repeat button.": Ellie's kitchen tonight: Ellie taps the same rhythm on her phone, the baby on her shoulder. |
| 33 | `N33` | Nora's bedroom, medium: she lets it play. The message screen, close: the bubble plays past the cry to its end; on "carry me" the transcript line appears: `How does it end again?` On "That's all she remembers.": the baby's fingers, close; **match cut** to six-year-old Ellie's hand, the same place and size. |
| 34 | `N34` + hold (1.8 s) | "by the time Nora got to the next line": the little hand on the slat, slipping. "her little sister was asleep.": it slips off. In the hold: **match cut**: the same hand, grown, steadies the baby's head in the kitchen; then the bedroom master; one breath in both rooms. No motor. |
| 35 | `N35` | The original bedroom angle. "a smaller question": she takes the phone from the stand to her pillow and sits on the bed beside it. "one line for my sister?": the phone on the pillow, close: `ELLIE • little sister` and the red dot. The machine's arm rises. |
| 36 | `N36` | "no say in who laughed": her hand, shaking. "when that memory comes back": the master: the machine within reach, its arm up. "who hears the next note.": on her face; a small breath in. Before the take: two taps (Ellie's, from the phone) count her in. |
| take | `EP.take()`: `t0` "Lit" | She sings the whole line to the phone on the pillow, a mouth on each syllable. Medium, from the master. |
| take | `me` (+2.5 s) | The laugh. Her eyes flick; she does not stop. The arm extends and offers a ticket: `RELIEF`. |
| take | `home` (+3.33 s, 2.5 s long) | She sings "home" to its end. The arm waits. |
| take | `send` (+6.0 s) | She stops the recording; one thumb crosses the screen and presses `SEND` (close). |
| take | `ticket` (+9.0 s) | Hold on the offered ticket. The arm waits. Nobody takes it. The fan ticks. |
| take | `wordmark` (+14.0 s) to `end` (+16.0 s) | Cut to `BRAIN DOSE` (`BDR.wordmark`) on paper. No animation. No applause. |
