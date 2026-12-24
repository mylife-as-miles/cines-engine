# ---------- timeline ----------
order = []
ids = list(lines)
chapters = []
for c in [f"{n:02d}" for n in range(1, 13)]:
    chapters.append(c)
def ft(i): return lines[i]["t0"] + off(i)
def fend(i): return lines[i]["t0"] + lines[i]["dur"] + lines[i]["pause_after"] + off(i)

windows = []  # (id, start, end)
for ci, c in enumerate(chapters):
    cl = [i for i in ids if i.startswith(c + ".")]
    if c == "01":
        start_first = 0.0
    else:
        pass
    for k, i in enumerate(cl):
        s = 0.0 if (c == "01" and k == 0) else (windows[-1][2] if k == 0 else ft(i))
        e = ft(cl[k + 1]) if k + 1 < len(cl) else fend(i)
        if c == "01" and k == len(cl) - 1:
            windows.append((i, s, e))
            windows.append(("01.T", e, e + TITLE))
            continue
        windows.append((i, s, e))
# make windows contiguous: each window ends where the next begins
fixed = []
for k, (i, s, e) in enumerate(windows):
    if k + 1 < len(windows):
        e = windows[k + 1][1]
    fixed.append((i, s, e))
windows = fixed
last = windows[-1]
windows.append(("12.E", last[2], last[2] + END_HOLD))

def mmss(t): return f"{int(t//60)}:{t%60:04.1f}"

allshots = []
problems = []
for i, s, e in windows:
    sh = S.get(i)
    if not sh:
        problems.append(f"no shots for {i}"); continue
    fixed_sum = sum(x[0] for x in sh if x[0] is not None)
    rem = (e - s) - fixed_sum
    if rem < 0.6:
        problems.append(f"{i}: remainder {rem:.2f}")
    t = s
    out = []
    for x in sh:
        d = x[0] if x[0] is not None else rem
        out.append((t, d) + x[1:])
        t += d
    for o in out:
        allshots.append((i,) + o)
        if o[1] > 8.0:
            problems.append(f"{i}: shot {o[3]} holds {o[1]:.1f}s")

if __name__ == "__main__":
    durs = [a[2] for a in allshots]
    print("shots", len(allshots), "total", round(windows[-1][2], 1), "avg", round(sum(durs) / len(durs), 2),
          "min", round(min(durs), 2), "max", round(max(durs), 2))
    for p in problems: print("PROBLEM", p)
    for i, s, e in windows:
        if i.endswith(".00") or i in ("01.01", "01.T", "12.E"):
            print(i, mmss(s), round(e - s, 2))
