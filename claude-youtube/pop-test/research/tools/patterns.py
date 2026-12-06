#!/usr/bin/env python3
"""Step 5: test title patterns against the database.

For each regex pattern, over the ranked (non-young) videos of one channel
group, this prints how many titles match, their median multiplier, the share
that are >=3x outliers, and the best examples, next to the same numbers for
titles that don't match. It is a screen for FINDINGS.md, not proof: the groups
are small and titles are confounded with topic and thumbnail.

Groups: lane (psychology, philosophy, essay channels; the default), adjacent,
packaging, all.

Usage: python3 tools/patterns.py [--group lane] [--examples 4] [--json]
"""
import argparse
import json
import re
import statistics

from yt import RESEARCH, channel_list

PATTERNS = {
    "second person (you/your)": r"\b(you|your|you're|yourself)\b",
    "why question": r"^why\b|\bwhy\b",
    "paradox / contradiction": r"paradox|the harder you|the more you|the less you|stop caring|care less|don't try|stop trying",
    "named effect / theory / law": r"\b(effect|theory|law|laws|hypothesis|experiment|syndrome|principle)\b",
    "thinker's name + 'philosophy of'": r"philosophy of|\| (the )?philosophy|carl jung|nietzsche|marcus aurelius|dostoevsky|orwell|kierkegaard|schopenhauer|seneca|epictetus|lao tzu|camus|pessoa|spinoza",
    "'the problem with' / 'the truth about'": r"the problem with|the truth about|the dark side|the danger",
    "signs / traits / habits list": r"\b(signs?|traits?|habits?|things)\b",
    "number in title": r"\b\d+\b",
    "the hidden majority ('most people', 'everyone')": r"most people|everyone|90%|nobody|no one",
    "intelligence / smart people": r"intelligen|smart people|high iq|stupid",
    "suffering / hurt / not okay": r"suffer|hurt|not ok|not okay|trauma|pain",
    "love / relationships": r"\blove\b|relationship|dating|together|single|lonel|attract",
    "what happens when / to your brain": r"what happens|your brain|the brain",
    "superlative / scale ('every level', 'greatest')": r"every level|greatest|largest|most important|biggest|ultimate|of all time",
    "the man who / the person who": r"the (man|woman|person|child|people) who",
    "explicit authority (study, scientist, professor)": r"\bstudy\b|scientist|professor|harvard|mit\b|researcher|neuroscientist|psychologist",
    "ellipsis or quote-as-title": r"…|\.\.\.|^['\"‘“]",
    "ALL-CAPS word": r"\b[A-Z]{4,}\b",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", default="lane", choices=["lane", "adjacent", "packaging", "all"])
    ap.add_argument("--examples", type=int, default=4)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    deep = {c["name"]: c["deep"] for c in channel_list()}
    rows = [r for r in json.loads((RESEARCH / "outliers.json").read_text())
            if not r["young"] and r["multiplier"] is not None
            and (args.group == "all" or deep[r["channel"]] == args.group)]
    base_med = statistics.median(r["multiplier"] for r in rows)
    base_rate = sum(r["multiplier"] >= 3 for r in rows) / len(rows)
    out = []
    print(f"group={args.group}: {len(rows)} ranked videos, median multiplier "
          f"{base_med:.2f}, {base_rate:.0%} are >=3x\n")
    for name, pat in PATTERNS.items():
        rx = re.compile(pat, re.I if name != "ALL-CAPS word" else 0)
        hit = [r for r in rows if rx.search(r["title"])]
        miss = [r for r in rows if not rx.search(r["title"])]
        if not hit:
            continue
        med_h = statistics.median(r["multiplier"] for r in hit)
        med_m = statistics.median(r["multiplier"] for r in miss) if miss else float("nan")
        rate_h = sum(r["multiplier"] >= 3 for r in hit) / len(hit)
        rate_m = sum(r["multiplier"] >= 3 for r in miss) / len(miss) if miss else float("nan")
        ex = sorted(hit, key=lambda r: -r["multiplier"])[:args.examples]
        out.append({"pattern": name, "n": len(hit), "median_mult": round(med_h, 2),
                    "median_mult_others": round(med_m, 2), "outlier_rate": round(rate_h, 3),
                    "outlier_rate_others": round(rate_m, 3),
                    "examples": [(r["channel"], r["title"], r["multiplier"]) for r in ex]})
    out.sort(key=lambda d: -d["outlier_rate"])
    if args.json:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    for d in out:
        print(f"{d['pattern']:<48} n={d['n']:>4}  med {d['median_mult']:.2f} vs {d['median_mult_others']:.2f}"
              f"  >=3x {d['outlier_rate']:.0%} vs {d['outlier_rate_others']:.0%}")
        for ch, t, m in d["examples"]:
            print(f"      {m:6.2f}x  {ch}: {t[:80]}")


if __name__ == "__main__":
    main()
