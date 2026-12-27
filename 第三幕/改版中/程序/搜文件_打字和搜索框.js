const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{
  const b=await chromium.launch(); const out={}; const W=680,H=420;
  const css=`@font-face{font-family:UI;src:url(/f/noto-sans-sc-chinese-simplified-500-normal.woff2)} :root{font-family:UI!important;font-size:12px} body,label,button,select,.toolbarLabel,#findMsg{font-family:UI!important} input{font-family:UI!important;font-size:13px!important}`;
  await Promise.all(['v1.0','v2.0','v2.1','v2.2','v3.0'].map(async v=>{
    const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:1,colorScheme:'dark',locale:'zh-CN'}); const p=await c.newPage();
    await p.addInitScript(()=>{document.addEventListener('webviewerloaded',()=>{window.PDFViewerApplicationOptions.set('locale','zh-CN');window.PDFViewerApplicationOptions.set('viewOnLoad',1);});});
    await p.goto(`http://127.0.0.1:8123/web/viewer.html?file=/docs/${v}.pdf#zoom=150`); await p.addStyleTag({content:css});
    await p.waitForFunction(()=>window.PDFViewerApplication&&PDFViewerApplication.pdfDocument&&PDFViewerApplication.pdfViewer.pagesCount>0); await p.waitForTimeout(600); await p.click('#viewFind'); 
    if(v==='v1.0'){ await p.screenshot({path:`cap/n_type_00.png`}); const s='pause training'; for(let i=1;i<=s.length;i++){ await p.evaluate(x=>{const e=document.querySelector('#findInput');e.value=x;e.focus()},s.slice(0,i)); await p.screenshot({path:`cap/n_type_${String(i).padStart(2,'0')}.png`,caret:'initial'}); } await p.fill('#findInput',''); }
    await p.fill('#findInput','pause training'); await p.press('#findInput','Enter'); await p.waitForTimeout(1400);
    out[v]=await p.evaluate(()=>{const r=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(z=>Math.round(z*10)/10)};return {input:r(document.querySelector('#findInput')),bar:r(document.querySelector('#findbar')),msg:document.querySelector('#findMsg').textContent,count:document.querySelector('#findResultsCount').textContent,hits:[...document.querySelectorAll('.highlight')].map(e=>[e.textContent,...r(e)])}});
    await p.screenshot({path:`cap/n_${v}.png`}); await c.close(); }));
  fs.writeFileSync('cap/n_boxes.json',JSON.stringify(out,null,1)); console.log(JSON.stringify(out)); await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
