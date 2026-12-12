const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:900}});
await p.goto('file://'+process.argv[2]);await p.waitForTimeout(300);
for(const id of process.argv.slice(4)){const el=await p.$(id);await el.screenshot({path:process.argv[3]+id.replace(/[^a-z]/g,'')+'.png'});}
await b.close();})();
