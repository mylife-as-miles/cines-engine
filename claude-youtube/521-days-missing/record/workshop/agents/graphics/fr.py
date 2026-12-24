"""fr.py: frames of a clip, exact, read as BT.709 (module)"""
import subprocess, numpy as np
def frames(v, a, b=None, w=1920, h=1080):
    b = b if b is not None else a + 1
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(v), "-vf", f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
