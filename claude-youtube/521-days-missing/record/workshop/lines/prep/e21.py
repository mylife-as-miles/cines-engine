import sys; sys.path.insert(0,'$WORK/lines/prep'); from ed import edit
edit('shaders/lines_rooms.glsl',[
 ("uniform int NP, first; uniform float rad; uniform vec4 inr; out vec2 ax; out float sl; out vec3 wp;","uniform int NP, first; uniform float rad, nsub; uniform vec4 inr; out vec2 ax; out float sl, fst; out vec3 wp;"),
 ("float st9=abs(dot(dv,vec2(-dr.y,dr.x)))*1.1,","fst=abs(dot(dv,vec2(-dr.y,dr.x)))*nsub/Hpx; float st9=abs(dot(dv,vec2(-dr.y,dr.x)))*1.1,"),
 ("in vec2 ax; in float sl; in vec3 wp; out vec4 o; uniform float head,","in vec2 ax; in float sl, fst; in vec3 wp; out vec4 o; uniform float head,"),
 ("c*=power; float kk=","c*=power*mix(1.,smoothstep(-.02,.60,beh)*smoothstep(-.02,.40,sl),smoothstep(.012,.050,fst)); float kk="),     # sweeping sideways, its ends melt away instead of being cut off
])
edit('shots_lines.py',[("mom=float(i), dE=cm2.eye - cam.eye, dW=.5 * np.array([W[2, 1] - W[1, 2], W[0, 2] - W[2, 0], W[1, 0] - W[0, 1]]),\n                       pnC=","mom=float(i), nsub=float(sub), dE=cm2.eye - cam.eye, dW=.5 * np.array([W[2, 1] - W[1, 2], W[0, 2] - W[2, 0], W[1, 0] - W[0, 1]]),\n                       pnC=")])
