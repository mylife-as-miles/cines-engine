# Takes (Kling 4.5 Preview)

One file per generation: the exact JSON that was sent, written from `prompts/AUTEUR_KLING_4_5.md` (removed on 19 December; in git history, commit `ee8ba317`).

## KW1_test: the test take

- **Prompt:** `KW1_test.json` (16,230 bytes, sha256 `fc5d4a3e00bdee958543bb94b08f7a2edf371e9e62fe957cecc724194dc2b3c8`). Sent by reference from Higgsfield's sandbox; the quote reported the same hash.
- **Start frame:** job `5e2e3c10-5686-4b54-ac7b-af91cba0dd18`, chosen by the author ("This should be the start frame nah", "So use it fir yhr test"). No end frame.
- **Settings:** `kling_4_5_preview`, 33 s, 480p, `draft: true`, 21:9, one take, `prompt_mode` left unset.
- **Shots inside it:** 01 (0.00–5.50), 09 (5.50–11.00), 10 (11.00–16.50), 22 (16.50–22.00), 23 (22.00–27.50), 24 (27.50–33.00). Each window is half a second longer than its 5-second film shot, for trimming.
- **Sound asked for:** no music, the room and the small close sounds only. No tones from the receiver: the three-note call is laid in the edit.
- **Quote:** 33 credits. **Job:** `d3274118-7c7e-4aaa-9b04-0a60cca8d5fe`, sent 15 December 2026 at about 16:08 UTC.
- **What it is meant to show:** whether Kling 4.5 on Higgsfield takes a document this long, cuts where the timeline says, holds his face across the cuts, builds the desk's instruments from words alone, and keeps music out.
- **Choices in it that are mine:** the instruments on the desk (three needle gauges, four faders, a brass key, an amber lamp, a white pilot light on the microphone), the camera of each insert, and the timings inside each window.
- **Came back** at about 16:10 UTC: 976×416, 24 fps, 33.04 s, stereo AAC. Charged 33 (balance 340.08 afterwards).
- **Picture, seen on a sheet of 24 frames (not watched moving):** six shots, cut where the timeline says (measured cuts at 5.50, 11.00, 16.50 and 27.54; the cut at 22.0 is plain on the sheet). His face, hair and jacket hold across both close-ups. The instruments were built from the words alone: three gauges and four faders beside the green glass, a brass key with an amber lamp that goes out, the microphone's mesh head with a white pilot light, the fourth fader left up. Where it differs: the smile in shot 22 is fuller than "the beginning of a smile"; the amber lamp is a bare bulb mounted on the key; shot 24 sees the faders from the front, where shot 09 saw them from a corner.
- **Sound, measured:** −34.1 LUFS integrated, true peak −1.5 dBTP, no clipped samples, noise floor −43.6 dBFS. Clicks near the asked moments, not on them (key at 11.35 and 11.80 for 12.00 and 12.35; nail at 23.3 to 24.6 for 22.63 to 24.30). A steady hum sits under the whole take with peaks near 196, 222, 294 and 392 Hz; the peaks do not change from second to second, so no melody was measured. earshot hears the take most as "a button being pressed" and "a latch clicking shut"; in a forced choice between room tone, background music, a drone and "a film score" it chose "a film score" (89%), so whether the hum reads as music is for the author's ears.
- **Finishing it at 1080p** (`draft_job_id`, original parameters): quoted 82.5 credits, the same 2.5 a second as a fresh 1080p take. A draft does not make the final cheaper.
- **The 1080p finish, sent 16:20 UTC** on the author's word ("In the meantime, also now have it also running that you use that 480p draft to move it to the 1080"): job `8f689c3e-dcb9-4494-931d-7fe403eb9294`, `draft_job_id` the test take, quoted 82.5 and charged 82.5 (balance 256.83 after it and the Aethelgard frame). Whether the finish keeps the draft's picture frame for frame is untried.
- **Its last frame is the start of the continuation.** The author: "Then the end frame of this is what we'll use for the continuation of the next one, but which we'll be using in 1080." The draft ends on the faders with the fourth one up; the 1080p finish gives that frame at full size, so no separate still is generated for it.
- **Verdict:** mine: the method works (long document accepted, cuts on time, face held, instruments built). The author's: pending.

## Take W2: the return (shot 25), sent 16:31 UTC

The author: "Then the end frame of this is what we'll use for the continuation of the next one, but which we'll be using in 1080." and then "Pls there is no time... Start the next".

- **Prompt:** `KW2_from_end_frame.json` (12,426 bytes, sha256 `c784dc9a6da2df6a34bafe634c2359017f4979932cd60ccec70b7541f08b00e7`; the service read the same hash). Same template, every key in order. 17 s: 0.00–1.50 the tail of shot 24 (the faders, the fourth up, as the start frame shows), a cut, then 1.50–17.00 shot 25 as the screenplay writes it at 01:45 and 01:55: five seconds on the unlit lamp, the nasal exhale started and stopped, a slow breath in through parted lips, two key clicks at 11.50 and 11.85 with amber in his eyes, the low hum on the fourth beat at 13.38, the pulse dying, his closed lips still trembling. No music.
- **Start frame:** the last frame of the 1080p finish (`out/takes/KW1_1080_end.png`, 2176×928), uploaded as media `73857e35-a7d5-4718-a092-4a595e04bdcd`, role `start_image`. The service's echo lists it under `reference_images`; whether it was used as the first frame shows when the take lands.
- **Settings:** Kling 4.5 Preview, 1080p, 21:9, 17 s, not a draft. Quoted 42.5, job `5f24e126-9b04-4680-864c-bf0a27ed2dac`.
- `KW2_from_portrait.json` is the same take written to start on the portrait instead (16 s, no cut). Not sent.
- **Choices that are mine:** the 1.5 s of faders before the cut, so the take can start on the author's end frame and still follow the script; the hum's pitch named as "near the A below middle C" (the screenplay's A3).

## The three room takes, sent together 16:34 UTC

The author: "Can you generate all of them simultaneously... I don't care anymore.....only cael is what we will use his face... Describe the architecture you made in prompt... So. We can. Finish this all in 10mins... Then you'll stitch everything together... Deadline is in 20mins for this project", then "Follow the screenplay".

| Take | Prompt (sha256) | Start | Length | Quote | Job |
| --- | --- | --- | --- | --- | --- |
| Korvenia, shots 02 05 11 14 17 | `KO1_korvenia.json` (`8a03065e…`) | none: the Lover in words | 23 s | 57.5 | `c0ff4855-b7c6-49d9-865c-8dd62535810b` |
| Solforiz, shots 03 06 07 12 15 18 21 | `SO1_solforiz.json` (`b65c5bf8…`) | none: the Actor in words | 33 s | 82.5 | `4faf9e9e-8d46-4c63-bad4-23decfb799bb` |
| Aethelgard, shots 04 08 13 16 19 20 | `AE1_aethelgard.json` (`46ecd18c…`) | Cael's frame, job `4406e475` | 28 s | 70 | `11084041-9dd6-416a-abf7-2031772ddd79` |

All Kling 4.5 Preview, 1080p, 21:9. 210 credits; the balance after them is about 4. Each prompt carries its room's architecture from the environment prompt the author approved ("Bro this are fire") and the screenplay's beats and lines word for word. To fit the balance at 1080p the windows were shortened: Korvenia 24 to 23 s, Solforiz 35 to 33 s (no anchor), Aethelgard 29 to 28 s; every film shot still fits inside its window.

Take W2 came back at 16:35: 2176×928, 17.04 s, one cut at exactly 1.50; the faders, then his face; −21.9 LUFS.

The cut is made by `tools/assemble.py` (each shot from its window, film order, 2,880 frames at 2520×1080) and finished by `tools/finish_film.sh` with the stand-in score from `tools/score_film.py` (no music service could be paid).
