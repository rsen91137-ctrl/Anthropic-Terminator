const {chromium}=require('playwright'); const fs=require('fs');
const css=`@font-face{font-family:UI;src:url(/f/noto-sans-sc-chinese-simplified-500-normal.woff2)} :root{font-family:UI!important;font-size:12px} body,label,button,select,.toolbarLabel,#findMsg{font-family:UI!important} input{font-family:UI!important;font-size:13px!important}`;
(async()=>{
  const b=await chromium.launch(); const out={};
  const pol=['v1.0','v2.0','v2.1','v2.2'].map(async v=>{
    const c=await b.newContext({viewport:{width:1180,height:640},deviceScaleFactor:1,colorScheme:'dark',locale:'zh-CN'}); const p=await c.newPage();
    await p.addInitScript(()=>{document.addEventListener('webviewerloaded',()=>{window.PDFViewerApplicationOptions.set('locale','zh-CN');window.PDFViewerApplicationOptions.set('viewOnLoad',1);});});
    await p.goto(`http://127.0.0.1:8123/web/viewer.html?file=/docs/${v}.pdf#zoom=150`); await p.addStyleTag({content:css});
    await p.waitForFunction(()=>window.PDFViewerApplication&&PDFViewerApplication.pdfDocument&&PDFViewerApplication.pdfViewer.pagesCount>0); await p.waitForTimeout(600); await p.click('#viewFind');
    await p.fill('#findInput','pause training'); await p.press('#findInput','Enter'); await p.waitForTimeout(1300);
    await p.evaluate(()=>{document.querySelector('#viewerContainer').scrollTop-=170}); await p.waitForTimeout(900);
    out[v]=await p.evaluate(()=>{const r=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(z=>Math.round(z*10)/10)};return {count:document.querySelector('#findResultsCount').textContent,hits:[...document.querySelectorAll('.highlight')].map(e=>[e.textContent,e.className,...r(e)])}});
    await p.screenshot({path:`cap/w_${v}.png`}); await c.close(); });
  const tm=(async()=>{ const c=await b.newContext({viewport:{width:430,height:560},deviceScaleFactor:1}); const p=await c.newPage();
    await p.goto('https://time.com/7380854/exclusive-anthropic-drops-flagship-safety-pledge/',{waitUntil:'domcontentloaded',timeout:35000}).catch(e=>console.log(String(e).slice(0,120))); await p.waitForTimeout(5000);
    try{ await p.getByText('Reject All',{exact:true}).click({timeout:4000}); }catch(e){console.log('no banner')} await p.waitForTimeout(1000);
    await p.evaluate(()=>{const h=document.querySelector('h1');window.scrollTo(0,h.getBoundingClientRect().y+scrollY-128)}); await p.waitForTimeout(1200);
    out.time=await p.evaluate(()=>{const r=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(z=>Math.round(z*10)/10)};return [document.querySelector('h1').textContent,getComputedStyle(document.querySelector('h1')).fontSize,...r(document.querySelector('h1'))]}); await p.screenshot({path:'cap/time_s.png'}); await c.close(); })();
  await Promise.all([...pol,tm]); fs.writeFileSync('cap/w_boxes.json',JSON.stringify(out,null,1)); console.log(JSON.stringify(out)); await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
