"""three frames of every finished clip on one sheet (first, middle, last), two clips side by side, only the shot's number as a label"""
import sys, subprocess, numpy as np, cv2, json, os
ids = ["v2-02-11d", "v2-03-02b", "v2-05-08", "v2-06-06b", "v2-06-07b", "v2-06-07c", "v2-06-08", "v2-08-01b", "v2-08-03b", "v2-08-03c"]
P = json.load(open("design/edit/footage.json"))["shots"]; tw, th = 264, 149; cells = []
for i in ids:
    n = P[i]["frames"]; f = f"out/footage/{i}.mp4"; c = np.full((th + 24, 3 * tw, 3), 14, np.uint8)
    cv2.putText(c, i, (6, 16), 0, 0.45, (190, 190, 190), 1, cv2.LINE_AA)
    if os.path.exists(f):
        for k, q in enumerate((2, n // 2, n - 3)):
            r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", f"{(q - 0.5) / 24:.5f}", "-i", f, "-frames:v", "1", "-vf", f"scale={tw * 2}:{th * 2}:flags=area:in_color_matrix=bt709:out_range=pc,format=bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout
            c[24:, k * tw:(k + 1) * tw] = cv2.resize(np.frombuffer(r, np.uint8).reshape(th * 2, tw * 2, 3), (tw, th), interpolation=cv2.INTER_AREA)
            if k: c[24:, k * tw - 1:k * tw + 1] = 14
    cells.append(c)
rows = [np.hstack([cells[a], np.full((th + 24, 16, 3), 14, np.uint8), cells[a + 1]]) for a in range(0, len(cells), 2)]
cv2.imwrite(sys.argv[1], np.vstack(rows + [np.full((8, rows[0].shape[1], 3), 14, np.uint8)]), [1, 92]); print("sheet", np.vstack(rows).shape)
