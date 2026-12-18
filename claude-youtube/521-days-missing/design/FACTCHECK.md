# 521 Days Missing: fact-check

Rewritten 18 December 2026 (the session clock; the brief that ordered it is dated 4 December) against the narration in
`design/script/SCRIPT.md` (line ids `chapter.paragraph`), `design/DECISIONS.md` and the earlier fact-check of
3 December, which rested on search summaries only. This time pages were read, through the page reader the author
approved (r.jina.ai, plain text). The script's research stopped on 7 November 2026.

Privacy: the girl is a minor and a survivor. She is "the girl" throughout. Her name, the other child's name and the
parent's names are not written here, and no link that carries her name is given. Several pages read name her, her
mother, the other child and his mother; those names stay in the git-ignored raw folder
(`archive/media/records/raw/`). No photograph was described or saved.

## Verdict

**The story is verified by official texts.** The FBI Salt Lake City release (1 Nov 2026) and the Justice Department
release (4 Nov 2026) were read in full, and the District of Utah and District of Idaho dockets were read as the RECAP
archive lists them. Together they establish the recovery on 1 Nov 2026 in Oregon, the man's name, age and town, the
complaint of 2 Nov, the charge, the Boise appearance of 4 Nov, the FBI's receipt of the report in August 2025, the
tip of 1 Nov, the grooming on gaming platforms, the knife under the pillow and the indictment of 10 Nov. The game,
the Wi-Fi phone, the video call and the rescue come from news reports of the complaint, each in at least two
outlets.

Most of the narration holds. Four lines are **out of date** (10.04, 10.05 and, by implication, 10.01-10.02 now have
a sequel), and about a dozen lines need a small change of wording or a decision: 02.01, 02.02, 05.06, 06.03, 06.05,
07.02, 08.03, 09.02, 09.03 (12.07 holds; see the arithmetic). Nothing in the narration is contradicted outright, except that the FBI's own
release says she was found "with" the man (see 09.03).

## What was read

Loaded means the page's text came back through the reader; "failed" gives the reason the reader returned. Raw texts
are in `archive/media/records/raw/<id>.txt` (git-ignored).

### Official texts

| Id | Source | Date | Loaded | Notes |
| --- | --- | --- | --- | --- |
| S1 | FBI Salt Lake City, "Missing Teen from Garden City Safely Recovered in Oregon", https://www.fbi.gov/contact-us/field-offices/saltlakecity/news/missing-teen-from-garden-city-safely-recovered-in-oregon | 1 Nov 2026 | yes | Full text: `design/records/fbi-slc-2026-11-01.md` |
| S2 | U.S. Department of Justice, Office of Public Affairs, "Utah Minor Recovered by Law Enforcement After Oregon Man Allegedly Transported the Victim to Engage in Criminal Sexual Activity", Press Release Number 26-1320, https://www.justice.gov/opa/pr/utah-minor-recovered-law-enforcement-after-oregon-man-allegedly-transported-victim-engage | 4 Nov 2026 | yes | Full text: `design/records/doj-opa-2026-11-04.md` |
| S2a / F17 | U.S. Attorney's Office, District of Utah, the same release, https://www.justice.gov/usao-ut/pr/utah-minor-recovered-law-enforcement-after-oregon-man-allegedly-transported-victim | 4 Nov 2026 | **failed** (four tries over two sessions: an empty page, "Title: &nbsp;", no text) | Its release number (26-115 in a search summary) and wording are unconfirmed |
| F9 | CourtListener RECAP Archive search, "Adam Hunter Harmel", https://www.courtlistener.com/?type=r&q=%22Adam%20Hunter%20Harmel%22 | read 18 Dec 2026 | yes | 4 cases, 21 docket entries; entries typeset in `design/records/docket-2026-11.md`. The first search (https://www.courtlistener.com/?q=Harmel, raw F8) returned only unrelated case law. |
| F19 | CourtListener search API | - | **failed** (HTTP 401, authentication required) | Not worked around |
| F26, F27 | FBI victim form, two guessed addresses on forms.fbi.gov | - | **failed** (no page) | The FBI's page asking other possible victims to come forward (reported by KSL, 2 Dec) was not found |

No later official release was found: searches of justice.gov and fbi.gov turned up nothing after 4 November about
this case. The complaint, the FBI affidavit, the detention motion and the indictment themselves were **not** read
(not in the reader's reach; PACER not available). Everything attributed below to "the complaint" or "the motion" is
the complaint or motion **as reported**.

### News

Independence: KUTV (Salt Lake City) and IdahoNews.com / KBOI (Boise) are both Sinclair stations and share reporting;
they count as one outlet. KOAA and FOX 13 Utah are both Scripps. AZFamily's 18 Nov story is KSL's, syndicated.

| Id | Outlet, title | Date | Loaded |
| --- | --- | --- | --- |
| S4 | KPTV FOX 12 Oregon, "FBI: Utah teen missing for more than a year found in Oregon", https://www.kptv.com/2026/11/02/fbi-utah-teen-missing-more-than-year-found-oregon/ | 2 Nov 2026 | yes |
| S5 | Fox News Digital (Emma Bussey), "Man allegedly held teen captive in basement, forced her to remove braces with pliers after Snapchat meeting" (link withheld: the page names her) | 4 Nov 2026 | yes |
| S6 | The Guardian (Maya Yang), "Man arrested as girl, 17, found in Oregon after disappearing from Utah last year" (link withheld) | 3 Nov 2026 | yes |
| S7 | Inside Edition, "Teen Held Captive Asked For Help In Online Video Game: FBI" | 5 Nov 2026 | yes (description only; the video's words are not in the text) |
| S3 | AP (apnews.com) | - | **failed**: the reader blocks apnews.com ("AbuseAlleviationError", 403) |
| F5 | KUTV (Brian Schnee), "Details released in abduction of Garden City teen found in Oregon", https://kutv.com/news/local/man-connected-to-missing-teenager-in-utah-facing-federal-charges | 4 Nov 2026 | yes |
| F14 | KUTV (Liv Kelleher), "Teen's tip helped FBI find Utah girl missing nearly 18 months", https://kutv.com/news/local/teens-tip-helped-fbi-find-utah-girl-missing-nearly-18-months | 4 Nov 2026 | yes |
| F3 | IdahoNews.com / CBS2 (Healy Reinholt), "Oregon man accused of transporting Utah minor for sexual activity appears in Boise court", https://idahonews.com/news/local/man-accused-of-transporting-missing-utah-teen-across-state-lines-appears-in-boise-federal | 4 Nov 2026 | yes |
| F4 | FOX 13 Utah, "Oregon man indicted after discovery of Utah teenager held captive", https://www.fox13now.com/news/local-news/oregon-man-indicted-after-discovery-of-utah-teenager-held-captive | 4 Nov 2026 | yes (but see the note under updates: on 4 Nov there was no indictment yet) |
| F2 | IdahoNews.com / CBS2 (Healy Reinholt), "Adam Harmel to remain in custody following detention hearing", https://idahonews.com/news/local/adam-harmel-to-remain-in-custody-following-detention-hearing | 10 Nov 2026 | yes |
| F16 | KSL.com, "Oregon man accused of kidnapping Garden City teen charged in federal court", https://www.ksl.com/article/51643716/oregon-man-accused-of-kidnapping-garden-city-teen-charged-in-federal-court | early Nov 2026 | yes |
| F11 | KSL.com, "Accused Oregon kidnapper 'brazenly' sought more victims, prosecutors allege", https://www.ksl.com/article/51645216 | 11 Nov 2026 | yes |
| F10 | KUTV (Brian Schnee), "Colorado teen and mother helped Utah girl reach safety through online chats", https://kutv.com/news/local/colorado-teen-and-mother-helped-utah-girl-reach-safety-through-online-chats | 11 Nov 2026 | yes |
| F1 | KUTV (Brian Schnee), "Utah federal court to hear case linked to teen missing for over a year", https://kutv.com/news/local/utah-federal-court-to-hear-case-linked-to-teen-missing-for-over-a-year | 12 Nov 2026 | yes |
| F7 | KSL.com, "Colorado mom: Son's online game leads to missing Utah teen", https://www.ksl.com/article/51645560/colorado-mom-sons-online-game-leads-to-missing-utah-teen | 12 Nov 2026 | yes |
| F6 | KOAA News5 (Scripps, Colorado Springs), "Colorado teen helps FBI find missing girl after meeting her playing online game", https://www.koaa.com/news/local-news/colorado-teen-helps-fbi-find-missing-girl-after-meeting-her-playing-online-game | 16 Nov 2026 | yes |
| F24 | AZFamily (Gray TV), "'Among Us' game chat helps lead to FBI arrest in case of teen missing for more than a year" (KSL's story), https://www.azfamily.com/2026/11/18/among-us-game-chat-helps-lead-fbi-arrest-case-teen-missing-more-than-year/ | 18 Nov 2026 | yes |
| F20 | Malwarebytes (Danny Bradbury), "Missing teen rescued after finding help through Among Us chat", https://www.malwarebytes.com/?p=492850 | 26 Nov 2026 | yes (uses a pseudonym for her) |
| F25 | KSL.com, "FBI seeking possible additional victims of Oregon kidnapper", https://www.ksl.com/article/51649388/fbi-seeking-possible-additional-victims-of-oregon-kidnapper | 2 Dec 2026 (updated 4 Dec) | yes |
| F12 | Baker City Herald, first court appearance (6 Nov 2026) | - | **failed**: no response in either try |
| F13 | East Oregonian, first court appearance (6 Nov 2026) | - | **failed**: the paper's login page is blocked ("ERR_BLOCKED_BY_CLIENT") |
| F15 | East Idaho News, "FBI seeking potential victims of Oregon man..." (Dec 2026) | - | **failed**: Cloudflare bot check |
| F18 | CNY Central (Sinclair), "Disturbing new details revealed in case of missing Utah teen found in Oregon" | - | **failed**: no response in either try |
| F21 | TweakTown, Among Us story | - | **failed**: Cloudflare bot check |
| F22 | Newsweek, "Teenager Held Captive for 500 Days Raised Alarm in Video Game" | - | **failed**: the reader blocks newsweek.com (403) |
| F23 | FOX 13 Utah, "FBI seeks additional victims of man accused of keeping Utah girl captive" | - | **failed**: the reader blocked fox13now.com after F4 (403) |

Not tried: People (cited in the script's source anchors for chapters 05-07, but not among its seven sources), Denver7,
ABC4, KOIN, the AP text on station sites (to respect the reader's block on AP).

## Arithmetic

| Check | Result |
| --- | --- |
| 29 May 2025 to 1 Nov 2026 | **521 days** elapsed. If 29 May is day 1, 1 November is day 522. But she went late in the evening of 29 May (her phone shut off at 9.52pm) and her family found her gone the next morning (Guardian S6), so counting 30 May, her first full day missing, as day 1, 1 November is day 521: "on day 521" (12.07) holds. "Missing for 521 days" (01.01, 09.06, 12.01-12.02) is right. Outlets say "more than 500 days", "over 520 days" (the other player's mother), "nearly 18 months". |
| The 29 May date | From the complaint as reported (Fox News, KUTV, KOAA, KSL): picked up "on or about May 29, 2025". The Guardian (and Fox's photo caption) has her last seen on 29 May and reported missing on 30 May. The FBI and Justice Department give only "May 2025". |
| Weekdays | 20 Aug 2025 Wednesday; 15 Oct 2026 Thursday; 1 Nov 2026 Sunday; 2 Nov Monday; 4 Nov Wednesday; 10 Nov Tuesday. They match "found Sunday", "complaint filed Monday", "first appearance Wednesday", "indicted Tuesday" (KSL). |
| "Almost seventeen months" by October 2026 (04.07) | 15 Oct 2026 is 16 months 16 days. Fair. |
| "Nearly a year and a half" at 1 Nov 2026 (12.04) | 17 months 3 days. Matches the FBI Director's "a year and a half". |
| Ages (01.03, 09.01) | 15 when she went (Fox, IdahoNews, KUTV), 17 when found (FBI). |
| Huntington to Ontario, Oregon (09.03) | **27 miles** in a straight line between the town centres (my calculation from coordinates; no page read gives a distance). By I-84 it is in the same range (my estimate, not measured). Where in Ontario the stop was is not reported. The earlier fact-check's "roughly 40 by road" was wrong. |
| Garden City to Perry, Utah (02.01) | 47 miles in a straight line (my calculation). |

## Claims

Status: **confirmed** (an official text read, or two independent outlets read), **partly** (substance supported, a
detail differs or rests on one outlet), **not_found**, **contradicted**, **changed_since_cutoff**. Lines that are only
reflection or argument (01.07, 02.05, 02.07, 03.04-03.07, 04.03-04.06, 05.04, 05.08, 06.01, 06.04, 06.08-06.09,
07.03-07.06, 08.04, 08.06-08.08, 09.04, 09.07, 10.06, 11.01-11.02, 11.04-11.06, 12.03, 12.05-12.06) make no checkable
claim and are not listed; none of them conflicts with the record.

| Claim | Lines | Status | Evidence | Suggested wording (the author decides) |
| --- | --- | --- | --- | --- |
| 1 Nov 2026 the FBI listened to a video call with the girl | 01.01, 07.08 | confirmed | KUTV F14 (4 Nov), from the complaint: "While the parent video-called the girl, FBI agents spoke with the parent by phone and observed the call." Fox News S5: the FBI "monitored a Nov. 1 video call". KSL F16 also reports the video call ("The individual then video-called the other user"), though in KSL's telling the caller is the game player, not a parent, and agents are not mentioned. | - |
| Missing 521 days | 01.01, 01.07, 09.06, 12.01, 12.02 | confirmed | Arithmetic above; 29 May 2025 from the complaint as reported (Fox News S5; KUTV F5; KOAA F6); 1 Nov 2026 from FBI S1 and DOJ S2. | - |
| The lead started in Among Us | 01.02, 05.07, 05.09 | confirmed | KUTV F5, from the complaint: the tipster's "minor child met the teenager playing the online game, AmongUs"; Fox News S5; KOAA F6; KSL F7. | - |
| 17 when found, 15 when she disappeared from Utah; a house in Oregon; a man investigators believe kept her against her will | 01.03 | confirmed | FBI S1: "a 17-year-old teenage girl, who was reported missing from Garden City, Utah"; IdahoNews F3: "a then-15-year-old girl"; Fox News S5. DOJ S2: transported "to his residence across state lines". KOAA F6: "investigators say had been held against her will in Oregon". | - |
| The other child's parent was on the call; agents listened; she described her disappearance and showed a knife | 01.04, 08.01 | confirmed | The parent and the agents: KUTV F14, from the court documents (above); KOAA F6, the parent's account ("she was on a video call with the girl during the rescue"); Fox News S5 (the FBI "monitored" the call). KSL F16 does not support the parent: it has "the individual" who played the game make the call. Knife: Fox News S5 ("she showed investigators the knife Harmel kept"); KUTV F5 caption on a Justice Department image: "A knife from inside the home in Oregon, as seen on a monitored video call by the FBI"; KOAA F6: the complaint shows the parent's photo of her screen with the knife on it. | - |
| Officers reached the house that day; the search ended in a rescue | 01.05 | confirmed | DOJ S2: "recovered by law enforcement at the residence on Nov. 1". KPTV S4 (Oregon State Police): troopers "responded to a home in the 200 block of East Fulton in Huntington". | - |
| No cellular service; a phone that could use Wi-Fi; Harmel gave it to her | 01.06, 05.01, 05.02, 05.03, 05.05 | confirmed | Fox News S5, from the complaint: "a phone that lacked cellular data capabilities, limiting her internet access to Wi-Fi". KSL F11, from the detention motion: he "controlled the teen's communication access by giving her a phone that only worked on WiFi". Malwarebytes F20: "The phone couldn't make calls, but it had a Wi-Fi connection". When he gave it to her is not reported. | - |
| 29 May 2025, Garden City, Utah | 02.01 | partly | FBI S1: "reported missing from Garden City, Utah, in May 2025". But the complaint, as reported, has Harmel drive "from Oregon to Perry, Utah, to pick her up on or about May 29, 2025" (Fox News S5; KUTV F5; KOAA F6), and the prosecutor at the 10 Nov hearing said she "left her home in Perry, Utah in May of 2025" (IdahoNews F2). Perry is 47 miles from Garden City. | "May 29, 2025. Northern Utah." (or keep Garden City as the place she was reported missing from, and let the map carry Perry) |
| In later interviews her mother described a phone that went silent and belongings left behind | 02.02 | partly | The Guardian S6, from the mother's interview with NBC's Dateline (December 2025): last texts at 9.44pm; the phone "reportedly shut off" at 9.52pm; "Her jacket was … left in the driveway. Stuff was packed, her Xbox was gone." Fox News S5: the mother found "her daughter's jacket discarded in the driveway and her phone turned off". The phone is confirmed; "belongings left behind" is half right (a jacket was left; other things were packed and taken). Care: KUTV has reported search warrants that question some of the mother's claims (title withheld: it carries the girl's name). | "...the ordinary details that suddenly become unbearable: a phone that goes silent, a jacket left in the driveway." |
| Complaint filed after her rescue; she had been communicating online with Adam Hunter Harmel, 39 at arrest, of Huntington, Oregon | 02.03 | confirmed | DOJ S2: "Adam Hunter Harmel, 39, of Huntington, Oregon, was charged in a federal complaint on Nov. 2"; "allegedly met a Utah minor online in May 2025". | - |
| Met through a social media application; offered her money connected to travelling to Oregon; drove into Utah to pick her up | 02.04 | confirmed | DOJ S2: "the victim met Harmel on a social media application in May 2025"; "drove to Utah to pick up the victim". Money: KUTV F5 ("Harmel offered her money to help them get to Oregon"), KSL F16, Fox News S5. | - |
| He threw her phone into a river in Logan Canyon | 02.06, 08.02 | confirmed | KUTV F5 quotes the filing: "the SUBJECT (Harmel) threw MV's phone into a river in Logan Canyon"; Fox News S5; KOAA F6; KSL F16. FOX 13 F4 says "the Logan River", the river that runs through Logan Canyon. | - |
| The vehicle continued toward Oregon | 02.08 | confirmed | KUTV F5: "drove back towards Oregon"; KOAA F6: "drove her back to his Oregon residence". | - |
| What follows comes from the allegations the FBI laid out in court | 03.01 | confirmed | The complaint rests on an affidavit by an FBI special agent (Fox News S5; KOAA F6). | - |
| He told her she was not allowed to leave; kept her isolated in the home, including the basement | 03.02 | confirmed | KUTV F5 quotes the filing: "The SUBJECT told MV they were not allowed to leave." Also Fox News S5, KOAA F6, KSL F16. Basement: Fox News S5 ("confined the teenager to the basement"), KSL F11 ("the minor was confined to the basement"); a housemate first saw her two months after she arrived (Fox News S5, KSL F16). | - |
| She reported physical and sexual abuse; forced to remove her braces with pliers to make her harder to recognise | 03.03 | confirmed | KOAA F6: "the girl reported being physically and sexually assaulted"; KSL F16. Braces "so that she could not be identified": Fox News S5, KUTV F5, KOAA F6, KSL F11, IdahoNews F3. | - |
| The search had not stopped | 03.08 | confirmed | FBI S1: "actively investigating this case for more than a year". | - |
| August 2025: FBI Salt Lake City received information; with the Rich County Sheriff's Office pursued leads across the US and from other countries | 04.01 | confirmed | DOJ S2: "On or about Aug. 20, 2025, FBI Salt Lake City received information that the minor victim had disappeared in May 2025." FBI S1: "pursuing every lead received from across the U.S. and in other countries". | - |
| She told the other player she believed the police were no longer looking for her | 04.02, 04.05, 06.06 | confirmed | KUTV F5 quotes the filing: she said "that they had run away, the police were not looking for them anymore, and they were currently being held against their will"; KSL F16 ("police were no longer looking for her"); Fox News S5. Note the same sentence begins with her saying she had run away. | - |
| By October 2026 almost seventeen months missing | 04.07 | confirmed | Arithmetic above. | - |
| We do not know why the phone was provided | 05.06 | partly | Prosecutors give a reason: he "controlled the teen's communication access by giving her a phone that only worked on WiFi" (KSL F11, detention motion). How much freedom she had to use it is not reported. | "Prosecutors say it was a way to control whom she could reach. How much freedom she had to use it has not been established." |
| Mid-October 2026 she connected with another young player through the game | 06.02 | confirmed | KUTV F14, from the complaint: "on or about Oct. 15, 2026"; Fox News S5 ("mid-October 2026"); KOAA F6 (a 16-year-old in Colorado). | - |
| Viral shorthand: she asked for help in Among Us | 06.03 | partly | The shorthand is in headlines: Inside Edition S7, "Teen Held Captive Asked For Help In Online Video Game: FBI" (its text names Among Us); Malwarebytes F20, "Missing teen rescued after finding help through Among Us chat"; AZFamily F24 (KSL's story), "'Among Us' game chat helps lead to FBI arrest". No social-media post was read, so "viral posts" is not shown. | "What happened next is often compressed in headlines into a single line: she asked for help in Among Us." |
| They moved to another platform; she revealed who she was, pointed him to information about her disappearance, said she was held against her will at a man's home in Oregon | 06.05, 06.07 | partly | Platform and disclosure: Fox News S5 ("revealed her real identity and told the minor she was being held against her will at a man's home in Oregon"); KSL F16; KOAA F6. The platform was Discord (KSL F7; KOAA F6; KUTV F5). "Pointed... toward information": only KUTV, citing the court documents: "She also sent news articles about her disappearance" (F10; also F5). | "...revealed who she was, sent the other player news articles about her disappearance, and said she was being held..." |
| The other player told a parent | 07.01, 11.03 | confirmed | KOAA F6 ("he turned to his mother"); KSL F7; KUTV F10. | - |
| The parent contacted the FBI | 07.02, 11.03 | confirmed (with a nuance) | Court documents: "The teen and his parent contacted the FBI on Nov. 1" (KUTV F14); the tip came from "a person whose minor child had met the girl" (KUTV F10). The parent herself: she "said she contacted the FBI" (KSL F7). But in KOAA F6 and KUTV F10 she tells it the other way round: she first reached the girl's mother, and then ("within about 10 minutes", KOAA) an FBI agent from Salt Lake City called her. KSL F16 reads the charges as a tip "from an individual who had been playing an online game", with no parent. | Optional: "The parent's warning reached the FBI." |
| By 1 Nov the FBI had a tip about her possible location | 07.07 | confirmed | DOJ S2: "On Nov. 1, the FBI received a tip about the possible location of the minor victim". The parent says the girl first wrote to her on 31 October (KOAA F6). | - |
| On the call she said she met him online in May 2025, was taken from Utah to Oregon, her phone was thrown in a river, she was told she could not leave, and there was violence in the home | 08.02 | confirmed | KUTV F14: "During the call, the girl told agents she had met Adam Hunter Harmel on social media in May 2025 and that he had driven from Oregon to Utah to pick her up. She said he took her to Oregon and told her she could not leave." KSL F16 continues the same account from the charges: the phone in the river, the knife, "very violent and aggressive". | - |
| She showed them a knife he allegedly kept "near the bed" | 08.03 | partly | The knife on the call: confirmed (01.04). Where he kept it: DOJ S2, "As alleged in court documents, Harmel kept a knife under his pillow to prevent the minor victim from escaping." "Near the bed" is a loose paraphrase of the official wording. | "...a knife Harmel allegedly kept under his pillow..." |
| That afternoon, officers went to Huntington | 08.09 | confirmed | FBI S1: "She was located this afternoon in Oregon". (The Director's quotation begins "Tonight", for when she was brought to safety.) The town: KPTV S4 (Oregon State Police). | - |
| Oregon State Police, with the FBI and partners, recovered the 17-year-old from the Huntington home on 1 Nov | 09.01 | confirmed | FBI S1 (Oregon law enforcement with FBI Salt Lake City and the Rich County Sheriff's Office; thanks Oregon State Police); DOJ S2 ("recovered by law enforcement at the residence on Nov. 1"); KPTV S4 (troopers at the Huntington home). The parent's account: with the man away, the girl ran up the basement stairs and out the front door, where a trooper met her (KUTV F10; KOAA F6). | - |
| Protective custody and medical attention | 09.02 | partly | Protective custody: KPTV S4 only, from Oregon State Police ("took the teen into protective custody"). Medical: Fox News S5 ("took her for medical treatment"); KOAA F6, from the complaint ("medical treatment and evaluation"). | "She was taken into protective custody, Oregon State Police said, and taken for medical treatment." |
| Arrested separately during a traffic stop in Ontario, Oregon, roughly thirty miles from the home | 09.03 | partly | Traffic stop in Ontario: KPTV S4 (Oregon State Police), Fox News S5, KUTV F5. Separately: KUTV F1 ("Harmel, who was not home at the time, was taken into custody in Ontario, Oregon, the same day"); KUTV F5 ("shortly after OSP troopers assisted with the recovery"); the parent's account (KUTV F10). **Against it:** FBI S1, "She was located this afternoon in Oregon with a 39-year-old male, who was taken into custody without incident." Distance: no page read gives one; 27 miles straight line by my calculation. | "Harmel, who was not at the home, was arrested the same day during a traffic stop in Ontario, Oregon, about thirty miles away." |
| Found alive and brought to safety | 09.05, 12.04 | confirmed | FBI S1: "safely recovered"; "brought a minor who had been missing for a year and a half to safety". | - |
| 2 Nov complaint; charge of transporting a minor across state lines with intent to engage in criminal sexual activity | 10.01 | confirmed | DOJ S2; docket F9 (D. Utah 2:26-mj-00872, complaint filed 2 Nov 2026). DOJ's wording: "transportation with intent to engage in criminal sexual activity". | - |
| 4 Nov initial appearance in federal court in Boise | 10.02 | confirmed | DOJ S2: "initial appearance on the complaint on Nov. 4 at the U.S. District Courthouse in Boise, Idaho"; docket F9 (D. Idaho 1:26-mj-00284, Rule 5(c)(3) initial appearance, 4 Nov). | - |
| The complaint alleges grooming, transportation, confinement and abuse; the Justice Department described online spaces used to exploit children; Among Us is not documented as the grooming platform | 10.03 | confirmed | DOJ S2: "groomed on gaming platforms that are commonly used by Nihilistic Violent Extremist (NVE) Groups members to solicit sexually explicit photos and maiming photos. The grooming then transitioned to other social media applications." No source names Among Us as a grooming platform; a law-enforcement source told Fox News S5 she met him on Snapchat. Note that the DOJ does say grooming began on (unnamed) gaming platforms; the line stays accurate because it speaks only of Among Us. | - |
| As of 7 Nov no reported conviction; presumed innocent | 10.04 | changed_since_cutoff | Still no conviction, plea or trial date found (18 Dec). But on 10 Nov a grand jury in Utah indicted him (docket F9: D. Utah 1:26-cr-00076, indictment filed 10 Nov, Judge David Barlow; KSL F11; IdahoNews F2), and the same day a judge in Boise ordered him held pending trial (IdahoNews F2). | "And one legal distinction must remain clear: a charge is an accusation. On November 10, a federal grand jury in Utah indicted Harmel on the same count, and he is being held until trial. There has been no conviction. He is presumed innocent unless proven guilty in court." |
| The case is still developing | 10.05 | changed_since_cutoff | Still true. Since the cutoff: the indictment, the detention order, the move to a Utah judge (KUTV F1), and an FBI appeal for other possible victims (KSL F25, 2 Dec). | "The case is still developing. The FBI has asked any other possible victims to come forward, and there may be evidence, testimony, and legal proceedings we do not yet know about." |
| Investigators verified crucial details; police went to the home | 11.03 | confirmed | KUTV F5: "a search warrant executed corroborated information the teenager provided on the call"; DOJ S2. | - |
| On day 521 the search ended with a rescue | 12.07 | confirmed | 521 days elapsed (arithmetic above). She went late on 29 May (phone off at 9.52pm) and was found gone the next morning (Guardian S6), so with 30 May as her first day missing, 1 November is day 521. Counted from 29 May as day 1 it would be day 522. | Optional: "After 521 days, the search finally ended with a rescue." |

## Updates since the 7 November 2026 cutoff

1. **Indictment, 10 November 2026.** A federal grand jury in the District of Utah returned a one-count indictment
   (transportation with intent to engage in criminal sexual activity). Docket F9: "INDICTMENT as to Adam Hunter Harmel
   (1) count(s) 1. Assigned to Judge David Barlow", filed 10 Nov 2026, case 1:26-cr-00076. KSL F11: indicted "on
   Tuesday". This settles the earlier "10 or 11 November". The charge is unchanged.
2. **Detained until trial, 10 November.** At the hearing in Boise the judge denied release: "The judge ultimately
   ruled that Harmel remains in detention pending trial. No trial date or location has been set at this time."
   (IdahoNews F2.) The Idaho magistrate case (1:26-mj-00284) holds the 4 Nov appearance and an order of temporary
   detention (docket F9).
3. **The case is in Utah.** "Those cases were closed, and another was opened in Utah. The case has been reassigned to
   a Utah-based judge." "As of Thursday afternoon, no additional hearings for Harmel had been scheduled." (KUTV F1,
   12 Nov.) The Utah magistrate had set an initial appearance for 23 Nov 2026 at 2 p.m. (docket F9, order of 9 Nov,
   in the complaint case closed on 10 Nov); whether it took place is not in what was read.
4. **No plea, trial date or conviction** found in the docket listing or in any page read (checked 18 Dec 2026).
5. **The detention motion (9 Nov)**, as reported: prosecutors allege he sought other minors, "attempted to abduct at
   least one other minor", was under an Oregon protective order (issued March 2025) over an allegation involving a
   child under 12, and that a family member knew of the girl's situation and warned him when police arrived on 1 Nov.
   KSL F11 (11 Nov); IdahoNews F2. These are allegations about uncharged conduct and unnamed people; the defence
   called some of them "speculative at best".
6. **FBI appeal for other victims.** The FBI made a webpage asking other possible victims to come forward (KSL F25,
   2 Dec, quoting it). The page itself was not found.
7. **The other player's family spoke** (KSL F7, 12 Nov; KUTV F10, 11 Nov; KOAA F6, 16 Nov; AZFamily F24 is KSL's
   story, 18 Nov). Their account: the game contact began about 15 Oct; the chat moved to Discord; on 31 Oct the girl
   wrote to the boy's mother; she knew only the town and county; the mother found the house through property records
   and listing photos, which the girl confirmed; the mother reached the girl's mother, and an FBI agent then called
   her; a video call was arranged and monitored; with the man out, the girl ran up the basement stairs and out the
   front door to a waiting trooper while the mother watched on the call. This is the family's account, not the
   court's; they have spoken publicly by name, and the film keeps them unidentified (`DECISIONS.md`).
8. **Corrections and conflicts in the coverage.** FOX 13 F4 (4 Nov) called the complaint an "indictment"; there was
   none until 10 Nov. The FBI's release says she was located "with a 39-year-old male"; the Oregon State Police,
   KUTV and the family say he was away and stopped in Ontario. No outlet's correction was found.

## What remains blocked

- **The filings themselves** (complaint and FBI affidavit, detention motion, indictment) were not read: CourtListener's
  docket pages and API were not reachable (the API refused without credentials) and PACER is not available. The
  docket entries above are from the RECAP search listing only.
- **The District of Utah copy of the 4 Nov release** (justice.gov/usao-ut) returns an empty page through the reader.
- **AP, Newsweek and FOX 13** are blocked by the reader (403, rate block); **Baker City Herald** and **CNY Central**
  did not respond; **East Oregonian** (login wall), **East Idaho News** and **TweakTown** (Cloudflare) were refused.
- **The FBI's victim-appeal page** was not found.
- No other route was tried for any of these.

## For the author: lines that need your decision

| Lines | What to decide |
| --- | --- |
| 10.04 | Out of date: indicted 10 Nov, held until trial; still no conviction. Suggested wording in the table. |
| 10.05 | Still true; you may add the FBI's appeal for other victims. |
| 09.03 | The FBI's release says she was found "with" him; the police, KUTV and the family say he was away and arrested separately. "Reporting places that stop roughly thirty miles from the home": no report read gives the distance; 27 miles straight line is my figure. Reword or keep "separately" knowingly. |
| 09.02 | Protective custody rests on one outlet (KPTV, from Oregon State Police); medical treatment on two. Consider attributing. |
| 08.03 | "Near the bed": the official wording is "under his pillow". |
| 02.01 | Garden City is where she was reported missing from (FBI); the complaint has the pickup in Perry, and a prosecutor called Perry her home. |
| 02.02 | Her mother's interview is real (Dateline via the Guardian; Fox News), but "belongings left behind" is half right: a jacket was left, other things were packed and taken. Also weigh KUTV's report questioning some of the mother's claims. |
| 05.06 | Prosecutors do say why he gave her the phone: to control whom she could reach. |
| 06.05 | "Pointed the other player toward information": she sent him news articles about her disappearance (KUTV only, from the court documents). |
| 07.02 | Court documents: the teen and his parent contacted the FBI. The parent's account: she reached the girl's mother first and the FBI called her. Both fit "the parent contacted the FBI"; your call whether to soften it. |
| 12.07 | Holds if 30 May, her first full day missing, is day 1 (she went late on 29 May); "after 521 days" avoids the question. |
| 06.03 | The shorthand is shown in headlines (Inside Edition, Malwarebytes, AZFamily/KSL), not in any viral post read; "headlines" is safer than "viral posts". |
| 04.02, 06.06 | Now confirmed, but the same sentence in the complaint has her saying she had run away. The narration leaves that out; 02.05 already handles it. |
| 10.01, 10.02 | Accurate; the on-screen "NOV 2 — COMPLAINT FILED / NOV 4 — FIRST APPEARANCE" can gain "NOV 10 — INDICTED". |

Also noticed, not facts: the script's source anchors for chapters 05-07 cite "People", which is not among its seven
sources; the audio directions for chapters 02 and 04 cue on lines ("Then she was gone.", "But the search did not
stop.") that are not in the narration.
