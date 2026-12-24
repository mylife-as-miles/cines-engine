import bpy, sys, subprocess, re, os, numpy as np
sys.path[:0]=[os.environ["ROOT"]+"/scenes/stages", os.environ["ROOT"]+"/../noir-kit"]
import lake_town_mats as mt
S=os.environ["S"]
G = eval("(" + re.search(r'GRADE = \((.*?)\)\nCOLD_GRADE', open(os.environ["ROOT"] + "/scenes/shoot.py").read(), re.S).group(1) + ")")
G = G.split(",format=rgb24")[0]
def show(items, ev):
    n=len(items); a=np.ones((8,n*8,4),np.float32)
    for i,(k,c) in enumerate(items): a[:,i*8:i*8+8,:3]=np.array(c)
    im=bpy.data.images.new("s",n*8,8,float_buffer=True); im.colorspace_settings.name="Linear Rec.709"; im.pixels.foreach_set(a.ravel())
    sc=bpy.context.scene; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Base Contrast"; sc.view_settings.exposure=ev
    sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_depth="8"; sc.render.image_settings.color_mode="RGB"
    im.save_render(S+"/sw.png",scene=sc)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",S+"/sw.png","-vf",G+",format=rgb24",S+"/sw_g.png"],check=True)
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",S+"/sw_g.png","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    p=np.frombuffer(raw,np.uint8).reshape(8,n*8,3)[4,4::8]
    for (k,c),q in zip(items,p): print(f"{k:28s} lin {tuple(round(float(v),3) for v in c)}  -> #{q[0]:02X}{q[1]:02X}{q[2]:02X} luma {q@np.array((.2126,.7152,.0722)):.0f}")
A=np.array
def lit(alb,sun,sunc,cos,sky,amb=1.0): return A(alb)*(A(sunc)*sun*cos/np.pi+A(sky)*amb)
if __name__=="__main__":
    s=mt.SKYS["night"]; sk=(A(s["zenith"])+2*A(s["mid"])+A(s["horizon"]))/4+A(s["fill"])
    it=[("sky zenith",s["zenith"]),("sky mid",s["mid"]),("sky horizon",s["horizon"]),("sky hor+glow",A(s["horizon"])+A(s["glow"]))]
    for nm,c,am in (("siding",.55,.6),("roof_light",.35,.8),("trim",.55,.6),("lawn_light",.6,.9),("walk",.6,.9),("asphalt",.6,.9),("brick",.5,.6),("n0",.5,.6),("n2",.5,.6),("door",.0,.3)):
        it.append((nm+" moonlit",lit(mt.P(nm),1.9,mt.MOON,c,sk,am)))
        it.append((nm+" shade",lit(mt.P(nm),0,mt.MOON,c,sk,am*.7)))
    show(it,float(sys.argv[1]))
    print()
    s=mt.SKYS["dawn"]; sk=(A(s["zenith"])+2*A(s["mid"])+A(s["horizon"]))/4+A(s["fill"])
    it=[("sky zenith",s["zenith"]),("sky mid",s["mid"]),("sky horizon",s["horizon"]),("sky hor+glow",A(s["horizon"])+A(s["glow"])),("cloud",s["cloud"])]
    for nm,c,am in (("gdoor",.3,.6),("drive",.28,1.),("jacket",.35,.9),("lining",.35,.9),("lawn_light",.3,.9),("roof_light",.6,.9),("nroof0",.6,.9),("brick",.4,.6),("n0",.7,.6),("n2",.7,.6),("lot_green",.28,1.),("rock",.6,.8),("sage_dark",.5,.8),("suv",.5,.6),("leaf_light",.5,.6)):
        it.append((nm+" sun",lit(mt.P(nm),4.2,mt.SUNRISE,c,sk,am)))
        it.append((nm+" shade",lit(mt.P(nm),0,mt.SUNRISE,c,sk,am*.7)))
    show(it,float(sys.argv[2]))
