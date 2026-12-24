const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();for(const w of [1200,390]){const p=await b.newPage({viewport:{width:w,height:900}});
await p.goto('file://'+process.argv[2]);await p.waitForTimeout(500);
const el=await p.$('#cut');await el.scrollIntoViewIfNeeded();const box=await el.boundingBox();
await p.screenshot({path:`cut_${w}.png`,clip:{x:0,y:box.y-10,width:w,height:Math.min(1400,1400)},fullPage:true});await p.close();}
await b.close();})();
