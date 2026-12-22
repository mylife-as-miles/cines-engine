// Export each cast member from Beyond Engine in the editor's A pose, wearing the wardrobe pieces the film uses
// (patterns/wardrobe.json), as a rigged GLB. The A pose is where the sewing patterns are assembled (patterns/) and
// where the solver starts before it carries the cloth into the film pose (drape.py).
//
//   node clothes_editor.cjs [ids...]
//
// Same rules as build_editor.cjs: files with Epic geometry go only to $CAST_OUT, outside this repository.
const fs=require('fs')
const path=require('path')
const {session,person,capture,exportRigged,spec,log}=require('./build_editor.cjs')
const wardrobe=require('./patterns/wardrobe.json')
const OUT=process.env.CAST_OUT||'/home/user/BeyondEngine/Projects/521-cast/editor'
const SHOTS=process.env.CAST_SHOTS||OUT

async function main(ids){
  const s=await session(),report={}
  for(const id of ids){
    await person(s,id)
    let o=await s.cmd('beyond_engine_list_outfit')
    for(const g of wardrobe[id].editor){
      o=await s.cmd('beyond_engine_wear_garment',{version:o.version,preset:g.preset})
      if(g.color)await s.cmd('beyond_engine_set_garment_color',{garment:o.added,color:g.color})
      o=await s.cmd('beyond_engine_list_outfit')
    }
    await s.page.evaluate(()=>forma.edit(st=>{st.pose='a'},'commit'))
    await s.settle(2000)
    await s.page.waitForFunction(()=>!document.body.innerText.includes('Fitting…'),null,{polling:2000}).catch(()=>{})
    await s.page.waitForTimeout(3000)
    for(const v of id==='teen'?['back']:['front','back'])await capture(s,path.join(SHOTS,`${id}-a-${v}.png`),v)
    const file=path.join(OUT,`${id}-a.glb`)
    await exportRigged(s,file)
    report[id]={outfit:(await s.cmd('beyond_engine_list_outfit')).layers?.map(l=>[l.type,l.preset,l.visible]),
      stature:await s.page.evaluate(()=>forma.model?.stature)}
    log(id,JSON.stringify(report[id]))
  }
  await s.browser.close()
}
const ids=process.argv.slice(2)
main(ids.length?ids:Object.keys(spec)).catch(e=>{console.error(e);process.exit(1)})
