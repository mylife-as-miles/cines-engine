import json, subprocess, numpy as np
def rd(f, sr=48000):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout, np.float32), sr
db = lambda v: 20*np.log10(max(1e-9, float(np.sqrt(np.mean(v**2)))))
P = {"a": [("find",17.4,20.3),("mouth",20.2,25.2),("given",25.2,27.95),("raised",27.8,29.9),("ugly",29.6,34.2),("deserve",36.4,38.9),("coerced",46.2,50.35),("manip",50.0,54.2)],
     "b": [("trustme",0.0,3.95),("told",18.3,23.95),("sentence",23.8,27.6),("run",56.2,63.2)]}
for c, L in P.items():
    x, sr = rd(f"../in1/{c}.mp4"); h = 240
    e = np.array([db(x[i:i+h]) for i in range(0, len(x)-h, h)])   # 5 ms
    for n, a, b in L:
        i0, i1 = int(a*200), int(b*200); s = e[i0:i1]; pk = np.percentile(s, 95)
        for th in (32, 40):
            on = np.where(s > pk-th)[0]
            print(c, n, f"pk {pk:.1f}  >-{th}: {a+on[0]/200:.3f} - {a+on[-1]/200:.3f}", end="   ")
        # quiet stretches inside over 0.35 s
        q = s < pk-32; r=[]; k=0
        while k < len(q):
            if q[k]:
                j=k
                while j<len(q) and q[j]: j+=1
                if j-k > 60: r.append((round(a+k/200,2), round(a+j/200,2)))
                k=j
            else: k+=1
        print("quiet", r)
