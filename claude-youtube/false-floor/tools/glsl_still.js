// Draws one picture formula (a GLSL fragment with uResolution and uTime, as in gokayfem/glsl-studies) to PNG files, free, in the
// browser's own software renderer: 0.5 to 7 s a picture. Good for flames, run-down drops, a leaf that turns, paper, yarn, plaster.
//   NODE_PATH=$(npm root -g) node glsl_still.js <out dir> <width> <height> <file.glsl>@<t1>,<t2> [more files]
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [,,out,W,H,...jobs]=process.argv; const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const j of jobs){const [f,times]=j.split('@'); const p=await b.newPage({viewport:{width:+W,height:+H}}); await p.setContent(`<body style="margin:0"><canvas id=c width=${W} height=${H}></canvas>`);
 const src=fs.readFileSync(f,'utf8'); const name=f.split('/').pop().slice(0,2)+'_'+f.split('/').slice(-3)[0];
 const err=await p.evaluate(s=>{const g=document.getElementById('c').getContext('webgl2',{preserveDrawingBuffer:true});window.g=g;const sh=(t,x)=>{const o=g.createShader(t);g.shaderSource(o,x);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(o));return o};
  try{const r=g.createProgram();g.attachShader(r,sh(g.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}'));g.attachShader(r,sh(g.FRAGMENT_SHADER,s));g.linkProgram(r);if(!g.getProgramParameter(r,g.LINK_STATUS))throw Error(g.getProgramInfoLog(r));g.useProgram(r);window.r=r;return ''}catch(e){return String(e).slice(0,400)}},src);
 if(err){console.log(name,'ERR',err);continue}
 for(const t of times.split(',')){const ms=await p.evaluate(t=>{const L=n=>g.getUniformLocation(r,n);g.uniform2f(L('uResolution'),g.canvas.width,g.canvas.height);g.uniform1f(L('uTime'),t);const a=performance.now();g.drawArrays(g.TRIANGLES,0,3);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4));return Math.round(performance.now()-a)},+t);
  const d=await p.evaluate(()=>g.canvas.toDataURL('image/png'));fs.writeFileSync(`${out}/${name}_${t}.png`,Buffer.from(d.split(',')[1],'base64'));console.log(name,t,ms+' ms')} await p.close()} await b.close()})();
