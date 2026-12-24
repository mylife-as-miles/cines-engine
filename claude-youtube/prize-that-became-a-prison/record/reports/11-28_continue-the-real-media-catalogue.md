# Continue the real-media catalogue

*Helper report, 2026-11-28 05:19 UTC*

I finished the catalogue: `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/archive/MEDIA_CATALOGUE.md`. It has the four parts (a) to (d), with the raw research log from both sessions kept as an appendix, so everything the first researcher verified is still there. Nothing was committed, downloaded, signed up for or paid for.

**Timestamps.** Tim's 2024 times are estimates that still need a check on the author's player. They are anchored to the auto-chapters (Tim's testimony starts at 50:41 on the CECC stream, 35:25 on NTD's) and placed by word count in the official transcript. They should be within about ±15 s in his opening statement and ±90 s in the Q&A. The 2026 hearing videos have no chapters and no published transcript yet, so the only 2026 window I can give is a broad one: about 55:00 to 1:26:00 on the CECC stream. The catalogue explains how to pin exact seconds with YouTube's "Show transcript" panel or C-SPAN's timed transcript.

**(b) The 15 most valuable items, by beat:**
1. **Purses, luggage and the "yes"** (2024, ~52:09–52:50): `yt-dlp --download-sections "*51:55-53:05" "https://www.youtube.com/watch?v=sjlIGICRbOY"`
2. **Prize, email, 9 days in Hong Kong** (~51:18): `*51:05-52:00`, same URL.
3. **"She was duped. She was scammed!"**: `*53:00-53:35`.
4. **"In a strange way, my dad is locked up as well"**: `*54:50-55:30`.
5. **Tearful close, "just bring my sister home"**: `*56:55-57:25`.
6. **Q&A: the minder, and "I knew she was under duress"**: `*2:15:00-2:18:30`.
7. **2026: "I did not recognize the sister I saw"**, about 1 minute into his statement.
8. **2026: "When?" … "I can't give you a date"**, about 2 minutes in.
9. **2026: the Gene passage**, about 3–4.5 minutes in. "That should not happen to any parent." The Epoch Times saw him in tears and Nelson Wells Sr. putting an arm around him; C-SPAN posted the clip on X. Items 7–9 come from one download: `yt-dlp --download-sections "*55:00-1:26:00" "https://www.youtube.com/watch?v=t9DSmXBQB3Y"`
10. **NBC Chicago, 19 Sep 2024**: the only recording I found of Gene speaking ("I will get my daughter back… She will return to me."). It is on NBC's site, not YouTube.
11. **NBC Chicago, 25 Sep 2026** (`UUazTVxKELM`, `*0:00-3:00`): "She walked in, and she was slumped over…" and "I didn't get her out before our dad passed away."
12. **Family photos**: Dawn with Tim and their late mother in a holiday photo (Chicago Tribune, 2024), and Dawn with her mother and Tim in 1991 (via Reuters/NBC News).
13. **The luggage fee and the Baiyun Leather Market**: these appear only in Tim's written 2024 letter (the local S1 PDF). He never said them aloud on camera.
14. **NYT page, 11 Sep 2024** (Mara Hvistendahl): the 4.5-pound figure, and the judge who "acknowledged the ruse".
15. **Reuters, 11 May 2026**: the Chinese foreign ministry's and the State Department's positions. Both are paraphrases, not direct quotes. Video: `3hAJRbAkiCo`.

**(c) Hosts and manual steps**
- From this machine, only `r.jina.ai` and YouTube's oEmbed answer. YouTube itself refused yt-dlp with a bot check, and every other host was refused by the proxy. I did not work around any of them.
- Hosts to allow:
  - Government documents: `www.cecc.gov`, `cecc.gov`, `www.govinfo.gov`, `www.congress.gov`, `chrissmith.house.gov`, `democrats-selectcommitteeontheccp.house.gov`, `travel.state.gov`.
  - Family campaign site: `freedawnmichelle.com`, `i0.wp.com`, `videos.files.wordpress.com`.
  - Press photos: `www.rfa.org`, `media-cldnry.s-nbcnews.com`, `duihua.org`, `sportal365images.com`, `www.chicagotribune.com`.
  - Press video pages: `www.nbcchicago.com`, `edition.cnn.com`, `www.foxnews.com`, `www.c-span.org`, `x.com`, `video.twimg.com`. The video CDNs behind these pages are unknown from here.
- The author does by hand:
  - the YouTube clips;
  - C-SPAN's transcript, to find the 2026 timings;
  - the NBC Chicago 2024 video;
  - original photos and written permission from Tim, through the campaign site's contact form;
  - screenshots of the NYT, Reuters and Tribune pages;
  - Reddit, Instagram and Facebook, signed in;
  - the printed 2026 hearing transcript on govinfo, once it appears.

**(d) Gaps**
- **Dawn herself:** no video or audio of her exists in anything I found, and no photo of her after 2014.
- **Court and early coverage:** no court judgment is public, and there is no news coverage from 2014–2017; the family stayed silent until September 2024.
- **The scam:** no copies of the scam emails and no images of the handbags.
- **Other recordings:** no local TV beyond NBC 5, no podcasts or radio, no press conference for the bill (H.R. 5491), no recording of the families' 23 Sep 2026 news conference, and no Reddit threads (Reddit was out of reach from here).

**Corrections and conflicts the catalogue flags**
- Pulse.ng (the script's S8) does not contain the 4.5-pound figure. Cite the NYT and the Tribune instead.
- The bill is H.R. 5491, introduced 18 Sep 2025. Krishnamoorthi's press release gives a different day and a slightly different title; use congress.gov.
- Dates and ages:
  - Tim's 2024 visit is given as June in one source and July in another.
  - Dawn's 2021 letter is dated 11 August in one account and 13 August in another.
  - Gene is given as 90 or 91 in September 2024.
  - AsAmNews gives Dawn's age wrongly.
- The family site says November 2025 for a prisoner swap that actually happened in November 2024.
- Gene told NBC Chicago it was a "beauty contest"; every other account says a sweepstakes or contest.

**Rights flags**
- Take picture from the CECC streams, which are public domain, not from the NTD or C-SPAN copies.
- The family's Chuck Norris Cameo video is not cleared for a monetized film.
- Don't use the "Skyla Lynne" video until the family says who she is.
- Redact Tim's phone number and email on page 2 of the S1 letter.

No memory notes were used. Mid-task, the shared disk filled to 0 MB; about 13 GB of it is other sessions' scratch files under `/tmp/claude-0`. I deleted nothing of theirs and kept my own files to about 1 MB, but renders in other sessions may hit the same limit.
