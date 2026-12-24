import json, sys
v, until = sys.argv[1], float(sys.argv[2])
d = json.load(open(f"analysis/{v}_transcript.json"))
words = [w for s in d["segments"] for w in s["words"]]
dur = d["duration"]
print(f"{v}: {len(words)} words in {dur/60:.1f} min -> {len(words)/(dur/60):.0f} wpm overall")
# speaking-time wpm and gaps
gaps = [(words[i][1], words[i+1][0]-words[i][1]) for i in range(len(words)-1) if words[i+1][0]-words[i][1] >= 2.0]
spoken = sum(w[1]-w[0] for w in words)
print(f"  narration gaps >=2s: {len(gaps)}; longest: " + ", ".join(f"{int(t//60)}:{t%60:04.1f} ({g:.1f}s)" for t, g in sorted(gaps, key=lambda x: -x[1])[:10]))
per = {}
for w in words: per[int(w[0]//60)] = per.get(int(w[0]//60), 0) + 1
print("  words/min by minute:", " ".join(f"{k}:{per[k]}" for k in sorted(per)))
print(f"--- transcript to {until:.0f}s ---")
for s in d["segments"]:
    if s["start"] > until: break
    print(f"[{int(s['start']//60)}:{s['start']%60:04.1f}] {s['text']}")
