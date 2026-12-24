import json, sys
a, b = (json.load(open(f)) for f in sys.argv[1:3])
for k in ("obj", "mat", "grp", "cams"):
    A, B = a[k], b[k]
    print(k, "only first:", sorted(set(A) - set(B))[:20], "| only second:", sorted(set(B) - set(A))[:40], "| changed:", sorted(x for x in A if x in B and A[x] != B[x])[:60])
