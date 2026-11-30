# Public records, typeset for the film

U.S. federal records (works of the U.S. government, public domain) that name Dawn Michelle Hunt, set as plain pages
from their verified text so `gfx/doc_composite.py` can light a phrase on them. The words are the records' own,
copied from the saved copies in `archive/media/records/` (not in git; found and checked 30 Nov 2026). The layout is
ours: no seals, no site styling, no logos.

| File | Record | Source (saved copy) |
| --- | --- | --- |
| `hearing_2024.html` | CECC hearing page, "Bringing Home Americans Detained in China", 18 Sep 2024: header, first paragraph, opening statements, witnesses | https://www.cecc.gov/events/hearings/bringing-home-americans-detained-china (`R08_*`) |
| `bill_hr5491.html` | H.R. 5491 (119th Congress), introduced 18 Sep 2025: header, Sec. 1 (short title), Sec. 2 findings (1)-(3) | https://www.govinfo.gov/content/pkg/BILLS-119hr5491ih/html/BILLS-119hr5491ih.htm (`R09_*`) |
| `letter_2024.html` | The CECC chairs' letter to President Biden, 3 Oct 2024, page 1 (date to "...it is time they come home.") | http://www.cecc.gov/sites/evo-subsites/cecc.house.gov/files/2024-10/Letter%20to%20POTUS%20--%20Unjustly%20Detained%20Americans.pdf (`R02_*`, its extracted text) |
| `dcpd_2026.html` | Compilation of Presidential Documents DCPD202600568, 31 Aug 2026: the exchange under "President Xi Jinping of China/Iran" | https://www.govinfo.gov/content/pkg/DCPD-202600568/html/DCPD-202600568.htm (`R01_*`) |
| `crec_2026.html` | Congressional Record, 12 May 2026, H3372: the header, the heading, Smith's opening (govinfo's text, "[...]" marks the resolution's text left out) | https://www.govinfo.gov/content/pkg/CREC-2026-05-12/html/CREC-2026-05-12-pt1-PgH3372.htm (`R04_*`) |

`node print_pdf.js` prints each page to a one-page Letter PDF beside it.
