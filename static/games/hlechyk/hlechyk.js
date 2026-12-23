const {ctx,pos,snd,toast,nums,end,$}=VD;
const N=44,BASE=500;let r,H,stage=0,drag=null,glaze=0,orn=0;
const GLAZE=[[t("Теракота"),["#7a3a22","#c86a3e","#e08a58","#b25a33","#6a301c"],"#1d1916"],[t("Чорнодимлена"),["#141110","#3a332e","#5a514a","#2e2824","#0d0b0a"],"#d9a628"],[t("Біла поливна"),["#bfb5a6","#efe8dc","#fbf8f2","#e2d9cb","#b0a594"],"#2a4f8a"]];
function reset(){r=Array.from({length:N},(_,i)=>95-i*.5);H=150;stage=0;glaze=0;orn=0;tools();hud()}
function hud(){nums([[stage?t("готово"):t("ліпимо"),""]])}
const smooth=(i,v)=>{for(let k=-6;k<=6;k++){const j=i+k;if(j<0||j>=N)continue;const w=Math.exp(-k*k/10)*.35;r[j]=Math.max(22,Math.min(185,r[j]*(1-w)+v*w))}};
const prof=i=>BASE-i/(N-1)*H;
function ornament(x,L,R){let m=8;for(let i=8;i<N-6;i++)if(r[i]>r[m])m=i;const y=prof(m),w=r[m],c=GLAZE[glaze][2];x.save();x.beginPath();L.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));for(let i=N-1;i>=0;i--)x.lineTo(...R[i]);x.clip();x.fillStyle=c;x.strokeStyle=c;
 x.fillRect(300-w,y-18,w*2,3);x.fillRect(300-w,y+16,w*2,3);const n=13;for(let k=-n;k<=n;k++){const t=k/(n+1),cx=300+Math.sin(t*Math.PI/2)*w,sc=Math.cos(t*Math.PI/2);if(sc<.15)continue;
  if(orn===0){x.beginPath();x.moveTo(cx,y-11);x.lineTo(cx+7*sc,y);x.lineTo(cx,y+11);x.lineTo(cx-7*sc,y);x.fill()}
  else if(orn===1){x.lineWidth=2.5;x.beginPath();x.moveTo(cx-6*sc,y-10);x.lineTo(cx+6*sc,y+10);x.moveTo(cx+6*sc,y-10);x.lineTo(cx-6*sc,y+10);x.stroke()}
  else{x.lineWidth=2.5;x.beginPath();x.moveTo(cx-8*sc,y+8);x.quadraticCurveTo(cx,y-14,cx+8*sc,y+8);x.stroke();x.beginPath();x.arc(cx,y+2,2.5,0,7);x.fill()}}x.restore()}
function draw(x,t,final){x.fillStyle="#2a2420";x.fillRect(0,0,600,600);
 x.fillStyle="#3a2f28";x.beginPath();x.ellipse(300,BASE+16,220,34,0,0,7);x.fill();x.fillStyle="#4a3c32";x.beginPath();x.ellipse(300,BASE+10,200,28,0,0,7);x.fill();
 if(!final&&!stage){x.fillStyle="#7a6553";for(let k=0;k<10;k++){const a=t/260+k*Math.PI/5;x.beginPath();x.arc(300+Math.cos(a)*185,BASE+10+Math.sin(a)*25,4,0,7);x.fill()}}
 const L=[],R=[];for(let i=0;i<N;i++){L.push([300-r[i],prof(i)]);R.push([300+r[i],prof(i)])}
 const pal=stage?GLAZE[glaze][1]:["#5d4636","#9c7d63","#b9977b","#8d6f57","#4f3a2c"],g=x.createLinearGradient(100,0,500,0);pal.forEach((c,i)=>g.addColorStop(i/4,c));
 x.fillStyle=g;x.beginPath();x.moveTo(...L[0]);L.forEach(q=>x.lineTo(...q));for(let i=N-1;i>=0;i--)x.lineTo(...R[i]);x.closePath();x.fill();
 x.fillStyle="rgba(0,0,0,.35)";x.beginPath();x.ellipse(300,prof(N-1),r[N-1],8,0,0,7);x.fill();
 if(!stage){x.strokeStyle="rgba(255,255,255,.09)";x.lineWidth=1.2;const sh=(t/60)%4;for(let i=2;i<N;i+=4){x.beginPath();x.ellipse(300,prof(i)+sh,r[i],3,0,0,Math.PI);x.stroke()}
  if(drag){x.fillStyle="rgba(232,90,74,.8)";x.beginPath();x.arc(...drag,9,0,7);x.fill()}}else ornament(x,L,R)}
function loop(t){if(drag&&!stage){const[x,y]=drag;if(y<prof(N-1)-6)H=Math.max(80,Math.min(380,BASE-y));else{const i=Math.round((BASE-y)/H*(N-1));if(i>=0&&i<N)smooth(i,Math.abs(x-300))}}draw(ctx,t,false);if(!stage)cursor();requestAnimationFrame(loop)}
VD.cv.addEventListener("pointerdown",e=>{if(stage)return;drag=pos(e);VD.cv.setPointerCapture(e.pointerId);snd.tap()});VD.cv.addEventListener("pointermove",e=>{if(drag)drag=pos(e)});addEventListener("pointerup",()=>drag=null);
const cursor=VD.pen(p=>{if(!stage)drag=p},395,420);
function tools(){const el=$("tools");if(!stage){el.innerHTML=`<button type="button" class="g-btn" id="hl-fire">${t("Випалити")}</button><button type="button" class="g-btn g-btn--ghost" id="hl-new">${t("Нова глина")}</button>`;document.getElementById("hl-fire").onclick=()=>{stage=1;snd.good();toast(t("Обери поливу й орнамент"));tools();hud()};document.getElementById("hl-new").onclick=reset;return}
 el.innerHTML=GLAZE.map((g,i)=>`<button type="button" class="g-chip" data-g="${i}" aria-pressed="${i===glaze}">${g[0]}</button>`).join("")+[t("Ромби"),t("Хрестики"),t("Хвилі")].map((n,i)=>`<button type="button" class="g-chip" data-o="${i}" aria-pressed="${i===orn}">${n}</button>`).join("")+`<button type="button" class="g-btn" id="hl-done">${t("Готово")}</button>`;
 el.querySelectorAll("[data-g]").forEach(b=>b.onclick=()=>{glaze=+b.dataset.g;tools()});el.querySelectorAll("[data-o]").forEach(b=>b.onclick=()=>{orn=+b.dataset.o;tools()});
 document.getElementById("hl-done").onclick=()=>{const c=document.createElement("canvas");c.width=600;c.height=600;draw(c.getContext("2d"),0,true);end({title:t("Твій глечик"),text:t("Полива: {g}. Форму такого глечика ніхто не повторить.",{g:GLAZE[glaze][0].toLowerCase()}),card:t("Мій глечик"),sub:t("Виліплений у грі «Глечик»"),draw:(x,w,h)=>x.drawImage(c,0,0,w,h)})}}
$("hint").textContent=t("Тягни пальцем по боку глини: ближче до центру - вужче, далі - ширше. Над верхом - витягуєш угору.");
const GAME={slug:"hlechyk",start(){},restart(){reset()}};reset();requestAnimationFrame(loop);
