// Teen test character with hair: Petite at 163 cm, Silk cut in dark brown, dark brows,
// hoodie + cargo + high-tops, Relaxed pose. Exports a Rigged model GLB.
// Usage: node hair-test.cjs [baseUrl]
const {chromium}=require('playwright')
const fs=require('fs')
const out='$WORK/beyond/out'
const base=process.argv[2]||'http://127.0.0.1:5848'
const log=(...a)=>console.log(new Date().toISOString().slice(11,19),...a)
;(async()=>{
  const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
  const page=await browser.newPage({viewport:{width:1440,height:900},acceptDownloads:true})
  page.setDefaultTimeout(1200000)
  page.on('pageerror',e=>log('PAGEERROR',e.message))
  page.on('console',m=>{if(m.type()==='error'&&!/503|cloth/i.test(m.text()))log('CONSOLE',m.text().slice(0,300))})
  const ready=()=>page.waitForFunction(()=>window.forma&&!forma.loading&&!forma.pending&&document.documentElement.dataset.ready==='true',null,{polling:1000})
  const cmd=(name,args={},files=false)=>page.evaluate(async([name,args,files])=>{
    const {runEditorCommand}=await import('/src/automation/editor.js')
    return await runEditorCommand(forma,'control',name,args,files?{capture:true,files:{}}:{capture:true})
  },[name,args,files])
  const settle=async()=>{await page.waitForTimeout(800);await ready()}
  const times={}
  let t=Date.now()
  await page.goto(base+'/?qa=1&preset=asian')
  await ready()
  times.editorReady=(Date.now()-t)/1000
  log('editor ready',times.editorReady,'s')
  await page.evaluate(()=>forma.edit(s=>{s.name='Test Teen'}))

  // Body: teen height. Brows: dark brown.
  const set=await cmd('beyond_engine_set_controls',{changes:[{id:'body.0',value:163},
    {id:'appearance.browColor.r',value:38},{id:'appearance.browColor.g',value:26},{id:'appearance.browColor.b',value:22}]})
  log('set_controls applied',set.applied?.length)
  await settle()

  // Outfit.
  let o=await cmd('beyond_engine_list_outfit')
  for(const preset of ['hoodie','cargo','highTops']){
    o=await cmd('beyond_engine_wear_garment',{version:o.version,preset})
    log('wore',preset,'->',JSON.stringify(o.added))
  }
  await settle()

  // Hair: list, apply Silk (straight, shoulder length), dark brown, make sure it is shown.
  t=Date.now()
  let h=await cmd('beyond_engine_list_hairstyles',{},true)
  fs.writeFileSync(out+'/hairstyles.json',JSON.stringify(h,null,1))
  log('hairstyles',h.styles.map(s=>s.id+'='+s.name).join(', '))
  h=await cmd('beyond_engine_apply_hairstyle',{id:'preset:silk',expected:h.current.revision},true)
  log('applied hair',JSON.stringify({cut:h.cut,visible:h.visible,color:h.color,researchOnly:h.researchOnly}))
  await settle()
  const c=await cmd('beyond_engine_set_hair_color',{color:'#2a1b14'})
  log('hair color',c.hairColor)
  await page.evaluate(()=>forma.edit(s=>{s.look.showHair=true},'commit'))
  await page.evaluate(()=>forma.edit(s=>{s.pose='relaxed'},'commit'))
  await settle()
  await page.waitForFunction(()=>!document.body.innerText.includes('Fitting…'),null,{polling:2000}).catch(()=>{})
  await page.waitForTimeout(5000)
  times.hairAndPose=(Date.now()-t)/1000
  h=await cmd('beyond_engine_list_hairstyles',{},true)
  log('hair now',JSON.stringify(h.current))
  const info=await page.evaluate(()=>({showHair:forma.s.look.showHair,hair:forma.s.look.hair,hairColor:forma.s.look.hairColor,
    studioVisible:!!forma.stage?.figure?.studio?.root?.visible,stature:forma.model?.stature,
    toggle:document.querySelector('.show-hair input')?.checked}))
  log('state',JSON.stringify(info))
  fs.writeFileSync(out+'/hair-state.json',JSON.stringify({info,current:h.current},null,1))

  // Editor screenshots: canvas, plus the automation capture from front three-quarter and back.
  await page.locator('.canvas-host canvas').screenshot({path:out+'/teen-editor.png'})
  for(const angle of ['threeQuarter','back']){
    const cap=await cmd('beyond_engine_capture',{angle,focus:'full',width:768,height:768})
    if(cap.image?.data)fs.writeFileSync(out+'/teen-capture-'+angle+'.png',Buffer.from(cap.image.data,'base64'))
    else log('capture',angle,'no image',JSON.stringify(cap).slice(0,200))
  }

  async function exportChoice(choice,file){
    const t0=Date.now()
    await page.getByRole('button',{name:'Export',exact:true}).click()
    const pending=page.waitForEvent('download')
    await page.locator('.action-row').filter({has:page.getByText(choice,{exact:true})}).click()
    const agree=page.getByRole('button',{name:'I agree and download'})
    for(let i=0;i<3;i++){
      const first=await Promise.race([pending.then(()=>'download'),agree.waitFor({state:'visible',timeout:120000}).then(()=>'dialog').catch(()=>'none')])
      if(first!=='dialog')break
      log('dialog:',(await page.locator('dialog[open]').last().innerText()).replace(/\s+/g,' ').slice(0,300))
      log('accepting export notice');await agree.click();await page.waitForTimeout(500)
    }
    const d=await pending
    await d.saveAs(out+'/'+file)
    await ready()
    const secs=(Date.now()-t0)/1000
    log('exported',choice,file,fs.statSync(out+'/'+file).size,'bytes in',secs,'s')
    return secs
  }
  times.rigged=await exportChoice('Rigged model','test-teen-hair-rigged.glb')
  fs.writeFileSync(out+'/hair-times.json',JSON.stringify(times,null,1))
  fs.writeFileSync(out+'/hair-ready','ok\n')
  await browser.close()
})().catch(async e=>{console.error(e);process.exit(1)})
