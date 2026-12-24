import mido, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
for prog,key in [(0,43),(0,47),(0,45),(0,41),(48,41),(48,43),(48,86)]:
    mf=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); mf.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo',tempo=500000))
    tr.append(mido.Message('program_change',channel=9,program=prog))
    tr.append(mido.Message('note_on',channel=9,note=key,velocity=110,time=192)); tr.append(mido.Message('note_off',channel=9,note=key,velocity=0,time=960))
    tr.append(mido.Message('control_change',channel=9,control=121,value=0,time=1920)); mf.save('k.mid')
    subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-r','48000','-O','float','-F','k.wav',SF,'k.mid'],check=True,stdout=subprocess.DEVNULL)
    x,sr=sf.read('k.wav'); m=x.mean(1); on=np.argmax(np.abs(m)>1e-4)
    h=sosfilt(butter(4,7000,'highpass',fs=sr,output='sos'),m)
    seg=m[on:on+int(.3*sr)]; hs=h[on:on+int(.3*sr)]
    e=lambda a,b: 10*np.log10(np.mean(hs[int(a*sr):int(b*sr)]**2)/np.mean(seg**2)+1e-20)
    print(f'prog {prog} key {key}: first sample {m[on]:+.4f}, peak {np.abs(seg).max():.3f}, >7k share 0-3ms {e(0,.003):.1f} 3-20ms {e(.003,.02):.1f} 20-300ms {e(.02,.3):.1f} dB')
