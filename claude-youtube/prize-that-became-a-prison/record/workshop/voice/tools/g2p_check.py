import sys, warnings; warnings.filterwarnings('ignore')
from kokoro import KPipeline
words = ["Hunt", "Dawn Michelle Hunt", "Qingdao", "Guangdong", "Guangzhou", "Baiyun Leather Market", "Reuters", "methamphetamine", "hysterectomy", "fibroids", "bipartisan", "greyer", "recognised", "organizers", "Gene", "2014", "2017.", "In 2024,", "January 25th, 2026,", "May 2025", "ninety-two", "Nelson Wells Junior", "two-year reprieve", "kilograms", "Hong Kong", "sweepstakes", "receptionist", "Tim's", "Dawn's", "she'd", "Congress", "uterine", "transfusions", "steel-mill", "Stooped.", "Yes.", "lawmakers", "humanitarian", "Overweight.", "testified", "Sightseeing.", "read", "live", "close"]
for lc in sys.argv[1:]:
    p = KPipeline(lang_code=lc, model=False, repo_id='hexgrad/Kokoro-82M')
    print('== lang', lc)
    for w in words:
        _, toks = p.g2p(w)
        print(f"  {w:28s} {' '.join((t.phonemes or '?') for t in toks)}")
