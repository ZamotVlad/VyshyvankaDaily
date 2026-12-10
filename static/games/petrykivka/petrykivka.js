const {ctx,pos,snd,toast,nums,end,$}=VD;
const PAL=["#C23B2E","#e8b93c","#2a6d35","#3b6fb6","#f2ede4","#e07a2e"];let col=PAL[0],strokes=[],guides,cur=null,tpl=0;
// шаблони: мазки (p0 -> p1, вигин) і крапки-ягідки
const S=(x0,y0,x1,y1,bend,c)=>({p0:[x0,y0],p1:[x1,y1],bend,c});
const TPL=[[t("Квітка"),()=>{const g=[],cx=300,cy=230;for(let i=0;i<7;i++){const a=(-160+i*23.3)*Math.PI/180;g.push(S(cx+Math.cos(a)*30,cy+Math.sin(a)*30,cx+Math.cos(a)*125,cy+Math.sin(a)*125,i<3?-1:i>3?1:0,0))}
  g.push(S(300,255,300,560,.15,2));[[330,-1],[390,1],[450,-1]].forEach(([y,s])=>g.push(S(300,y,300+s*135,y-55,s,2)));g.push({dot:[300,230],c:1});return g}],
 [t("Тюльпан"),()=>[S(300,320,300,150,0,0),S(290,320,215,175,-1,0),S(310,320,385,175,1,0),S(280,330,190,240,-1,5),S(320,330,410,240,1,5),S(300,335,300,575,.1,2),S(300,420,180,340,-1,2),S(300,470,420,390,1,2)]],
 [t("Калина"),()=>{const g=[S(130,560,460,150,.25,2),S(260,390,190,300,-1,2),S(350,290,440,330,1,2),S(220,470,140,450,1,2)];[[300,200],[330,175],[345,215],[310,240],[280,225],[360,250],[205,260],[230,235],[190,225],[420,420],[445,395],[455,435]].forEach(p=>g.push({dot:p,c:0}));return g}],
 [t("Гілочка"),()=>{const g=[S(300,580,300,110,0,2)];for(let i=0;i<6;i++){const y=520-i*70,s=i%2?1:-1;g.push(S(300,y,300+s*(130-i*10),y-50,s,i%3===0?0:2))}g.push(S(300,130,300,70,0,0));return g}]];
function curvePt(g,t){const[x0,y0]=g.p0,[x1,y1]=g.p1,mx=(x0+x1)/2,my=(y0+y1)/2,dx=x1-x0,dy=y1-y0,L=Math.hypot(dx,dy)||1,cx=mx-dy/L*g.bend*L*.2,cy=my+dx/L*g.bend*L*.2;return[(1-t)**2*x0+2*(1-t)*t*cx+t*t*x1,(1-t)**2*y0+2*(1-t)*t*cy+t*t*y1]}
// мазок-«зернятко»: кругла голівка, що звужується в хвостик
function smoothPts(p){let a=p;for(let k=0;k<2;k++){if(a.length<3)break;const b=[a[0]];for(let i=0;i<a.length-1;i++){const[x0,y0]=a[i],[x1,y1]=a[i+1];b.push([x0*.75+x1*.25,y0*.75+y1*.25],[x0*.25+x1*.75,y0*.25+y1*.75])}b.push(a.at(-1));a=b}return a}
function seed(x,raw,c){const p=smoothPts(raw);if(p.length<2){x.fillStyle=c;x.beginPath();x.arc(raw[0][0],raw[0][1],12,0,7);x.fill();return}
 let L=0;const d=[0];for(let i=1;i<p.length;i++){L+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);d.push(L)}const head=Math.min(16,6+L/12),wid=s=>head*Math.pow(1-s/L,.75)+.6;
 const left=[],right=[];for(let i=0;i<p.length;i++){const a=p[Math.max(0,i-1)],b=p[Math.min(p.length-1,i+1)],dx=b[0]-a[0],dy=b[1]-a[1],n=Math.hypot(dx,dy)||1,w=wid(d[i]);left.push([p[i][0]-dy/n*w,p[i][1]+dx/n*w]);right.push([p[i][0]+dy/n*w,p[i][1]-dx/n*w])}
 x.fillStyle=c;x.beginPath();x.arc(p[0][0],p[0][1],head,0,7);x.fill();x.beginPath();x.moveTo(...left[0]);left.forEach(q=>x.lineTo(...q));for(let i=right.length-1;i>=0;i--)x.lineTo(...right[i]);x.closePath();x.fill();
 x.strokeStyle="rgba(255,255,255,.28)";x.lineWidth=2;x.lineCap="round";x.beginPath();x.arc(p[0][0],p[0][1],head*.62,Math.PI*1.05,Math.PI*1.6);x.stroke()}
function berry(x,[px,py],c){const g=x.createRadialGradient(px-4,py-4,2,px,py,13);g.addColorStop(0,"#ff8a7a");g.addColorStop(.35,c);g.addColorStop(1,"#7e1c14");x.fillStyle=g;x.beginPath();x.arc(px,py,12,0,7);x.fill()}
function draw(x,final){x.fillStyle="#141110";x.fillRect(0,0,600,600);if(!final){x.lineWidth=2;for(const g of guides){if(g.done)continue;x.setLineDash([3,8]);x.strokeStyle="rgba(237,230,220,.38)";
  if(g.dot){x.setLineDash([]);x.beginPath();x.arc(...g.dot,12,0,7);x.stroke();continue}x.beginPath();for(let t=0;t<=1.001;t+=.05){const q=curvePt(g,t);t?x.lineTo(...q):x.moveTo(...q)}x.stroke();x.setLineDash([]);x.fillStyle="#e85a4a";x.beginPath();x.arc(...g.p0,7,0,7);x.fill()}}
 for(const s of strokes)s.dot?berry(x,s.dot,s.c):seed(x,s.pts,s.c);if(cur)seed(x,cur.pts,cur.c)}
function hud(){nums([[`${guides.filter(g=>g.done).length}/${guides.length}`,t("мазків")]])}
VD.cv.addEventListener("pointerdown",e=>{cur={pts:[pos(e)],c:col};VD.cv.setPointerCapture(e.pointerId)});
VD.cv.addEventListener("pointermove",e=>{if(cur){cur.pts.push(pos(e));draw(ctx)}});
VD.cv.addEventListener("pointerup",()=>{if(!cur)return;const a=cur.pts[0],b=cur.pts.at(-1),moved=Math.hypot(b[0]-a[0],b[1]-a[1])>14;
 if(!moved){const g=guides.find(g=>g.dot&&!g.done&&Math.hypot(a[0]-g.dot[0],a[1]-g.dot[1])<26);strokes.push({dot:g?g.dot:a,c:col});if(g){g.done=true;snd.good()}else snd.tap()}
 else{strokes.push(cur);const g=guides.find(g=>!g.dot&&!g.done&&Math.hypot(a[0]-g.p0[0],a[1]-g.p0[1])<34&&Math.hypot(b[0]-g.p1[0],b[1]-g.p1[1])<48);if(g){g.done=true;snd.good()}else snd.tap()}
 cur=null;hud();draw(ctx);if(guides.every(g=>g.done))setTimeout(fin,500)});
function fin(){const c=document.createElement("canvas");c.width=600;c.height=600;draw(c.getContext("2d"),true);end({title:t("Твоя петриківка"),text:t("Шаблон «{p}». Мазків: {n}.",{p:TPL[tpl][0],n:strokes.length}),card:t("Моя петриківка"),sub:`${t("Намальована в грі «Петриківка»")}`,draw:(x,w,h)=>x.drawImage(c,0,0,w,h)})}
function load(i){tpl=i;strokes=[];guides=TPL[i][1]().map(g=>({...g,done:false}));const fc=guides[0].c;tools();hud();draw(ctx)}
function tools(){$("tools").innerHTML=TPL.map((t,i)=>`<button type="button" class="g-chip" data-t="${i}" aria-pressed="${i===tpl}">${t[0]}</button>`).join("")+"<br style='flex-basis:100%'>"+PAL.map(p=>`<button type="button" class="g-sw" data-c="${p}" style="background:${p}" aria-pressed="${p===col}" aria-label="${t("Колір")}"></button>`).join("")+`<button type="button" class="g-btn g-btn--ghost" id="pk-undo">${t("Скасувати")}</button><button type="button" class="g-btn" id="pk-fin">${t("Готово")}</button>`;
 $("tools").querySelectorAll("[data-t]").forEach(b=>b.onclick=()=>load(+b.dataset.t));$("tools").querySelectorAll(".g-sw").forEach(b=>b.onclick=()=>{col=b.dataset.c;tools()});
 document.getElementById("pk-undo").onclick=()=>{const s=strokes.pop();if(!s)return;const g=guides.find(g=>g.done&&(s.dot?g.dot&&g.dot===s.dot:!g.dot&&Math.hypot(s.pts[0][0]-g.p0[0],s.pts[0][1]-g.p0[1])<34));if(g)g.done=false;hud();draw(ctx)};document.getElementById("pk-fin").onclick=fin}
$("hint").textContent=t("Червона крапка - звідки почати мазок. Кружечки - ягідки: просто торкнись. Можна малювати й поза підказками.");
const GAME={slug:"petrykivka",start(){},restart(){load(tpl)}};load(0);
