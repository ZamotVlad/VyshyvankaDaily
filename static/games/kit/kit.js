// Спільна оболонка ігор: звук, стартова панель, фінальний лист, «Поділитися», переклади й PDF
const T=JSON.parse(document.getElementById("g-i18n").textContent);
const t=(s,o)=>(T[s]||s).replace(/\{(\w+)\}/g,(m,k)=>(o&&k in o?o[k]:m));
const VD=(()=>{const $=id=>document.getElementById("g-"+id);const root=document.querySelector("[data-game]");const cv=$("cv"),ctx=cv.getContext("2d"),W=600,H=600;
const d=Math.min(2,devicePixelRatio||1);cv.width=W*d;cv.height=H*d;ctx.setTransform(d,0,0,d,0,0);
const pos=e=>{const r=cv.getBoundingClientRect();return[(e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height]};
// звук: тихий пентатонічний фон, події - короткі ноти; стан - у sessionStorage
let ac=null,master=null,on=true,amb=0;try{on=sessionStorage.getItem("vd-snd")!=="0"}catch(e){}
const PENT=[0,2,4,7,9,12,14,16];
function note(semi,dur=.35,vol=.12,type="triangle",when=0){if(!ac||!on)return;const tm=ac.currentTime+when,o=ac.createOscillator(),g=ac.createGain();o.type=type;o.frequency.value=262*Math.pow(2,semi/12);g.gain.setValueAtTime(0,tm);g.gain.linearRampToValueAtTime(vol,tm+.02);g.gain.exponentialRampToValueAtTime(.0008,tm+dur);o.connect(g).connect(master);o.start(tm);o.stop(tm+dur+.05)}
const snd={tap:()=>note(PENT[Math.random()*5|0]+12,.18,.07),good:()=>{note(12,.25,.08);note(16,.3,.07,"triangle",.08);note(19,.4,.06,"triangle",.16)},bad:()=>note(-5,.3,.07,"sine"),end:()=>[0,4,7,12,16].forEach((s,i)=>note(s+12,.6,.07,"triangle",i*.12)),note};
function audio(){try{ac=ac||new (window.AudioContext||window.webkitAudioContext)();if(!master){master=ac.createGain();master.gain.value=0;master.connect(ac.destination);master.gain.linearRampToValueAtTime(on?.7:0,ac.currentTime+5)}
 clearInterval(amb);amb=setInterval(()=>{if(Math.random()<.6)note(PENT[Math.random()*PENT.length|0]-12,2.2,.035,"sine")},1400)}catch(e){}}
function paintSnd(){const b=$("snd");b.setAttribute("aria-pressed",String(!on));b.setAttribute("aria-label",on?T._sndOff:T._sndOn);b.querySelector(".on").style.display=on?"":"none";b.querySelector(".off").style.display=on?"none":""}
$("snd").onclick=()=>{on=!on;try{sessionStorage.setItem("vd-snd",on?"1":"0")}catch(e){}paintSnd();if(master)master.gain.value=on?.7:0};paintSnd();
// старт і «Як грати»
let started=false;$("go").onclick=()=>{$("start").hidden=true;audio();if(!started){started=true;GAME.start()}else GAME.resume&&GAME.resume()};
$("help").onclick=()=>{$("go").textContent=T._resume;$("start").hidden=false;GAME.pause&&GAME.pause()};
function toast(s){const e=$("toast");e.textContent=s;e.classList.add("on");clearTimeout(e._t);e._t=setTimeout(()=>e.classList.remove("on"),1800)}
function nums(list){$("nums").innerHTML=list.map(([v,l])=>`<div><span>${v}</span><small>${l}</small></div>`).join("")}
// фінал: результат, «Ще раз», «Поділитися» (картка лише на запит)
let res=null,blob=null,url="";
function end(o){res=o;blob=null;snd.end();$("rTitle").textContent=o.title;$("rText").textContent=o.text||"";const c=$("res");c.width=600;c.height=o.h||600;const x=c.getContext("2d");x.fillStyle="#211b16";x.fillRect(0,0,600,c.height);o.draw(x,600,c.height);
 $("shareBox").hidden=true;$("share").hidden=false;$("sheet").hidden=false}
async function card(){const c=document.createElement("canvas");c.width=1080;c.height=1350;const g=c.getContext("2d");g.fillStyle="#1C1815";g.fillRect(0,0,1080,1350);
 if(document.fonts)await document.fonts.ready;g.fillStyle="#EDE6DC";g.font="700 64px Unbounded, sans-serif";g.fillText(res.card,80,150);
 g.fillStyle="#b6aa9c";g.font="36px 'VD Serif', serif";g.fillText(res.sub,80,210);
 const im=$("res"),k=Math.min(920/im.width,900/im.height),w=im.width*k,h=im.height*k;g.drawImage(im,80+(920-w)/2,270+(900-h)/2,w,h);
 const u=root.dataset.cardUrl;let fs=40;g.font=`700 ${fs}px Unbounded, sans-serif`;while(g.measureText(u).width>920&&fs>20){fs-=2;g.font=`700 ${fs}px Unbounded, sans-serif`}
 g.fillStyle="#C23B2E";g.fillRect(80,1220,920,4);g.fillStyle="#EDE6DC";g.fillText(u,80,1290);return new Promise(r=>c.toBlob(r,"image/png"))}
$("share").onclick=async()=>{blob=blob||await card();url=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(blob)});
 $("cardImg").src=url;$("dl").href=url;$("shareNote").textContent="";$("shareBox").hidden=false;$("share").hidden=true;$("shareBox").scrollIntoView({behavior:"smooth",block:"nearest"})};
$("copy").onclick=async()=>{try{await navigator.clipboard.write([new ClipboardItem({"image/png":blob})]);$("shareNote").textContent=T._copied}catch(e){$("shareNote").textContent=T._copyFail}};
$("again").onclick=()=>{$("sheet").hidden=true;GAME.restart()};$("close").onclick=()=>{$("sheet").hidden=true};
// один аркуш A4 у PDF: канвас -> JPEG -> мінімальний PDF
async function pdf(c,name){const jpg=await new Promise(r=>c.toBlob(b=>b.arrayBuffer().then(a=>r(new Uint8Array(a))),"image/jpeg",.9));
 const enc=new TextEncoder(),parts=[],offs=[];let len=0;const put=v=>{const b=typeof v==="string"?enc.encode(v):v;parts.push(b);len+=b.length};const obj=(n,f)=>{offs[n]=len;put(`${n} 0 obj\n`);f();put("\nendobj\n")};
 put("%PDF-1.4\n");obj(1,()=>put("<< /Type /Catalog /Pages 2 0 R >>"));obj(2,()=>put("<< /Type /Pages /Kids [3 0 R] /Count 1 >>"));
 obj(3,()=>put("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /XObject << /I0 5 0 R >> >> /Contents 4 0 R >>"));
 const cs="q 595.28 0 0 841.89 0 0 cm /I0 Do Q";obj(4,()=>put(`<< /Length ${cs.length} >>\nstream\n${cs}\nendstream`));
 obj(5,()=>{put(`<< /Type /XObject /Subtype /Image /Width ${c.width} /Height ${c.height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpg.length} >>\nstream\n`);put(jpg);put("\nendstream")});
 const x=len;put("xref\n0 6\n0000000000 65535 f \n");for(let n=1;n<6;n++)put(String(offs[n]).padStart(10,"0")+" 00000 n \n");put(`trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${x}\n%%EOF`);
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob(parts,{type:"application/pdf"}));a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),4000)}
const rnd=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let x=Math.imul(s^s>>>15,1|s);x=x+Math.imul(x^x>>>7,61|x)^x;return((x^x>>>14)>>>0)/4294967296};
return{cv,ctx,pos,snd,toast,nums,end,rnd,pdf,$}})();
