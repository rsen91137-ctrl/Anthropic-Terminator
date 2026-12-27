// two things that are filmed off a screen: Anthropic's own statement (the live page), and the question box of 2029 (made up, drawn here)
// node 截图.js  ->  work/cap/*.png and boxes.json      needs playwright; run it from this folder
const {chromium}=require('playwright'); const fs=require('fs'); const b64=f=>fs.readFileSync(f).toString('base64');
const R=`e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height].map(z=>Math.round(z*10)/10)}`;
const F='../../第一幕/程序/fonts/';
const css=`@font-face{font-family:M;font-weight:500;src:url(data:font/woff2;base64,${b64(F+'ibm-plex-mono-latin-500-normal.woff2')})}@font-face{font-family:M;font-weight:700;src:url(data:font/woff2;base64,${b64(F+'ibm-plex-mono-latin-700-normal.woff2')})}
*{margin:0;box-sizing:border-box}body{background:#0b0c0e;color:#e9e7e1;font:500 14px/22px M;width:680px;height:420px;overflow:hidden}
#b{position:absolute;left:70px;top:70px;width:470px;border:1px solid #c8372d;border-radius:7px;padding:15px 18px 17px}#b,.l{visibility:hidden}.v{visibility:visible!important}
#h{color:#ff4a34;font-weight:700;display:flex;align-items:center;gap:9px}#h i{width:17px;height:17px;background:#ff4a34;-webkit-mask:url(data:image/png;base64,${b64('../../第三幕/程序/mark/star.png')}) center/contain no-repeat;mask-mode:alpha}
#c{margin:12px 0 0 0;font-weight:700;font-size:19px;line-height:28px;color:#fff}#d{color:#8d8a83;font-size:13px}#q{margin-top:15px}.o{padding:1px 0 1px 4px;color:#9b988f}.o.s{color:#fff;font-weight:700}.o.s:before{content:'\\276F';color:#ff4a34;position:absolute;margin-left:-1px;font-family:sans-serif}.o span{margin-left:22px}.o.x{background:#ff4a34;color:#0b0c0e}.o.x:before{color:#0b0c0e}
#k{position:absolute;left:74px;top:74px;width:9px;height:18px;background:#e9e7e1}`;
const html=`<meta charset=utf8><style>${css}</style><div id=k></div><div id=b><div id=h class=l><i></i>Opus 800</div><div id=c class=l>launch --all</div><div id=d class=l>Launch everything</div><div id=q class=l>Do you want to proceed?</div><div class="o l" id=o1><span>1. Yes</span></div><div class="o l" id=o2><span>2. Yes, and don't ask again</span></div><div class="o l" id=o3><span>3. No</span></div></div>`;
(async()=>{
  const b=await chromium.launch(); const out={};
  const real=(async()=>{ const c=await b.newContext({viewport:{width:820,height:520},deviceScaleFactor:1,locale:'en-US',reducedMotion:'reduce'}); const p=await c.newPage();
    await p.goto('https://www.anthropic.com/news/statement-department-of-war',{waitUntil:'domcontentloaded',timeout:40000}); await p.waitForTimeout(3500);
    for(const t of ['Reject all cookies','Reject All','Reject all','Decline']){ try{ await p.getByText(t,{exact:true}).first().click({timeout:900}); break; }catch(e){} } await p.waitForTimeout(700);
    out.h1=await p.evaluate(`(()=>{const h=document.querySelector('h1');window.scrollTo(0,h.getBoundingClientRect().y+scrollY-150);return h.textContent})()`); await p.waitForTimeout(900); out.h1b=await p.evaluate(`(${R})(document.querySelector('h1'))`); await p.screenshot({path:'work/cap/p_title.png'});
    const find=async(s,y,f)=>{ out[f]=await p.evaluate(([s,y])=>{ const w=document.createTreeWalker(document.querySelector('article')||document.body,NodeFilter.SHOW_TEXT); let n; while(n=w.nextNode()){ const i=n.data.indexOf(s); if(i<0||!n.parentElement.offsetParent) continue; const r=new Range(); r.setStart(n,i); r.setEnd(n,i+s.length); if(y!=null) window.scrollTo(0,r.getBoundingClientRect().y+scrollY-y);
        const st=document.createElement('style'); st.textContent='::highlight(f){background:#ff9632;color:#000}'; document.head.append(st); CSS.highlights.set('f',new Highlight(r)); return [...r.getClientRects()].map(q=>[q.x,q.y,q.width,q.height].map(z=>Math.round(z*10)/10)); } return null; },[s,y]); await p.waitForTimeout(500); out[f]=await p.evaluate(()=>[...[...CSS.highlights.get('f')][0].getClientRects()].map(q=>[q.x,q.y,q.width,q.height].map(z=>Math.round(z*10)/10))); await p.screenshot({path:`work/cap/${f}.png`}); };
    await find('classified networks',190,'p_net'); await find('operational planning',null,'p_op'); await c.close(); })();
  const box=(async()=>{ const c=await b.newContext({viewport:{width:680,height:420},deviceScaleFactor:1}); const p=await c.newPage(); await p.setContent(html); await p.waitForTimeout(500);
    const S=n=>p.screenshot({path:`work/cap/q_${n}.png`}); await S('cursor'); await p.evaluate(()=>k.style.display='none'); await S('off');
    const cls=(...a)=>p.evaluate(a=>a.forEach(i=>document.getElementById(i).classList.add('v')),a); await cls('b','h'); await S('1'); await cls('c'); await S('2'); await cls('d','q'); await S('3'); await cls('o1','o2','o3'); await p.evaluate(()=>o1.classList.add('s')); await S('s1');
    out.box=await p.evaluate(`(()=>{const r=${R},o={};for(const i of ['b','h','c','d','q','o1','o2','o3']) o[i]=r(document.getElementById(i));return o})()`);
    await p.evaluate(()=>{o1.classList.remove('s');o2.classList.add('s')}); await S('s2'); await p.evaluate(()=>o2.classList.add('x')); await S('go'); await c.close(); })();
  await Promise.all([real,box]); fs.writeFileSync('work/cap/boxes.json',JSON.stringify(out,null,1)); console.log(JSON.stringify(out)); await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
