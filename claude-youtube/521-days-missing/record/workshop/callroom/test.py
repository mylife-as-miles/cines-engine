import sys
R="/home/user/cines-engine/claude-youtube/521-days-missing/"
sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, setkit as sk
sk.reset()
import call_room as cr
cr.build(True)
for n,l in cr.st.LIGHTS.items():
    c=l.light_linking.receiver_collection
    print(n, l.lightgroup, c and (c.name,len(c.objects),{x.light_linking.link_state for x in c.collection_objects}))
