import mido, subprocess, numpy as np, soundfile as sf, sys
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
tests=[('taiko',0,116,50,0,0.6),('melo',0,117,50,0,0.6),('timp',0,47,52,0,1.6),('choir',0,52,60,0,1.0),
       ('vlnfast',20,48,67,0,0.2),('celfast',40,48,57,0,0.2),('cbfast',50,48,45,0,0.2),('pizzvc',40,45,57,0,0.12),
       ('trem',20,44,57,0,1.0),('tpt',0,56,72,0,0.45),('horn',0,60,60,0,1.0),('tbn',0,57,45,0,1.0),('picc',0,72,96,0,0.5),('fl',0,73,84,0,0.5),('ob',0,68,72,0,1.0)]
for name,bank,prog,key,ch,dur in tests:
    mf=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); mf.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo',tempo=500000))
    tr.append(mido.Message('control_change',control=0,value=bank)); tr.append(mido.Message('program_change',program=prog))
    tr.append(mido.Message('note_on',note=key,velocity=100,time=192))
    tr.append(mido.Message('note_off',note=key,velocity=0,time=int(dur*1920)))
    tr.append(mido.Message('control_change',control=121,value=0,time=int(4*1920)))
    mf.save('/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/dvmn/t.mid')
    subprocess.run(['fluidsynth','-ni','-q','-R','0','-C','0','-r','48000','-O','float','-F','t.wav',SF,'t.mid'],check=True,stdout=subprocess.DEVNULL)
    x,sr=sf.read('t.wav'); x=x.mean(1)
    on=int(0.1*sr); off=on+int(dur*sr)
    e=np.sqrt(np.convolve(x**2,np.ones(240)/240,'same'))+1e-9
    db=20*np.log10(e/e.max())
    def at(t): return db[min(len(db)-1,off+int(t*sr))]
    print(f'{name:8s} peak@{(np.argmax(e)-on)/sr*1000:5.0f}ms  at off {at(0):6.1f}  +10ms {at(.01):6.1f}  +50ms {at(.05):6.1f}  +200ms {at(.2):6.1f}  +1s {at(1):6.1f}')
