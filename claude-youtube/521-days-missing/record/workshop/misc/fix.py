import sys
def rep(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        n=s.count(a)
        if n!=1: sys.exit(f"{path}: {n} matches for: {a[:80]}")
        s=s.replace(a,b)
    open(path,'w').write(s)

rep('records/doj-opa-2026-11-04.md', [
("""Topic: National Security

Components: Office of the Attorney General; Federal Bureau of Investigation (FBI); National Security Division (NSD); USAO - Utah

Press Release Number: 26-1320""",
"""Topic

National Security

Components

Office of the Attorney General

Federal Bureau of Investigation (FBI)

National Security Division (NSD)

USAO - Utah

Press Release Number: 26-1320"""),
("""> **Removed:** nothing from the release text; it names no child or parent (it says "the minor victim" and "the
> victim's family"). Left out: the web page's navigation, share buttons and "Related Content" links to other
> releases.""",
"""> **Removed:** nothing from the release text; it names no child or parent (it says "the minor victim" and "the
> victim's family"). Left out: the web page's navigation, share buttons (including the word "Share" under the
> date) and "Related Content" links to other releases."""),
])

rep('records/docket-2026-11.md', [
("""> refused an unauthenticated request), and no filing (complaint, affidavit, detention motion, indictment) was read.
> Entry wording is the clerks', word for word; the layout is mine.""",
"""> refused an unauthenticated request), and no filing (complaint, affidavit, detention motion, indictment) was read.
> Entry wording is the clerks', word for word, and the case headers are the search page's words; the layout is mine.
> The District of Idaho results show no clerk's description, only the document's title and a snippet of its text,
> which the search page prints between ellipses; both are given as printed."""),
("""Date filed: November 2nd, 2026. Date terminated: November 10th, 2026. Assigned to: Magistrate Judge Daphne A. Oberg.
Parties: USA, Adam Hunter Harmel. Attorney: Jawayria Zarreen Auchter.""",
"""Date Filed: November 2nd, 2026. Date Terminated: November 10th, 2026. Assigned To: Daphne A. Oberg.
Parties: USA, Adam Hunter Harmel. Attorneys: Jawayria Zarreen Auchter."""),
("""Date filed: November 10th, 2026. Assigned to: Judge David Barlow. Parties: Pretrial Noticing, Adam Hunter Harmel, USA.
Attorneys: Pretrial Noticing, Jawayria Zarreen Auchter.""",
"""Date Filed: November 10th, 2026. Assigned To: David Barlow. Parties: Pretrial Noticing, Adam Hunter Harmel, USA.
Attorneys: Pretrial Noticing, Jawayria Zarreen Auchter."""),
("""Date filed: November 3rd, 2026. Parties: United States, Harmel.

| Filed | Doc | Entry |
| --- | --- | --- |
| Nov 4, 2026 | 5 (1 page) | Initial Appearance - Rule 5(c)(3)/Rule 32: "UNITED STATES OF AMERICA vs. Adam Hunter Harmel Idaho case #1:26-mj-00284-REP" |
| Nov 4, 2026 | 9 (2 pages) | Waiver of Rule 5(c)(3) Hearing: "2:26mj872-DAO Waiver of Rule 5 & 5.1 Hearings Adam Hunter Harmel (Complaint or Indictment) Defendant." |
| Nov 4, 2026 | 10 (1 page) | Order of Temporary Detention: "PURSUANT TO BAIL REFORM ACT Adam Hunter Harmel" |""",
"""Date Filed: November 3rd, 2026. Parties: United States, Harmel.

| Filed | Doc | Title | Snippet of the document's text, as the search prints it |
| --- | --- | --- | --- |
| Nov 4, 2026 | 5 (1 page) | Initial Appearance - Rule 5(c)(3)/Rule 32 | … UNITED STATES OF AMERICA vs. Adam Hunter Harmel Idaho case #1:26-mj-00284-REP … |
| Nov 4, 2026 | 9 (2 pages) | Waiver of Rule 5(c)(3) Hearing | …2:26mj872-DAO Waiver of Rule 5 & 5.1 Hearings Adam Hunter Harmel (Complaint or Indictment) Defendant. I … |
| Nov 4, 2026 | 10 (1 page) | Order of Temporary Detention | … PURSUANT TO BAIL REFORM ACT Adam Hunter Harmel Case … |"""),
])
print("records ok")
