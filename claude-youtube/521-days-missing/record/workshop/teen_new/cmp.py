import sys, json, struct, numpy as np
def meshes(p):
    b=open(p,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; j=json.loads(b[20:20+n]); bin0=20+n+8
    out={}
    for m in j["meshes"]:
        k=0; pts=[]
        for pr in m["primitives"]:
            a=j["accessors"][pr["attributes"]["POSITION"]]; v=j["bufferViews"][a["bufferView"]]
            off=bin0+v.get("byteOffset",0)+a.get("byteOffset",0); st=v.get("byteStride",12)
            arr=np.frombuffer(b,np.uint8,count=(a["count"]-1)*st+12,offset=off)
            if st==12: P=arr.view(np.float32).reshape(-1,3)
            else: P=np.lib.stride_tricks.as_strided(arr,(a["count"],12),(st,1)).copy().view(np.float32).reshape(-1,3)
            pts.append(P)
        out[m.get("name","?")]=np.vstack(pts)
    return out, [n.get("name") for n in j["nodes"] if "mesh" in n]
for name in ("a","relaxed","sitting"):
    A,_=meshes(f"/home/user/BeyondEngine/Projects/521-cast/editor/teen-{name}.glb"); B,nb=meshes(sys.argv[1]+f"/teen-{name}.glb")
    print(name, "old", {k:len(v) for k,v in A.items()}); print("   new", {k:len(v) for k,v in B.items()})
    for k in A:
        if k in B and len(A[k])==len(B[k]): print("   ", k, "max move mm", round(float(np.abs(A[k]-B[k]).max()*1000),3))
        else: print("   ", k, "DIFFERENT count or missing")
