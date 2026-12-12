// Transparent PNG exports of the vector masters (omitBackground: real alpha, not a checkerboard)
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{const b=await chromium.launch(); const p=await b.newPage({deviceScaleFactor:1});
const root=process.argv[2]; const jobs=[['exploza-wordmark-pine.svg',2400],['exploza-wordmark-black.svg',2400],['exploza-wordmark-white.svg',2400],['exploza-mark-pine.svg',1024],['exploza-mark-white.svg',1024],['exploza-travels-stacked-pine.svg',2400],['exploza-app-icon.svg',1024],['exploza-icon-small.svg',64]];
for(const [f,w] of jobs){const svg=fs.readFileSync(path.join(root,'svg',f),'utf8');
await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace('<svg ','<svg id="l" style="display:block;width:'+w+'px;height:auto" ')}</body></html>`);
const el=await p.$('#l'); await el.screenshot({path:path.join(root,'png',f.replace('.svg','.png')),omitBackground:true});}
await b.close();})();
