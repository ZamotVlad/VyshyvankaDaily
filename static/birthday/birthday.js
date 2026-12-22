// Знак дня народження: п'яльця, сорочка зі знаком, картки, опитування
(()=>{
const $=id=>document.getElementById(id);
const J=id=>JSON.parse($(id).textContent);
const R=J("bd-regions"),T=J("bd-i18n"),I=J("bd-init");
const W=447,VB="-2 -4 451 438";
// розміри підібрано так, щоб серцевина не торкалася бордюру коміра
const FIT={s:1.75,off:32.4,y0:84.5,fs:1.6,fx:187.9,fy:50.5};
const fmt=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]);
const num=n=>n.toLocaleString(I.lang==="en"?"en-US":"uk-UA");
const dateText=(y,m,d)=>I.lang==="en"?`${d} ${new Date(Date.UTC(y,m-1,d)).toLocaleString("en-US",{month:"long",timeZone:"UTC"})} ${y}`:`${d} ${T.months[m-1]} ${y}`;
const iso=(y,m,d)=>`${y}-${String(m).padStart(2,"0")}-${String(d).padStart(2,"0")}`;
const TOTAL=VDSign.index(2100,12,31)+1;

function xs(X,Y,s,c,w){const p=s*.14;return `<path d="M${(X+s-p).toFixed(2)} ${(Y+p).toFixed(2)}L${(X+p).toFixed(2)} ${(Y+s-p).toFixed(2)}" stroke="${VDSign.sh(c,.72)}" stroke-width="${w}"/><path d="M${(X+p).toFixed(2)} ${(Y+p).toFixed(2)}L${(X+s-p).toFixed(2)} ${(Y+s-p).toFixed(2)}" stroke="${c}" stroke-width="${w}"/>`}
function stitchGrid(g,x0,y0,s){let h="";g.forEach((row,r)=>row.forEach((c,cc)=>{if(c)h+=xs(x0+cc*s,y0+r*s,s,c,s*.38)}));return h}
function crop(g,k){const o=(g.length-k)/2;return g.slice(o,o+k).map(r=>r.slice(o,o+k))}
function overlay(g){
 const n=g.length,{s,off,y0,fs,fx,fy}=FIT;let col="",y=y0;
 for(let i=0;i<5;i++){col+=stitchGrid(g,-n*s/2,y,s);y+=(n+1)*s}
 const c3=g[0].find(c=>c);
 col+=stitchGrid([0,1,2].map(r=>Array.from({length:n},(_,c)=>r===1?(c%2===0?c3:null):c3)),-n*s/2,y,s);
 const mini=stitchGrid(crop(g,9),fx-9*fs/2,fy-9*fs/2,fs);
 return `<g stroke-linecap="round"><g transform="translate(${W/2-off} 0)">${col}</g><g transform="translate(${W/2+off} 0)">${col}</g>${mini}<g transform="translate(${W} 0) scale(-1 1)">${mini}</g></g>`}
function partGrid(g,keep){const c=10;return g.map((row,y)=>row.map((col,x)=>{const a=Math.max(Math.abs(x-c),Math.abs(y-c)),b=Math.min(Math.abs(x-c),Math.abs(y-c));const z=a>=9?4:a<=2?0:b<=2?1:a<=6?2:3;return z===keep?col:null}))}

const sel={d:$("bd-d"),m:$("bd-m"),y:$("bd-y"),r:$("bd-r")};
const days=(y,m)=>new Date(Date.UTC(y,m,0)).getUTCDate();
function fixDays(){const n=days(+sel.y.value,+sel.m.value);if(+sel.d.value>n)sel.d.value=n;[...sel.d.options].forEach(o=>{o.disabled=+o.value>n})}
sel.m.addEventListener("change",fixDays);sel.y.addEventListener("change",fixDays);
const autoReg=(y,m,d)=>{const k=Math.round((Date.UTC(y,m-1,d)-Date.UTC(2026,0,1))/864e5);return((k%R.length)+R.length)%R.length};
const MEAN={1:T.meanRomb,2:T.meanRomb,8:T.meanRomb,0:T.meanKhrest,4:T.meanKhrest,5:T.meanKhrest,6:T.meanZirka};
let cur=null,blob=null;

function setShirt(ri){
 const reg=R[ri];if(!reg)return;cur.reg=reg;sel.r.value=ri;
 $("bd-shirt-img").src=I.shirts+reg[0]+".webp";$("bd-shirt-img").alt=fmt(T.shirtAlt,{region:reg[1]});
 $("bd-shirt-svg").innerHTML=overlay(cur.g);
 const wd=new Date(Date.UTC(cur.y,cur.m-1,cur.d)).getUTCDay();
 $("bd-sub").textContent=fmt(T.regionNote,{weekday:T.weekdays[wd]});
 blob=null;$("bd-card").hidden=true}

function render(y,m,d,anim){
 const p=VDSign.parts(y,m,d),g=VDSign.grid(p),n=VDSign.index(y,m,d)+1;
 cur={y,m,d,p,g};
 const h=$("bd-hoop");h.classList.toggle("go",!!anim);h.innerHTML=VDSign.svg(g,420,null,!!anim);
 h.firstChild.setAttribute("role","img");h.firstChild.setAttribute("aria-label",dateText(y,m,d));
 setShirt(autoReg(y,m,d));
 $("bd-kicker").textContent=fmt(T.kicker,{n:num(n),total:num(TOTAL)});
 $("bd-title").textContent=dateText(y,m,d);
 const b=[];
 if(m===5&&y>=2006){const f=new Date(Date.UTC(y,4,1)).getUTCDay();if(d===1+((4-f+7)%7)+14)b.push(T.dayVyshyvanka)}
 if(m===8&&d===24&&y>=1991)b.push(y===1991?T.dayIndependence1991:T.dayIndependence);
 $("bd-badges").innerHTML="";b.forEach(t=>{const s=document.createElement("span");s.className="bd-badge";s.textContent=t;$("bd-badges").append(s)});
 const [ci,ri,di,fi,pi]=p,ks=[...new Set([...VDSign.PAIRS[pi],VDSign.THIRD[pi]])];
 const items=[
  [0,7,fmt(T.partCenter,{name:T.center[ci]}),MEAN[ci]||T.txtCenter],
  [1,17,fmt(T.partRays,{name:T.rays[ri]}),T.txtRays],
  [2,13,fmt(T.partDiag,{name:T.diag[di]}),T.txtDiag],
  [3,17,fmt(T.partFrame,{name:T.frame[fi]}),fi===0?T.txtFrameNone:T.txtFrame],
  [4,21,T.partMedal,T.txtMedal]];
 const ul=$("bd-parts");ul.innerHTML="";
 items.forEach(([z,k,t,txt])=>{const li=document.createElement("li");li.innerHTML=`<span class="mini">${VDSign.svg(crop(partGrid(g,z),k),56)}</span><span><b></b><p></p></span>`;li.querySelector("b").textContent=t;li.querySelector("p").textContent=txt;ul.append(li)});
 const sw=$("bd-sw");sw.innerHTML="";ks.forEach(k=>{const i=document.createElement("i");i.style.setProperty("--c",VDSign.T[k]);i.textContent=T.threads[k];sw.append(i)});
 $("bd-msg").textContent="";
}

$("bd-form").addEventListener("submit",e=>{
 e.preventDefault();const y=+sel.y.value,m=+sel.m.value,d=+sel.d.value;
 render(y,m,d,true);
 try{history.replaceState(null,"",I.path+iso(y,m,d)+"/")}catch(_){}
 $("bd-res").scrollIntoView({behavior:"smooth",block:"start"})});
sel.r.addEventListener("change",()=>setShirt(+sel.r.value));

const link=()=>`https://${T.site}${I.path}${iso(cur.y,cur.m,cur.d)}/`;
$("bd-copy").addEventListener("click",async()=>{try{await navigator.clipboard.writeText(link());$("bd-msg").textContent=T.copied}catch(_){$("bd-msg").textContent=T.copyFail+" "+link()}});

$("bd-scheme").addEventListener("click",()=>{const pal=[...new Set(cur.g.flat().filter(Boolean))];
 try{sessionStorage.setItem("vd-scheme-import",JSON.stringify({title:dateText(cur.y,cur.m,cur.d),palette:pal,grid:cur.g.map(r=>r.map(c=>c?pal.indexOf(c):-1))}));location.href=I.schemes+"#import"}catch(_){$("bd-msg").textContent=T.noStore}});

function loadImg(src){return new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=src})}
async function card(w,h){
 if(document.fonts)await document.fonts.ready;
 const c=document.createElement("canvas");c.width=w;c.height=h;const x=c.getContext("2d");
 x.fillStyle="#1C1815";x.fillRect(0,0,w,h);
 x.fillStyle="rgba(237,230,220,.045)";for(let i=0;i<w;i+=14)for(let j=0;j<h;j+=14)x.fillRect(i,j,2,2);
 const story=h>w,name=$("bd-gift").value.trim(),cx=w/2,when=dateText(cur.y,cur.m,cur.d);x.textAlign="center";
 const R0=story?w*.25:w*.23,cy=story?h*.3:h*.46;
 x.fillStyle="#e85a4a";x.font=`500 ${w*.026}px Unbounded, sans-serif`;x.fillText(name?T.cardKickerGift:T.cardKicker,cx,story?h*.06:h*.075);
 let fs=w*.062;x.font=`800 ${fs}px Unbounded, sans-serif`;const head=name||when;while(x.measureText(head).width>w*.86&&fs>20){fs-=2;x.font=`800 ${fs}px Unbounded, sans-serif`}
 x.fillStyle="#EDE6DC";x.fillText(head,cx,story?h*.1:h*.135);
 const gr=x.createRadialGradient(cx-R0*.4,cy-R0*.5,10,cx,cy,R0*1.15);gr.addColorStop(0,"#c49a66");gr.addColorStop(1,"#6a4524");
 x.fillStyle="rgba(0,0,0,.45)";x.beginPath();x.arc(cx,cy+18,R0*1.12,0,7);x.fill();
 x.fillStyle="#9a7444";x.fillRect(cx-R0*.12,cy-R0*1.2,R0*.24,R0*.16);
 x.fillStyle=gr;x.beginPath();x.arc(cx,cy,R0*1.12,0,7);x.fill();
 x.fillStyle="#F3EEE6";x.beginPath();x.arc(cx,cy,R0,0,7);x.fill();
 const hs=await loadImg("data:image/svg+xml;charset=utf-8,"+encodeURIComponent(VDSign.svg(cur.g,800,null)));
 if(hs){const S=R0*1.46;x.save();x.beginPath();x.arc(cx,cy,R0,0,7);x.clip();x.drawImage(hs,cx-S/2,cy-S/2,S,S);x.restore()}
 let ty=cy+R0*1.12+(story?w*.085:w*.07);
 if(name){x.fillStyle="#EDE6DC";x.font=`700 ${w*.045}px Unbounded, sans-serif`;x.fillText(when,cx,ty);ty+=w*.055}
 x.fillStyle="#E3DACE";x.font=`400 ${w*.034}px "VD Serif", serif`;x.fillText(fmt(T.cardNumber,{n:num(VDSign.index(cur.y,cur.m,cur.d)+1),total:num(TOTAL)}),cx,ty);
 ty+=w*.045;x.fillStyle="#CFC4B6";x.font=`400 ${w*.028}px "VD Serif", serif`;x.fillText(T.cardUnique,cx,ty);
 if(story){ty+=w*.045;x.fillText(fmt(T.cardRegion,{region:cur.reg[1]}),cx,ty);
  const im=$("bd-shirt-img"),ov=await loadImg("data:image/svg+xml;charset=utf-8,"+encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${VB}" width="820" height="797">${overlay(cur.g)}</svg>`));
  if(im.complete&&im.naturalWidth){const sw=w*.58,sh=sw*im.naturalHeight/im.naturalWidth,sy=ty+w*.035;x.drawImage(im,cx-sw/2,sy,sw,sh);if(ov)x.drawImage(ov,cx-sw/2,sy,sw,sh)}}
 const ly=story?h-w*.155:h-w*.13,uy=story?h-w*.08:h-w*.07;
 x.fillStyle="#C23B2E";for(let i=w*.08;i<w*.92;i+=22)x.fillRect(i,ly,12,5);
 x.fillStyle="#EDE6DC";x.font=`700 ${w*.034}px Unbounded, sans-serif`;x.fillText(T.site+I.path.replace(/\/$/,""),cx,uy);
 return new Promise(r=>c.toBlob(r,"image/png"))}
async function showCard(w,h){
 blob=await card(w,h);if(!blob)return;
 const url=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(blob)});
 $("bd-card-img").src=url;$("bd-dl").href=url;$("bd-dl").setAttribute("download",`${T.file}-${iso(cur.y,cur.m,cur.d)}.png`);
 $("bd-card").classList.toggle("is-square",w===h);$("bd-card-msg").textContent="";$("bd-card").hidden=false;$("bd-msg").textContent="";$("bd-card").scrollIntoView({behavior:"smooth",block:"nearest"})}
$("bd-story").addEventListener("click",()=>showCard(1080,1920));
$("bd-square").addEventListener("click",()=>showCard(1080,1080));
$("bd-imgcopy").addEventListener("click",async()=>{try{await navigator.clipboard.write([new ClipboardItem({"image/png":blob})]);$("bd-card-msg").textContent=T.imgCopied}catch(_){$("bd-card-msg").textContent=T.imgCopyFail}});
$("bd-gift").addEventListener("input",()=>{$("bd-card").hidden=true});

// опитування: голос раз з браузера
const poll=$("bd-poll"),KEY="vd-bday-poll";
const done=v=>{poll.querySelector(".bd-poll__a").hidden=true;poll.querySelector(".bd-poll__q").textContent=v==="yes"?T.pollYes:T.pollNo;poll.querySelector(".bd-poll__n").hidden=true};
try{const v=localStorage.getItem(KEY);if(v)done(v)}catch(_){}
poll.addEventListener("submit",e=>{
 e.preventDefault();const v=(e.submitter&&e.submitter.value)||"yes";
 const fd=new FormData(poll);fd.set("answer",v);
 fetch(poll.action,{method:"POST",body:fd,credentials:"same-origin"}).catch(()=>{});
 try{localStorage.setItem(KEY,v)}catch(_){}
 done(v)});

fixDays();render(I.y,I.m,I.d,false);
})();
