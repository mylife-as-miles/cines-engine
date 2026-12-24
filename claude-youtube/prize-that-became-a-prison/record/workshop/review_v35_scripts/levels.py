import wave, numpy as np, re, sys
w = wave.open(sys.argv[1],'rb'); sr=w.getframerate(); ch=w.getnchannels()
a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)/32768
a = a.reshape(-1,ch).mean(1)
hop = sr//10
n = len(a)//hop
rms = np.sqrt(np.mean(a[:n*hop].reshape(n,hop)**2,axis=1)+1e-12)
db = 20*np.log10(rms)
# speech segments from transcript
segs=[]
for line in open(sys.argv[2]):
    m=re.match(r'\[(\d+):([\d.]+) - (\d+):([\d.]+)\]',line)
    if m: segs.append((int(m[1])*60+float(m[2]), int(m[3])*60+float(m[4])))
segs.sort()
# gaps
print("GAPS >1.2s between transcript segments (music/sfx-only stretches): start-end dur, median dB, min dB")
prev=0
for s,e in segs:
    if s-prev>1.2:
        i0,i1=int(prev*10),int(s*10)
        print(f"{int(prev//60)}:{prev%60:05.2f}-{int(s//60)}:{s%60:05.2f} {s-prev:4.1f}s med {np.median(db[i0:i1]):6.1f} min {db[i0:i1].min():6.1f}")
    prev=max(prev,e)
# abrupt jumps: compare 0.3s windows
print("\nABRUPT drops/rises >12 dB within 0.3s (window medians):")
sm = np.array([np.median(db[max(0,i-3):i]) if i>=3 else db[i] for i in range(n)])
for i in range(6,n-3):
    before=np.median(db[i-3:i]); after=np.median(db[i:i+3])
    if abs(after-before)>12:
        t=i/10
        print(f"{int(t//60)}:{t%60:05.2f} {before:6.1f} -> {after:6.1f}")
# per 10 s median
print("\nPer-10s median dBFS (RMS 100ms):")
row=[]
for k in range(0,n,100):
    row.append(f"{k//600}:{(k//10)%60:02d} {np.median(db[k:k+100]):5.1f}")
for i in range(0,len(row),8): print(" | ".join(row[i:i+8]))
