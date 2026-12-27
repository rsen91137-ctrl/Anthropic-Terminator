// the official starburst (simple-icons, CC0) as a 1200 px white-on-transparent mask
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [,,svg,out]=process.argv; const s=fs.readFileSync(svg,'utf8').replace('<svg ','<svg width="1200" height="1200" fill="#fff" ');
const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1200,height:1200},deviceScaleFactor:1}); await p.setContent('<body style="margin:0;background:transparent">'+s+'</body>'); await p.screenshot({path:out,omitBackground:true}); await b.close();})();
