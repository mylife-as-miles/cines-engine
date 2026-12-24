import cv2,numpy as np,sys
R='/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/'
FN=dict(K=R+"gamer_room/c1_parent_call_graded.png",B=R+"basement_room/color_call_graded.png",C=R+"call_room/c3_wide_graded.png")
# rough outlines in 960x540 pixels; the edge itself is found in the picture
POLY=dict(
 K=[[(410,102),(446,106),(470,128),(480,165),(482,218),(520,226),(552,243),(566,268),(566,300),(560,358),(672,360),(677,372),(672,540),(320,540),(330,500),(345,432),(322,412),(316,375),(318,330),(326,290),(346,272),(345,190),(348,150),(368,116)]],
 B=[[(400,309),(416,314),(424,335),(424,345),(449,364),(453,398),(464,373),(478,378),(492,415),(514,431),(512,452),(470,455),(449,472),(400,473),(372,458),(369,438),(381,421),(360,402),(359,376),(372,360),(378,345),(378,322)]],
 C=[[(418,134),(434,140),(437,165),(432,180),(456,194),(456,215),(450,235),(440,262),(436,300),(380,292),(374,258),(378,228),(367,215),(373,190),(398,178),(400,150)],
    [(480,198),(502,208),(506,238),(500,250),(530,262),(546,290),(532,345),(520,356),(420,360),(360,358),(340,350),(328,302),(382,304),(394,322),(428,318),(438,262),(450,245),(457,215)],
    [(828,100),(846,110),(846,140),(876,155),(882,200),(878,268),(818,272),(812,300),(800,290),(790,275),(786,200),(792,160),(812,150),(806,120)]])
def mask(k,A,grow=9,core=7):
    M=np.full(A.shape[:2],cv2.GC_BGD,np.uint8)
    for P in POLY[k]:
        F=np.zeros(A.shape[:2],np.uint8); cv2.fillPoly(F,[np.array(P,np.int32)],1); el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
        o=cv2.dilate(F,el(grow)); i=cv2.erode(F,el(core)); M[(o>0)&(M!=cv2.GC_FGD)]=cv2.GC_PR_BGD; M[(F>0)&(M!=cv2.GC_FGD)]=cv2.GC_PR_FGD; M[i>0]=cv2.GC_FGD
    b,f=np.zeros((1,65)),np.zeros((1,65)); cv2.grabCut(A,M,None,b,f,5,cv2.GC_INIT_WITH_MASK); m=((M==1)|(M==3)).astype(np.uint8)
    n,L,st,_=cv2.connectedComponentsWithStats(m); keep=np.zeros_like(m)
    for j in range(1,n):
        if st[j,4]>900: keep[L==j]=1
    return cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
if __name__=="__main__":
    out=[]
    for k in "KBC":
        A=cv2.resize(cv2.imread(FN[k]),(960,540),interpolation=cv2.INTER_AREA); m=mask(k,A); np.save(f'{sys.argv[1]}/m_{k}.npy',m)
        B=cv2.inpaint(A,cv2.dilate(m,np.ones((9,9),np.uint8)),9,cv2.INPAINT_TELEA); g=A.copy(); g[m==0]=(g[m==0]*.25+np.array([90,0,90])*.75).astype(np.uint8); out.append(np.hstack([g,B]))
    cv2.imwrite(sys.argv[1]+'/../c.png',np.vstack(out))
