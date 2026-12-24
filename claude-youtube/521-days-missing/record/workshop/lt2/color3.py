def load(p): return open(p).read()
def save(p,s): open(p,'w').write(s)
def R(s,x,y,n=1):
    c=s.count(x); assert c==n,(c,x[:90]); return s.replace(x,y)
import os
p=os.environ["ROOT"]+'/scenes/stages/lake_town_mats.py'; s=load(p)
s=R(s,'MOON = (0.56, 0.74, 1.0)         # moonlight','MOON = (0.72, 0.82, 1.0)         # moonlight: the blue of the night is in the sky\'s light, so paint keeps its hue')
a=s.index('    "night": dict(zenith='); b=s.index("}\n\n\ndef sky_group")
s=s[:a]+'''    "night": dict(zenith=(0.020, 0.0175, 0.080), mid=(0.042, 0.043, 0.170), horizon=(0.092, 0.106, 0.290), top=0.80, glow_az=-62.0,
                  glow=(0.045, 0.045, 0.100), glow_w=80.0, glow_h=0.45, cloud=(0.085, 0.085, 0.215), cloud_k=0.35, fill=(0.034, 0.044, 0.095)),
    # first light: blue-violet overhead, then mauve, then rose and peach low down, all the way round, warmest in the east
    "dawn": dict(zenith=(0.120, 0.200, 0.520), mid=(0.420, 0.240, 0.500), horizon=(1.100, 0.360, 0.330), top=0.62, glow_az=88.0,
                 glow=(0.300, 0.200, 0.020), glow_w=120.0, glow_h=0.35, cloud=(1.350, 0.480, 0.340), cloud_k=0.65, fill=(0.120, 0.180, 0.330)),
'''+s[b:]
s=R(s,'''        sky = sky_
    _link(nt, sky, bg.inputs["Color"])''','''        sky = sky_
    # what the sky gives to the shade: a blue fill on top of what is seen, for bounced light only
    lift = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="ADD")
    _link(nt, _n(nt, "ShaderNodeLightPath").outputs["Is Diffuse Ray"], [i for i in lift.inputs if i.name == "Factor" and i.type == "VALUE"][0])
    _link(nt, sky, [i for i in lift.inputs if i.name == "A" and i.type == "RGBA"][0])
    [i for i in lift.inputs if i.name == "B" and i.type == "RGBA"][0].default_value = (*SKYS[time]["fill"], 1.0)
    sky = [o for o in lift.outputs if o.type == "RGBA"][0]
    _link(nt, sky, bg.inputs["Color"])''')
s=R(s,'siding="#E3C277"','siding="#E9CF93"')
s=R(s,'door="#14727A"','door="#178088"')
save(p,s)
