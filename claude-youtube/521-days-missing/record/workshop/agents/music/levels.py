"""Levels from the two stems of a mix: python levels.py EDL NARR.flac REST.flac [out.json]
voice: speech-gated loudness per line; rest: music and rooms while that line speaks (50 ms blocks, power mean) and in the pauses."""
import sys, json, subprocess, numpy as np
SR = 48000
def rd(p, ch):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32); return x.reshape(-1, ch) if ch > 1 else x
def kw(x):
    """K-weighting (BS.1770) by biquads at 48 kHz."""
    from scipy.signal import lfilter
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
    return lfilter(b2, a2, lfilter(b1, a1, x, axis=0), axis=0)
def lufs_blocks(x, hop=0.05):
    n = int(hop * SR); x = kw(x.astype(np.float64)); x = x[:, None] if x.ndim == 1 else x
    k = len(x) // n; return (x[:k * n].reshape(k, n, -1) ** 2).mean(1).sum(1)          # power per block, channels summed
db = lambda p: -0.691 + 10 * np.log10(np.maximum(p, 1e-12))
if __name__ == "__main__":
    e = json.load(open(sys.argv[1])); nar = rd(sys.argv[2], 1); rest = rd(sys.argv[3], 2)
    pn = lufs_blocks(nar)                          # as the mono stem reads (the same way as for the old mix; both channels together are 3 dB more)
    pr = lufs_blocks(rest); h = 0.05; out = []
    print(" line     start    dur  voice   rest under  gap | pause after: s   rest   below voice")
    V = [v for v in e["voice"] if "text" in v]
    allv = []
    for i, v in enumerate(V):
        a, b = int(v["start"] / h), int((v["start"] + v["speech"]) / h)
        p = pn[a:b]; 
        if len(p) == 0 or p.max() < 1e-9: print(v["id"], "silent"); continue
        # 400 ms loudness blocks, gated at -10 LU relative as R128 does
        w = np.convolve(p, np.ones(8) / 8, "valid"); g = w[w > 10 ** (-7)]; g = g[g > g.mean() * 0.1]; vl = float(db(g.mean()))
        on = p > g.mean() * 10 ** (-1.6)           # while a word sounds
        rl = float(db(pr[a:b][on].mean()))
        z = V[i + 1]["start"] if i + 1 < len(V) else e["total_frames"] / e["fps"]
        c, d = b + 6, int(z / h) - 5               # the middle of the pause, away from the ducking's slopes
        pl = float(db(pr[c:d].mean())) if d > c else None
        pk = float(db(np.convolve(pr[b:int(z / h)], np.ones(8) / 8, "valid").max())) if int(z / h) - b > 8 else None
        gap = z - v["start"] - v["speech"]
        out.append({"id": v["id"], "start": v["start"], "voice": round(vl, 1), "under": round(rl, 1), "below": round(vl - rl, 1), "pause_s": round(gap, 2), "pause": pl and round(pl, 1), "pause_below": pl and round(vl - pl, 1), "pause_top_below": pk and round(vl - pk, 1)})
        o = out[-1]; allv.append(g)
        print(f"{v['id']:7s} {v['start']:7.2f} {v['speech']:6.2f}  {o['voice']:6.1f}  {o['under']:6.1f}   {o['below']:5.1f} | {gap:5.2f}  " + (f"{pl:6.1f}   {vl - pl:5.1f}" if pl else "   -      -") + (f"   top {vl - pk:5.1f}" if pk else ""))
    print("voice, all lines:", round(float(db(np.concatenate(allv).mean())), 1), " under, median below:", np.median([o["below"] for o in out]).round(1), "range", min(o["below"] for o in out), max(o["below"] for o in out))
    lp = [o["pause_below"] for o in out if o["pause_s"] >= 0.9 and o["pause_below"]]
    print("long pauses (0.9 s or more), below voice: median", np.median(lp).round(1), "range", min(lp), max(lp))
    vm = np.median([o["voice"] for o in out]); print("first second below the voice:", round(float(vm - db(pr[:20].mean())), 1), " first 0.5-1.0 s:", round(float(vm - db(pr[10:20].mean())), 1))
    if len(sys.argv) > 4: json.dump(out, open(sys.argv[4], "w"), indent=1)
