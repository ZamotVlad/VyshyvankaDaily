// «Нитка»: змійка-нитка вишиває хрестиками, слід дзеркалиться в орнамент
(()=>{
// тиха генеративна музика: пентатоніка ре мажор, м'які «скринькові» ноти над повільними акордами
const Music=(()=>{
  let ctx,master,bus,timer,next=0,beat=0,last=4,on=true,level=1;
  try{on=sessionStorage.getItem("nytka-sound")!=="off"}catch(e){}
  const VOL=.7,BPM=68,SPB=60/BPM;
  const hz=m=>440*Math.pow(2,(m-69)/12);
  const SCALE=[62,64,66,69,71,74,76,78,81];
  const CHORDS=[[50,57,64,66],[47,54,57,62],[43,50,54,59],[45,52,57,64]];
  function init(){
    const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;
    ctx=new AC();master=ctx.createGain();master.gain.value=0;
    const soft=ctx.createBiquadFilter();soft.type="lowpass";soft.frequency.value=2400;soft.Q.value=.3;
    bus=ctx.createGain();bus.connect(soft);soft.connect(master);master.connect(ctx.destination);
    // м'яке відлуння
    const d=ctx.createDelay(1),fb=ctx.createGain(),wet=ctx.createGain(),dl=ctx.createBiquadFilter();
    d.delayTime.value=SPB*1.5;fb.gain.value=.3;wet.gain.value=.28;dl.type="lowpass";dl.frequency.value=1400;
    bus.connect(d);d.connect(dl);dl.connect(fb);fb.connect(d);dl.connect(wet);wet.connect(soft);
    return true;
  }
  function pluck(m,t,v,len=2.4){
    const f=hz(m),g=ctx.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.035);g.gain.exponentialRampToValueAtTime(.0001,t+len);
    for(const [mul,amp] of [[1,1],[2,.12],[3,.03]]){const o=ctx.createOscillator(),a=ctx.createGain();o.type="sine";o.frequency.value=f*mul;a.gain.value=amp;o.connect(a);a.connect(g);o.start(t);o.stop(t+len+.05)}
    g.connect(bus);
  }
  function pad(ch,t,dur){
    const g=ctx.createGain(),lp=ctx.createBiquadFilter();lp.type="lowpass";lp.frequency.value=700;
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.022,t+2.5);g.gain.setValueAtTime(.022,t+dur-1);g.gain.linearRampToValueAtTime(0,t+dur+2);
    for(const m of ch)for(const c of [-5,5]){const o=ctx.createOscillator();o.type="triangle";o.frequency.value=hz(m);o.detune.value=c;o.connect(lp);o.start(t);o.stop(t+dur+2.1)}
    lp.connect(g);g.connect(bus);
  }
  function schedule(){
    while(next<ctx.currentTime+.4){
      const bar=Math.floor(beat/4),pos=beat%4,ch=CHORDS[Math.floor(bar/2)%CHORDS.length];
      if(beat%8===0)pad(ch,next,SPB*8);
      // мелодія: блукає гамою, на сильну долю тяжіє до звуків акорду
      if(Math.random()<(pos===0?.75:.45)){
        let i=Math.max(0,Math.min(SCALE.length-1,last+[-2,-1,-1,1,1,2][Math.floor(Math.random()*6)]));
        if(pos===0){const tones=SCALE.map((m,k)=>[m,k]).filter(([m])=>ch.some(c=>(c-m)%12===0));if(tones.length){const near=tones.sort((a,b)=>Math.abs(a[1]-i)-Math.abs(b[1]-i))[0];i=near[1]}}
        last=i;pluck(SCALE[i],next+(Math.random()-.5)*.02,.05+Math.random()*.025);
        if(Math.random()<.18){const j=Math.max(0,Math.min(SCALE.length-1,i+(Math.random()<.5?-1:1)));pluck(SCALE[j],next+SPB/2,.035);last=j}
      }
      next+=SPB;beat++;
    }
  }
  function fade(to,sec){const t=ctx.currentTime;master.gain.cancelScheduledValues(t);master.gain.setValueAtTime(master.gain.value,t);master.gain.linearRampToValueAtTime(to,t+sec)}
  return{
    start(){ // викликати з кліку: браузер дозволяє звук лише після дії людини
      if(!ctx&&!init())return;
      if(ctx.state==="suspended"&&on)ctx.resume();
      level=1;if(!timer){next=ctx.currentTime+.1;beat=0;timer=setInterval(schedule,60)}
      if(on)fade(VOL,5);
    },
    bead(){if(!ctx||!on)return;const t=ctx.currentTime+.01;pluck(SCALE[Math.min(SCALE.length-1,last+2)]+12,t,.045,1.6)},
    end(){if(!ctx||!on)return;const t=ctx.currentTime+.05;[78,74,71,66].forEach((m,k)=>pluck(m,t+k*.38,.05,2.6));level=.6;fade(VOL*level,3)},
    toggle(){on=!on;try{sessionStorage.setItem("nytka-sound",on?"on":"off")}catch(e){}if(!ctx)return on;if(on){ctx.resume();fade(VOL*level,1.5)}else{fade(0,.4);setTimeout(()=>{if(!on)ctx.suspend()},450)}return on},
    pause(){if(ctx&&on)ctx.suspend()},resume(){if(ctx&&on&&timer)ctx.resume()},
    get on(){return on}
  };
})();

const SETS=[
  ["#B8322A","#7A1F1A","#2B2522","#D0603F"],
  ["#C4472A","#C98F2A","#2F6B4F","#7B3F8C"],
  ["#2E5E9E","#C99A2E","#5B7FB4","#8E6420"],
  ["#8E2433","#3F6B45","#C98B3A","#5A1E28"],
  ["#A3263F","#C9566C","#4A2A3A","#C9764F"],
  ["#1F5C5A","#C2453A","#C98E35","#2B2522"],
  ["#6E4A8E","#C94F6D","#C9962F","#2F4F7A"]
];
const N=21,STEP=6,START_THREAD=40,$=id=>document.getElementById("nytka-"+id);
const root=document.querySelector("[data-nytka]");if(!root)return;
const T=JSON.parse(document.getElementById("nytka-i18n").textContent);
const fill=(s,o)=>s.replace(/\{(\w+)\}/g,(_,k)=>o[k]);
// сорочку тягнемо окремим файлом лише раз, коли гра почалась
let shirtSvg=null;const loadShirt=()=>shirtSvg||(shirtSvg=fetch(root.dataset.shirt).then(r=>r.text()).catch(()=>""));
const cv=$("cv"),cx=cv.getContext("2d"),orn=$("orn"),ox=orn.getContext("2d");
// шар полотна з хрестиками: перемальовуємо лише змінені клітинки
const bg=document.createElement("canvas"),bx=bg.getContext("2d");
let cols,count,left,snake,dir,queue,bead,beadVal,score,speed,timer,state="idle",palette,endAt=0,cardBlob=null,floats=[],raf=0;
const WHITE="#FFFDF7";
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const mix=(a,b,t)=>"rgb("+hex(a).map((v,i)=>Math.round(v+(hex(b)[i]-v)*t)).join(",")+")";
const rnd=n=>Math.floor(Math.random()*n);
function newPalette(){const s=[...SETS[rnd(SETS.length)]];for(let i=s.length-1;i>0;i--){const j=rnd(i+1);[s[i],s[j]]=[s[j],s[i]]}s.splice(1+rnd(s.length),0,WHITE);return s}
// колір плавно перетікає за STEP бісеринок; біла нитка - коротший окремий відрізок
function thread(){
  const len=c=>c===WHITE?STEP/2:STEP,cyc=palette.reduce((a,c)=>a+len(c),0);let t=score%cyc,i=0;
  while(t>=len(palette[i])){t-=len(palette[i]);i++}
  const a=palette[i],b=palette[(i+1)%palette.length];return a===WHITE||b===WHITE?a:mix(a,b,t/len(a))}

function linen(ctx,W,n){ctx.fillStyle="#EDE6DC";ctx.fillRect(0,0,W,W);ctx.strokeStyle="#e0d6c7";ctx.lineWidth=1;const s=W/n;ctx.beginPath();for(let i=1;i<n;i++){ctx.moveTo(i*s,0);ctx.lineTo(i*s,W);ctx.moveTo(0,i*s);ctx.lineTo(W,i*s)}ctx.stroke()}
function cross(ctx,x,y,s,col,shadow=true,a=1){
  const p=s*.17;ctx.lineCap="round";ctx.globalAlpha=col===WHITE?1:a;
  if(shadow){ctx.strokeStyle="rgba(60,40,25,.22)";ctx.lineWidth=s*.27;ctx.beginPath();ctx.moveTo(x+p+1,y+p+1.6);ctx.lineTo(x+s-p+1,y+s-p+1.6);ctx.moveTo(x+s-p+1,y+p+1.6);ctx.lineTo(x+p+1,y+s-p+1.6);ctx.stroke()}
  ctx.strokeStyle=col;ctx.lineWidth=s*.23;
  ctx.beginPath();ctx.moveTo(x+s-p,y+p);ctx.lineTo(x+p,y+s-p);ctx.stroke();
  ctx.beginPath();ctx.moveTo(x+p,y+p);ctx.lineTo(x+s-p,y+s-p);ctx.stroke();
  ctx.strokeStyle="rgba(255,255,255,.35)";ctx.lineWidth=s*.06;ctx.beginPath();ctx.moveTo(x+p+s*.05,y+p+s*.02);ctx.lineTo(x+s*.44,y+s*.41);ctx.stroke();ctx.globalAlpha=1;
}
function paintCell(i){
  const s=bg.width/N,x=(i%N)*s,y=Math.floor(i/N)*s;
  bx.save();bx.beginPath();bx.rect(x,y,s,s);bx.clip();
  bx.fillStyle="#EDE6DC";bx.fillRect(x,y,s,s);bx.strokeStyle="#e0d6c7";bx.lineWidth=1;bx.strokeRect(x,y,s,s);
  if(cols[i])cross(bx,x,y,s,cols[i],true,.6);bx.restore();
}
function paintAll(){linen(bx,bg.width,N);for(let i=0;i<N*N;i++)if(cols[i])paintCell(i)}
// чіткість на будь-якому екрані
function fit(){const r=cv.getBoundingClientRect(),px=Math.min(1400,Math.round(r.width*Math.min(devicePixelRatio||1,2)));if(px&&px!==cv.width){cv.width=cv.height=bg.width=bg.height=px;if(cols)paintAll();kick()}}
new ResizeObserver(fit).observe(cv);

function draw(now){
  const W=cv.width,s=W/N;cx.drawImage(bg,0,0);
  if(bead){const p=1+.12*Math.sin(now/170),X=bead[0]*s+s/2,Y=bead[1]*s+s/2;
    cx.fillStyle="#b9862a";cx.beginPath();cx.arc(X,Y+1.5,s*.3*p,0,7);cx.fill();
    cx.fillStyle="#f0c75e";cx.beginPath();cx.arc(X,Y,s*.28*p,0,7);cx.fill();
    cx.fillStyle="rgba(255,255,255,.75)";cx.beginPath();cx.arc(X-s*.09,Y-s*.09,s*.07,0,7);cx.fill()}
  // нитка через центри клітинок, на голові - маленька голка
  const c=q=>[q[0]*s+s/2,q[1]*s+s/2],pts=snake.map(c),[hx,hy]=pts[0];
  cx.lineCap=cx.lineJoin="round";
  const path=()=>{cx.beginPath();cx.moveTo(...pts[0]);for(let i=1;i<pts.length;i++)cx.lineTo(...pts[i])};
  cx.save();cx.translate(1,2);path();cx.strokeStyle="rgba(40,25,15,.2)";cx.lineWidth=s*.3;cx.stroke();cx.restore();
  for(let i=1;i<pts.length;i++){cx.beginPath();cx.moveTo(...pts[i-1]);cx.lineTo(...pts[i]);const col=cols[snake[i][1]*N+snake[i][0]]||thread();cx.strokeStyle=col===WHITE?"#d8cfc2":col;cx.lineWidth=s*.3;cx.stroke()}
  path();cx.setLineDash([s*.05,s*.12]);cx.lineDashOffset=-now/50;cx.strokeStyle="rgba(255,255,255,.28)";cx.lineWidth=s*.3;cx.stroke();cx.setLineDash([]);
  cx.save();cx.translate(hx,hy);cx.rotate(Math.atan2(dir[1],dir[0]));
  const L=s*.5,B=s*.12,w=s*.1;
  cx.fillStyle="#a7aeb6";cx.strokeStyle="#59606a";cx.lineWidth=1;
  cx.beginPath();cx.moveTo(L,0);cx.lineTo(-B,-w);cx.arc(-B,0,w,-Math.PI/2,Math.PI/2,true);cx.closePath();cx.fill();cx.stroke();
  cx.fillStyle="#EDE6DC";cx.beginPath();cx.ellipse(-B,0,w*.6,w*.3,0,0,7);cx.fill();
  cx.restore();
  // «+N нитки» над зібраною бісеринкою
  floats=floats.filter(f=>now-f.t<900);
  for(const f of floats){const k=(now-f.t)/900;cx.globalAlpha=1-k;cx.fillStyle="#8a5a12";cx.font=`700 ${Math.round(s*.62)}px Unbounded, sans-serif`;cx.textAlign="center";cx.fillText(f.txt,f.x*s+s/2,f.y*s-k*s*.9);cx.globalAlpha=1}
}
// анімація крутиться лише поки на неї дивляться
function loop(now){draw(now);raf=state==="over"&&!floats.length?0:requestAnimationFrame(loop)}
function kick(){if(!raf&&snake)raf=requestAnimationFrame(loop)}

const at=(x,y)=>snake.some(q=>q[0]===x&&q[1]===y);
// бісер на відстані 4-9 кроків; дає нитку на дорогу плюс запас, який з часом зменшується
function placeBead(){
  const [hx,hy]=snake[0],near=[],any=[];
  for(let x=0;x<N;x++)for(let y=0;y<N;y++){if(at(x,y))continue;const d=Math.abs(x-hx)+Math.abs(y-hy);any.push([x,y,d]);if(d>=4&&d<=9)near.push([x,y,d])}
  const pool=near.length?near:any;if(!pool.length){bead=null;return}
  const [x,y,d]=pool[rnd(pool.length)];bead=[x,y];beadVal=Math.max(2,d+5-Math.floor(score/3));
}
function setThread(){const el=$("th");el.textContent=left;el.style.color=left<=10?"#e0624f":""}
function reset(){
  palette=newPalette();score=0;cols=new Array(N*N).fill(null);count=0;
  snake=[[10,10],[9,10],[8,10],[7,10]];for(const [x,y] of snake){cols[y*N+x]=thread();count++}
  dir=[1,0];queue=[];speed=150;left=START_THREAD;floats=[];placeBead();paintAll();$("sc").textContent=0;setThread();
}
function tick(){
  if(queue.length)dir=queue.shift();
  const [hx,hy]=snake[0],x=hx+dir[0],y=hy+dir[1],tail=snake[snake.length-1],eat=bead&&x===bead[0]&&y===bead[1];
  if(x<0||y<0||x>=N||y>=N||(at(x,y)&&!(x===tail[0]&&y===tail[1]&&!eat)))return end(false);
  snake.unshift([x,y]);const i=y*N+x;if(!cols[i])count++;cols[i]=thread();paintCell(i);left--;
  if(eat){Music.bead();score++;left+=beadVal;floats.push({x,y,t:performance.now(),txt:"+"+beadVal});$("sc").textContent=score;
    speed=Math.max(85,speed-2);placeBead();clearInterval(timer);timer=setInterval(tick,speed);if(!bead)return end(true)}
  else snake.pop();
  setThread();if(left<=0)end(true);
}
function flash(t){const f=$("flash");f.textContent=t;f.hidden=false;clearTimeout(flash.t);flash.t=setTimeout(()=>f.hidden=true,450)}
function countdown(){state="ready";let k=3;flash(k);kick();
  const iv=setInterval(()=>{k--;if(k)flash(k);else{clearInterval(iv);$("flash").hidden=true;state="play";clearInterval(timer);timer=setInterval(tick,speed)}},380)}
function start(){Music.start();loadShirt();reset();root.classList.remove("is-over");cardBlob=null;$("shareBox").hidden=true;$("share").hidden=false;$("start").hidden=true;$("sheet").hidden=true;countdown()}
// вкладку сховали - пауза, повернулись - відлік і далі
document.addEventListener("visibilitychange",()=>{document.hidden?Music.pause():Music.resume();if(document.hidden&&state==="play"){clearInterval(timer);state="paused"}else if(!document.hidden&&state==="paused")countdown()});
function end(done){
  Music.end();root.classList.add("is-over");
  state="over";endAt=Date.now();clearInterval(timer);
  $("rTitle").textContent=done?T.overDone:T.over;
  $("rText").textContent=fill(T.stats,{score,count,total:count*4});
  setTimeout(()=>{$("sheet").hidden=false;drawOrnament()},500);
}
// уся вишивка дзеркалиться на 4 чверті
function mirrored(){
  const P=[];cols.forEach((c,i)=>c&&P.push([i%N,Math.floor(i/N),c]));
  const x0=Math.min(...P.map(p=>p[0])),x1=Math.max(...P.map(p=>p[0])),y0=Math.min(...P.map(p=>p[1])),y1=Math.max(...P.map(p=>p[1]));
  const w=x1-x0+1,h=y1-y0+1,m=new Map();
  for(const [x,y,c] of P){const lx=x-x0,ly=y-y0;for(const a of [lx,2*w-2-lx])for(const b of [ly,2*h-2-ly])m.set(a+","+b,c)}
  return {cells:[...m].map(([k,c])=>{const [a,b]=k.split(",").map(Number);return [a,b,c,Math.abs(a-(w-1))+Math.abs(b-(h-1))]}),W:2*w-1,H:2*h-1};
}
function drawOrnament(){
  const {cells,W:ow,H:oh}=mirrored(),G=Math.max(ow,oh)+2,W=orn.width,s=W/G,dx=(G-ow)/2,dy=(G-oh)/2;
  linen(ox,W,G);cells.sort((p,q)=>p[3]-q[3]);
  const per=Math.max(1,Math.ceil(cells.length/50));let i=0;
  (function step(){for(let k=0;k<per&&i<cells.length;k++,i++){const [a,b,c]=cells[i];cross(ox,(a+dx)*s,(b+dy)*s,s,c)}if(i<cells.length)requestAnimationFrame(step)})();
  // прозора плитка без тла для сорочки, з полем в 1 клітинку
  const ts=12,tile=rot=>{const t=document.createElement("canvas"),tw=rot?oh+1:ow+1,th=rot?ow+1:oh+1;t.width=tw*ts;t.height=th*ts;const tc=t.getContext("2d");
    for(const [a,b,c] of cells){const [u,v]=rot?[b,a]:[a,b];cross(tc,(u+.5)*ts,(v+.5)*ts,ts,c,false)}return [t.toDataURL(),tw,th]};
  const wide=ow>=oh,A=tile(!wide),B=tile(wide);
  drawShirt(A,B);
}
// смуги на сорочці: однаковий розмір хрестика всюди (C), менший - лише якщо орнамент не влазить у смугу
const C=5;
function band(id,[img,cw,ch],x,y,w,h,vert){
  const k=Math.min(C,(vert?w:h)/(vert?cw:ch)),tw=cw*k,th=ch*k,px=vert?x+(w-tw)/2:x,py=vert?y:y+(h-th)/2;
  return {def:`<pattern id="${id}" x="${px}" y="${py}" width="${vert?w:tw+k}" height="${vert?th+k:h}" patternUnits="userSpaceOnUse"><image href="${img}" width="${tw}" height="${th}"/></pattern>`,el:`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#${id})"/>`}}
// H - плитка довгою стороною вздовж смуги, V - довгою стороною вертикально
async function drawShirt(H,V){
  const SHIRT=await loadShirt();if(!SHIRT)return;
  const AX=223.5,hb=(id,x,y,w,h)=>band(id,H,x,y,w,h,0),vb=(id,x,y,w,h)=>band(id,V,x,y,w,h,1);
  const b=[vb("nb1",AX-32.4-12,64,24,222),vb("nb2",AX+32.4-12,64,24,222),hb("nb3",AX-99,383,198,20)];
  const sl=[hb("ns1",-10,28,90,20),vb("ns2",17,64,24,232)];
  const cf=[hb("nc1",5,328,50,16)];
  const defs=[...b,...sl,...cf].map(z=>z.def).join("");
  $("shirt").innerHTML=SHIRT.replace("</defs>",defs+"</defs>").replace("@@BODY@@",b.map(z=>z.el).join("")).replaceAll("@@SLEEVE@@",sl.map(z=>z.el).join("")).replaceAll("@@CUFF@@",cf.map(z=>z.el).join("")).replaceAll("@@FLAP@@","");
}
// картка 1080x1350 для сторіс і месенджерів
async function makeCard(){
  const c=document.createElement("canvas");c.width=1080;c.height=1350;const g=c.getContext("2d");
  g.fillStyle="#1C1815";g.fillRect(0,0,1080,1350);
  await document.fonts.ready;
  g.fillStyle="#EDE6DC";g.font="700 64px Unbounded, sans-serif";g.fillText(T.cardTitle,80,150);
  g.fillStyle="#b6aa9c";g.font="36px 'VD Serif', serif";g.fillText(fill(T.cardSub,{total:count*4}),80,210);
  g.drawImage(orn,80,270,560,560);
  const svg=$("shirt").innerHTML,im=new Image();
  im.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(svg.replace("<svg ",'<svg width="900" height="874" '));
  await im.decode().catch(()=>{});
  try{g.drawImage(im,430,560,620,602)}catch(e){}
  g.fillStyle="#C23B2E";g.fillRect(80,1220,920,4);
  g.fillStyle="#EDE6DC";g.font="700 40px Unbounded, sans-serif";g.fillText(T.cardUrl,80,1290);
  return new Promise(r=>c.toBlob(r,"image/png"));
}
// «Поділитися»: картка під орнаментом, копіювання картинки й завантаження файлом
$("share").onclick=async()=>{
  cardBlob=cardBlob||await makeCard();if(!cardBlob)return;
  const url=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(cardBlob)});
  $("cardImg").src=url;$("download").href=url;$("shareNote").textContent="";$("shareBox").hidden=false;$("share").hidden=true;
  $("shareBox").scrollIntoView({behavior:"smooth",block:"nearest"});
};
$("copyImg").onclick=async()=>{
  try{await navigator.clipboard.write([new ClipboardItem({"image/png":cardBlob})]);$("shareNote").textContent=T.imgCopied}
  catch(_){$("shareNote").textContent=T.copyFail}
};
function turn(d){if(state!=="play"&&state!=="ready")return;const last=queue[queue.length-1]||dir;if(queue.length>=2||(d[0]===-last[0]&&d[1]===-last[1])||(d[0]===last[0]&&d[1]===last[1]))return;queue.push(d)}
addEventListener("keydown",e=>{
  if(state!=="play"&&state!=="ready")return;
  const m={ArrowUp:[0,-1],KeyW:[0,-1],ArrowDown:[0,1],KeyS:[0,1],ArrowLeft:[-1,0],KeyA:[-1,0],ArrowRight:[1,0],KeyD:[1,0]}[e.code];
  if(m){e.preventDefault();turn(m)}});
const board=$("board");let sw=null;
board.addEventListener("pointerdown",e=>{if(e.target.closest("button"))return;sw=[e.clientX,e.clientY];board.setPointerCapture?.(e.pointerId)});
board.addEventListener("pointermove",e=>{if(!sw)return;const dx=e.clientX-sw[0],dy=e.clientY-sw[1];if(Math.max(Math.abs(dx),Math.abs(dy))>24){turn(Math.abs(dx)>Math.abs(dy)?[Math.sign(dx),0]:[0,Math.sign(dy)]);sw=[e.clientX,e.clientY]}});
board.addEventListener("pointerup",()=>sw=null);board.addEventListener("pointercancel",()=>sw=null);
$("close").onclick=()=>{$("sheet").hidden=true;$("start").hidden=false;root.classList.remove("is-over")};
// дві кнопки звуку (над полотном і у вікні результату) показують один стан
const snds=[$("snd"),$("snd2")],paintSnd=on=>snds.forEach(b=>{b.setAttribute("aria-pressed",String(!on));b.setAttribute("aria-label",on?T.soundOff:T.soundOn);b.querySelector(".nytka-snd-on").style.display=on?"":"none";b.querySelector(".nytka-snd-off").style.display=on?"none":""});
paintSnd(Music.on);snds.forEach(b=>b.onclick=()=>paintSnd(Music.toggle()));
$("go").onclick=start;$("again").onclick=start;
// стартовий кадр: нитка, що вже вишиває
reset();
const demo=[[3,14],[4,14],[5,14],[6,14],[6,13],[6,12],[6,11],[7,11],[8,11],[9,11],[9,12],[9,13],[10,13],[11,13],[12,13],[12,12],[12,11],[12,10],[12,9],[13,9],[14,9]];
cols.fill(null);demo.forEach(([x,y],i)=>cols[y*N+x]=mix(palette[0],palette[1],i/20));snake=demo.slice().reverse().slice(0,5);bead=[16,6];paintAll();fit();kick();
})();
