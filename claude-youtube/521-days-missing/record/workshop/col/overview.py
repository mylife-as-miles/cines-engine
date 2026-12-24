import cv2,numpy as np,os
R="out/stages/"; G="out/gfx3/"; W,H,gap=960,540,10
def fit(i): return cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA if i.shape[1]>=W else cv2.INTER_CUBIC)
def png(p): i=cv2.imread(p); assert i is not None,p; return fit(i)
def cell(p,k,c=2,w=960,h=540): i=cv2.imread(p); assert i is not None,p; y,x=k//c*h,k%c*w; return fit(i[y:y+h,x:x+w])
def frame(p,k): v=cv2.VideoCapture(p); v.set(1,k); ok,f=v.read(); assert ok,p; return fit(f)
def page(r,c): i=cv2.imread(G+"page/page_sheet.jpg"); h=i.shape[0]/9; return fit(i[int(r*h):int(r*h)+360,c*640:(c+1)*640])
def sheet(o,I,c=2):
    n=-(-len(I)//c); s=np.full((n*(H+gap)+gap,c*(W+gap)+gap,3),12,np.uint8)
    for k,i in enumerate(I): y,x=gap+k//c*(H+gap),gap+k%c*(W+gap); s[y:y+H,x:x+W]=i
    cv2.imwrite(o,s,[1,90]); print(o,s.shape,os.path.getsize(o)//1024,"KB")
g=lambda s,n: png(f"{R}{s}/{n}_graded.png")
sheet("out/preview/rooms_so_far_2026-12-22.jpg",[g("call_room","c3_wide"),g("call_room","c3_listen"),g("call_room","c2_over"),g("call_room","c2_speaker"),g("basement_room","c1_call"),g("basement_room","c1_wall"),
 g("gamer_room","c1_parent_call"),g("gamer_room","c1_parent"),g("gamer_room","c1_table"),g("gamer_room","c1_screen"),g("girl_room","c1_wide_dusk"),g("girl_room","c1_doorway_dawn_packed"),g("girl_room","c1_window_dawn"),g("girl_room","c1_cable"),
 g("lake_town","c1_porch"),g("lake_town","c1_street"),g("lake_town","c1_vigil"),g("game_table","c1_pair")])
sheet("out/preview/graphics_so_far_2026-12-22.jpg",[cell(G+"s_v2-01-01.png",5),frame(G+"v2-03-03.mp4",40),frame("out/film/clips/watershed_river.mp4",40),png(G+"still_v2-03-06_0.05.png"),cell(G+"sheet_v2-04-03.png",1),cell(G+"sheet_v2-04-03.png",4),
 page(0,2),page(3,2),frame(G+"v2-05-05.mp4",40),frame(G+"v2-05-05.mp4",105),frame(G+"v2-05-08.mp4",80),cell(G+"s_v2-05-13.png",3),cell(G+"s_v2-07-02.png",4),page(2,3)])
