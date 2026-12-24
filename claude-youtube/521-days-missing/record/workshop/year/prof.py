import sys,time; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/gfx3')
from gl import GL,finish; import shots_year as Y
g=GL(1920,1080); s=Y.make("v2-04-03",g,5.1667); s(.5,1)
for n in(1,3,6):
    t=time.time(); r=s(.5,n); a=time.time(); finish(r["hdr"],1); print(n,round(a-t,2),'finish',round(time.time()-a,2),flush=True)
o=Y.Year.draw
