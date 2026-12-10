const {ctx,snd,toast,nums,end,rnd,$}=VD;
// рушник ткеться рядами: узор щоразу новий; влучив у світлу зону - рядок рівний, ні - зсувається
const COLS=33,ROWS=30,C=16,X0=(600-COLS*C)/2,Y0=(600-ROWS*C)/2;
let pat,woven,sx,dir,speed,zone,good,run=false,flash=0,PC;
const PALS=[["#f4efe6","#C23B2E","#1d1916"],["#f4efe6","#C23B2E","#2a4f8a"],["#f4efe6","#1d1916","#C23B2E"],["#f4efe6","#2a6d35","#C23B2E"]];
function makePat(){const r=rnd(Date.now()%1e6);PC=PALS[r()*PALS.length|0];const n=9,c=4,MET=[(a,b)=>a+b,(a,b)=>Math.max(a,b),(a,b)=>Math.min(a,b)*2+Math.max(a,b)],m1=MET[r()*3|0],m2=MET[r()*2|0],R1=2+(r()*2|0);
 const t=[];for(let y=0;y<n;y++){t.push([]);for(let x=0;x<n;x++){const a=Math.abs(x-c),b=Math.abs(y-c);const d1=m1(a,b),d2=m2(a,b);t[y].push(d1===R1+1||d1===R1+3?1:d2<=R1-1?2:(a===0||b===0)&&d1<=R1+2?2:(a===c&&b===c)?1:0)}}
 const gap=r()<.5?1:0,band=r()<.6;pat=[];for(let y=0;y<ROWS;y++){pat.push([]);const yy=y%(n+1+gap);for(let x=0;x<COLS;x++){const xx=(x+((y/(n+1+gap)|0)%2?Math.floor(n/2):0))%(n+gap);let v=yy<n&&xx<n?t[yy][xx]:0;if(band&&(yy===n))v=1;pat[y].push(v)}}}
function reset(){makePat();woven=[];sx=0;dir=1;speed=.55;good=0;run=true;newZone();hud()}
function newZone(){const w=.16+.08*Math.random();const a=Math.random()*(1-w);zone=[a,a+w]}
function hud(){nums([[`${woven.length}/${ROWS}`,t("рядів")],[woven.length?Math.round(good/woven.length*100)+"%":"-",t("рівно")]])}
function tap(){if(!run)return;const inZ=sx>=zone[0]&&sx<=zone[1];const off=inZ?0:(Math.random()<.5?-1:1)*(1+(Math.random()*2|0));if(inZ){good++;snd.note([0,2,4,7,9,12][woven.length%6]+12,.22,.09)}else snd.bad();
 woven.push(off);flash=1;speed=Math.min(1.1,speed+.012);newZone();hud();if(woven.length>=ROWS){run=false;setTimeout(done,500)}}
function cloth(x,show){x.fillStyle="#2a2420";x.fillRect(0,0,600,600);x.fillStyle="#e9e1d4";x.fillRect(X0-8,Y0-6,COLS*C+16,ROWS*C+12);
 for(let i=0;i<=COLS;i++){x.fillStyle="rgba(120,100,80,.18)";x.fillRect(X0+i*C,0,1,600)}
 woven.forEach((off,y)=>{const ry=Y0+(ROWS-1-y)*C;for(let c=0;c<COLS;c++){const k=pat[y][((c-off)%COLS+COLS)%COLS];x.fillStyle=PC[k];x.fillRect(X0+c*C,ry,C,C-1);if(k){x.fillStyle="rgba(255,255,255,.12)";x.fillRect(X0+c*C,ry,C,3)}}});
 if(show&&run){const ry=Y0+(ROWS-1-woven.length)*C;x.fillStyle="rgba(232,197,110,.45)";x.fillRect(X0+zone[0]*COLS*C,ry-3,(zone[1]-zone[0])*COLS*C,C+6);
  x.globalAlpha=.25;for(let c=0;c<COLS;c++){const k=pat[woven.length][c];if(k){x.fillStyle=PC[k];x.fillRect(X0+c*C,ry,C,C-1)}}x.globalAlpha=1;
  const px=X0+sx*COLS*C;x.fillStyle="#8b5a2b";x.beginPath();x.ellipse(px,ry+C/2,28,8,0,0,7);x.fill();x.fillStyle="#d9a628";x.fillRect(px-4,ry+C/2-3,8,6);
  if(flash>0){x.fillStyle=`rgba(255,255,255,${flash*.5})`;x.fillRect(X0,ry+C,COLS*C,C)}}}
let last=0;function loop(t){const dt=Math.min(50,t-last);last=t;if(run){sx+=dir*speed*dt/1000;if(sx>1){sx=1;dir=-1}if(sx<0){sx=0;dir=1}}flash=Math.max(0,flash-dt/250);cloth(ctx,true);requestAnimationFrame(loop)}
function done(){const c=document.createElement("canvas");c.width=600;c.height=600;cloth(c.getContext("2d"),false);end({title:t("Твій рушник"),text:t("Рівних рядів: {a} з {b}. Узор щоразу новий.",{a:good,b:ROWS}),card:t("Мій рушник"),sub:t("Витканий у грі «Верстат»"),draw:(x,w,h)=>x.drawImage(c,0,0,w,h)})}
VD.cv.addEventListener("pointerdown",tap);addEventListener("keydown",e=>{if(e.code==="Space"){e.preventDefault();tap()}});
$("tools").innerHTML=`<button type="button" class="g-btn" id="vs-tap">${t("Ткати")}</button>`;document.getElementById("vs-tap").onclick=tap;
$("hint").textContent=t("Торкнись, коли човник у жовтій зоні, - рядок ляже рівно. Промах зсуває рядок, як у живому ручному ткацтві.");
const GAME={slug:"verstat",start(){reset()},restart(){reset()},pause(){run=false},resume(){if(woven.length<ROWS)run=true}};makePat();woven=[];sx=0;dir=1;zone=[0,0];good=0;hud();requestAnimationFrame(loop);
