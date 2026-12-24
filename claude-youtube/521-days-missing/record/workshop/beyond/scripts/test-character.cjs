// Build one test character in the running dev editor and export both GLBs.
// Usage: node test-character.cjs [baseUrl]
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
  page.on('console',m=>{if(m.type()==='error')log('CONSOLE',m.text().slice(0,300))})
  const ready=()=>page.waitForFunction(()=>window.forma&&!forma.loading&&!forma.pending&&document.documentElement.dataset.ready==='true',null,{polling:1000})
  const cmd=(name,args={})=>page.evaluate(async([name,args])=>{
    const {runEditorCommand}=await import('/src/automation/editor.js')
    return await runEditorCommand(forma,'control',name,args,{capture:true})
  },[name,args])
  let t=Date.now()
  await page.goto(base+'/?qa=1&preset=asian')
  await ready()
  log('editor ready',(Date.now()-t)/1000,'s')
  await page.evaluate(()=>forma.edit(s=>{s.name='Test Hoodie'}))

  // Outfit through the same dispatcher MCP uses.
  let o=await cmd('beyond_engine_list_outfit')
  fs.writeFileSync(out+'/outfit-presets.json',JSON.stringify(o.presets,null,1))
  log('presets',o.presets.length,'version',o.version)
  for(const preset of ['hoodie','cargo','highTops']){
    o=await cmd('beyond_engine_wear_garment',{version:o.version,preset})
    log('wore',preset,'->',o.added)
  }
  o=await cmd('beyond_engine_list_outfit')
  fs.writeFileSync(out+'/outfit.json',JSON.stringify(o,null,1))
  // Standing pose before the posed export.
  await page.evaluate(()=>forma.edit(s=>{s.pose='relaxed'},'commit'))
  t=Date.now()
  await ready()
  // wait for clothing fits (cards show Fitting…)
  await page.waitForFunction(()=>!document.body.innerText.includes('Fitting…'),null,{polling:2000}).catch(()=>{})
  await page.waitForTimeout(5000)
  log('outfit+pose settled',(Date.now()-t)/1000,'s')
  await page.locator('.canvas-host canvas').screenshot({path:out+'/editor-dressed.png'})
  await page.screenshot({path:out+'/editor-dressed-full.png'})

  async function exportChoice(choice,file){
    const t0=Date.now()
    await page.getByRole('button',{name:'Export',exact:true}).click()
    const pending=page.waitForEvent('download')
    await page.locator('.action-row').filter({has:page.getByText(choice,{exact:true})}).click()
    // Epic export terms (Unreal Engine EULA) appear on first covered export.
    const agree=page.getByRole('button',{name:'I agree and download'})
    const first=await Promise.race([pending.then(()=>'download'),agree.waitFor({state:'visible',timeout:120000}).then(()=>'dialog').catch(()=>'none')])
    if(first==='dialog'){log('dialog:',(await page.locator('dialog[open]').last().innerText()).replace(/\s+/g,' ').slice(0,400));log('accepting UE EULA export notice');await agree.click()}
    const watch=setInterval(async()=>{try{log('waiting…',await page.evaluate(()=>[forma.dom?.busy?.textContent,document.querySelector('dialog[open]')?.innerText?.slice(0,200)]))}catch{}},60000)
    const d=await pending
    clearInterval(watch)
    await d.saveAs(out+'/'+file)
    await ready()
    const secs=(Date.now()-t0)/1000
    log('exported',choice,file,fs.statSync(out+'/'+file).size,'bytes in',secs,'s')
    return secs
  }
  const times={}
  times.rigged=await exportChoice('Rigged model','test-hoodie-rigged.glb')

  // Build the animation rig (joints + 51 expressions) in Pose -> Rigging.
  t=Date.now()
  await page.evaluate(()=>forma.switchTab('Pose',true,'Rigging'))
  await page.waitForTimeout(1500)
  await page.getByRole('button',{name:'Build rig',exact:true}).click()
  await page.waitForFunction(()=>forma.s.rig&&!forma.pending&&!forma.loading,null,{polling:2000})
  await ready()
  times.buildRig=(Date.now()-t)/1000
  log('rig built in',times.buildRig,'s',await page.evaluate(()=>JSON.stringify(forma.s.rig)))
  times.animation=await exportChoice('Animation rig','test-hoodie-animation.glb')
  fs.writeFileSync(out+'/times.json',JSON.stringify(times,null,1))
  await page.screenshot({path:out+'/editor-after.png'})
  await browser.close()
})().catch(async e=>{console.error(e);process.exit(1)})
