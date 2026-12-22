// Ім'я у вишиванці: літери -> мотиви, стрічка, сорочка, картка, передача в «Схеми»
(()=>{
const $=id=>document.getElementById(id),J=id=>JSON.parse($(id).textContent);
const T=J("nm-i18n"),I=J("nm-init"),A=J("nm-abc-data"),C=VDSign.T,W=447,VB="-2 -4 451 438";
const PAIRS=[["red","black","gold"],["black","red","gold"],["bordo","gold","green"],["blue","red","gold"],["green","red","gold"],["black","gold","red"]];
const fmt=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]);
const num=n=>n.toLocaleString(I.lang==="en"?"en-US":"uk-UA");
const orb={};let q=0;for(let a=0;a<4;a++)for(let b=0;b<=a;b++)orb[a+","+b]=q++;
const known=c=>A.letters.includes(c)||c in A.latin;
const mask=c=>A.masks[A.letters.indexOf(A.latin[c]||c)];
let pair=0,shape="square",cur=null,blob=null;

function motif(ch,c,c3){const m=mask(ch),g=[];for(let y=-3;y<4;y++){const r=[];for(let x=-3;x<4;x++){const X=Math.abs(x),Y=Math.abs(y);r.push(m>>orb[Math.max(X,Y)+","+Math.min(X,Y)]&1?(x===0&&y===0?c3:c):null)}g.push(r)}return g}
function rhomb(c,c3){const g=[];for(let y=-7;y<=7;y++){const r=[];for(let x=-7;x<=7;x++){const s=Math.abs(x)+Math.abs(y);r.push(s===7||s===4?c:s===0||s===2?c3:null)}g.push(r)}return g}
const blank=(w,h)=>Array.from({length:h},()=>Array(w).fill(null));
const put=(G,g,x,y)=>g.forEach((r,j)=>r.forEach((c,i)=>{if(c)G[y+j][x+i]=c}));
function crosses(g,x0,y0,s){let h="";g.forEach((r,y)=>r.forEach((c,x)=>{if(!c)return;const X=x0+x*s,Y=y0+y*s,a=s*.14,b=s*.86;h+=`<path d="M${(X+b).toFixed(2)} ${(Y+a).toFixed(2)}L${(X+a).toFixed(2)} ${(Y+b).toFixed(2)}" stroke="${VDSign.sh(c,.72)}" stroke-width="${(s*.32).toFixed(2)}"/><path d="M${(X+a).toFixed(2)} ${(Y+a).toFixed(2)}L${(X+b).toFixed(2)} ${(Y+b).toFixed(2)}" stroke="${c}" stroke-width="${(s*.32).toFixed(2)}"/>`}));return h}
function svg(g,label,linen="#F3EEE6"){const w=g[0].length*10+20,h=g.length*10+20,e=document.createElement("i");e.textContent=label||"";const l=e.innerHTML.replace(/"/g,"&quot;");
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 ${w} ${h}" width="${w}" height="${h}" ${label?`role="img" aria-label="${l}"`:'aria-hidden="true"'}><rect x="-10" y="-10" width="${w}" height="${h}" fill="${linen}"/><g stroke-linecap="round">${crosses(g,0,0,10)}</g></svg>`}

function sign(v){const m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(v||"");if(!m||+m[1]<1900||+m[1]>2100)return null;return VDSign.grid(VDSign.parts(+m[1],+m[2],+m[3]))}

// стрічка: у центрі знак дати або ромб, ім'я розходиться від середини до країв
function band(ls,S,[c1,c2,c3]){
 const mid=S||rhomb(c1,c3),cw=mid.length,H=29,w=cw+2*(ls.length*10+2)+2,G=blank(w,H),m=(w-1)/2;
 for(let x=0;x<w;x++){const d=Math.abs(x-m);G[0][x]=G[H-1][x]=c1;if(d%4===0){G[1][x]=G[H-2][x]=c1;G[2][x]=G[H-3][x]=c2}else if(d%4===2)G[1][x]=G[H-2][x]=c3}
 put(G,mid,m-(cw-1)/2,(H-cw)/2);
 ls.forEach((ch,i)=>{const o=(cw-1)/2+3+i*10,g=motif(ch,i%2?c2:c1,c3);put(G,g,m+o,11);put(G,g,m-o-6,11);
  for(const s of[1,-1])for(const y of[6,22]){const x=m+s*(o+3);G[y][x]=c3;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]])G[y+b][x+a]=i%2?c1:c2}});
 return G}
// квадрат: літери розходяться кільцями від середини, кожна повторена на всі сторони
function square(ls,S,[c1,c2,c3]){
 const from=S?2:0,orbits=k=>{const o=[];for(let a=from;a<=k;a++)for(let b=0;b<=a;b++)o.push([a,b]);return o};
 let k=Math.max(1,from);while(orbits(k).length<ls.length)k++;
 const n=(2*k+1)*8-1+8,G=blank(n,n),m=(n-1)/2,e=n-1;
 for(let i=0;i<n;i++){const d=Math.abs(i-m);for(const[x,y]of[[i,0],[i,e],[0,i],[e,i]])G[y][x]=c1;if(i>1&&i<e-1&&d%2===0)for(const[x,y]of[[i,2],[i,e-2],[2,i],[e-2,i]])G[y][x]=d%4===0?c2:c3}
 orbits(k).forEach(([a,b],i)=>{
  const dot=blank(7,7);[[3,3],[2,3],[4,3],[3,2],[3,4]].forEach(([x,y],j)=>{dot[y][x]=j?c3:c1});
  const g=i<ls.length?motif(ls[i],i%2?c2:c1,c3):dot;
  for(const[x,y]of[[a,b],[b,a]])for(const s of[1,-1])for(const t of[1,-1])put(G,g,m+s*x*8-3,m+t*y*8-3)});
 if(S)put(G,S,m-10,m-10);
 return G}
// сорочка: дві смуги на пазусі, на комірі - серцевина знака або перша літера
function overlay(ls,S,[c1,c2,c3]){
 const col=blank(15,73);for(let y=0;y<73;y+=2)col[y][0]=col[y][14]=c3;
 for(let i=0;i<8;i++)put(col,motif(ls[i%ls.length],i%2?c2:c1,c3),4,1+i*9);
 const s=2.45,strip=crosses(col,-7.5*s,84.5,s),mg=S?S.slice(6,15).map(r=>r.slice(6,15)):motif(ls[0],c1,c3),k=mg.length;
 const mini=crosses(mg,187.9-k*.8,50.5-k*.8,1.6);
 return `<g stroke-linecap="round"><g transform="translate(${W/2-32.4} 0)">${strip}</g><g transform="translate(${W/2+32.4} 0)">${strip}</g>${mini}<g transform="translate(${W} 0) scale(-1 1)">${mini}</g></g>`}

function tile(ch,g){const li=document.createElement("li");li.innerHTML=svg(g,fmt(T.letterAlt,{l:ch}));const b=document.createElement("b");b.textContent=ch;li.append(b);return li}
function render(){
 const raw=[...$("nm-name").value.toUpperCase()],ls=raw.filter(known).slice(0,A.max),odd=raw.some(c=>!known(c)&&!/[\s'’ʼ\-.]/.test(c));
 $("nm-err").textContent=!ls.length?T.empty:odd?T.odd:"";
 if(!ls.length)return;
 const cs=PAIRS[pair].map(k=>C[k]),S=sign($("nm-date").value),G=(shape==="band"?band:square)(ls,S,cs),word=ls.join("");
 cur={ls,word,G,S,cs};
 $("nm-band").innerHTML=svg(G,fmt(T.bandAlt,{name:word}));
 $("nm-band").scrollLeft=($("nm-band").scrollWidth-$("nm-band").clientWidth)/2;
 $("nm-svg").innerHTML=overlay(ls,S,cs);
 $("nm-dec").replaceChildren(...ls.map((c,i)=>tile(c,motif(c,i%2?cs[1]:cs[0],cs[2]))));
 $("nm-info").textContent=fmt(T.info,{w:G[0].length,h:G.length,n:num(G.flat().filter(Boolean).length),cw:Math.round(G[0].length/5.5),ch:Math.round(G.length/5.5)});
 $("nm-stage").classList.toggle("is-band",shape==="band");$("nm-order").textContent=shape==="band"?T.orderBand:S?T.orderSign:T.orderSquare;
 blob=null;$("nm-card").hidden=true;$("nm-msg").textContent=""}

$("nm-threads").replaceChildren(...PAIRS.map((p,i)=>{const b=document.createElement("button");b.type="button";b.style.background=`linear-gradient(135deg,${C[p[0]]} 50%,${C[p[1]]} 50%)`;b.setAttribute("aria-label",p.slice(0,2).map(k=>T.threads[k]).join(", "));b.setAttribute("aria-pressed",i===0);
 b.addEventListener("click",()=>{pair=i;[...$("nm-threads").children].forEach((x,j)=>x.setAttribute("aria-pressed",j===i));render()});return b}));
$("nm-abc").replaceChildren(...[...A.letters].map(c=>{const li=tile(c,motif(c,C.red,C.gold)),lat=Object.keys(A.latin).find(k=>A.latin[k]===c);if(lat){const s=document.createElement("small");s.textContent=lat;li.append(s)}return li}));
function setShape(v){shape=v;document.querySelectorAll("[data-shape]").forEach(b=>b.setAttribute("aria-pressed",b.dataset.shape===v))}
document.querySelectorAll("[data-shape]").forEach(b=>b.addEventListener("click",()=>{setShape(b.dataset.shape);render()}));
document.querySelectorAll("[data-try]").forEach(b=>b.addEventListener("click",()=>{$("nm-name").value=b.textContent;render()}));
$("nm-form").addEventListener("submit",e=>{e.preventDefault();render()});
$("nm-name").addEventListener("input",render);$("nm-date").addEventListener("input",render);
$("nm-r").addEventListener("change",()=>{const o=$("nm-r").selectedOptions[0];$("nm-img").src=I.shirts+o.value+".webp";$("nm-img").alt=fmt(T.shirtAlt,{region:o.textContent});$("nm-card").hidden=true});

// ім'я лише у фрагменті адреси: сервер його не бачить
const link=()=>`https://${T.site}${I.path}#${encodeURIComponent(cur.word)}${cur.S?"."+$("nm-date").value:""}${shape==="band"?"~":""}`;
$("nm-copy").addEventListener("click",async()=>{try{await navigator.clipboard.writeText(link());$("nm-msg").textContent=T.copied}catch(_){$("nm-msg").textContent=T.copyFail+" "+link()}});
$("nm-scheme").addEventListener("click",()=>{
 const pal=[...new Set(cur.G.flat().filter(Boolean))];
 try{sessionStorage.setItem("vd-scheme-import",JSON.stringify({title:cur.word,palette:pal,grid:cur.G.map(r=>r.map(c=>c?pal.indexOf(c):-1))}));location.href=I.schemes+"#import"}catch(_){$("nm-msg").textContent=T.noStore}});

const loadImg=src=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=src});
const svgImg=s=>loadImg("data:image/svg+xml;charset=utf-8,"+encodeURIComponent(s));
async function card(){
 if(document.fonts)await document.fonts.ready;
 const w=1080,h=1350,c=document.createElement("canvas"),x=c.getContext("2d"),cx=w/2;c.width=w;c.height=h;
 x.fillStyle="#1C1815";x.fillRect(0,0,w,h);x.fillStyle="rgba(237,230,220,.045)";for(let i=0;i<w;i+=14)for(let j=0;j<h;j+=14)x.fillRect(i,j,2,2);
 x.textAlign="center";x.fillStyle="#e85a4a";x.font="500 27px Unbounded, sans-serif";x.fillText(T.cardKicker,cx,84);
 const name=cur.ls[0]+cur.word.slice(1).toLowerCase();let fs=84;x.fillStyle="#EDE6DC";x.font=`800 ${fs}px Unbounded, sans-serif`;while(x.measureText(name).width>w*.86&&fs>24){fs-=2;x.font=`800 ${fs}px Unbounded, sans-serif`}x.fillText(name,cx,178);
 const bi=await svgImg(svg(cur.G,"")),sq=cur.G.length===cur.G[0].length,bw=sq?500:w-96,bh=bw*(cur.G.length*10+20)/(cur.G[0].length*10+20);if(bi)x.drawImage(bi,cx-bw/2,226,bw,bh);
 const im=$("nm-img"),ov=await svgImg(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${VB}" width="820" height="797">${overlay(cur.ls,cur.S,cur.cs)}</svg>`),sy=226+bh+24,sh=Math.min(h-170-sy,860),sw=sh*820/797;
 if(im.complete&&im.naturalWidth){x.drawImage(im,cx-sw/2,sy,sw,sh);if(ov)x.drawImage(ov,cx-sw/2,sy,sw,sh)}
 x.fillStyle="#C23B2E";for(let i=86;i<w-86;i+=22)x.fillRect(i,h-128,12,5);
 x.fillStyle="#EDE6DC";x.font="700 36px Unbounded, sans-serif";x.fillText(T.site+I.path.replace(/\/$/,""),cx,h-62);
 return new Promise(r=>c.toBlob(r,"image/png"))}
$("nm-pic").addEventListener("click",async()=>{
 blob=await card();if(!blob)return;
 const url=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(blob)});
 $("nm-card-img").src=url;$("nm-dl").href=url;$("nm-dl").setAttribute("download",T.file+".png");$("nm-card-msg").textContent="";$("nm-card").hidden=false;$("nm-card").scrollIntoView({behavior:"smooth",block:"nearest"})});
$("nm-imgcopy").addEventListener("click",async()=>{try{await navigator.clipboard.write([new ClipboardItem({"image/png":blob})]);$("nm-card-msg").textContent=T.imgCopied}catch(_){$("nm-card-msg").textContent=T.imgCopyFail}});

function fromHash(){let s="";try{s=decodeURIComponent(location.hash.slice(1))}catch(_){}
 const m=/^([^.~]{1,40})(?:\.(\d{4}-\d\d-\d\d))?(~)?$/.exec(s);
 if(m&&[...m[1].toUpperCase()].some(known)){$("nm-name").value=m[1].slice(0,20);$("nm-date").value=m[2]||"";setShape(m[3]?"band":"square")}}
window.addEventListener("hashchange",()=>{fromHash();render()});
fromHash();render();
})();
