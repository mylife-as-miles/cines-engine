// Puts our own hairstyles into the WORKING COPY of the editor ($BEYOND_ENGINE, never the clone in /home/user/beyond-engine).
// Run it while no capture or export is going on: the developer server reloads the page when a source file changes.
const fs=require('fs'),path=require('path')
const editor=process.env.BEYOND_ENGINE||'/home/user/cast/editor'
if(path.resolve(editor)==='/home/user/beyond-engine')throw Error('that is the clean clone; use the working copy')
const to=path.join(editor,'src/hair-studio/originals')
for(const [file,name,constant] of [['hair/long_black.js','long-black.js','longBlack']]){
  const text=fs.readFileSync(path.join(__dirname,file),'utf8'),target=path.join(to,name)
  if(!fs.existsSync(target)||fs.readFileSync(target,'utf8')!==text)fs.writeFileSync(target,text)
  const index=path.join(to,'index.js')
  let s=fs.readFileSync(index,'utf8')
  if(!s.includes(`'./${name}'`)){
    s=s.replace("import {short} from './short.js'",`import {short} from './short.js'\nimport {${constant}} from './${name}'`).replace('export const styles=[',`export const styles=[${constant},`)
    fs.writeFileSync(index,s)
  }
}
console.log('our hairstyles are in',to)
