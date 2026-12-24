import time,glob,os,collections
def stat(): return list(map(int,open('/proc/stat').readline().split()[1:9]))
def procs():
    d={}
    for p in glob.glob('/proc/[0-9]*'):
        try: s=open(p+'/stat').read(); c=open(p+'/cmdline').read().replace('\0',' '); f=s.rsplit(')',1)[1].split(); d[p[6:]]=(int(f[11])+int(f[12]),c); 
        except Exception: pass
    return d
a,A=stat(),procs(); T=40; time.sleep(T); b,B=stat(),procs(); d=[y-x for x,y in zip(a,b)]; t=sum(d)
print("of 4 cores: "+", ".join(f"{n} {4*v/t:.2f}" for n,v in zip("user nice system idle iowait irq softirq steal".split(),d)))
g=[]
for p,(v,c) in B.items():
    if p in A and v-A[p][0]>T*2:
        try: ag=open(f'/proc/{p}/autogroup').read().split('nice')[1].strip()
        except Exception: ag='?'
        g.append(((v-A[p][0])/100/T,p,ag,c[:0]+c.split('/')[-1][:70] if 'python' in c else c[:70]))
for x in sorted(g,reverse=True)[:16]: print("%.2f cores  pid %s  group nice %s  %s"%x)
