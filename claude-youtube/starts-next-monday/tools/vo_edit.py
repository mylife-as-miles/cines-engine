"""Prepare the author's voice-over as the narration track, and its word times on that clock.

  python3 tools/vo_edit.py      -> out/vo/narration.wav (48 kHz mono, 24-bit) and audio/vo/words.json

No cuts: the take is used whole (208.8 s). Word times come from Whisper small.en run in 28 s windows with 4 s of overlap (only the middle of each window is kept)
(audio/vo/voice_words_whisper.json); words repeated where two windows overlap are dropped here, and the known mishearings are corrected below.
The fixes were settled by re-hearing the doubtful passages with whisper-large-v3-turbo (word timestamps), 2026-12-07.
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'audio', 'vo', 'voice.flac')
OUT = os.path.join(ROOT, 'out', 'vo', 'narration.wav')

# Whole-token fixes, applied wherever the token appears.
FIX = {'1.': 'One.'}
# Fixes pinned to one source word (its t0): the replacement words with their own times. An empty list drops the word.
FIX_AT = {
    23.16: [('Monday', 23.12, 23.56), ('you.', 23.56, 24.06)],     # 'MondayU.'
    24.5:  [('Monday', 24.48, 24.78), ('you', 24.78, 25.08)],      # 'MondayU'
    25.6:  [('five,', 25.62, 26.22), ('drinks', 26.22, 26.64)],    # small.en missed 'drinks'
    26.6:  [('water,', 26.64, 27.3)],
    48.78: [],                                                     # '-coded' joins 'color' below
    75.88: [('Due', 75.88, 76.0)],                                 # 'Do to Monday': the postponement notice, 'Due to Monday'
}
JOIN = {'color': 'color-coded'}   # 'color' '-coded' -> one word spanning both


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', SRC, '-af', 'aresample=48000', '-c:a', 'pcm_s24le', OUT], check=True)
    words = json.load(open(os.path.join(ROOT, 'audio', 'vo', 'voice_words_whisper.json')))
    out = []
    for i, w in enumerate(words):
        key = round(w['t0'], 2)
        if key in FIX_AT:
            repl = [{'w': a, 't0': b, 't1': c} for a, b, c in FIX_AT[key]]
        elif w['w'] in JOIN and i + 1 < len(words) and words[i + 1]['w'].startswith('-'):
            repl = [{'w': JOIN[w['w']], 't0': w['t0'], 't1': words[i + 1]['t1']}]
        else:
            repl = [{'w': FIX.get(w['w'], w['w']), 't0': w['t0'], 't1': w['t1']}]
        for r in repl:
            if out and r['t0'] < out[-1]['t0']:          # time runs backwards: a phrase re-transcribed where two windows overlap
                continue
            if out:
                p = out[-1]
                a, b = p['w'].lower().strip('.,?!'), r['w'].lower().strip('.,?!')
                if a == b and r['t0'] < p['t1'] - 0.01:  # a window-seam duplicate starts inside the previous word: keep the first, extend its end
                    p['t1'] = max(p['t1'], r['t1']); continue
            out.append(r)
    json.dump({'source': 'audio/vo/voice.flac', 'cuts_src_s': [], 'words': out},
              open(os.path.join(ROOT, 'audio', 'vo', 'words.json'), 'w'), indent=0)
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', OUT]))
    print(f'{OUT}: {dur:.2f} s; {len(out)} words from {len(words)} heard')


if __name__ == '__main__':
    main()
