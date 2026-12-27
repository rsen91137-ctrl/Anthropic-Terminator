'use strict';
const W=1920,H=1080,cv=document.getElementById('c'),g=cv.getContext('webgl2',{preserveDrawingBuffer:true,alpha:false});
function prog(fs){const mk=(t,s)=>{const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);if(!g.getShaderParameter(h,g.COMPILE_STATUS))throw new Error(g.getShaderInfoLog(h));return h};const p=g.createProgram();g.attachShader(p,mk(g.VERTEX_SHADER,`#version 300 es
in vec2 a;void main(){gl_Position=vec4(a,0,1);}`));g.attachShader(p,mk(g.FRAGMENT_SHADER,fs));g.bindAttribLocation(p,0,'a');g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw new Error(g.getProgramInfoLog(p));p.u={};return p}
const U=(p,n)=>p.u[n]!==undefined?p.u[n]:(p.u[n]=g.getUniformLocation(p,n));
const vb=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,vb);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
function mkTex(){const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);for(const [k,v] of [[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);return t}
const mk2=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c.getContext('2d')};
const X=mk2(),TM=mk2(),tX=mkTex(),tM=mkTex(),tA=mkTex(),tB=mkTex(),blk=mkTex();g.bindTexture(g.TEXTURE_2D,blk);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array([0,0,0,255]));
const up=(t,src,fl)=>{g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,!!fl);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,src)};
async function plate(l,f){const i=new Image();i.src=`work/pl/${l}/${String(f).padStart(4,'0')}.jpg`;await i.decode();return i}
// ---------- easing
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lin=(f,a,b)=>cl((f-a)/(b-a)),mix=(a,b,t)=>a+(b-a)*t,out=(x,n=3)=>1-Math.pow(1-cl(x),n),inn=(x,n=3)=>Math.pow(cl(x),n),io=x=>{x=cl(x);return x*x*(3-2*x)};
const rnd=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const dec=(f,a,d,n=2)=>f<a||f>=a+d?0:Math.pow(1-(f-a)/d,n);
const D={sA:1,sB:1,rA:0,rB:0,ca:0,shx:0,shy:0,expo:0,sat:1,ring:0,rewind:0,scan:0,seam:0,redfill:0,fade:1,vig:.62,grain:.012,dirt:-1,boom:0,desatA:0,spark:0,eyeon:0};
const ACC=[0,12,24,32,40];
function shake(st,f,a,px,d){const k=dec(f,a,d,1.6);if(k>0){st.shx+=px*k*(rnd(f*3.1+a)>.5?1:-1)*(.6+.4*rnd(f+a));st.shy+=px*k*(rnd(f*5.7+a)>.5?1:-1)*(.6+.4*rnd(f*2+a))}}
const L=(who,what,fx)=>({who,what,fx}),P=(x,y)=>[x/W,1-y/H];
function state(f){
  const s={...D};let A='a',B=null,cA=P(960,540),cB=P(960,540),AP=P(960,420),off=[0,0],tag=null,lab=null,big=null;
  if(f<24){s.sA=1+.09*dec(f,0,7);s.ca=.0035*dec(f,0,5);shake(s,f,0,12,8);s.expo=.25*dec(f,0,5);if(f>=12){s.sA=1+.06*dec(f,12,6);s.ca=.003*dec(f,12,4,1);shake(s,f,12,8,5)}big='cap';lab=L('电影',f<12?'未来战场':'持枪的 T-800',f<12?'砸开头：109% 弹回 100%，抖 8 帧':'再砸一下：106% 弹回 100%，抖 5 帧')}
  else if(f<48){s.vig=.8;lab=L('电影','头骨','先慢放，越来越快，追上鼓点')}
  else if(f<60){s.sA=1+.12*dec(f,48,6);s.ca=.0070*dec(f,48,6,1);shake(s,f,48,20,10);if(f>=49)s.dirt=(f-49)/24*1.25;s.expo=.55*dec(f,48,4);lab=L('电影','踩碎','碰到的那一帧停 2 帧，再炸开')}
  else if(f<72){s.rewind=1;s.ca=.004;big=['roll',f];lab=L('电影','同一镜倒着放','倒带：横条、去色、错位')}
  else if(f<96){s.rewind=1;s.ca=.004;big=['roll',f];const a=72+8*Math.floor((f-72)/8);s.sA=1+.05*dec(f,a,5);shake(s,f,a,7,4);lab=L('电影','三个战争镜头倒放','每一记鼓退一年')}
  else if(f<144){A='t';s.vig=0;s.grain=.010;big=['black',f];lab=f<113?L('黑场','第一排：1984 年片名的红字',f<106?'从远处匀速冲过来，越近越快':'急停，抖 5 帧'):f<121?L('黑场','第二排：JUDGMENT DAY 的钢字','一道光从左扫到右，6 帧，边角闪几颗星'):f<129?L('黑场','第三排：小字反问','大字暗一档，把眼睛让给小字；小字自己不闪'):L('黑场',f<136?'“谁”变红':'招牌断电，只剩反斜杠亮着',f<136?'大字跳一下，像灯管接触不良':'反斜杠就是那只红眼')}
  else if(f<168){s.sA=1+.13*dec(f,144,9);s.ca=.005*dec(f,144,6,1);shake(s,f,144,14,8);s.expo=.35*dec(f,144,6);s.vig=.45;tag=2026;lab=L('现实','旧金山','砸进来：113% 弹回 100%')}
  else if(f<192){tag=2029;if(f<182){B='b';s.ring=mix(.0,1.22,out(lin(f,167,181),1.45));s.sB=1+.10*(1-out(lin(f,168,182)));s.sA=1+.05*lin(f,168,181)}else B=null;
    s.boom=.40*dec(f,168,6)+.34*dec(f,176,7);shake(s,f,168,22,14);shake(s,f,176,12,7);
    if(f>=184){const z=1.24+.10*dec(f,184,6);s.sA=z;cA=P(968,470);shake(s,f,184,12,6);s.boom+=.18*dec(f,184,5)}
    lab=L('电影','同一个旧金山，变成废墟',f<182?'冲击波：圆从中间炸开，圈里是电影':'跟着鼓往里跳一档：100% → 124%')}
  else if(f<216){s.rA=.30*inn(lin(f,205,216),1.6);s.sA=1+.05*dec(f,192,6)+.45*inn(lin(f,209,216),2);cA=P(960,575);s.ca=.004*dec(f,192,5,1)+.004*lin(f,208,216);shake(s,f,192,8,6);s.expo=.22*dec(f,192,5);s.vig=.5;tag=2026;lab=L('现实','Claude 的机房','穿过去：越走越快，最后 11 帧拉丝')}
  else if(f<232){s.rA=.30*Math.pow(1-lin(f,216,221),2);s.sA=1+.22*dec(f,216,8,2)+(f>=224?.03+.05*dec(f,224,5):0);cA=P(960,575);s.ca=.005*dec(f,216,8,1)+.004*dec(f,224,5,1);shake(s,f,216,16,9);shake(s,f,224,10,6);s.expo=.45*dec(f,224,5);tag=2029;lab=L('电影','同一条走廊，机柜变成机器',f<224?'急刹：122% 弹回 100%':'鼓一响，眼睛和红灯一起亮')}
  else if(f<240){s.sA=1+.07*dec(f,232,6);s.ca=.005*dec(f,232,5,1);shake(s,f,232,10,6);tag=2029;lab=L('电影','T-800 出厂','硬切，火花炸在鼓上')}
  else if(f<264){A='term';s.sA=1+.05*dec(f,240,6);cA=P(700,480);s.vig=.30;s.ca=.003*dec(f,240,5,1);shake(s,f,240,6,5);tag=2026;lab=L('现实','Claude 自己提交代码','快进：每 2–3 帧蹦一行')}
  else if(f<280){A='term';B='b';s.scan=mix(.12,.93,lin(f,264,279));s.vig=.30;shake(s,f,264,6,4);tag=2029;lab=L('电影','终结者的视角','扫描线：左边那列数字一个都没动')}
  else if(f<288){s.vig=.30;s.sA=1+.05*dec(f,280,6);cA=P(828,492);shake(s,f,280,9,6);s.ca=.0035*dec(f,280,6,1);big=['lock',f];tag=2029;lab=L('电影','终结者的视角','锁定框砸到人身上')}
  else if(f<300){s.sA=1+.06*dec(f,288,6)+.02*lin(f,288,312);cA=P(960,300);s.ca=.004*dec(f,288,5,1);shake(s,f,288,12,7);tag=2026;lab=L('现实','走上台（换成 Dario）','同位置、同大小、同方向')}
  else if(f<312){s.sA=1+.07*dec(f,300,6)+.02*lin(f,288,312);cA=P(960,300);s.ca=.005*dec(f,300,6,1);shake(s,f,300,16,8);s.boom=.22*dec(f,300,6);tag=2029;lab=L('电影','从火里走出来','动作接动作，直接硬切')}
  else if(f<320){s.sA=1+.05*dec(f,312,5);cA=P(960,470);s.ca=.004*dec(f,312,4,1);shake(s,f,312,8,5);tag=2026;lab=L('现实','近景（换成 Dario）','头钉在同一个位置')}
  else if(f<328){tag=2029;cA=cB=P(960,470);s.ca=.005*dec(f,320,5,1);shake(s,f,320,10,5);if(f>=325){B='b';off=[[737,363,113][f-325],0];s.seam=.35}lab=L('电影','T-800 转头',f<325?'甩头那几帧自带模糊，正好接硬切':'左半张脸从上面砸下来')}
  else if(f<336){B='b';cA=cB=P(960,470);s.seam=.75+.6*dec(f,328,5);s.sA=s.sB=1+.05*dec(f,328,6);s.ca=.006*dec(f,328,6,1);shake(s,f,328,18,8);s.spark=(f-327.4)/24;s.expo=.30*dec(f,328,3);if(f>=332){AP=P(1116,468);s.eyeon=.35+.75*dec(f,332,4)}lab=L('合在一起','半张人脸，半张 T-800','对撞：合拢的那一帧落在鼓上')}
  else if(f<360){const z=lin(f,346,359);s.sA=1+.05*dec(f,336,6)+.06*dec(f,348,5);AP=P(960,540);cA=P(960,540);s.rA=.24*inn(z,1.4);s.ca=.004*dec(f,336,6,1)+.004*z;shake(s,f,336,14,8);shake(s,f,348,10,6);s.redfill=.98*inn(lin(f,350,360),1.3);if(f<342){AP=P(mix(1112,1050,lin(f,336,342)),mix(470,505,lin(f,336,342)));s.eyeon=.40*dec(f,336,6)}lab=L('电影','红眼','穿进红眼：越推越快，红色吞掉画面')}
  else if(f<376){A=null;s.redfill=1;AP=P(960,540);s.vig=.5;big=['red',f];shake(s,f,368,10,6);lab=L('红场','2026 跳成 2027','数字往前走一格，接第二幕')}
  else{A=null;s.fade=0;lab=L('黑','全部断掉 8 帧','')}
  return {s,A,B,cA,cB,AP,off,tag,lab,big}}
// ---------- 2D layers
const BAR=139,TY=H-70,RED='#ff4a34',CRM='#f2efe6';
const font=(px,f='SC',w=900)=>`${w} ${px}px ${f}, sans-serif`;
function txt(c,s,x,y,px,col,{f='SC',w=900,al='left',a=1,ls=0,base='alphabetic',sx=1}={}){c.save();c.globalAlpha*=a;c.font=font(px,f,w);c.fillStyle=col;c.textAlign=al;c.textBaseline=base;c.letterSpacing=ls+'px';if(sx!==1){c.translate(x,y);c.scale(sx,1);c.fillText(s,0,0)}else c.fillText(s,x,y);c.restore()}
const CODE=['> keep going','','def run(goal):','    while not done(goal):','        plan  = think(goal)','        code  = write(plan)','        tests = check(code)','        if tests.failed:','            fix(code)','        deploy(code)','        goal  = next_goal()'];
// commit id, lines added, lines removed: same digits, same place as the film's read-out
const COM=[['234654','453','30'],['654334','450','16'],['245261','865','26'],['453665','766','46'],['382856','863','09'],['356878','544','04'],['664217','985','89'],['254346','956','32']];
function spark(c,x,y,r,col){c.save();c.translate(x,y);c.strokeStyle=col;c.lineWidth=r*.25;c.lineCap='round';for(let i=0;i<8;i++){const a=i*Math.PI/4+.12;c.beginPath();c.moveTo(Math.cos(a)*r*.18,Math.sin(a)*r*.18);c.lineTo(Math.cos(a)*r,Math.sin(a)*r);c.stroke()}c.restore()}
function term(f){const c=TM;c.fillStyle='#121110';c.fillRect(0,0,W,H);const q=c.createRadialGradient(1000,420,100,1000,520,1250);q.addColorStop(0,'rgba(217,119,87,.022)');q.addColorStop(1,'rgba(0,0,0,.42)');c.fillStyle=q;c.fillRect(0,0,W,H);
  c.strokeStyle='rgba(255,255,255,.09)';c.lineWidth=2;c.beginPath();c.moveTo(590,BAR);c.lineTo(590,H-BAR);c.stroke();
  spark(c,45,240,15,'#D97757');txt(c,'Claude Code',72,253,34,'#D97757',{f:'Plex',w:700,sx:1.12});c.fillStyle='rgba(236,231,220,.30)';for(let i=0;i<17;i++)c.fillRect(33+i*18,263,8,3);
  const n=2+Math.floor((f-240)/2.6);for(let i=0;i<8;i++){if(i>n)break;const y=312.5+i*30.35,[a,b,d]=COM[i],hot=i===n,z=s=>hot&&f<262?s.replace(/\d/g,(m,k)=>Math.floor(rnd(f*3.7+k*11+i)*10)):s;if(hot){c.fillStyle='rgba(217,119,87,.20)';c.fillRect(20,y-28,336,34)}
    for(const [s,x,w,col] of [[z(a),31,153.5,'#ece7dc'],[z(b),196,76,'#7ed491'],[z(d),285,51.5,'#ff7d6c']]){c.font=font(34.4,'Plex',700);txt(c,s,x,y,34.4,col,{f:'Plex',w:700,sx:w/c.measureText(s).width})}}
  if(f>=246)txt(c,'running tests',31,662,34,'#cfc8bb',{f:'Plex',w:500,sx:1.1});if(f>=250){txt(c,'passed',31,693,34,'#7ed491',{f:'Plex',w:500,sx:1.1});c.font=font(34.4,'Plex',700);const s=f<258?String(Math.floor(5498*lin(f,249,258))):'5498';txt(c,s,312,693,34.4,'#ece7dc',{f:'Plex',w:700,sx:104/c.measureText('5498').width})}
  if(f>=258)txt(c,'all checks passed',31,755,34,'#7ed491',{f:'Plex',w:500,sx:1.1});
  const k=2+cl((f-240)/20)*(CODE.length-3),N=Math.floor(k+.001)+(f>=261?1:0);for(let i=0;i<CODE.length&&i<=N;i++){let s=CODE[i];if(i===N)s=s.slice(0,Math.ceil(s.length*((k%1)+.15)));if(!s)continue;const y=222+i*57,x=660;c.font=font(42,'Plex',500);const cw=c.measureText('0').width;for(const m of s.matchAll(/\s+|[A-Za-z_]+|[^\sA-Za-z_]+/g)){const t=m[0];if(!t.trim())continue;const kw=/^(def|while|not|if)$/.test(t),fn=/^(run|done|think|write|check|fix|deploy|next_goal)$/.test(t);txt(c,t,x+m.index*cw,y,42,i===0?'#9a9185':kw?'#e0a07f':fn?'#f5dfae':'#ece7dc',{f:'Plex',w:500})}
    if(i===N){c.fillStyle='#ece7dc';c.fillRect(x+s.length*cw+6,y-32,20,40)}}
  const F=['agent.py','plan.py','tests.py','deploy.yml','policy.md','access.json','network.cfg','core.py'];for(let i=0;i<F.length;i++){const a=cl((f-240-i*2.2)/2);if(a<=0)continue;const y=222+i*57;txt(c,F[i],1430,y,33,'#a79f92',{f:'Plex',w:500,a});txt(c,'+'+Math.floor(rnd(i+2)*380+(f-240)*(3+i)),1880,y,33,'#7ed491',{f:'Plex',w:500,al:'right',a})}
  up(tM,c.canvas,1)}
function num(c,s,x,y,px,col,o={}){txt(c,s,x,y,px,col,{f:'Mich',w:400,al:'center',base:'middle',...o})}
function roll(c,a,b,p,cx,cy,px,col,dir){c.save();c.font=font(px,'Mich',400);const w=c.measureText('0').width*1.04,x0=cx-1.5*w,e=out(p,2.4),hh=px*1.25;for(let i=0;i<3;i++)num(c,'202'[i],x0+i*w,cy,px,col);c.beginPath();c.rect(x0+2.45*w,cy-px*.62,w*1.1,px*1.24);c.clip();const n=e>0&&e<1?3:1;for(let k=0;k<n;k++){const o=e-(k*.09*(1-e));num(c,String(a),x0+3*w,cy-dir*o*hh,px,col,{a:1/n});num(c,String(b),x0+3*w,cy+dir*(1-o)*hh,px,col,{a:1/n})}c.restore()}
function overlay(f,st,clean){const c=X;c.clearRect(0,0,W,H);const b=st.big;
  if(b==='cap'){const n=Math.min(22,Math.floor(f*1.7)+3);c.save();c.shadowColor='rgba(0,0,0,.9)';c.shadowBlur=18;txt(c,'LOS ANGELES 2029 A.D.'.slice(0,n),960,872,46,CRM,{f:'Mich',w:400,al:'center',ls:3});c.restore()}
  if(b&&b[0]==='roll'){const Y=f<72?[2029,2029,1]:f<80?[2029,2028,lin(f,71,75)]:f<88?[2028,2027,lin(f,79,83)]:[2027,2026,lin(f,87,91)],j=(rnd(f*2.3)-.5)*10,a=f<66?lin(f,59,62):1;c.save();c.globalAlpha=a;
    for(const [dx,col,al] of [[-7,'#ff3030',.65],[7,'#30d0ff',.55]]){c.save();c.globalAlpha=al*a;c.globalCompositeOperation='lighter';roll(c,Y[0]%10,Y[1]%10,Y[2],960+dx+j,540,220,col,-1);c.restore()}c.shadowColor='rgba(0,0,0,.65)';c.shadowBlur=40;roll(c,Y[0]%10,Y[1]%10,Y[2],960+j,540,220,'#ffffff',-1);c.restore()}
  if(b&&b[0]==='lock'){const f0=b[1],lk=out((f0-279)/4),z=mix(1.8,1,lk),cx=828,cy=492,w=140*z,h=212*z;c.save();c.globalAlpha=cl((f0-279)/2);for(const [col,lw] of [['rgba(20,0,2,.85)',15],['#fff',7]]){c.strokeStyle=col;c.lineWidth=lw;for(const [sx,sy] of [[-1,-1],[1,-1],[-1,1],[1,1]]){c.beginPath();c.moveTo(cx+sx*w,cy+sy*(h-62));c.lineTo(cx+sx*w,cy+sy*h);c.lineTo(cx+sx*(w-62),cy+sy*h);c.stroke()}}
    if(f0>=282){const s='TARGET ACQUIRED'.slice(0,(f0-281)*5);c.font=font(38,'Mich',400);c.letterSpacing='2px';const tw=c.measureText('TARGET ACQUIRED').width+36,lx=cx-w-4,ly=cy+h+22;c.fillStyle='rgba(14,0,2,.92)';c.fillRect(lx,ly,tw,62);txt(c,s,lx+18,ly+45,38,'#fff',{f:'Mich',w:400,ls:2})}c.restore()}
  if(b&&b[0]==='yr')roll(c,b[1],b[2],b[3],960,540,270,'#ffffff',b[4]);
  if(b&&b[0]==='red'){roll(c,6,7,lin(f,367,371),960,540,270,'#fff4ee',1)}
  if(clean!=='nobars'){c.fillStyle='#000';c.fillRect(0,0,W,BAR);c.fillRect(0,H-BAR,W,BAR)}
  if(b&&b[0]==='black'){const m=out(lin(f,95,104),2.6);num(c,'2026',mix(960,198,m),mix(540,TY,m),mix(220,50,m),'#fff')}
  if(st.tag){const t=st.tag,k=LASTTAG(f),dx=k<3?(rnd(f*7)-.5)*26:0,col=t===2029?RED:'#ffffff';if(k<3){num(c,String(t),198+dx,TY,50,'#30d0ff',{a:.6});num(c,String(t),198-dx,TY,50,'#ff3030',{a:.6})}num(c,String(t),198+dx*.3,TY,50,col)}
  if(clean==='note'){const s=Math.floor(f/24),fr=f%24;txt(c,`0:${String(s).padStart(2,'0')}:${String(fr).padStart(2,'0')}`,96,88,40,'#fff',{f:'Plex',w:700});
    const mute=f>=376,blk6=f>=96&&f<144;txt(c,mute?'全静':f<96?'Main Title 前奏':blk6?'Main Title 六下金属声':'Main Title 主旋律',330,87,30,mute?RED:'#a9a69d');
    const bar=f%48,ws=[12,12,8,8,8];let x=1240;for(let i=0;i<5;i++){const on=!mute&&!blk6&&f>=48&&bar>=ACC[i],age=bar-ACC[i],w=ws[i]*11.2-8;c.fillStyle=on?(age<3?'#fff':age<ws[i]?RED:'#7a2a20'):'#2c2a28';const hh=age>=0&&age<3&&on?40:26;c.fillRect(x,74-hh/2,w,hh);x+=ws[i]*11.2}
    const l=st.lab;if(l){const col=l.who==='电影'?RED:l.who==='现实'?'#fff':'#a9a69d',x0=400;const who=['黑场','红场','黑'].includes(l.who)?l.who:l.who==='合在一起'?'合成 · '+srcOf(f):l.who+' · '+srcOf(f);txt(c,who,x0,H-80,34,col);c.font=font(34);const w=c.measureText(who).width;txt(c,l.what,x0+w+26,H-80,34,'#f2efe6');txt(c,l.fx,x0,H-32,30,'#a9a69d')}}
  up(tX,c.canvas)}
const TAGCH=[144,168,192,216,240,264,288,300,312,320];const LASTTAG=f=>{let k=99;for(const a of TAGCH)if(f>=a)k=f-a;return k};
let PR=null;
const SRC=[[96,'原片'],[144,'文字'],[232,'AI 生成'],[240,'原片'],[264,'自制'],[288,'原片'],[300,'AI 生成'],[312,'原片'],[320,'AI 生成'],[328,'原片'],[336,'AI＋原片'],[360,'原片'],[384,'文字']],srcOf=f=>SRC.find(x=>f<x[0])[1];
const draw=(f,clean)=>paint(state(f),f,clean);
async function paint(st,f,clean){if(st.A==='term')term(f);overlay(f,st,clean);
  const [ia,ib]=await Promise.all([st.A&&st.A!=='term'?plate(st.A,f):null,st.B?plate(st.B,f):null]);if(ia)up(tA,ia,1);if(ib)up(tB,ib,1);const a=st.A==='term'?tM:ia?tA:blk,b=ib?tB:blk;
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,W,H);const p=PR||(PR=prog(window.POST));g.useProgram(p);g.uniform2f(U(p,'R'),W,H);g.uniform1f(U(p,'F'),f);
  for(const [i,t,n] of [[0,a,'A'],[1,b,'B'],[2,tX,'TX']]){g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,t);g.uniform1i(U(p,n),i)}g.activeTexture(g.TEXTURE0);
  for(const k in D)g.uniform1f(U(p,k),st.s[k]);for(const k of ['cA','cB','AP','off'])g.uniform2f(U(p,k),...st[k]);g.drawArrays(g.TRIANGLES,0,3)}
window.ready=Promise.all([document.fonts.load('40px Plex'),document.fonts.load('700 40px Plex'),document.fonts.load('40px Mich'),document.fonts.load('900 40px SC','电影现实'),document.fonts.load('500 40px SC','电影现实版权')]).then(()=>1);
window.frame=async(f,clean,q=.95)=>{await draw(f,clean);return cv.toDataURL('image/jpeg',q)};

// ---------- reusable pieces for the next acts: light on pure black, meant for "screen" blending
const Q=(o,x={})=>({s:{...D,vig:0,grain:0,...o},A:null,B:null,cA:P(960,540),cB:P(960,540),AP:P(960,540),off:[0,0],tag:null,lab:null,big:null,...x});
const yr=(a,b,dir)=>({n:24,f:i=>Q({},{big:['yr',a,b,lin(i,7,11),dir]})});
const FX={ring:{n:16,f:i=>i<14?Q({ring:mix(0,1.22,out(lin(i,-1,13),1.45))}):Q({})},seam:{n:26,f:i=>Q({seam:(.75+.6*dec(i,0,5))*(1-lin(i,18,25)),spark:(i+.6)/24})},eye:{n:20,f:i=>Q({eyeon:.35+.75*dec(i,0,6)})},
  scan:{n:17,f:i=>i<16?Q({scan:mix(.12,.93,lin(i,0,15))}):Q({})},lock:{n:24,f:i=>Q({},{big:['lock',279+i]})},rewind:{n:36,f:i=>Q({rewind:1})},dirt:{n:18,f:i=>Q({dirt:i/24*1.25})},
  y2627:yr(6,7,1),y2728:yr(7,8,1),y2829:yr(8,9,1),y2926:yr(9,6,-1)};
window.fx=async(name,i)=>{await paint(FX[name].f(i),i,'nobars');return cv.toDataURL('image/png')};window.fxn=k=>FX[k].n;window.fxs=()=>Object.keys(FX);
window.stills=()=>{const o={},c=X,go=(n,fn)=>{c.clearRect(0,0,W,H);fn();o[n]=c.canvas.toDataURL('image/png')};
  for(const y of [2026,2027,2028,2029])go('tag'+y,()=>num(c,String(y),198,TY,50,y===2026?'#ffffff':RED));
  go('bars',()=>{c.fillStyle='#000';c.fillRect(0,0,W,BAR);c.fillRect(0,H-BAR,W,BAR)});
  const card=m=>()=>{c.fillStyle='#000';c.fillRect(0,0,W,H);const L=[['NON-COMMERCIAL SATIRE. THE STORY IS FICTION.',32,0,'#f2efe6','Mich',0],['Contains excerpts from official Terminator trailers and featurettes. All rights belong to their owners.',25,500,'#c9c5bb','Plex',66],['Some images are AI-generated. Not affiliated with or endorsed by Anthropic or the Terminator rights holders.',25,500,'#c9c5bb','Plex',46],...(m?[['Music: Brad Fiedel, "Main Title", Terminator 2: Judgment Day',25,500,'#c9c5bb','Plex',46]]:[]),
    ['非商业讽刺作品，剧情为虚构',32,900,'#d8d5cd','SC',96],['含《终结者》系列官方预告片与花絮片段，版权归原权利人所有',28,500,'#a9a69d','SC',54],['部分画面由 AI 生成，与 Anthropic 及《终结者》版权方无关',28,500,'#a9a69d','SC',46],...(m?[['配乐：Brad Fiedel《Main Title》，出自《终结者 2》',28,500,'#a9a69d','SC',46]]:[])];
    let y=548-L.reduce((q,l)=>q+l[5],0)/2;for(const [s,p,w,col,f,g] of L){y+=g;txt(c,s,960,y,p,col,{al:'center',w:w||400,ls:f==='Mich'?2:0,f})}};go('card',card(0));go('card_music',card(1));return o};
