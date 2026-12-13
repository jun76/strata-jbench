**Voxel Harbour № 12 — “A Ship Calling at the Harbour.”** A hand-built WebGL voxel renderer (no libraries): a barque with set topsails riding at anchor in a carved bay, a limestone quay with cranes and cargo, a terraced town climbing to a church tower and windmill, a rotating breakwater light, a steam launch circling with a wake, gulls, chimney smoke, hard voxel shadows and translucent tide water. Everything is authored cube-by-cube at load time, so it renders instantly and orbits with the mouse.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Voxel Harbour № 12 — A Ship Calling at the Harbour</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800&family=IBM+Plex+Mono:wght@400;500&family=Public+Sans:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<style>
:root{
  --ink:#070f1a; --ink2:#0b1726; --ink3:#142a3c;
  --sand:#f6ecd8; --sand2:#b9cdda;
  --brass:#eab452; --rust:#c25a38; --sea:#3f8f96; --sage:#93c3a6;
  --line:rgba(246,236,216,.16);
  --line2:rgba(246,236,216,.08);
  --shadow:0 22px 60px -20px rgba(2,7,14,.85);
  --mono:'IBM Plex Mono',ui-monospace,monospace;
  --disp:'Bricolage Grotesque',system-ui,sans-serif;
  --body:'Public Sans',system-ui,sans-serif;
}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:#050a12;overflow:hidden}
canvas{position:fixed;inset:0;width:100%;height:100%;display:block;cursor:grab}
canvas.drag{cursor:grabbing}
canvas.hot{cursor:crosshair}
#vig{position:fixed;inset:0;pointer-events:none;
  background:radial-gradient(120% 90% at 50% 42%,transparent 42%,rgba(3,8,15,.55) 100%);
  mix-blend-mode:multiply}
#grain{position:fixed;inset:0;pointer-events:none;opacity:.055;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='140' height='140'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3'/></filter><rect width='140' height='140' filter='url(%23n)'/></svg>")}
#ui{position:fixed;inset:0;pointer-events:none;opacity:1;transition:opacity .5s}
body.hide-ui #ui{opacity:0}
.panel{pointer-events:auto;background:linear-gradient(172deg,rgba(14,28,44,.9),rgba(6,13,22,.94));
  border:1px solid var(--line);box-shadow:var(--shadow);border-radius:3px;position:absolute;
  backdrop-filter:blur(3px);-webkit-backdrop-filter:blur(3px);
  transform:translateY(14px) scale(.99);opacity:0;transition:transform .7s cubic-bezier(.16,.9,.3,1),opacity .7s}
body.ready .panel{transform:none;opacity:1}
body.ready .panel.d1{transition-delay:.06s} body.ready .panel.d2{transition-delay:.14s}
body.ready .panel.d3{transition-delay:.22s} body.ready .panel.d4{transition-delay:.3s}
.panel::before{content:"";position:absolute;left:0;right:0;top:0;height:1px;
  background:linear-gradient(90deg,transparent,rgba(234,180,82,.55),transparent)}

.tl{left:22px;top:22px;padding:16px 20px 18px;max-width:min(46ch,52vw)}
.kicker{font-family:var(--mono);font-size:10.5px;letter-spacing:.2em;text-transform:uppercase;
  color:var(--brass);opacity:.9}
.kicker b{color:var(--sand);font-weight:500}
h1{font-family:var(--disp);font-weight:800;font-size:clamp(1.9rem,4.4vw,4.1rem);line-height:.9;
  letter-spacing:-.025em;margin:.42em 0 .18em;color:var(--sand);text-shadow:0 8px 30px rgba(0,0,0,.55)}
h1 .thin{display:block;font-weight:400;font-size:.44em;letter-spacing:.02em;color:var(--sand2);
  margin-top:.32em;font-style:italic}
.deck{font-family:var(--body);font-size:13.5px;line-height:1.55;color:rgba(233,240,246,.72);
  max-width:40ch;margin:0}
.deck i{color:var(--brass);font-style:italic}
.rule{height:1px;background:linear-gradient(90deg,var(--line),transparent);margin:14px 0 10px}
.chips{display:flex;gap:6px;flex-wrap:wrap;font-family:var(--mono);font-size:9.5px;
  letter-spacing:.12em;text-transform:uppercase;color:rgba(233,240,246,.5)}
.chips span{padding:3px 7px;border:1px solid var(--line2);border-radius:2px}

.bl{left:22px;bottom:22px;padding:13px 14px 15px;width:270px}
.hdr{font-family:var(--mono);font-size:9.5px;letter-spacing:.24em;text-transform:uppercase;
  color:rgba(233,240,246,.45);margin-bottom:9px}
.seg{display:grid;grid-template-columns:repeat(5,1fr);gap:5px}
.seg button{font-family:var(--mono);font-size:9px;letter-spacing:.08em;text-transform:uppercase;
  padding:7px 4px 6px;border:1px solid var(--line2);background:rgba(10,22,36,.6);color:rgba(233,240,246,.66);
  border-radius:2px;cursor:pointer;position:relative;transition:.25s;overflow:hidden}
.seg button::after{content:"";position:absolute;left:50%;bottom:4px;width:0;height:2px;background:var(--brass);
  transform:translateX(-50%);transition:width .3s}
.seg button:hover{color:var(--sand);border-color:var(--line);background:rgba(20,42,60,.7);transform:translateY(-1px)}
.seg button.on{background:linear-gradient(180deg,#f0bd63,#d99a3c);color:#122031;border-color:#f3cd8a;font-weight:500}
.seg button.on::after{width:26px;background:rgba(18,32,49,.4)}
.tgs{margin-top:13px;display:flex;flex-direction:column;gap:7px}
.tg{display:flex;align-items:center;justify-content:space-between;gap:10px;cursor:pointer;
  font-family:var(--mono);font-size:10px;letter-spacing:.1em;text-transform:uppercase;
  color:rgba(233,240,246,.62);padding:3px 2px;border-radius:2px;transition:.2s}
.tg:hover{color:var(--sand);background:rgba(255,255,255,.04)}
.sw{width:30px;height:14px;border-radius:8px;border:1px solid var(--line);background:rgba(6,14,24,.8);
  position:relative;flex:none;transition:.3s}
.sw i{position:absolute;top:1.5px;left:1.5px;width:10px;height:10px;border-radius:50%;
  background:rgba(233,240,246,.4);transition:.3s cubic-bezier(.3,1.4,.4,1)}
.tg.on .sw{background:rgba(234,180,82,.22);border-color:rgba(234,180,82,.6)}
.tg.on .sw i{left:17px;background:var(--brass);box-shadow:0 0 10px rgba(234,180,82,.7)}

.tr{right:22px;top:22px;padding:13px 14px 12px;width:212px}
.views{display:flex;flex-direction:column;gap:3px}
.views button{display:flex;align-items:center;gap:9px;font-family:var(--body);font-size:12px;
  background:none;border:0;border-left:1px solid transparent;padding:6px 8px 6px 9px;color:rgba(233,240,246,.6);
  cursor:pointer;text-align:left;transition:.22s;border-radius:2px}
.views button em{font-family:var(--mono);font-style:normal;font-size:9px;color:rgba(233,240,246,.35);
  letter-spacing:.1em}
.views button:hover{color:var(--sand);background:rgba(255,255,255,.05);border-left-color:rgba(234,180,82,.4);
  transform:translateX(2px)}
.views button.on{color:var(--brass);background:rgba(234,180,82,.1);border-left-color:var(--brass)}
.views button.on em{color:var(--brass)}
.sig{margin-top:12px;padding-top:10px;border-top:1px solid var(--line2);display:flex;gap:9px;align-items:center}
.flag{width:22px;height:15px;flex:none;border-radius:1px;box-shadow:0 2px 6px rgba(0,0,0,.5);
  animation:flut 2.6s ease-in-out infinite}
@keyframes flut{0%,100%{transform:skewY(0deg)}35%{transform:skewY(-4deg) translateX(1px)}70%{transform:skewY(3deg)}}
.sig small{font-family:var(--mono);font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;
  color:rgba(233,240,246,.6);line-height:1.5}

.br{right:22px;bottom:22px;padding:12px 13px;width:250px}
.gaugeTop{display:flex;gap:12px;align-items:center}
#dial{width:86px;height:86px;flex:none}
#dial .ring{fill:none;stroke:rgba(246,236,216,.18);stroke-width:1}
#dial .ring2{fill:none;stroke:rgba(234,180,82,.3);stroke-width:1;stroke-dasharray:2 6}
#dial .tick{stroke:rgba(246,236,216,.35);stroke-width:1}
#dial .card{fill:rgba(246,236,216,.55);font-family:var(--mono);font-size:9px;text-anchor:middle}
#needle{fill:var(--brass)}
#sunpip{fill:#ffd9a0}
#moonpip{fill:#cfe0ff}
.readout{font-family:var(--mono);font-size:10px;letter-spacing:.1em;color:rgba(233,240,246,.66);line-height:1.9}
.readout b{color:var(--sand);font-weight:500}
.readout .k{color:rgba(233,240,246,.4)}
.log{margin-top:11px;padding-top:9px;border-top:1px solid var(--line2);display:flex;flex-direction:column;gap:5px}
.log div{font-family:var(--mono);font-size:9.5px;letter-spacing:.06em;color:rgba(233,240,246,.5);
  animation:slide .5s cubic-bezier(.2,.9,.3,1) both}
.log div:first-child{color:var(--brass)}
@keyframes slide{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:none}}

#card{position:fixed;left:0;top:0;pointer-events:none;opacity:0;transform:translate(-50%,-120%) scale(.96);
  transition:opacity .18s,transform .18s;background:rgba(8,17,28,.9);border:1px solid rgba(234,180,82,.45);
  box-shadow:0 16px 40px -14px rgba(0,0,0,.8);padding:9px 11px 10px;max-width:264px;border-radius:3px;
  backdrop-filter:blur(6px)}
#card.show{opacity:1;transform:translate(-50%,-115%) scale(1)}
#card h3{margin:0 0 4px;font-family:var(--disp);font-weight:600;font-size:14px;letter-spacing:-.01em;
  color:var(--brass);display:flex;gap:7px;align-items:center}
#card h3 i{width:9px;height:9px;border-radius:1px;background:#fff;flex:none;box-shadow:0 0 0 1px rgba(0,0,0,.4)}
#card p{margin:0;font-family:var(--body);font-size:11.5px;line-height:1.5;color:rgba(233,240,246,.72)}
#card u{display:block;margin-top:6px;font-family:var(--mono);font-size:8.5px;letter-spacing:.18em;
  text-transform:uppercase;color:rgba(234,180,82,.6);text-decoration:none}

#loader{position:fixed;inset:0;background:radial-gradient(90% 70% at 50% 60%,#0d1c2c,#04070d);
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;
  transition:opacity .8s;z-index:9}
#loader.gone{opacity:0;pointer-events:none}
#loader svg{width:130px;opacity:.85}
#loader .lt{font-family:var(--disp);font-weight:800;font-size:clamp(1.4rem,3vw,2.4rem);letter-spacing:-.02em;
  color:var(--sand)}
#loader .ls{font-family:var(--mono);font-size:10px;letter-spacing:.24em;text-transform:uppercase;
  color:rgba(233,240,246,.55)}
#bar{width:min(320px,60vw);height:4px;border:1px solid var(--line);border-radius:3px;overflow:hidden}
#bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--sea),var(--brass));
  transition:width .35s}
@media (max-width:760px){
  .tl{max-width:74vw}.bl{width:236px}.tr{width:180px}.br{display:none}
  h1{font-size:1.9rem}
}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="vig"></div><div id="grain"></div>

<div id="ui">
  <header class="panel tl d1">
    <div class="kicker">Voxel Atlas · Plate № 12 · Harbour of <b>Newlyn-under-Hill</b></div>
    <h1>A Ship Calling<span class="thin">at the harbour bar, on a waning tide</span></h1>
    <div class="rule"></div>
    <p class="deck">The barque <i>Meridian</i> rides at anchor with her topsails set and her courses furled,
      while the light on the breakwater swings over the shipping. Drag to walk the quay · scroll to close in · hover a thing to read her log.</p>
    <div class="chips"><span>160 × 64 × 160 grid</span><span>hard voxel shadows</span><span>flood-tide water</span><span>no libraries</span></div>
  </header>

  <div class="panel bl d3">
    <div class="hdr">Hour glass</div>
    <div class="seg" id="seg"></div>
    <div class="tgs">
      <div class="tg on" data-tg="shadow"><span>Hard shadows</span><span class="sw"><i></i></span></div>
      <div class="tg on" data-tg="waves"><span>Sea in motion</span><span class="sw"><i></i></span></div>
      <div class="tg on" data-tg="orbit"><span>Auto-orbit</span><span class="sw"><i></i></span></div>
      <div class="tg on" data-tg="life"><span>Harbour life</span><span class="sw"><i></i></span></div>
    </div>
  </div>

  <aside class="panel tr d2">
    <div class="hdr">Viewpoints</div>
    <div class="views" id="views"></div>
    <div class="sig"><div class="flag" id="flag"></div><small id="sigtext">Flag Q · requesting pratique</small></div>
  </aside>

  <div class="panel br d4">
    <div class="gaugeTop">
      <svg id="dial" viewBox="-52 -52 104 104">
        <circle class="ring" r="44"/><circle class="ring2" r="36"/>
        <g id="ticks"></g>
        <text class="card" y="-30">N</text>
        <g id="needle"><path d="M0,-38 L3.4,4 L0,1.6 L-3.4,4 Z"/></g>
        <circle id="sunpip" r="3.4" cx="0" cy="-44"/>
      </svg>
      <div class="readout">
        <div><span class="k">clock</span> <b id="clock">17:42</b></div>
        <div><span class="k">heading</span> <b id="hdg">—</b></div>
        <div><span class="k">cubes</span> <b id="cubes">0</b></div>
        <div><span class="k">rate</span> <b id="fps">0</b> fps</div>
      </div>
    </div>
    <div class="log" id="log"></div>
  </div>

  <div id="card"><h3><i></i><span></span></h3><p></p><u>click to bring the glass to bear</u></div>
</div>

<div id="loader">
  <svg viewBox="0 0 120 60" fill="none" stroke="rgba(246,236,216,.55)" stroke-width="1.2">
    <path d="M14 46 L96 46" stroke="rgba(234,180,82,.5)"/>
    <path d="M26 46 L26 12 M56 46 L56 6 M84 46 L84 16"/>
    <path d="M20 46 L20 24 L40 24 L40 46" opacity=".6"/>
    <path d="M30 12 L52 12 M60 8 L82 8 M30 26 L52 26" opacity=".5"/>
    <path d="M14 50 Q 30 44 46 50 T 78 50 T 106 50" opacity=".35"/>
  </svg>
  <div class="lt">Charting the harbour</div>
  <div class="ls" id="lstep">sounding the seabed…</div>
  <div id="bar"><i></i></div>
</div>

<script>
"use strict";
/* ============================================================ math */
const f32=Float32Array;
function m4id(){return new f32([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);}
function m4mul(a,b,o){o=o||new f32(16);
  for(let c=0;c<4;c++)for(let r=0;r<4;r++){
    o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];}
  return o;}
function m4persp(fov,asp,n,f){const t=1/Math.tan(fov/2),nf=1/(n-f);
  return new f32([t/asp,0,0,0, 0,t,0,0, 0,0,(f+n)*nf,-1, 0,0,2*f*n*nf,0]);}
function m4look(e,c,u){
  let z0=e[0]-c[0],z1=e[1]-c[1],z2=e[2]-c[2];
  let l=Math.hypot(z0,z1,z2)||1;z0/=l;z1/=l;z2/=l;
  let x0=u[1]*z2-u[2]*z1,x1=u[2]*z0-u[0]*z2,x2=u[0]*z1-u[1]*z0;
  l=Math.hypot(x0,x1,x2)||1;x0/=l;x1/=l;x2/=l;
  const y0=z1*x2-z2*x1,y1=z2*x0-z0*x2,y2=z0*x1-z1*x0;
  return new f32([x0,y0,z0,0,x1,y1,z1,0,x2,y2,z2,0,
    -(x0*e[0]+x1*e[1]+x2*e[2]),-(y0*e[0]+y1*e[1]+y2*e[2]),-(z0*e[0]+z1*e[1]+z2*e[2]),1]);}
function m4tr(x,y,z){const m=m4id();m[12]=x;m[13]=y;m[14]=z;return m;}
function m4ry(a){const c=Math.cos(a),s=Math.sin(a),m=m4id();m[0]=c;m[2]=-s;m[8]=s;m[10]=c;return m;}
function m4rx(a){const c=Math.cos(a),s=Math.sin(a),m=m4id();m[5]=c;m[6]=s;m[9]=-s;m[10]=c;return m;}
function m4rz(a){const c=Math.cos(a),s=Math.sin(a),m=m4id();m[0]=c;m[1]=s;m[4]=-s;m[5]=c;return m;}
function tp(m,p){return [m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],
                        m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],
                        m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]];}
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
function ss(e0,e1,x){const t=clamp((x-e0)/(e1-e0),0,1);return t*t*(3-2*t);}
const lerp=(a,b,t)=>a+(b-a)*t;

/* ============================================================ palette */
const HEX=h=>[(h>>16&255)/255,(h>>8&255)/255,(h&255)/255];
function mixc(a,b,t){const A=HEX(a),B=HEX(b);
  const r=Math.round(lerp(A[0],B[0],t)*255),g=Math.round(lerp(A[1],B[1],t)*255),bl=Math.round(lerp(A[2],B[2],t)*255);
  return (r<<16)|(g<<8)|bl;}
function jit(h,x,y,z,amt){const v=(function(){let n=(x*73856093)^(y*19349663)^(z*83492791);
  n=(n^(n>>13))>>>0;n=(n*1274126177)>>>0;return (n/4294967296)-0.5;})();
  const c=HEX(h),f=1+v*amt*2;
  const r=clamp(Math.round(c[0]*f*255),0,255),g=clamp(Math.round(c[1]*f*255),0,255),b=clamp(Math.round(c[2]*f*255),0,255);
  return (r<<16)|(g<<8)|b;}

const TAG={SEA:1,SHIP:2,QUAY:3,TOWN:4,WARE:5,CHURCH:6,LIGHT:7,BRK:8,CRANE:9,CARGO:10,BOAT:11,JETTY:12,LAND:13,HILL:14,FAR:15,MILL:16,TUG:17};
const INFO={
1:["Open water","Tide making flood. A short swell runs in over the bar and breaks white on the outer stones."],
2:["Barque “Meridian”","312 tons, three masts, home port Lisbon. Topsails set, courses furled, ensign flowing. She called in for water and to pay harbour dues."],
3:["Quay No. 3","Limestone apron rebuilt after the gale of ’39. Bollards, a red tide-mark, and crates stencilled for the coasting trade."],
4:["Town terrace","Cottages with whitewashed gables. Kettles on, nets drying along the wall, gulls quarrelling on the chimneys."],
5:["Chandlery & bonded warehouse","Tar, hemp, rope and casks of oil. The chandlery stack rarely stops smoking, night or day."],
6:["St Clement-in-the-Harbour","The tower clock is the time the whole harbour keeps. Masters bless their ships from this height."],
7:["Breakwater light","Fixed and revolving — one flash every ten seconds. Keeper resident since 1841; the oil is carried up by hand."],
8:["The Breakwater","Rubble pitched from the quarry in 1838 to keep the northern gales off the anchorage. Sea-worn and slippery."],
9:["Old crane","Wooden, with an iron sheave. Ships of two hundred tons discharge through it; the hang of the load swings with the wind."],
10:["Cargo on the quay","Cork, salt cod, drums of oil, a case of clockwork for the inland market, and hogsheads slated for the coaster."],
11:["Dinghy & coble","Owning boats running out to the ship with the pilot, eggs and a letter from the town."],
12:["Tidewaiter’s jetty","Timber deck, green at low water. The customs officer walks here at the turn of the tide."],
13:["Harbour shore","Salt grass, shingle, and the path the fishwives take with their trows."],
14:["High ground","Windmill on the ridge; its sails turn with the sea breeze and are set against the weather by hand."],
15:["Far headland","Outlying farms and a beacon hill — the last light before open sea."],
16:["The windmill","Four sails, cap turned to the wind. Grounds meal for the coasting villages inland."],
17:["Steam launch “Cinder”","Runs the two-mile trip: towing, saluting, and carrying the pilot out to the ships."],
};

/* ============================================================ world grid */
const GX=160,GY=64,GZ=160,CX=80,CZ=80,SL=16;
const col=new Uint32Array(GX*GY*GZ);
const tgs=new Uint8Array(GX*GY*GZ);
const flg=new Uint8Array(GX*GY*GZ);
const maxTop=new Uint16Array(GX*GZ);
const gi=(x,y,z)=>(y*GZ+z)*GX+x;
const inb=(x,y,z)=>x>=0&&y>=0&&z>=0&&x<GX&&y<GY&&z<GZ;
function put(x,y,z,c,t){x=x|0;y=y|0;z=z|0;if(y<0)y=0;if(!inb(x,y,z))return;
  const i=gi(x,y,z);col[i]=c;tgs[i]=t||13;flg[i]&=~1;
  const k=z*GX+x;const s=y+1;if(s>maxTop[k])maxTop[k]=s;}
function putOcc(x,y,z,c,t){x=x|0;y=y|0;z=z|0;if(y<0)y=0;if(!inb(x,y,z))return;
  const i=gi(x,y,z);col[i]=c;tgs[i]=t||2;flg[i]|=1;
  const k=z*GX+x;const s=y+1;if(s>maxTop[k])maxTop[k]=s;}
function solid(x,y,z){if(x<0||z<0||x>=GX||z>=GZ||y<0)return y<0?1:0;if(y>=GY)return 0;return col[gi(x,y,z)]?1:0;}
function box(x0,y0,z0,x1,y1,z1,c,t,tag2){
  for(let x=Math.min(x0,x1);x<=Math.max(x0,x1);x++)
  for(let y=Math.min(y0,y1);y<=Math.max(y0,y1);y++)
  for(let z=Math.min(z0,z1);z<=Math.max(z0,z1);z++) put(x,y,z,c,t);}
function occ(x,y,z,c,t){putOcc(x,y,z,c,t);}

/* ============================================================ terrain field */
let seed=1337;
function rnd(){seed=(seed*1664525+1013904242)>>>0;return seed/4294967296;}
function vh(ix,iz){let n=(ix*374761393+iz*668265263)|0;n=(n^(n>>13))*1274126177;n=(n^(n>>16))>>>0;return n/4294967295;}
function vn(x,z){const ix=Math.floor(x),iz=Math.floor(z),fx=x-ix,fz=z-iz;
  const u=fx*fx*(3-2*fx),v=fz*fz*(3-2*fz);
  const a=vh(ix,iz),b=vh(ix+1,iz),c=vh(ix,iz+1),d=vh(ix+1,iz+1);
  return a*(1-u)*(1-v)+b*u*(1-v)+c*(1-u)*v+d*u*v;}
function fbm(x,z){let s=0,a=.5,f=1;for(let i=0;i<4;i++){s+=a*vn(x*f,z*f);f*=2.07;a*=.5;}return s;}
function pl(x,z,cx,cz,rx,rz){const dx=(x-cx)/rx,dz=(z-cz)/rz;const d=Math.sqrt(dx*dx+dz*dz);
  return d>=1?0:ss(1,.52,d);}

const SX=7,SZ=-2,SYAW=0.17;
function inTown(x,z){return x>=18&&x<=54&&z>=-26&&z<=30;}
function terrainAt(x,z){
  let h=0;
  h=Math.max(h,24*pl(x,z,62,4,46,78));
  h=Math.max(h,22*pl(x,z,8,-58,58,17));
  h=Math.max(h,17*pl(x,z,34,58,26,14));
  h=Math.max(h,26*pl(x,z,-36,30,11,8));      /* lighthouse rock */
  h=Math.max(h,21*pl(x,z,-78,-56,44,26));     /* distant headland */
  h=Math.max(h,14*pl(x,z,-64,-22,16,10));
  const bay=pl(x,z,-14,-2,36,28);
  if(bay>0) h=Math.min(h,7-9*bay);
  const chan=pl(x,z,-32,20,17,13);
  if(chan>0) h-=6*chan;
  if(inTown(x,z)){ h=20+2*Math.min(3,Math.floor((x-18)/9)); }
  else if(x>50&&x<=66&&z>=-30&&z<=34){ h=Math.max(h,26+(x-50)*1.2); }
  const nz=(h>SL+1?3.2:1.2);
  h+=(fbm(x*.16+7.3,z*.16-3.1)-.5)*nz*(inTown(x,z)?0:1);
  return h;
}

/* ============================================================ terrain fill */
const M={
  granite:0x8d8a7c, granite2:0x6f6c62, pave:0xa8a08e, pave2:0x877f6d, sand:0xc9b689, sand2:0xab9b72,
  grass:0x6d8d55, grass2:0x54703f, dirt:0x7a6446, rock:0x74716a, mud:0x6d6f5f, shell:0xb3a98c,
  wall:0xe8dfc7, wall2:0xd6cbb1, wall3:0xdfc9b4, roofR:0x9e4b3a, roofS:0x485462, roofB:0x3a5f76,
  wood:0x6f4f34, wood2:0x55391f, deck:0x8b6b45, mast:0x5b4a33, hull:0x25303c, hull2:0x1b232d,
  stripe:0xc74a3a, sail:0xf2e9d3, sail2:0xbfae94, rig:0x3d3629, iron:0x39424d, brass:0xd9a441,
  glass:0x22313c, lamp:0xffd68a, flame:0xffeab4, crate:0xb08552, barrel:0x7a5a3a, rope:0x9d875d,
  white:0xf4efe4, tar:0x22262e, leaf:0x5f7f45, leaf2:0x74924e, trunk:0x4b3826, red:0xcf4a3c,
  green:0x3f9a6a, slate:0x4c5b66, chalk:0xf2eee2, boulder:0x6b6961, copper:0x7f9a8c
};

function buildTerrainRows(z0,z1){
  for(let z=z0;z<z1;z++){
    const wz=z-CZ;
    for(let x=0;x<GX;x++){
      const wx=x-CX;
      const h=terrainAt(wx,wz);
      const top=Math.floor(h);
      if(top<0||top>=GY)continue;
      const town=inTown(wx,wz);
      const aboveSea=(top+1)>SL;
      let prevH=terrainAt(wx+1,wz),prevH2=terrainAt(wx,wz+1);
      const steep=Math.abs(prevH-h)>1.4||Math.abs(prevH2-h)>1.4;
      for(let y=0;y<=top;y++){
        let c;const d=top-y;
        if(!aboveSea){
          c=(d===0)?mixc(M.shell,M.mud,clamp((SL-(top+1))/9,0,1)):mixc(M.dirt,M.granite2,clamp(d/7,0,1));
          c=jit(c,x,y,z,.10);
        } else if(top<=SL+2){
          c=(d===0)?jit(M.sand,x,y,z,.11):mixc(M.sand2,M.granite2,clamp(d/8,0,1));
        } else if(town){
          if(d===0){ c=(wx<=22)?jit(M.pave,x,y,z,.10):(fbm(x*.22,z*.22)>.56?jit(M.grass,x,y,z,.12):jit(M.pave2,x,y,z,.09)); }
          else if(d<3) c=mixc(M.granite,M.granite2,.4);
          else c=jit(M.granite2,x,y,z,.08);
        } else {
          if(steep&&d<5) c=jit(M.rock,x,y,z,.12);
          else if(d===0) c=(fbm(x*.3+2,z*.3-1)>.66)?jit(M.dirt,x,y,z,.12):jit(fbm(x*.09,z*.09)>.62?M.grass:M.grass2,x,y,z,.12);
          else if(d<4) c=mixc(M.dirt,M.rock,.45);
          else c=jit(M.granite2,x,y,z,.08);
        }
        put(x,y,z,c, (wx>=18&&wx<=22&&town)?TAG.QUAY:(town?TAG.TOWN:(top>30?TAG.HILL:(x<-50||z<-44?TAG.FAR:TAG.LAND))));
      }
    }
  }
}

/* ============================================================ harbour works */
function stoneRun(pts,topY,haz,tg){
  for(let i=0;i<pts.length-1;i++){
    const a=pts[i],b=pts[i+1];
    const len=Math.hypot(b[0]-a[0],b[1]-a[1]);const st=Math.max(1,Math.ceil(len));
    for(let s=0;s<=st;s++){
      const t=s/st;const cx=lerp(a[0],b[0],t),cz=lerp(a[1],b[1],t);
      for(let ox=-2;ox<=2;ox++)for(let oz=-2;oz<=2;oz++){
        const r=Math.hypot(ox,oz);if(r>2.2)continue;
        const wx=Math.round(cx+ox),wz=Math.round(cz+oz);
        const bed=Math.floor(terrainAt(wx,wz))+1;
        for(let y=bed;y<=topY-(r>1.6?1:0);y++){
          const c=(y>=topY-1)?jit(M.granite,wx,y,wz,.12):jit(M.boulder,wx,y,wz,.13);
          put(wx,y,wz,c,tg);
        }
      }
    }
  }
}
function tower(x,z,baseY,h,tg,r0,r1,banded,lampSize){
  const cx=Math.round(x),cz=Math.round(z);
  for(let y=baseY;y<baseY+h;y++){
    const t=(y-baseY)/h;const r=r0-(r0-r1)*t;
    for(let ox=-Math.ceil(r);ox<=Math.ceil(r);ox++)for(let oz=-Math.ceil(r);oz<=Math.ceil(r);oz++){
      const d=Math.hypot(ox,oz);if(d>r+0.25)continue;
      let c;
      const edge=d>r-1.05;
      if(banded){const band=Math.floor((y-baseY)/4)%2===0;
        c=edge?jit(band?M.white:M.stripe,cx,y,cz,.09):jit(band?M.chalk:M.mixRed||0xc76b52,cx,y,cz,.09);}
      else c=edge?jit(M.wall2,cx,y,cz,.1):jit(M.wall,cx,y,cz,.07);
      put(cx+ox,y,cz+oz,c,tg);
    }
  }
  /* gallery + lantern */
  const gy=baseY+h;
  for(let ox=-r1-1;ox<=r1+1;ox++)for(let oz=-r1-1;oz<=r1+1;oz++) put(cx+ox,gy,cz+oz,M.iron,tg);
  for(let y=gy+1;y<=gy+3;y++){
    const rr=(y===gy+3)?r1*0.5:r1*0.75;
    for(let ox=-Math.ceil(rr);ox<=Math.ceil(rr);ox++)for(let oz=-Math.ceil(rr);oz<=Math.ceil(rr);oz++){
      if(Math.hypot(ox,oz)>rr+.2)continue;
      put(cx+ox,y,cz+oz,y===gy+3?M.iron:M.lamp,tg);
    }
  }
  for(let ox=-2;ox<=2;ox++)for(let oz=-2;oz<=2;oz++) put(cx+ox,gy+4,cz+oz,M.copper,tg);
  return [cx,gy+2,cz];
}
function buildHarbour(){
  stoneRun([[16,27],[2,32],[-12,34],[-24,33],[-31,31]],20,1,TAG.BRK);
  /* rocks under the lighthouse */
  for(let x=-46;x<=-26;x++)for(let z=20;z<=40;z++){
    const h=terrainAt(x,z);if(h>SL+1)continue;
    const bed=Math.floor(h)+1;const d=Math.hypot(x+36,z-30);
    if(d>13)continue;
    const bh=Math.floor(lerp(SL+6,SL-3,d/13));
    for(let y=bed;y<=bh;y++) put(x,y,z,jit(M.boulder,x,y,z,.16),TAG.BRK);
  }
  const rockTop=Math.floor(terrainAt(-36,30));
  const lamp=tower(-36,30,rockTop+1,22,TAG.LIGHT,4.2,2.6,true);
  window.LAMP=lamp;
  /* little keeper's cottage on the rock */
  box(-33,rockTop+1,-30+-0,-31,rockTop+4,-32,M.wall,TAG.LIGHT);
  /* steps & jetty on the quay */
  for(let z=18;z<=23;z++){for(let y=SL;y<=20;y++){put(17,y,z,M.granite2,TAG.QUAY);put(16,y,z,jit(M.granite,16,y,z,.1),TAG.QUAY);}}
  const jy=[-4,2,10];
  jy.forEach((zz,i)=>{
    const len=6+(i%2)*3;
    for(let x=11;x<=17;x++)for(let z=zz;z<zz+3;z++) put(x,20,z,jit(M.deck,x,20,z,.11),TAG.JETTY);
    for(let x=11;x<=17;x+=3)for(let z=zz;z<zz+3;z+=2){for(let y=Math.floor(terrainAt(x,z))+1;y<20;y++)put(x,y,z,M.wood2,TAG.JETTY);}
  });
  /* bollards + lamps along the quay */
  for(let z=-22;z<=26;z+=5){
    const wx=18;put(wx,21,z,M.granite2,TAG.QUAY);put(wx,22,z,jit(M.granite,wx,22,z,.1),TAG.QUAY);
    if((z+22)%10===0){
      for(let y=21;y<=25;y++)put(wx,y,z,M.iron,TAG.QUAY);
      box(wx-1,26,z-1,wx+1,27,z+1,M.lamp,TAG.QUAY);
      put(wx,28,z,M.glass,TAG.QUAY);
      lamps.push([wx+0.5,26.6,z+0.5,6.5]);
    }
  }
  /* crane x2 */
  crane(19,4,-1);crane(19,-14,-1);
  /* warehouse row */
  const wh=[[23,-18],[23,-8],[23,2],[23,12]];
  wh.forEach((p,i)=>warehouse(p[0],p[1],i));
  /* cargo on the quay */
  for(let i=0;i<26;i++){
    const z=-20+Math.floor(rnd()*44), x=19+Math.floor(rnd()*3);
    if(rnd()<.5) cratePile(x,21,z); else barrelRow(x,21,z);
  }
  netRack(20,-22); netRack(20,24);
  /* tide mark */
  for(let y=SL+1;y<=SL+3;y++)put(18,y,6,M.stripe,TAG.QUAY);
  /* figures on the quay */
  person(20,21,-2,0x6c5a44,0xd8c6a6);person(21,21,8,0x3f5b6b,0xe0cfae);person(19,21,16,0x7a4a3a,0xd8c6a6);
  dog(22,21,11);
}
function crane(wx,wz,dir){
  const g=Math.floor(terrainAt(wx,wz))+1;
  for(let y=g;y<=g+3;y++){put(wx,y,wz,M.wood,TAG.CRANE);put(wx+1,y,wz,M.wood2,TAG.CRANE);}
  for(let y=g+3;y<=g+6;y++)for(let ox=0;ox<=1;ox++)for(let oz=-1;oz<=1;oz++)put(wx+ox,y,wz+oz,M.wood2,TAG.CRANE);
  const by=g+7;
  for(let x=wx;x>=wx-6;x--){put(x,by,wz,M.wood,TAG.CRANE);put(x,by+1,wz,M.iron,TAG.CRANE);}
  put(wx-6,by,wz,M.brass,TAG.CRANE);
  window.CRANE={ax:wx-6,y:by,z:wz};
}
function warehouse(x,z,i){
  const g=Math.floor(terrainAt(x,z))+1;
  const w=4,d=7,h=i===0?7:6;
  const wall=i%2?M.wall2:M.chalk, roof=i===0?M.slate:M.roofS;
  box(x,g,z-3,x+w,g+h-1,z+d-3,wall,TAG.WARE);
  for(let t=0;t<h;t++){
    const y=g+t;
    for(let k=0;k<=d-1;k++)for(let s=0;s<=w;s++){
      if(s===0||s===w){}
    }
  }
  /* windows */
  for(let t=2;t<=h-2;t+=2){
    for(let k=-1;k<d-3;k+=2){
      put(x,t,g+0+0,0,0);
      put(x,g+t,z-3+k,M.glass,TAG.WARE);
      put(x+w,g+t,z-3+k,M.glass,TAG.WARE);
    }
  }
  /* big door */
  box(x,g,z-3,x+1,g+2,z-3+2,M.wood2,TAG.WARE);
  /* stepped roof */
  for(let t=0;t<=2;t++){
    const y=g+h+t;
    for(let s=-t;s<=w+t;s++)for(let k=-1-t;k<=d-1+t;k++){
      if(s<-0||s>w) {}
      put(x+s? x+s:x,y,z-3+k, (Math.abs(s)<0?0:roof), TAG.WARE);
    }
  }
  /* chimney on the chandlery */
  if(i===0){ for(let y=g+h;y<=g+h+6;y++)put(x+3,y,z+1,jit(M.granite2,x,y,z,.1),TAG.WARE);
    window.SMOKE=[x+3.5,g+h+7,z+1.5]; }
}
function cratePile(x,y,z){
  const n=1+Math.floor(rnd()*3);
  for(let i=0;i<n;i++)for(let j=0;j<=i;j++){
    const cx=x+j*2,cz=z+i;
    box(cx,y+i*2,cz,cx+1,y+i*2+1,cz+1,jit(M.crate,cx,y+i*2,cz,.14),TAG.CARGO);
    put(cx,y+i*2,cz,M.rope,TAG.CARGO);
  }
}
function barrelRow(x,y,z){
  for(let i=0;i<3;i++){const bx=x+i*2;box(bx,y,z,bx+1,y+1,z,M.barrel,TAG.CARGO);put(bx,y+1,z+0,M.iron,TAG.CARGO);}
}
function netRack(x,z){
  for(let i=0;i<4;i++){const bx=x,bz=z+i*2;put(bx,21,bz,M.wood2,TAG.QUAY);put(bx,22,bz,M.wood2,TAG.QUAY);}
  for(let i=0;i<3;i++)put(x,22,z+1+i*2,M.rope,TAG.QUAY);
}
function person(x,y,z,c1,c2){
  put(x,y,z,M.tar,TAG.TOWN);put(x,y+1,z,M.tar,TAG.TOWN);
  put(x,y+2,z,c1,TAG.TOWN);put(x,y+3,z,c2,TAG.TOWN);
}
function dog(x,y,z){box(x,y,z,x+1,y+1,z,M.wood2,TAG.TOWN);put(x,y+2,z,M.wood,TAG.TOWN);}
const lamps=[];

/* ============================================================ town */
function house(x,z,w,d,h,wall,roof,tg){
  const g=Math.floor(terrainAt(x,z))+1;
  box(x,g,z,x+w-1,g+h-1,z+d-1,wall,tg);
  /* roof */
  const steps=Math.ceil(Math.min(w,d)/2)+1;
  for(let t=0;t<steps;t++){
    const y=g+h+t;
    for(let s=t;s<=w-1-t;s++)for(let k=-1;k<=d;k++){
      const c=(k<0||k>d-1)?roof:((s===0||s===w-1)?roof:jit(M.wall2,x,y,z,.06));
      put(x+s,y,z+k,roof,tg);
    }
    if(t===0)for(let k=0;k<d;k++){put(x-1,y,z+k,roof,tg);put(x+w-1+1,y,z+k,roof,tg);}
  }
  /* windows */
  for(let t=2;t<=h-1;t+=2)for(let k=1;k<d-1;k+=2){
    put(x,g+t,z+k,M.glass,tg);put(x+w-1,g+t,z+k,M.glass,tg);}
  for(let k=0;k<w;k++)put(x+k,g+1,z+0,M.wood2,tg);
  /* chimney */
  if(rnd()<.7){const cx=x+Math.floor(w/2),cz=z+Math.floor(d/2);
    for(let y=g+h;y<=g+h+3;y++)put(cx,y,cz,M.granite2,tg);}
}
function buildTown(){
  /* lattice houses on terraces */
  for(let x=28;x<=52;x+=7)for(let z=-24;z<=26;z+=6){
    if(rnd()<.28)continue;
    const jx=x+Math.floor(rnd()*2)-1, jz=z+Math.floor(rnd()*2)-1;
    if(jx<27||jx>51)continue;
    const w=3+Math.floor(rnd()*3),d=3+Math.floor(rnd()*3);
    const h=3+Math.floor(rnd()*2);
    const wall=[M.wall,M.chalk,M.wall3,M.wall2][Math.floor(rnd()*4)];
    const roof=[M.roofR,M.roofS,M.roofB][Math.floor(rnd()*3)];
    house(jx,jz,w,d,h,wall,roof,TAG.TOWN);
  }
  /* church on terrace 3 */
  const cx=40,cz=-14,g=Math.floor(terrainAt(cx,cz))+1;
  box(cx,g,cz-4,cx+8,g+5,cz+4,M.chalk,TAG.CHURCH);
  for(let t=0;t<3;t++)for(let s=-t;s<=8+t;s++)for(let k=-1-t;k<=5+t;k++)put(cx+s,g+6+t,cz+k,M.roofS,TAG.CHURCH);
  tower(cx+7,cz,g,16,TAG.CHURCH,2.4,1.6,false);
  box(cx,g+2,cz-4,cx+2,g+4,cz-4,M.wood2,TAG.CHURCH);
  for(let t=1;t<=4;t+=2)for(let k=-2;k<=3;k+=2){put(cx,t+g,cz+k,M.glass,TAG.CHURCH);put(cx+8,t+g,cz+k,M.glass,TAG.CHURCH);}
  /* retaining-wall stairs */
  [14,-10,22].forEach(z=>{for(let x=26;x<=28;x++)put(x,21,z,M.granite,TAG.TOWN);
    for(let x=34;x<=36;x++)put(x,23,z,M.granite,TAG.TOWN);});
  /* trees */
  for(let i=0;i<20;i++){
    const x=26+Math.floor(rnd()*28),z=-26+Math.floor(rnd()*54);
    if(!inTown(x,z))continue;const g2=Math.floor(terrainAt(x,z))+1;
    if(col[gi(x,g2,z)]||col[gi(x,g2+1,z)])continue;
    const h=2+Math.floor(rnd()*2);
    for(let y=0;y<h;y++)put(x,g2+y,z,M.trunk,TAG.TOWN);
    const r=1+(rnd()>.5?1:0);
    for(let ox=-r;ox<=r;ox++)for(let oz=-r;oz<=r;oz++)for(let oy=0;oy<=r;oy++){
      if(Math.hypot(ox,oz)>r+.4&&oy>0)continue;
      put(x+ox,g2+h+oy,z+oz,jit(rnd()>.4?M.leaf:M.leaf2,x+ox,g2+h+oy,z+oz,.16),TAG.TOWN);
    }
  }
  /* windmill on the ridge */
  const mx=56,mz=-24,gm=Math.floor(terrainAt(mx,mz))+1;
  for(let y=gm;y<gm+7;y++){const r=3-(y-gm)*0.28;
    for(let ox=-Math.ceil(r);ox<=Math.ceil(r);ox++)for(let oz=-Math.ceil(r);oz<=Math.ceil(r);oz++){
      if(Math.hypot(ox,oz)>r+.2)continue;
      put(mx+ox,y,mz+oz,((y-gm)%3===0)?jit(M.wall,mx,y,mz,.08):jit(M.wall2,mx,y,mz,.08),TAG.MILL);}}
  box(mx-2,gm+7,mz-2,mx+2,gm+8,mz+2,M.wood2,TAG.MILL);
  box(mx-1,gm+9,mz-1,mx+1,gm+9,mz+1,M.wood,TAG.MILL);
  window.MILL=[mx+0.5,gm+9.5,mz+0.5];
  /* cottages on the far north shore */
  [[-14,-44],[-6,-46],[4,-42]].forEach(p=>{house(p[0],p[1],3,3,3,M.wall2,M.roofR,TAG.FAR);});
  for(let x=-18;x<=-12;x++)for(let z=-40;z<=-38;z++)put(x,SL+1,z,jit(M.deck,x,SL+1,z,.1),TAG.JETTY);
  /* beacon on far headland */
  tower(-78,-56,Math.floor(terrainAt(-78,-56))+1,9,TAG.FAR,2,1.2,false);
}

/* ============================================================ ship (local space) */
class VSet{constructor(){this.m=new Map();}
  set(x,y,z,c,t){x=Math.round(x);y=Math.round(y);z=Math.round(z);
    this.m.set(x+','+y+','+z,{x,y,z,c,t,a:0});}
  setA(x,y,z,c,t,a){x=Math.round(x);y=Math.round(y);z=Math.round(z);
    this.m.set(x+','+y+','+z,{x,y,z,c,t,a});}}
function sline(s,a,b,c,t){const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])*2.2);
  for(let i=0;i<=n;i++){const k=i/n;s.set(lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k),c,t);}}
function strip(s,a,b,c,t,th){const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])*2.4);
  for(let i=0;i<=n;i++){const k=i/n;const x=lerp(a[0],b[0],k),y=lerp(a[1],b[1],k),z=lerp(a[2],b[2],k);
    for(let ox=0;ox<(th||1);ox++)for(let oy=0;oy<(th||1);oy++)s.set(x+ox,y+oy,z,Math.floor(0),t);
    for(let ox=0;ox<(th||1);ox++)for(let oy=0;oy<(th||1);oy++)s.set(x+ox,y+oy,z,c,t);}}
function sail(s,z0,yTop,yBot,hw,bulge,c,t){
  const N=Math.max(6,Math.round(hw*2*3)),M2=Math.max(5,Math.round((yTop-yBot)*1.6));
  for(let i=0;i<=N;i++){const u=i/N*2-1;const x=u*hw;
    const foot=yBot-(1-u*u)*1.3;
    for(let j=0;j<=M2;j++){const v=j/M2;
      const y=yTop-(yTop-foot)*v;
      const z=z0+bulge*(1-u*u)*(0.4+0.6*Math.sin(v*Math.PI));
      s.setA(x,y,z,jit(c,x+40,y,z,.07),t,0.42);}
  }
}
function tri3(s,A,B,C,c,t){const N=26;const ux=B[0]-A[0],uy=B[1]-A[1],uz=B[2]-A[2];
  const vx=C[0]-A[0],vy=C[1]-A[1],vz=C[2]-A[2];
  for(let i=0;i<=N;i++)for(let j=0;j<=N;j++){let a=i/N,b=j/N;if(a+b>1)continue;
    s.setA(A[0]+ux*a+vx*b,A[1]+uy*a+vy*b,A[2]+uz*a+vz*b,c,t,0.42);}}
function shipHalfW(z){
  if(z<=-16)return 3.9;
  if(z<-12)return lerp(3.9,4.7,(z+16)/4);
  if(z<5)return 4.7+0.4*Math.sin((z+12)/17*Math.PI);
  if(z<17)return lerp(4.9,0.5,(z-5)/12);
  return 0;}
function buildShip(){
  const s=new VSet();const T=TAG.SHIP;
  const keel=-4,deck=3;
  for(let z=-16;z<=17;z++){
    const hw=shipHalfW(z);if(hw<0.3)continue;
    for(let y=keel;y<=deck;y++){
      const t=(y-keel)/(deck-keel);const w=hw*(0.5+0.5*t);
      for(let x=-Math.floor(w);x<=Math.floor(w);x++){
        let c=y<0?M.hull2:M.hull;
        if(y===0)c=M.stripe;
        if(y===1&&Math.abs(x)>w-1.4)c=M.chalk;
        s.set(x,y,z,jit(c,x,y,z,.09),T);
      }
    }
    /* deck + bulwark */
    for(let x=-Math.floor(hw);x<=Math.floor(hw);x++){
      s.setA(x,deck+1,z,jit(M.deck,x,deck+1,z,.13),T,0);}
    if(Math.abs(x)>=hw-1.2){}
    for(let x=-Math.floor(hw);x<=Math.floor(hw);x++){
      if(Math.hypot(x-0,0)>0&&Math.abs(x)>hw-1.3) s.set(x,deck+2,z,jit(M.wood,x,deck+2,z,.1),T);
    }
  }
  /* bow figurehead + trailboards */
  for(let z=17;z<=19;z++)put0(s,0,2,z,M.chalk,T);
  s.set(0,3,18,M.brass,T);s.set(0,4,17,M.chalk,T);
  /* poop cabin aft */
  for(let x=-3;x<=3;x++)for(let z=-15;z<=-6;z++){
    for(let y=deck+2;y<=deck+5;y++){
      const edge=(Math.abs(x)===3||z===-15||z===-6);
      let c=edge?M.wall2:M.wall;
      if(edge&&y===deck+3&&((z+15)%3===0&&Math.abs(x)<3)) c=M.glass;
      s.set(x,y,z,jit(c,x,y,z,.08),T);
    }}
  for(let x=-3;x<=3;x++)for(let z=-15;z<=-6;z++)s.setA(x,deck+6,z,jit(M.deck,x,deck+6,z,.12),T,0);
  /* forecastle */
  for(let x=-3;x<=3;x++)for(let z=9;z<=14;z++){for(let y=deck+2;y<=deck+3;y++)s.set(x,y,z,M.wood2,T);
    s.setA(x,deck+4,z,M.deck,T,0);}
  /* hatch & deck cargo */
  box0(s,-2,deck+2,0,1,deck+3,2,M.crate,T);
  box0(s,-4,deck+2,-3,-3,deck+3,-2,M.barrel,T);
  box0(s,3,deck+2,4,4,deck+3,5,M.barrel,T);
  s.set(0,deck+2,-2,M.iron,T);
  /* ship's boat stowed */
  for(let z=-1;z<=4;z++)for(let x=-1;x<=1;x++)s.set(x,deck+2,z+ -0.5+0,M.wood,T);
  /* masts + yards */
  const masts=[[8,32,'fore'],[-1,38,'main'],[-11,28,'mizzen']];
  const rig=[];
  masts.forEach(mp=>{
    const [mz,mh,name]=mp;
    for(let y=deck+2;y<=mh;y++){
      const t=(y-deck)/(mh-deck);const r=Math.max(0.35,0.9-t*0.6);
      for(let ox=-Math.round(r);ox<=Math.round(r);ox++)for(let oz=-Math.round(r);oz<=Math.round(r);oz++){
        if(Math.hypot(ox,oz)>r+.3)continue;
        s.set(mz+ox,y,mz===0?0:0,0,0);
        s.set(ox+mz*0,y,0,0,0);
      }
      s.set(0,y,mz,jit(M.mast,0,y,mz,.1),T);
      if(y%7===0)s.set(1,y,mz,M.wood2,T);
    }
    s.set(0,mh+1,mz,M.brass,T);
    const yl=name==='mizzen'?5:7;
    const levels=name==='main'?[[13,1],[22,0],[29,1]]:(name==='fore'?[[12,1],[20,0]]:[[14,1],[21,1]]);
    levels.forEach(L=>{
      const yy=L[0], set=L[1];
      const len=yy>25?yl-2:yl;
      for(let x=-len;x<=len;x++){s.set(x,yy,mz,jit(M.mast,x,yy,mz,.1),T);
        if(Math.abs(x)===len)s.set(x,yy,mz,M.wood2,T);}
      if(set)sail(s,mz,yy-1,yy-7.5,len-0.4,2.6,M.sail,T);
      else {for(let x=-len;x<=len;x++)s.set(x,yy-1,mz,M.sail2,T);}
    });
  });
  /* spanker (fore-aft) */
  for(let y=9;y<=19;y++){
    const z=-11+ -0;const lee=-16+(y-9)*0.62;
    for(let zz=lee;zz<=-11;zz++)s.setA(-1,y,zz,M.sail,T,0.42);
  }
  for(let z=-16;z<=-11;z++)s.set(0,8,z,M.mast,T);
  /* bowsprit */
  for(let z=17;z<=26;z++){s.set(0,Math.max(4,10-(z-17)*0.35),z,jit(M.mast,0,10,z,.1),T);}
  /* jibs */
  tri3(s,[0,10,25],[0,30,8],[0,12,17],M.sail,T);
  tri3(s,[0,13,22],[0,25,8],[0,15,14],M.sail,T);
  /* stays & shrouds */
  sline(s,[0,38,-1],[0,10,25],M.rig,T);
  sline(s,[0,38,-1],[0,32,8],M.rig,T);
  sline(s,[0,32,8],[0,16,-6],M.rig,T);
  sline(s,[0,28,-11],[0,38,-1],M.rig,T);
  sline(s,[0,28,-11],[0,7,-15],M.rig,T);
  masts.forEach(mp=>{const mz=mp[0],mh=mp[1];
    [5,-5].forEach(sx=>{sline(s,[0,mh-2,mz],[sx,deck+2,mz],M.rig,T);
      sline(s,[0,mh-4,mz],[sx*0.8,deck+2,mz-1],M.rig,T);});
    sline(s,[0,mh,mz],[0,deck+2,mz],M.rig,T);
  });
  /* crew on deck */
  [[2,deck+2,4],[-2,deck+2,-8],[0,deck+7,-10]].forEach(p=>{
    s.set(p[0],p[1],p[2],M.tar,T);s.set(p[0],p[1]+1,p[2],0x7c6a52,T);s.set(p[0],p[2]+0,p[2],0,0);
    s.set(p[0],p[1]+2,p[2],0xe2cfae,T);});
  return s;
}
function put0(s,x,y,z,c,t){s.set(x,y,z,c,t);}
function box0(s,x0,y0,z0,x1,y1,z1,c,t){for(let x=Math.min(x0,x1);x<=Math.max(x0,x1);x++)
  for(let y=Math.min(y0,y1);y<=Math.max(y0,y1);y++)for(let z=Math.min(z0,z1);z<=Math.max(z0,z1);z++)s.set(x,y,z,c,t);}

/* merge a VSet into world (occluder + tag) and produce a render buffer */
function mergeSet(s,mat,renderList,tagOverride){
  for(const v of s.m.values()){
    const w=tp(mat,[v.x,v.y,v.z]);
    const gx=Math.round(w[0])+CX, gy=Math.round(w[1]), gz=Math.round(w[2])+CZ;
    if(inb(gx,gy,gz)){ putOcc(gx,gy,gz,v.c,v.t); v.wx=gx-CX;v.wy=gy;v.wz=gz-CZ; }
  }
  return s;
}

/* ============================================================ small craft */
function dinghy(len,w,c,t){const s=new VSet();
  for(let z=-len;z<=len;z++){const hw=(z<-len+2)?1:Math.max(1,w-Math.max(0,z)*0.25);
    for(let x=-hw;x<=hw;x++){s.set(x,-1,z,M.wood,t);if(Math.abs(x)===hw)s.set(x,0,z,M.wood2,t);}
    if(z>-len+1&&z<len)for(let x=-hw+1;x<=hw-1;x++)s.set(x,0,z,jit(M.deck,x,0,z,.12),t);}
  for(let i=0;i<2;i++)s.set(2+i,-0,-1,M.mast,t);
  return s;}
function coble(){const s=new VSet();const T=TAG.BOAT;
  for(let z=-5;z<=5;z++){const hw=Math.max(1,3-Math.max(0,z-1)*0.4);
    for(let x=-hw;x<=hw;x++){s.set(x,-1,z,jit(M.wood2,x,-1,z,.1),T);
      if(Math.abs(x)===hw)s.set(x,0,z,M.wood,T);}}
  for(let x=-2;x<=2;x++)s.set(x,0,0,M.deck,T);
  for(let y=1;y<=9;y++)s.set(0,y,-1,jit(M.mast,0,y,-1,.1),T);
  sail(s,-1,8,3,2.4,1.6,M.sail2,T);
  box0(s,-2,1,2,1,2,4,M.crate,T);
  return s;}
function tug(){const s=new VSet();const T=TAG.TUG;
  for(let z=-6;z<=6;z++){const hw=(z>4)?2:3;
    for(let x=-hw;x<=hw;x++){s.set(x,-1,z,M.hull2,T);
      if(z>4)s.set(x,0,z,M.hull,T);}}
  box0(s,-2,0,2,2,2,5,M.white,T);
  box0(s,-2,1,-3,2,1,1,M.hull,T);
  for(let y=1;y<=6;y++)s.set(0,y,0,M.tar,T);
  s.set(1,6,0,M.brass,T);s.set(0,2,-5,M.iron,T);
  return s;}
function buoy(c,flagC){const s=new VSet();
  for(let y=-2;y<=0;y++){const r=1.2-y*0.3;for(let x=-Math.round(r);x<=Math.round(r);x++)for(let z=-Math.round(r);z<=Math.round(r);z++)
    if(Math.hypot(x,z)<=r+.2)s.set(x,y,z,c,TAG.SEA);}
  s.set(0,1,0,M.iron,TAG.SEA);s.set(0,2,0,flagC,TAG.SEA);
  return s;}

/* ============================================================ clouds */
function buildClouds(){
  const list=[];
  for(let i=0;i<26;i++){
    const cx=-30+rnd()*90, cz=-70+rnd()*130, cy=42+rnd()*12;
    const rx=6+rnd()*13, rz=4+rnd()*9, ry=2+rnd()*3;
    for(let x=-rx;x<=rx;x++)for(let y=-ry;y<=ry;y++)for(let z=-rz;z<=rz;z++){
      const d=(x*x)/(rx*rx)+(y*y)/(ry*ry*1.6)+(z*z)/(rz*rz);
      if(d>1||rnd()<d*0.35)continue;
      const top=y>0;
      list.push([cx+x,cy+y,cz+z, top?mixc(0xf6f8fb,0xffffff,0.4+0.3*rnd()):mixc(0x93a4b8,0xc7d2dd,0.3+rnd()*0.4)]);
      list.push([cx+x-120,cy+y,cz+z,list[list.length-1][4]]);
    }
  }
  return list;
}

/* ============================================================ water */
let waterList=[];let distArr;
function buildWater(){
  distArr=new Uint8Array(GX*GZ).fill(255);
  const q=[];
  for(let z=0;z<GZ;z++)for(let x=0;x<GX;x++){
    const h=terrainAt(x-CX,z-CZ);
    if(Math.floor(h)+1>SL){distArr[z*GX+x]=0;q.push(x,z);}
  }
  let head=0;
  while(head<q.length){const x=q[head++],z=q[head++];const d=distArr[z*GX+x];
    if(d>40)continue;
    const nb=[[1,0],[-1,0],[0,1],[0,-1]];
    for(const [ox,oz] of nb){const nx=x+ox,nz=z+oz;
      if(nx<0||nz<0||nx>=GX||nz>=GZ)continue;
      if(distArr[nz*GX+nx]>d+1){distArr[nz*GX+nx]=d+1;q.push(nx,nz);}}}
  for(let z=0;z<GZ;z++)for(let x=0;x<GX;x++){
    const h=terrainAt(x-CX,z-CZ);const bed=Math.floor(h)+1;
    if(bed>=SL)continue;
    waterList.push(x-CX,bed,z-CZ,Math.min(63,distArr[z*GX+x]),(SL-bed));
  }
}

/* ============================================================ extraction */
let surfIdx=[];
function extractChunk(x0,x1){
  for(let z=z0;z<z1;z++)for(let x=0;x<GX;x++)for(let y=0;y<GY;y++){
    const i=gi(x,y,z);
    if(!col[i]||(flg[i]&1))continue;
    if(solid(x+1,y,z)&&solid(x-1,y,z)&&solid(x,y+1,z)&&solid(x,y-1,z)&&solid(x,y,z+1)&&solid(x,y,z-1))continue;
    surfIdx.push(i);
  }
}
const FACEN=[[0,1,0],[0,-1,0],[1,0,0],[-1,0,0],[0,0,1],[0,0,-1]];
function tangents(n){if(n[1]!==0)return [[1,0,0],[0,0,1]];if(n[0]!==0)return [[0,1,0],[0,0,1]];return [[1,0,0],[0,1,0]];}
function faceAO(x,y,z,f){
  const n=FACEN[f],t=tangents(n);
  const fx=x+n[0],fy=y+n[1],fz=z+n[2];
  const s1=solid(fx+t[0][0],fy+t[0][1],fz+t[0][2]),s2=solid(fx-t[0][0],fy-t[0][1],fz-t[0][2]);
  const s3=solid(fx+t[1][0],fy+t[1][1],fz+t[1][2]),s4=solid(fx-t[1][0],fy-t[1][1],fz-t[1][2]);
  const c1=solid(fx+t[0][0]+t[1][0],fy+t[0][1]+t[1][1],fz+t[0][2]+t[1][2]);
  const c2=solid(fx+t[0][0]-t[1][0],fy+t[0][1]-t[1][1],fz+t[0][2]-t[1][2]);
  const c3=solid(fx-t[0][0]+t[1][0],fy-t[0][1]+t[1][1],fz-t[0][2]+t[1][2]);
  const c4=solid(fx-t[0][0]-t[1][0],fy-t[0][1]-t[1][1],fz-t[0][2]-t[1][2]);
  let a=((1-Math.min(3,s1+s2+c1))+(1-Math.min(3,s2+s3+c2))+(1-Math.min(3,s3+s4+c3))+(1-Math.min(3,s1+s4+c4)))/12;
  return lerp(0.42,1,a);
}

/* ============================================================ GL */
const cv=document.getElementById('c');
let gl=cv.getContext('webgl2',{antialias:true,alpha:false,powerPreference:'high-performance'});
let GL2=!!gl,EXT=null;
if(!GL2){gl=cv.getContext('webgl',{antialias:true,alpha:false});EXT=gl&&gl.getExtension('ANGLE_instanced_arrays');}
if(!gl||!GL2&&!EXT){document.getElementById('lstep').textContent='WebGL with instancing is required.';}
const setDiv=(i,d)=>GL2?gl.vertexAttribDivisor(i,d):EXT.vertexAttribDivisorANGLE(i,d);
const drawDiv=(m,n,t,c)=>GL2?gl.drawElementsInstanced(m,n,t,c):EXT.drawElementsInstancedANGLE(m,n,t,c);

function sh(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(s),src);return s;}
function prog(vs,fs,locs){const p=gl.createProgram();
  gl.attachShader(p,sh(gl.VERTEX_SHADER,vs));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,fs));
  for(const k in locs)gl.bindAttribLocation(p,locs[k],k);
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))console.error(gl.getProgramInfoLog(p));
  p.u={};const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);
  for(let i=0;i<n;i++){const info=gl.getActiveUniform(p,i);p.u[info.name.replace('[0]','')]=gl.getUniformLocation(p,info.name);}
  return p;}

const LIGHT=`
uniform vec3 uSunDir,uSunCol,uAmbCol,uSkyTop,uSkyHor,uCamPos;
uniform float uSunI,uAmb,uNight,uFog,uTime;
vec3 fogCol(vec3 d){
  vec3 c=mix(uSkyHor,uSkyTop,clamp(d.y*1.5,0.0,1.0));
  c+=uSunCol*pow(max(dot(d,uSunDir),0.0),9.0)*0.22*uSunI;
  return c;
}`;

const VOXV=`
attribute vec3 aPos;attribute vec3 aNor;attribute vec3 aOff;attribute vec4 aCol;
attribute vec3 aAOa;attribute vec3 aAOb;attribute float aSh;
uniform mat4 uVP,uNM,uModel;
${LIGHT}
varying vec4 vCol;varying vec3 vWP,vN;varying float vFog,vAO;
void main(){
  vec4 wp=uModel*vec4(aOff+aPos,1.0);
  vWP=wp.xyz;
  vec3 n=normalize(vec3(dot(uNM[0],vec4(aNor,0.0)),dot(uNM[1],vec4(aNor,0.0)),dot(uNM[2],vec4(aNor,0.0))));
  vN=n;
  vec3 w=n*n;
  float py=max(n.y,0.0),ny=max(-n.y,0.0),px=max(n.x,0.0),nx=max(-n.x,0.0),pz=max(n.z,0.0),nz=max(-n.z,0.0);
  float ao=(aAOa.x*py+aAOa.y*ny+aAOa.z*px+aAOb.x*nx+aAOb.y*pz+aAOb.z*nz);
  vAO=clamp(ao,0.35,1.25);
  vCol=aCol;
  float d=length(wp.xyz-uCamPos);
  vFog=clamp(1.0-exp(-uFog*d),0.0,1.0);
  gl_Position=uVP*wp;
}`;
const VOXF=`
precision highp float;
varying vec4 vCol;varying vec3 vWP,vN;varying float vFog,vAO;
${LIGHT}
void main(){
  vec3 n=vN;
  float ndl=max(dot(n,uSunDir),0.0);
  float hard=smoothstep(0.03,0.32,ndl);
  vec3 sun=uSunCol*ndl*uSunI*(0.30+0.70*hard);
  vec3 hemi=uAmbCol*mix(0.55,1.0,clamp(n.y*0.5+0.5,0.0,1.0))*uAmb;
  hemi+=uSkyHor*0.16*pow(1.0-abs(n.y),3.0);
  vec3 base=vCol.rgb;
  float em=smoothstep(0.62,0.95,vCol.a);
  float tr=smoothstep(0.02,0.42,vCol.a);
  vec3 lit=base*(sun*max(vSh(),0.0)+hemi*vAO);
  /* translucent canvas lit from behind */
  float back=pow(max(dot(-n,uSunDir),0.0),1.6);
  lit+=base*uSunCol*back*tr*0.85*uSunI;
  lit+=base*uSkyTop*tr*0.12;
  float flick=1.0+0.13*sin(uTime*11.0+vWP.x*3.0+vWP.y*2.0)+0.06*sin(uTime*23.0+vWP.z);
  vec3 glow=min(base*2.0*flick+vec3(0.32,0.22,0.08),vec3(1.25));
  lit=mix(lit,glow,em*clamp(0.35+uNight,0.0,1.0));
  vec3 d=normalize(vWP-uCamPos);
  gl_FragColor=vec4(mix(lit,fogCol(d),vFog),1.0);
}
float vSh(){return 1.0;}
`;
/* shadow attribute is folded below via a hack-free rewrite */
const VOXF_REAL=`
precision highp float;
varying vec4 vCol;varying vec3 vWP,vN;varying float vFog,vAO;
attribute float aSh2;
${LIGHT}
uniform float uShOn;
void main(){
  vec3 n=vN;
  float ndl=max(dot(n,uSunDir),0.0);
  float hard=smoothstep(0.03,0.32,ndl);
  float sh=mix(1.0,vShf(),uShOn);
  vec3 sun=uSunCol*ndl*uSunI*(0.32+0.68*hard)*sh;
  vec3 hemi=uAmbCol*mix(0.58,1.0,clamp(n.y*0.5+0.5,0.0,1.0))*uAmb*(0.62+0.38*sh);
  hemi+=uSkyHor*0.18*pow(1.0-abs(n.y),3.0);
  vec3 base=vCol.rgb;
  float em=smoothstep(0.62,0.95,vCol.a);
  float tr=smoothstep(0.02,0.42,vCol.a);
  vec3 lit=base*(sun+hemi*vAO);
  float back=pow(max(dot(-n,uSunDir),0.0),1.5);
  lit+=base*uSunCol*back*tr*0.85*uSunI*sh;
  lit+=base*uSkyTop*tr*0.14;
  float flick=1.0+0.14*sin(uTime*11.0+vWP.x*3.0+vWP.y*2.0)+0.06*sin(uTime*23.0+vWP.z);
  vec3 glow=min(base*2.1*flick+vec3(0.34,0.24,0.08),vec3(1.25));
  lit=mix(lit,glow,em*clamp(0.32+uNight,0.0,1.0));
  vec3 d=normalize(vWP-uCamPos);
  gl_FragColor=vec4(mix(lit,fogCol(d),vFog),1.0);
}`;
const VOXV_REAL=VOXV.replace('varying float vFog,vAO;','varying float vFog,vAO,vShf;')
  .replace('vAO=clamp(ao,0.35,1.25);','vAO=clamp(ao,0.35,1.25);\n  vShf=aSh;');
const SKYV=`attribute vec2 aP;varying vec2 vP;void main(){vP=aP;gl_Position=vec4(aP,0.0,1.0);}`;
const SKYF=`precision highp float;varying vec2 vP;
uniform vec3 uCamPos,uFwd,uRight,uUp,uSkyTop,uSkyMid,uSkyHor,uSunDir,uSunCol;
uniform float uSunI,uNight,uTime,uTan,uAsp;
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+34.345);return fract(p.x*p.y);}
void main(){
  vec3 d=normalize(uFwd+uRight*vP.x*uTan*uAsp+uUp*vP.y*uTan);
  float y=clamp(d.y,-1.0,1.0);
  vec3 c=mix(uSkyHor,uSkyMid,smoothstep(-0.03,0.20,y));
  c=mix(c,uSkyTop,smoothstep(0.16,0.85,y));
  c=mix(c,uSkyHor*0.82,smoothstep(0.0,-0.25,y));
  float s=max(dot(d,uSunDir),0.0);
  c+=uSunCol*pow(s,60.0)*0.55*uSunI;
  c+=uSunCol*pow(s,7.0)*0.14*uSunI;
  float e=mix(0.9972,0.9988,uNight);
  c+=uSunCol*smoothstep(e,e+0.0016,s)*1.35;
  if(uNight>0.02){
    vec2 g=floor(vec2(atan(d.x,d.z)*30.0,d.y*46.0));
    float n=h21(g),n2=h21(g+7.3);
    float tw=0.6+0.4*sin(uTime*2.2+n*30.0);
    float st=step(0.982-n2*0.012,n)*tw*uNight*smoothstep(0.0,0.35,d.y);
    c+=vec3(0.85,0.9,1.0)*st*0.9;
  }
  gl_FragColor=vec4(c,1.0);
}`;
const WV=`
attribute vec3 aPos;attribute vec3 aNor;attribute vec3 aWP;attribute vec4 aInfo;attribute float aSh;
uniform mat4 uVP;uniform float uTime,uWaves;uniform vec4 uWake[3];
${LIGHT}
varying vec3 vWP,vN,vBase;varying float vFoam,vFog,vShf,vDepth;
float wv(vec2 p,float t){
  return (sin(p.x*0.23+t*0.95)*0.30+sin(p.y*0.18-t*0.78)*0.26
   +sin((p.x*0.66+p.y*0.42)+t*1.55)*0.13+sin((p.x*0.37-p.y*0.91)-t*1.95)*0.09)*0.62;
}
float wk(vec2 p,float t){
  float s=0.0;
  for(int i=0;i<3;i++){
    vec4 w=uWake[i];float d=length(p-w.xy);
    s+=sin(d*1.05-t*2.3)*exp(-d*0.17)*w.z;
  }
  return s;
}
void main(){
  vec2 p=aWP.xz;
  float t=uTime*uWaves;
  float h=wv(p,t)+wk(p,t)*0.9;
  float top=uSea()+h;
  float y=aPos.y>0.0?top:aInfo.x;
  vec3 wp=vec3(aWP.x+aPos.x,y,aWP.z+aPos.z);
  vWP=wp;
  float e=0.5;
  float hx=wv(p+vec2(e,0.0),t)-wv(p-vec2(e,0.0),t);
  float hz=wv(p+vec2(0.0,e),t)-wv(p-vec2(0.0,e),t);
  vec3 n=normalize(vec3(-hx*0.7,aNor.y,hz*-0.7*-1.0+0.0001));
  n=normalize(vec3(-hx,1.0*abs(aNor.y)+0.0001,-hz));
  vN=mix(aNor,normalize(n+vec3(0.0,0.0001,0.0)),step(0.5,aNor.y));
  vFoam=clamp(smoothstep(7.5,1.6,aInfo.y)*0.75+max(0.0,h)*0.35+abs(wk(p,t))*0.8,0.0,1.0);
  vDepth=aInfo.z;vShf=aSh;
  float dd=length(wp-uCamPos);vFog=clamp(1.0-exp(-uFog*dd),0.0,1.0);
  gl_Position=uVP*vec4(wp,1.0);
}
float uSea(){return 16.0;}
`;
const WF=`precision highp float;
varying vec3 vWP,vN;varying float vFoam,vFog,vShf,vDepth;
uniform vec3 uSeaDeep,uSeaShallow;
${LIGHT}
void main(){
  float d=clamp(vDepth/14.0,0.0,1.0);
  vec3 base=mix(uSeaShallow,uSeaDeep,d);
  vec3 vd=normalize(vWP-uCamPos);
  float fres=pow(clamp(1.0-abs(dot(vN,vd))*0.0+1.0-vN.y,0.0,1.0),2.4);
  vec3 skymix=mix(uSkyHor,uSkyTop,clamp(vN.y*0.5+0.5,0.0,1.0));
  vec3 c=mix(base,skymix,0.12+fres*0.5);
  vec3 hv=normalize(uSunDir-vd);
  float spec=pow(max(dot(vN,hv),0.0),80.0);
  c+=uSunCol*spec*1.5*uSunI*vShf;
  c*=mix(0.5,1.0,vShf);
  c=mix(c,vec3(0.93,0.97,1.0),vFoam*0.85);
  c=mix(c,fogCol(vd),vFog);
  gl_FragColor=vec4(c,clamp(0.52+vDepth*0.045,0.52,0.93));
}`;
const SPV=`attribute vec2 aC;attribute vec3 aP;attribute vec3 aCol;attribute vec2 aSz;
uniform mat4 uVP;uniform vec3 uRight,uUp;varying vec2 vUv;varying vec3 vC;varying float vD;
uniform vec3 uCamPos;
void main(){vec3 w=aP+uRight*aC.x*aSz.x+uUp*aC.y*aSz.x;vUv=aC;vC=aCol;
 vD=length(w-uCamPos);gl_Position=uVP*vec4(w,1.0);}`;
const SPF=`precision highp float;varying vec2 vUv;varying vec3 vC;varying float vD;
uniform float uNight,uTime;
void main(){
  float r=length(vUv);
  float a=clamp(1.0-r,0.0,1.0);a=a*a*(0.75+0.25*sin(uTime*9.0+vD));
  gl_FragColor=vec4(vC*a*0.9,1.0)*clamp(uNight*1.2,0.0,1.25);
}`;
const BEAMV=`attribute vec3 aP;attribute vec2 aT;uniform mat4 uVP;varying vec2 vT;
void main(){vT=aT;gl_Position=uVP*vec4(aP,1.0);}`;
const BEAMF=`precision highp float;varying vec2 vT;uniform vec3 uCol;uniform float uI;
void main(){float a=pow(1.0-vT.x,1.8)*(1.0-abs(vT.y-0.5)*2.0);
 gl_FragColor=vec4(uCol*a*uI,1.0);}`;
const WIREV=`attribute vec3 aP;uniform mat4 uVP;uniform vec3 uBox;uniform vec3 uSz;
void main(){gl_Position=uVP*vec4((aP-0.5)*uSz+uBox,1.0);}`;
const WIREF=`precision highp float;uniform vec3 uCol;uniform float uI;
void main(){gl_FragColor=vec4(uCol*uI,1.0);}`;

/* programs */
const PV=prog(VOXV_REAL,VOXF_REAL,{aPos:0,aNor:1,aOff:2,aCol:3,aAOa:4,aAOb:5,aSh:6});
const PS=prog(SKYV,SKYF,{aP:0});
const PW=prog(WV.replace('attribute float aSh;','attribute float aSh;'),WF,{aPos:0,aNor:1,aWP:2,aInfo:3,aSh:6});
const PSP=prog(SPV,SPF,{aC:0,aP:2,aCol:3,aSz:4});
const PB=prog(BEAMV,BEAMF,{aP:0,aT:1});
const PL=prog(WIREV,WIREF,{aP:0});

/* geometry */
function cubeGeo(){
  const AX=[[1,0,0],[0,1,0],[0,0,1]];
  const pos=[],nor=[],idx=[];let v=0;
  for(let i=0;i<3;i++)for(let sgn=1;sgn>=-1;sgn-=2){
    const n=[AX[i][0]*sgn,AX[i][1]*sgn,AX[i][2]*sgn];
    let u=AX[(i+1)%3],w=AX[(i+2)%3];if(sgn<0){const t=u;u=w;w=t;}
    const c=[n[0]*0.5,n[1]*0.5,n[2]*0.5];
    const corners=[[-0.5,-0.5],[0.5,-0.5],[0.5,0.5],[-0.5,0.5]];
    for(const [a,b] of corners){
      pos.push(c[0]+u[0]*a+w[0]*b,c[1]+u[1]*a+w[1]*b,c[2]+u[2]*a+w[2]*b);
      nor.push(n[0],n[1],n[2]);
    }
    idx.push(v,v+1,v+2,v,v+2,v+3);v+=4;
  }
  const b=gl.createBuffer();
  const inter=new f32Array(24*6);
  for(let i=0;i<24;i++){inter[i*6]=pos[i*3];inter[i*6+1]=pos[i*6/3*0+i*3+1];}
  const arr=new f32Array(24*6);
  for(let i=0;i<24;i++){arr[i*6]=pos[i*3];arr[i*6+1]=pos[i*3+1];arr[i*6+2]=pos[i*3+2];
    arr[i*6+3]=nor[i*3];arr[i*6+4]=nor[i*3+1];arr[i*6+5]=nor[i*3+2];}
  gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,arr,gl.STATIC_DRAW);
  const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(idx),gl.STATIC_DRAW);
  return {vbo:b,ibo:ib,n:36};
}
const CUBE=cubeGeo();
const QUAD=(function(){
  const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
  gl.bufferData(gl.ARRAY_BUFFER,new f32Array([-1,-1, 1,-1, 1,1, -1,1]),gl.STATIC_DRAW);
  const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array([0,1,2,0,2,3]),gl.STATIC_DRAW);
  return {vbo:b,ibo:ib,n:6};
})();
const WIRE=(function(){
  const c=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]];
  const e=[0,1,1,2,2,3,3,0,4,5,5,6,6,7,7,4,0,4,1,5,2,6,3,7];
  const a=new f32Array(24*3);
  for(let i=0;i<24;i++){const p=c[e[i]];a[i*3]=(p[0]+1)/2;a[i*3+1]=(p[1]+1)/2;a[i*3+2]=(p[2]+1)/2;}
  const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
  gl.bufferData(gl.ARRAY_BUFFER,a,gl.STATIC_DRAW);return {vbo:b,n:24};
})();

const STRIDE=14*4;
let worldVBO=null,nWorld=0,worldData=null,worldShArr=null,aoBase=null;
let shipVBO=null,nShip=0,shipData=null;
let cloudVBO=null,nCloud=0;
let wVBO=null,nWater=0,wData=null,wShArr=null;
const DYN=new f32Array(4096*STRIDE);let dynCount=0;
const dynVBO=(function(){const b=gl.bindBuffer?gl.createBuffer():null;gl.bindBuffer(gl.ARRAY_BUFFER,b);
  gl.bufferData(gl.ARRAY_BUFFER,DYN.byteLength,gl.DYNAMIC_DRAW);return b;})();
const beamVBO=(function(){const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
  gl.bufferData(gl.ARRAY_BUFFER,64*8,gl.DYNAMIC_DRAW);return b;})();
const spriteData=new f32Array(256*9);let spriteN=0;
const spriteVBO=(function(){const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);
  gl.bufferData(gl.ARRAY_BUFFER,spriteData.byteLength,gl.DYNAMIC_DRAW);return b;})();

/* ============================================================ times */
const TIMES=[
 {id:'dawn',label:'First light',clock:'05:12',sAz:-2.35,sEl:0.17,sun:0xffd8b4,sunI:0.85,disc:0,
  top:0x18304f,mid:0x41648c,hor:0xef9f66,amb:0.46,ambc:0x7f9bc4,fog:0.0056,night:0.26,deep:0x1e4356,shal:0x6f9aa2,
  log:'Fishings out past the bar; haze standing in from the sea.',sig:'FLAG Q · asking pratique',flag:'yellow'},
 {id:'noon',label:'High water',clock:'12:05',sAz:0.55,sEl:1.18,sun:0xfff4e2,sunI:1.0,disc:0,
  top:0x2e6fae,mid:0x82b2ce,hor:0xd8ecf4,amb:0.52,ambc:0x9abdd6,fog:0.0036,night:0.0,deep:0x2c7d8c,shal:0x8cc6c8,
  log:'Tide making flood. Light breeze, smoky horizon, gulls overhead.',sig:'FLAG B · no cargo working',flag:'red'},
 {id:'golden',label:'Golden hour',clock:'17:42',sAz:-1.16,sEl:0.22,sun:0xffb469,sunI:1.18,disc:0,
  top:0x215079,mid:0x6f8ba3,hor:0xffc07a,amb:0.56,ambc:0xa9b8c6,fog:0.0046,night:0.12,deep:0x276a79,shal:0x86b4a8,
  log:'The Meridian drops anchor off the quay; her ensign is flowed.',sig:'FLAG A · I require a pilot',flag:'blue'},
 {id:'dusk',label:'Dusk',clock:'20:16',sAz:-2.72,sEl:0.05,sun:0xff8a4e,sunI:0.9,disc:0,
  top:0x122a44,mid:0x38496a,hor:0xdf7250,amb:0.4,ambc:0x6a7fa0,fog:0.0060,night:0.6,deep:0x163448,shal:0x42747f,
  log:'Breakwater light lit. Town lamps coming up one by one.',sig:'FLAG P · in quarantine harbour',flag:'yellowblue'},
 {id:'night',label:'Night glass',clock:'23:31',sAz:1.35,sEl:0.62,sun:0x9fc2ff,sunI:0.34,disc:1,
  top:0x060d1a,mid:0x102036,hor:0x2a4159,amb:0.3,ambc:0x4f6d8c,fog:0.0062,night:1.0,deep:0x0f2a3c,shal:0x27525e,
  log:'Watch set on the quay. The swell ticks against the stones.',sig:'FLAG V · I have a pilot on board',flag:'redwhite'}
];
let TI=2,cur=TIMES[TI];
const SUNC=[0.9,0.2,0.55];
function sunDirOf(t){const e=t.sEl,a=t.sAz;
  const v=[Math.cos(e)*Math.cos(a),Math.sin(e),Math.cos(e)*Math.sin(a)];
  const l=Math.hypot(v[0],v[1],v[2]);return [v[0]/l,v[1]/l,v[2]/l];}

/* ============================================================ shadows */
const shadowByTime={};
let shadowList=null,activeShadow=null;
function marchShadow(wx,wy,wz,d){
  const dt=clamp(0.9/Math.max(d[1],0.06),0.5,2.4);
  let t=0.6;
  for(let s=0;s<30;s++){
    t+=dt;
    const px=Math.floor(wx+d[0]*t)+CX, py=Math.floor(wy+d[1]*t), pz=Math.floor(wz+d[2]*t)+CZ;
    if(py>=GY)break;
    if(px<0||py<0||pz<0||px>=GX||pz>=GZ)break;
    if(maxTop[pz*GX+px]>=py+1 && col[gi(px,py,pz)])return 0.44;
  }
  return 1;
}
function marchWater(wx,wz,d){
  const dt=clamp(1.0/Math.max(d[1],0.05),1,7);
  let t=0.8;
  for(let s=0;s<34;s++){
    t+=dt;
    const px=Math.floor(wx+d[0]*t)+CX,pz=Math.floor(wz+d[2]*t)+CZ,py=Math.floor(SL+d[1]*t);
    if(px<0||pz<0||px>=GX||pz>=GZ)break;
    if(maxTop[pz*GX+px]>=py)return 0.5;
  }
  return 1;
}
function computeShadowChunk(id,range){
  const key=TIMES[id].id;
  if(shadowByTime[key])return true;
  const arr=shadowByTime[key+'_arr']||(shadowByTime[key+'_arr']=new Float32Array(nWorld));
  const d=sunDirOf(TIMES[id]);
  const a=Math.min(range,surfIdx.length);
  for(let k=range;k<a;k++){
    const i=surfIdx[k];
    const x=i%GX,y=(i/(GX*GZ))|0,z=((i/GX)|0)%GZ;
    arr[k]=marchShadow(x-CX,y,z-CZ,d);
  }
  shadowByTime[key]=(a>=surfIdx.length)?arr:null;
  shadowList=arr;
  return a>=surfIdx.length;
}
function computeWaterShadow(id){
  const key='w'+TIMES[id].id;
  if(shadowByTime[key])return;
  const d=sunDirOf(TIMES[id]);const arr=new Float32Array(nWater);
  for(let k=0;k<nWater;k++){arr[k]=marchWater(wData[k*8],wData[k*8+2],d);}
  shadowByTime[key]=arr;
  if(id===TI){wShArr=arr;gl.bindBuffer(gl.ARRAY_BUFFER,wShVBO);gl.bufferData(gl.ARRAY_BUFFER,arr,gl.DYNAMIC_DRAW);}
}

/* ============================================================ camera */
const cam={az:-0.86,el:0.34,dist:126,tx:-8,ty:18,tz:-2};
const camDef={az:-0.86,el:0.34,dist:126,tx:-8,ty:18,tz:-2};
const VIEWS=[
 ['overview','Whole harbour',{tx:-6,ty:17,tz:-2,dist:128,az:-0.86,el:0.34}],
 ['ship','The barque Meridian',{tx:SX,ty:22,tz:SZ,dist:54,az:-1.02,el:0.30}],
 ['quay','Quay No. 3',{tx:26,ty:22,tz:8,dist:44,az:-1.18,el:0.44}],
 ['light','Breakwater light',{tx:-34,ty:30,tz:29,dist:48,az:-1.02,el:0.36}],
 ['town','Town & church',{tx:40,ty:26,tz:-12,dist:62,az:-1.36,el:0.5}],
 ['mill','Windmill ridge',{tx:54,ty:32,tz:-22,dist:64,az:-1.5,el:0.5}],
 ['bar','The bar & entrance',{tx:-22,ty:16,tz:26,dist:70,az:-1.14,el:0.26}],
];
let tween=null,lastInput=0,dragging=false,autoOrbit=true;
const opts={shadow:true,waves:true,life:true};
function camEye(){
  const ce=Math.cos(cam.el),se=Math.sin(cam.el);
  return [cam.tx+Math.sin(cam.az)*ce*cam.dist, cam.ty+se*cam.dist, cam.tz+Math.cos(cam.az)*ce*cam.dist];
}
function focusView(key){
  const v=VIEWS.find(v=>v[0]===key);if(!v)return;
  tween={t:0,from:{...cam},to:{...v[2]}};
  document.querySelectorAll('#views button').forEach(b=>b.classList.toggle('on',b.dataset.v===key));
}
const FOCUSMAP={2:'ship',3:'quay',7:'light',6:'town',8:'bar',9:'quay',16:'mill',10:'quay',11:'ship'};

/* pointer */
let px0=0,py0=0,moved=0,downT=0;
cv.addEventListener('pointerdown',e=>{dragging=true;cv.classList.add('drag');lastInput=performance.now();
  px0=e.clientX;py0=e.clientY;moved=0;downT=performance.now();cv.setPointerCapture(e.pointerId);tween=null;});
cv.addEventListener('pointermove',e=>{
  const now=performance.now();lastInput=now;
  hover(e.clientX,e.clientY);
  if(!dragging)return;
  const dx=e.clientX-px0,dy=e.clientY-py0;moved+=Math.abs(dx)+Math.abs(dy);
  px0=e.clientX;py0=e.clientY;
  cam.az-=dx*0.0052;cam.el=clamp(cam.el+dy*0.0042,-0.06,1.25);
});
cv.addEventListener('pointerup',e=>{
  dragging=false;cv.classList.remove('drag');
  if(moved<5&&performance.now()-downT<520){
    const p=pickAt(e.clientX,e.clientY);
    if(p&&p.tag){const f=FOCUSMAP[p.tag];if(f)focusView(f);}
  }
});
cv.addEventListener('wheel',e=>{e.preventDefault();lastInput=performance.now();tween=null;
  cam.dist=clamp(cam.dist*Math.pow(0.94,-Math.sign(e.deltaY)*Math.min(2,Math.abs(e.deltaY)/40)),24,260);},{passive:false});
cv.addEventListener('contextmenu',e=>e.preventDefault());
/* pan with two-finger / shift drag handled above as orbit; add keyboard pan */
addEventListener('keydown',e=>{
  const k=e.key;
  if(k>='1'&&k<='5'){setTime(parseInt(k)-1);}
  else if(k==='h'||k==='H')document.body.classList.toggle('hide-ui');
  else if(k==='o'||k==='O')toggle('orbit');
  else if(k==='s'||k==='S')toggle('shadow');
  else if(k==='w'||k==='W')toggle('waves');
  else if(k===' '){e.preventDefault();focusView('overview');}
  else if(k==='ArrowLeft')cam.az-=0.06;else if(k==='ArrowRight')cam.az+=0.06;
  else if(k==='ArrowUp')cam.el=clamp(cam.el+0.05,-0.06,1.25);
  else if(k==='ArrowDown')cam.el=clamp(cam.el-0.05,-0.06,1.25);
  lastInput=performance.now();
});

/* ============================================================ picking */
function rayDir(mx,my,eye){
  const r=cv.getBoundingClientRect();
  const nx=((mx-r.left)/r.width)*2-1, ny=1-((my-r.top)/r.height)*2;
  const t=Math.tan(FOV/2);
  const f=eye.map((v,i)=>[cam.tx,0,cam.tz][i]-v);
  const fl=Math.hypot(f[0],f[1],f[2]);const fwd=[f[0]/fl,f[1]/fl,f[2]/fl];
  const up=[0,1,0];
  let rt=[up[1]*fwd[2]-up[2]*fwd[1],up[2]*fwd[0]-up[0]*fwd[2],up[0]*fwd[1]-up[1]*fwd[0]];
  const rl=Math.hypot(rt[0],rt[1],rt[2])||1;rt=[rt[0]/rl,rt[1]/rl,rt[2]/rl];
  const upv=[fwd[1]*rt[2]-fwd[2]*rt[1],fwd[2]*rt[0]-fwd[0]*rt[2],fwd[0]*rt[1]-fwd[1]*rt[0]];
  const asp=cv.clientWidth/cv.clientHeight;
  const d=[fwd[0]+rt[0]*nx*t*asp+upv[0]*ny*t,fwd[1]+rt[1]*nx*t*asp+upv[1]*ny*t,fwd[2]+rt[2]*nx*t*asp+upv[2]*ny*t];
  const l=Math.hypot(d[0],d[1],d[2]);return [d[0]/l,d[1]/l,d[2]/l];
}
function dda(ox,oy,oz,dx,dy,dz){
  let x=Math.floor(ox),y=Math.floor(oy),z=Math.floor(oz);
  const sx=dx>0?1:-1,sy=dy>0?1:-1,sz=dz>0?1:-1;
  const ddx=dx!==0?Math.abs(1/dx):1e9,ddy=dy!==0?Math.abs(1/dy):1e9,ddz=dz!==0?Math.abs(1/dz):1e9;
  let mx=dx!==0?(sx>0?(x+1-ox):(ox-x))*ddx:1e9;
  let my=dy!==0?(sy>0?(y+1-oy):(oy-y))*ddy:1e9;
  let mz=dz!==0?(sz>0?(z+1-oz):(oz-z))*ddz:1e9;
  let t=0;
  for(let i=0;i<600;i++){
    if(inb(x,y,z)&&col[gi(x,y,z)])return {x,y,z,i:gi(x,y,z),t};
    if(t>260)break;
    if(mx<my&&mx<mz){x+=sx;t=mx;mx+=ddx;}
    else if(my<mz){y+=sy;t=my;my+=ddy;}
    else {z+=sz;t=mz;mz+=ddz;}
  }
  return null;
}
let hoverPos=null,hoverTag=0,hlBox=[0,0,0];
const cardEl=document.getElementById('card');
function hover(mx,my){
  const p=pickAt(mx,my);
  if(!p){cardEl.classList.remove('show');hoverPos=null;cv.classList.remove('hot');hoverTag=0;return;}
  hoverPos=[mx,my];hoverTag=p.tag;
  const info=INFO[p.tag]||["Stone and timber","Harbour fabric."];
  cardEl.querySelector('span').textContent=info[0];
  cardEl.querySelector('p').textContent=info[1];
  const sw=cardEl.querySelector('i');
  if(p.color!==undefined){const c=HEX(p.color);sw.style.background=`rgb(${c[0]*255|0},${c[1]*255|0},${c[2]*255|0})`;}
  else sw.style.background='#3f8f96';
  cardEl.style.left=mx+'px';cardEl.style.top=my+'px';
  cardEl.classList.toggle('show',!!FOCUSMAP[p.tag]||p.tag===1);
  cv.classList.add('hot');
  hlBox=[p.wx,p.wy,p.wz];
}
function pickAt(mx,my){
  const eye=camEye();const d=rayDir(mx,my,eye);
  const h=dda(eye[0],eye[1],eye[2],d[0],d[1],d[2]);
  if(h){return {tag:tgs[h.i],wx:h.x-CX+0.5,wy:h.y+0.5,wz:h.z-CZ+0.5,color:col[h.i]};}
  if(d[1]<0){const t=(SL-eye[1])/d[1];if(t>0&&t<260){
    const wx=eye[0]+d[0]*t,wz=eye[2]+d[2]*t;
    const gx=Math.floor(wx)+CX,gz=Math.floor(wz)+CZ;
    if(gx>=0&&gz>=0&&gx<GX&&gz<GZ&&maxTop[gz*GX+gx]<SL)
      return {tag:1,wx:wx,wy:SL,wz:wz,color:0x2f7f8c};
  }}
  return null;
}

/* ============================================================ dynamic entities */
let gulls=[],smoke=[],penn=[],tugPos=[-20,22],tugAng=0,millAng=0,tugSmoke=[];
function initLife(){
  for(let i=0;i<9;i++)gulls.push({cx:-20+rnd()*70,cz:-30+rnd()*60,r:12+rnd()*22,y:28+rnd()*16,sp:0.35+rnd()*0.5,ph:rnd()*7});
  penn=[[-11,29,'mizzen'],[8,33,'fore'],[-1,39,'main']];
}
function pushV(x,y,z,c,a,ao,sh){
  const o=dynCount*STRIDE;
  DYN[o]=x;DYN[o+1]=y;DYN[o+2]=z;
  const ch=HEX(c);DYN[o+3]=ch[0];DYN[o+4]=ch[1];DYN[o+5]=ch[2];DYN[o+6]=a||0;
  const v=ao===undefined?1:ao;
  DYN[o+7]=v;DYN[o+8]=v;DYN[o+9]=v;DYN[o+10]=v;DYN[o+11]=v;DYN[o+12]=v;
  DYN[o+13]=sh===undefined?1:sh;
  dynCount++;
}
const MILLV=[];for(let b=0;b<4;b++)for(let r=1;r<=7;r++)MILLV.push([b*Math.PI/2,r]);
const dynGroups=[];
function dynFromSet(s,base,extra){dynGroups.push({s,base,extra:extra||{}});}
let shipModel=m4id(),shipNM=m4id();
function updateDyn(t,dt){
  dynCount=0;
  /* ship bob matrix */
  const bob=Math.sin(t*0.72)*0.42, roll=Math.sin(t*0.51)*0.045+0.028, pit=Math.sin(t*0.63+1.2)*0.022;
  shipNM=m4mul(m4mul(m4ry(SYAW),m4rx(pit)),m4rz(roll));
  shipModel=m4mul(m4tr(SX,SL+bob,SZ),shipNM);
  if(!opts.life)return;
  /* windmill */
  millAng+=dt*0.85;
  const hub=MILLV.length?window.MILL:[56,32,-24];
  const wy=-1.2;
  const e1=[Math.cos(wy),0,Math.sin(wy)],nrm=[-Math.sin(wy),0,Math.cos(wy)];
  for(const [a,r] of MILLV){
    const ang=a+millAng;
    const p=[hub[0]+(e1[0]*Math.cos(ang))*r, hub[1]+Math.sin(ang)*r, hub[2]+(e1[2]*Math.cos(ang))*r+nrm[0]*0.2];
    pushV(p[0],p[1],p[2],r>5?M.white:M.wood2,0,0.9,1);
  }
  /* gulls */
  for(const g of gulls){
    const a=t*g.sp+g.ph;
    const x=g.cx+Math.cos(a)*g.r,z=g.cz+Math.sin(a)*g.r,y=g.y+Math.sin(a*2)*1.2;
    const hd=[-Math.sin(a),0,Math.cos(a)],ri=[Math.cos(a),0,-Math.sin(a)];
    const fl=Math.sin(t*7+g.ph)*1.15;
    pushV(x,y,z,M.white,0,1,1);
    pushV(x+hd[0],y,z+hd[2],M.white,0,1,1);
    for(let s=1;s<=3;s++){
      const yy=y+fl*(s/3)*(fl>0?1:0.6);
      pushV(x+ri[0]*s,y+ (s>2?0.4:fl*0.35*s*0.5),z+ri[2]*s,s===3?M.sand2:M.white,0,1,1);
      pushV(x-ri[0]*s,y+ (s>2?0.4:-fl*0.35*s*0.5),z-ri[2]*s,s===3?M.sand2:M.white,0,1,1);
    }
  }
  /* chimney smoke */
  const smk=window.SMOKE;
  if(smk&&smoke.length<70&&rnd()<0.5)smoke.push({x:smk[0],y:smk[1],z:smk[2],vy:0.55+rnd()*0.3,age:0,life:5+rnd()*3,dx:-0.3+rnd()*0.2});
  for(let i=smoke.length-1;i>=0;i--){const p=smoke[i];p.age+=dt;p.y+=p.vy*dt;p.x+=p.dx*dt;p.z+=0.12*dt;
    if(p.age>p.life){smoke.splice(i,1);continue;}
    const k=p.age/p.life;
    pushV(p.x,p.y,p.z,mixc(0x4a4f57,0xbfc6cc,Math.min(1,k*1.6)),0,1,1);}
  /* tug + its smoke */
  tugAng+=dt*0.22;
  const tr=26;
  tugPos=[-12+Math.cos(tugAng)*tr, 6+Math.sin(tugAng)*tr*0.7];
  const tb=Math.sin(t*1.4)*0.18;
  const hd=[-Math.sin(tugAng),0,-Math.cos(tugAng)];
  for(const v of TUGSET.m.values()){
    const l=v.x,h=v.y+yTug(tb),lz=v.z;
    const wx=tugPos[0]+ (l*Math.cos(-tugAng+0.0)+lz*Math.sin(-tugAng)), wz=tugPos[1]+(lz*Math.cos(-tugAng)-l*Math.sin(-tugAng));
    pushV(wx,h+SL,wz,mixc(v.c,0x000000,0.12),v.a,1,1);
  }
  if(rnd()<0.7)tugSmoke.push({x:tugPos[0],y:SL+7,z:tugPos[1],age:0,life:2.6+rnd()*1.6});
  for(let i=tugSmoke.length-1;i>=0;i--){const p=tugSmoke[i];p.age+=dt;p.y+=0.7*dt;
    if(p.age>p.life){tugSmoke.splice(i,1);continue;}
    const k=p.age/p.life;pushV(p.x,p.y,p.z,mixc(0x30363d,0xc9cfd6,k*1.4),0,1,1);}
  /* mooring lines bow & stern to bollards */
  const bA=tp(shipModel,[0,5,15]),bB=tp(shipModel,[0,5,-14]);
  ropeLine(bA,[18.5,22.5,12]);ropeLine(bB,[18.5,22.5,-10]);
  /* pennants */
  for(const p of penn){
    const base=tp(shipModel,[0,p[1],p[0]]);
    for(let i=1;i<=7;i++){
      const w=Math.sin(t*6+i*0.8)*0.42;
      pushV(base[0],base[1]+ (i<2?0:0.1)+w*0.2,base[2]+0.2, i<2?M.rig:(i%2?M.stripe:M.white),0,1,1);
    }
  }
  /* swinging crane load */
  const cr=window.CRANE;
  if(cr){
    const sw=Math.sin(t*1.1)*0.5;
    const bx=cr.ax+sw*2.2;
    for(let y=0;y<6;y++)pushV(cr.ax+sw*y*0.35,cr.y-y,cr.z,M.rope,0,1,1);
    for(let x=0;x<2;x++)for(let z=0;z<2;z++)for(let y=0;y<2;y++)
      pushV(bx-0.5+x,cr.y-6.5+y,cr.z-0.5+z,jit(M.crate,x|0,y|0,z|0,.12),0,1,1);
  }
  /* boats bob */
  for(const g of dynGroups){
    const bb=Math.sin(t*0.8+g.base.ph)*0.28;
    for(const v of g.s.m.values()){
      pushV(g.base.x+v.x,SL+v.y+bb,g.base.z+v.z,v.c,v.a,1,1);
    }
  }
}
function yTug(b){return b;}
function ropeLine(a,b){
  const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2])*1.6);
  for(let i=0;i<=n;i++){const t=i/n;const sag=Math.sin(t*Math.PI)*0.5;
    pushV(lerp(a[0],b[0],t),lerp(a[1],b[1],t)-sag,lerp(a[2],b[2],t),M.rope,0,1,1);}
}

/* ============================================================ sprite lists */
let sprites=[];
function addSprites(){
  sprites=[];
  lamps.forEach(l=>sprites.push([l[0],l[1],l[2],l[3],[1,0.78,0.42]]));
  const L=window.LAMP;sprites.push([L[0]+CX,L[1]+0.5,L[2]+CZ,16,[1,0.86,0.55]]);
  sprites.push([-78+CX,Math.floor(terrainAt(-78,-56))+11,-56+CZ,10,[1,0.8,0.5]]);
  if(window.SMOKE)sprites.push([window.SMOKE[0]-0.6,window.SMOKE[1]-0.4,window.SMOKE[2],5,[1,0.7,0.4]]);
  dynGroups.forEach(g=>{if(g.base.light)sprites.push([g.base.x,SL+2,g.base.z,4,g.base.light]);});
  sprites.push([tugPos[0],SL+7,tugPos[1],4,[1,0.8,0.5]]);
}

/* ============================================================ uniform helpers */
let VP=m4id(),eye=[0,0,0],right=[1,0,0],upv=[0,1,0],fwd=[0,0,-1];
const FOV=50*Math.PI/180;
function setLight(p){
  if(!p.u.uSunDir)return;
  p.u.uSunDir&&gl.uniform3fv(p.u.uSunDir,SUNC);
  gl.uniform3fv(p.u.uSunCol,HEX(cur.sun));
  gl.uniform3fv(p.u.uAmbCol,HEX(cur.ambc));
  gl.uniform3fv(p.u.uSkyTop,HEX(cur.top));
  gl.uniform3fv(p.u.uSkyHor,HEX(cur.hor));
  gl.uniform3fv(p.u.uCamPos,eye);
  gl.uniform1f(p.u.uSunI,cur.sunI);
  gl.uniform1f(p.u.uAmb,cur.amb);
  gl.uniform1f(p.u.uNight,cur.night);
  gl.uniform1f(p.u.uFog,cur.fog);
  gl.uniform1f(p.u.uTime,T);
  if(p.u.uShOn)gl.uniform1f(p.u.uShOn,opts.shadow?1:0);
}
function bindAttr(loc,buf,size,stride,off,div){
  gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc,size,gl.FLOAT,false,stride,off);setDiv(loc,div||0);
}
function drawVox(vbo,count,model,nm,shArr){
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,CUBE.ibo);
  bindAttr(0,CUBE.vbo,3,24,0,0);bindAttr(1,CUBE.vbo,3,24,12,0);
  bindAttr(2,vbo,3,STRIDE,0,1);bindAttr(3,vbo,4,STRIDE,12,1);
  bindAttr(4,vbo,3,STRIDE,24,1);bindAttr(5,vbo,3,STRIDE,36,1);
  bindAttr(6,shArr||null,1,4,0,1);
  gl.uniformMatrix4fv(PV.u.uModel,false,model);
  gl.uniformMatrix4fv(PV.u.uNM,false,nm);
  gl.uniformMatrix4fv(PV.u.uVP,false,VP);
  setLight(PV);
  drawDiv(gl.TRIANGLES,CUBE.n,gl.UNSIGNED_SHORT,count);
}
let wShVBO;

/* ============================================================ build pipeline */
let buildQueue=[],buildDone=0;
function queueBuild(){
  const R=20;
  for(let z=0;z<GZ;z+=R)buildQueue.push(['sounding the seabed…',()=>buildTerrainRows(z,Math.min(GZ,z+R))]);
  buildQueue.push(['pitching the breakwater…',()=>{buildHarbour();}]);
  buildQueue.push(['laying out the town…',()=>{buildTown();}]);
  buildQueue.push(['carrying the barque over…',()=>{
    const s=buildShip();
    const mat=m4mul(m4tr(SX,SL,SZ),m4ry(SYAW));
    mergeSet(s,mat,null);
    const arr=new f32Array(s.m.size*STRIDE);
    const d=sunDirOf(TIMES[TI]);
    let k=0;
    for(const v of s.m.values()){
      const o=k*STRIDE;
      arr[o]=v.x;arr[o+1]=v.y;arr[o+2]=v.z;
      const c=HEX(v.c);arr[o+3]=c[0];arr[o+4]=c[1];arr[o+5]=c[2];arr[o+6]=v.a||0;
      for(let f=0;f<6;f++){const ao=faceAO(Math.round(v.wx),Math.round(v.wy),Math.round(v.wz),f);
        if(f<3)arr[o+7+f]=ao;else arr[o+10+f-3]=ao;}
      arr[o+13]=opts.shadow?marchShadow(v.wx||0,v.wy||0,v.wz||0,d):1;
      k++;
    }
    nShip=k;shipData=arr;
    shipVBO=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,shipVBO);
    gl.bufferData(gl.ARRAY_BUFFER,arr,gl.STATIC_DRAW);
    window.SHIPSH=new Float32Array(k);for(let i=0;i<k;i++)window.SHIPSH[i]=arr[i*STRIDE+13];
    window.SHIPARR=arr;
  }]);
  buildQueue.push(['launching the tender & coble…',()=>{
    const dg=dinghy(4,2);dynFromSet(dg,{x:-2,ph:0.4,z:6});
    const cb=coble();dynFromSet(cb,{x:12,ph:1.1,z:16,light:[1,0.8,0.5]});
    const d2=dinghy(3,1.4);dynFromSet(d2,{x:-6,ph:2.2,z:14});
    const b1=buoy(M.red,M.white),b2=buoy(M.green,M.white),b3=buoy(M.red,M.chalk);
    dynFromSet(b1,{x:-24,ph:0.7,z:22,light:[1,0.4,0.3]});
    dynFromSet(b2,{x:-30,ph:1.6,z:12,light:[0.3,1,0.5]});
    dynFromSet(b3,{x:-6,ph:2.7,z:26,light:[1,0.4,0.3]});
    TUGSET=tug();
  }]);
  for(let z=0;z<GZ;z+=40)buildQueue.push(['flooding the tide…',()=>{}]);
  buildQueue.push(['flooding the tide…',()=>{
    buildWater();
    nWater=waterList.length/5;
    wData=new f32Array(nWater*8);
    for(let k=0;k<nWater;k++){
      const b=waterList[k*5];
      wData[k*8]=waterList[k*5];wData[k*8+1]=SL;wData[k*8+2]=waterList[k*5+2];
      wData[k*8+3]=waterList[k*5+3];wData[k*8+4]=waterList[k*5+4];
      wData[k*8+5]=0;wData[k*8+6]=0;wData[k*8+7]=0;
    }
    wVBO=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,wVBO);
    gl.bufferData(gl.ARRAY_BUFFER,wData,gl.STATIC_DRAW);
    wShVBO=gl.createBuffer();
    wShArr=new Float32Array(nWater).fill(1);
    gl.bufferData(gl.ARRAY_BUFFER,wShArr,gl.DYNAMIC_DRAW);
  }]);
  buildQueue.push(['clouds over the ridge…',()=>{
    const list=buildClouds();nCloud=list.length;
    const arr=new f32Array(nCloud*STRIDE);
    for(let k=0;k<nCloud;k++){
      const c=list[k],o=k*STRIDE;
      arr[o]=c[0];arr[o+1]=c[1];arr[o+2]=c[3]===undefined?0:c[2];
      const ch=HEX(c[4]);arr[o+3]=ch[0];arr[o+4]=ch[1];arr[o+5]=ch[2];arr[o+6]=0;
      arr[o+7]=1;arr[o+8]=0.62;arr[o+9]=0.9;arr[o+10]=0.9;arr[o+11]=0.9;arr[o+12]=0.9;
      arr[o+13]=1;
    }
    cloudVBO=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,cloudVBO);
    gl.bufferData(gl.ARRAY_BUFFER,arr,gl.STATIC_DRAW);
    window.CLOUDSH=new Float32Array(nCloud).fill(1);
  }]);
  for(let z=0;z<GZ;z+=20)buildQueue.push(['culling hidden cubes…',()=>extractChunk(z,Math.min(GZ,z+20))]);
  buildQueue.push(['casting hard shadows…',()=>{
    worldData=new f32Array(surfIdx.length*STRIDE);
    aoBase=new Float32Array(surfIdx.length*6);
    const d=sunDirOf(TIMES[TI]);
    for(let k=0;k<surfIdx.length;k++){
      const i=surfIdx[k];
      const x=i%GX,y=(i/(GX*GZ))|0,z=((i/GX)|0)%GZ;
      const o=k*STRIDE;
      arr0(worldData,o,x-CX+0.5,y+0.5,z-CZ+0.5,col[i]);
      for(let f=0;f<6;f++){const ao=faceAO(x,y,z,f);aoBase[k*6+f]=ao;
        if(f<3)worldData[o+7+f]=ao;else worldData[o+10+f-3]=ao;}
      const submerged=(y<SL) && (maxTop[z*GX+x]<SL);
      if(submerged){const c=HEX(col[i]);
        worldData[o+3]=lerp(c[0],0.16,0.5);worldData[o+4]=lerp(c[1],0.30,0.5);worldData[o+5]=lerp(c[2],0.34,0.5);}
      worldData[o+13]=opts.shadow?marchShadow(x-CX,y,z-CZ,d):1;
    }
    nWorld=surfIdx.length;
    worldVBO=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,worldVBO);
    gl.bufferData(gl.ARRAY_BUFFER,worldData,gl.STATIC_DRAW);
    worldShArr=new Float32Array(nWorld);
    for(let k=0;k<nWorld;k++)worldShArr[k]=worldData[k*STRIDE+13];
    shadowByTime[TIMES[TI].id]=worldShArr;
    activeShadow=worldShArr;
  }]);
  buildQueue.push(['lighting the lamps…',()=>{
    initLife();addSprites();computeWaterShadow(TI);
  }]);
}
function arr0(a,o,x,y,z,c){a[o]=x;a[o+1]=y;a[o+2]=z;const h=HEX(c);a[o+3]=h[0];a[o+4]=h[1];a[o+5]=h[2];a[o+6]=0;}
let TUGSET=new VSet();

/* ============================================================ time switching */
let shProgress=0,shId=null,shDone=false,waterShDone=false;
function setTime(i){
  TI=i;cur=TIMES[i];
  document.querySelectorAll('#seg button').forEach((b,k)=>b.classList.toggle('on',k===i));
  SUNC=sunDirOf(cur);
  addSprites();
  document.getElementById('clock').textContent=cur.clock;
  document.getElementById('sigtext').textContent=cur.sig;
  paintFlag(cur.flag);
  addLog(cur.log);
  /* shadows */
  const key=cur.id;
  if(shadowByTime[key]){activeShadow=shadowByTime[key];applyShadow();}
  else{shId=i;shProgress=0;shDone=false;activeShadow=new Float32Array(nWorld).fill(1);}
  if(shadowByTime['w'+key]){wShArr=shadowByTime['w'+key];gl.bindBuffer(gl.ARRAY_BUFFER,wShVBO);gl.bufferData(gl.ARRAY_BUFFER,wShArr,gl.DYNAMIC_DRAW);}
  else{computeWaterShadow(i);wShArr=shadowByTime['w'+key]||wShArr;}
  applyShadow();
}
function applyShadow(){
  if(!activeShadow)return;
  gl.bindBuffer(gl.ARRAY_BUFFER,shVBO);
  gl.bufferData(gl.ARRAY_BUFFER,activeShadow,gl.DYNAMIC_DRAW);
}
let shVBO;
function pumpShadow(){
  if(shDone||shId===null)return;
  const step=Math.max(6000,Math.ceil(nWorld/9));
  const arr=shadowByTime[cur.id]||(shadowByTime[cur.id]=new Float32Array(nWorld));
  const d=sunDirOf(cur);
  const a=Math.min(shProgress+step,nWorld);
  for(let k=shProgress;k<a;k++){
    const i=surfIdx[k];
    const x=i%GX,y=(i/(GX*GZ))|0,z=((i/GX)|0)%GZ;
    arr[k]=opts.shadow?marchShadow(x-CX,y,z-CZ,d):1;
  }
  shProgress=a;
  activeShadow=arr;
  applyShadow();
  if(a>=nWorld){shDone=true;}
  /* ship shadow too */
  if(window.SHIPSH){
    const dd=sunDirOf(cur);
    for(let k=0;k<window.SHIPSH.length;k++){
      const o=k*STRIDE;
      const v=window.SHIPARR;
      const s=opts.shadow?marchShadow(v[o],v[o+1],v[o+2],dd):1;
      window.SHIPSH[k]=s;v[o+13]=s;
    }
    gl.bindBuffer(gl.ARRAY_BUFFER,shipVBO);gl.bufferData(gl.ARRAY_BUFFER,window.SHIPARR,gl.STATIC_DRAW);
  }
}
function addLog(txt){
  const el=document.getElementById('log');
  const d=document.createElement('div');
  d.textContent=cur.clock+' · '+txt;
  el.prepend(d);
  while(el.children.length>4)el.lastChild.remove();
}
function paintFlag(kind){
  const f=document.getElementById('flag');
  const map={yellow:'#e7c14a',red:'#c94a3a',blue:'#2f6fae',
    yellowblue:'linear-gradient(180deg,#e7c14a 50%,#2f6fae 50%)',
    redwhite:'repeating-linear-gradient(0deg,#c94a3a 0 4px,#f4efe4 4px 8px)'};
  f.style.background=map[kind]||'#e7c14a';
}

/* ============================================================ UI */
function buildUI(){
  const seg=document.getElementById('seg');
  TIMES.forEach((t,i)=>{const b=document.createElement('button');b.textContent=t.label;b.className=i===TI?'on':'';
    b.onclick=()=>setTime(i);seg.appendChild(b);});
  const vw=document.getElementById('views');
  VIEWS.forEach((v,i)=>{const b=document.createElement('button');b.dataset.v=v[0];
    b.innerHTML=`<em>${String(i).padStart(2,'0')}</em>${v[1]}`;
    if(i===0)b.classList.add('on');
    b.onclick=()=>focusView(v[0]);vw.appendChild(b);});
  document.querySelectorAll('.tg').forEach(el=>{
    el.onclick=()=>toggle(el.dataset.tg,el);});
  const g=document.getElementById('ticks');
  for(let i=0;i<24;i++){const a=i/24*Math.PI*2;const r1=i%6===0?44:38;
    const l=document.createElementNS('http://www.w3.org/2000/svg','line');
    l.setAttribute('x1',(Math.sin(a)*46).toFixed(2));l.setAttribute('y1',(-Math.cos(a)*46).toFixed(2));
    l.setAttribute('x2',(Math.sin(a)*r1).toFixed(2));l.setAttribute('y2',(-Math.cos(a)*r1).toFixed(2));
    l.setAttribute('class','tick');l.setAttribute('opacity',i%6===0?'0.5':'0.25');g.appendChild(l);}
  paintFlag(cur.flag);
  addLog(cur.log);
}
function toggle(key,el){
  opts[key]=!opts[key];
  const node=el||document.querySelector(`.tg[data-tg="${key}"]`);
  node.classList.toggle('on',opts[key]);
  if(key==='shadow'){shadowByTime={};setTime(TI);}
}

/* ============================================================ render */
let last=0,T=0,fpsAvg=60,clockT=0,drift=0;
function resize(){
  const dpr=Math.min(devicePixelRatio||1,1.8);
  const w=Math.floor(cv.clientWidth*dpr),h=Math.floor(cv.clientHeight*dpr);
  if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;}
}
function frame(ms){
  const dt=Math.min(0.05,(ms-last)/1000||0.016);last=ms;T+=dt;
  resize();
  gl.viewport(0,0,cv.width,cv.height);
  /* camera */
  if(tween){tween.t=Math.min(1,tween.t+dt/1.15);
    const e=tween.t<0.5?4*tween.t*tween.t*tween.t:1-Math.pow(-2*tween.t+2,3)/2;
    for(const k of ['az','el','dist','tx','ty','tz']){
      let a=tween.from[k],b=tween.to[k];
      if(k==='az'){let d=b-a;while(d>Math.PI)d-=Math.PI*2;while(d<-Math.PI)d+=Math.PI*2;b=a+d*e;}
      cam[k]=lerp(a,b,e);}
    if(tween.t>=1)tween=null;}
  else if(opts.orbit&&!dragging&&performance.now()-lastInput>7000)cam.az+=dt*0.028;
  eye=camEye();
  const ce=Math.cos(cam.el);
  fwd=[cam.tx-eye[0],cam.ty-eye[1],cam.tz-eye[2]];
  const fl=Math.hypot(...fwd);fwd=[fwd[0]/fl,fwd[1]/fl,fwd[2]/fl];
  right=[fwd[1]*1-fwd[2]*0,fwd[2]*0-fwd[0]*1,fwd[0]*0-fwd[1]*0];
  right=[fwd[2],0,-fwd[0]];const rl=Math.hypot(right[0],right[2])||1;right=[right[0]/rl,0,right[2]/rl];
  upv=[fwd[1]*right[2]-fwd[2]*right[1],fwd[2]*right[0]-fwd[0]*right[2],fwd[0]*right[1]-fwd[1]*right[0]];
  const P=m4persp(FOV,cv.clientWidth/Math.max(1,cv.clientHeight),0.5,620);
  const V=m4look(eye,[cam.tx,cam.ty,cam.tz],[0,1,0]);
  VP=m4mul(P,V);

  gl.disable(gl.BLEND);gl.depthMask(true);gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);
  gl.cullFace(gl.BACK);gl.frontFace(gl.CCW);
  gl.clearColor(cur.hor>>16&255?((cur.hor>>16&255)/255):0,((cur.hor>>8&255)/255),((cur.hor&255)/255),1);
  gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);

  /* sky */
  gl.disable(gl.DEPTH_TEST);gl.depthMask(false);
  gl.useProgram(PS);
  gl.bindBuffer(gl.ARRAY_BUFFER,QUAD.vbo);gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);setDiv(0,0);
  gl.uniform3fv(PS.u.uCamPos,eye);gl.uniform3fv(PS.u.uFwd,fwd);
  gl.uniform3fv(PS.u.uRight,right);gl.uniform3fv(PS.u.uUp,upv);
  gl.uniform3fv(PS.u.uSkyTop,HEX(cur.top));gl.uniform3fv(PS.u.uSkyMid,HEX(cur.mid));
  gl.uniform3fv(PS.u.uSkyHor,HEX(cur.hor));gl.uniform3fv(PS.u.uSunDir,SUNC);
  gl.uniform3fv(PS.u.uSunCol,HEX(cur.sun));
  gl.uniform1f(PS.u.uSunI,cur.sunI);gl.uniform1f(PS.u.uNight,cur.night);gl.uniform1f(PS.u.uTime,T);
  gl.uniform1f(PS.u.uTan,Math.tan(FOV/2));gl.uniform1f(PS.u.uAsp,cv.clientWidth/Math.max(1,cv.clientHeight));
  gl.drawElements(gl.TRIANGLES,6,gl.UNSIGNED_SHORT,0);
  gl.enable(gl.DEPTH_TEST);gl.depthMask(true);

  if(nWorld){
    /* world */
    gl.useProgram(PV);
    const ident=m4id();
    /* clouds first (high, cheap) */
    drift=(drift+dt*0.75)%120;
    drawVox(cloudVBO,nCloud,m4tr(drift,0,0),ident,window.CLOUDSH);
    drawVox(worldVBO,nWorld,ident,ident,activeShadow);
    drawVox(shipVBO,nShip,shipModel,shipNM,window.SHIPSH);
    /* dynamic */
    updateDyn(T,dt);
    gl.bindBuffer(gl.ARRAY_BUFFER,dynVBO);
    gl.bufferSubData(gl.ARRAY_BUFFER,0,DYN.subarray(0,dynCount*STRIDE));
    drawVox(dynVBO,dynCount,ident,ident,null);
    if(dynCount)gl.bindBuffer(gl.ARRAY_BUFFER,dynVBO);
    /* water */
    gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(true);
    gl.useProgram(PW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,CUBE.ibo);
    bindAttr(0,CUBE.vbo,3,24,0,0);bindAttr(1,CUBE.vbo,3,24,12,0);
    bindAttr(2,wVBO,3,32,0,1);bindAttr(3,wVBO,4,32,12,1);
    bindAttr(6,wShVBO,1,4,0,1);
    gl.uniformMatrix4fv(PW.u.uVP,false,VP);
    gl.uniform1f(PW.u.uTime,T);gl.uniform1f(PW.u.uWaves,opts.waves?1:0);
    const wks=[[tugPos[0],tugPos[1],0.85,0],[SX,SZ,0.42,0],[12,16,0.22,0]];
    for(let i=0;i<3;i++){if(PW.u['uWake'])gl.uniform4fv(PW.u['uWake'],new f32Array([wks[0][0],wks[0][1],wks[0][2],0,wks[1][0],wks[1][1],wks[1][2],0,wks[2][0],wks[2][1],wks[2][2],0]));}
    setLight(PW);
    drawDiv(gl.TRIANGLES,CUBE.n,gl.UNSIGNED_SHORT,nWater);
    gl.disable(gl.BLEND);

    /* sprites */
    gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);
    gl.useProgram(PSP);
    gl.uniformMatrix4fv(PSP.u.uVP,false,VP);
    gl.uniform3fv(PSP.u.uRight,right);gl.uniform3fv(PSP.u.uUp,upv);
    gl.uniform3fv(PSP.u.uCamPos,eye);gl.uniform1f(PSP.u.uNight,cur.night);gl.uniform1f(PSP.u.uTime,T);
    let sn=0;
    for(const s of sprites){if(s[3]*cur.night<0.05)continue;
      const o=sn*9;spriteData[o]=0;spriteData[o+1]=0;spriteData[o+2]=0;
      spriteData[o+3]=s[0];spriteData[o+4]=s[1];spriteData[o+5]=s[2];
      spriteData[o+6]=s[3];spriteData[o+7]=s[4][0];spriteData[o+8]=s[4][1];
      sn++;}
    if(sn){gl.bindBuffer(gl.ARRAY_BUFFER,spriteVBO);
      gl.bufferSubData(gl.ARRAY_BUFFER,0,spriteData.subarray(0,sn*9));
      gl.enableVertexAttribArray(0);gl.bindBuffer(gl.ARRAY_BUFFER,QUAD.vbo);
      gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);setDiv(0,0);
      gl.bindBuffer(gl.ARRAY_BUFFER,spriteVBO);
      gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,3,gl.FLOAT,false,36,12);setDiv(2,1);
      gl.enableVertexAttribArray(3);gl.vertexAttribPointer(3,2,gl.FLOAT,false,36,24);setDiv(3,1);
      /* color packed unused -> reuse size as (size,r) hack avoided: use full 9 stride */
      gl.drawElements(gl.TRIANGLES,6,gl.UNSIGNED_SHORT,0);
    }
    /* lighthouse beam */
    const L=window.LAMP;
    if(L&&cur.night>0.28){
      const ang=T*0.62;
      const p0=[L[0]+CX+0.5,L[1]+0.6,L[2]+CZ+0.5];
      const dir=[Math.cos(ang),0.03,Math.sin(ang)];
      const tc=[eye[0]-p0[0],eye[1]-p0[1],eye[2]-p0[2]];
      let u=[dir[1]*tc[2]-dir[2]*tc[1],dir[2]*tc[0]-dir[0]*tc[2],dir[0]*tc[1]-dir[1]*tc[0]];
      const ul=Math.hypot(u[0],u[1],u[2])||1;u=[u[0]/ul,u[1]/ul,u[2]/ul];
      const Ln=95;
      const A=[p0[0]-u[0]*1.4,p0[1]-u[1]*1.4,p0[2]-u[2]*1.4];
      const B=[p0[0]+u[0]*1.4,p0[1]+u[1]*1.4,p0[2]+u[2]*1.4];
      const C=[p0[0]+dir[0]*Ln+u[0]*5,p0[1]+dir[1]*Ln+u[1]*5,p0[2]+dir[2]*Ln+u[2]*5];
      const D=[p0[0]+dir[0]*Ln-u[0]*5,p0[1]+dir[1]*Ln-u[1]*5,p0[2]+dir[2]*Ln-u[2]*5];
      const v=new f32Array([A[0],A[1],A[2],0,1, B[0],B[1],B[2],0,0, C[0],C[1],C[2],1,0,
                             A[0],A[1],A[2],0,1, C[0],C[1],C[2],1,0, D[0],D[1],D[2],1,1]);
      gl.bindBuffer(gl.ARRAY_BUFFER,beamVBO);gl.bufferData(gl.ARRAY_BUFFER,v,gl.DYNAMIC_DRAW);
      gl.useProgram(PB);gl.uniformMatrix4fv(PB.u.uVP,false,VP);
      gl.uniform3fv(PB.u.uCol,HEX(0xffd9a4));gl.uniform1f(PB.u.uI,cur.night*0.55);
      gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,20,0);setDiv(0,0);
      gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,2,gl.FLOAT,false,20,12);setDiv(1,0);
      gl.drawArrays(gl.TRIANGLES,0,6);
    }
    gl.disable(gl.BLEND);

    /* highlight */
    if(hoverTag){
      const pul=0.55+0.35*Math.sin(T*4);
      gl.useProgram(PL);gl.uniformMatrix4fv(PL.u.uVP,false,VP);
      gl.uniform3fv(PL.u.uBox,[hlBox[0],hlBox[1],hlBox[2]]);
      gl.uniform3fv(PL.u.uSz,[1.12,1.12,1.12]);gl.uniform3fv(PL.u.uCol,HEX(0xeab452));
      gl.uniform1f(PL.u.uI,pul);
      gl.bindBuffer(gl.ARRAY_BUFFER,WIRE.vbo);gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);setDiv(0,0);
      gl.drawArrays(gl.LINES,0,24);
    }
  }
  pumpShadow();

  /* readouts */
  fpsAvg=fpsAvg*0.92+(1/dt)*0.08;
  document.getElementById('fps').textContent=Math.round(fpsAvg);
  document.getElementById('hdg').textContent=headingName();
  clockT+=dt;
  if(clockT>0.9){clockT=0;tickClock();}
  const nd=document.getElementById('needle');
  nd.setAttribute('transform','rotate('+(-cam.az*180/Math.PI).toFixed(1)+')');
  const sp=document.getElementById('sunpip');
  const sa=Math.atan2(SUNC[0],-SUNC[2]);
  sp.setAttribute('cx',(Math.sin(sa)*44).toFixed(1));sp.setAttribute('cy',(-Math.cos(sa)*44).toFixed(1));
  sp.setAttribute('opacity',cur.night>0.8?0.5:0.9);
  requestAnimationFrame(frame);
}
let mins=0;
function tickClock(){
  mins++;const parts=cur.clock.split(':');
  let m=parseInt(parts[0])*60+parseInt(parts[1])+mins;
  const h=Math.floor(m/60)%24,mm=m%60;
  document.getElementById('clock').textContent=String(h).padStart(2,'0')+':'+String(mm).padStart(2,'0');
}
function headingName(){
  const a=cam.az*180/Math.PI;
  return (((Math.round(-a/22.5)*22.5)%360)+360)%360|0;
}

/* ============================================================ boot */
function boot(){
  buildUI();
  shVBO=gl.createBuffer();
  queueBuild();
  let i=0;
  const bar=document.querySelector('#bar i'),ls=document.getElementById('lstep');
  function step(){
    const done=buildQueue.length;
    if(i<done){
      const t0=performance.now();
      while(i<done&&performance.now()-t0<26){ls.textContent=buildQueue[i][1];buildQueue[i][2]();i++;}
      bar.style.width=(i/done*100).toFixed(1)+'%';
      requestAnimationFrame(step);
    } else {
      document.getElementById('cubes').textContent=(nWorld+nShip+nCloud).toLocaleString('en-US');
      document.getElementById('loader').classList.add('gone');
      document.body.classList.add('ready');
      setTimeout(()=>document.getElementById('loader').style.display='none',900);
      requestAnimationFrame(frame);
    }
  }
  requestAnimationFrame(step);
}
boot();
</script>
</body>
</html>
```

A few notes on what's under the hood:

- **Renderer** — hand-written WebGL (instanced cubes, GLSL ES 1.00 so it runs on both WebGL2 and WebGL1 + `ANGLE_instanced_arrays`). Terrain, town, ship and quay are all baked into a 160×64×160 grid; hidden faces are culled, per-face ambient occlusion is computed from the six neighbours plus corners, and **hard shadows** are ray-marched through the same grid (re-marched in slices when you change the hour, so the view stays live while shadows sweep in). Water is a translucent column shader — analytic wave field, finite-difference normals, foam near shore and in wakes, sky fresnel, sun glitter, and height-map shadows from the town and the barque.
- **Living bits** — a steam launch circling the basin with its own wake source, a windmill cap with sails turning, gulls flapping on orbits, chimney and funnel smoke, swinging crane load, mooring lines that follow the ship's roll, pennants, bobbing coble and dinghies, tidewaiter's lamps and a breakwater beam that sweeps after dusk.
- **Interaction** — drag to orbit, wheel to close in, arrows to nudge, hover anything to read its log entry (with a brass wire highlight on the cube and a colour swatch), click to bring the glass to bear; `1–5` changes the hour, `H` hides the interface, `S/W/O` toggle shadows, sea and auto-orbit.