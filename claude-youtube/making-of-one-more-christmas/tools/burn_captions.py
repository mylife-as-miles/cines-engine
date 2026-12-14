"""Burn the captions into the picture: publish/*.en.srt -> out/subs/omc.ass -> out/omc_1080p_subtitled.mp4.

  uv run --no-project --with numpy --with pillow python tools/burn_captions.py [--preview] [--sheets] [--src out/omc_1080p.mp4]

The captions are the upload's own (tools/make_captions.py), so the burned text and the .srt say the same words at the same
times. Identical captions in a row (the cold open's music line, split by the inserts) are joined so they do not flicker.

The look: bottom centre, Inter Bold 50 px, white with a soft dark outline and no box, as film subtitles are.

Where each caption sits was set by looking at every caption on the picture (--sheets: three frames of each, from its start,
middle and end, in out/subs/check_*.jpg), because the picture keeps labels in its bottom band in places (THE FIRST CUT
under the monitor, the timeline's 0:00 / 0:45 / 1:30, chips under the piano roll). PLACE overrides the default for a caption,
by its number in the .srt:
  'low'                 bottom, closer to the edge (clears a label just above the caption)
  'top', 'top_hi'       top centre (top_hi closer to the edge, to clear prints that start at y 150)
  ('at', x, y, an, text)   placed at x, y with ASS alignment an (2 bottom centre, 8 top centre), re-wrapped as text
  ('split', parts, where)  shown as one-line captions in turn, each from the time its first two words are heard
                           (audio/vo/words.json), at where ('low' or 'bottom')
--preview burns fast (ultrafast, CRF 28) for checking; without it the burn is the delivery encode (CRF 18, 12 Mb/s cap) and
the sound is copied untouched.
"""
import argparse, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRT = os.path.join(ROOT, 'publish', 'how_i_made_one_more_christmas.en.srt')
W, H, PX = 1920, 1080, 50
MARGIN = {'bottom': 40, 'low': 12, 'top': 36, 'top_hi': 16}
PLACE = {
    23: 'low', 39: 'low', 52: 'low',                       # a card's edge or a chip row just above the caption
    54: 'top', 55: 'top', 67: 'top', 33: 'top_hi', 69: 'top_hi',      # THE FIRST CUT, the lanes, the size chips, the timeline's labels below
    37: ('at', 1630, 1040, 2, 'Fifteen sections,\nalways in the\nsame order.'),                # beside the prompt's list
    42: ('at', 1590, 1040, 2, 'And every fault\nalready seen goes\ninto the negatives,'),
    43: ('at', 1600, 1066, 2, 'by name: the scowl,\nthe pink wash.'),                         # under the pink print
    56: ('at', 1350, 1072, 2, 'The picture reviewer judged it on\nthe picture alone, and failed it.'),   # right of THE FIRST CUT
    68: ('at', 1210, 30, 8, "Later, the music goes\nsilent, so the chair's\nscrape lands alone."),       # between the still and you
    44: ('split', ['Who pressed the button? Osita did,', 'in CapCut Video Studio, with Seedance 2.5 4K.'], 'low'),
    64: ('split', ['A celesta theme for him, in F major.', 'Plucked strings for the chase,'], 'low'),
    65: ('split', ['in D minor. A soft bed of strings underneath.'], 'low'),
    40: ('split', ['take the designs and the places, never the layout.'], 'low'),          # one line, under the card
    66: ('split', ['Every cue is pinned to the picture.', 'The chase stops dead when the gift falls.'], 'low'),
}


def norm(w):
    return re.sub(r"[^a-z0-9.]", '', w.lower().replace('’', "'")).strip('.')


def parse_srt(path):
    out = []
    for b in open(path, encoding='utf-8').read().strip().split('\n\n'):
        L = b.strip().split('\n'); a, c = L[1].split(' --> ')
        f = lambda x: int(x[:2]) * 3600 + int(x[3:5]) * 60 + float(x[6:].replace(',', '.'))
        out.append({'n': int(L[0]), 't0': f(a), 't1': f(c), 'text': '\n'.join(L[2:])})
    joined = []
    for c in out:
        if joined and joined[-1]['text'] == c['text'] and c['t0'] - joined[-1]['t1'] < 0.15: joined[-1]['t1'] = c['t1']
        else: joined.append(dict(c))
    return joined


def heard(words, first, t0, t1):
    """When the caption part starting with `first` (its first two words) is heard, between t0 and t1."""
    want = [norm(w) for w in first.split()[:2]]
    for i in range(len(words) - 1):
        if t0 - 0.3 <= words[i]['t0'] <= t1 and [norm(words[i]['w']), norm(words[i + 1]['w'])] == want: return words[i]['t0']
    raise SystemExit(f'not heard: {first!r} in {t0:.2f}-{t1:.2f}')


def events(caps, words):
    ev = []
    for c in caps:
        p = PLACE.get(c['n'], 'bottom')
        if isinstance(p, str): ev.append(dict(c, where=p)); continue
        if p[0] == 'at': ev.append(dict(c, where='at', x=p[1], y=p[2], an=p[3], text=p[4])); continue
        parts, where = p[1], p[2]
        if ' '.join(parts).replace('\n', ' ') != c['text'].replace('\n', ' '): raise SystemExit(f'split {c["n"]} changes the words')
        starts = [c['t0']] + [heard(words, s, c['t0'], c['t1']) for s in parts[1:]]
        for k, s in enumerate(parts):
            ev.append(dict(c, text=s, where=where, t0=starts[k], t1=(starts[k + 1] - 0.04) if k + 1 < len(parts) else c['t1'], part=k + 1))
    return ev


def ass_time(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def write_ass(ev, path):
    style = lambda name, an, mv: (f'Style: {name},Inter,{PX},&H00FFFFFF,&H00FFFFFF,&H001C1C1C,&H80000000,-1,0,0,0,100,100,0,0,1,4.2,0,'
                                  f'{an},80,80,{mv},1')
    styles = [style('bottom', 2, MARGIN['bottom']), style('low', 2, MARGIN['low']), style('top', 8, MARGIN['top']), style('top_hi', 8, MARGIN['top_hi'])]
    head = ('[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n'
            'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, '
            'StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
            % (W, H)) + '\n'.join(styles) + '\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
    rows = []
    for e in ev:
        tags = '\\blur1.2' + (f"\\an{e['an']}\\pos({e['x']},{e['y']})" if e['where'] == 'at' else '')
        rows.append(f"Dialogue: 0,{ass_time(e['t0'])},{ass_time(e['t1'])},{'bottom' if e['where'] == 'at' else e['where']},,0,0,0,,"
                    f"{{{tags}}}{e['text'].replace(chr(10), '\\N')}")
    open(path, 'w', encoding='utf-8').write(head + '\n'.join(rows) + '\n')


def sheets(video, ev, out_dir):
    """Three frames of every caption (just after it starts, its middle, just before it ends), twenty captions a sheet."""
    from PIL import Image, ImageDraw
    tmp = os.path.join(out_dir, 'frames'); os.makedirs(tmp, exist_ok=True); tiles = []
    for i, e in enumerate(ev):
        row = []
        for k, t in enumerate((e['t0'] + 0.2, (e['t0'] + e['t1']) / 2, e['t1'] - 0.2)):
            f = os.path.join(tmp, f'{i:03d}_{k}.jpg')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf', 'scale=480:270', f], check=True)
            row.append(Image.open(f))
        tiles.append((e, row))
    for s in range(0, len(tiles), 20):
        grp = tiles[s:s + 20]; sh = Image.new('RGB', (2 * 3 * 480 + 20, 10 * 270), 'white'); d = ImageDraw.Draw(sh)
        for j, (e, row) in enumerate(grp):
            x0, y0 = (j % 2) * (3 * 480 + 20), (j // 2) * 270
            for k, im in enumerate(row): sh.paste(im, (x0 + k * 480, y0))
            d.rectangle([x0, y0, x0 + 64, y0 + 22], fill='yellow'); d.text((x0 + 4, y0 + 5), f"{e['n']}{'.' + str(e['part']) if e.get('part') else ''}", fill='black')
        sh.save(os.path.join(out_dir, f'check_{s // 20 + 1}.jpg'), quality=82)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--src', default='out/omc_1080p.mp4')
    ap.add_argument('--preview', action='store_true'); ap.add_argument('--sheets', action='store_true')
    a = ap.parse_args(); os.chdir(ROOT); os.makedirs('out/subs', exist_ok=True)
    caps = parse_srt(SRT); words = json.load(open('audio/vo/words.json'))
    words = words if isinstance(words, list) else words['words']
    ev = events(caps, words); write_ass(ev, 'out/subs/omc.ass')
    print(f'{len(ev)} burned captions from {len(caps)} ({sum(1 for e in ev if e["where"] != "bottom")} placed off the default)')
    out = 'out/subs/preview.mp4' if a.preview else 'out/omc_1080p_subtitled.mp4'
    enc = ['-preset', 'ultrafast', '-crf', '28'] if a.preview else ['-preset', 'medium', '-crf', '18', '-maxrate', '12M', '-bufsize', '24M']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.src, '-vf', 'ass=out/subs/omc.ass', '-c:v', 'libx264', *enc, '-pix_fmt', 'yuv420p',
                    '-c:a', 'copy', '-movflags', '+faststart', out], check=True)
    print('wrote', out)
    if a.sheets: sheets(out, ev, 'out/subs'); print('wrote out/subs/check_*.jpg')


if __name__ == '__main__':
    sys.exit(main())
