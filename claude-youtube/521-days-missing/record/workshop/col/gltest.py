import moderngl, numpy as np, time
for kw in ({'backend':'egl'},{}):
    try:
        c=moderngl.create_standalone_context(**kw); print(kw,c.info['GL_RENDERER'],c.version_code); break
    except Exception as e: print(kw,'NO',e)
p=c.program(vertex_shader='#version 330\nin vec2 p;void main(){gl_Position=vec4(p,0,1);}',fragment_shader='''#version 330
out vec4 o;uniform float t;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<8;i++){s+=a*n(p);p*=2.03;a*=.5;}return s;}
void main(){vec2 u=gl_FragCoord.xy/1080.;float s=0.;for(int i=0;i<24;i++)s+=fb(u*4.+float(i)*.1+t);o=vec4(vec3(s/24.),1);}''')
f=c.simple_framebuffer((1920,1080)); f.use(); v=c.vertex_array(p,c.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()),'p')
t=time.time()
for i in range(3): p['t']=i; v.render(); f.read()
print((time.time()-t)/3,'s/frame')
