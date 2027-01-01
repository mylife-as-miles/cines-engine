// Drives the author's character editor (Beyond Engine a334a64) for "The Murder That Was Never Fiction".
//
// What it takes from the new version: a person is a RECORD in the form of the editor's own preset adults
// (src/content/characters/cast.js): a seed for the character generator, age, height, build, skin, a hairstyle of the
// original library, brows, lashes and an outfit. See cast_spec.json. The page is opened on a dressed preset and the
// record replaces that person in one step, already dressed.
//
// Hard rule: nobody is ever captured, exported to a picture or saved without clothes. capture() refuses unless the
// outfit covers body, legs and feet and the hair is on.
//
// Files made from MetaHuman data go only to $CAST_OUT (outside the repository).
const {chromium}=require('playwright')
const fs=require('fs')
const path=require('path')
const spec=require('./cast_spec.json')
const base=process.env.BEYOND_URL||'http://127.0.0.1:5848'
const OUT=process.env.CAST_OUT||'/home/user/cast/out'
const SHOTS=process.env.CAST_SHOTS||'/home/user/cast/shots'
const log=(...a)=>console.log(new Date().toISOString().slice(11,19),...a)
fs.mkdirSync(OUT,{recursive:true});fs.mkdirSync(SHOTS,{recursive:true})

// Opens on a preset adult who is already dressed.
async function session(opening='noa',size={width:1100,height:760}){
  const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
  const page=await browser.newPage({viewport:size,acceptDownloads:true})
  page.setDefaultTimeout(1500000)
  page.on('pageerror',e=>log('PAGEERROR',e.message))
  page.on('console',m=>{if(m.type()==='error')log('CONSOLE',m.text().slice(0,300))})
  await page.addInitScript(id=>{
    if(!history.state?.workspace)history.replaceState({workspace:{draft:true,fresh:false,character:id}},'')
  },opening)
  const ready=()=>page.waitForFunction(()=>window.forma&&!forma.loading&&!forma.pending&&document.documentElement.dataset.ready==='true',null,{polling:1000})
  const cmd=(name,args={},files=false)=>page.evaluate(async([name,args,files])=>{
    const {runEditorCommand}=await import('/src/automation/editor.js')
    return await runEditorCommand(forma,'control',name,args,files?{capture:true,files:{}}:{capture:true})
  },['beyond_engine_'+name,args,files])
  const settle=async(ms=800)=>{
    await page.waitForTimeout(ms);await ready()
    await page.waitForFunction(()=>!/Fitting…|Opening character…/.test(document.body.innerText),null,{polling:1000}).catch(()=>{})
  }
  const t0=Date.now()
  await page.goto(base+'/?qa=1')
  await ready();await settle(1500)
  log('editor ready with',opening,'in',Math.round((Date.now()-t0)/1000),'s')
  return {browser,page,ready,cmd,settle}
}

// Puts a record in place of the open person: body, face, skin, age, brows, lashes, hair and outfit together.
async function person(s,id,{outfit}={}){
  const record={id,...spec.characters[id].record}
  if(outfit)record.outfit=outfit
  const t0=Date.now()
  await s.page.evaluate(async record=>{
    const [{resolveRecord},{unpackRecipe},{dress},{applyRecipe},{loadOriginal},{setHairStyle},{normalizeProject},{stateFor,engineFor},{editorRanges}]=await Promise.all([
      import('/src/content/characters/resolve.js'),import('/src/content/characters/recipe.js'),import('/src/content/characters/dress.js'),
      import('/src/procedural/recipe.js'),import('/src/hair-studio/original-library.js'),import('/src/hair-studio/library.js'),
      import('/src/app/storage.js'),import('/src/app/runtime.js'),import('/src/app/procedural.js')])
    const {library}=await engineFor('epic')
    const packed=resolveRecord(record),limits=await editorRanges(),style=record.hair?await loadOriginal(record.hair):null
    let state=applyRecipe(stateFor('neutral','epic',library,forma.s),unpackRecipe(packed,limits))
    delete state.procedural
    state=normalizeProject(dress(state,record,{style,setHair:setHairStyle}),library)
    state.pose='a'
    await forma.replace(state,{id:forma.saveId,fit:true,keep:true,resetFace:true})
  },record)
  await s.settle(2500)
  await fit(s,id)
  const o=await s.cmd('list_outfit')
  log(id,'in',Math.round((Date.now()-t0)/1000),'s, wearing',o.layers.map(l=>l.preset||l.name).join(', '))
  return o
}

// Fit of a library garment, from the spec: "fit":{"hoodie":{"ease":-3,"length":112}}.
async function fit(s,id){
  for(const [preset,values] of Object.entries(spec.characters[id].fit||{})){
    let o=await s.cmd('list_outfit')
    const layer=o.layers.find(l=>l.preset===preset||l.type===preset)
    if(!layer)throw Error(preset+' is not worn by '+id)
    await s.cmd('adjust_garment',{version:o.version,id:layer.id,region:'whole',changes:Object.entries(values).map(([key,value])=>({group:'fit',key,value}))})
    await s.settle(1500)
    log('fitted',preset,JSON.stringify(values))
  }
}

// What is worn and visible, and whether that is enough to take a picture.
async function dressed(s){
  return s.page.evaluate(()=>{
    const items=(forma.s.wardrobe?.items||[]).filter(i=>i.visible!==false&&!i.hidden)
    const types=items.map(i=>i.type||i.preset||i.id)
    const has=list=>types.some(t=>list.includes(t))
    const top=has(['oxfordCoat','oxfordKnit','knitCrew','hoodie','longTee','tourTee','checkShirt','motoJacket','paddockJacket','fxJacket','berryKnit','sweater','sewnPattern','pattern'])
    const legs=has(['oxfordTrousers','cargo','paddockFlares','tights','sewnPattern','pattern'])
    const feet=has(['oxfordCourt','berryCourt','boots','strider','buckles','highTops','socks','sewnPattern','pattern'])
    const hair=forma.s.look?.hair!=='none'&&forma.s.look?.showHair!==false
    return {types,top,legs,feet,hair}
  })
}
// turn: degrees round from straight behind, for a three-quarter back view.
async function capture(s,file,{angle='back',turn=0,focus='full',width=900,height=900,bald=false}={}){
  const d=await dressed(s)
  if(!d.top||!d.legs||!d.feet||(!d.hair&&!bald))throw Error('refusing a picture of someone who is not fully dressed: '+JSON.stringify(d))
  const id=(await s.page.evaluate(()=>forma.s.name)).replace(/^Cast /,'')
  if(spec.characters[id]?.behind&&focus!=='handPair'&&(angle!=='back'||Math.abs(turn)>60))throw Error(id+' is only ever seen from behind')
  if(turn){
    await s.page.evaluate(([turn,focus])=>{forma.focus(focus,false);forma.view.orient('back',false);forma.view.rotate(turn,0);forma.updateView?.()},[turn,focus])
    await s.page.waitForTimeout(500);angle='current'
  }
  const cap=await s.cmd('capture',{angle,focus,width,height})
  if(!cap.image?.data)throw Error('no picture came back: '+JSON.stringify(cap).slice(0,300))
  fs.writeFileSync(file,Buffer.from(cap.image.data,'base64'))
  log('captured',file)
}

// The editor's pose: one of its own, with our joint and finger angles on top (cast_spec.json, poses.<name>).
//   {"base":"contrapposto","angles":{"head":[x,y,z]},"digits":{"left":{...},"right":{...}},"feet":{"left":[side,ahead,pitch,out,knee],"right":[...]}}
// angles are added to the base pose, in degrees about each bone's own axes: x runs down the limb, y lowers the arm, z bends.
async function pose(s,id,name){
  const p=name==='a'?{base:'a'}:spec.characters[id].poses?.[name]
  if(!p)throw Error('no pose '+name+' for '+id)
  await s.page.evaluate(f=>{globalThis.castFeet=f},p.feet||null)
  await s.page.evaluate(p=>forma.edit(st=>{
    st.pose=p.base
    st.angles=p.angles?structuredClone(p.angles):{}
    for(const side of ['left','right'])if(p.digits)Object.assign(st.digits[side]??={},p.digits[side]??p.digits.both)
  },'commit'),p)
  await s.settle(4000)
}

// Export > Blender package: body, garments with their maps, and every hair strand, in the pose on screen.
async function exportPackage(s,dir){
  const t0=Date.now(),zip=dir+'.zip'
  await s.page.getByRole('button',{name:'Export',exact:true}).click()
  const pending=s.page.waitForEvent('download')
  await s.page.locator('.action-row').filter({has:s.page.getByText('Blender package',{exact:true})}).click()
  const agree=s.page.getByRole('button',{name:'I agree and download'})
  for(let i=0;i<3;i++){
    const first=await Promise.race([pending.then(()=>'download'),agree.waitFor({state:'visible',timeout:600000}).then(()=>'dialog').catch(()=>'none')])
    if(first!=='dialog')break
    const text=(await s.page.locator('dialog[open]').last().innerText()).replace(/\s+/g,' ')
    if(!/Character package terms/.test(text)||/SAFE-Hair|research/i.test(text))throw Error('unexpected export dialog: '+text.slice(0,400))
    log('the Unreal Engine notice for character files (accepted by the author on 20 Dec 2026)')
    await agree.click();await s.page.waitForTimeout(500)
  }
  const d=await pending
  fs.mkdirSync(path.dirname(zip),{recursive:true})
  await d.saveAs(zip)
  fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true})
  require('child_process').execFileSync('unzip',['-q','-o',zip,'-d',dir]);fs.rmSync(zip)
  await s.ready()
  log('package',dir,'in',Math.round((Date.now()-t0)/1000),'s:',fs.readdirSync(dir).join(' '))
}
module.exports={session,person,pose,exportPackage,dressed,capture,spec,log,OUT,SHOTS,base}

// node editor.cjs look lena back,left        a preset adult of the editor, dressed
// node editor.cjs person maria back,left     someone from cast_spec.json
// A view is angle[:focus] or back+35[:focus]; POSE=contrapposto picks an editor pose.
// node editor.cjs package maria:a,stand      body, clothes and hair of someone in each pose, into $CAST_OUT/pkg/<id>-<pose>
async function main(){
  const [mode,ids,views='back']=process.argv.slice(2)
  const s=await session(mode==='look'?ids:'noa')
  try{
    if(mode==='package')for(const arg of process.argv.slice(3)){
      const [id,poses]=arg.split(':')
      await person(s,id)
      const d=await dressed(s)
      if(!d.top||!d.legs||!d.feet||!d.hair)throw Error(id+' is not fully dressed: '+JSON.stringify(d))
      for(const p of poses.split(',')){
        await pose(s,id,p)
        await exportPackage(s,path.join(OUT,'pkg',`${id}-${p}`))
        if(p!=='a')for(const v of (process.env.VIEWS||'back').split(',')){
          const [view,focus='full']=v.split(':'),[angle,turn=0]=view.split('+')
          await capture(s,path.join(SHOTS,`${id}-${p}-${view}-${focus}.png`),{angle,turn:Number(turn),focus,width:900,height:focus==='full'?1200:900})
        }
      }
    }
    else
    for(const id of ids.split(',')){
      if(mode==='person')await person(s,id)
      if(process.env.POSE){await s.page.evaluate(p=>forma.edit(st=>{st.pose=p},'commit'),process.env.POSE);await s.settle(4000)}
      log(JSON.stringify(await dressed(s)))
      for(const v of views.split(',')){
        const [view,focus='full']=v.split(':'),[angle,turn=0]=view.split('+')
        await capture(s,path.join(SHOTS,`${id}-${process.env.POSE||'a'}-${view}-${focus}.png`),{angle,turn:Number(turn),focus,width:900,height:focus==='full'?1200:900})
      }
    }
  }finally{await s.browser.close()}
}
if(require.main===module)main().catch(e=>{console.error(e);process.exit(1)})
