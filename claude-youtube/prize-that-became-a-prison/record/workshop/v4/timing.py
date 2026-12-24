import re,sys
# kinds: n = narrator (rate by chapter), t = Tim 2024 V01 (151 wpm + 0.3), g = 2026 gated V03 (125 wpm, or fixed), c = confirmed clip fixed secs, s = silence/hold fixed secs
RATE={'00':165,'01':155,'02':155,'03':155,'04':155,'05':150,'06':150,'07':145,'08':135,'09':128}
BREATH=0.4
def wc(t): return len(re.findall(r"[A-Za-z0-9’'\-]+",t))
rows=[]
def ch(c,title): rows.append(('CH',c,title,0))
def n(t): rows.append(('n',t,None,None))
def t(t,secs=None): rows.append(('t',t,None,secs))
def g(t,secs=None): rows.append(('g',t,None,secs))
def c(label,secs): rows.append(('c',label,None,secs))
def s(label,secs): rows.append(('s',label,None,secs))
exec(open(sys.argv[1]).read())
cur='00'; T=0.0; chstart={}; nw={}; tim={}; sil={}
out=[]
for r in rows:
    k=r[0]
    if k=='CH':
        cur=r[1]; chstart[cur]=(T,r[2]); nw[cur]=0; tim[cur]=0; sil[cur]=0; continue
    if k=='n':
        d=wc(r[1])/RATE[cur]*60+(0.25 if cur=="00" else BREATH); nw[cur]+=wc(r[1])
    elif k=='t':
        d=r[3] if r[3] else wc(r[1])/151*60+0.3; tim[cur]+=d
    elif k=='g':
        d=r[3] if r[3] else wc(r[1])/125*60+0.3; tim[cur]+=d
    elif k=='c':
        d=r[3]+0.3; tim[cur]+=d
    elif k=='s':
        d=r[3]; sil[cur]+=d
    m=int(T//60); sec=T-60*m
    out.append((cur,'%d:%04.1f'%(m,sec),k,round(d,1),r[1][:70]))
    T+=d
for o in out: print(o)
print()
keys=list(chstart)
for i,kk in enumerate(keys):
    st=chstart[kk][0]; en=chstart[keys[i+1]][0] if i+1<len(keys) else T
    f=lambda x:'%d:%02d'%(int(x//60),round(x%60)) if round(x%60)<60 else '%d:00'%(int(x//60)+1)
    print(kk,chstart[kk][1],f(st),'-',f(en),'len %.0f s'%(en-st),'narr words',nw[kk],'tim %.0f s'%tim[kk],'sil %.1f'%sil[kk])
print('TOTAL %d:%02d'%(T//60,T%60),'narrator words',sum(nw.values()),'archival voice s %.0f'%sum(tim.values()))
