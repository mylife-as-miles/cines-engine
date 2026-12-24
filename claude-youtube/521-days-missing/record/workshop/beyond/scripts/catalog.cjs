// Dump the live control catalog, outfit presets, hairstyles and pose/motion options.
const {chromium}=require('playwright')
const fs=require('fs')
const out='$WORK/beyond/out'
;(async()=>{
  const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
  const page=await browser.newPage({viewport:{width:1440,height:900}})
  page.setDefaultTimeout(600000)
  await page.goto('http://127.0.0.1:5848/?qa=1&preset=asian')
  await page.waitForFunction(()=>window.forma&&!forma.loading&&document.documentElement.dataset.ready==='true',null,{polling:1000})
  const result=await page.evaluate(async()=>{
    const {runEditorCommand}=await import('/src/automation/editor.js')
    const run=(n,a={},o={capture:true})=>runEditorCommand(forma,'control',n,a,o)
    const controls=[]
    for(let offset=0;;offset+=128){
      const r=await run('beyond_engine_list_controls',{offset,limit:128})
      controls.push(...r.controls)
      if(offset+128>=r.total)break
    }
    let hair
    try{hair=await run('beyond_engine_list_hairstyles',{}, {capture:true,files:{}})}catch(e){hair={error:e.message}}
    const {poses}=await import('/src/epic/index.js')
    let routines
    try{routines=Object.keys((await import('/src/motion/routines.js')).routines??{})}catch(e){routines=e.message}
    const inspect=await run('beyond_engine_inspect')
    return {controls,hair,poses,routines,inspect}
  })
  fs.writeFileSync(out+'/controls.json',JSON.stringify(result.controls,null,0))
  const groups={}
  for(const c of result.controls){const g=c.id.split('.')[0];(groups[g]??=[]).push(c.id)}
  console.log('controls total',result.controls.length)
  for(const [g,ids] of Object.entries(groups))console.log(g,ids.length,ids.slice(0,8).join(' '))
  console.log('hair',JSON.stringify(result.hair).slice(0,1500))
  console.log('poses',JSON.stringify(result.poses))
  console.log('routines',JSON.stringify(result.routines).slice(0,600))
  console.log('inspect',JSON.stringify(result.inspect).slice(0,400))
  await browser.close()
})().catch(e=>{console.error(e);process.exit(1)})
