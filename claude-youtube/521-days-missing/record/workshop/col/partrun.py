import sys,json,cv2,numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; S="$WORK/col/"
sys.path.insert(0,R+"tools"); import assemble as A
def run(a,b,parts,ts,out):
    one,two=(cv2.resize(cv2.imread(R+"out/stages/"+x).astype(np.float32),(960,540),interpolation=cv2.INTER_AREA) for x in (a,b))
    rv={"parts":[{"wipe":True,"dur":.7,**p} for p in parts]}; M=A.reveal_masks(rv,540,960)
    P=[np.clip(np.abs(two-one)*4*(0.35+0.65*M[-1][0]),0,255).astype(np.uint8)]
    for t in ts: P.append((one+(two-one)*A.reveal_k(rv,M,t)+.5).clip(0,255).astype(np.uint8))
    while len(P)%2: P.append(np.zeros_like(P[0]))
    cv2.imwrite(S+out,np.vstack([np.hstack(P[i:i+2]) for i in range(0,len(P),2)]),[1,90])
if __name__=="__main__":
    run("courtroom/c1_wide_graded.png","courtroom/c1_wide_word_graded.png",[{"box":[0,0,1,.182],"tilt":.115,"soft":.012,"t0":.2},{"box":[0,.182,1,1],"tilt":.115,"soft":.012,"t0":3.1,"dur":.9}],(.5,2.0,3.5),"pc.jpg")
    run("call_room/color_wide_graded.png","call_room/c4_wide_word1_graded.png",[{"box":[0,0,1,.214],"tilt":.17,"soft":.03,"t0":.0,"dur":.8},{"box":[0,.214,.27,1],"tilt":.17,"soft":.03,"t0":1.5,"dur":.6}],(.4,1.3,1.8),"pn.jpg")
    a,b=cv2.imread(S+"pc.jpg"),cv2.imread(S+"pn.jpg"); cv2.imwrite(S+"parts_two.jpg",cv2.resize(np.vstack([a,b]),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA),[1,88])
