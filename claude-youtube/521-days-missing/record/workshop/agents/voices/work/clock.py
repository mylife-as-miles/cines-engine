import sys, json, importlib.util, contextlib, io
sys.dont_write_bytecode=True
sp=importlib.util.spec_from_file_location('asm','tools/assemble.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
c=json.load(open('design/edit/cut_v2.json')); e=io.StringIO()
with contextlib.redirect_stderr(e): segs,end=m.build_clock(c)
json.dump([[k,round(v['start'],5),round(v['speech'],5),round(v['end'],5),v.get('file')] for k,v in segs.items()]+[end],open(sys.argv[1],'w'),indent=0)
print(len(segs),'entries on the clock, end',round(end,3),'s; notes:',e.getvalue().strip() or 'none'); print('missing takes:',[k for k,v in segs.items() if not k.endswith('h') and not v.get('file')])
