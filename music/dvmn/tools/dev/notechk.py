import mido, subprocess, numpy as np, soundfile as sf, sys
from scipy.signal import butter, sosfilt
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
bank,prog=int(sys.argv[1]),int(sys.argv[2])
for key in [int(k) for k in sys.argv[3:]]:
  for vel in (90,110):
    mf=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); mf.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo',tempo=500000))
    tr.append(mido.Message('control_change',control=0,value=bank)); tr.append(mido.Message('program_change',program=prog))
    tr.append(mido.Message('note_on',note=key,velocity=vel,time=192)); tr.append(mido.Message('note_off',note=key,velocity=0,time=1920))
    tr.append(mido.Message('control_change',control=121,value=0,time=1920)); mf.save('t.mid')
    subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-r','48000','-O','float','-F','t.wav',SF,'t.mid'],check=True,stdout=subprocess.DEVNULL)
    x,sr=sf.read('t.wav'); m=x.mean(1)
    h=sosfilt(butter(4,7000,'highpass',fs=sr,output='sos'),m)
    f=48; n=len(h)//f; e=np.sqrt((h[:n*f].reshape(n,f)**2).mean(1))+1e-9
    db=20*np.log10(e); nb=np.maximum(np.roll(db,2),np.roll(db,-2))
    spk=np.where((db-nb>12)&(db>db.max()-50))[0]
    hf=10*np.log10(np.mean(h**2)/np.mean(m**2))
    print(f'key {key} v{vel}: spikes {len(spk):3d} at {[round(i*f/sr,3) for i in spk[:6]]}  >7k share {hf:.1f} dB')
