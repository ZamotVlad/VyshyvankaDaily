const {ctx,pos,snd,toast,nums,end,rnd,$}=VD;
// гердан: світлі кружечки - візерунок; бісеринка завжди комусь пасує
const CL=6,RW=12,B=40,X0=(600-CL*B)/2-70,Y0=56;const PAL=["#C23B2E","#f2ede4","#1d1916","#2a4f8a","#d9a628"];
let target,stack,cur,timer,limit,ok,miss,run=false,last=0,flash=[];
function mkTarget(){const r=rnd(Date.now()%1e6),cs=[0,1,2,3,4].sort(()=>r()-.5).slice(0,3),t=[];const motif=[[0,1,2],[1,2,1],[2,1,0],[1,0,1]];
 for(let y=0;y<RW;y++){const m=motif[(y+((r()*4)|0)*0)%4],row=[];for(let c=0;c<3;c++){const v=(m[c]+(y>>2))%3;row.push(cs[v])}t.push([...row,...row.slice().reverse()])}return t}
function reset(){target=mkTarget();stack=Array.from({length:CL},()=>[]);ok=0;miss=0;limit=5200;run=true;next();hud()}
const fits=c=>stack[c].length<RW&&target[stack[c].length][c]===cur;
function next(){const need=[];for(let c=0;c<CL;c++)if(stack[c].length<RW)need.push(target[stack[c].length][c]);if(!need.length)return;cur=need[Math.random()*need.length|0];timer=limit}
function hud(){nums([[`${Math.min(...stack.map(s=>s.length))}/${RW}`,t("рядів")],[ok,t("влучно")]])}
function drop(c,auto){if(!run)return;if(stack[c].length>=RW)return;const good=fits(c);stack[c].push(cur);if(good&&!auto){ok++;snd.note([0,2,4,7,9,12][c],.22,.09)}else if(!good){miss++;snd.bad();toast(t("Не той колір - візерунок трохи змінився"))}else snd.tap();
 flash.push({c,t:1});limit=Math.max(2400,limit-60);hud();if(stack.every(s=>s.length>=RW)){run=false;setTimeout(fin,500);return}next()}
function bead(x,px,py,c,s=1,a=1){x.globalAlpha=a;const g=x.createRadialGradient(px-4*s,py-5*s,2,px,py,15*s);g.addColorStop(0,"rgba(255,255,255,.55)");g.addColorStop(.25,PAL[c]);g.addColorStop(1,PAL[c]);x.fillStyle=g;x.beginPath();x.arc(px,py,15*s,0,7);x.fill();x.globalAlpha=1}
function drawG(x,final){x.fillStyle="#2a2420";x.fillRect(0,-40,600,720);const ox=final?(600-CL*B)/2:X0;
 // нитки: вертикальні основи й горизонтальні проходи, згори - зав'язки
 const top=Math.min(...stack.map(s=>s.length));x.strokeStyle="rgba(214,200,175,.55)";x.lineWidth=1.4;
 for(let c=0;c<CL;c++){const px=ox+c*B+B/2,h=stack[c].length;if(h){x.beginPath();x.moveTo(px,Y0+RW*B+(final?34:0));x.lineTo(px,Y0+(RW-h)*B+B/2);x.stroke()}}
 for(let r=0;r<top;r++){const py=Y0+(RW-1-r)*B+B/2;x.beginPath();x.moveTo(ox+B/2-(final?18:0),py);x.lineTo(ox+CL*B-B/2+(final?18:0),py);x.stroke()}
 if(final){x.strokeStyle="#C23B2E";x.lineWidth=3;for(const s of[-1,1]){const ex=s<0?ox+B/2-18:ox+CL*B-B/2+18;x.beginPath();x.moveTo(ex,Y0+B/2);x.quadraticCurveTo(ex+s*30,Y0-30,300,Y0-38);x.stroke()}
  for(let c=0;c<CL;c++){const px=ox+c*B+B/2;x.strokeStyle="rgba(214,200,175,.8)";x.lineWidth=1.4;x.beginPath();x.moveTo(px,Y0+RW*B);x.lineTo(px,Y0+RW*B+34);x.stroke();bead(x,px,Y0+RW*B+40,target[RW-1][c],.45)}}
 for(let c=0;c<CL;c++){const top=stack[c].length;if(!final){x.fillStyle=(run&&top<RW&&target[top][c]===cur)?"rgba(232,197,110,.16)":c%2?"#2f2823":"#332b25";x.fillRect(ox+c*B,Y0,B,RW*B)}
  for(let r=0;r<RW;r++){const px=ox+c*B+B/2,py=Y0+(RW-1-r)*B+B/2;if(r<top)bead(x,px,py,stack[c][r]);else if(!final){x.strokeStyle=PAL[target[r][c]];x.globalAlpha=.55;x.lineWidth=2.5;x.beginPath();x.arc(px,py,11,0,7);x.stroke();x.globalAlpha=1}}}
 if(!final&&run){const px=X0+CL*B+90;x.fillStyle="#a69b8d";x.font="14px Georgia";x.textAlign="center";x.fillText(t("Бісеринка"),px,Y0+10);bead(x,px,Y0+60,cur,1.6);
  x.fillStyle="#3a322d";x.fillRect(px-40,Y0+100,80,8);x.fillStyle="#e85a4a";x.fillRect(px-40,Y0+100,80*timer/limit,8);x.fillStyle="#a69b8d";x.font="12px Georgia";x.fillText(t("час"),px,Y0+128)}
 }
function loop(t){const dt=Math.min(50,t-last);last=t;if(run){timer-=dt;if(timer<=0){const c=[...Array(CL).keys()].find(fits);drop(c===undefined?stack.findIndex(s=>s.length<RW):c,true)}}drawG(ctx,false);requestAnimationFrame(loop)}
function fin(){const c=document.createElement("canvas");c.width=600;c.height=680;const g=c.getContext("2d");g.fillStyle="#2a2420";g.fillRect(0,0,600,680);g.translate(0,40);drawG(g,true);end({title:t("Твій гердан"),text:t("Влучно: {a} з {b}. Не той колір: {c}.",{a:ok,b:CL*RW,c:miss}),h:680,card:t("Мій гердан"),sub:t("Нанизаний у грі «Гердан»"),draw:(x,w,h)=>x.drawImage(c,0,0,w,h)})}
VD.cv.addEventListener("pointerdown",e=>{const[x]=pos(e);const c=Math.floor((x-X0)/B);if(c>=0&&c<CL)drop(c)});addEventListener("keydown",e=>{const k=+e.key;if(k>=1&&k<=6)drop(k-1)});
$("tools").innerHTML="";$("hint").textContent=t("Підсвічені колонки - ті, де бісеринка пасує. Не встиг - вона ляже сама, але без очка.");
const GAME={slug:"herdan",start(){reset()},restart(){reset()},pause(){run=false},resume(){if(stack.some(s=>s.length<RW))run=true}};target=mkTarget();stack=Array.from({length:CL},()=>[]);cur=0;timer=limit=5200;ok=miss=0;hud();requestAnimationFrame(loop);
