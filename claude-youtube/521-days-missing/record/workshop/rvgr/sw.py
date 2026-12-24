import sys,subprocess,numpy as np
SP="$WORK/rvgr"; sys.path.insert(0,SP)
import dev; from PIL import Image
def graded(cols):
    a=np.array(cols,np.float32)[None].repeat(16,0).repeat(16,1); d=dev.view(a,-1.5)
    Image.fromarray((np.clip(d,0,1)*255).astype(np.uint8)).save(SP+"/sw.png")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",SP+"/sw.png","-vf",dev.GRADE.replace("vignette=angle=PI/5.6,","").replace(",noise=alls=4:allf=u",""),SP+"/swg.png"],check=True)
    g=np.asarray(Image.open(SP+"/swg.png").convert("RGB")); return [tuple(int(v) for v in g[8,8+16*i]) for i in range(len(cols))]
if __name__=="__main__":
    c=eval(sys.argv[1]); print(graded(c))
