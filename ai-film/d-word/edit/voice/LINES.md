# THE D-WORD: line inventory for the voice pass

Every line spoken in takes 1-14, in order, with its measured place in the take (`lines.json` beside this file holds the same with full notes). One reference voice per character, as the author chose: Stan take 1, Karen take 4, Chaz and Ron take 5, Piper take 6, Gary take 7, the announcer take 3. A line in its character's reference take is kept; every other line is to be re-spoken in that voice and laid back over exactly its `start`-`end` span.

## Counts

- Lines spoken in the takes: **57** (the voice bible's L05-L62; L22 was merged into L20 by the author; L01-L04, the proposed take-1 lines, are not spoken in any take: take 1 has Stan's line only).
- Kept (in the reference take): **15**. To re-speak: **42**, **54.13 s** of speech in all.
- One extra, not counted: Stan's forced laugh in take 5 (X01, 3.50 s), a laugh rather than words; whether it is re-made in take 1's voice is the author's call.

| Character | Reference take | Lines | Kept | To re-speak | Seconds to re-speak | Takes with lines to re-speak |
| --- | --- | --- | --- | --- | --- | --- |
| Stan | K01 | 24 | 1 | 23 | 23.15 | K02, K04, K05, K06, K07, K08, K10, K11, K13, K14 |
| Karen | K04 | 9 | 1 | 8 | 10.13 | K08, K09, K13, K14 |
| Chaz | K05 | 9 | 2 | 7 | 10.43 | K02, K03, K11, K13 |
| Ron | K05 | 3 | 2 | 1 | 0.75 | K11 |
| Piper | K06 | 3 | 3 | 0 | 0.00 | - |
| Gary | K07 | 6 | 4 | 2 | 3.89 | K03 |
| Announcer | K03 | 3 | 2 | 1 | 5.78 | K13 |
| **All** | | **57** | **15** | **42** | **54.13** | |

Per take, lines to re-speak: K01 0 · K02 5 · K03 3 · K04 1 · K05 4 · K06 2 · K07 3 · K08 8 · K09 1 · K10 1 · K11 5 · K13 4 · K14 5.

## The lines

Times are seconds within the take. **Keep** = the reference take's own voice stays; **Re-speak** = to be re-spoken. PA = the announcer, heard through the ceiling speakers (re-spoken lines go through `tools/pa_voice.py` again).

| # | Take | Who | Start | End | Dur | Line | Voice | Delivery in the take | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L05 | K01 | Stan | 26.23 | 29.66 | 3.43 | Another beautiful day in the worst place imaginable. | Keep | flat, unhurried deadpan, low and quiet, a weather report; falls away at the end | The only clear words in the take (the chatter is indistinct). Measured on K01_cel.mp4; K01_cel_v2.mp4 (the chatter fix) leaves this line untouched. |
| L06 | K02 | Chaz | 1.07 | 2.15 | 1.08 | Morning, sunshine. | Re-speak | bright, teasing greeting, easy pace, full voice | K02_cel.mp4 is a splice (MAGI-2 cuts at 9.125-14.625 and 25.33-30.0 s) but all five lines are in take 2's own sound, untouched by the splices. |
| L07 | K02 | Stan | 2.72 | 4.33 | 1.61 | I hope your children disappoint you. | Re-speak | flat, quick monotone, not looking up; level all through | Follows Chaz with 0.57 s between. |
| L08 | K02 | Chaz | 5.62 | 6.48 | 0.86 | I don't have children. | Re-speak | amused and unbothered, quick and light |  |
| L09 | K02 | Stan | 7.90 | 8.83 | 0.93 | Plenty of time, then. | Re-speak | dead flat and quick | The floor's chatter starts under the next cut at about 9.2 s, after the line. |
| L10 | K02 | Chaz | 18.52 | 21.57 | 3.05 | Congratulations, dude. You're officially better than us at being miserable. | Re-speak | delighted, fast and loud, sing-song, dropping on 'miserable' | The laugh follows from about 25.3 s (not a line). |
| L11 | K03 | Gary | 6.46 | 8.55 | 2.09 | That's statistically impossible. | Re-speak | precise and offended, crisp consonants; drops at the end | Starts at 6.46 s, earlier than the take log's 6.7 s: 'That's' is voiced at 6.47-6.56 s and Gary's mouth opens at about 6.4 s. Whisper small also writes a 'But' before it; Whisper base does not, and the sound has none (no extra word). |
| L12 | K03 | Chaz | 9.28 | 10.27 | 0.99 | Your girlfriend? | Re-speak | lazy, delighted tease, slow and drawn out, slightly rising | Over the partition. |
| L13 | K03 | Gary | 11.08 | 12.88 | 1.80 | The mortality rate, Chaz. | Re-speak | clipped and testy, mid pace; his voice climbs on 'Chaz' |  |
| L14 | K03 | Announcer | 15.58 | 21.59 | 6.01 | Due to an unprecedented decline in human fatalities, soul-processing operations have been temporarily suspended. | Keep, PA | calm, cheerful, hollow broadcast read, smooth and even, mid pace; falling close | PA. A broadband hit at 14.88 s, with its decay, comes before the voice (not speech). K03_cel.mp4 has pa_voice.py on 15.35-21.75 s, so its echoes and reverb run past this end. Reference take for the announcer: kept. |
| L15 | K03 | Announcer | 26.38 | 29.91 | 3.53 | We sincerely apologize for the continued survival of humanity. | Keep, PA | just as polite, smooth and even, mid pace; falling close | PA. Runs on over the last cut (Chaz and Ron, from 28.1 s) to near the take's end; pa_voice.py on 26.30-30.04 s in K03_cel.mp4, its reverb tail cut by the take's end. Reference take for the announcer: kept. |
| L16 | K04 | Karen | 13.22 | 15.48 | 2.26 | Extended break, everyone. Stay reachable. | Keep | brisk and clipped, pitched up to carry down the floor from the stair, phone at her ear | In her own cut, phone at her ear. Reference take for Karen: kept. |
| L17 | K04 | Stan | 17.97 | 20.29 | 2.32 | Finally. Some fucking peace. | Re-speak | slow, flat, almost content; quiet, a beat after 'Finally', falling | Not bleeped. The floor's cheering fades under it, then silence from about 20.4 s; Stan's breath at 22.45-23.9 s is not a line. |
| L18 | K05 | Stan | 4.14 | 4.75 | 0.61 | What's funny? | Re-speak | flat, not curious, short and level |  |
| L19 | K05 | Chaz | 6.18 | 7.88 | 1.70 | Nothing. Just this idiot. | Keep | giggling, light and quick, the words bubbling through the giggle | A closed-mouth giggle at about 5.4-5.6 s before it (Whisper writes 'Hmph.'); not part of the line. Reference take for Chaz: kept. |
| X01 | K05 | Stan | 12.34 | 15.84 | 3.50 | HA. HA. HA. HA. | Author's call (extra) | forced, too loud and too long, rhythmic and mirthless: about ten 'HA's 0.3 s apart, pitched up, loudest first and dying away | Not in the voice bible: the package's scripted forced laugh ('HA. HA. HA. HA.'), a laugh, not words. Bursts peak at 12.38, 12.65, 12.96, 13.32, 13.68, 14.10, 14.44, 14.72, 15.02 and 15.28 s, a breathy last one at 15.78 s; Ron's laugh tail runs under its start (to about 12.3 s). If Stan's take 5 lines are re-spoken in take 1's voice, this stays in take 5's Stan voice unless it is re-made too: the author's call, so it is not counted in the lines to re-speak. |
| L20 | K05 | Chaz | 16.25 | 17.45 | 1.20 | Dude, you're scaring me. | Keep | spooked and uneasy, mid pace, falling | Stan's 'What?' follows 0.32 s after. Reference take for Chaz: kept. |
| L21 | K05 | Stan | 17.77 | 18.09 | 0.32 | What? | Re-speak | flat and short, through a stiff smile | Whisper writes 'Me what?': Chaz's 'me' ends at 17.45 s; Stan's word alone is this span. Stan from out of the layout over Chaz's cut. |
| L23 | K05 | Ron | 18.88 | 19.97 | 1.09 | Are we getting fired? | Keep | worried but warm, fairly quick, rising at the end | Reference take for Ron: kept. |
| L24 | K05 | Stan | 20.54 | 21.85 | 1.31 | Why would you be getting fired? | Re-speak | flat, through the fixed grin, mid pace, falling | Through the grin he has held since the forced laugh. |
| L25 | K05 | Ron | 22.45 | 23.22 | 0.77 | You're laughing. | Keep | plain and warm, matter-of-fact, falling | Reference take for Ron: kept. |
| L26 | K05 | Stan | 25.44 | 26.27 | 0.83 | Fuck you both. | Re-speak | flat and unhurried, a weather report | Not bleeped. Their laughter bursts out from 26.6 s, after it. |
| L27 | K06 | Piper | 8.35 | 10.97 | 2.62 | Oh my God, she actually said that? | Keep | bright and breathless, scandalised and thrilled, a gasp in it; loud | Her 'that?' runs about 0.1 s over the cut into Stan's close-up (10.875 s). Her laugh and gasp come just before it. Reference take for Piper: kept. |
| L28 | K06 | Stan | 11.87 | 12.46 | 0.59 | Classic. | Re-speak | flat, knowing, dry, one beat | Straight after the tail of Piper's 'that?' and a breathy sound of hers (to about 11.86 s); her little gasp blip at 12.80 s follows. Both are hers, not part of the line. |
| L29 | K06 | Piper | 17.84 | 18.76 | 0.92 | Did you need something? | Keep | bright and polite, a little puzzled, quick, rising at the end | After a 5.3 s silence. Reference take for Piper: kept. |
| L30 | K06 | Stan | 20.77 | 21.06 | 0.29 | No. | Re-speak | flat, instant, firm | Alone in the silence. |
| L31 | K06 | Piper | 22.05 | 22.45 | 0.40 | Okay. | Keep | bright and happy, quick, rising | She goes straight back into the call and her laugh after it (squeal at about 23.2 s). Reference take for Piper: kept. |
| L32 | K07 | Stan | 4.27 | 4.77 | 0.50 | What's that? | Re-speak | flat, not curious, short |  |
| L33 | K07 | Gary | 5.86 | 9.04 | 3.18 | A historically accurate reconstruction of the Siege of Heaven. | Keep | precise and proud, quick, every consonant; falls at the end | 'accurate' is doubtful in the take: Whisper small and base write 'actual' (the take log leaves it to one listen at 6.4-7.1 s). Reference take for Gary: kept. |
| L34 | K07 | Stan | 12.70 | 13.79 | 1.09 | People do that for fun? | Re-speak | flat, genuinely asking, even, quick |  |
| L35 | K07 | Gary | 14.29 | 18.91 | 4.62 | People also watch reality television, Stan. Civilization has a broad spectrum. | Keep | precise, crushingly polite, quick; climbs a little on 'Stan', drops at the end | Whisper writes 'stand' for 'Stan' (the take log measured 'Stan.' as likelier). Reference take for Gary: kept. |
| L36 | K07 | Gary | 21.71 | 22.15 | 0.44 | Don't. | Keep | sharp, loud and pitched up, a snap | Off screen as his hand snatches the angel; an unvoiced burst at 22.44-22.54 s (Stan's hands) after it is not speech. Reference take for Gary: kept. |
| L37 | K07 | Stan | 23.11 | 24.08 | 0.97 | I wasn't going to— | Re-speak | flat but quick and a little startled, rising as it is cut off | Cut off at the cut (24.08 s), as written. |
| L38 | K07 | Gary | 24.96 | 25.28 | 0.32 | Don't. | Keep | flat and final, short, a little quieter than the first | Off screen as his hand sets the angel back; the angel's click at about 24.7 s just before it and a click at 25.35-25.45 s after it are not speech. Gary's pleased hum at 28.17-28.72 s is not a line. Reference take for Gary: kept. |
| L39 | K08 | Stan | 5.84 | 6.38 | 0.54 | Any updates? | Re-speak | flat, businesslike, quick |  |
| L40 | K08 | Karen | 6.95 | 7.22 | 0.27 | No. | Re-speak | instant, clipped, flat | Off her face (an insert of her back). |
| L41 | K08 | Stan | 8.16 | 9.12 | 0.96 | Anything that needs doing? | Re-speak | flat and quick |  |
| L42 | K08 | Karen | 10.19 | 10.51 | 0.32 | No. | Re-speak | instant, flat | Off her face (the insert again). |
| L43 | K08 | Stan | 11.37 | 12.20 | 0.83 | Any outstanding— | Re-speak | flat and quick, cut off on 'outstanding' | Cut off by Karen: Stan's voice (110-122 Hz) runs to 12.20 s and Karen's 'Stan.' (about 260 Hz) starts at 12.21 s with no gap, so the two spans touch. |
| L44 | K08 | Karen | 12.21 | 14.43 | 2.22 | Stan. Go enjoy yourself. | Re-speak | brisk, cutting in on 'Stan.', then a beat and a shoo: 'Go enjoy yourself.' | One line with a pause in it: 'Stan.' 12.21-12.55 s, then 'Go enjoy yourself.' about 13.47-14.43 s (the end takes in the final 'f'). Starts the instant Stan's 'outstanding' stops. |
| L45 | K08 | Stan | 15.74 | 16.96 | 1.22 | I am enjoying myself. | Re-speak | flat, sincere, even |  |
| L46 | K08 | Karen | 23.29 | 25.72 | 2.43 | Jesus Christ. That's depressing. | Re-speak | dry and flat, not unkind; slow, a pause between the two sentences | Not bleeped. After a silence of about 6.3 s (16.96-23.29 s). |
| L47 | K09 | Karen | 15.20 | 16.46 | 1.26 | No, I said the blue one. | Re-speak | brisk and impatient into the phone, quick, falling at the end | In her elevator cut, on the phone; the elevator's chime is earlier (13.7-14.3 s). |
| L48 | K10 | Stan | 24.66 | 25.32 | 0.66 | Never mind. | Re-speak | under his breath, mostly breath, quiet and quick | Off his face (over the Chaz screen); voiced in only a few frames. A phone click at 25.35 s just after it is not speech. |
| L49 | K11 | Chaz | 20.18 | 21.20 | 1.02 | Are you seriously working? | Re-speak | half-laughing tease, fast and high | A half-laugh of his at about 19.75-20.05 s comes before it (not a line). |
| L50 | K11 | Stan | 21.86 | 23.65 | 1.79 | Unlike some people, I have standards. | Re-speak | flat, even, superior; falls at the end |  |
| L51 | K11 | Chaz | 24.00 | 25.93 | 1.93 | Brother, we're in Hell. The standard is pretty low. | Re-speak | laid-back tease, quick, falling | Ron's line follows 0.22 s after. |
| L52 | K11 | Ron | 26.15 | 26.90 | 0.75 | We got noodles. | Re-speak | delighted, warm and bright, rising | Whisper adds 'Pretty low.' (the end of Chaz's line before). |
| L53 | K11 | Stan | 27.68 | 28.27 | 0.59 | Fascinating. | Re-speak | flat and dry, quick, not looking up | Stan's earlier contented 'ah' (16.75-16.95 s) is not a line. |
| L54 | K13 | Announcer | 4.95 | 10.73 | 5.78 | Mortality has officially resumed. Thank you for your patience during this unfortunate period of human prosperity. | Re-speak, PA | calm, cheerful, smooth broadcast read, even mid pace, perfectly polite | PA. Measured on K13_quickclean.mp4, the take before the PA treatment (pa_voice.py on 4.40-10.98 s in K13_cel.mp4, same timing). No chime before it in the raw take. Re-spoken, it goes through the same PA treatment. |
| L55 | K13 | Chaz | 11.04 | 12.54 | 1.50 | Oh, come on. | Re-speak | whining, slow, the 'on' drawn out into a groan | Proposed line (marked proposed in the voice bible; the take 13 log still waits on the author's word), spoken in the take. |
| L56 | K13 | Karen | 13.58 | 15.74 | 2.16 | Back to it! Intake's at one and climbing. | Re-speak | brisk orders, pitched up to carry, quick; falls at the end | Proposed line, spoken in the take. Whisper writes 'Intakes' (same sound). A clap at about 13.42 s before it. Runs on over the cut into Gary's printer cut (15.75 s). |
| L57 | K13 | Stan | 22.79 | 25.65 | 2.86 | Intake. Name, cause, and please stop crying. | Re-speak | dry and brisk into the phone, a list with small pauses; falls at the end | Proposed line, spoken in the take. Into the desk phone. |
| L58 | K14 | Stan | 5.67 | 6.04 | 0.37 | Karen? | Re-speak | plain, short, a slight rise | Whisper writes 'Karen.'; the pitch rises slightly at the end. |
| L59 | K14 | Karen | 8.04 | 8.40 | 0.36 | Hmm? | Re-speak | absent, still typing, rising |  |
| L60 | K14 | Stan | 12.84 | 14.31 | 1.47 | Has anyone ever retired from here? | Re-speak | plain and even, fairly quick; falls at the end |  |
| L61 | K14 | Karen | 15.72 | 16.83 | 1.11 | Why would anyone do that? | Re-speak | flat, quick, still typing; falls at the end |  |
| L62 | K14 | Stan | 19.96 | 20.45 | 0.49 | I don't know. | Re-speak | flat and quick, a little quieter than his other lines here | K14_cel.mp4 has 29.875 s of picture and 29.95 s of sound, in sync with K14_quickclean.mp4. |

## For the re-speak and lay-back

- **Touching or close voices.** L43/L44: Stan's cut-off "outstanding" runs to 12.20 s and Karen's "Stan." starts at
  12.21 s, with no gap between them (both are re-spoken, so they can be laid in one after the other). L20/L21: Stan's
  "What?" comes 0.32 s after Chaz's line (Chaz is kept). L51/L52: 0.22 s between Chaz (re-spoken) and Ron (re-spoken).
  L27 runs about 0.1 s over the cut into Stan's close-up, and L56 runs over the cut into Gary's printer cut: the sound
  carries on over the cut as it is.
- **Pauses inside a line.** L44 ("Stan." 12.21-12.55 s, then "Go enjoy yourself." from about 13.47 s) and L46 (a pause
  between "Jesus Christ." and "That's depressing.") keep their pause; L57 is said as a list with small pauses.
- **The announcer.** L14 and L15 (take 3, kept) and L54 (take 13, to re-speak) were measured on the takes before the PA
  treatment (`K03_cel_before-pa.mp4`, `K13_quickclean.mp4`; both in sync with the `_cel` files, 0 ms). The `_cel` files
  carry `pa_voice.py`, whose echoes and reverb run on past each line's end; a re-spoken L54 goes through it again.
- **Proposed lines.** L55, L56 and L57 (take 13) are marked "proposed" in the voice bible and the take-13 log still waits
  on the author's word, but the take speaks them word for word, so they are listed.
- **Doubtful words.** L33: "accurate" may be said "actual" in the take (Whisper small and base both write "actual"); the
  re-speak uses the bible's "accurate". L35: Whisper writes "stand" for "Stan". L14 "soul-processing" is heard as
  "sole processing" (same sound). Every other line transcribes word for word (Whisper small on each line's window).
- **The later files.** The edit's newer versions of the takes keep exactly this sound at every line (checked sample for
  sample: `K01_cel_v2`, `K04_cel_v3`, `K06_cel_v2`, `K08_cel_v2`, `K09_cel_v2` identical; `K07_cel_v2` within the
  re-encode, 0.4-0.8 % RMS), so these times hold for them too.

## Heard in the takes and not listed as lines

None of these is a clear line by a main character; they stay in the takes' own sound.

- **Stan's forced laugh** (K05, 12.34-15.84 s): listed as the extra X01, not counted (above).
- **Stan's "ah"** (K11, 16.75-16.95 s): a contented sigh as he settles in, in sync with his mouth.
- **Gary's hums** (K07, 28.17-28.72 s, the pleased two-note hum; K09, 18.0-20.3 s): no words.
- **K01's chatter:** Ron and Chaz's "Yeah!" (11.50-11.80 s, the start of their laugh) and Piper's half-words (13.54-15.44
  s, "I'm sorry, we're ... chachers"), the clerk's shout at the elevator (19.46-20.30 s): chatter the package wanted
  indistinct; `tools/fix_k01_chatter.py` muffles them in `K01_cel_v2.mp4`.
- **K04:** Piper's phone chatter (8.0-10.5 s), indistinct.
- **K06:** the phone's voice under Piper's laugh (1.0-4.2 s, half-clear: "I know ... say her, we('d) never call you for
  ..."): the caller, not a character.
- **K09:** Chaz and Ron's bickering as they pass (4.1-7.1 s), indistinct; and as they run into the elevator over Piper's
  laughter, about 11.5-12.3 s, both Whisper sizes write "Hey, (hey,) guy, do it!" (a high voice, 270-400 Hz, with no
  single speaker on screen): possible words, not clear enough to call a line. One listen settles it.
- **K13:** Gary's grumble at the copier (Whisper: "MMM!", about 16.6-17.2 s) and Piper's bright goodbye as she ends her
  call (17.41-17.75 s; Whisper small "Ayo!", base "I.O."): no clear words, as the package asked.
- **Laughter, giggles and cheering** (Chaz, Ron, Piper and the floor) in several takes, and Whisper's usual inventions
  on near-silence ("Thank you for watching" and the like), which nobody says.

## How the times were measured

Each line's place was first taken from the take logs (`prompts/K0N_*.md`, "CapCut take 1") or, for takes 2, 13 and 14,
from a Whisper small pass over the take (12 s windows). Then for every line Whisper small (`openai/whisper-small`, word
timestamps, a window of 12 s or less round the line, `max_new_tokens` 64, torch on 2 threads) checked the words and
placed them, and Whisper base checked the doubtful spots. The edges were then set on the voice itself, frame by frame
(10 ms): the speech-band level (90 Hz-5 kHz), the high band (2.5-7.5 kHz, for the s, f, t and ch at the edges) and the
voicing and pitch, against the take's own floor just before and after the line, and every line was looked at on a
spectrogram with these curves and corrected by hand where the automatic edge took in a neighbour's breath, a laugh or a
click. `start` is the first sound of the first word, `end` the last of the last word (a final s, f or t included),
to about ±0.05 s. The delivery is described from the measured pace, level and pitch, the package's direction and the
take log; it is not from a listen.

## Check

**Independent check, 2 December (measured, not heard).** Coverage and text pass: every voice-bible line L05-L62 is here (L22 merged into L20), word for word, with the right character, take and keep or re-speak flag, and the counts (57 lines, 42 to re-speak, 54.13 s) add up. L01-L04 are not spoken in any take: Whisper small over all fourteen takes in 12 s windows, and again in 6 s windows over the Demucs voice stems of takes 1, 2, 4, 5, 6, 8, 9, 10, 12 and 14 (where laughter or silence threw the long windows), finds none of their words. Fourteen lines were spot-checked against Whisper small's word timestamps and the take's speech-band (90 Hz-5 kHz) and 3-9 kHz levels in 10 ms frames: L07, L11, L12, L14, L17, L21, L28, L39, L44, L48, L52, L54, L58 and L60, plus the ends of L13, L32, L45, L50 and L61. Most edges agree with the sound to within 0.03 s, including the disputed starts of L11 (6.46 s), L14 (15.58 s) and L28 (11.87 s; the pitched sound at 11.78-11.86 s, about 400 Hz, is Piper's). Two re-spoken lines end too early. **L39** "Any updates?" ends at about 6.56 s, not 6.38 s: the final "s" runs 6.40-6.56 s at -31 dBFS in 3-9 kHz, all of it in the voice stem. **L21** "What?" very likely ends at about 18.30 s, not 18.09 s: after a 30 ms closure comes a 0.18 s unvoiced burst, all of it in the voice stem, which is most likely the released "t". With the spans as they stand, `tools/voice_bed.py` leaves both old sounds in the bed (checked: there the bed equals the take, 20-33 dB over the room), and the new lines would be fitted 0.18-0.21 s too short. **L50** ("standards", 23.70-23.86 s) and **L52** ("noodles", 26.93-27.13 s) may be the same case: each has a fricative straight after the line's last stop closure, with the same spectrum as L39's "s" (peak at 4-8 kHz). SEPARATION.md calls them breaths; one listen settles it. L38's tail (25.35-25.45 s) is called a click here but Gary's "t" in `audio/voices/VOICES.md`; the Demucs split puts it wholly in the voice. The newer take files have the same sound at every line (lag 0), though `K01_cel_v2` differs from `K01_cel` by a re-encode (0.5 % RMS), so it is not identical sample for sample. Not lines, but not wholly indistinct either. In take 9, at about 4-7 s, Whisper small makes out much the same words of Chaz and Ron's bickering in two windows ("I can live with your ... unless he's here right now"), in take 9's voices. In take 4, at 8.0-10.7 s (Piper's plans, in take 4's voice), three windows give much the same words: "Looks like we're still fixin' something on, which I have a break! Ah, yes!". In take 2's chatting cut, at about 10.3-11.2 s, both Whisper sizes hear "What('d / would) you say?" (the rest of that cut is garbled), and the list above does not mention it. Whether these few words need re-voicing or muffling is the author's call.
