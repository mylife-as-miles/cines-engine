"""chain.py <npz> <outstem> <state...>: prints the json per state from a MIX dict given here"""
import sys, json, subprocess, os
SP=os.path.dirname(os.path.abspath(__file__))
m=dict(on=(1.5,2.1,2.8,3.2),standby=0.12,far=2.2,laptop=1.1,display=13.0,halo=1.1,strip=(13.0,15.0,17.0),spill=(2.4,4.5,5.5))
def lit(mask,k):
    return all(c=="1" for c in mask[:k+1]) and (mask[k+1]=="1" or "1" in mask[k+2:])
args=[]
for s in sys.argv[3:]:
    g={f"pool{i}":m["on"][i]*(1 if s[i]=="1" else m["standby"]) for i in range(4)}; g["far"]=m["far"]; g["laptop"]=m["laptop"] if s[3]=="1" else 0.
    sg=dict(display=m["display"],halo=m["halo"])
    for k in range(3):
        if lit(s,k): sg.update({f"strip{k}":m["strip"][k],f"spill{k}":m["spill"][k]})
    args+= [f"{sys.argv[2]}_{s}.png", json.dumps(dict(gains=g,signal=sg))]
subprocess.run(["python3",SP+"/dev.py",sys.argv[1]]+args,check=True)
