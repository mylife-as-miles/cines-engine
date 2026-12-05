#!/usr/bin/env python3
"""TWELVE: what a take with singing in it holds, measured here (no ears).

    python tools/sung_take_check.py out/takes/T01_girl-sings_t1.mp4

Prints: the picture's size, rate and length; where sound is; the singer's pitch (median and range) and the notes she
moves through, as semitones above her last note; how much of the sound lies under 180 Hz (an instrument or a drone
under a small child would show there); and writes the sound alone beside the take for the speech model (tools of the
other film: hear.py). The carol's last phrase, "a partridge in a pear tree", runs 7, 9, 5, 4, 0, 2, 0 semitones above
its last note: a take that sings it should show that fall of a fifth with a small rise and fall at the end.
"""
import json, subprocess, sys, warnings
import numpy as np, librosa, soundfile as sf
warnings.filterwarnings('ignore')


def main():
    path = sys.argv[1]
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path], capture_output=True, check=True).stdout)
    for s in info['streams']:
        if s['codec_type'] == 'video': print('picture %sx%s  %s fps  %.2f s' % (s['width'], s['height'], s['r_frame_rate'], float(info['format']['duration'])))
        if s['codec_type'] == 'audio': print('sound   %s  %s Hz  %s ch' % (s['codec_name'], s['sample_rate'], s['channels']))
    wav = path.rsplit('.', 1)[0] + '.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-vn', '-ac', '1', '-ar', '22050', wav], check=True)
    y, sr = librosa.load(wav, sr=22050, mono=True)
    hop = 256
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=hop)[0]; t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
    db = 20 * np.log10(rms + 1e-6); on = db > (db.max() - 30)
    print('peak %.1f dB, sound present %.2f to %.2f s' % (db.max(), t[on][0], t[on][-1]))
    f0, vflag, _ = librosa.pyin(y, fmin=140, fmax=1000, sr=sr, frame_length=2048, hop_length=hop)
    tt = librosa.frames_to_time(np.arange(len(f0)), sr=sr, hop_length=hop)
    v = np.isfinite(f0) & (np.interp(tt, t, db) > db.max() - 30)
    if v.sum() < 10:
        print('no pitched voice found'); return
    print('pitch   median %.0f Hz (%.0f to %.0f), voiced %.0f %% of the take' % (np.nanmedian(f0[v]), np.nanpercentile(f0[v], 5), np.nanpercentile(f0[v], 95), 100 * v.mean()))
    # notes: runs of voiced frames whose pitch stays within a semitone
    midi = 69 + 12 * np.log2(f0 / 440.0); notes = []; i = 0; n = len(midi)
    while i < n:
        if not v[i]: i += 1; continue
        j = i; ref = midi[i]
        while j + 1 < n and v[j + 1] and abs(midi[j + 1] - np.median(midi[i:j + 1])) < 0.9: j += 1
        if tt[j] - tt[i] >= 0.09: notes.append((tt[i], tt[j], float(np.median(midi[i:j + 1]))))
        i = j + 1
    if notes:
        last = notes[-1][2]
        print('notes (start s, length s, semitones above her last note):')
        print('   ' + '  '.join('%.2f/%.2f/%+.1f' % (a, b - a, m - last) for a, b, m in notes))
        print('   last note %.0f Hz' % (440 * 2 ** ((last - 69) / 12)))
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512)) ** 2; fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    print('energy under 180 Hz: %.2f %% of the whole' % (100 * S[fr < 180].sum() / S.sum()))
    print('sound written to', wav)


if __name__ == '__main__':
    main()
