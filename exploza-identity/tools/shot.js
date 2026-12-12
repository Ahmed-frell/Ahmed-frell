const {chromium}=require('playwright');
(async()=>{const [,,src,out,w,h,dsf]=process.argv;const b=await chromium.launch();
const p=await b.newPage({viewport:{width:+w||1200,height:+h||800},deviceScaleFactor:+dsf||1});
await p.goto('file://'+src);await p.screenshot({path:out,fullPage:true});await b.close();})();
