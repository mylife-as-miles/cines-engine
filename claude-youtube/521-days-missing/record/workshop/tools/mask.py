import sys, re
mask = [w.strip() for w in open('/home/user/cines-engine/claude-youtube/521-days-missing/archive/media/records/raw/.mask') if w.strip()]
extra = sys.argv[2:] if len(sys.argv) > 2 else []
pat = re.compile('|'.join(re.escape(w) for w in mask + extra), re.I)
txt = open(sys.argv[1], errors='replace').read()
sys.stdout.write(pat.sub('[NAME]', txt))
