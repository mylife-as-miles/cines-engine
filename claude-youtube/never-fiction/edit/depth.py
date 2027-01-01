"""How far away everything in a picture is, from the same render as the picture. The places write it in three forms; this reads them all.

    find(picture, cam) -> [form, file] or None                 picture: out/stages/<place>/final_<cam>_<state>.png
    load([form, file], (w, h)) -> z, meta                      metres along the camera's axis, twice the picture's size; the lens

  "millimetres"  <name>_depth.png, 16 bit, 65535 = farther than 65 m, with <name>.camera.json       his places
  "near"         <name>.depth.npz, w = 1 / metres, 3840x2160, with <name>.depth.json                the street, the hall, the plain room
  "metres"       m_depth in <name>.layers.npz, the lens in its "meta"                                home

Look at one:  <gfx python> edit/depth.py out/stages/hospital_bay/final_him_night.png him out.png
"""
import json
import os
import sys


def find(picture, cam):
    """A state of the light (final_him_dip) has the depth of its camera (final_him): the name is shortened word by word, never past the camera's own."""
    folder, stem = os.path.split(os.path.splitext(picture)[0])
    prefix = stem.split("_")[0] + "_" if "_" in stem else ""
    rest = stem[len(prefix):].split("_")
    while rest and ("_".join(rest) == cam or "_".join(rest).startswith(cam + "_")):
        name = "_".join(rest)
        for n in (prefix + name, name):
            p = os.path.join(folder, n)
            if os.path.exists(p + ".depth.json") and os.path.exists(p + ".depth.npz"): return ["near", p + ".depth.npz"]
            if os.path.exists(p + "_depth.png"): return ["millimetres", p + "_depth.png"]
            if os.path.exists(p + ".layers.npz") and inside(p + ".layers.npz", "m_depth"): return ["metres", p + ".layers.npz"]
        rest.pop()
    return None


def inside(f, name):
    import zipfile
    try: return name + ".npy" in zipfile.ZipFile(f).namelist()
    except (zipfile.BadZipFile, OSError): return False                # being written just now


def load(found, size):
    import cv2
    import numpy as np
    form, f = found
    if form == "near":
        w = np.load(f)["w"].astype(np.float32); m = json.load(open(f.replace(".npz", ".json")))
        meta = dict(lens_mm=m["lens_mm"], sensor_mm=m["sensor_mm"], focus_m=m["focus_m"], fstop=m["fstop"], blur=m.get("blur", True))
    elif form == "millimetres":
        d = cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32); w = np.where((d > 0) & (d < 65500), 1000 / np.maximum(d, 1), 0).astype(np.float32)
        c = f.replace("_depth.png", ".camera.json"); m = json.load(open(c)) if os.path.exists(c) else {}
        meta = dict(lens_mm=m.get("lens", 35.0), sensor_mm=36.0, focus_m=m.get("focus"), fstop=m.get("fstop", 4.0), blur=bool(m.get("focus")))
    else:
        L = np.load(f); d = L["m_depth"].astype(np.float32); d = d[..., 0] if d.ndim == 3 else d; w = np.where(np.isfinite(d) & (d > 0) & (d < 5e4), 1 / np.maximum(d, 1e-3), 0).astype(np.float32)
        m = json.loads(str(L["meta"]))["cam"]; meta = dict(lens_mm=m["mm"], sensor_mm=36.0, focus_m=m.get("focus"), fstop=m.get("fstop") or 4.0, blur=bool(m.get("fstop")))
    w = twice(w, (size[0] * 2, size[1] * 2))
    return np.where(w > 2e-6, 1 / np.maximum(w, 2e-6), 0).astype(np.float32), meta


def twice(w, size):
    """To the size asked for. Where one thing stands before another a value between the two is no place at all: there each sample goes
    to the nearer side or the farther one, so an outline stays an outline."""
    import cv2
    import numpy as np
    if w.shape[1] >= size[0]: return w if w.shape[1] == size[0] else cv2.resize(w, size, interpolation=cv2.INTER_NEAREST)
    k = np.ones((3, 3), np.uint8); far, near = (cv2.resize(f(w, k), size, interpolation=cv2.INTER_NEAREST) for f in (cv2.erode, cv2.dilate))
    even = cv2.resize(w, size, interpolation=cv2.INTER_LINEAR); edge = near - far > .035 * near
    return np.where(edge, np.where(even > (near + far) / 2, near, far), even).astype(np.float32)


if __name__ == "__main__":
    import cv2
    import numpy as np
    found = find(os.path.abspath(sys.argv[1]), sys.argv[2])
    if not found: raise SystemExit("no depth beside this picture")
    z, meta = load(found, (960, 540)); ok = z > 0; w = np.where(ok, 1 / np.maximum(z, 1e-3), 0)
    print(found, meta, "metres: " + " ".join(f"{v:.2f}" for v in np.percentile(z[ok], (1, 25, 50, 75, 99))), f"nothing there: {100 * (~ok).mean():.0f} %")
    if len(sys.argv) > 3: cv2.imwrite(sys.argv[3], np.clip(255 * (w / np.percentile(w, 99)) ** .6, 0, 255).astype(np.uint8))
