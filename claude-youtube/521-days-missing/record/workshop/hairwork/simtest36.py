# simtest.py cid pose out.png yaws '{"sim":...}' ['{...}' ...] : one strip per setting, in memory only
import bpy,sys,json,numpy as np,time
sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast')
import hair
a=sys.argv[sys.argv.index('--')+1:];cid,pose,out,yaws=a[:4];sets=a[4:]
if cid=='teen': assert all(140<=float(y.split('@')[0])%360<=220 for y in yaws.split(',')),'from behind only'
src=open('$WORK/hairwork/splat36.py').read()
i=src.index("import hair\n")+12;j=src.index("J=np.concatenate(ims,1)")
body=src[i:j];cut=hair.haircut;rows=[]
bpy.ops.wm.open_mainfile(filepath=f'/home/user/BeyondEngine/Projects/521-cast/{cid}-{pose}.blend')
for q in sets:
    q=json.loads(q)
    def hc(c,q=q):
        s=cut(c);po=s.setdefault('poses',{}).setdefault(pose,{});q=dict(q);po['tuck']={**po.get('tuck',{}),**q.pop('tuck',{})};po['sim']={**po.get('sim',{}),'strands':600,**q};s['sim']['strands']=600;return s
    hair.haircut=hc;t=time.time()
    hair.attach_hair(cid,bpy.data.objects[cid+'_rig'],bpy.data.objects[cid+'_Fitted_body'],'editor',pose,count=26000)
    print('SET',q,round(time.time()-t,1),flush=True)
    g=dict(bpy=bpy,np=np,hair=hair,cid=cid,yaws=yaws);exec(body.replace("[::3]",""),g);rows.append(np.concatenate(g['ims'],1))
J=np.concatenate(rows,0)[::-1]
R=np.ones((*J.shape[:2],4),np.float32);R[...,:3]=J;im=bpy.data.images.new('o',R.shape[1],R.shape[0]);im.pixels.foreach_set(R.ravel());im.filepath_raw=out;im.file_format='PNG';im.save()
