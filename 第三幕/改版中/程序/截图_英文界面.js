// the same searches with the English interface (nothing Chinese inside the picture)
const {chromium}=require('playwright'); const fs=require('fs');
const css=`@font-face{font-family:UI;src:url(/f/ui.woff2)} :root{font-family:UI!important;font-size:12px} body,label,button,select,.toolbarLabel,#findMsg{font-family:UI!important} input{font-family:UI!important;font-size:13px!important}`;
(async()=>{
  const b=await chromium.launch(); const out={}; const r=`e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(z=>Math.round(z*10)/10)}`;
  const open=async(v,W,H)=>{ const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:1,colorScheme:'dark',locale:'en-US'}); const p=await c.newPage();
    await p.addInitScript(()=>{document.addEventListener('webviewerloaded',()=>{window.PDFViewerApplicationOptions.set('locale','en-US');window.PDFViewerApplicationOptions.set('viewOnLoad',1);});});
    await p.goto(`http://127.0.0.1:8123/web/viewer.html?file=/docs/${v}.pdf#zoom=150`); await p.addStyleTag({content:css});
    await p.waitForFunction(()=>window.PDFViewerApplication&&PDFViewerApplication.pdfDocument&&PDFViewerApplication.pdfViewer.pagesCount>0); await p.waitForTimeout(600); await p.click('#viewFind'); return [c,p]; };
  const jobs=['v1.0','v3.0'].map(async v=>{ const [c,p]=await open(v,680,420);
    if(v==='v1.0'){ const s='pause training'; for(let i=0;i<=s.length;i++){ await p.evaluate(x=>{const e=document.querySelector('#findInput');e.value=x;e.focus()},s.slice(0,i)); await p.screenshot({path:`cap/e_type_${String(i).padStart(2,'0')}.png`,caret:'initial'}); } }
    else { await p.fill('#findInput','pause training'); await p.press('#findInput','Enter'); await p.waitForTimeout(1400); }
    out['n'+v]=await p.evaluate(`(()=>{const r=${r};return {input:r(document.querySelector('#findInput')),bar:r(document.querySelector('#findbar')),msg:document.querySelector('#findMsg').textContent,m:r(document.querySelector('#findMsg')),count:document.querySelector('#findResultsCount').textContent}})()`); await p.screenshot({path:`cap/e_${v}.png`}); await c.close(); });
  jobs.push(...['v1.0','v2.0','v2.1','v2.2'].map(async v=>{ const [c,p]=await open(v,1180,640); await p.fill('#findInput','pause training'); await p.press('#findInput','Enter'); await p.waitForTimeout(1300);
    await p.evaluate(()=>{document.querySelector('#viewerContainer').scrollTop-=170}); await p.waitForTimeout(900);
    out['w'+v]=await p.evaluate(`(()=>{const r=${r};return {count:document.querySelector('#findResultsCount').textContent,hits:[...document.querySelectorAll('.highlight')].map(e=>[e.textContent,...r(e)])}})()`); await p.screenshot({path:`cap/ew_${v}.png`}); await c.close(); }));
  await Promise.all(jobs); fs.writeFileSync('cap/e_boxes.json',JSON.stringify(out,null,1)); console.log(JSON.stringify(out)); await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
