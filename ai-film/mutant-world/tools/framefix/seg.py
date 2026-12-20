import sys, subprocess, importlib.util
sys.path.insert(0,'/dev/shm/mw/lib')
import frames as F
first, last, modpath, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
sys.path.insert(0, modpath.rsplit('/',1)[0])
spec=importlib.util.spec_from_file_location('fx',modpath); fx=importlib.util.module_from_spec(spec); spec.loader.exec_module(fx)
n=last-first+1
X=F.read(first,n)
assert X.shape[0]==n, X.shape
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-',
     '-c:v','libx264','-preset','fast','-tune','animation','-crf','14.5','-profile:v','high','-level:v','4.1','-g','48',
     '-pix_fmt','yuv420p','-x264-params','threads=7','-an',out]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
ch=0
for k in range(n):
    i=first+k; x=X[k]
    if i in fx.FRAMES:
        y=fx.apply(i,x.copy()); ch+=1
    else: y=x
    p.stdin.write(y.astype('uint8').tobytes())
p.stdin.close(); p.wait()
print(out, 'frames', n, 'changed', ch, 'rc', p.returncode)
