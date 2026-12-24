import sys,json,cv2,numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; S="$WORK/col/"
sys.path.insert(0,R+"tools"); sys.argv=["x"]; import assemble as A
one,two=(cv2.imread(R+"out/stages/call_room/"+p+"_graded.png").astype(np.float32) for p in ("color_wide","color_wide_word1"))
out=[]
for y,tilt,soft in ((.214,.17,.03),(.200,.17,.02),(.205,.20,.018),(.198,.22,.016)):
    rv={"parts":[{"wipe":True,"dur":.8,"box":[0,0,1,y],"tilt":tilt,"soft":soft,"t0":0.1},{"wipe":True,"dur":.6,"box":[0,y,.27,1],"tilt":tilt,"soft":soft,"t0":1.5}]}
    M=A.reveal_masks(rv,1080,1920); im=(one+(two-one)*A.reveal_k(rv,M,1.2)+.5).clip(0,255).astype(np.uint8)[60:330,0:820]; cv2.putText(im,f"{y} {tilt} {soft}",(500,40),0,.8,(255,255,255),2); out.append(im)
cv2.imwrite(S+"zp.jpg",np.vstack([np.hstack(out[:2]),np.hstack(out[2:])]),[1,92])
