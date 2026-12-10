// «Розмальовка»: справжні частини сорочки з генератора, сорочка - shirt.svg з «Нитки»
const DATA=JSON.parse(document.getElementById("g-data").textContent);let SHIRT="";

const {ctx,pos,snd,toast,nums,end,$}=VD;const el=id=>document.getElementById(id);
const PAL=["#C23B2E","#1d1916","#2a4f8a","#2a6d35","#d9a628","#7a3b8f","#e07a2e","#f6f2ea"];
const PARTS=[["p",t("Пазуха")],["u",t("Рукав")],["c",t("Манжет і поділ")]];
let set=0,part="p",col=PAL[0],paint,comps,hist=[],busy=false;
// зони: однакові кольори, з'єднані хоч кутом
function label(tp){const g=tp.g,id=g.map(r=>[...r].map(()=>-1));let n=0;for(let y=0;y<tp.h;y++)for(let x=0;x<tp.w;x++)if(g[y][x]!=="."&&id[y][x]<0){const k=g[y][x],st=[[y,x]];while(st.length){const[a,b]=st.pop();if(a<0||b<0||a>=tp.h||b>=tp.w||g[a][b]!==k||id[a][b]>=0)continue;id[a][b]=n;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)if(dx||dy)st.push([a+dy,b+dx])}n++}return{id,n}}
function load(){const d=DATA[set];comps={};paint={};for(const[k]of PARTS){comps[k]=label(d[k]);paint[k]={}}hist=[];draw();shirt();hud()}
function hud(){let done=0,all=0;for(const[k]of PARTS){all+=comps[k].n;done+=Object.keys(paint[k]).length}nums([[done+"/"+all,t("зафарбовано")]])}
function geom(){const tp=DATA[set][part],s=Math.floor(Math.min(560/tp.w,560/tp.h));return{tp,s,ox:(600-tp.w*s)/2,oy:(600-tp.h*s)/2}}
function draw(){const{tp,s,ox,oy}=geom(),{id}=comps[part];ctx.fillStyle="#efe8dc";ctx.fillRect(0,0,600,600);
 for(let y=0;y<tp.h;y++)for(let x=0;x<tp.w;x++){const px=ox+x*s,py=oy+y*s;if(tp.g[y][x]==="."){ctx.strokeStyle="rgba(120,100,80,.12)";ctx.lineWidth=1;ctx.strokeRect(px+.5,py+.5,s-1,s-1);continue}
  ctx.fillStyle=paint[part][id[y][x]]||"#fff";ctx.fillRect(px,py,s,s);ctx.strokeStyle="#5b524a";ctx.lineWidth=Math.max(1,s/12);ctx.strokeRect(px+.5,py+.5,s-1,s-1)}}
function cellAt(e){const[px,py]=pos(e),{tp,s,ox,oy}=geom(),x=Math.floor((px-ox)/s),y=Math.floor((py-oy)/s);return x>=0&&y>=0&&x<tp.w&&y<tp.h&&tp.g[y][x]!=="."?comps[part].id[y][x]:-1}
let down=false,lastC=-1;
function fill(c){if(c<0||c===lastC)return;lastC=c;if(paint[part][c]===col)return;paint[part][c]=col;snd.tap();draw();hud();clearTimeout(busy);busy=setTimeout(shirt,120)}
VD.cv.addEventListener("pointerdown",e=>{hist.push(JSON.stringify(paint));down=true;lastC=-1;VD.cv.setPointerCapture(e.pointerId);fill(cellAt(e))});
VD.cv.addEventListener("pointermove",e=>{if(down)fill(cellAt(e))});addEventListener("pointerup",()=>down=false);
// плитка частини для сорочки: розмальоване - кольором, порожнє - світлим
function tile(k,rot,print){const tp=DATA[set][k],{id}=comps[k],ts=12,tw=rot?tp.h:tp.w,th=rot?tp.w:tp.h,c=document.createElement("canvas");c.width=tw*ts;c.height=th*ts;const g=c.getContext("2d");
 for(let y=0;y<tp.h;y++)for(let x=0;x<tp.w;x++){if(tp.g[y][x]===".")continue;const[u,v]=rot?[y,x]:[x,y];if(print){g.fillStyle="#fff";g.fillRect(u*ts,v*ts,ts,ts);g.strokeStyle="#333";g.lineWidth=1.5;g.strokeRect(u*ts+.75,v*ts+.75,ts-1.5,ts-1.5)}else{g.fillStyle=paint[k][id[y][x]]||"#ddd5c8";g.fillRect(u*ts+1,v*ts+1,ts-2,ts-2)}}return[c.toDataURL(),tw,th]}
const C=5;function band(id,[img,cw,ch],x,y,w,h,vert){const k=Math.min(C,(vert?w:h)/(vert?cw:ch)),tw=cw*k,th=ch*k,px=vert?x+(w-tw)/2:x,py=vert?y:y+(h-th)/2;
 return{def:`<pattern id="${id}" x="${px}" y="${py}" width="${tw}" height="${th}" patternUnits="userSpaceOnUse"><image href="${img}" width="${tw}" height="${th}"/></pattern>`,el:`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#${id})"/>`}}
function shirtSvg(print){if(!SHIRT)return"";const P=tile("p",false,print),UH=tile("u",false,print),UV=tile("u",true,print),CH=tile("c",false,print),AX=223.5;
 const b=[band("b1",P,AX-32.4-12,64,24,222,1),band("b2",P,AX+32.4-12,64,24,222,1),band("b3",CH,AX-99,383,198,20,0)],sl=[band("s1",UH,-10,28,90,20,0),band("s2",UV,17,64,24,232,1)],cf=[band("c1",CH,5,328,50,16,0)];
 return SHIRT.replace("</defs>",[...b,...sl,...cf].map(z=>z.def).join("")+"</defs>").replace("@@BODY@@",b.map(z=>z.el).join("")).replaceAll("@@SLEEVE@@",sl.map(z=>z.el).join("")).replaceAll("@@CUFF@@",cf.map(z=>z.el).join("")).replaceAll("@@FLAP@@","")}
function shirt(){el("rz-shirt").innerHTML=shirtSvg()}
fetch(document.querySelector("[data-shirt]").dataset.shirt).then(r=>r.text()).then(x=>{SHIRT=x;shirt()}).catch(()=>{});
function chips(){el("rz-parts").innerHTML=PARTS.map(([k,n])=>`<button type="button" class="g-chip" data-p="${k}" aria-pressed="${k===part}">${n}</button>`).join("");el("rz-parts").querySelectorAll("[data-p]").forEach(b=>b.onclick=()=>{part=b.dataset.p;chips();draw()})}
$("tools").innerHTML=PAL.map((p,i)=>`<button type="button" class="g-sw" data-c="${p}" style="background:${p}" aria-pressed="${i==0}" aria-label="${t("Колір")}"></button>`).join("")+
 `<button type="button" class="g-btn g-btn--ghost" id="rz-undo">${t("Скасувати")}</button><button type="button" class="g-btn g-btn--ghost" id="rz-orig">${t("Як у генератора")}</button><button type="button" class="g-btn g-btn--ghost" id="rz-new">${t("Новий візерунок")}</button><button type="button" class="g-btn g-btn--ghost" id="rz-print">${t("Роздрукувати")}</button><button type="button" class="g-btn" id="rz-done">${t("Готово")}</button>`;
$("tools").querySelectorAll(".g-sw").forEach(b=>b.onclick=()=>{col=b.dataset.c;$("tools").querySelectorAll(".g-sw").forEach(x=>x.setAttribute("aria-pressed",String(x===b)))});
el("rz-undo").onclick=()=>{if(hist.length){paint=JSON.parse(hist.pop());draw();shirt();hud()}};
el("rz-orig").onclick=()=>{hist.push(JSON.stringify(paint));const tp=DATA[set][part],{id,n}=comps[part];for(let y=0;y<tp.h;y++)for(let x=0;x<tp.w;x++)if(tp.g[y][x]!==".")paint[part][id[y][x]]=tp.pal[+tp.g[y][x]];draw();shirt();hud();toast(t("Так цю частину розфарбував генератор"))};
el("rz-new").onclick=()=>{set=(set+1)%DATA.length;load();snd.good();toast(t("Новий візерунок"))};
el("rz-print").onclick=async()=>{const W=1240,H=1754,c=document.createElement("canvas");c.width=W;c.height=H;const g=c.getContext("2d");g.fillStyle="#fff";g.fillRect(0,0,W,H);
 if(document.fonts)await document.fonts.ready;g.fillStyle="#1C1815";g.font="700 54px Unbounded, sans-serif";g.fillText(t("Розмальовка: вишиванка"),90,130);g.fillStyle="#555";g.font="28px 'PT Serif', serif";g.fillText(t("Візерунок з генератора VyshyvankaDaily: {r}.",{r:DATA[set].r}),90,180);
 const im=new Image();im.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(shirtSvg(true).replace("<svg ",'<svg width="902" height="876" '));await im.decode().catch(()=>{});g.drawImage(im,(W-902)/2,220,902,876);
 g.fillStyle="#1C1815";g.font="600 26px Unbounded, sans-serif";g.fillText(t("Частини візерунка великим планом"),90,1170);
 let ox=90;for(const[k,n]of PARTS){const tp=DATA[set][k],box=330,s2=Math.min(box/tp.w,380/tp.h);g.fillStyle="#555";g.font="24px 'PT Serif', serif";g.fillText(n,ox,1215);
  for(let y=0;y<tp.h;y++)for(let x=0;x<tp.w;x++)if(tp.g[y][x]!=="."){g.strokeStyle="#333";g.lineWidth=1.2;g.strokeRect(ox+x*s2,1235+y*s2,s2,s2)}ox+=370}
 g.fillStyle="#C23B2E";g.fillRect(90,1660,1060,3);g.fillStyle="#1C1815";g.font="600 26px Unbounded, sans-serif";g.fillText("vyshyvankadaily.live/games/rozmalovka",90,1705);
 VD.pdf(c,"vyshyvankadaily-rozmalovka.pdf")};
el("rz-done").onclick=async()=>{const im=new Image();im.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(shirtSvg().replace("<svg ",'<svg width="902" height="876" '));await im.decode().catch(()=>{});
 end({title:t("Твоя вишиванка"),text:t("Візерунок з генератора VyshyvankaDaily: {r}.",{r:DATA[set].r}),h:584,card:t("Моя вишиванка"),sub:t("Розмальована в грі «Розмальовка»"),draw:(x,w,h)=>{x.fillStyle="#efe8dc";x.fillRect(0,0,w,h);x.drawImage(im,15,0,570,554)}})};
$("hint").textContent=t("Сорочка повторює кожну частину по колу. Рукави фарбуються разом.");
const GAME={slug:"rozmalovka",start(){},restart(){load()}};chips();load();
