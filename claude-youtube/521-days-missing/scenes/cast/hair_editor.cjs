// Fit the cast's haircuts (hair/design.py recipes) to their heads in Beyond Engine, the author's character editor,
// and read the settled strands back for Blender.
//
//   node hair_editor.cjs scalp                 once: the editor's mean scalp shape, for hair/design.py
//   node hair_editor.cjs <design dir> [ids...]
//
// <design dir>/<id>.bin comes from hair/design.py (480 editable guides, 20000 strands, named lock groups). For each
// character: the same body and face as build_editor.cjs (cast_spec.json), the haircut applied as an ordinary
// editable strand hairstyle (roots bound to the scalp, settled on the body and outfit), the GroomLab passes in
// hair/<id>.json, captures, then to $HAIR_OUT (default /home/user/BeyondEngine/Projects/521-cast/hair):
//   <id>-<editor pose>.strands.bin    the fitted guides and strands on that head, and the head's transform
// Those files are bound to Epic-derived heads: they stay outside Git. Needs the editor on $BEYOND_URL (default
// http://127.0.0.1:5848) and the global playwright. No paid or online service is called. The editor's own .hair
// download is not used: for any strand hair outside its catalogue it asks for agreement to the SAFE-Hair research
// terms, which do not apply to hair authored here and are not a script's to accept.
const {chromium}=require('playwright')
const fs=require('fs')
const path=require('path')
const spec=require('./cast_spec.json').characters
const base=process.env.BEYOND_URL||'http://127.0.0.1:5848'
const OUT=process.env.HAIR_OUT||'/home/user/BeyondEngine/Projects/521-cast/hair'
const SHOTS=process.env.HAIR_SHOTS||path.join(OUT,'captures')
const log=(...a)=>console.log(new Date().toISOString().slice(11,19),...a)
fs.mkdirSync(OUT,{recursive:true});fs.mkdirSync(SHOTS,{recursive:true})

async function session(){
  const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
  const page=await browser.newPage({viewport:{width:1100,height:800}})
  page.setDefaultTimeout(1200000)
  page.on('pageerror',e=>log('PAGEERROR',e.message))
  const ready=()=>page.waitForFunction(()=>window.forma&&!forma.loading&&!forma.pending&&document.documentElement.dataset.ready==='true',null,{polling:1000})
  const cmd=(name,args={},files=false)=>page.evaluate(async([name,args,files])=>{
    const {runEditorCommand}=await import('/src/automation/editor.js')
    return await runEditorCommand(forma,'control',name,args,files?{capture:true,files:{}}:{capture:true})
  },[name,args,files])
  const settle=async(ms=800)=>{await page.waitForTimeout(ms);await ready()}
  return {browser,page,ready,cmd,settle}
}

// Body, face, skin and age, exactly as build_editor.cjs makes them.
async function person(s,id){
  const c=spec[id]
  await s.page.goto(base+'/?qa=1&preset='+c.base)
  await s.ready()
  await s.page.evaluate(n=>forma.edit(st=>{st.name=n}),'Cast '+id)
  const face=await s.page.evaluate(async f=>{
    const {allPresets}=await import('/src/head/catalog.js')
    const v={}
    for(const [k,x] of Object.entries(allPresets[f.preset]?.values||{}))v[k]=x*(f.mix??1)
    for(const [k,x] of Object.entries(f.values||{}))v[k]=(v[k]||0)+x
    return v
  },c.face)
  const changes=[...Object.entries(c.controls).map(([id,value])=>({id,value})),
    ...Object.entries(face).map(([k,v])=>({id:'face.'+k,value:Math.max(-100,Math.min(100,Math.round(v)))}))]
  await s.cmd('beyond_engine_set_controls',{changes})
  await s.settle()
  if(c.age){
    await s.page.evaluate(async y=>{
      const {applyAge,profiles}=await import('/src/aging/model.js')
      forma.edit(st=>applyAge(st,y,profiles.Balanced),'commit',{range:true})
    },c.age)
    await s.settle(1500)
  }
  if(c.post_age_controls){
    await s.cmd('beyond_engine_set_controls',{changes:Object.entries(c.post_age_controls).map(([id,value])=>({id,value}))})
    await s.settle()
  }
}

async function capture(s,file,angle,focus='head',size=640){
  const cap=await s.cmd('beyond_engine_capture',{angle,focus,width:size,height:size})
  if(cap.image?.data)fs.writeFileSync(file,Buffer.from(cap.image.data,'base64'))
}

// The recipe's strands as a strand-only hairstyle, the same shape authorHair() gives a lock recipe.
async function apply(s,id,bin,look){
  return s.page.evaluate(async([id,b64,look])=>{
    const {settings,validateGroom,guides:G,stride}=await import('/src/hair-studio/curves.js')
    const {fitDefaults,validateGroomAsset,encodeAsset}=await import('/src/hair-studio/import.js')
    const {rootHold}=await import('/src/hair-studio/flow.js')
    const {setHairStyle}=await import('/src/hair-studio/library.js')
    const {saveAsset}=await import('/src/app/storage.js')
    const bytes=Uint8Array.from(atob(b64),c=>c.charCodeAt(0)),buf=bytes.buffer
    const n=new DataView(buf).getUint32(0,true),pad=n+(4-n%4)%4
    const head=JSON.parse(new TextDecoder().decode(bytes.subarray(4,4+pad)).trim())
    let at=4+pad
    const take=(T,count)=>{const a=new T(buf.slice(at,at+count*T.BYTES_PER_ELEMENT));at+=count*T.BYTES_PER_ELEMENT;return a}
    const src=take(Float32Array,G*stride),fibers=take(Float32Array,head.fibers*stride)
    const guideLockId=take(Int32Array,G),links=take(Uint16Array,head.fibers)
    const renderLockId=Int32Array.from(links,i=>guideLockId[i])
    const data={strandOnly:true,src,fibers,links,guideLockId,renderLockId,follicleIds:Uint32Array.from(links,(_,i)=>i)}
    const lockGroups=head.names.map((name,k)=>({name,guides:[...guideLockId.keys()].filter(i=>guideLockId[i]===k)}))
    const title=look.title.slice(0,60).trim()
    const groom={...settings('custom'),title,fit:{...fitDefaults,follow:false},strandOnly:true,pending:false,
      density:head.fibers,clump:0,frizz:0,hold:rootHold(fibers),renderMode:'strands',strandDetail:true,
      lockGroups,rootLength:0,rootColor:look.color,accent:look.color,width:look.width??60,gloss:look.gloss??30,edits:[]}
    validateGroom(groom,true);validateGroomAsset(groom,data)
    const item=await saveAsset(encodeAsset(data),title)
    const next=forma.snapshot()
    setHairStyle(next,{groom,color:look.color,item,name:title})
    if(!await forma.task('Fitting hair…',()=>forma.replace(next,{fit:false,keep:true,id:forma.saveId})))throw Error('hair not applied')
    return lockGroups.map(g=>g.name+':'+g.guides.length)
  },[id,fs.readFileSync(bin).toString('base64'),look])
}

// GroomLab guide passes: [{op,amount,radius,pitch,size,groups:[...]}]
async function groomlab(s,passes){
  for(const p of passes){
    const changed=await s.page.evaluate(async p=>{
      const {groomlabStroke}=await import('/src/hair-studio/groomlab.js')
      const {commitShape}=await import('/src/hair-studio/shape-stroke.js')
      const studio=forma.stage.figure.studio,groom=structuredClone(forma.s.look.groom)
      const filter=p.groups&&new Set(groom.lockGroups.filter(g=>p.groups.some(n=>g.name.startsWith(n))).flatMap(g=>g.guides))
      const {stroke,changed}=await groomlabStroke(studio.styled,p,{guideFilter:filter})
      commitShape(groom,stroke)
      forma.edit(st=>{st.look.groom=groom},'commit',{panel:true})
      return changed
    },p)
    log('GroomLab',p.op,'amount',p.amount,'guides',changed)
    await s.settle(1200)
  }
}

async function dump(s,file){
  const b64=await s.page.evaluate(async()=>{
    const studio=forma.stage.figure.studio,view=studio.view
    studio.root.updateWorldMatrix(true,true)
    const skull=studio.root.parent
    skull.updateMatrix()
    const parts=[Float32Array.from(skull.matrix.elements),Float32Array.from(studio.styled.out),
      Float32Array.from(view.fibers.out),Uint32Array.from(view.fibers.ids)]
    // three points of the neutral head the editor hangs hair from, to check the frame on the exported mesh
    const P=forma.model.positions,k=[9958,15954,2949,2970].flatMap(i=>[P[3*i],P[3*i+1],P[3*i+2]])
    parts.push(Float32Array.from(k))
    const head=new Uint32Array(parts.map(a=>a.length))
    const out=new Uint8Array(4*head.length+4*head.reduce((a,b)=>a+b))
    out.set(new Uint8Array(head.buffer));let at=4*head.length
    for(const a of parts){out.set(new Uint8Array(a.buffer),at);at+=a.byteLength}
    let str='';for(let i=0;i<out.length;i+=32768)str+=String.fromCharCode(...out.subarray(i,i+32768))
    return btoa(str)
  })
  fs.writeFileSync(file,Buffer.from(b64,'base64'))
  log('strands',path.basename(file),fs.statSync(file).size)
}

// The editor's own map of the mean scalp (radius by direction), so the recipes are combed over a real skull shape.
async function scalp(){
  const s=await session()
  try{
    await s.page.goto(base+'/?qa=1&preset=asian');await s.ready()
    const rows=await s.page.evaluate(()=>{
      const r=forma.stage.figure.studio.scalpRadius,out=[]
      for(let j=0;j<=90;j++)for(let i=0;i<180;i++)out.push(+r(-Math.PI+i*Math.PI/90,-1.15+j*(Math.PI/2+1.15)/90).toFixed(3))
      return out
    })
    fs.writeFileSync(path.join(OUT,'scalp_radius.json'),JSON.stringify({az:180,el:91,el0:-1.15,mm:rows}))
    log('scalp map',rows.length)
  }finally{await s.browser.close()}
}

async function main(dir,ids){
  const s=await session()
  try{
    for(const id of ids){
      const c=spec[id],h=JSON.parse(fs.readFileSync(path.join(__dirname,'hair',id+'.json'))),t0=Date.now()
      await person(s,id)
      let o=await s.cmd('beyond_engine_list_outfit')
      for(const g of c.editor_garments){
        o=await s.cmd('beyond_engine_wear_garment',{version:o.version,preset:g.preset})
        o=await s.cmd('beyond_engine_list_outfit')
      }
      const groups=await apply(s,id,path.join(dir,id+'.bin'),{title:'Cast '+id+' · '+h.style.split(':')[0].split(',')[0],color:h.color,...h.editor})
      log(id,'hair applied',groups.join(' '))
      await s.settle(1500)
      if(h.groomlab)await groomlab(s,h.groomlab)
      for(const preset of new Set(Object.values(c.poses))){
        await s.page.evaluate(p=>forma.edit(st=>{st.pose=p},'commit'),preset)
        await s.settle(2500)
        await dump(s,path.join(OUT,`${id}-${preset}.strands.bin`))
        // the teen is only ever looked at from behind, in every working capture too
        for(const v of id==='teen'?['back']:['front','left','back'])await capture(s,path.join(SHOTS,`${id}-${preset}-${v}.png`),v)
      }
      log(id,'done in',(Date.now()-t0)/1000,'s')
    }
  }finally{await s.browser.close()}
}

const [dir,...ids]=process.argv.slice(2)
;(dir==='scalp'?scalp():main(dir,ids.length?ids:Object.keys(spec))).catch(e=>{console.error(e);process.exit(1)})
