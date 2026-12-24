// Open the dev editor headless, wait for ready, screenshot and dump some state.
const {chromium}=require('playwright')
const out=process.env.OUT||'$WORK/beyond/out'
const url=process.argv[2]||'http://127.0.0.1:5848/?qa=1&preset=asian'
;(async()=>{
  const t0=Date.now()
  const browser=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']})
  const page=await browser.newPage({viewport:{width:1440,height:900},acceptDownloads:true})
  page.setDefaultTimeout(600000)
  page.on('pageerror',e=>console.log('PAGEERROR',e.message))
  page.on('console',m=>{if(['error','warning'].includes(m.type()))console.log('CONSOLE',m.type(),m.text().slice(0,300))})
  page.on('requestfailed',r=>console.log('REQFAIL',r.url().slice(0,160),r.failure()?.errorText))
  await page.goto(url)
  try{
    await page.waitForFunction(()=>window.forma&&!forma.loading&&document.documentElement.dataset.ready==='true',null,{timeout:600000,polling:2000})
  }catch(e){console.log('NOT READY',e.message);await page.screenshot({path:out+'/notready.png'});console.log(await page.evaluate(()=>document.body.innerText.slice(0,2000)))}
  console.log('ready after',(Date.now()-t0)/1000,'s')
  await page.screenshot({path:out+'/open.png'})
  console.log(await page.evaluate(()=>JSON.stringify({keys:Object.keys(forma).slice(0,80),tab:forma.tab,preset:forma.s?.preset,look:Object.keys(forma.s?.look||{}),wardrobe:forma.s?.wardrobe?.items?.map(i=>[i.id,i.type,i.name,i.visible]),pose:forma.s?.pose,stature:forma.model?.stature})))
  await browser.close()
})().catch(e=>{console.error(e);process.exit(1)})
