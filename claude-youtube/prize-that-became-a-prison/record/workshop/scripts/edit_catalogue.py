import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
orig = s
N = 'archive/notes/sources_2026-11-28.md'

def rep(old, new):
    global s
    c = s.count(old)
    if c != 1:
        sys.exit(f'anchor count {c} for: {old[:90]!r}')
    s = s.replace(old, new)

# V01: official page, channel, no other recording
rep('| author | full ~350-900 MB at 1080p (est); clips ~3-5 MB/min |',
    ' **Official page (re-checked 28 Nov):** D15 embeds this stream and links channel `UCRAT_7MIzUolORlJhYBTzHA` (= @ChinaCommission; oEmbed and watch page: "Streamed live on Sep 18, 2024", 1,702 views). It is the only official recording found: no C-SPAN program, no mp4 or audio on cecc.gov, house.gov or docs.house.gov (' + N + ', part D) | author | full ~350-900 MB at 1080p (est); clips ~3-5 MB/min |')

# P03
rep('| Dawn at about 20 with her mother and Tim: the best "before" image |',
    '| Dawn at about 20 with her mother and Tim: the best "before" image. **= IN-7, already in hand** (`06_dawn_family_holiday.jpg`, 1860x1391): NBC News, 24 Sep 2026 (A23) prints the same Christmas-tree picture with this caption, and Arab News/Reuters (A11) captions it "...in Chicago, Illinois, U.S., in 1991. (REUTERS)". P12 and P05 are very likely the same photograph, so neither is a separate fallback |')

# P05
rep('| family Christmas, before 2014 |',
    '| family Christmas, before 2014; very likely = P03 / IN-7 (not viewed: the image host refused the reader on 28 Nov) |')

# P12
rep('Dawn between her brother and mother; very likely the same picture as Pulse\'s "Christmas photo" (P05) |',
    'Dawn between her brother and mother; very likely the same picture as Pulse\'s "Christmas photo" (P05), and by its description (brother left, Dawn centre, mother right) the same as P03 / IN-7 |')

# A03
rep('| News © RFA | "Through tears, Hunt ... said the case \'isn\'t political.\'" Embeds V09; carries P01 | here | - |',
    '| News © RFA | By Alex Willemyns, edited by Malcolm Foster. "Through tears, Hunt ... said the case \'isn\'t political.\'" Prints his spoken line as "waiting to board her **Australian** flight" (GPO: "Australia flight"; settle by ear on V01 before typing the 4:13 hold). Embeds V09; carries P01. Read in full 28 Nov (' + N + ') | here | - |')

# A11
rep('scammers "gifted her purses and a new suitcase". MFA and State Department positions (D11, D12) | copy here;',
    'scammers "gifted her purses and a new suitcase" that she carried "on a flight out of the country". MFA and State Department positions (D11, D12). Arab News credits "Reuters" (no individual byline; dateline BEIJING) and carries P03 captioned "(REUTERS)". **Tim\'s promise to his father is not in the print text**: it is only in the video (V10 / IN-16). Read in full 28 Nov | copy here;')

# A19
rep('| News © | **does not contain the 4.5-lb figure** (cite A01 for it); carries P05 and P06 | here | - |',
    '| News © | By Gloria Adesanya (page metadata; SEO title "How Dawn Michelle Hunt\'s dream trip ended in a Chinese prison"). **does not contain the 4.5-lb figure** (cite A01 for it; re-checked 28 Nov). No direct quotes at all. Gives 2017 for the sentence, "later commuted to life", and Gene\'s death on 25 Jan 2026 at 92. Its headline wrongly makes Australia the prize, and "tumours in her uterus and ovaries" overstates the testimony. Carries P05, P06 and an uncredited portrait captioned "Dawn Michelle Hunt" (not viewed) | here | - |')

# A21: Spokesman-Recorder now read
rep('Spokesman-Recorder (7 Nov 2025) https://spokesman-recorder.com/2025/11/07/black-americans-jailed-in-china ;',
    'Spokesman-Recorder (7 Nov 2025): read 28 Nov, now A22 ;')

# A22, A23 after A21 (anchor: start of Documents section)
rep('\n\n### Documents\n',
    '\n| A22 | Article | Minnesota Spokesman-Recorder "Trapped abroad: Families speak out on two Black Americans jailed in China" (Jasmine McBride) | 7 Nov 2025 | Spokesman-Recorder | https://spokesman-recorder.com/2025/11/07/black-americans-jailed-in-china/ | News © | Spells her "Dawn Mitchell Hunt" throughout. Tim: "She was detained at the airport en route to Australia because the purses she carried were falsely claimed to contain drugs ... her communication with us has been extremely limited." (an outlier: every other account of his has the drugs in the linings) / "Call your senator, call your congressman." / "We\'ve been in this fight for over 11 years". Lead image: photo 05 (IN-6), uncaptioned and uncredited; the man is not named. The Wells paragraphs are a separate case | here | - |\n'
    '| A23 | Article | NBC News "As Trump and Xi meet, families of Americans detained in China hope for help" (Abigail Williams, Jennifer Jett) | 24 Sep 2026 | NBC News | https://www.nbcnews.com/world/asia/trump-xi-meet-families-americans-detained-china-hope-help-rcna599140 ; the family\'s full-page save https://freedawnmichelle.com/wp-content/uploads/2026/09/NBCNEWS_20260924_164912.pdf (no text layer: read in full from a page render, 28 Nov) | News © | Tim, to reporters on Wed 23 Sep 2026 (V21): visited her "two months ago for the first time since 2024"; she was "frail"; "Mentally as well, she has deteriorated so much ... It\'s like talking to a different person." / "They are both sick. They both need to come home." State Department: has raised both cases with senior Chinese officials, "calling for their immediate release", and "will continue to call for their unconditional release on humanitarian grounds". Only Chen and Min Zin are described as designated "wrongfully detained". Photos: P01 / IN-4 (the Dawn half of a split with Wells Jr., "Supplied to NBC News") and P03 / IN-7 ("Hunt family via Reuters") | here (render) | 1 p. |\n\n### Documents\n')

# D02
rep('https://chrissmith.house.gov/UploadedFiles/2024-09-18-_Written_Testimony_of_Tim_Hunt.pdf | public record',
    'https://chrissmith.house.gov/UploadedFiles/2024-09-18-_Written_Testimony_of_Tim_Hunt.pdf (re-read 28 Nov: identical to S1). **A re-edited version** is the one the official hearing page (D15) links: http://www.cecc.gov/sites/evo-subsites/cecc.house.gov/files/evo-media-document/Tim%20Hunt%20written%20submisison%20to%20CECC%20hrearing%2019%20Sept%202024.pdf (3 pp., headed 18 Sep 2024; no cover letter, phone or e-mail; the Qingdao footnote is merged into the body; S1\'s line numbers do not apply to it) | public record')

# D04
rep('"Gene\'s greatest wish was to see his daughter free" | here | - |',
    '"Gene\'s greatest wish was to see his daughter free". Excerpts also on Smith\'s site, 22 Sep 2026: https://chrissmith.house.gov/news/documentsingle.aspx?DocumentID=415851 (embeds V03; adds "Her brother, Tim Hunt, is with us today and has continued the fight their father began, promising to do everything he can to bring Dawn back to her family. Dawn is reportedly in declining health...") | here | - |')

# D15, D16 after D14 (anchor: Social posts header)
rep('\n\n### Social posts and forums\n',
    '\n| D15 | Hearing page | CECC "Bringing Home Americans Detained in China", official page of the 2024 hearing | 18 Sep 2024 | CECC | https://www.cecc.gov/events/hearings/bringing-home-americans-detained-china | PD | 10:00 am, 106 Dirksen Senate Office Building. "The hearing can be viewed on the CECC\'s YouTube Channel"; embeds V01; links the GPO transcript (D01), the opening statements, the four witnesses\' testimony (Tim\'s is the re-edited version in D02) and seven submissions. No video or audio file. No C-SPAN program found for this hearing (c-span.org refuses this machine: check by hand); the House repository (docs.house.gov) lists no CECC event that day; the congress.gov joint event LC73555 was not readable here (bot check) | here | - |\n'
    '| D16 | Report | CECC 2025 Annual Report | Dec 2025 | CECC (GPO 58-857) | https://www.cecc.gov/sites/evo-subsites/cecc.house.gov/files/2025-12/fullcecc2025.pdf | PD | 284 pp. Names Dawn once, in an Executive Summary recommendation (about pp. 33-34): "Pass the Nelson Wells Jr. and Dawn Michelle Hunt Unjustly Detained in China Act (H.R. 5491)" (the title without "Communist"). The Criminal Justice box "United States Citizens Arbitrarily Detained in China" (about pp. 96-97): "at least 20 Americans were wrongfully detained", three released in November 2024; no detail of her case | here | - |\n\n### Social posts and forums\n')

# IN-4, IN-6, IN-7
rep('| "Courtesy of the Hunt Family", as credited by Radio Free Asia | |',
    '| "Courtesy of the Hunt Family", as credited by Radio Free Asia | = P01; also the Dawn half of NBC News\' split lead image of 24 Sep 2026 (A23), "Supplied to NBC News" |')
rep('| the man is NOT identified in the source: never name him on the strength of this photo |',
    '| the man is NOT identified in the source: never name him on the strength of this photo. The Spokesman-Recorder (A22) used it as its lead image, uncaptioned and uncredited, without naming him |')
rep('| the press describes this photo as Dawn with Tim and their late mother; the source file does not name them |',
    '| the press describes this photo as Dawn with Tim and their late mother; the source file does not name them. **= P03**: NBC News, 24 Sep 2026 (A23), prints the same picture as "Dawn Michelle Hunt with her mother and older brother in Chicago in 1991. Hunt family via Reuters" |')

# NBC lead now readable
rep('**Needs the author:** the article text (a PDF or a text copy) to check for quotes.',
    '**Now read (28 Nov): see A23.** The saved PDF has no text layer, but a full-page render of it was read in full. Quotes and the State Department\'s statement are in A23 and ' + N + '.')

# Reachability note
rep('**What this machine can reach.**',
    '**What this machine can reach.** Re-checked 28 Nov (afternoon): `chrissmith.house.gov`, `www.cecc.gov` and `freedawnmichelle.com` are still refused directly (CONNECT 403), and the reader works for all three. The reader\'s screenshot service (served from `storage.googleapis.com`) renders a PDF that has no text layer.')

# Conflicts
rep('- **The humanitarian request:** 16 May 2025 (family site), "May of 2025" (Tim, NBC Chicago, CNN). Consistent.',
    '- **The humanitarian request:** 16 May 2025 (family site), "May of 2025" (Tim, NBC Chicago, CNN). Consistent. In Sep 2026 the State Department told NBC News it "will continue to call for their unconditional release on humanitarian grounds" (A23).\n'
    '- **"Australia flight" or "Australian flight" (2024, spoken):** the GPO has "her Australia flight"; RFA (A03) has "her Australian flight". The 4:13 hold types these words: settle it by ear on V01 (about 52:25).\n'
    '- **Were the drugs in the purses?** Every account of Tim\'s has them sewn into the linings (D01, D02, IN-15), except one quote in the Spokesman-Recorder (A22): "falsely claimed to contain drugs". Treat it as an outlier.\n'
    '- **Pulse (A19)** makes Australia the prize in its headline (its body correctly says Hong Kong), and turns "possibly ovarian cancer" into "tumours in her uterus and ovaries". Never cite Pulse for either.\n'
    '- **The bill\'s title:** the CECC 2025 Annual Report (D16) drops "Communist"; congress.gov keeps it. Use congress.gov.')

assert s != orig
open(p, 'w', encoding='utf-8').write(s)
print('ok', len(orig), len(s))
