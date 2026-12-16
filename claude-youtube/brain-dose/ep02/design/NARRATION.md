# Episode 02 narration: the director's spec

The author's go for the paid recording was given on 16 December 2026 ("record the narration").
Voice, model, request shape and checks are Episode 01's and the Shorts': `gemini-3.8-flash-tts`, voice
`voice_6hu17124neiz` (Quiet Essayist), through `pop-test/tools/vo.py` and the helpers in `ep01/tools/vo_ep01.py`
and `ep01-shorts/tools/vo_shorts.py` (import them; do not copy or edit them). The voice must match Episode 01's picks
(`ep01/audio/vo/check.json` holds the reference: pitch, timbre, rate).

## Text
The recording copy, pages 10-11, verbatim: 973 words. Not one word changed. Numbers are already spelled out.

## Lines
- One line per script row (36 narrated rows; the time column on pages 1-7 gives each row's window). Line ids `N01`...`N36`
  by row, with a letter where a row is split (`N01a`, `N01b`).
- Split a row only (a) where a hold in the table below falls inside it, or (b) at a sentence break when the row is longer
  than about 32 words. Keep a question and its answer in one line when they are in the same row. Aim for 44-50 lines.
- Three takes a line in the first round. Retake round capped at 12 lines x 3. Budget = lines x 3 + 36, enforced against
  the ledger (`audio/vo/takes/requests.jsonl`), each request sent once.

## Read
Page 8: "a calm, dry baritone at about 150 words per minute between pauses." Episode 01's picks measure 146 wpm in-line,
so the same reading. Rows 03:02-03:24 ("Let's see if I can get this little machine to work for you ... Actually, you're
off the hook."): perfectly sincere, no wink. Questions: Episode 01's settled question style. Lines that name a term
(teleology, negative reinforcement, avoidance learning): low and even. Quoted speech ("Oh, thank God", "I am excited",
"Can I sing one line for my sister?") is read plainly, never acted as a character.
Names must be right: Hackmann (HACK-man), Freda McManus, Lovibond (LUV-ih-bond), Minard, Menzies (MEN-zeez),
Stefan Hofmann, Aleena Hay (uh-LEE-nuh), Adler (AD-ler), teleology, Alison Wood Brooks.

## Holds (silence in the narration track; picture and sound fill them)
| After the words | Hold | What happens in it |
|---|---|---|
| (head, before the first word) | 1.00 s | the record light |
| "...in front of her classmates." | 3.80 s | Nora at twelve sings six notes (3.33 s); a child laughs on "me" |
| "...in an empty bedroom." | 3.80 s | Nora at 28 sings six notes; the same laugh on "me" |
| "...on the subject has been this." | 3.00 s | two taps, then the baby |
| "Listen carefully." | 3.00 s | playback of "car-ry me": fan, bus, breath, no laugh |
| "...when she presses delete." | 1.50 s | the tap; her shoulders drop |
| "Wherever you are." | 4.80 s | six notes over 3.33 s, then one full second of nothing |
| "Actually, you're off the hook." | 1.50 s | the ticket slides out: RELIEF |
| "Do you press it?" | 1.30 s | one second on the button |
| "...without ever having to be right." | 3.20 s | the six notes again, cut off on "me" by the stamp |
| "...the highest average score." | 2.00 s | the viewer reads the three scores |
| "What gets easier when you close it?" | 1.50 s | a breath; the machine offers its ticket |
| "...if you keep closing it?" | 2.00 s | two taps break the silence |
| "...and knock twice." | 1.10 s | two taps |
| "That was the play button." | 1.10 s | two more taps |
| "...her little sister was asleep." | 1.80 s | the two rooms share a breath |
| "...who hears the next note." | tail 1.50 s | the narration ends; the final take (16 s, no narration) is the director's |

Everywhere else: 0.55 s between lines of the same row, about 1.10 s between rows (Episode 01's figures), sentence breaks
inside a take 0.45-0.70 s. Cuts at zero crossings with 5 ms fades, silence only, as before.

## Length
The narration track should end (last word) at about 8:05 so that the film is 8:23 with the 16-second final take and
wordmark. Reach it by scaling the between-row gap only, within 0.85-1.40 s; never by touching a hold in the table or the
speech. Report where it lands. "You've been here for five minutes" must start between 5:00 and 5:15: report it.

## Deliver
`audio/vo/script.json`, `audio/vo/takes/`, `audio/vo/check.json`, `audio/vo/vo.wav` (48 kHz, 24-bit, mono),
`audio/vo/words.json` (every word with t0, t1, line, row), `audio/vo/lines.json` (each line's start, end, the hold
after it and the row's scripted time), and `audio/README.md` (what was done, the request count, anything not right).
A table in the report: per row, scripted start, actual start, difference.

## Accept
Whisper hears all 973 words with no errors on the assembled track (name spellings that sound the same are not errors).
Every picked take within the Episode 01 voice's pitch and timbre limits. No line outside 125-170 wpm unless it is a
short question or a hook, and say which. Every hold in the table exact to 10 ms.
