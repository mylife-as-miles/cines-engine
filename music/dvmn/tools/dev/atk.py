import mido, subprocess, numpy as np, soundfile as sf, sys
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
tests=[(a.split(':')[0],int(a.split(':')[1]),int(a.split(':')[2]),int(a.split(':')[3])) for a in sys.argv[1:]]
for name,bank,prog,key in tests:
  for vel in (70,105):
    mf=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); mf.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo',tempo=500000))
    tr.append(mido.Message('control_change',control=0,value=bank)); tr.append(mido.Message('program_change',program=prog))
    tr.append(mido.Message('note_on',note=key,velocity=vel,time=192))
    tr.append(mido.Message('note_off',note=key,velocity=0,time=int(1.2*1920)))
    tr.append(mido.Message('control_change',control=121,value=0,time=int(2*1920)))
    mf.save('t.mid')
    subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-r','48000','-O','float','-F','t.wav',SF,'t.mid'],check=True,stdout=subprocess.DEVNULL)
    x,sr=sf.read('t.wav'); x=x.mean(1); on=int(0.1*sr)
    e=np.sqrt(np.convolve(x**2,np.ones(96)/96,'same'))+1e-9; e=e[on:on+int(1.2*sr)]
    pk=e.max(); t6=np.argmax(e>pk/2)/sr*1000; t20=np.argmax(e>pk/10)/sr*1000
    l100=20*np.log10(e[int(.1*sr)]/pk); l60=20*np.log10(e[int(.06*sr)]/pk)
    print(f'{name:10s} v{vel:3d} -20dB@{t20:4.0f}ms -6dB@{t6:4.0f}ms  @60ms {l60:5.1f}  @100ms {l100:5.1f}  peak {20*np.log10(pk):5.1f} dBFS')
