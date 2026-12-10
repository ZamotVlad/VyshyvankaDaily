const {ctx,snd,toast,nums,end,$}=VD;
const N=12,R=160,CX=300,CY=300;
// лише квіти: мак, волошка, ромашка, барвінок, мальва
const FL=[{c:"#C23B2E",m:"#1d1916",p:6,n:t("мак")},{c:"#3b6fb6",m:"#1f3d73",p:8,n:t("волошка"),thin:1},{c:"#f6f2ea",m:"#e8b93c",p:10,n:t("ромашка"),thin:1},{c:"#6d4fa3",m:"#f6f2ea",p:5,n:t("барвінок")},{c:"#e58aa6",m:"#b8436a",p:5,n:t("мальва")}];
let slots,ang,target,falls,miss,run=false,spawnT=0,last=0,done=false;
function reset(){slots=new Array(N).fill(null);ang=target=0;falls=[];miss=0;run=true;done=false;spawnT=600;hud()}
function hud(){nums([[`${slots.filter(v=>v!==null).length}/${N}`,t("квітів")],[miss,t("відскочило")]])}
const topSlot=()=>((Math.round(-target/(2*Math.PI/N))%N)+N)%N;
function turn(d){if(!run)return;target+=d*2*Math.PI/N;snd.tap()}
function flower(x,px,py,f,s){x.save();x.translate(px,py);const F=FL[f];x.fillStyle=F.c;for(let i=0;i<F.p;i++){x.rotate(2*Math.PI/F.p);x.beginPath();x.ellipse(0,-11*s,(F.thin?4.2:7.5)*s,11*s,0,0,7);x.fill()}
 x.fillStyle=F.m;x.beginPath();x.arc(0,0,(F.thin?5:6)*s,0,7);x.fill();x.restore()}
function leaves(x){x.strokeStyle="#3f5f2a";x.lineWidth=16;x.beginPath();x.arc(CX,CY,R,0,7);x.stroke();
 for(let i=0;i<N*3;i++){const a=i/(N*3)*Math.PI*2+ang;x.fillStyle=i%2?"#6d8f3f":"#557a33";x.save();x.translate(CX+Math.cos(a)*R,CY+Math.sin(a)*R);x.rotate(a+Math.PI/2+(i%2?.5:-.5));x.beginPath();x.ellipse(0,0,13,5,0,0,7);x.fill();x.restore()}}
function ribbons(x){const cols=["#C23B2E","#d9a628","#3b6fb6","#2a6d35","#f6f2ea","#e58aa6"];cols.forEach((c,i)=>{x.strokeStyle=c;x.lineWidth=9;x.lineCap="round";const sx=CX-50+i*20;x.beginPath();x.moveTo(sx,CY+R-6);x.bezierCurveTo(sx-30+i*8,CY+R+70,sx+30-i*6,CY+R+120,sx-40+i*16,592);x.stroke()});
 x.fillStyle="#C23B2E";x.beginPath();x.ellipse(CX-22,CY+R+4,22,12,-.4,0,7);x.ellipse(CX+22,CY+R+4,22,12,.4,0,7);x.fill();x.fillStyle="#8e2c22";x.beginPath();x.arc(CX,CY+R+4,8,0,7);x.fill()}
function scene(x,final){x.fillStyle="#2a2420";x.fillRect(0,0,600,600);if(final)ribbons(x);leaves(x);
 slots.forEach((f,i)=>{const a=-Math.PI/2+i*2*Math.PI/N+ang,px=CX+Math.cos(a)*R,py=CY+Math.sin(a)*R;if(f!==null)flower(x,px,py,f,1.55);else if(!final){x.fillStyle="rgba(239,232,220,.28)";x.beginPath();x.arc(px,py,7,0,7);x.fill()}})}
function loop(t){const dt=Math.min(50,t-last);last=t;ang+=(target-ang)*Math.min(1,dt/90);
 if(run){spawnT-=dt;if(spawnT<=0&&falls.length<2){falls.push({x:CX,y:-20,f:Math.random()*FL.length|0,v:80+slots.filter(v=>v!==null).length*7,b:0});spawnT=1500}
  for(const f of falls){if(f.b){f.y-=f.v*dt/700;f.x+=f.b*dt/5;continue}f.y+=f.v*dt/1000;if(f.y>=CY-R-2){const s=topSlot();if(slots[s]===null&&Math.abs(target-ang)<.2){slots[s]=f.f;f.dead=1;snd.good()}else{f.b=Math.random()<.5?-1:1;miss++;snd.bad()}hud()}}
  falls=falls.filter(f=>!f.dead&&f.y>-40&&f.x>-40&&f.x<640);
  if(slots.every(v=>v!==null)){run=false;falls=[];setTimeout(fin,600)}}
 scene(ctx,!run&&done);for(const f of falls)flower(ctx,f.x,f.y,f.f,1.55);
 if(run){ctx.fillStyle="rgba(232,90,74,.85)";ctx.beginPath();ctx.moveTo(CX,CY-R-24);ctx.lineTo(CX-9,CY-R-40);ctx.lineTo(CX+9,CY-R-40);ctx.fill()}requestAnimationFrame(loop)}
function fin(){done=true;const c=document.createElement("canvas");c.width=600;c.height=600;scene(c.getContext("2d"),true);end({title:t("Твій віночок"),text:miss?t("Квітів, що відскочили: {n}.",{n:miss}):t("Жодна квітка не відскочила!"),card:t("Мій віночок"),sub:t("Сплетений у грі «Віночок»"),draw:(x,w,h)=>x.drawImage(c,0,0,w,h)})}
addEventListener("keydown",e=>{if(e.key==="ArrowLeft"||e.key==="a")turn(-1);if(e.key==="ArrowRight"||e.key==="d")turn(1)});
let sx=null;VD.cv.addEventListener("pointerdown",e=>{sx=e.clientX});VD.cv.addEventListener("pointerup",e=>{if(sx===null)return;const d=e.clientX-sx;if(Math.abs(d)>20)turn(d>0?1:-1);else{const r=VD.cv.getBoundingClientRect();turn(e.clientX-r.left<r.width/2?-1:1)}sx=null});
$("tools").innerHTML=`<button type="button" class="g-btn" id="vn-l" aria-label="${t("Повернути вліво")}">↺</button><button type="button" class="g-btn" id="vn-r" aria-label="${t("Повернути вправо")}">↻</button>`;document.getElementById("vn-l").onclick=()=>turn(-1);document.getElementById("vn-r").onclick=()=>turn(1);
$("hint").textContent=t("Квітка падає на місце під червоним трикутником. Порожні місця позначені крапками.");
const GAME={slug:"vinochok",start(){reset()},restart(){reset()},pause(){run=false},resume(){if(!done&&slots.some(v=>v===null))run=true}};slots=new Array(N).fill(null);ang=target=0;falls=[];miss=0;hud();requestAnimationFrame(loop);
