import sys; sys.path.insert(0,'$WORK/tables')
from col import *
R='/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/'
def grid(f,ev,n=(9,16)):
    a=np.asarray(Image.open(R+f).convert('RGB')).astype(float); l=luma(a); H,W=l.shape
    g=l[:H//n[0]*n[0],:W//n[1]*n[1]].reshape(n[0],H//n[0],n[1],W//n[1]).mean((1,3))
    s=inv_grey(g,ev)
    print(f,'scene radiance at exposure 0, x1000'); print((s*1000).round().astype(int))
grid('game_table/final_pair.png',-1.5); grid('game_table/final_two.png',-1.5); grid('game_table/final_shadow.png',-1.5); grid('game_table/final_top.png',-1.5)
grid('map_table/final_string_low_cold.png',-1.3); grid('evidence_table/final_page.png',-1.4); grid('courtroom/final_wide.png',-1.0)
