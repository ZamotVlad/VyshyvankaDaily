// Знак дня: біекція дата -> комбінація частин (1900-01-01..2100-12-31)
const VDSign=(()=>{
const T={red:"#B3261E",black:"#231C18",gold:"#C9A227",green:"#2E6B3A",bordo:"#7D0F18",blue:"#2A4F8A"};
const THIRD=["gold","gold","black","green","red","gold","gold","gold","black","red","red","gold"];
const PAIRS=[["red","black"],["black","red"],["red","gold"],["bordo","gold"],["black","gold"],["blue","red"],["red","blue"],["green","red"],["red","green"],["blue","gold"],["black","green"],["bordo","black"]];
// a = max(|x|,|y|), b = min(|x|,|y|): функції від (a,b) симетричні на 8 сторін
const C=[ // центр: 1 основний, 2 акцент
 (a,b)=>b==0&&a<=2?(a==0?2:1):0,
 (a,b)=>a+b==2?1:a==0?2:0,
 (a,b)=>a+b<=2?(a+b==0?2:1):0,
 (a,b)=>a<=1?(a==0?2:1):0,
 (a,b)=>a==1&&b==0?1:a==1&&b==1?2:a==0?1:0,
 (a,b)=>a==b&&a<=2?(a==0?2:1):0,
 (a,b)=>(b==0||a==b)&&a<=2?(a==0?2:1):0,
 (a,b)=>a==2?1:a==0?2:0,
 (a,b)=>a+b==2?1:(b==0&&a==1)?2:0,
 (a,b)=>a==2&&(b==0||b==2)?1:a==0?2:0];
const R=[ // промені: зона b<=2, 3<=a<=8
 (a,b)=>b==0&&a>=3&&a<=8?(a==8?2:1):0,
 (a,b)=>b==0&&(a==3||a==5||a==7)?1:0,
 (a,b)=>(b==0&&a>=3&&a<=8)||(b==1&&(a==5||a==7))?1:0,
 (a,b)=>b==1&&a>=3&&a<=7?1:0,
 (a,b)=>a==7&&b==0?2:(b==0&&a>=3&&a<=5)||(Math.abs(a-7)+b==1)?1:0,
 (a,b)=>(b==0&&a>=3&&a<=5)||(a==6&&b==1)||(a>=7&&b==2)?1:0,
 (a,b)=>a==8&&b==0?2:b==0&&(a==3||a==4||a==6)?1:0,
 (a,b)=>(b==0&&a>=3&&a<=7)||(b==1&&(a==4||a==7))?1:0,
 (a,b)=>Math.abs(a-4)+b==1||Math.abs(a-7)+b==1?1:0,
 (a,b)=>(b==0&&a>=3&&a<=8)||(b==1&&a==7)||(b==2&&a==6)?1:0];
const D=[ // діагоналі: зона 3<=b<=a<=6, акцентом
 (a,b)=>a==b&&a>=3&&a<=5,
 (a,b)=>a==b&&(a==3||a==5),
 (a,b)=>(a==b&&a>=3&&a<=4)||(a==5&&b==4),
 (a,b)=>(a==6&&b==5)||(a==5&&b==4)||(a==5&&b==5),
 (a,b)=>a==5&&b>=3,
 (a,b)=>a==b&&a>=3&&a<=6,
 (a,b)=>(a==b&&a>=4)||(a==6&&b==4),
 (a,b)=>(a==4&&b==4)||(a==5&&b==3)||(a==5&&b==5)];
const F=[ // рамка: зона 7<=a<=8, b>=3
 (a,b)=>false,
 (a,b)=>a==8&&b>=4&&b%2==0,
 (a,b)=>a==8&&b>=6,
 (a,b)=>(a==8&&b==4)||(a==7&&b==5),
 (a,b)=>(a==8&&b>=4&&b%2==0)||(a==7&&b>=3&&b%2==1),
 (a,b)=>(a==8&&b==7)||(a==7&&b==6),
 (a,b)=>(a==8&&b==8)||(a==8&&b==5),
 (a,b)=>(a==8&&(b==4||b==5))||(a==7&&(b==6||b==7))];
// зони не перетинаються: центр a<=2; промені b<=2; діагоналі 3<=b, a<=6; рамка a>=7, b>=3
function zone(a,b){return a<=2?0:b<=2?1:a<=6?2:3}
const N=[C.length,R.length,D.length,F.length,PAIRS.length], M=N.reduce((x,y)=>x*y,1); // 76800
const EPOCH=Date.UTC(1900,0,1), LAST=Date.UTC(2100,11,31);
function index(y,m,d){const t=Date.UTC(y,m-1,d);return (t-EPOCH)/864e5}
function parts(y,m,d){const n=index(y,m,d);let k=(n*48271+12345)%M;const out=[];for(const s of N){out.push(k%s);k=Math.floor(k/s)}return out}
function grid(p){const [ci,ri,di,fi,pi]=p,[c1,c2]=PAIRS[pi].map(k=>T[k]),c3=T[THIRD[pi]],g=[];
 for(let y=-10;y<=10;y++){const row=[];for(let x=-10;x<=10;x++){const ax=Math.abs(x),ay=Math.abs(y),a=Math.max(ax,ay),b=Math.min(ax,ay);
  let col=null,v=0;
  if(a>=9){ // постійна восьмикутна рамка-медальйон, однакова для всіх
   if((a==10&&b<=6&&b%2==0)||(a+b==16&&a>=8&&b>=6&&(a-b)%2==0))col=c3;
  }else{const z=zone(a,b);
  if(z==0){v=C[ci](a,b);col=v==2?c2:v==1?c1:null}
  else if(z==1){v=R[ri](a,b);col=v==2?c2:v==1?c1:null}
  else if(z==2){col=D[di](a,b)?c2:null}
  else col=F[fi](a,b)?c3:null;}
  row.push(col)}g.push(row)}return g}
function sh(hex,k){const n=parseInt(hex.slice(1),16),f=v=>Math.max(0,Math.min(255,Math.round(k<1?v*k:v+(255-v)*(k-1))));return "#"+[n>>16,n>>8&255,n&255].map(v=>f(v).toString(16).padStart(2,"0")).join("")}
// реалістичний хрестик: тінь, нижній стібок темніший, верхній з відблиском; полотно з переплетенням
let uid=0;
function svg(g,size=170,linen="#F3EEE6",anim=false){const n=g.length,s=10,P=8,id="l"+(++uid),V=n*s+2*P;
 let h=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${-P} ${-P} ${V} ${V}" width="${size}" height="${size}">${linen?`<defs><pattern id="${id}" width="2.5" height="2.5" patternUnits="userSpaceOnUse"><rect width="2.5" height="2.5" fill="${linen}"/><path d="M0 .6H2.5M.6 0V2.5" stroke="${sh(linen,.93)}" stroke-width=".7"/><circle cx="1.85" cy="1.85" r=".38" fill="${sh(linen,.86)}"/></pattern></defs>`:""}${linen?`<rect x="${-P}" y="${-P}" width="${V}" height="${V}" fill="url(#${id})"/>`:""}<g stroke-linecap="round">`;
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const c=g[y][x];if(!c)continue;const X=x*s,Y=y*s,a=1.5,b=8.5,d=anim?` style="animation-delay:${(y*n+x)%n*18+y*22}ms"`:"";
  h+=`<g${d}><path d="M${X+a+.7} ${Y+a+.9}L${X+b+.7} ${Y+b+.9}M${X+b+.7} ${Y+a+.9}L${X+a+.7} ${Y+b+.9}" stroke="rgba(40,25,15,.16)" stroke-width="3"/><path d="M${X+b} ${Y+a}L${X+a} ${Y+b}" stroke="${sh(c,.7)}" stroke-width="2.9"/><path d="M${X+a} ${Y+a}L${X+b} ${Y+b}" stroke="${c}" stroke-width="2.9"/><path d="M${X+a+.9} ${Y+a+.2}L${X+b-.4} ${Y+b-1.1}" stroke="${sh(c,1.38)}" stroke-width=".7" opacity=".75"/></g>`}
 return h+"</g></svg>"}
return {parts,grid,svg,sh,index,M,EPOCH,LAST,T,PAIRS,THIRD};
})();
if(typeof module!=="undefined")module.exports=VDSign;
