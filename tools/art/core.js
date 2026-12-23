// CASE CLOSED pixel toolkit. Plain script (no imports) so it runs in Node and in Figma.
const PAL={K:'211C26',j:'2E2120',k:'3A2A32',W:'493126',w:'815638',v:'A0703F',T:'BC9461',l:'D8B57E',U:'8E6A43',
O:'C47C40',o:'94552F',y:'E3A35F',B:'D5B47B',b:'A8864F',z:'E8A64E',Y:'F4CE82',Z:'FFE9B0',
P:'EADDC1',p:'C9B48E',F:'F7F1E3',f:'D8D0C2',G:'455C50',g:'6C8A6A',q:'33453C',Q:'9DB36B',V:'26332B',
N:'34465E',n:'252F45',m:'1A2133',L:'4E6585',M:'B8C6CE',I:'8FC8D8',R:'703D42',r:'9B5157',x:'4E2A30',X:'D04A3A',i:'E4A0A2',
S:'777B83',s:'55585F',t:'A4A8AE',A:'B09C84',C:'8C7B6A',D:'6B5D52',E:'4A3F3A',H:'A8713E',h:'6E4528',a:'C79A68',
c:'2F2B3B',d:'474159',e:'77728A'};
// one step lighter / darker along each material ramp
const LT={K:'k',j:'W',k:'W',W:'w',w:'v',v:'T',T:'l',l:'P',U:'T',O:'y',o:'O',y:'Y',B:'Y',b:'B',z:'Y',Y:'Z',Z:'Z',P:'F',p:'P',F:'F',f:'F',
G:'g',g:'Q',q:'G',Q:'Q',V:'q',N:'L',n:'N',m:'n',L:'M',M:'F',I:'F',R:'r',x:'R',X:'i',r:'i',i:'i',S:'t',s:'S',t:'M',A:'P',C:'A',D:'C',E:'D',H:'a',h:'H',a:'l',c:'d',d:'e',e:'t'};
const DK={K:'K',j:'K',k:'K',W:'j',w:'W',v:'w',T:'U',l:'T',U:'W',O:'o',o:'W',y:'O',B:'b',b:'U',z:'b',Y:'B',Z:'Y',P:'p',p:'U',F:'f',f:'p',
G:'q',g:'G',q:'V',Q:'g',V:'K',N:'n',n:'m',m:'K',L:'N',M:'L',I:'L',R:'x',x:'k',X:'R',r:'R',i:'r',S:'s',s:'k',t:'S',A:'C',C:'D',D:'E',E:'j',H:'h',h:'j',a:'H',c:'K',d:'c',e:'d'};
function Rnd(seed){let s=seed*9301+49297;return{r(){s=(s*9301+49297)%233280;return s/233280},ch(a){return a[Math.floor(this.r()*a.length)]},n(a,b){return a+Math.floor(this.r()*(b-a+1))}}}
class C{constructor(w,h){this.w=w;this.h=h;this.g=Array.from({length:h},()=>Array(w).fill('.'))}
in(x,y){return x>=0&&y>=0&&x<this.w&&y<this.h}
get(x,y){return this.in(x,y)?this.g[y][x]:'.'}
px(x,y,c){x=Math.round(x);y=Math.round(y);if(c&&this.in(x,y))this.g[y][x]=c}
rect(x,y,w,h,c){for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)this.px(i,j,c)}
hl(a,b,y,c){for(let x=Math.min(a,b);x<=Math.max(a,b);x++)this.px(x,y,c)}
vl(x,a,b,c){for(let y=Math.min(a,b);y<=Math.max(a,b);y++)this.px(x,y,c)}
el(cx,cy,rx,ry,c){for(let y=Math.trunc(cy-ry)-1;y<Math.trunc(cy+ry)+2;y++)for(let x=Math.trunc(cx-rx)-1;x<Math.trunc(cx+rx)+2;x++)if(((x-cx)/rx)**2+((y-cy)/ry)**2<=1)this.px(x,y,c)}
ring(cx,cy,rx,ry,t,c,top){for(let y=Math.trunc(cy-ry)-1;y<Math.trunc(cy+ry)+2;y++)for(let x=Math.trunc(cx-rx)-1;x<Math.trunc(cx+rx)+2;x++){if(top&&y>cy)continue;const o=((x-cx)/rx)**2+((y-cy)/ry)**2,i=((x-cx)/Math.max(rx-t,.5))**2+((y-cy)/Math.max(ry-t,.5))**2;if(o<=1&&i>1)this.px(x,y,c)}}
rows(x,y,L){L.forEach((l,j)=>{for(let i=0;i<l.length;i++)if(l[i]!='.')this.px(x+i,y+j,l[i])})}
line(x0,y0,x1,y1,c){const n=Math.max(Math.abs(x1-x0),Math.abs(y1-y0),1);for(let i=0;i<=n;i++)this.px(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,c)}
poly(pts,c){let y0=Infinity,y1=-Infinity;for(const p of pts){y0=Math.min(y0,p[1]);y1=Math.max(y1,p[1])}for(let y=Math.floor(y0);y<=Math.ceil(y1);y++){const xs=[];for(let i=0;i<pts.length;i++){const[a,b]=[pts[i],pts[(i+1)%pts.length]];if((a[1]<=y+.5&&b[1]>y+.5)||(b[1]<=y+.5&&a[1]>y+.5))xs.push(a[0]+(y+.5-a[1])*(b[0]-a[0])/(b[1]-a[1]))}xs.sort((p,q)=>p-q);for(let k=0;k+1<xs.length;k+=2)for(let x=Math.round(xs[k]);x<Math.round(xs[k+1]);x++)this.px(x,y,c)}}
dith(x,y,w,h,c,ph=0){for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)if((i+j+ph)%2==0)this.px(i,j,c)}
speck(x,y,w,h,cols,seed,dens){const R=Rnd(seed);for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)if(R.r()<dens)this.px(i,j,R.ch(cols))}
map(x,y,w,h,M,mask){for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++){const v=this.get(i,j);if(v!='.'&&M[v]&&(!mask||mask(i,j)))this.g[j][i]=M[v]}}
// light pool: two ramp steps in the core, one step outside, dithered rim
glow(cx,cy,rx,ry,steps=2,M=LT){for(let y=Math.floor(cy-ry);y<=cy+ry;y++)for(let x=Math.floor(cx-rx);x<=cx+rx;x++){const d=((x-cx)/rx)**2+((y-cy)/ry)**2;if(d>1)continue;let s=d<.18?steps:d<.55?steps-1:((x+y)%2==0?steps-1:0);s=Math.max(0,s);let v=this.get(x,y);if(v=='.')continue;for(let k=0;k<s;k++)v=M[v]||v;this.g[y][x]=v}}
shadow(cx,cy,rx,ry,steps=1){this.glow(cx,cy,rx,ry,steps+1,DK)}
vignette(n=10){for(let y=0;y<this.h;y++)for(let x=0;x<this.w;x++){const d=Math.min(x,y,this.w-1-x,this.h-1-y);if(d<n&&(d<n/2||(x+y)%2==0)){const v=this.g[y][x];if(v!='.')this.g[y][x]=DK[v]||v}}}
// auto rim shading for sprites: light from top-left
shade(skip=''){const g=this.g,o=g.map(r=>r.slice()),E=(x,y)=>this.get(x,y)=='.';for(let y=0;y<this.h;y++)for(let x=0;x<this.w;x++){const v=o[y][x];if(v=='.'||skip.includes(v))continue;if(E(x+1,y)||E(x,y+1)&&E(x+1,y+1))g[y][x]=DK[v]||v;else if(E(x-1,y)&&E(x,y-1))g[y][x]=LT[v]||v}}
ol(c='K'){const f=(x,y)=>this.in(x,y)&&this.g[y][x]!='.';const add=[];for(let y=0;y<this.h;y++)for(let x=0;x<this.w;x++)if(this.g[y][x]=='.'&&(f(x-1,y)||f(x+1,y)||f(x,y-1)||f(x,y+1)))add.push([x,y]);for(const[x,y]of add)this.g[y][x]=c;return this}
mir(){const c=new C(this.w,this.h);c.g=this.g.map(r=>r.slice().reverse());return c}
blit(o,dx,dy){for(let y=0;y<o.h;y++)for(let x=0;x<o.w;x++){const v=o.g[y][x];if(v!='.')this.px(x+dx,y+dy,v)}}
up2(){const c=new C(this.w*2,this.h*2);for(let y=0;y<this.h;y++)for(let x=0;x<this.w;x++){const v=this.g[y][x];if(v!='.')c.rect(x*2,y*2,2,2,v)}return c}
rects(){const g=this.g,u=g.map(r=>r.map(()=>false)),o=[];for(let y=0;y<this.h;y++){let x=0;while(x<this.w){const c=g[y][x];if(c=='.'||u[y][x]){x++;continue}let x1=x;while(x1+1<this.w&&g[y][x1+1]==c&&!u[y][x1+1])x1++;let y1=y;const ok=yy=>{for(let xx=x;xx<=x1;xx++)if(g[yy][xx]!=c||u[yy][xx])return false;return true};while(y1+1<this.h&&ok(y1+1))y1++;for(let yy=y;yy<=y1;yy++)for(let xx=x;xx<=x1;xx++)u[yy][xx]=true;o.push([x,y,x1-x+1,y1-y+1,c]);x=x1+1}}return o}}
