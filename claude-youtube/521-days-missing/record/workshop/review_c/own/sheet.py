import sys,os,subprocess,json,numpy as np,cv2
R="/home/user/cines-engine/claude-youtube/521-days-missing"; sys.path.insert(0,R+"/tools"); import finish_lut
os.chdir(R)
def sheet(i,k=None,n=6,w=960,cols=2):
    f=f"out/film/shots/{i}.mp4"
    N=int(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=nb_frames","-of","csv=p=0",f],capture_output=True,text=True).stdout.strip().strip(','))
    if k is None: k=[round(j*(N-1)/(n-1)) for j in range(n)]
    k=sorted(set(k)); h=w*9//16
    sel="+".join(f"eq(n\\,{x})" for x in k)
    r=subprocess.run(["ffmpeg","-v","error","-threads","1","-i",f,"-vf",f"select='{sel}',"+finish_lut.FILTER+f",scale={w}:{h}:flags=area,format=bgr24","-fps_mode","passthrough","-f","rawvideo","-"],capture_output=True).stdout
    P=np.frombuffer(r,np.uint8).reshape(-1,h,w,3); L=[]
    for x,p in zip(k,P):
        p=p.copy(); cv2.putText(p,f"{i} f{x}",(8,h-10),0,.6,(0,255,255),1,cv2.LINE_AA); L.append(p)
    while len(L)%cols: L.append(np.zeros((h,w,3),np.uint8))
    return np.concatenate([np.concatenate(L[a:a+cols],1) for a in range(0,len(L),cols)],0),N
if __name__=="__main__":
    for i in sys.argv[1:]:
        a=i.split(":"); k=[int(x) for x in a[1].split(",")] if len(a)>1 and a[1] else None
        im,N=sheet(a[0],k); o=f"{os.path.dirname(os.path.abspath(__file__))}/{a[0]}{'_'+a[1][:12].replace(',','-') if len(a)>1 else ''}.jpg"
        cv2.imwrite(o,im,[1,85]); print(o,N,im.shape)
