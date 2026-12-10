const {ctx,pos,snd,toast,nums,end,$}=VD;
// текстура яйця: u - довгота, v - широта
const TW=256,TH=160,EX=300,EY=305,RX=158,RY=212;let col,wax,rot=0,down=null,dyes=0,off=false,sym=true,last=0;
const DYES=[[t("Жовта"),"#e8b93c"],[t("Червона"),"#b8282a"],[t("Чорна"),"#1d1916"]];
const buf=document.createElement("canvas");buf.width=600;buf.height=600;const bx=buf.getContext("2d");const img=bx.createImageData(600,600);
const cache={},rgb=h=>cache[h]||(cache[h]=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)));
// для кожного пікселя яйця наперед: широта й косинус
const map=new Int32Array(600*600).fill(-1),lonA=new Float32Array(600*600),shade=new Float32Array(600*600);
for(let py=EY-RY;py<EY+RY;py++)for(let px=EX-RX;px<EX+RX;px++){const nx=(px-EX)/RX,ny=(py-EY)/RY;if(nx*nx+ny*ny>1)continue;const lat=Math.asin(ny),cl=Math.cos(lat)||1e-3,lon=Math.asin(Math.max(-1,Math.min(1,nx/cl))),i=py*600+px;
 map[i]=Math.min(TH-1,Math.floor((lat/Math.PI+.5)*TH));lonA[i]=lon/(2*Math.PI);shade[i]=.62+.38*Math.sqrt(Math.max(0,1-nx*nx-ny*ny))-.12*ny}
function reset(){col=new Array(TW*TH).fill("#f6f1e7");wax=new Uint8Array(TW*TH);dyes=0;off=false;tools();hud()}
function hud(){nums([[dyes,t("фарбувань")]])}
function brush(u,v){const copies=sym?4:1;for(let k=0;k<copies;k++){const uu0=(u+k*TW/4)%TW;for(let dv=-3;dv<=3;dv++)for(let du=-3;du<=3;du++){if(du*du+dv*dv>9)continue;const uu=((uu0+du)%TW+TW)%TW,vv=v+dv;if(vv<0||vv>=TH)continue;wax[vv*TW+uu]=1}}}
function texAt(px,py){const i=(py|0)*600+(px|0);if(px<0||py<0||px>=600||py>=600||map[i]<0)return null;let u=Math.floor((lonA[i]+rot)*TW)%TW;if(u<0)u+=TW;return[u,map[i]]}
function render(x,final){const d=img.data;for(let i=0;i<600*600;i++){const o=i*4;if(map[i]<0){d[o+3]=0;continue}let u=Math.floor((lonA[i]+rot)*TW)%TW;if(u<0)u+=TW;const t=map[i]*TW+u,c=rgb(col[t]),s=shade[i];
 let r=c[0]*s,g=c[1]*s,b=c[2]*s;if(!off&&!final&&wax[t]){r=r*.3+238*.7*s;g=g*.3+222*.7*s;b=b*.3+168*.7*s}d[o]=r;d[o+1]=g;d[o+2]=b;d[o+3]=255}
 bx.putImageData(img,0,0);x.fillStyle="#3b322b";x.fillRect(0,0,600,600);const gr=x.createRadialGradient(300,300,60,300,300,330);gr.addColorStop(0,"#4a3f36");gr.addColorStop(1,"#2e2620");x.fillStyle=gr;x.fillRect(0,0,600,600);
 x.drawImage(buf,0,0);x.strokeStyle="rgba(239,232,220,.55)";x.lineWidth=2;x.beginPath();x.ellipse(EX,EY,RX,RY,0,0,7);x.stroke()}
function loop(t){const dt=Math.min(50,t-last);last=t;if(!off)rot+=dt*.00022;if(down&&!off){const tt=texAt(...down);if(tt)brush(...tt)}render(ctx,false);
 if(down&&!off){ctx.strokeStyle="#5a3b22";ctx.lineWidth=5;ctx.lineCap="round";ctx.beginPath();ctx.moveTo(down[0],down[1]);ctx.lineTo(down[0]+30,down[1]-70);ctx.stroke()}requestAnimationFrame(loop)}
VD.cv.addEventListener("pointerdown",e=>{if(off)return;down=pos(e);VD.cv.setPointerCapture(e.pointerId)});VD.cv.addEventListener("pointermove",e=>{if(down)down=pos(e)});addEventListener("pointerup",()=>down=null);
function dye(i){for(let k=0;k<col.length;k++)if(!wax[k])col[k]=DYES[i][1];dyes++;snd.good();toast(t("{d} фарба: під воском колір лишився",{d:DYES[i][0]}));hud()}
function tools(){$("tools").innerHTML=DYES.map((d,i)=>`<button type="button" class="g-btn g-btn--ghost" data-d="${i}"><span style="display:inline-block;width:14px;height:14px;border-radius:50%;background:${d[1]};margin-right:8px;vertical-align:-2px;box-shadow:0 0 0 1px #EDE6DC"></span>${d[0]}</button>`).join("")+
 `<button type="button" class="g-chip" id="ps-sym" aria-pressed="${sym}">${t("Симетрія ×4")}</button><button type="button" class="g-btn" id="ps-off">${t("Зняти віск")}</button>`;
 $("tools").querySelectorAll("[data-d]").forEach(b=>b.onclick=()=>dye(+b.dataset.d));document.getElementById("ps-sym").onclick=e=>{sym=!sym;e.target.setAttribute("aria-pressed",String(sym))};
 document.getElementById("ps-off").onclick=()=>{if(!dyes){toast(t("Спершу опусти яйце у фарбу"));return}off=true;rot=0;const c=document.createElement("canvas");c.width=600;c.height=600;render(c.getContext("2d"),true);
  setTimeout(()=>end({title:t("Твоя писанка"),text:t("Фарбувань: {n}. Під кожним шаром воску лишився свій колір.",{n:dyes}),card:t("Моя писанка"),sub:t("Розписана воском у грі «Писанка»"),draw:(x,w,h)=>x.drawImage(c,0,0,w,h)}),400)}}
$("hint").textContent=t("Порада: віск на білому - жовта фарба - віск - червона - чорна. Тримай палець на місці, і яйце саме намалює кільце.");
const GAME={slug:"pysanka",start(){},restart(){reset()}};reset();requestAnimationFrame(loop);
