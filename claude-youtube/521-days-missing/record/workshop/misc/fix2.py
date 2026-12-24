import sys
p='FACTCHECK.md'
s=open(p).read()
pairs=[
# verdict list
("""a sequel), and about a dozen lines need a small change of wording or a decision: 02.01, 02.02, 05.06, 06.05, 07.02,
08.02, 08.03, 09.02, 09.03, 12.07.""",
"""a sequel), and about a dozen lines need a small change of wording or a decision: 02.01, 02.02, 05.06, 06.03, 06.05,
07.02, 08.03, 09.02, 09.03 (12.07 holds; see the arithmetic)."""),
# arithmetic
("""| 29 May 2025 to 1 Nov 2026 | **521 days** elapsed. If 29 May is day 1, 1 November is day 522; "on day 521" (12.07) holds only if 29 May is day 0.""",
"""| 29 May 2025 to 1 Nov 2026 | **521 days** elapsed. If 29 May is day 1, 1 November is day 522. But she went late in the evening of 29 May (her phone shut off at 9.52pm) and her family found her gone the next morning (Guardian S6), so counting 30 May, her first full day missing, as day 1, 1 November is day 521: "on day 521" (12.07) holds."""),
# 01.01
("""KSL F16: "The individual then video-called the other user". Fox News S5: the FBI "monitored a Nov. 1 video call". | - |""",
"""Fox News S5: the FBI "monitored a Nov. 1 video call". KSL F16 also reports the video call ("The individual then video-called the other user"), though in KSL's telling the caller is the game player, not a parent, and agents are not mentioned. | - |"""),
# 01.04
("""| KUTV F14 and KSL F16 (above) for the parent and the agents. Knife:""",
"""| The parent and the agents: KUTV F14, from the court documents (above); KOAA F6, the parent's account ("she was on a video call with the girl during the rescue"); Fox News S5 (the FBI "monitored" the call). KSL F16 does not support the parent: it has "the individual" who played the game make the call. Knife:"""),
# 06.03
("""| Viral shorthand: she asked for help in Among Us | 06.03 | confirmed | Inside Edition S7 headline: "Teen Held Captive Asked For Help In Online Video Game: FBI". | - |""",
"""| Viral shorthand: she asked for help in Among Us | 06.03 | partly | The shorthand is in headlines: Inside Edition S7, "Teen Held Captive Asked For Help In Online Video Game: FBI" (its text names Among Us); Malwarebytes F20, "Missing teen rescued after finding help through Among Us chat"; AZFamily F24 (KSL's story), "'Among Us' game chat helps lead to FBI arrest". No social-media post was read, so "viral posts" is not shown. | "What happened next is often compressed in headlines into a single line: she asked for help in Among Us." |"""),
# 07.02
("""the tip came from "a person whose minor child had met the girl" (KUTV F10; KSL F16). The parent's own account: she first reached the girl's mother, and "within about 10 minutes" an FBI agent from Salt Lake City called her (KOAA F6; KUTV F10).""",
"""the tip came from "a person whose minor child had met the girl" (KUTV F10). The parent herself: she "said she contacted the FBI" (KSL F7). But in KOAA F6 and KUTV F10 she tells it the other way round: she first reached the girl's mother, and then ("within about 10 minutes", KOAA) an FBI agent from Salt Lake City called her. KSL F16 reads the charges as a tip "from an individual who had been playing an online game", with no parent."""),
# 12.07
("""| On day 521 the search ended with a rescue | 12.07 | partly | 521 days elapsed; counted from 29 May as day 1, 1 November is day 522. | "After 521 days, the search finally ended with a rescue." |""",
"""| On day 521 the search ended with a rescue | 12.07 | confirmed | 521 days elapsed (arithmetic above). She went late on 29 May (phone off at 9.52pm) and was found gone the next morning (Guardian S6), so with 30 May as her first day missing, 1 November is day 521. Counted from 29 May as day 1 it would be day 522. | Optional: "After 521 days, the search finally ended with a rescue." |"""),
# decisions table
("""| 12.07 | "On day 521" counts 29 May as day 0. |""",
"""| 12.07 | Holds if 30 May, her first full day missing, is day 1 (she went late on 29 May); "after 521 days" avoids the question. |
| 06.03 | The shorthand is shown in headlines (Inside Edition, Malwarebytes, AZFamily/KSL), not in any viral post read; "headlines" is safer than "viral posts". |"""),
]
for a,b in pairs:
    n=s.count(a)
    if n!=1: sys.exit(f"{n} matches for: {a[:90]}")
    s=s.replace(a,b)
open(p,'w').write(s); print("ok")
