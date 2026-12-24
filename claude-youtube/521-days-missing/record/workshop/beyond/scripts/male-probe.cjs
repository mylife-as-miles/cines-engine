// Probe: can scripted controls turn Petite into an adult man? Captures one PNG, exports nothing.
const {chromium}=require('playwright')
const fs=require('fs')
const out='$WORK/beyond/out'
;(async()=>{
  const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
  const page=await browser.newPage({viewport:{width:1440,height:900}})
  page.setDefaultTimeout(600000)
  await page.goto('http://127.0.0.1:5848/?qa=1&preset=asian')
  await page.waitForFunction(()=>window.forma&&!forma.loading&&document.documentElement.dataset.ready==='true',null,{polling:1000})
  const r=await page.evaluate(async()=>{
    const {runEditorCommand}=await import('/src/automation/editor.js')
    const run=(n,a={})=>runEditorCommand(forma,'control',n,a,{capture:true})
    const {allPresets}=await import('/src/head/catalog.js')
    const face=Object.entries(allPresets.orion.values).map(([k,v])=>({id:'face.'+k,value:v}))
    const set=await run('beyond_engine_set_controls',{changes:[
      {id:'body.28',value:-1.8},{id:'body.0',value:183},{id:'body.29',value:0.4},{id:'body.27',value:0.3},...face]})
    await new Promise(r=>setTimeout(r,500))
    while(forma.loading||forma.pending)await new Promise(r=>setTimeout(r,500))
    let o=await run('beyond_engine_list_outfit')
    for(const preset of ['checkShirt','cargo','boots']){o=await run('beyond_engine_wear_garment',{version:o.version,preset})}
    while(forma.loading||forma.pending)await new Promise(r=>setTimeout(r,500))
    await new Promise(r=>setTimeout(r,4000))
    const read=await run('beyond_engine_list_controls',{ids:['body.0','body.28','body.21','face.jawWidth']})
    const cap=await run('beyond_engine_capture',{angle:'threeQuarter',focus:'full',width:768,height:768})
    return {applied:set.applied.length,read:read.controls.map(c=>[c.id,c.label,Math.round(c.value*100)/100]),image:cap.image?.data,stature:forma.model?.stature}
  })
  if(r.image)fs.writeFileSync(out+'/male-probe.png',Buffer.from(r.image,'base64'))
  console.log(JSON.stringify({applied:r.applied,read:r.read,stature:r.stature}))
  await browser.close()
})().catch(e=>{console.error(e);process.exit(1)})
