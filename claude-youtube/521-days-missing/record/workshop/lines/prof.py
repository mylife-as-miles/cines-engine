import sys,time; sys.path.insert(0,'gfx3')
open("/proc/self/autogroup","w").write("10")
import gl as G, shots_lines as L, numpy as np
g=G.GL(1920,1080); keep={}
o=L.Panes.__init__
def init(s,*a,**k): o(s,*a,**k); keep['B']=s
L.Panes.__init__=init; shot=L.make('v2-05-13',g,99/24); B=keep['B']; c=time.process_time
def tm(n,t):
    a=c(); r=shot(t,6); b=c(); f=r['finish']; G.finish(r['hdr'],1,**f); print('%-14s t=%.2f draw %.1f  finish %.1f'%(n,t,b-a,c()-b),flush=True)
tm('warm',2.6)
for t in (1.75,2.6): tm('all',t)
nc=B.nc; B.nc=1
for t in (1.75,2.6): tm('no far things',t)
B.nc=nc; P=B.panes; B.panes=[]
for t in (1.75,2.6): tm('no panes',t)
B.panes=P; cp=B._copy
