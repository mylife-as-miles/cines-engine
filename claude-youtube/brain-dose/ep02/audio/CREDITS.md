# Ep02 sound credits

| What | Source | Licence / terms | Requests |
|---|---|---|---|
| Narration | Gemini TTS `gemini-3.8-flash-tts`, voice Quiet Essayist `voice_6hu17124neiz` (Ep01's narrator) | Google generative AI terms | 183; ledger `vo/takes/requests.jsonl` (see `audio/README.md`) |
| Nora's sung line, "Little boat, carry me home" | Lyria 4 (SynthID watermark, C2PA metadata kept with the file) | Google generative AI terms | 2 ($0.10 each); ledger `sung/takes/requests.jsonl`. One ElevenLabs music request was refused (unpaid invoice): nothing generated, nothing charged |
| Score N1 (night), N2 (study), N3 (machine), N4 (cost), N6 (lullaby), N7 (home) | Lyria 3.5 (SynthID watermark), `tools/lyria_ep02.py` | Google generative AI terms | 6 of the 10 authorised; X1-X4 unspent. Ledger `score/requests.json`; prompts and placement `score_plan.json`; vocal check `score/check.json` (N3 has a spoken voice at 57.5-65.0 s, never placed). N6 and N7 are moved to D major locally (rubberband, length kept) |
| The one laugh (`sfx/kid_laugh`): a boy laughing, at every laugh cue | Freesound 365632, "Boy or Young Child Laughing", by OBXJohn (HQ preview, cut 1.15-2.50 s) | CC0 1.0 (from Freesound's search filtered to Creative Commons 0, 17 December; the sound's page refused this client, so its licence line was not read on the page) | none |
| The machine's motor, the lab tone, the bus, the ratchet, the record beep, the six plain tones | numpy, in `tools/mix_ep02.py` (MADE) | made here | none |
| Fan, ticket printer, baby cry, taps, breath, seal stamp | earshot `make` (local procedural designs; no network, no paid generation) | made here | none |
| Everything else: Ep01's library (`ep01/audio/sfx`, see `ep01/audio/CREDITS.md`) and its bedroom room tone | Ep01 | as there | none |

Auditioned and not used: Freesound 616088 (medyk3D), 439667 (Teumova) and 184616 (kim.headlee), all from the same CC0
search. Each download is in `sfx/sources.json` with its page, the licence note and the SHA-256 of its preview;
`python3 -I tools/fetch_cc0_ep02.py` fetches them again into `audio/gen/` (not in git).
