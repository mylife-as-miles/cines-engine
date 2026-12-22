// Build the cast of "521 Days Missing" in Beyond Engine (the author's character editor) and export each
// character as a Rigged model GLB, in the editor pose closest to each of its poses.
//
//   node build_editor.cjs build [ids...]          build and export (all characters by default)
//   node build_editor.cjs hairtest agent_a        try Bob and Silk groomed to length 35 on a man, captures only
//
// Needs the editor running in developer backend mode on http://127.0.0.1:5848 (npm run dev:backend, with
// BEYOND_ENGINE_HOME set) and the global playwright. Writes Epic-derived files ONLY outside this repository:
// GLBs to $CAST_OUT (default /home/user/BeyondEngine/Projects/521-cast/editor), captures to $CAST_SHOTS.
// The first covered export shows the editor's "Character package terms" (Unreal Engine EULA) dialog; the author
// accepted those terms on 20 December 2026, so the script accepts it. Nothing here calls paid or online services.
const {chromium}=require('playwright')
const fs=require('fs')
const path=require('path')
const spec=require('./cast_spec.json').characters
const base=process.env.BEYOND_URL||'http://127.0.0.1:5848'
const OUT=process.env.CAST_OUT||'/home/user/BeyondEngine/Projects/521-cast/editor'
const SHOTS=process.env.CAST_SHOTS||OUT
const log=(...a)=>console.log(new Date().toISOString().slice(11,19),...a)
fs.mkdirSync(OUT,{recursive:true});fs.mkdirSync(SHOTS,{recursive:true})

async function session(){
  const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
  const page=await browser.newPage({viewport:{width:1440,height:900},acceptDownloads:true})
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

// Body, face, skin, age and hair: everything but clothes and pose.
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
  const r=await s.cmd('beyond_engine_set_controls',{changes})
  log(id,'controls applied',r.applied?.length,'of',changes.length)
  await s.settle()
  if(c.age){
    await s.page.evaluate(async y=>{
      const {applyAge,profiles}=await import('/src/aging/model.js')
      forma.edit(st=>applyAge(st,y,profiles.Balanced),'commit',{range:true})
    },c.age)
    await s.settle(1500)
    log(id,'aged to',c.age)
  }
  // build corrections after aging (the aging profile adds weight at the waist)
  if(c.post_age_controls){
    const r=await s.cmd('beyond_engine_set_controls',{changes:Object.entries(c.post_age_controls).map(([id,value])=>({id,value}))})
    log(id,'post-age controls applied',r.applied?.length)
    await s.settle()
  }
}

async function hair(s,id,style,groom){
  const c=spec[id]
  let h=await s.cmd('beyond_engine_list_hairstyles',{},true)
  h=await s.cmd('beyond_engine_apply_hairstyle',{id:style,expected:h.current.revision},true)
  await s.settle()
  if(groom&&Object.keys(groom).length){
    h=await s.cmd('beyond_engine_list_hairstyles',{},true)
    h=await s.cmd('beyond_engine_groom_hair',{expected:h.current.revision,zone:'all',changes:groom},true)
    await s.settle()
  }
  await s.cmd('beyond_engine_set_hair_color',{color:c.hair.color})
  await s.page.evaluate(()=>forma.edit(st=>{st.look.showHair=true},'commit'))
  await s.settle()
  h=await s.cmd('beyond_engine_list_hairstyles',{},true)
  if(h.current.researchOnly)throw Error('research-only hair: refusing')
  log(id,'hair',h.current.cut,'length',h.current.settings?.length,'color',h.current.color,'visible',h.current.visible)
  return h.current
}

async function capture(s,file,angle,focus='full',size=640){
  const cap=await s.cmd('beyond_engine_capture',{angle,focus,width:size,height:size})
  if(cap.image?.data)fs.writeFileSync(file,Buffer.from(cap.image.data,'base64'))
}

async function exportRigged(s,file){
  const t0=Date.now()
  await s.page.getByRole('button',{name:'Export',exact:true}).click()
  const pending=s.page.waitForEvent('download')
  await s.page.locator('.action-row').filter({has:s.page.getByText('Rigged model',{exact:true})}).click()
  const agree=s.page.getByRole('button',{name:'I agree and download'})
  for(let i=0;i<3;i++){
    const first=await Promise.race([pending.then(()=>'download'),agree.waitFor({state:'visible',timeout:120000}).then(()=>'dialog').catch(()=>'none')])
    if(first!=='dialog')break
    const text=(await s.page.locator('dialog[open]').last().innerText()).replace(/\s+/g,' ')
    if(!/Character package terms/.test(text))throw Error('unexpected export dialog: '+text.slice(0,200))
    log('accepting the Unreal Engine EULA export notice (accepted by the author on 20 Dec 2026)')
    await agree.click();await s.page.waitForTimeout(500)
  }
  const d=await pending
  await d.saveAs(file)
  await s.ready()
  log('exported',path.basename(file),fs.statSync(file).size,'bytes in',(Date.now()-t0)/1000,'s')
}

async function build(ids){
  const s=await session()
  const report={}
  for(const id of ids){
    const c=spec[id],t0=Date.now()
    await person(s,id)
    let o=await s.cmd('beyond_engine_list_outfit')
    for(const g of c.editor_garments){
      o=await s.cmd('beyond_engine_wear_garment',{version:o.version,preset:g.preset})
      const added=o.added
      if(g.color)await s.cmd('beyond_engine_set_garment_color',{garment:added,color:g.color})
      o=await s.cmd('beyond_engine_list_outfit')
    }
    let current=null
    if(c.hair.style.startsWith('preset:'))current=await hair(s,id,c.hair.style,c.hair.groom)
    const outfit=(await s.cmd('beyond_engine_list_outfit'))
    const info={hair:current,outfit:outfit.layers?.map(l=>({name:l.name,visible:l.visible}))??outfit,exports:{}}
    for(const [pose,preset] of Object.entries(c.poses)){
      if(Object.values(info.exports).some(e=>e.preset===preset)){
        info.exports[pose]={...Object.values(info.exports).find(e=>e.preset===preset)};continue
      }
      await s.page.evaluate(p=>forma.edit(st=>{st.pose=p},'commit'),preset)
      await s.settle(1500)
      await s.page.waitForFunction(()=>!document.body.innerText.includes('Fitting…'),null,{polling:2000}).catch(()=>{})
      await s.page.waitForTimeout(3000)
      // the teen: from behind only (never her face, not even in a working capture)
      const views=id==='teen'?['back']:['front','back','left']
      for(const v of views)await capture(s,path.join(SHOTS,`${id}-${preset}-${v}.png`),v)
      const file=path.join(OUT,`${id}-${preset}.glb`)
      await exportRigged(s,file)
      info.exports[pose]={preset,file}
    }
    info.stature=await s.page.evaluate(()=>forma.model?.stature)
    info.seconds=(Date.now()-t0)/1000
    report[id]=info
    log(id,'done in',info.seconds,'s, stature',info.stature)
    fs.writeFileSync(path.join(OUT,'build-report.json'),JSON.stringify(report,null,1))
  }
  await s.browser.close()
}

async function hairtest(id){
  const s=await session()
  await person(s,id)
  await s.page.evaluate(()=>forma.edit(st=>{st.pose='relaxed'},'commit'))
  await s.settle(1500)
  await capture(s,path.join(SHOTS,`hairtest-${id}-bald-front.png`),'front','head',512)
  for(const style of ['preset:bob','preset:silk']){
    const cur=await hair(s,id,style,{length:35})
    for(const v of ['front','left','back'])await capture(s,path.join(SHOTS,`hairtest-${id}-${style.slice(7)}35-${v}.png`),v,'head',512)
    log(style,JSON.stringify(cur.settings))
  }
  await s.browser.close()
}

if(require.main!==module)module.exports={session,person,hair,capture,exportRigged,spec,log}   // clothes_editor.cjs
else{
const [mode,...rest]=process.argv.slice(2)
;(mode==='hairtest'?hairtest(rest[0]||'agent_a'):build(rest.length?rest:Object.keys(spec)))
  .catch(e=>{console.error(e);process.exit(1)})
}
