"""Apply the coordinator's approved changes (C2-C7, G3 note, third-pass entry) to SCRIPT_V3.md.
NOT RUN: the permission check refused the edit. Run only with the user's approval:
  python3 -I <this file> design/script/SCRIPT_V3.md && python3 tools/script_readthrough.py
Every anchor must occur exactly once, or nothing is written."""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
orig = s
def rep(old, new):
    global s
    c = s.count(old)
    if c != 1:
        sys.exit(f'anchor count {c} for: {old[:100]!r}')
    s = s.replace(old, new)

# C2: 5:17 and claim 48
rep('| 5:17 | What is not in dispute: drugs were found in luggage she had checked. She was arrested',
    '| 5:17 | What her brother and the authorities both say: drugs were found in luggage she had checked. She was arrested')
rep('| 48 | Drugs were found in luggage she had checked; she was arrested in 2014 and charged with smuggling | 5:21 | S1 l.8-9; S5 l.639-641; PDF ch 05 |',
    '| 48 | What her brother and the authorities both say: drugs were found in luggage she had checked; she was arrested in 2014 and charged with smuggling | 5:17-5:21 | S1 l.8-9; S5 l.639-641; PDF ch 05. Her brother: S5 l.668-669 and S1 l.35 ("in the lining of the purses"). The authorities: "Chinese authorities say" (A01, NYT). Not said as "not in dispute": one quote of Tim\'s (Spokesman-Recorder, 7 Nov 2025, MEDIA_CATALOGUE A22) has the purses "falsely claimed to contain drugs", an outlier against every other account of his (S1, S5, IN-15) |')

# C3: 11:10 rights fallback, claim 78a, third-pass bullet, licences gate
rep('pushed in to a medium close-up (IN-16); fallback without a Reuters licence: his voice over void_stage `chair`, the push continuing |',
    'pushed in to a medium close-up (IN-16). Without a Reuters licence neither his picture nor his voice is used: see the ↳ row |')
rep('\n| 11:24 | That July, though he had told the commission',
    '\n| ↳ if IN-16 is not licensed | "I made a promise to him to bring her home," he told the New York Post that May. | void_stage `chair`, the push continuing | Tim Hunt to the New York Post, 11 May 2026 (MEDIA_CATALOGUE A12, read in AOL\'s syndication): "My dad just passed away, January 25, and I made a promise to him to bring her home." Print only, read by the narrator and attributed. Reuters\' print story (A11) does not carry the promise, and Reuters\' audio over our picture would still need Reuters\' licence. Runs about 8 s shorter | Silence; then, faint, the institutional tick |'
    '\n| 11:24 | That July, though he had told the commission')
rep('Reuters needs a licence; without one, his voice plays over the empty chair.',
    'Reuters needs a licence. Without one, the narrator reads the promise as he gave it to the New York Post, over the empty chair (changed 28 Nov, afternoon: Reuters\' audio would need the same licence).')
rep('\n| 79 | That July he went back,',
    '\n| 78a | Tim promised his father he would bring her home | 11:10 | IN-16 178.0-193.9 s (Tim, Reuters video, May 2026, heard). The Reuters print story (A11) does not carry it, so the description cites the video (YouTube 3hAJRbAkiCo). Fallback: A12 (NY Post, 11 May 2026: "I made a promise to him to bring her home"), read and attributed. Corroborated by Rep. Smith, 22 Sep 2026 (D04: Tim "has continued the fight their father began, promising to do everything he can to bring Dawn back to her family") |'
    '\n| 79 | That July he went back,')
rep('- **Licences.** NBCUniversal for IN-14 and IN-15, with no on-screen bug or credit; otherwise their ↳ fallbacks.',
    '- **Licences.** NBCUniversal for IN-14 and IN-15, and Reuters for IN-16, with no on-screen bug or credit; otherwise their ↳ fallbacks.')

# C4: 1:24 and claim 23
rep('She and their mother liked to enter sweepstakes, he told Reuters. | evidence_table `entries`',
    'She loved entering sweepstakes with their mother, he told Reuters. | evidence_table `entries`')
rep('| 23 | She and their mother liked to enter sweepstakes, he told Reuters | 1:24 | PDF ch 01 (S3); A11 |',
    '| 23 | She loved entering sweepstakes with their mother, he told Reuters | 1:24 | PDF ch 01 (S3); A11, Reuters\' text read in full 28 Nov in Arab News\' syndication (11 May 2026): "loved entering sweepstakes with her mother" |')

# C5: 13:13, claim 89, publication gate
rep('Her family is still asking for her release on humanitarian grounds. | the real photograph returns',
    'Her family, and the State Department, are still calling for her release on humanitarian grounds. | the real photograph returns')
rep('| 89 | As of November 2026 she is still in prison in China; her family still seeks humanitarian release | 13:13 | S2 l.182-194; S6 and S4 per the ledger; MEDIA_CATALOGUE status check of 28 Nov 2026. Publication gate |',
    '| 89 | As of November 2026 she is still in prison in China; her family, and the State Department, are still calling for her release on humanitarian grounds | 13:13 | S2 l.182-194; S6 and S4 per the ledger; MEDIA_CATALOGUE status check of 28 Nov 2026; Pulse, 14 Oct 2026 (A19: "Hunt remains imprisoned"). The State Department to NBC News, 24 Sep 2026 (A23): it "will continue to call for their unconditional release on humanitarian grounds". Publication gate: recheck both before upload |')
rep('If anything has changed, rewrite 13:13 and the ending before release. Never predict a release.',
    'If anything has changed, rewrite 13:13 and the ending before release. Never predict a release. Recheck too that the State Department still calls for her release on humanitarian grounds (the last statement we hold is to NBC News, 24 Sep 2026, MEDIA_CATALOGUE A23). If that cannot be confirmed, 13:13 goes back to "Her family is still asking for her release on humanitarian grounds."')

# C6: P03 is IN-7
rep('| Photo P03 (Hunt family, published via Reuters and NBC News, 14 May 2026). Family permission first, and confirm the sitters and the date with them; fallback P12 (holiday photo, same three) |',
    '| Photo P03 = IN-7, in hand (`06_dawn_family_holiday.jpg`): captioned "Dawn Michelle Hunt with her mother and older brother in Chicago in 1991" (Hunt family via Reuters; NBC News, 14 May and 24 Sep 2026). Family permission first, and confirm the sitters and the date with them; fallback P02 or IN-4 (portraits) |')
rep('Confirm the sitters and the date with the family. Fallback P12 (the holiday photo of the same three), or P02/P01 (portraits).',
    'Already in hand as IN-7 (`06_dawn_family_holiday.jpg`, 1860x1391): NBC News (24 Sep 2026) and Reuters print the same picture as the 1991 photo, so P12 and Pulse\'s P05 are not separate fallbacks. Confirm the sitters and the date with the family. Fallback P02 or IN-4 (= P01) (portraits).')

# C7: claims-table additions
rep('the year 2017 from the PDF fact base (S3, S6) |',
    'the year 2017 from the PDF fact base (S3, S6); Pulse, 14 Oct 2026 (A19: "three years in detention awaiting trial. In 2017 ... sentenced her to death with a two-year reprieve") |')
rep('No date for the reduction is given, so none is said |',
    'No date for the reduction is given, so none is said. Pulse, 14 Oct 2026 (A19): "later commuted to life imprisonment", again with no date |')
rep('Never exact, never a court finding, never a street value |',
    'Never exact, never a court finding, never a street value. Pulse re-read 28 Nov: still no figure (A19) |')
rep('PDF fact check: "Disputed". Left unresolved; no departure city is named |',
    'PDF fact check: "Disputed". Left unresolved; no departure city is named. The re-edited version of his 2024 statement that the official hearing page links (MEDIA_CATALOGUE D02, D15) carries the same note in its body text |')
rep('recheck S3 itself before lock (the narration reads correctly either way) |',
    'recheck S3 itself before lock (the narration reads correctly either way). A11 re-read in full 28 Nov: Arab News credits the text to Reuters, and the ministry is paraphrased ("stated that ..."), not quoted; reuters.com itself is still unread (CAPTCHA) |')
rep('S2 l.184 ("Our government requested humanitarian release for Dawn in May of 2025"). Attributed; no "formally" |',
    'S2 l.184 ("Our government requested humanitarian release for Dawn in May of 2025"). Attributed; no "formally". Reuters, 11 May 2026 (A11: "Advocates say the State Department has made a formal request ... to be released on humanitarian grounds"); the State Department to NBC News, 24 Sep 2026 (A23): it "will continue to call for their unconditional release on humanitarian grounds" |')
rep('He was 92 years old."). No birth year is given',
    'He was 92 years old."); Rep. Smith\'s release of the same statement, chrissmith.house.gov, 22 Sep 2026 ("without ever seeing her come home"); Pulse, 14 Oct 2026 (A19: "died aged 92. He never saw his daughter come home"); Reuters, 11 May 2026 (A11: "his father died in January without seeing his daughter freed"). No birth year is given')
rep('S2 l.34 ("I visited her in July of this year"); S5 l.1273-1274 |',
    'S2 l.34 ("I visited her in July of this year"); S5 l.1273-1274; NBC News, 24 Sep 2026 (A23): he visited her "two months ago for the first time since 2024" (said to reporters on 23 Sep 2026) |')
rep('| 11:38 | S2 l.40-48, paraphrased ("he described") |',
    '| 11:38 | S2 l.40-48, paraphrased ("he described"). "Frail" is also his spoken word to reporters on 23 Sep 2026 (NBC News, 24 Sep 2026, A23) |')
rep("S1's ledger link is dead; use the chrissmith.house.gov or cecc.gov copy (MEDIA_CATALOGUE D02).",
    "S1's ledger link is dead; use the chrissmith.house.gov copy or cecc.gov's \"29 Aug 2024\" file (MEDIA_CATALOGUE D02), which match S1 line for line. cecc.gov's \"19 Sept 2024\" file is a re-edit, and S1's line numbers do not apply to it.")

# Not C1: one line in G3
rep('clause breaks at 4:18 (the GPO comma after "flight") and 8:35 (before "because").',
    'clause breaks at 4:18 (the GPO comma after "flight") and 8:35 (before "because"). RFA (MEDIA_CATALOGUE A03, 18 Sep 2024) prints the 4:13 words as "her Australian flight" where the GPO has "her Australia flight": settle it by ear at about 52:25 before the hold is typed, and type what he said.')

# Third pass: dated entry after the 11:10 bullet
rep('(changed 28 Nov, afternoon: Reuters\' audio would need the same licence).\n',
    '(changed 28 Nov, afternoon: Reuters\' audio would need the same licence).\n'
    '- **28 Nov, afternoon: the eight sources the author sent.** All eight were read in full: Pulse, 14 Oct 2026; Rep. Smith\'s 2026 opening statement; Tim\'s 2024 written testimony; the CECC 2025 Annual Report; RFA, 18 Sep 2024; the Spokesman-Recorder, 7 Nov 2025; Reuters via Arab News, 11 May 2026; NBC News, 24 Sep 2026. Notes: archive/notes/sources_2026-11-28.md; catalogue A22, A23, D15, D16.\n'
    '  - 5:17: "What is not in dispute" became "What her brother and the authorities both say". One quote of Tim\'s (Spokesman-Recorder) has the purses "falsely claimed to contain drugs", so "not in dispute" was no longer strictly true.\n'
    '  - 11:10: a real rights fallback. Reuters\' audio over our picture would still need Reuters\' licence, and Reuters\' print story does not carry the promise, so the ↳ row has the narrator read the promise he gave the New York Post. Claim 78a added.\n'
    '  - 1:24: "She loved entering sweepstakes with their mother": Reuters\' own wording.\n'
    '  - 13:13: "Her family, and the State Department, are still calling for her release on humanitarian grounds" (the State Department to NBC News, 24 Sep 2026). The publication gate rechecks it before upload.\n'
    '  - 1:14: P03 is IN-7, already in hand (NBC News and Reuters print it as the 1991 photo), so P12 is not a separate fallback.\n'
    '  - Claims 14, 15, 23, 45, 47, 48, 57, 75, 77, 79, 82 and 89 carry the new sources. The description\'s S1 link is made exact.\n'
    '  - Not changed: the held words "her Australia flight" (4:13). RFA prints "Australian", and G3 now says to settle it by ear.\n'
    '  - Length: about +3 s net (5:17 +1 s, 13:13 +2 s). The IN-16 fallback runs about 8 s shorter than the clip.\n')

assert s != orig
open(p, 'w', encoding='utf-8').write(s)
print('ok', len(orig), len(s))
