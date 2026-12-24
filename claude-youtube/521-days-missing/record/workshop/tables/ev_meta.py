import os,shutil,json,subprocess
S='$WORK/tables/t_page.mask.png'
shutil.copy('/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/evidence_table/final_page.mask.png',S)
m._STATE['mask']=S; bpy.context.view_layer.update()
r=m.frame_metadata('page',bpy.context.scene,(1920,1080)); print(json.dumps(r)[:900])
print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=pix_fmt,width,height','-of','csv',S],capture_output=True,text=True).stdout)
