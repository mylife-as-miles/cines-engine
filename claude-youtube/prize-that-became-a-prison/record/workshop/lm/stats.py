import bpy, numpy as np, sys
for f in sys.argv[sys.argv.index("--")+1:]:
    im = bpy.data.images.load(f)
    w, h = im.size
    a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]
    l = a @ np.array([0.2126, 0.7152, 0.0722])
    print(f.split("/")[-1], "mean %.3f" % l.mean(), "p50 %.3f p90 %.3f p99 %.3f max %.3f" % tuple(np.percentile(l, [50, 90, 99, 100])),
          "black<0.02: %.0f%%" % (100 * (l < 0.02).mean()), "clip>0.98: %.2f%%" % (100 * (l > 0.98).mean()))
    # thirds
    for name, sl in (("left", l[:, :w//3]), ("mid", l[:, w//3:2*w//3]), ("right", l[:, 2*w//3:])):
        print("   ", name, "mean %.3f p90 %.3f" % (sl.mean(), np.percentile(sl, 90)))
