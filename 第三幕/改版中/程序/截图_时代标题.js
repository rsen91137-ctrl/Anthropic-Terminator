const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch(); const c=await b.newContext({viewport:{width:560,height:760},deviceScaleFactor:1}); const p=await c.newPage();
  await p.goto('https://time.com/7380854/exclusive-anthropic-drops-flagship-safety-pledge/',{waitUntil:'domcontentloaded',timeout:35000}).catch(e=>console.log(String(e).slice(0,120)));
  await p.waitForTimeout(5000); try{ await p.getByText('Reject All',{exact:true}).click({timeout:4000}); }catch(e){console.log('no banner')}
  await p.waitForTimeout(1200);
  const y=await p.evaluate(()=>{const h=document.querySelector('h1');const b=h.getBoundingClientRect();window.scrollTo(0,b.y+scrollY-150);return b.y+scrollY}); await p.waitForTimeout(900);
  console.log(y,JSON.stringify(await p.evaluate(()=>{const b=document.querySelector('h1').getBoundingClientRect();return [b.x,b.y,b.width,b.height,document.querySelector('h1').textContent]}))); await p.screenshot({path:'cap/time_n.png'}); await b.close(); })().catch(e=>{console.error(String(e).slice(0,400));process.exit(1)});
