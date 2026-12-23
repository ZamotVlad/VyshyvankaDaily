const {ctx,pos,snd,toast,nums,end,$}=VD;
const HOOKS=[-3,-2,-1,1,2,3],BX=300,BY=190,SP=72,LV=5;let lvl=0,hung,tray,drag=null,tilt=0,style=0,solved=false,sel=null,foc=-1;
function gen(n){for(let t=0;t<800;t++){const ps=HOOKS.slice().sort(()=>Math.random()-.5),pcs=[];let tq=0;for(let i=0;i<n-1;i++){const w=1+(Math.random()*3|0);pcs.push([ps[i],w]);tq+=ps[i]*w}
 const fit=[];for(const p of ps.slice(n-1))for(let w=1;w<=3;w++)if(p*w===-tq)fit.push([p,w]);if(!fit.length)continue;pcs.push(fit[Math.random()*fit.length|0]);
 const k=Math.max(1,Math.floor(n/2));return[pcs.slice(0,k),pcs.slice(k).map(p=>p[1]).sort(()=>Math.random()-.5)]}return[[[-1,1]],[1]]}
function load(){const[f,r]=gen(2+lvl);hung={};f.forEach(([p,w])=>hung[p]={w,fixed:true});tray=r.map(w=>({w}));style=Math.random()*3|0;solved=false;sel=null;foc=-1;hud()}
const torque=()=>Object.entries(hung).reduce((s,[p,o])=>s+p*o.w,0);
function hud(){nums([[`${lvl+1}/${LV}`,t("рівень")],[torque()===0?t("рівно"):t("криво"),t("павук")]])}
// три види солом'яних павучків
function spider(x,px,py,w,ghost,st=style){const s=12+w*7;x.save();x.translate(px,py);x.strokeStyle=ghost?"rgba(232,197,110,.55)":"#e8c56e";x.lineWidth=2.4;x.lineJoin="round";x.beginPath();
 if(st===0){x.moveTo(0,-s);x.lineTo(s*.8,0);x.lineTo(0,s);x.lineTo(-s*.8,0);x.closePath();x.moveTo(0,-s);x.lineTo(0,s);x.moveTo(-s*.8,0);x.lineTo(s*.8,0);x.moveTo(0,-s);x.lineTo(s*.3,0);x.lineTo(0,s)}
 else if(st===1){x.moveTo(0,-s*1.1);x.lineTo(s*.75,0);x.lineTo(-s*.75,0);x.closePath();x.moveTo(-s*.75,0);x.lineTo(0,s*.6);x.lineTo(s*.75,0);x.moveTo(0,-s*1.1);x.lineTo(0,s*.6)}
 else{for(let k=0;k<6;k++){const a=k*Math.PI/3,b=(k+1)*Math.PI/3;x.moveTo(Math.cos(a)*s*.8,Math.sin(a)*s*.8);x.lineTo(Math.cos(b)*s*.8,Math.sin(b)*s*.8);x.moveTo(0,0);x.lineTo(Math.cos(a)*s*.8,Math.sin(a)*s*.8)}}
 x.stroke();x.fillStyle="#C23B2E";x.beginPath();x.arc(0,st===1?s*.6:s*(st===2?.8:1),3.5,0,7);x.fill();
 x.fillStyle="#EDE6DC";x.font="600 14px Unbounded,sans-serif";x.textAlign="center";x.fillText(w,0,-s-(st===1?10:7));x.restore()}
function draw(x,final){x.fillStyle="#2a2420";x.fillRect(0,0,600,600);x.strokeStyle="#b49a5e";x.lineWidth=2;x.beginPath();x.moveTo(BX,0);x.lineTo(BX,BY-34);x.stroke();spider(x,BX,BY-34,4,false,(style+1)%3);
 x.save();x.translate(BX,BY);x.rotate(tilt);x.strokeStyle="#e8c56e";x.lineWidth=5;x.lineCap="round";x.beginPath();x.moveTo(-SP*3.35,0);x.lineTo(SP*3.35,0);x.stroke();
 for(const p of HOOKS){x.fillStyle="#8b6b3a";x.beginPath();x.arc(p*SP,0,5,0,7);x.fill();if(!final&&sel&&!hung[p]){x.strokeStyle="#E85A4A";x.lineWidth=2.5;x.beginPath();x.arc(p*SP,0,13,0,7);x.stroke()}if(!final&&ring()===p){x.strokeStyle="#EDE6DC";x.lineWidth=3;x.beginPath();x.arc(p*SP,0,20,0,7);x.stroke()}const o=hung[p];
  if(o){x.strokeStyle="#b49a5e";x.lineWidth=1.5;x.beginPath();x.moveTo(p*SP,0);x.lineTo(p*SP,62);x.stroke();x.save();x.translate(p*SP,92);x.rotate(-tilt);spider(x,0,0,o.w);if(o.fixed&&!final){x.fillStyle="#a69b8d";x.font="12px Georgia";x.textAlign="center";x.fillText(t("закріплений"),0,56)}x.restore()}
  else if(!final){x.fillStyle="#a69b8d";x.font="13px Georgia";x.textAlign="center";x.fillText(Math.abs(p),p*SP,24)}}x.restore();
 if(!final){x.fillStyle="#241f1b";x.fillRect(0,462,600,138);x.fillStyle="#a69b8d";x.font="14px Georgia";x.textAlign="left";x.fillText(tray.length?sel?t("Тепер торкнись гачка:"):t("Перетягни або торкнись павучка:"):t("Усі павучки на гачках"),20,481);tray.forEach((t,i)=>{if(t===sel||ring()==="t"+i){x.strokeStyle=t===sel?"#E85A4A":"#EDE6DC";x.lineWidth=3;x.strokeRect(80+i*110-46,490,92,106)}if(t!==drag?.t)spider(x,80+i*110,547,t.w)});if(drag)spider(x,drag.x,drag.y,drag.t.w,true)}}
let last=0;function loop(t){const dt=Math.min(50,t-last);last=t;const want=Math.max(-.32,Math.min(.32,torque()*.028));tilt+=(want-tilt)*dt/260;draw(ctx,false);requestAnimationFrame(loop)}
VD.cv.addEventListener("pointerdown",e=>{if(solved)return;const[x,y]=pos(e);if(y>470){const i=Math.round((x-80)/110);if(tray[i]){drag={t:tray[i],x,y,x0:x,y0:y};VD.cv.setPointerCapture(e.pointerId)}return}
 const p=Math.round((x-BX)/SP);if(!HOOKS.includes(p)||y<BY-60)return;if(sel&&!hung[p])put(p,sel);else if(y>BY+30&&y<BY+160)take(p)});
function put(p,o){if(!HOOKS.includes(p)||hung[p]||!tray.includes(o))return;hung[p]={w:o.w};tray.splice(tray.indexOf(o),1);sel=null;snd.tap();hud();check()}
function take(p){const o=hung[p];if(!o||o.fixed)return;tray.push({w:o.w});delete hung[p];snd.tap();hud()}
// клавіатура: стрілки обирають павучка чи гачок, Enter - взяти, повісити, зняти
function stops(){const free=HOOKS.filter(p=>!hung[p]),own=HOOKS.filter(p=>hung[p]&&!hung[p].fixed);return sel?free:[...tray.map((_,i)=>"t"+i),...own]}
function ring(){return document.activeElement===VD.cv&&foc>=0?stops()[foc]:null}
VD.cv.tabIndex=0;VD.cv.addEventListener("keydown",e=>{if(solved)return;const s=stops();if(!s.length)return;
 if(e.key==="ArrowRight"||e.key==="ArrowDown")foc=(foc+1)%s.length;else if(e.key==="ArrowLeft"||e.key==="ArrowUp")foc=(foc<=0?s.length:foc)-1;
 else if(e.key==="Escape"&&sel){sel=null;foc=0}
 else if(e.key==="Enter"||e.key===" "){const c=s[Math.max(0,foc)];foc=0;if(sel)put(c,sel);else if(typeof c==="string"){sel=tray[+c.slice(1)];snd.tap()}else take(c)}else return;e.preventDefault()});
VD.cv.addEventListener("pointermove",e=>{if(drag){const[x,y]=pos(e);drag.x=x;drag.y=y}});
VD.cv.addEventListener("pointerup",()=>{if(!drag)return;const d=drag;drag=null;foc=-1;if(Math.hypot(d.x-d.x0,d.y-d.y0)<12){sel=sel===d.t?null:d.t;snd.tap();return}if(d.y<460)put(Math.round((d.x-BX)/SP),d.t)});
function check(){if(tray.length)return;if(torque()){toast(t("Ще хилиться - переставляй"));return}solved=true;snd.good();toast(t("Рівно!"));
 if(lvl<LV-1)setTimeout(()=>{lvl++;load()},1000);else setTimeout(()=>{const c=document.createElement("canvas");c.width=600;c.height=600;draw(c.getContext("2d"),true);end({title:t("Твій павук висить рівно"),text:t("Пройдено рівнів: {n}. «Ще раз» - нові павуки й нові задачки.",{n:LV}),card:t("Мій павук"),sub:t("Зібраний у грі «Павук»"),draw:(x,w,h)=>x.drawImage(c,0,0,w,h)})},1000)}
$("tools").innerHTML=`<button type="button" class="g-btn g-btn--ghost" id="pv-rst">${t("Інша задачка")}</button>`;document.getElementById("pv-rst").onclick=load;
$("hint").textContent=t("Число над павучком - його вага. Вага × відстань зліва має дорівнювати тому самому справа. Торкнись свого павучка на гачку, щоб зняти.");
const GAME={slug:"pavuk",start(){},restart(){lvl=0;load()}};load();requestAnimationFrame(loop);
