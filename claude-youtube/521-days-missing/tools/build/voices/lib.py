import subprocess, numpy as np
FS=48000
def load(path, fs=FS, ch=None):
    n = ch or int(subprocess.run(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=channels','-of','csv=p=0',path],capture_output=True,text=True).stdout.strip().split(',')[0])
    p = subprocess.run(['ffmpeg','-v','error','-i',path,'-map','0:a:0','-af',f'aresample={fs}:resampler=soxr:precision=28','-f','f32le','-'],capture_output=True,check=True).stdout
    x = np.frombuffer(p,np.float32).astype(np.float64).reshape(-1,n)
    return x if n>1 else x[:,0]
def db(v): return 20*np.log10(np.maximum(np.abs(v),1e-9))
def rmsdb(x): return 10*np.log10(np.mean(x*x)+1e-18)
