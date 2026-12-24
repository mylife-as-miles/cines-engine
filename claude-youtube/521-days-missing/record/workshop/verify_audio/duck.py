import sys, json, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/audio/tools")
import numpy as np
import mix as M
cues = json.load(open(M.CUES)); MX = dict(M.DEFAULT_MIX, **cues.get("mix", {}))
for sel in ["01.01-02.08", None]:
    c = M.build_clock(sel, cues["clock"])
    N = int(c["duration"] * M.SR)
    spk = np.zeros(N, bool)
    for v in c["voice"]:
        if "text" in v:
            spk[int(v["start"] * M.SR):int((v["start"] + v["speech"]) * M.SR)] = True
    g = M.duck_env(spk, N, MX["duck_down_s"], MX["duck_up_s"], MX["duck_db"], MX["lookahead_s"], MX["merge_gap_s"])
    gd = 20 * np.log10(g[::480] + 1e-9)
    # find local rises: segments where gain rises above -16.5+3 then returns to <-14 within 4 s
    ev = []
    i = 0; n = len(gd)
    while i < n:
        if gd[i] > -13.5 and (i == 0 or gd[i-1] <= -13.5):
            j = i
            while j < n and gd[j] > -13.5: j += 1
            ev.append((round(i/100, 2), round((j - i)/100, 2), round(float(gd[i:j].max()), 1)))
            i = j
        i += 1
    short = [e for e in ev if e[1] < 2.5]
    print(sel or "all", "duration", round(c["duration"], 1), "rises above -13.5dB:", len(ev), "short (<2.5 s) ones:", short[:40])
    gaps = []
    vv = [v for v in c["voice"] if "text" in v]
    for a, b in zip(vv[:-1], vv[1:]):
        gp = b["start"] - (a["start"] + a["speech"])
        if gp > MX["merge_gap_s"]:
            gaps.append((a["id"], round(gp, 2)))
    print("  gaps longer than merge:", gaps)
