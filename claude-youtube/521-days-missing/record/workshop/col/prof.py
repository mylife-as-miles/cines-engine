import sys, cProfile, pstats, io, runpy
sys.argv = sys.argv[1:]; pr = cProfile.Profile(); pr.enable()
try: runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    pr.disable(); o = io.StringIO(); pstats.Stats(pr, stream=o).sort_stats("tottime").print_stats(16)
    print("\n".join(l[:150] for l in o.getvalue().splitlines() if l.strip()))
