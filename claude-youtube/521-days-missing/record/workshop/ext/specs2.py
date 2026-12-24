from specs import *
import copy
h=SKY["house_day"]; h["heaps"].update(lo=.515,hi=.60,scale=3.0,flat=2.4,lit=L("f7f0e2"),shade=L("7590b0"),z0=(.02,.10),z1=(.30,.58),seed=(2.9,6.2,1.4)); h["streaks"].update(k=.5,lo=.49,hi=.76)
n=SKY["house_night"]; n["ramp"]=[(0,L("2f7488")),(.03,L("236280")),(.10,L("164a69")),(.24,L("0d3552")),(.48,L("08263f")),(.85,L("061b30"))]
n["low"]=(L("4f8f98"),.035,.25,.25); n["stars"]=1.2; n["streaks"].update(k=.42,rgb=L("6f9fae")); n["heaps"].update(lit=L("86b0ba"),shade=L("1b4460"),scale=3.4,seed=(5.5,2.2,2.9)); n["milk"]=(L("2a5f86"),(0.45,-0.55,0.70),.22,.16)
f=copy.deepcopy(n); SKY["house_far"]=f
f["ramp"]=[(0,L("3b7f92")),(.012,L("2a6a86")),(.04,L("185072")),(.09,L("0e3a5c")),(.15,L("092a48")),(.5,L("061b30"))]; f["low"]=(L("5a98a0"),.010,.25,.2)
f["heaps"].update(scale=13,flat=3.6,z0=(.012,.035),z1=(.085,.14),lo=.55,hi=.67,seed=(1.5,2.2,2.9),k=.8); f["streaks"].update(k=0.0)
f["stars_from"]=(.02,.09)
r=SKY["road_day"]; r["ramp"]=[(0,L("ecca92")),(.016,L("dfcaa4")),(.05,L("a9c0c4")),(.10,L("6fa3c4")),(.20,L("3a7db8")),(.42,L("205f9f")),(.8,L("154a83"))]
r["low"]=(L("f0c07a"),.018,.25,.40); r["heaps"].update(lo=.52,hi=.61,scale=3.2,flat=2.6,shade=L("7f87a8"),lit=L("f8e4c4"),z0=(.03,.09),z1=(.26,.48)); r["streaks"].update(k=.5,lo=.49)
q=SKY["road_night"]; q["ramp"]=[(0,L("5f6ba6")),(.03,L("41599a")),(.09,L("244580")),(.20,L("133364")),(.42,L("0a2148")),(.85,L("071632"))]
q["low"]=(L("8a86b8"),.028,.20,.40); q["glow"]=(L("1f3a66"),9.0,.30); q["stars"]=1.2; q["heaps"].update(scale=3.4,lit=L("8f9ec8"),shade=L("22356a"),seed=(7.7,1.1,2.6)); q["streaks"].update(k=.4)
h["ramp"]=[(0,L("d2cdb8")),(.03,L("a3bfc4")),(.10,L("5a97bd")),(.22,L("2e6fa8")),(.45,L("19538f")),(.85,L("103f74"))]
r["ramp"]=[(0,L("e0ae72")),(.014,L("dbb98c")),(.045,L("a6b4b6")),(.10,L("5f95b8")),(.20,L("2f6fa8")),(.42,L("1a558f")),(.8,L("103f74"))]
r["low"]=(L("ecc080"),.016,.25,.40)
q["ramp"]=[(0,L("5a5c98")),(.03,L("3c4d8a")),(.09,L("213c72")),(.20,L("112b58")),(.42,L("091c40")),(.85,L("06122b"))]; q["low"]=(L("8278a8"),.024,.20,.40)
