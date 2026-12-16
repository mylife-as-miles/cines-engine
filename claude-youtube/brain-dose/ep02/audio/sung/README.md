# Nora's sung line: "Little boat, carry me home"

Score (draft 02, page 8): D major, 4/4, 72 BPM, unaccompanied.
`Lit D4 ½ · tle E4 ½ · boat G4 1 · car A4 ½ · ry G4 ½ · me E4 1 · home D4 3 · rest 1`

## How the voice was made
1. `tools/sung_guide.py guide` writes the seven notes as a plain piano-like line, five times (`guide/boat_guide.wav`).
2. `tools/sung_guide.py sing --go` sends that clip to Lyria 4 with "re-perform this solo piano melody as one solo
   unaccompanied female voice, removing the piano completely" and the lyric. One request, $0.10.
   The result (`takes/nora28_lyria_b.wav`) sits on the guide's timeline: five takes, every note within 23 cents of the score
   except one at +33.
3. `tools/sung_picks.py` cuts the picks and derives Nora at twelve from the same voice (formants raised 19%, same notes).

## Picks (`picks/`)
| file | what | from |
|---|---|---|
| `nora28_final` | the whole line, for 08:07 | take 3 (every note within 7 cents; "home" held 2.0 s with a slow tremor) |
| `nora28_attempt1_six` | the six notes, for 00:15 | take 1 (quieter, "boat" a little sharp) |
| `nora28_attempt1_carry_me` | the playback at 00:54 | the same take 1 |
| `nora12_six` | Nora at twelve, for 00:00 | take 5, vocal tract shortened |
| `nora_listening_reel.mp3` | the four above in story order | |

## Requests so far (`takes/requests.jsonl`)
- ElevenLabs music: refused (HTTP 401, unpaid invoice on the account); nothing generated, nothing charged, not retried.
- Lyria 4, text only (`nora28_lyria_a.wav`): right words, its own tune, about 9 s a line. $0.10. Not used.
- Lyria 4, following the guide (`nora28_lyria_b.wav`): used. $0.10.

Lyria's files carry a SynthID watermark and C2PA metadata; Google asks that the metadata stay with the file.
