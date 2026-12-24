import os,json
os.environ['EARSHOT_THREADS']='2'
from earshot import api
R='/home/user/cines-engine/claude-youtube/521-days-missing/'
for f,want in (('audio/score/v2_one.flac','slow melancholic piano and cello, documentary film score'),('audio/score/v2_two.flac','gentle hopeful piano and strings, film score')):
    r=api.match(R+f,want,alts=['drums and percussion','electronic synthesizer music','a video game soundtrack','a person singing','horror music','cheerful upbeat music'])
    print(f,json.dumps(r,default=str)[:900])
