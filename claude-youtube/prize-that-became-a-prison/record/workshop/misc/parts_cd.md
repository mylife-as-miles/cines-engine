## (c) Hosts to allow, and what the author fetches by hand

**What this machine can reach.** Only `r.jina.ai` (text reader) and `www.youtube.com` for oEmbed. YouTube itself refused yt-dlp (agent proxy 403 on the watch page, then "Sign in to confirm you're not a bot"). Every other host was refused by the agent proxy (test of 28 Nov 2026 ~05:41 UTC, nothing downloaded). Not worked around.

**Hosts to allow for the non-YouTube files**, if downloads are ever run from a proxied machine:

| Purpose | Exact hosts | Items |
| --- | --- | --- |
| Government documents | `www.cecc.gov`, `cecc.gov`, `www.govinfo.gov`, `www.congress.gov`, `chrissmith.house.gov`, `democrats-selectcommitteeontheccp.house.gov`, `travel.state.gov` | D01-D09, D13 |
| Family campaign site | `freedawnmichelle.com`, `i0.wp.com` (Jetpack image CDN; `i1.wp.com`/`i2.wp.com` serve the same files), `videos.files.wordpress.com` | P07, P11, D10, V18-V20 |
| Press photos | `www.rfa.org`, `media-cldnry.s-nbcnews.com`, `duihua.org`, `sportal365images.com`, `www.chicagotribune.com` | P01-P06, P12 |
| Press video pages | `www.nbcchicago.com`, `edition.cnn.com`, `www.foxnews.com`, `www.newsnationnow.com`, `www.c-span.org`, `x.com`, `video.twimg.com` | V05, V06, V08, V11, V13, V17 |
| Video CDNs behind those pages | not known from here; yt-dlp prints them with `-v` on the first run | - |

**By hand, on the author's computer:**

1. **YouTube items (V01-V04, V07, V09-V16).** Install yt-dlp and ffmpeg; run the commands in part (b). For every **est** window: open the video in a browser, click "...more" under the title, then "Show transcript", search a word from the quote (for example "purses", "Gentlemen", "duress", "recognize", "date", "Gene"), click the line to get the exact second, and trim to it in the editor. For the 2026 stream, find Tim's first words ("Representative Smith, Senator Merkley, and Members of the Commission: Thank you for inviting me to appear before this committee again") and use the offsets in item 7-9.
2. **C-SPAN 2026 (V05).** Open https://www.c-span.org/program/public-affairs-event/witnesses-testify-on-prisoners-and-detainees-in-china/685562 in a browser; its transcript tab gives timed text for every speaker. Use it to locate moments only; take the picture from the CECC stream V03 (public domain), because C-SPAN coverage needs a licence for a monetized film.
3. **NBC Chicago 2024, Gene on camera (V08).** Try `yt-dlp "<page url>"` from part (b) item 10. If it fails, play the page in a browser to log the in-video times of the Gene quotes, then ask NBC Chicago (NBC 5) for the clip or rely on fair use for a few seconds. Do not crop the station's bug out to hide the source.
4. **CNN (V17), Fox (V13 site copy), C-SPAN on X (V06).** `yt-dlp "https://edition.cnn.com/2026/05/16/world/video/foa-trump-china-visit-americans-jailed-families-react"`; `yt-dlp "https://www.foxnews.com/video/6395313617112"`; `yt-dlp "https://x.com/cspan/status/2102494926294393299"` (reference only).
5. **Family photos and permission (P01-P05, P07, P12, V18).** Write to Tim Hunt through the campaign site's "Get in touch" form (https://freedawnmichelle.com/). Ask for the original files of: the 1991 photo with his mother (P03), the holiday photo (P12), the flight-attendant photo (P04), the portraits in P01/P02, the Gene photos (memorial image and "with friends"), and a family photo of Gene to replace the Tribune portrait (P06). Ask for written permission for a monetized YouTube documentary and the credit line he wants. Ask who Skyla Lynne is before V19 is considered. (His phone and e-mail are printed in S1; this catalogue does not repeat them.)
6. **Newspaper pages (A01 NYT, A11 Reuters, A02 Tribune).** Open each in a browser (signed in where needed), capture the headline, date line and the one quoted paragraph as a clean screenshot for a page graphic. Reuters and NYT refused the reader with a CAPTCHA, so the page layout was not seen here.
7. **Licensed press photos, if wanted.** The Tribune's Gene portrait (P06, E. Jason Wambsgans): Tribune Content Agency, https://tribunecontentagency.com/ . AP hearing photos of 18 Sep 2024: AP Images (paid account). Epoch's 2026 witness-table photo (P10): ask The Epoch Times.
8. **Reddit and forums.** Signed in on reddit.com, search "Dawn Michelle Hunt", "Dawn Hunt China", "Tim Hunt sister China" and "Nelson Wells Jr" (check r/chicago, r/news, r/China, r/worldnews, r/UnresolvedMysteries). Record any post by Tim or the campaign with its date and link; treat others as leads only.
9. **Instagram and Facebook (S03).** Signed in, scroll @freedawnmichelle and Facebook profile 61566827177754 for reels (hearing clips, messages from Tim) and note each post's date and URL.
10. **Before publishing.** Check https://www.govinfo.gov for the printed 2026 hearing transcript ("The Faces of Repression", 119th Congress): it will give the exact words of Tim's 2026 answers. Recheck Dawn's status.

## (d) Gaps: what seems not to exist, and what is unresolved

**Not found anywhere (after the searches listed in the appendix):**

- **Any video or audio of Dawn herself.** No interview, no phone recording, no prison footage, no picture of her after 2014. Her prison ID photo is described by Tim ("it looked like two different people") but not published. Her own words survive only as quoted letters: the 2021 refusal of surgery (read aloud by Tim at V01 ~55:58 est; quoted in A02) and "What is the definition of Guilty in China?" (A01). No image of a handwritten letter has been published.
- **Court records.** No judgment or indictment is public. The NYT and the family describe the judge's reasoning; Dui Hua holds a "detailed written response from the Chinese government" (A10) that it has not published.
- **2014-2017 coverage.** No news report from the arrest or the 2017 sentencing was found; the family stayed silent until September 2024 for fear of retaliation (A01, A02). The earliest public material is the NYT of 11 Sep 2024.
- **The scam itself.** No published copy of the prize e-mails ("My dear Dawn"), no image of the handbags, the suitcase or the airport. Reconstruction is the only option, as the script already plans.
- **Gene Hunt on camera beyond NBC Chicago 2024 (V08).** No other interview, no obituary, no footage of his 2017 trip to the sentencing or of his prison visit.
- **Chicago TV beyond NBC 5.** Nothing found from WGN, ABC7, CBS Chicago or FOX 32.
- **Podcasts and radio.** None found (WBEZ, WGN Radio, NPR searched).
- **A press conference for H.R. 5491.** None found; the bill exists as text and two releases.
- **A recording of the families' news conference of 23 Sep 2026 (V21)** and of the reporters' session of 13 May 2026 (A13 "told reporters Wednesday"). Who filmed them is unknown.
- **Reddit or forum threads.** None found; reddit.com was out of reach from here, so this needs the manual check in part (c).
- **Chapters or a transcript for the 2026 hearing.** None yet; the 2026 times in this file are broad estimates.

**Not read or not confirmed this session:** A14 (Washington Times), A15 (SCMP) and the A21 leads; the BET article body (the page did not render); whether Fox's site video equals V13; what exactly V09 (RFA) and V10 (Reuters) show (titles and descriptions only); the contents of the family's gallery images (CDN refused); whether V18's picture is CECC or C-SPAN.

**Conflicts to handle on screen or in the description:**

- **Ledger S8 is wrong:** Pulse.ng (A19) does not give the 4.5-pound / 2-kilo figure. Cite the NYT (A01: "more than two kilos, or 4.5 pounds, of methamphetamines, Chinese authorities say") and the Tribune (A02: "4 ½ pounds").
- **Ledger S1 link is dead** (see `archive/SOURCES.md`); use the working CECC or chrissmith.house.gov URL in D02.
- **The bill:** congress.gov says introduced Thursday 18 Sep 2025 as the "Nelson Wells Jr. and Dawn Michelle Hunt Unjustly Detained in Communist China Act"; Krishnamoorthi's release (22 Sep 2025) says "on Friday" and adds "Americans" to the title. Use congress.gov.
- **The prize:** a "cash prize" (S1), an "all-expenses-paid trip to Hong Kong" (Tim, 2024 hearing), a trip to Australia (NYT, Tribune, NBC Chicago), "a beauty contest" (Gene, NBC Chicago 2024). The script's "accounts differ" line covers it.
- **The flight:** Australia (family) vs an internal flight to Qingdao (court record per a journalist, S1 footnote). Unresolved.
- **The 2024 visit:** "June" (Tim at the hearing; Newser) vs "July" (Tribune).
- **Dawn's 2021 letter:** "August 11, 2021" (Tim reading it at the hearing) vs "Aug. 13, 2021" (Tribune).
- **Gene's age in Sept 2024:** 90 (Tribune) vs 91 (Tim at the hearing); born 1933, died 25 Jan 2026 at 92 (family, D03, D04).
- **Dawn's age:** 54 in May 2026 (Reuters, NBC News), 55 in Sept 2026 (NBC Chicago; born 12 Jun 1971 per S1); AsAmNews's "52" is wrong.
- **Prisoner swap date:** the family site's "Not Released in November 2025 Prisoner Swap" refers to the Kai Li / Mark Swidan / John Leung swap of **November 2024**.
- **Dawn's mother:** Dui Hua writes that her mother and brother "are also retired Chicago police officers"; the Tribune says Joann Hunt died before 2014. The hearing intro says Tim's "mother, father, and three uncles were all Chicago police officers".
- **The humanitarian request:** 16 May 2025 (family site), "May of 2025" (Tim, NBC Chicago, CNN). Consistent.

**Privacy notes.** Keep to what the family and press made public. Do not show Tim's phone or e-mail (S1 page 2), the family's street or neighbourhood details, or the younger brother Chris beyond a passing mention (he is named in the press but has not spoken publicly); crop non-family people out of "Gene Hunt with friends"; Joann Hunt appears in a family photo the family released, so she can be shown, named only if the family agrees.

