"""Listen back to the takes by sound, not by word: was each name said the way SAY means it, and was any word swallowed?

    ~/venv-voice/bin/python audio/vo/tools/ear_check.py [DIR] [--rows 0.01,0.03]

Meta's phoneme recogniser (facebook/wav2vec2-lv-60-espeak-cv-ft, Apache-2.0, 1.3 GB once, runs here) writes the sounds it hears with
no idea which words they should be. They are laid against the sounds the voice was asked for (lines.json). Every checked name is
printed as meant and as heard; any other word is printed only if most of its sounds are missing. It hears sounds, not stress, and
a creaky last syllable can fool it: LOOK means "a person should listen here", not "wrong". Writes DIR/sounds.json.
"""
import argparse, json, os, re, subprocess, warnings
from pathlib import Path
warnings.filterwarnings('ignore'); os.environ.setdefault('TRANSFORMERS_VERBOSITY', 'error'); os.environ.setdefault('HF_HUB_DISABLE_PROGRESS_BARS', '1')
import numpy as np

ROOT = Path(__file__).resolve().parents[3]; EAR = 'facebook/wav2vec2-lv-60-espeak-cv-ft'
MISAKI = {'A': 'eɪ', 'I': 'aɪ', 'O': 'oʊ', 'W': 'aʊ', 'Y': 'ɔɪ', 'ʧ': 'tʃ', 'ʤ': 'dʒ', 'T': 't', 'ᵊ': 'ə', 'ᵻ': 'ə', 'ɐ': 'ə', 'ʌ': 'ə', 'ɜ': 'ə'}
UNIT = re.compile(r'tʃ|dʒ|eɪ|aɪ|oʊ|aʊ|ɔɪ|[a-zæðŋɐɑɒɔəɚɛɜɡɪɹɾʃʊʌʒθᵻ]')
VOWELS = set('iuəɪɛæɑɔʊ') | {'eɪ', 'aɪ', 'oʊ', 'aʊ', 'ɔɪ'}
NEAR = [set(p.split()) for p in ('ɪ i', 'ʊ u', 'ə ɪ', 'ə ʊ', 'ə ɛ', 'ə ɑ', 'ə æ', 'ə ɔ', 'ɑ ɔ', 'ɔ oʊ', 'ɛ eɪ', 'ɛ æ', 'ɛ ɪ', 't d', 's z', 'k ɡ', 'p b', 'f v', 'θ ð', 'n ŋ', 'ʃ tʃ', 'dʒ tʃ')]


def units(s):
    """either alphabet -> one plain list of sounds"""
    for k, v in MISAKI.items(): s = s.replace(k, v)
    s = s.replace('ː', '').replace('ɚ', 'əɹ').replace('ɾ', 't').replace('ɒ', 'ɑ').replace('g', 'ɡ')
    return ['ɑ' if u == 'a' else 'oʊ' if u == 'o' else 'ɛ' if u == 'e' else u for u in UNIT.findall(s)]


def heard_units(ph):
    out = []
    for p in ph:
        u = units(p)
        if p.startswith('ɜ') and 'ɹ' not in p: u = ['ə', 'ɹ']      # its "bird" vowel has the r inside
        out += u
    return [u for i, u in enumerate(out) if not (i and u == 'ɹ' and out[i - 1] == 'ɹ')]


def cost(a, b):
    return 0 if a == b else .35 if any({a, b} == n for n in NEAR) else .7 if a in VOWELS and b in VOWELS else 1.2


def align(want, got):
    n, m = len(want), len(got); D = np.zeros((n + 1, m + 1)); D[:, 0] = np.arange(n + 1) * .8; D[0] = np.arange(m + 1) * .8
    for i in range(1, n + 1):
        for j in range(1, m + 1): D[i, j] = min(D[i - 1, j - 1] + cost(want[i - 1], got[j - 1]), D[i - 1, j] + .8, D[i, j - 1] + .8)
    i, j, pair = n, m, [[] for _ in range(n)]; loss = np.zeros(n)
    while i or j:
        if i and j and abs(D[i, j] - D[i - 1, j - 1] - cost(want[i - 1], got[j - 1])) < 1e-9: i -= 1; j -= 1; pair[i].insert(0, got[j]); loss[i] += cost(want[i], got[j])
        elif i and abs(D[i, j] - D[i - 1, j] - .8) < 1e-9: i -= 1; loss[i] += .8
        else: j -= 1; (pair[i - 1] if i else pair[0]).insert(1 if i else 0, got[j])
    return pair, loss, D[n, m]


class Ear:
    def __init__(self):
        import torch
        from huggingface_hub import hf_hub_download
        from transformers import Wav2Vec2ForCTC
        self.t, d = torch, [hf_hub_download(EAR, f) for f in ('config.json', 'vocab.json', 'pytorch_model.bin')]
        self.names = {v: k for k, v in json.load(open(d[1])).items()}; self.m = Wav2Vec2ForCTC.from_pretrained(Path(d[0]).parent).eval()

    def hear(self, f):
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
        x = (x - x.mean()) / (x.std() + 1e-7)
        with self.t.inference_mode(): ids = self.m(self.t.from_numpy(x.copy())[None]).logits[0].argmax(-1).tolist()
        return [self.names[i] for k, i in enumerate(ids) if (not k or i != ids[k - 1]) and not self.names[i].startswith('<')]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dir', nargs='?', default=str(ROOT / 'out/vo/lines')); ap.add_argument('--rows', default=''); a = ap.parse_args()
    D = Path(a.dir); pick = [x for x in a.rows.split(',') if x]; lines = [l for l in json.load(open(D / 'lines.json', encoding='utf-8')) if not pick or l['id'] in pick]
    ear, rep, look, wrong, total = Ear(), [], [], 0.0, 0
    for l in lines:
        ph, hints = l['phonemes'], re.findall(r'\[([^\]]+)\]\(/([^/]+)/\)', l['sent'])
        for _, v in hints: ph = ph.replace(v, v.replace(' ', ''))        # a hint may have a space in it: still one name
        got = ear.hear(D / l['file']); words = [w for w in re.split(r'[\s|—]+', ph) if units(w)]; want = [u for w in words for u in units(w)]
        pair, loss, c = align(want, heard_units(got)); wrong += c; total += len(want); k = 0; names = []
        said = {re.sub(r'[ˈˌ\s]', '', v): n for n, v in hints}
        for w in words:
            n = len(units(w)); g, s = [u for p in pair[k:k + n] for u in p], loss[k:k + n]; k += n
            bare = re.sub(r'[^\wᵊᵻ]|[ˈˌ]', '', w); name = said.get(bare)
            if name:
                ok = not (s >= .7).any(); names.append((name, ' '.join(units(w)), ' '.join(g), ok))
                print(f"{l['id']:6s}{name:14s} meant {' '.join(units(w)):22s} heard {' '.join(g):22s} {'ok' if ok else 'LOOK'}", flush=True)
                if not ok: look.append(f"{l['id']} {name}: meant {' '.join(units(w))}, heard {' '.join(g)}")
            elif n >= 3 and s.sum() / n > .45: look.append(f"{l['id']} a word may be swallowed: meant {' '.join(units(w))}, heard {' '.join(g) or 'nothing'}")
        rep.append({'id': l['id'], 'heard': ' '.join(got), 'sound_error': round(c / max(1, len(want)), 3), 'names': names})
    print(f'sound error {wrong / max(1, total):.3f} over {total} sounds (clean takes of this voice: about 0.03, rarely over 0.09)')
    for s in look: print('LOOK', s)
    json.dump({'sound_error': round(wrong / max(1, total), 4), 'lines': rep}, open(D / 'sounds.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
