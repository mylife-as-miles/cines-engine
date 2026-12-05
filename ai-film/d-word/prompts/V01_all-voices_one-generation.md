# THE D-WORD: all the voices in one generation (package, waiting for the author's go)

3 December 2026. The author: give Seed Audio the main animation (from take 1, not the intro) with the whole script and
its timestamps, and have it voice everyone at once, so every voice is the same across the film.

## The run

- **Model:** Seed Audio 1.5 (`seed_audio_1_5`), generate mode, WAV 48 kHz, one result.
- **@Video 1:** takes 1-14, picture only (the old sound left out so it is not copied), 7:00, 1280x720:
  `out/voice/seed_full/main_takes1-14_picture.mp4` (from final v4: the film's 0:30.0 to 7:30.4).
- **@Audio 1-6** (the voices the author chose, from the takes): Stan (take 1), Karen (take 4), Chaz (take 5), Ron
  (take 5), Gary (take 7), the announcer (take 3). The model takes six at most, so Piper (three lines, all in take 6)
  is described in words.
- **Cost:** 200.24 credits for the full 7 minutes (the price follows the video's length, about 0.48 a second; balance
  841.08). A 30 s test on take 2 alone (Stan and Chaz, five lines): 14.75 credits.
- **Afterwards (free):** the new voices are laid over each take's own background (the old voices taken out with the
  Demucs split), the announcer through the PA again, the film remixed as v4.

## The prompt (word for word)

```
Voice all the dialogue of this 7-minute 2D animated office comedy, set in Hell's afterlife office (@Video 1). Speech only, in English: no music, no sound effects. Each line starts at its timestamp (minutes:seconds into the video) and ends by the end time, in sync with the speaking character's mouth. Every character keeps exactly the same voice in every scene from start to finish.

Cast:
STAN = @Audio 1: a tired man in his 30s, low, flat, dry deadpan monotone, never excited.
KAREN = @Audio 2: the boss, a woman, brisk, clipped, unimpressed.
CHAZ = @Audio 3: a young man, cheerful, teasing, slacker.
RON = @Audio 4: a big gentle man, warm, a little slow.
GARY = @Audio 5: a precise, fussy man, crisp consonants, easily offended.
ANNOUNCER = @Audio 6: a calm, cheerful woman reading over the building's PA.
PIPER: a young woman, bright and bubbly, gossiping on the phone.

Script:
0:26.2-0:29.7 STAN: Another beautiful day in the worst place imaginable.
0:31.1-0:32.2 CHAZ: Morning, sunshine.
0:32.8-0:34.4 STAN: I hope your children disappoint you.
0:35.7-0:36.5 CHAZ: I don't have children.
0:37.9-0:38.9 STAN: Plenty of time, then.
0:48.6-0:51.6 CHAZ: Congratulations, dude. You're officially better than us at being miserable.
1:06.5-1:08.6 GARY: That's statistically impossible.
1:09.4-1:10.4 CHAZ: Your girlfriend?
1:11.2-1:13.0 GARY: The mortality rate, Chaz.
1:15.7-1:21.7 ANNOUNCER: Due to an unprecedented decline in human fatalities, soul-processing operations have been temporarily suspended.
1:26.5-1:30.0 ANNOUNCER: We sincerely apologize for the continued survival of humanity.
1:43.3-1:45.6 KAREN: Extended break, everyone. Stay reachable.
1:48.1-1:50.4 STAN: Finally. Some fucking peace.
2:04.3-2:04.9 STAN: What's funny?
2:06.3-2:08.0 CHAZ: Nothing. Just this idiot.
2:12.5-2:16.0 STAN: (a long forced fake laugh: HA. HA. HA. HA.)
2:16.4-2:17.6 CHAZ: Dude, you're scaring me.
2:17.9-2:18.5 STAN: What?
2:19.0-2:20.1 RON: Are we getting fired?
2:20.7-2:22.0 STAN: Why would you be getting fired?
2:22.6-2:23.4 RON: You're laughing.
2:25.6-2:26.4 STAN: Fuck you both.
2:38.6-2:41.2 PIPER: Oh my God, she actually said that?
2:42.1-2:42.7 STAN: Classic.
2:48.0-2:49.0 PIPER: Did you need something?
2:51.0-2:51.3 STAN: No.
2:52.3-2:52.7 PIPER: Okay.
3:04.5-3:05.0 STAN: What's that?
3:06.1-3:09.3 GARY: A historically accurate reconstruction of the Siege of Heaven.
3:12.9-3:14.0 STAN: People do that for fun?
3:14.5-3:19.2 GARY: People also watch reality television, Stan. Civilization has a broad spectrum.
3:22.0-3:22.4 GARY: Don't.
3:23.4-3:24.3 STAN: I wasn't going to—
3:25.2-3:25.5 GARY: Don't.
3:36.1-3:36.9 STAN: Any updates?
3:37.2-3:37.5 KAREN: No.
3:38.5-3:39.4 STAN: Anything that needs doing?
3:40.5-3:40.8 KAREN: No.
3:41.7-3:42.5 STAN: Any outstanding—
3:42.5-3:44.7 KAREN: Stan. Go enjoy yourself.
3:46.0-3:47.3 STAN: I am enjoying myself.
3:53.6-3:56.0 KAREN: Jesus Christ. That's depressing.
4:15.5-4:16.8 KAREN: No, I said the blue one.
4:55.0-4:55.7 STAN: Never mind.
5:20.6-5:21.6 CHAZ: Are you seriously working?
5:22.3-5:24.1 STAN: Unlike some people, I have standards.
5:24.4-5:26.3 CHAZ: Brother, we're in Hell. The standard is pretty low.
5:26.6-5:27.3 RON: We got noodles.
5:28.1-5:28.7 STAN: Fascinating.
6:05.4-6:11.2 ANNOUNCER: Mortality has officially resumed. Thank you for your patience during this unfortunate period of human prosperity.
6:11.5-6:13.0 CHAZ: Oh, come on.
6:14.1-6:16.2 KAREN: Back to it! Intake's at one and climbing.
6:23.3-6:26.1 STAN: Intake. Name, cause, and please stop crying.
6:36.2-6:36.6 STAN: Karen?
6:38.6-6:38.9 KAREN: Hmm?
6:43.4-6:44.9 STAN: Has anyone ever retired from here?
6:46.3-6:47.4 KAREN: Why would anyone do that?
6:50.5-6:51.0 STAN: I don't know.
```
