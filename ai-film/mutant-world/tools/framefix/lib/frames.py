"""Frame access for the Mutant World master (shared by all agents).
read(start, n) -> uint8 array (n, 1080, 1920, 3) RGB, frames start..start+n-1.
Frame idx has pts idx/24 exactly; we seek a millisecond before it."""
import subprocess, numpy as np, csv, functools
MASTER = '/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/foothold_master/Foothold_Knock_Twice_master_v2.mov'
LOG = '/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/drive_foothold/Foothold_Frame_Log.csv'
N_FRAMES, FPS, W, H = 3226, 24, 1920, 1080
SUB_WINDOWS = [(9.20, 10.80), (26.70, 28.30), (90.90, 92.90)]  # burned-in subtitles, seconds
HOLD_OVERRIDE = {452: 450}  # master v2: 452 now repeats the 450/451 drawing (the grip fix)
MONO_FLASH = [328, 360, 1156, 1669, 2488, 2917, 3081]

def read(start, n=1, path=MASTER, threads=1):
    t = max(0.0, start / FPS - 0.001)
    cmd = ['ffmpeg', '-v', 'error', '-threads', str(threads), '-ss', f'{t:.4f}', '-i', path,
           '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).copy()

@functools.lru_cache(None)
def log():
    """Frame log rows: dict idx -> dict(moment, source, exposure, tick, overlay, camera, mono)."""
    out = {}
    for r in list(csv.reader(open(LOG, encoding='utf-8-sig')))[1:]:
        out[int(r[0])] = dict(moment=r[2], flag=r[3], source=int(r[5]), exposure=int(r[6] or 0),
                              tick=int(r[7] or 0), overlay=r[8] == 'Yes', camera=r[9] == 'Yes', mono=r[10] == 'Yes')
    return out

def drawing_id(idx):
    """Index of the frame where the drawing shown at idx was first exposed (tick 1).
    Seed anything random with this, so a held drawing gets the identical overlay."""
    L = log(); i = idx
    if i in HOLD_OVERRIDE: i = HOLD_OVERRIDE[i]
    while i > 0 and L[i]['tick'] != 1:
        i -= 1
    return i

def in_subtitle(idx):
    t = idx / FPS
    return any(a - 0.05 <= t <= b + 0.05 for a, b in SUB_WINDOWS)
