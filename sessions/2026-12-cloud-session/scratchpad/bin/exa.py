import json, sys, subprocess
# usage: exa.py fetch url [url...] [--max N] [--offset N]  |  exa.py search "query" "objective" [num]
args = sys.argv[1:]
mode = args[0]
if mode == "fetch":
    urls=[]; mx=20000; off=0
    i=1
    while i < len(args):
        if args[i]=="--max": mx=int(args[i+1]); i+=2
        elif args[i]=="--offset": off=int(args[i+1]); i+=2
        else: urls.append(args[i]); i+=1
    params={"name":"web_fetch_exa","arguments":{"urls":urls,"maxCharacters":mx,"offset":off}}
else:
    params={"name":"web_search_exa","arguments":{"query":args[1],"objective":args[2],"numResults":int(args[3]) if len(args)>3 else 10}}
body=json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":params})
out=subprocess.run(["curl","-s","--max-time","120","-X","POST","https://mcp.exa.ai/mcp","-H","Content-Type: application/json","-H","Accept: application/json, text/event-stream","--data-binary","@-"],input=body.encode(),capture_output=True).stdout.decode("utf-8","replace")
for line in out.splitlines():
    if line.startswith("data: "):
        try:
            d=json.loads(line[6:])
        except Exception:
            print(line); continue
        if "error" in d: print("ERROR",d["error"])
        for c in d.get("result",{}).get("content",[]):
            if c.get("type")=="text": print(c["text"])
