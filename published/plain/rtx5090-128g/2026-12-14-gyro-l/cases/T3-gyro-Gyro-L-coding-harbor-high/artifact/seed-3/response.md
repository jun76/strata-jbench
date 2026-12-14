Here's the whole thing — a single self-contained HTML file. Three.js via import map, everything built as merged voxel geometry (with ambient occlusion baked into vertex colors), so it renders the moment it opens.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>A Sailing Ship Calling at the Harbour · voxel plate 07</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:ital,wght@0,400;0,600;0,800;1,600;1,800&family=IBM+Plex+Mono:wght@400;500&family=Karla:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<style>
:root{
  --ink:#08151b; --ink2:#0e2129; --parch:#f1e9d8; --brass:#d8a441;
  --brass-dim:rgba(216,164,65,.42); --signal:#c8503c;
  --mono:'IBM Plex Mono',ui-monospace,monospace;
  --disp:'Big Shoulders Display',Impact,sans-serif;
  --body:'Karla',system-ui,sans-serif;
}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:#061116;color:var(--parch);overflow:hidden;
  font-family:var(--body);-webkit-font-smoothing:antialiased}
canvas#c{position:fixed;inset:0;width:100%;height:100%;display:block}
.vignette{position:fixed;inset:0;pointer-events:none;z-index:2;
  background:radial-gradient(130% 95% at 58% 42%,rgba(0,0,0,0) 42%,rgba(3,10,14,.62) 100%)}
.grain{position:fixed;inset:-20%;pointer-events:none;z-index:3;opacity:.16;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3'/></filter><rect width='220' height='220' filter='url(%23n)'/></svg>")}

/* ---------- plaque ---------- */
.plaque{position:fixed;left:34px;top:26px;z-index:6;display:flex;gap:20px;max-width:min(46vw,560px)}
.plaque .rule{width:3px;flex:0 0 3px;background:linear-gradient(180deg,var(--brass) 0%,rgba(216,164,65,.15) 100%)}
.eyebrow{font-family:var(--mono);font-size:10.5px;letter-spacing:.3em;text-transform:uppercase;
  color:var(--brass);margin:0 0 10px}
h1{font-family:var(--disp);font-weight:800;text-transform:uppercase;letter-spacing:-.005em;
  font-size:clamp(34px,5.4vw,84px);line-height:.83;margin:0 0 14px;text-shadow:0 2px 22px rgba(0,0,0,.55)}
h1 em{font-style:italic;font-weight:600;color:var(--brass)}
.lede{margin:0;max-width:36ch;font-size:14.5px;line-height:1.55;color:rgba(241,233,216,.72)}
.lede strong{color:var(--parch);font-weight:600}

/* ---------- register ---------- */
.log{position:fixed;left:34px;bottom:26px;z-index:6;width:min(38vw,330px)}
.log .eyebrow{margin-bottom:8px}
.log ul{list-style:none;margin:0;padding:0;border-top:1px solid rgba(216,164,65,.22)}
.log li{display:flex;gap:12px;align-items:baseline;padding:7px 8px 7px 2px;border-bottom:1px solid rgba(241,233,216,.07);
  font-size:12.6px;line-height:1.35;color:rgba(241,233,216,.62);transition:.22s ease;position:relative}
.log li .n{font-family:var(--mono);font-size:10px;color:var(--brass-dim);letter-spacing:.08em;transition:.22s}
.log li::before{content:"";position:absolute;left:0;top:0;bottom:0;width:2px;background:var(--brass);
  transform:scaleY(0);transform-origin:50% 50%;transition:transform .22s ease}
.log li:hover{color:var(--parch);padding-left:12px;background:rgba(216,164,65,.06)}
.log li:hover::before{transform:scaleY(1)}
.log li:hover .n{color:var(--brass)}

/* ---------- rail ---------- */
.rail{position:fixed;right:24px;top:26px;z-index:6;width:216px;display:flex;flex-direction:column;gap:16px}
.group{background:rgba(8,20,26,.78);border:1px solid rgba(216,164,65,.26);padding:13px 13px 14px;position:relative}
.group::before{content:attr(data-label);position:absolute;top:-8px;left:11px;padding:0 7px;
  background:#0b1a21;font-family:var(--mono);font-size:9px;letter-spacing:.24em;text-transform:uppercase;color:var(--brass)}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font-family:var(--mono);font-size:10px;letter-spacing:.14em;text-transform:uppercase;
  padding:6px 9px;border:1px solid rgba(241,233,216,.2);background:transparent;color:rgba(241,233,216,.7);
  cursor:pointer;transition:.16s ease}
.chip:hover{border-color:var(--brass);color:var(--parch);transform:translateY(-1px)}
.chip[aria-pressed="true"]{background:var(--brass);border-color:var(--brass);color:#0a1a20;font-weight:500}
.row{display:flex;align-items:center;justify-content:space-between;gap:8px;
  font-family:var(--mono);font-size:10px;letter-spacing:.12em;text-transform:uppercase;
  color:rgba(241,233,216,.6);margin-top:9px}
.sw{width:36px;height:16px;border:1px solid rgba(241,233,216,.25);position:relative;cursor:pointer;flex:0 0 36px;transition:.2s}
.sw i{position:absolute;top:1px;left:1px;width:12px;height:12px;background:rgba(241,233,216,.45);transition:.2s}
.sw[aria-pressed="true"]{border-color:var(--brass);background:rgba(216,164,65,.18)}
.sw[aria-pressed="true"] i{left:21px;background:var(--brass)}
input[type=range]{-webkit-appearance:none;width:100%;height:16px;background:transparent;margin:6px 0 0}
input[type=range]::-webkit-slider-runnable-track{height:2px;background:rgba(241,233,216,.28)}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:11px;height:11px;margin-top:-5px;
  background:var(--brass);border:0;cursor:ew-resize;transition:box-shadow .2s}
input[type=range]:hover::-webkit-slider-thumb{box-shadow:0 0 0 5px rgba(216,164,65,.18)}
.instr{display:grid;grid-template-columns:1fr 1fr;gap:1px;background:rgba(241,233,216,.12);border:1px solid rgba(216,164,65,.22)}
.instr div{background:rgba(8,20,26,.8);padding:7px 9px}
.instr span{display:block;font-family:var(--mono);font-size:8.5px;letter-spacing:.22em;color:var(--brass-dim);text-transform:uppercase}
.instr b{font-family:var(--mono);font-size:14px;font-weight:500;letter-spacing:.02em;color:var(--parch)}
.foot{display:flex;align-items:center;gap:12px}
.compass{width:74px;height:74px;flex:0 0 74px}
.hint{font-family:var(--mono);font-size:9.5px;line-height:1.7;letter-spacing:.1em;text-transform:uppercase;
  color:rgba(241,233,216,.38)}
.hint b{color:var(--brass);font-weight:400}

/* ---------- markers ---------- */
#markers{position:fixed;inset:0;z-index:5;pointer-events:none}
.hs{position:absolute;left:0;top:0;will-change:transform;transition:opacity .3s}
.hs .dot{position:relative;width:12px;height:12px;border:1.5px solid var(--brass);border-radius:50%;
  background:rgba(216,164,65,.2);pointer-events:auto;cursor:pointer;transition:.22s}
.hs .dot::after{content:"";position:absolute;inset:-1.5px;border:1px solid rgba(216,164,65,.6);border-radius:50%;
  animation:ping 3.2s ease-out infinite}
@keyframes ping{0%{transform:scale(1);opacity:.7}70%,100%{transform:scale(2.6);opacity:0}}
.hs:hover .dot{background:var(--brass);transform:scale(1.25)}
.hs .card{position:absolute;left:20px;top:-8px;width:186px;padding:9px 11px;
  background:rgba(8,20,26,.9);border:1px solid rgba(216,164,65,.4);border-left:2px solid var(--brass);
  opacity:0;transform:translate(-4px,2px);transition:.24s ease;pointer-events:none}
.hs:hover .card{opacity:1;transform:none}
.hs .card h4{margin:0 0 3px;font-family:var(--disp);font-weight:700;text-transform:uppercase;
  letter-spacing:.02em;font-size:16px;line-height:1}
.hs .card p{margin:0;font-family:var(--mono);font-size:9.5px;line-height:1.5;letter-spacing:.05em;color:rgba(241,233,216,.6)}

/* ---------- boot ---------- */
#boot{position:fixed;inset:0;z-index:20;background:#061116;display:grid;place-content:center;gap:16px;
  justify-items:center;transition:opacity .55s ease}
#boot.gone{opacity:0;pointer-events:none}
#boot p{font-family:var(--mono);font-size:10px;letter-spacing:.34em;text-transform:uppercase;color:var(--brass);margin:0}
#boot .bar{width:190px;height:2px;background:rgba(216,164,65,.18);position:relative;overflow:hidden}
#boot .bar i{position:absolute;inset:0;background:var(--brass);transform-origin:left;animation:sweep 1.1s ease-in-out infinite}
@keyframes sweep{0%{transform:scaleX(.05) translateX(0)}50%{transform:scaleX(.7)}100%{transform:scaleX(.05) translateX(100%)}}

.reveal{opacity:0;transform:translateY(14px);animation:rise .9s cubic-bezier(.2,.7,.2,1) forwards}
@keyframes rise{to{opacity:1;transform:none}}
@media (max-width:820px){
  .plaque{left:18px;top:16px;max-width:74vw}
  .log{display:none}.rail{width:170px;right:14px;top:auto;bottom:16px}
  .compass{width:56px;height:56px;flex-basis:56px}
}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div class="vignette"></div>
<div class="grain"></div>
<div id="markers"></div>

<header class="plaque">
  <div class="rule reveal"></div>
  <div>
    <p class="eyebrow reveal" style="animation-delay:.05s">Voxel plate 07 · harbour survey</p>
    <h1 class="reveal" style="animation-delay:.12s">A sailing ship<br><em>calling at</em><br>the harbour</h1>
    <p class="lede reveal" style="animation-delay:.22s">The barque <strong>Meridian</strong> comes in on the last of the ebb — courses furled, topsails sharp up, the pilot flagged at the main masthead.</p>
  </div>
</header>

<div class="log">
  <p class="eyebrow reveal" style="animation-delay:.34s">Harbour register</p>
  <ul>
    <li class="reveal" style="animation-delay:.38s"><span class="n">01</span><span>Ebb making at 1.4 kn — she rides in on the tide, no canvas worth the name.</span></li>
    <li class="reveal" style="animation-delay:.44s"><span class="n">02</span><span>Pilot flagged. The boat is off the port quarter and pulling for the steps.</span></li>
    <li class="reveal" style="animation-delay:.50s"><span class="n">03</span><span>Old Head Light showing Fl W 10s; the inner pier light is green, fixed.</span></li>
    <li class="reveal" style="animation-delay:.56s"><span class="n">04</span><span>Cargo: salt, hides and six casks of spice for the chandlery at the sail loft.</span></li>
  </ul>
</div>

<aside class="rail">
  <section class="group reveal" data-label="Hour" style="animation-delay:.3s">
    <div class="chips" id="presets">
      <button class="chip" data-preset="early">Early</button>
      <button class="chip" data-preset="golden">Golden</button>
      <button class="chip" data-preset="dusk">Dusk</button>
      <button class="chip" data-preset="blue">Blue hr</button>
    </div>
  </section>

  <section class="group reveal" data-label="Viewpoint" style="animation-delay:.36s">
    <div class="chips" id="views">
      <button class="chip" data-view="stern">Stern quarter</button>
      <button class="chip" data-view="quay">Quay</button>
      <button class="chip" data-view="light">The light</button>
      <button class="chip" data-view="chart">Chart</button>
    </div>
  </section>

  <section class="group reveal" data-label="Conditions" style="animation-delay:.42s">
    <div class="row" style="margin-top:2px"><label for="wind">Wind</label><b id="windV" style="font-family:var(--mono);font-weight:400;color:var(--brass)">force 3</b></div>
    <input id="wind" type="range" min="0" max="100" value="34">
    <div class="row"><span>Auto orbit</span><button class="sw" id="orbit" aria-pressed="false"><i></i></button></div>
    <div class="row"><span>Chart notes</span><button class="sw" id="notes" aria-pressed="true"><i></i></button></div>
  </section>

  <section class="group reveal" data-label="Instruments" style="animation-delay:.48s">
    <div class="instr">
      <div><span>Bearing</span><b id="brg">—</b></div>
      <div><span>Range</span><b id="rng">—</b></div>
      <div><span>Voxels</span><b id="vx">—</b></div>
      <div><span>Fps</span><b id="fps">—</b></div>
    </div>
    <div class="foot" style="margin-top:12px">
      <svg class="compass" viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="36" fill="none" stroke="rgba(216,164,65,.34)"/>
        <circle cx="50" cy="50" r="27" fill="none" stroke="rgba(241,233,216,.14)"/>
        <g id="rose">
          <polygon points="50,15 54,50 50,55 46,50" fill="#d8a441"/>
          <polygon points="50,85 46,50 50,45 54,50" fill="rgba(241,233,216,.4)"/>
          <polygon points="15,50 50,46 55,50 50,54" fill="rgba(241,233,216,.22)"/>
          <polygon points="85,50 50,54 45,50 50,46" fill="rgba(241,233,216,.22)"/>
          <g stroke="rgba(216,164,65,.5)">
            <line x1="50" y1="8" x2="50" y2="13"/><line x1="50" y1="87" x2="50" y2="92"/>
            <line x1="8" y1="50" x2="13" y2="50"/><line x1="87" y1="50" x2="92" y2="50"/>
          </g>
        </g>
        <circle cx="50" cy="50" r="2.6" fill="#0b1a21" stroke="#d8a441"/>
      </svg>
      <p class="hint"><b>drag</b> orbit · <b>wheel</b> zoom<br><b>1–4</b> hour · <b>c</b> viewpoint<br><b>click a note</b> to fly there</p>
    </div>
  </section>
</aside>

<div id="boot"><p id="bootMsg">Sounding the basin</p><div class="bar"><i></i></div></div>

<script type="importmap">
{"imports":{"three":"https://unpkg.com/three@0.160.0/build/three.module.js",
"three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"}}
</script>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

/* ══════════════ 0. helpers ══════════════ */
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const sstep=(x,a,b)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
const lerp=(a,b,t)=>a+(b-a)*t;
function hash(x,y,z,s=0){
  let h=(x*73856093)^(y*19349663)^(z*83492791)^((s|0)*40503);
  h=(h^(h>>>13))>>>0; h=(h*1274126177)>>>0; h=(h^(h>>>16))>>>0;
  return h/4294967295;
}
function vnoise(x,z,s){
  const xi=Math.floor(x/s),zi=Math.floor(z/s),fx=x/s-xi,fz=z/s-zi;
  const a=hash(xi,0,zi,5),b=hash(xi+1,0,zi,5),c=hash(xi,0,zi+1,5),d=hash(xi+1,0,zi+1,5);
  const u=fx*fx*(3-2*fx),w=fz*fz*(3-2*fz);
  return (a*(1-u)+b*u)*(1-w)+(c*(1-u)+d*u)*w;
}
/* approximate inverse of ACES curve so that fogged geometry matches the sky horizon exactly */
function invAces(y){y=clamp(y,0.0005,0.9995);const a=2.51-2.43*y,b=0.03-0.59*y,c=-0.14*y;
  return (-b+Math.sqrt(b*b-4*a*c))/(2*a);}
function uncomp(hex,ex=1){const t=new THREE.Color(hex);
  return new THREE.Color(invAces(t.r)/ex,invAces(t.g)/ex,invAces(t.b)/ex);}
const rawsrgb=hex=>new THREE.Vector3(((hex>>16)&255)/255,((hex>>8)&255)/255,(hex&255)/255);

/* ══════════════ 1. palette ══════════════ */
const P={
  cobble:[0x8e887a,0x9c9585,0x7d776b,0x8a8074,0xa49c8b],
  block:[0x908a7c,0x7a7469,0x9d9686,0x6d6860],
  rubble:[0x7c766b,0x67624f,0x8b8478,0x5b564d,0x8d7c63],
  brick:[0xa4523f,0x96473a,0xb1614b,0x8a4335],
  grass:[0x4f7b46,0x5c894d,0x446e3f,0x689350,0x3f663b],
  wet:[0x44574f,0x4e6159,0x3d5049],
  timber:0x9a6636,timberD:0x6a4324,timberL:0xc08d51,
  roof:0x4a535e,roofD:0x3a424c,
  plaster:0xe4d7ba,plaster2:0xd3c3a2,
  iron:0x35393f,ironL:0x565e66,
  sail:0xf2e6cb,sail2:0xe0d1ae,sailHem:0xc9b78f,redSail:0xc2553f,
  hull:0x23272d,hullBot:0x7b3d31,hullStripe:0xd7a544,hullWhite:0xe6ddc4,
  deck:0xb98d55,deckD:0x8d6639,
  sea:[0x153f4d,0x1c5566,0x236c7c,0x2b828f],
  foam:0xe6f2ea,
  white:0xf3ece0,gold:0xe6b551,cream:0xf0e2c4,
  green:0x3f8055,blue:0x2f5f86,red:0xc14b3a,ochre:0xd8a441,
  glass:0xffcf7c
};

/* ══════════════ 2. voxel store ══════════════ */
const OFF=1024,KX=2097152,KY=2048;
const key=(x,y,z)=>(x+OFF)*KX+(y+OFF)*KY+(z+OFF);
class Vox{
  constructor(){this.cells=new Map();}
  set(x,y,z,c,o){
    x=Math.round(x);y=Math.round(y);z=Math.round(z);
    const k=key(x,y,z);let cell=this.cells.get(k);
    if(!cell){cell={b:c};this.cells.set(k,cell);}else cell.b=c;
    if(o){if(o.top!==undefined)cell.t=o.top;if(o.side!==undefined)cell.s=o.side;if(o.bot!==undefined)cell.f=o.bot;}
    return this;
  }
  get(x,y,z){return this.cells.get(key(Math.round(x),Math.round(y),Math.round(z)));}
  has(x,y,z){return this.cells.has(key(Math.round(x),Math.round(y),Math.round(z)));}
  erase(x,y,z){this.cells.delete(key(Math.round(x),Math.round(y),Math.round(z)));}
  get size(){return this.cells.size;}
}
const DIRS=[
  {n:[1,0,0],u:[0,1,0],v:[0,0,1]},{n:[-1,0,0],u:[0,1,0],v:[0,0,-1]},
  {n:[0,1,0],u:[1,0,0],v:[0,0,-1]},{n:[0,-1,0],u:[1,0,0],v:[0,0,1]},
  {n:[0,0,1],u:[1,0,0],v:[0,1,0]},{n:[0,0,-1],u:[-1,0,0],v:[0,1,0]}];
const CORN=[[-1,-1],[1,-1],[1,1],[-1,1]];
function voxAO(v,x,y,z,D,su,sv){
  const nx=x+D.n[0],ny=y+D.n[1],nz=z+D.n[2];
  const s1=v.has(nx+D.u[0]*su,ny+D.u[1]*su,nz+D.u[2]*su)?1:0;
  const s2=v.has(nx+D.v[0]*sv,ny+D.v[1]*sv,nz+D.v[2]*sv)?1:0;
  if(s1&&s2)return 0;
  const cn=v.has(nx+D.u[0]*su+D.v[0]*sv,ny+D.u[1]*su+D.v[1]*sv,nz+D.u[2]*su+D.v[2]*sv)?1:0;
  return 3-(s1+s2+cn);
}
function voxGeo(v,opt={}){
  const pos=[],nor=[],cls=[],idx=[],c=new THREE.Color();
  const skipB=!!opt.skipBottom,flatAO=!!opt.flatAO;
  for(const [k,cell] of v.cells){
    const a=Math.floor(k/KX),rem=k-a*KX;
    const x=a-OFF,y=Math.floor(rem/KY)-OFF,z=(rem%KY)-OFF;
    const jit=(hash(x,y,z,3)-.5)*(opt.jit===undefined?.055:opt.jit);
    for(let d=0;d<6;d++){
      if(skipB&&d===3)continue;
      const D=DIRS[d];
      if(v.has(x+D.n[0],y+D.n[1],z+D.n[2]))continue;
      let hex=cell.b;
      if(d===2&&cell.t!==undefined)hex=cell.t;
      else if(d===3&&cell.f!==undefined)hex=cell.f;
      else if(d!==3&&cell.s!==undefined)hex=cell.s;
      c.setHex(hex);
      const bright=(d===2?1.06:d===3?.72:1)+jit;
      const base=pos.length/3,fx=x+D.n[0]*.5,fy=y+D.n[1]*.5,fz=z+D.n[2]*.5;
      for(let i=0;i<4;i++){
        const su=CORN[i][0],sv=CORN[i][1];
        pos.push(fx+D.u[0]*su*.5+D.v[0]*sv*.5,fy+D.u[1]*su*.5+D.v[1]*sv*.5,fz+D.u[2]*su*.5+D.v[2]*sv*.5);
        nor.push(D.n[0],D.n[1],D.n[2]);
        const ao=flatAO?1:(.55+.15*voxAO(v,x,y,z,D,su,sv));
        cls.push(c.r*bright*ao,c.g*bright*ao,c.b*bright*ao);
      }
      idx.push(base,base+1,base+2,base,base+2,base+3);
    }
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));
  g.setAttribute('color',new THREE.Float32BufferAttribute(cls,3));
  g.setIndex(idx);
  return g;
}
/* stamps */
function pick(arr,h){return Array.isArray(arr)?arr[Math.floor(h*arr.length)%arr.length]:arr;}
function fillBox(v,x0,x1,y0,y1,z0,z1,c,o={}){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++){
    const h=hash(x,y,z,o.s|0);
    const oo={};
    if(o.top!==undefined)oo.top=Array.isArray(o.top)?pick(o.top,hash(x,y,z,11)):o.top;
    if(o.side!==undefined)oo.side=Array.isArray(o.side)?pick(o.side,hash(x,y,z,12)):o.side;
    v.set(x,y,z,pick(c,h),oo);
  }
}
function walls(v,x0,x1,y0,y1,z0,z1,c,o={}){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++){
    if(x===x0||x===x1||z===z0||z===z1||y===y0||y===y1){
      const h=hash(x,y,z,o.s|0);const oo={};
      if(o.top!==undefined)oo.top=Array.isArray(o.top)?pick(o.top,hash(x,y,z,11)):o.top;
      v.set(x,y,z,pick(c,h),oo);
    }
  }
}
function paintBox(v,x0,x1,y0,y1,z0,z1,c){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++){
    const cell=v.get(x,y,z);if(cell)cell.b=Array.isArray(c)?pick(c,hash(x,y,z,21)):c;
  }
}
function stampLine(v,a,b,c,o={}){
  const st=Math.max(1,Math.ceil(Math.max(Math.abs(b[0]-a[0]),Math.abs(b[1]-a[1]),Math.abs(b[2]-a[2]))*2.2));
  for(let i=0;i<=st;i++){
    const t=i/st,x=Math.round(lerp(a[0],b[0],t)),y=Math.round(lerp(a[1],b[1],t)),z=Math.round(lerp(a[2],b[2],t));
    v.set(x,y,z,Array.isArray(c)?pick(c,hash(x,y,z,31)):c,o);
    if(o.thick){for(let dx=-1;dx<=1;dx++)for(let dz=-1;dz<=1;dz++)if(Math.abs(dx)+Math.abs(dz)<=o.thick)v.set(x+dx,y,z+dz,Array.isArray(c)?pick(c,hash(x,y,z,32)):c,o);}
  }
}
function cyl(v,cx,cz,r,y0,y1,c,o={}){
  for(let y=y0;y<=y1;y++)for(let x=-Math.ceil(r);x<=Math.ceil(r);x++)for(let z=-Math.ceil(r);z<=Math.ceil(r);z++){
    const rr=x*x+z*z;if(rr<=r*r+.4)v.set(cx+x,y,cz+z,Array.isArray(c)?pick(c,hash(x,y,z,41)):c,o);
  }
}
function gable(v,x0,x1,z0,z1,yBase,pitch,c){
  const midZ=(z0+z1)/2,half=(z1-z0)/2;
  for(let x=x0-1;x<=x1+1;x++)for(let z=z0;z<=z1;z++){
    const h=round((1-Math.abs((z-midZ)/half))*pitch);
    for(let y=0;y<=Math.min(h,Math.abs(x<x0||x>x1?h-1:99));y++)
      v.set(x,yBase+h-y,z,pick([c,c,c,P.roofD],hash(x,y,z,51)));
  }
}
function round(n){return Math.round(n);}
function disc(v,cx,cy,cz,r,face,back,c){
  for(let a=-r;a<=r;a++)for(let b=-r;b<=r;b++){
    if(a*a+b*b>r*r+.5)continue;
    if(face==='z')v.set(cx+a,cy+b,cz,c);
    if(face==='x')v.set(cx,cy+b,cz+a,c);
  }
}
function tree(v,x,y,z,h,pine){
  if(pine){
    cyl(v,x,z,.6,1,2,P.timberD,{});
    for(let i=0;i<h;i++){const r=Math.max(.4,(1-i/h)*3.1);
      for(let a=-3;a<=3;a++)for(let b=-3;b<=3;b++)
        if(a*a+b*b<=r*r&&hash(x+a,y+i,z+b,61)>.28)v.set(x+a,y+3+i,z+b,pick([P.green,0x35604a,0x3f7251],hash(x+a,y+i,z+b,62)));
    }
  }else{
    cyl(v,x,z,.7,1,3,P.timberD,{});
    for(let a=-3;a<=3;a++)for(let b=-3;b<=3;b++)for(let cc=-3;cc<=3;cc++){
      const d=a*a+b*b*1.5+cc*cc;
      if(d<10&&hash(x+a,y+4+b,z+cc,63)>.2)v.set(x+a,y+5+b,z+cc,pick(P.grass.concat([0x5e8b4e]),hash(x+a,y+4+b,z+cc,64)));
    }
  }
}
function barrel(v,x,y,z){
  cyl(v,x,z,1.1,y,y+2,[P.timber,P.timberL,P.timberD]);
  paintBox(v,x-2,x+2,y+1,y+1,z-2,z+2,P.iron);
  paintBox(v,x-2,x+2,y+2,y+2,z-2,z+2,P.timberL);
}
function crate(v,x,y,z,s=2){
  fillBox(v,x,x+s-1,y,y+s-1,z,z+s-1,[P.cream?0xb98a52:0,P.timber,0xc79a5f,0xa87a45],{top:[0xcaa06a,0xb98a52]});
  paintBox(v,x,x+s-1,y+s-1,y+s-1,z,z+s-1,0xcaa06a);
  stampLine(v,[x,y,z],[x+s-1,y+s-1,z],P.timberD);
}
function figure(v,x,y,z,coat,trousers,skin=0xdba97f){
  v.set(x,y,z,trousers);v.set(x,y+1,z,trousers);
  v.set(x,y+2,z,coat);v.set(x,y+3,z,coat);
  v.set(x,y+4,z,skin);v.set(x,y+5,z,0x2f2b28);
  v.set(x,y+6,z,0x2f2b28);
}

/* ══════════════ 3. renderer / scene ══════════════ */
const canvas=document.getElementById('c');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.03;

const scene=new THREE.Scene();
scene.fog=new THREE.FogExp2(0xffffff,.0072);
const camera=new THREE.PerspectiveCamera(45,innerWidth/innerHeight,.6,1700);
camera.position.set(58,31,66);
const controls=new OrbitControls(camera,canvas);
controls.target.set(-2,9,4);
controls.enableDamping=true;controls.dampingFactor=.055;
controls.minDistance=20;controls.maxDistance=230;
controls.minPolarAngle=.14;controls.maxPolarAngle=1.47;
controls.rotateSpeed=.75;controls.zoomSpeed=.85;

const uTime={value:0},uSpark={value:.28},uSailAmp={value:.2},uFlagAmp={value:.6};

const skyU={uTop:{value:rawsrgb(0x2b6a93)},uHor:{value:rawsrgb(0xf0b06a)},
  uSun:{value:rawsrgb(0xffbe78)},uSunDir:{value:new THREE.Vector3(-.75,.3,.42)},uHaze:{value:1}};
const sky=new THREE.Mesh(new THREE.SphereGeometry(900,40,24),new THREE.ShaderMaterial({
  uniforms:skyU,side:THREE.BackSide,depthWrite:false,toneMapped:false,
  vertexShader:`varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec3 vD;uniform vec3 uTop,uHor,uSun,uSunDir;uniform float uHaze;
    void main(){vec3 d=normalize(vD);
      vec3 col=mix(uHor,uTop,pow(clamp(d.y,0.,1.),.55));
      float s=clamp(dot(d,normalize(uSunDir)),0.,1.);
      col+=uSun*pow(s,1400.)*2.6;
      col+=uSun*pow(s,26.)*.34*uHaze;
      col+=uSun*pow(s,4.)*.11*uHaze;
      col=mix(col,uHor,clamp(-d.y*7.,0.,1.));
      float band=smoothstep(.32,.02,abs(d.y-.03))*0.06;
      col+=uSun*band;
      gl_FragColor=vec4(col,1.);}`
}));
sky.frustumCulled=false;sky.renderOrder=-2;scene.add(sky);

const hemi=new THREE.HemisphereLight(0x8fb6cf,0x6b4f34,.5);scene.add(hemi);
const sun=new THREE.DirectionalLight(0xffb165,2.35);
sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
const sc=sun.shadow.camera;sc.left=-110;sc.right=110;sc.top=110;sc.bottom=-110;sc.near=1;sc.far=430;
sun.shadow.bias=-.0006;sun.shadow.normalBias=.85;
scene.add(sun);sun.target.position.set(-4,8,-6);scene.add(sun.target);

/* ══════════════ 4. layout constants ══════════════ */
const SEA_R=70,QUAY_FRONT=-15,QUAY_TOP=4,BW_X0=25,BW_X1=35,BW_Z=27,LX=30,LZ=23;
const SHIP_POS=new THREE.Vector3(-4,0,14),SHIP_ROT=Math.PI+.16;

const stone=new Vox(),glow=new Vox(),sea=new Vox();

/* ══════════════ 5. town ══════════════ */
function landTop(x,z){
  if(z>=-32)return QUAY_TOP;
  if(z>=-40)return 6;
  let t=sstep(z,-40,-80);
  let h=6+Math.round(t*9)+Math.round(vnoise(x*1.1,z*1.1,11)*2.4)-1;
  return Math.max(5,h);
}
function buildLand(){
  for(let x=-62;x<=36;x++)for(let z=-92;z<=QUAY_FRONT;z++){
    const top=landTop(x,z);
    for(let y=-3;y<=top;y++){
      let c;
      if(z>=-32)c=pick(P.cobble,hash(x,y,z,1));
      else if(z>=-40)c=hash(x,y,z,2)>.72?pick(P.grass,hash(x,y,z,3)):pick(P.cobble,hash(x,y,z,4));
      else c=pick(P.grass,hash(x,y,z,5));
      if(y===top&&z>=-17)c=pick(P.wet,hash(x,y,z,6));
      if(y<top-1)c=pick([0x6a6559,0x5f5a50,0x757064],hash(x,y,z,7));
      stone.set(x,y,z,c,y===top?{top:c}:{side:c});
    }
  }
  // quay apron detailing: cobbles, wet band, drainage
  paintBox(stone,-62,36,QUAY_TOP,QUAY_TOP,-QUAY_FRONT,-20,P.cobble);
  fillBox(stone,-62,36,QUAY_TOP,QUAY_TOP,-16,-15,[0x6f6a5f,0x62605a],{top:[0x5e6a60,0x6a7468]});
  // retaining wall apron → terrace
  walls(stone,-62,36,-32,-31,5,6,P.block,{s:9});
  fillBox(stone,-62,36,6,6,-31,-31,P.stoneL?0xa09a8a:P.block);
  // quay-front face reinforcement + ladder
  for(let x=-62;x<=36;x++)for(let y=-3;y<=QUAY_TOP;y++){
    const h=hash(x,y,QUAY_FRONT,13);
    stone.set(x,y,QUAY_FRONT,pick([0x877f70,0x767066,0x918a7c,0x6a6459],h),{side:pick([0x877f70,0x767066,0x918a7c],h)});
    if(y<=1)paintBox(stone,x,x,-3,1,QUAY_FRONT,QUAY_FRONT,pick(P.wet,h));
  }
  // steps down to the water
  for(let i=0;i<5;i++){
    const y=QUAY_TOP-i;
    fillBox(stone,-8,-3,y,y,-QUAY_FRONT+i,-QUAY_FRONT+i,P.block,{top:[0x9a9384,0x8e887a]});
    fillBox(stone,-8,-3,y,y,-QUAY_FRONT+i,-QUAY_FRONT+i+1,P.block);
  }
  fillBox(stone,-8,-3,-1,0,-QUAY_FRONT+5,-QUAY_FRONT+6,P.wet);
  // timber posts in the water along the quay
  for(let x=-58;x<=20;x+=7){
    for(let y=-2;y<=2;y++)for(let dx=0;dx<=1;dx++)for(let dz=0;dz<=1;dz++)
      stone.set(x+dx,y,QUAY_FRONT+1+dz,y>1?P.timberL:0x4f5a4e);
    stone.set(x,3,QUAY_FRONT+1,P.timberL);stone.set(x+1,3,QUAY_FRONT+2,P.timberL);
  }
}
function house(x0,x1,z0,z1,yb,h,wall,roof,o={}){
  walls(stone,x0,x1,yb,yb+h,z0,z1,wall,{s:31});
  fillBox(stone,x0,x1,yb,yb,z0,z1,P.block);
  gable(stone,x0,x1,z0,z1,yb+h+1,o.pitch||3,roof);
  // windows on the harbour face (+z)
  const wz=z1;
  for(let x=x0+2;x<=x1-1;x+=3){
    for(let y=yb+2;y<=yb+h-1;y+=3){
      const lit=hash(x,y,z0,71)>(o.dark?.75:.55);
      stone.erase(x,y,wz);stone.erase(x,y+1,wz);
      glow.set(x,y,wz,P.glass);glow.set(x,y+1,wz,0xffe0a0);
      if(lit)halos.push({x:x+.5,y:y+1,z:wz+1,s:7,c:0xffc46a,p:hash(x,y,0,72)*9});
    }
  }
  // door
  fillBox(stone,x0+Math.floor((x1-x0)/2),x0+Math.floor((x1-x0)/2)+1,yb,yb+2,z1,z1,P.timberD);
  return {x:x0+(x1-x0)/2,y:yb,z:z1};
}
function quayLantern(x,z){
  fillBox(stone,x,x,QUAY_TOP+1,QUAY_TOP+3,z,z,P.iron);
  stone.set(x,QUAY_TOP+4,z,P.ironL);
  glow.set(x,QUAY_TOP+3,z,P.glass);
  halos.push({x,y:QUAY_TOP+3.5,z,s:12,c:0xffc163,p:hash(x,0,z,81)*9});
}
function buildQuayProps(){
  for(let x=-56;x<=22;x+=9)fillBox(stone,x,x+1,QUAY_TOP+1,QUAY_TOP+2,QUAY_FRONT+1,QUAY_FRONT+1,P.iron,{top:P.ironL});
  for(let x=-52;x<=20;x+=13)quayLantern(x,QUAY_FRONT+4);
  // crates & barrels districts
  const spots=[[-52,-24],[-48,-27],[-45,-23],[-24,-28],[-20,-24],[8,-26],[12,-22]];
  spots.forEach((s,i)=>{crate(stone,s[0],QUAY_TOP+1,s[1],i%3===0?3:2);});
  for(let i=0;i<7;i++){const x=-38+((i*5)%22),z=-22-((i*7)%9);barrel(stone,x,QUAY_TOP+1,z);}
  // cargo stacked on the apron
  for(let i=0;i<5;i++){crate(stone,16+((i*2)%6),QUAY_TOP+1+Math.floor(i/3)*3,-24+((i*3)%5),2);}
  // fishing nets on frames + fish crates
  for(let i=0;i<3;i++){
    const x=-16+i*6;
    fillBox(stone,x,x,QUAY_TOP+1,QUAY_TOP+3,-24,-24,P.timberD);
    fillBox(stone,x+4,x+4,QUAY_TOP+1,QUAY_TOP+3,-24,-24,P.timberD);
    stampLine(stone,[x,QUAY_TOP+3,-24],[x+4,QUAY_TOP+3,-24],0x6f6a5f);
    for(let a=0;a<4;a++)stone.set(x+1+a,QUAY_TOP+2-a,-24,0xd8d2c2);
  }
  for(let i=0;i<6;i++)crate(stone,-14+i*2,QUAY_TOP+1,-19,2);
  paintBox(stone,-14,-3,QUAY_TOP+2,QUAY_TOP+2,-19,-19,[0xa9bcc2,0x8fa6ad,0xc7d2d6]);
}
function buildBuildings(){
  house(-52,-32,-48,-34,7,9,[P.block,P.brick],[P.roof,P.roofD],{pitch:4,dark:false});
  // hoist beam on the warehouse
  stampLine(stone,[-42,18,-34],[-42,18,-26],P.timberD);
  stampLine(stone,[-42,18,-26],[-42,15,-26],P.timberD);
  crate(stone,-43,14,-27,2);
  house(-30,-20,-46,-36,7,7,[P.brick,P.brickDark?0x8b4436:P.brick],[P.roof],{pitch:3});
  fillBox(stone,-30,-20,10,11,-36,-36,P.timberD); // sail loft beam
  fillBox(stone,-27,-23,10,11,-35,-35,P.sail2);  // canvas stored outside
  const che=-14;
  house(-18,-6,-46,-35,7,8,[P.plaster,P.plaster2],[0x7a4a3c,P.roof],{pitch:3});
  // awning + sign + chimney
  fillBox(stone,-17,-7,QUAY_TOP+3,QUAY_TOP+3,-34,-31,[P.red,0xf0e6d0]);
  for(let x=-17;x<=-7;x+=5)fillBox(stone,x,x,QUAY_TOP+1,QUAY_TOP+2,-31,-31,P.timberD);
  fillBox(stone,-11,-11,15,18,-43,-42,[P.brick,P.brickDark?0x8b4436:P.brick]);
  fillBox(stone,-12,-10,18,19,-44,-41,0x5d5a55);
  fillBox(stone,-18,-16,QUAY_TOP+1,QUAY_TOP+4,-30,-30,P.iron);
  fillBox(stone,-19,-16,QUAY_TOP+4,QUAY_TOP+4,-31,-30,P.glass);
  halos.push({x:-17,y:QUAY_TOP+4.5,z:-30,s:14,c:0xffb85c,p:2.1});
  house(2,14,-48,-36,7,9,[P.plaster,P.plaster2],[P.roof,P.roofD],{pitch:4});
  // customs clock tower
  walls(stone,6,11,7,21,-34,-30,[P.plaster,P.plaster2]);
  gable(stone,6,11,-34,-30,22,3,P.roof);
  disc(stone,8.5,18,-30,2.6,'z','z',P.cream);
  stampLine(stone,[8,18,-30.5],[8,20,-30.5],P.iron);
  stampLine(stone,[8,18,-30.5],[10,18,-30.5],P.iron);
  glow.set(8,21,-32,P.glass);halos.push({x:8.5,y:21.5,z:-32,s:10,c:0xffd27a,p:5.5});
  house(18,26,-32,-24,5,6,[0xb98a52,P.timber],[P.roofD],{pitch:2,dark:true}); // boat shed
  fillBox(stone,18,26,5,5,-24,-24,0x000000?0x2c2a26:0);
  house(-44,-36,-60,-52,12,6,[P.plaster2,P.plaster],[P.roof],{pitch:3});
  house(-26,-18,-64,-56,14,5,[P.brick],[P.roofD],{pitch:3});
  house(-2,-10,-62,-54,13,5,[P.plaster,P.plaster2],[P.roof],{pitch:3});
  // trees
  const tp=[[-58,-44,7],[-56,-56,9],[-40,-64,12],[-30,-68,14],[-8,-70,15],[4,-60,8],[16,-44,6],[22,-56,11],[32,-46,7]];
  tp.forEach((t,i)=>tree(stone,t[0],landTop(t[0],t[1]),t[1],5+(i%3),i%2===0));
  // distant headlands
  for(let x=44;x<=88;x++)for(let z=-30;z<=34;z++){
    const d=Math.hypot((x-66)/24,(z-2)/20);
    const h=Math.max(0,Math.round((1-d)*9+vnoise(x*1.3,z*1.3,14)*2));
    if(h<=0)continue;
    for(let y=0;y<=h;y++)stone.set(x,y,z,pick([0x53615b,0x4a5a54,0x5f6b60],hash(x,y,z,91)));
  }
  for(let x=-96;x<=-66;x++)for(let z=-60;z<=-20;z++){
    const d=Math.hypot((x+82)/22,(z+40)/18);
    const h=Math.max(0,Math.round((1-d)*7+vnoise(x*1.2,z*1.2,13)*2));
    if(h<=0)continue;
    for(let y=0;y<=h;y++)stone.set(x,y,z,pick([0x4e5d58,0x455551],hash(x,y,z,92)));
  }
}
function buildBreakwater(){
  for(let x=BW_X0;x<=BW_X1;x++)for(let z=QUAY_FRONT;z<=BW_Z;z++){
    const edge=Math.min(x-BW_X0,BW_X1-x,z-QUAY_FRONT,BW_Z-z);
    const top=4+Math.round(sstep(edge,0,4)*2.2+vnoise(x*1.7,z*1.7,7)*2);
    for(let y=-3;y<=top;y++){
      const h=hash(x,y,z,101);
      stone.set(x,y,z,y===top?pick([P.rubble,0x8f877a,0x6a6559],h):pick([0x666156,0x57524a],h));
    }
    if(edge===0&&hash(x,0,z,102)>.6)stone.erase(x,top,z);
  }
  // walkway along the breakwater
  fillBox(stone,BW_X0+3,BW_X1-2,7,7,QUAY_FRONT,BW_Z-4,P.block,{top:[0x9a9384,0x8b8476]});
  for(let z=QUAY_FRONT+2;z<BW_Z-4;z+=6){
    fillBox(stone,BW_X0+1,BW_X0+1,7,9,z,z,P.timberD);
    glow.set(BW_X0+1,9,z,0x9de3ff);
  }
  // lighthouse
  const yb=7;
  cyl(stone,LX,LZ,4.2,yb,yb+3,P.block);
  for(let y=yb+4;y<=yb+15;y++){
    const r=lerp(4,2.4,(y-yb-4)/11);
    const band=(Math.floor((y-yb-4)/4)%2===0);
    cyl(stone,LX,LZ,r,y,y,band?[P.cream,0xf6efdd]:[P.red,0xa8412f]);
  }
  cyl(stone,LX,LZ,3.3,yb+16,yb+16,P.ironL);
  fillBox(stone,LX-3,LX+3,yb+16,yb+16,LZ-3,LZ+3,P.iron);
  cyl(stone,LX,LZ,2.4,yb+17,yb+19,P.iron);
  for(let y=yb+17;y<=yb+19;y++)for(let a=-2;a<=2;a++)for(let b=-2;b<=2;b++)
    if(a*a+b*b<5){stone.erase(LX+a,y,LZ+b);glow.set(LX+a,y,LZ+b,y===yb+18?0xfff0c0:P.glass);}
  cyl(stone,LX,LZ,3.2,yb+20,yb+20,P.ironL);
  cyl(stone,LX,LZ,2.4,yb+21,yb+23,P.roofD);
  stone.set(LX,yb+24,LZ,P.gold);
  halos.push({x:LX+.5,y:yb+18.5,z:LZ+.5,s:44,c:0xffe8b0,p:.4});
  lampLight=new THREE.PointLight(0xffd79a,60,80,2);lampLight.position.set(LX+.5,yb+18.5,LZ+.5);scene.add(lampLight);
  beamY=yb+18.5;
}
/* ══════════════ 6. sea ══════════════ */
function buildSea(){
  for(let x=-SEA_R;x<=SEA_R;x++)for(let z=-SEA_R;z<=SEA_R;z++){
    if(stone.has(x,0,z)||stone.has(x,1,z)||stone.has(x,2,z))continue;
    const n1=vnoise(x,z,13),n2=vnoise(x*1.9,z*1.9,5);
    const t=clamp(n1*.72+n2*.4-0.18+.26*sstep(Math.hypot(x*.6,z*.66),8,58),0,1);
    let c=pick(P.sea,t);
    if(hash(x,3,z,111)>.985)c=P.foam;
    if(hash(x,7,z,112)>.978)c=0x1d5c53;
    let m=1;
    if(stone.has(x,0,z+1)||stone.has(x+1,0,z)||stone.has(x-1,0,z)||stone.has(x,0,z-1)||stone.has(x,1,z))m=.78;
    if(m<1)c=new THREE.Color(c).multiplyScalar(m).getHex();
    sea.set(x,0,z,c);
  }
}
/* foam collars against the quay & piers */
const foamStone=new Vox();
function foamEdge(){
  for(let x=-62;x<=24;x++){
    if(hash(x,0,0,121)>.35)foamStone.set(x,1,QUAY_FRONT+1,P.foam);
    if(hash(x,0,0,122)>.6)foamStone.set(x,1,QUAY_FRONT+2,P.foam);
  }
  for(let z=QUAY_FRONT+1;z<BW_Z;z++){
    if(hash(0,0,z,123)>.4)foamStone.set(BW_X0-1,1,z,P.foam);
    if(hash(0,0,z,124)>.5)foamStone.set(BW_X1+1,1,z,P.foam);
  }
}
/* left pier with a green light */
function buildPier(){
  for(let x=-58;x<=-50;x++)for(let z=QUAY_FRONT;z<=6;z++){
    const top=5;
    for(let y=-3;y<=top;y++)stone.set(x,y,z,y===top?pick(P.block,hash(x,y,z,131)):pick([0x63605a,0x55524c],hash(x,y,z,132)));
  }
  fillBox(stone,-57,-51,6,6,QUAY_FRONT,6,P.block,{top:[0x9a9384,0x8b8476]});
  fillBox(stone,-55,-53,7,9,3,4,P.iron);
  fillBox(stone,-56,-52,10,11,2,5,P.roofD);
  for(let y=10;y<=11;y++)for(let x=-55;x<=-53;x++)for(let z=3;z<=4;z++){stone.erase(x,y,z);glow.set(x,y,z,0x62e39a);}
  halos.push({x:-54,y:10.5,z:3.5,s:20,c:0x6ff0ae,p:1.7});
  const pl=new THREE.PointLight(0x6ff0ae,28,44,2);pl.position.set(-54,10.5,3.5);scene.add(pl);pierLight=pl;
  quayLantern(-48,-8);
  for(let i=0;i<3;i++)crate(stone,-57,7,-12+i*4,2);
}
/* ══════════════ 7. the ship ══════════════ */
const HULL=[[-17,3.1],[-15.5,4.3],[-12,5],[-6,5.1],[1,5],[6,4.7],[9,4.1],[12,3.3],[14.5,2.4],[16,1.5],[17,.7]];
const KEEL=[[-17,1],[-14,-1],[-9,-3],[-3,-4],[4,-4],[9,-3],[13,-1],[16,0]];
function tbl(t,x){
  if(x<=t[0][0])return t[0][1];
  for(let i=1;i<t.length;i++)if(x<=t[i][0]){const a=t[i-1],b=t[i];return lerp(a[1],b[1],(x-a[0])/(b[0]-a[0]));}
  return t[t.length-1][1];
}
const breadthAt=z=>tbl(HULL,z),keelAt=z=>tbl(KEEL,z),sheerAt=z=>3+2*Math.pow(Math.abs(z)/17,2.4);
let shipVox,sailVox,shipGlow,rigPts,foamShip;
function buildShip(){
  shipVox=new Vox();sailVox=new Vox();shipGlow=new Vox();rigPts=[];foamShip=new Vox();
  const V=shipVox;
  for(let z=-17;z<=17;z++){
    const hb=breadthAt(z),keel=Math.round(keelAt(z)),deck=Math.round(sheerAt(z));
    for(let y=keel;y<=deck;y++){
      const f=(y-keel)/Math.max(1,deck-keel);
      const w=Math.round(hb*(.34+.66*Math.pow(f,.66)));
      for(let x=-w;x<=w;x++){
        let c=P.hullBot;
        if(y===1)c=P.hull;else if(y===2)c=P.hullStripe;else if(y>2)c=P.hull;
        if(y===deck)c=P.hullWhite;
        V.set(x,y,z,c,y===deck?{top:P.deck}:{side:c});
      }
    }
    // gun ports & rails
    const w=Math.round(hb*(.34+.66*Math.pow(1,1)));
    for(const s of[-1,1]){
      if((z+40)%3===0&&z>-14&&z<8)V.set(s*w,2,z,P.hullStripe);
      if((z+40)%2===0)for(let y=1;y<=Math.round(sheerAt(z));y++){V.set(s*w,y,z,y===1?0x1a1d22:P.hull);V.set(s*(w+1),y,z,y%2?0x0f1115:P.hullStripe);}
    }
  }
  // bulwark / rail
  for(let z=-16;z<=16;z++){
    const hb=breadthAt(z),w=Math.round(hb),deck=Math.round(sheerAt(z));
    for(const s of[-1,1]){
      if((z+40)%2===0)V.set(s*w,deck+1,z,P.timberD);
      V.set(s*(w),deck+2,z,P.timberL);
      V.set(s*(w+1),deck+2,z,P.timberL);
    }
    V.set(0,deck+2,z,hash(0,z,0,141)>.5?P.timberL:P.deckD);
  }
  paintBox(V,-2,2,3,3,16,17,P.hullWhite);
  // forecastle & poop
  for(let z=11;z<=16;z++){const w=Math.round(breadthAt(z))-1,d=Math.round(sheerAt(z));
    fillBox(V,-w,w,d+1,d+1,-z,-z,[P.deck,P.deckD],{top:[0xc6975c,P.deck]});}
  for(let z=-17;z<=-10;z++){const w=Math.round(breadthAt(z))-1,d=Math.round(sheerAt(z));
    fillBox(V,-w,w,d+1,d+1,z,z,[P.deck,P.deckD],{top:[0xc6975c,P.deck]});}
  // stern house / gallery
  fillBox(V,-3,3,4,6,-17,-13,P.hullWhite);
  paintBox(V,-3,3,6,6,-17,-13,P.hullStripe);
  for(const x of[-2,0,2]){V.erase(x,5,-17);shipGlow.set(x,5,-17,0xffd68a);V.set(x,4,-17,P.hull);}
  shipGlow.set(-3,5,-15,0xffd68a);shipGlow.set(3,5,-15,0xffd68a);
  // figurehead & trailboards
  stampLine(V,[0,3,18],[0,5,17],P.cream);
  V.set(0,4,19,P.cream);V.set(0,5,19,P.cream);V.set(1,4,19,P.cream);V.set(-1,4,19,P.cream);
  V.set(0,3,18.5?18:18,0xf3e8cd);
  // hatches, deck furniture
  const hatch=[[7,3],[-1,3],[-8,2]];
  hatch.forEach(h=>{const d=Math.round(sheerAt(h[0]))+1;fillBox(V,-h[1],h[1],d,d,h[0]-1,h[0]+1,[P.deckL?0xcb9f63:P.deck,P.deck]);});
  const dk=z=>Math.round(sheerAt(z))+1;
  barrel(V,-3,dk(4),2);barrel(V,3,dk(2),1);barrel(V,-2,dk(-6),0);
  crate(V,2,dk(-4),1,2);
  cyl(V,0,dk(9),1.2,dk(9),dk(9)+1,P.timberL);
  for(let a=0;a<4;a++){const an=a*Math.PI/2;V.set(Math.round(Math.cos(an)*2),dk(9)+1,9+Math.round(Math.sin(an)*2),P.timberD);}
  // crew on deck
  figure(V,1,dk(6),-2,0xc14b3a,0x2f3a44);
  figure(V,-2,dk(-11),0,0x2f5f86,0x33302c);
  figure(V,0,dk(15),1,0xd8a441,0x2b333a);
  // masts, yards, sails
  const masts={main:{z:-3,top:28},fore:{z:8,top:24},miz:{z:-11,top:21}};
  for(const k in masts){const m=masts[k],d=Math.round(sheerAt(m.z));
    stampLine(V,[0,d,m.z],[0,m.top,m.z],P.timberD,{thick:1});
    V.set(0,m.top+1,m.z,P.timberL);
  }
  function yard(z,y,hw){
    for(let i=-hw;i<=hw;i++){const droop=Math.round(.9*Math.pow(Math.abs(i)/hw,2));
      V.set(i,y-droop,z,P.timberD);V.set(i,y-droop,z+1,P.timber);}
    V.set(-hw,y-1,z,P.timberL);V.set(hw,y-1,z,P.timberL);
  }
  function furl(z,y,hw){
    for(let i=-hw;i<=hw;i++){const droop=Math.round(.9*Math.pow(Math.abs(i)/hw,2));
      const b=Math.round(1.1*Math.pow(Math.sin(Math.PI*((i+hw)/(2*hw))),.6));
      sailVox.set(i,y+1-droop,z+1,b>1?P.sail:P.sail2);
      if(hash(i,y,z,151)>.6)sailVox.set(i,y+2-droop,z+1,P.sailHem);
    }
  }
  function sail(cz,hw,yTop,yBot,bulge,bands){
    for(let i=-hw;i<=hw;i++){
      const u=(i+hw)/(2*hw),s=Math.sin(Math.PI*u);
      const yT=yTop-Math.round(.9*Math.pow(Math.abs(i)/hw,2));
      const yB=yBot-Math.round(1.7*s);
      for(let y=yB;y<=yT;y++){
        const w=(y-yB)/Math.max(1,yT-yB);
        const b=Math.round(bulge*s*Math.sin(Math.PI*(.12+.76*w)));
        let c=(y===yB||y===yT)?P.sailHem:(bands&&bands.includes(y)?P.redSail:(hash(i,y,cz,152)>.66?P.sail2:P.sail));
        sailVox.set(i,y,cz+b,c);
      }
    }
  }
  sail(8,4.5,17.5,11,1.7,[15,16]);      // fore course, set
  sail(8,3.6,22.5,18.5,1.2);            // fore topsail
  furl(-3,17,5.2);                      // main course furled
  yard(-3,18,5.2);
  sail(-3,4.2,23,19,1.4,[21]);          // main lower topsail
  yard(-3,23.5,4.2);
  sail(-3,2.6,26.8,24.4,.7);            // topgallant
  yard(-3,27,2.6);
  yard(8,18,4.6);yard(8,23,3.8);yard(8,27,2.4);
  furl(8,27.4,2.4);
  // spanker (fore-and-aft) on the mizzen
  function triYZ(pts,x,bulge){
    const zMin=Math.min(...pts.map(p=>p[0])),zMax=Math.max(...pts.map(p=>p[0]));
    for(let z=Math.ceil(zMin);z<=Math.floor(zMax);z++)for(let y=-2;y<=30;y++){
      let inside=false,w=[];
      for(let i=0;i<3;i++){
        const a=pts[i],b=pts[(i+1)%3];
        const cr=(b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(z-a[0]);
        w.push(cr);
      }
      const pos=w.filter(v=>v>=-.5).length,neg=w.filter(v=>v<=.5).length;
      inside=(pos===3||neg===3);
      if(!inside)continue;
      const u=(z-zMin)/Math.max(1,zMax-zMin),v=(y-(-2))/32;
      sailVox.set(x+Math.round(bulge*Math.sin(Math.PI*u)*Math.sin(Math.PI*v*1.4)),y,z,P.sail);
    }
  }
  triYZ([[0,20],[-11,20],[-12,10]],0,-1.3);
  stampLine(V,[0,20,-11],[0,20.5,-13],P.timberD);
  stampLine(V,[0,10,-11],[0,10,-13],P.timberD);
  // jibs
  triYZ([[8,23],[26,10],[8,15]],0,1.2);
  triYZ([[12,17],[26,10.5],[12,12]],0,.9);
  // bowsprit
  stampLine(V,[0,Math.round(sheerAt(16))+1,16],[0,9,26],P.timberD,{thick:1});
  stampLine(V,[0,9,26],[0,10.5,30],P.timberL);
  stampLine(V,[-2,5,17],[0,9,25],P.timberD);
  stampLine(V,[2,5,17],[0,9,25],P.timberD);
  // anchor + cable
  fillBox(V,-1,1,2,3,17,17,P.iron);
  stampLine(V,[0,2,17],[0,1,19],P.iron);
  stampLine(V,[0,1,19],[1,-3,22],0x3a3a34);
  for(let i=0;i<6;i++)V.set(Math.round(i*.2),3-Math.round(i*.3),17+i,P.ironL);
  shipGlow.set(-4,5,-17,0xfff0c0);shipGlow.set(4,5,-17,0xfff0c0);
  shipGlow.set(-5,6,12,0x62e39a);shipGlow.set(5,6,12,0xff6a5a);
  // rigging
  const L=(a,b)=>{rigPts.push(a[0],a[1],a[2],b[0],b[1],b[2]);};
  for(const k in masts){
    const m=masts[k],d=Math.round(sheerAt(m.z)),top=m.top;
    for(const s of[-1,1])for(const off of[-2.2,0,2.2]){
      L([s*(breadthAt(m.z+off)-.4),d+1,m.z+off],[0,top-4,m.z]);
    }
    for(let r=1;r<8;r++){const t=r/8;
      for(const s of[-1,1]){
        const x0=s*(breadthAt(m.z)-.4)*(1-t),x1=s*(breadthAt(m.z)-.4)*(1-t)-s*.0;
        L([x0,d+1+(top-4-d-1)*t,m.z-2.2*(1-t)],[x0,d+1+(top-4-d-1)*t,m.z+2.2*(1-t)]);
      }
    }
  }
  L([0,24,8],[0,10.5,30]);L([0,23,8],[0,15,12]);L([0,28,-3],[0,20,8]);
  L([0,21,-11],[0,17,-3]);L([0,28,-3],[0,7,-17]);L([0,24,8],[0,18,17]);
  L([-5.2,18,8],[-4.6,4,10]);L([5.2,18,8],[4.6,4,10]);
  L([-5.2,18,-3],[-4.6,4,-5]);L([5.2,18,-3],[4.6,4,-5]);
  // foam collar (ship local)
  for(let z=-17;z<=17;z++){
    const hb=Math.round(breadthAt(z))+1;
    for(const s of[-1,1])if(hash(s,z,0,161)>.25)foamShip.set(s*hb,1,z,P.foam);
    if(hash(0,z,0,162)>.4)foamShip.set(0,1,z+hb,P.foam);
  }
  for(let z=18;z<=30;z++)if(hash(0,z,0,163)>.5)foamShip.set(Math.round(Math.sin(z)*1.2),1,z,P.foam);
  // flags
  flagVox=new Vox();ensign=new Vox();
  for(let x=1;x<=6;x++)for(let y=0;y<=3;y++){
    ensign.set(x,28-y,-3,x<=2&&y===1?0xf0e6d0:(y===1?0xf0e6d0:P.red));
    if(y===1&&x>=1)ensign.set(x,28-y,-3,x===1?0xf0e6d0:P.red);
  }
  ensign.set(3,27,-3,0xf0e6d0);ensign.set(4,27,-3,0xf0e6d0);
  for(let x=1;x<=4;x++)for(let y=0;y<=2;y++)flagVox.set(x,24-y,8,(x+y)%2?P.cream:P.blue);
}
/* ══════════════ 8. boat, gulls, clouds, smoke, people ══════════════ */
function buildBoat(){
  const b=new Vox();
  for(let z=-3;z<=3;z++){
    const w=Math.max(0,Math.round(1.2*(1-Math.pow(Math.abs(z)/3.5,2))));
    for(let y=-1;y<=0;y++)for(let x=-w;x<=w;x++)b.set(x,y,z,y<0?P.hullBot:P.timber);
    b.set(0,1,z,z===3?P.timberL:P.timberD);
  }
  fillBox(b,-1,1,1,1,-3,-2,P.timberL);
  figure(b,0,1,-1,0x2b3a44,0x24201c);
  figure(b,0,1,2,0xd8a441,0x2f3a44);
  b.set(-2,1,0,P.timberL);b.set(-3,1,1,P.timberL);b.set(-4,1,2,P.timberL);
  b.set(2,1,0,P.timberL);b.set(3,1,1,P.timberL);b.set(4,1,2,P.timberL);
  return b;
}
function buildGull(){
  const b=new Vox();
  b.set(0,0,-1,P.white);b.set(0,0,0,0xf7f4ea);b.set(0,0,1,P.white);b.set(0,0,2,0xd9d3c4);
  const w=new Vox();
  for(let i=1;i<=4;i++){w.set(i,0,0,P.white);w.set(-i,0,0,P.white);}
  w.set(4,0,1,0x3c4048);w.set(-4,0,1,0x3c4048);
  return {body:b,wing:w};
}
function cloudVox(w,h,d,seed){
  const v=new Vox();
  for(let x=-w;x<=w;x++)for(let y=-h;y<=h;y++)for(let z=-d;z<=d;z++){
    const q=(x/w)**2+((y/h)**2)*1.9+(z/d)**2;
    if(q<=1.05&&hash(x,y,z,seed)>.22)
      v.set(x,y,z,y>0?[0xfbf5e8,0xf3ecdd,0xfffaf0]:[0xcfc8bd,0xbfb8ae,0xd6d0c6]);
  }
  for(let i=0;i<3;i++){const cx=Math.round((hash(i,1,seed,3)-.5)*w*1.4),cz=Math.round((hash(i,2,seed,4)-.5)*d);
    for(let x=-3;x<=3;x++)for(let y=-2;y<=2;y++)for(let z=-3;z<=3;z++)
      if(hash(x,y,z,seed+i)>.4)v.set(cx+x,h-1+y,cz+z,[0xf6efe2,0xe8e1d4]);}
  return v;
}
const people=[];
function addPerson(path,coat,trous,speed){
  const v=new Vox();figure(v,0,0,0,coat,trous);
  const mesh=new THREE.Mesh(voxGeo(v,{jit:.04}),solidMat.clone());
  mesh.castShadow=true;scene.add(mesh);
  people.push({mesh,path,t:Math.random(),speed});
}
const smokePuffs=[];
/* ══════════════ 9. materials & meshes ══════════════ */
const solidMat=new THREE.MeshLambertMaterial({vertexColors:true});
const glowMat=new THREE.MeshBasicMaterial({vertexColors:true,fog:true,toneMapped:false});
const foamMat=new THREE.MeshLambertMaterial({vertexColors:true,transparent:true,opacity:.9,depthWrite:false});
const waterMat=new THREE.MeshLambertMaterial({vertexColors:true});
waterMat.onBeforeCompile=sh=>{
  sh.uniforms.uTime=uTime;sh.uniforms.uSpark=uSpark;
  sh.vertexShader=sh.vertexShader
    .replace('#include <common>','#include <common>\nvarying vec3 vWp;varying float vUpY;')
    .replace('#include <begin_vertex>','#include <begin_vertex>\nvWp=(modelMatrix*vec4(position,1.0)).xyz;vUpY=normal.y;');
  sh.fragmentShader=sh.fragmentShader
    .replace('#include <common>','#include <common>\nuniform float uTime;uniform float uSpark;varying vec3 vWp;varying float vUpY;')
    .replace('#include <color_fragment>',`#include <color_fragment>
      float w1=sin(vWp.x*0.30+uTime*1.25)*sin(vWp.z*0.26-uTime*1.05);
      float w2=sin((vWp.x*0.62+vWp.z*0.44)*0.17-uTime*0.62);
      diffuseColor.rgb*= (0.92+0.12*w1+0.10*w2);
      if(vUpY>0.5){
        float g=sin(vWp.x*1.31+uTime*2.3)*0.5+sin(vWp.z*1.09-uTime*1.9)*0.5;
        g=pow(max(g,0.0),7.0);
        diffuseColor.rgb+=vec3(1.0,0.92,0.74)*g*uSpark;
      }`);
};
function waveMat(loftFreq,flag){
  const m=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide});
  m.onBeforeCompile=sh=>{
    sh.uniforms.uTime=uTime;sh.uniforms.uAmp=flag?uFlagAmp:uSailAmp;
    sh.vertexShader=sh.vertexShader
      .replace('#include <common>','#include <common>\nuniform float uTime;uniform float uAmp;')
      .replace('#include <begin_vertex>',`#include <begin_vertex>
        ${flag?`float w=clamp(transformed.x/5.0,0.0,1.0);
                 transformed.z += sin(uTime*6.0 - transformed.x*0.9 + transformed.y*0.3)*uAmp*w;`
              :`transformed.z += sin(uTime*1.7 + transformed.x*0.24 + transformed.y*0.11)*uAmp*0.5;`}`);
  };
  return m;
}
const sailMat=waveMat(0,false),flagMat=waveMat(0,true);

const halos=[];let lampLight=null,pierLight=null,beamY=0,flagVox,ensign;
let beamGroup;

function makeHaloTex(){
  const s=128,c=document.createElement('canvas');c.width=c.height=s;
  const g=c.getContext('2d'),grd=g.createRadialGradient(s/2,s/2,0,s/2,s/2,s/2);
  grd.addColorStop(0,'rgba(255,255,255,.95)');grd.addColorStop(.22,'rgba(255,238,196,.5)');
  grd.addColorStop(.55,'rgba(255,206,130,.16)');grd.addColorStop(1,'rgba(255,190,110,0)');
  g.fillStyle=grd;g.fillRect(0,0,s,s);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t;
}
function meshOf(vox,mat,cast=true,recv=true,flat=false){
  const m=new THREE.Mesh(voxGeo(vox,{skipBottom:flat}),mat);
  m.castShadow=cast;m.receiveShadow=recv;return m;
}

/* ── build ── */
buildLand();buildBuildings();buildBreakwater();buildPier();buildQuayProps();buildShip();buildSea();foamEdge();

const townMesh=meshOf(stone,solidMat);scene.add(townMesh);
const glowMesh=meshOf(glow,glowMat,false,false,true);glowMesh.renderOrder=1;scene.add(glowMesh);
const seaMesh=new THREE.Mesh(voxGeo(sea,{skipBottom:true,flatAO:true,jit:.07}),waterMat);
seaMesh.receiveShadow=true;scene.add(seaMesh);
const farWater=new THREE.Mesh(new THREE.PlaneGeometry(1700,1700),
  new THREE.MeshBasicMaterial({color:new THREE.Color(0x1a3d49),fog:true}));
farWater.rotation.x=-Math.PI/2;farWater.position.set(0,.18,0);scene.add(farWater);
const quayFoam=meshOf(foamStone,foamMat,false,false,true);quayFoam.renderOrder=2;scene.add(quayFoam);

/* ship group */
const ship=new THREE.Group();
ship.position.copy(SHIP_POS);ship.rotation.y=SHIP_ROT;scene.add(ship);
ship.add(meshOf(shipVox,solidMat));
const sMesh=meshOf(sailVox,sailMat,true,false);ship.add(sMesh);
const sgMesh=new THREE.Mesh(voxGeo(shipGlow,{flatAO:true}),glowMat);sgMesh.renderOrder=1;ship.add(sgMesh);
const shipFoam=new THREE.Mesh(voxGeo(foamShip,{flatAO:true}),foamMat);shipFoam.renderOrder=2;ship.add(shipFoam);
const rigGeo=new THREE.BufferGeometry();rigGeo.setAttribute('position',new THREE.Float32BufferAttribute(rigPts,3));
ship.add(new THREE.LineSegments(rigGeo,new THREE.LineBasicMaterial({color:0x241f1c,transparent:true,opacity:.8})));
const ensMesh=new THREE.Mesh(voxGeo(ensign,{jit:.03}),flagMat);ship.add(ensMesh);
const sigMesh=new THREE.Mesh(voxGeo(flagVox,{jit:.03}),flagMat);ship.add(sigMesh);

/* rotating light beam */
beamGroup=new THREE.Group();beamGroup.position.set(LX+.5,beamY,LZ+.5);scene.add(beamGroup);
const beamMat=new THREE.ShaderMaterial({
  uniforms:{uCol:{value:new THREE.Color(0xffe4ae)},uOp:{value:.16}},
  transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,toneMapped:false,
  vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec2 vUv;uniform vec3 uCol;uniform float uOp;
    void main(){float a=pow(clamp(vUv.y,0.,1.),2.1)*uOp;gl_FragColor=vec4(uCol,a);}`
});
for(let i=0;i<2;i++){
  const g=new THREE.ConeGeometry(11,72,20,1,true);g.translate(0,-36,0);
  const m=new THREE.Mesh(g,beamMat);m.rotation.x=-Math.PI/2;m.rotation.y=0;
  const holder=new THREE.Group();holder.rotation.y=i*Math.PI;holder.add(m);beamGroup.add(holder);
}

/* boat */
const boatG=new THREE.Group();scene.add(boatG);
const boatMesh=meshOf(buildBoat(),solidMat);boatG.add(boatMesh);

/* clouds */
const clouds=[];
[[0,46,-30,9,3,6],[40,52,20,7,2.6,5],[-46,44,14,8,3,5],[16,58,-58,10,3,7],[-30,50,52,7,2.4,6],[70,48,-8,6,2.4,5]]
.forEach((c,i)=>{const m=new THREE.Mesh(voxGeo(cloudVox(c[3],c[4],c[5],i*17+3),{jit:.05,flatAO:false}),solidMat);
  m.position.set(c[0],c[1],c[2]);m.castShadow=false;scene.add(clouds.push(m)&&m);clouds[i]={mesh:m,v:.6+hash(0,i,0,7)*.7,x:c[0]};});

/* gulls */
const gulls=[];
const gullParts=buildGull();
const gullGeo={body:voxGeo(gullParts.body,{jit:.02}),wing:voxGeo(gullParts.wing,{jit:.02})};
for(let i=0;i<6;i++){
  const g=new THREE.Group();
  g.add(new THREE.Mesh(gullGeo.body,solidMat));
  const w=new THREE.Mesh(gullGeo.wing,solidMat);w.position.y=.4;g.add(w);
  scene.add(g);
  gulls.push({g,wing:w,r:26+hash(i,0,0,9)*24,sp:.13+hash(0,i,0,9)*.14,ph:hash(i,i,0,9)*Math.PI*2,y:16+hash(i,3,0,9)*12,cx:-6,cz:-6});
}
/* perched gulls */
for(const p of[[-13,QUAY_TOP+3,QUAY_FRONT+1],[8,QUAY_TOP+3,QUAY_FRONT+1],[-49,QUAY_TOP+4,-11]]){
  const g=new THREE.Group();g.add(new THREE.Mesh(gullGeo.body,solidMat));g.position.set(p[0]+.5,p[1],p[2]+.5);
  g.rotation.y=hash(p[0],p[2],0,11)*6.28;scene.add(g);
}

/* people */
addPerson([[-40,-20],[-6,-20],[-6,-28],[-30,-28]],0xc14b3a,0x2f3a44,.32);
addPerson([[4,-19],[18,-19],[18,-27],[2,-27]],0x2f5f86,0x3a322c,.26);
addPerson([[-18,-23],[-2,-23],[-2,-17],[-16,-17]],0xd8a441,0x2b333a,.2);
addPerson([[-54,-2],[-54,-14],[-46,-14],[-46,-4]],0x3f8055,0x2f3a44,.24);
addPerson([[-30,-34],[-8,-36],[6,-34],[16,-36]],0x8a4a3a,0x2f2b28,.3);
addPerson([[BW_X0+4,BW_Z-8],[BW_X0+4,QUAY_FRONT+4]],0xf0e6d0,0x2b333a,.18);

/* chimney smoke */
const smokeTex=makeHaloTex();
for(let i=0;i<11;i++){
  const m=new THREE.Mesh(new THREE.BoxGeometry(1.6,1.6,1.6),
    new THREE.MeshBasicMaterial({color:0xcfc9bd,transparent:true,opacity:.5,fog:true}));
  m.position.set(-11,19,-43);
  smokePuffs.push({m,t:i/11,x:-11,z:-43});scene.add(m);
}

/* halos */
const haloTex=makeHaloTex();
const haloSprites=halos.map(h=>{
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:haloTex,color:h.c,blending:THREE.AdditiveBlending,
    transparent:true,depthWrite:false,opacity:.6,fog:false,toneMapped:false}));
  s.position.set(h.x,h.y,h.z);s.scale.setScalar(h.s);scene.add(s);return {s,h};
});
haloSprites.push(...[
  {x:-4.5,y:5.5,z:-17,s:9,c:0xffe8b0,p:0},
].map(h=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:haloTex,color:h.c,blending:THREE.AdditiveBlending,transparent:true,depthWrite:false,fog:false,toneMapped:false,opacity:.7}));
  s.position.set(h.x,h.y,h.z);s.scale.setScalar(h.s);ship.add(s);return{s,h};}));
[[12,0,0,0x62e39a],[13,0,0,0xff6a5a]].forEach(()=>{});

/* lantern fill lights on the quay */
const lampA=new THREE.PointLight(0xffbe6a,46,40,2);lampA.position.set(-45,9,-11);scene.add(lampA);
const lampB=new THREE.PointLight(0xffbe6a,40,36,2);lampB.position.set(-7,9,-11);scene.add(lampB);
const lampC=new THREE.PointLight(0xffd08a,34,34,2);lampC.position.set(9,9,-11);scene.add(lampC);

/* ══════════════ 10. environment presets ══════════════ */
const PRE={
  early :{dir:[-.42,.52,-.74],sun:0xfff2da,sunI:2.15,hemiS:0x9fc8dc,hemiG:0x4c4637,hemiI:.62,
    fog:0xc9dde2,fogD:.0064,top:0x2f7fa6,hor:0xf1dcb6,skySun:0xfff0cf,glow:.28,spark:.16,exp:1.0,beam:.06},
  golden:{dir:[-.78,.30,.40],sun:0xffab5c,sunI:2.5,hemiS:0x8fb6cf,hemiG:0x6b4f34,hemiI:.5,
    fog:0xe4ae83,fogD:.0072,top:0x2b6a93,hor:0xf2b06a,skySun:0xffbe78,glow:.8,spark:.3,exp:1.03,beam:.14},
  dusk  :{dir:[.86,.13,-.48],sun:0xff8552,sunI:1.25,hemiS:0x5b7699,hemiG:0x2f2c2a,hemiI:.46,
    fog:0x93707a,fogD:.0085,top:0x1d3557,hor:0xd4715e,skySun:0xff9155,glow:1.5,spark:.22,exp:1.07,beam:.3},
  blue  :{dir:[.58,.36,-.72],sun:0x9fc0e8,sunI:.52,hemiS:0x45658c,hemiG:0x1a2733,hemiI:.56,
    fog:0x33506a,fogD:.0092,top:0x0e2038,hor:0x4c6d92,skySun:0xa8c8ee,glow:2.1,spark:.5,exp:1.12,beam:.42}
};
const env={dir:new THREE.Vector3(...PRE.golden.dir),sun:new THREE.Color(PRE.golden.sun),sunI:2.5,
  hemiS:new THREE.Color(PRE.golden.hemiS),hemiG:new THREE.Color(PRE.golden.hemiG),hemiI:.5,
  fog:new THREE.Color(),fogD:.0072,top:rawsrgb(PRE.golden.top),hor:rawsrgb(PRE.golden.hor),
  skySun:rawsrgb(PRE.golden.skySun),glow:.8,spark:.3,exp:1.03,beam:.14};
const envT=JSON.parse(JSON.stringify({}));
const target={dir:new THREE.Vector3(...PRE.golden.dir),sun:new THREE.Color(PRE.golden.sun),sunI:2.5,
  hemiS:new THREE.Color(PRE.golden.hemiS),hemiG:new THREE.Color(PRE.golden.hemiG),hemiI:.5,
  fog:new THREE.Color(),fogD:.0072,top:rawsrgb(PRE.golden.top),hor:rawsrgb(PRE.golden.hor),
  skySun:rawsrgb(PRE.golden.skySun),glow:.8,spark:.3,exp:1.03,beam:.14};
function setPreset(name){
  const p=PRE[name];
  target.dir.set(...p.dir);target.sun.set(p.sun);target.sunI=p.sunI;
  target.hemiS.set(p.hemiS);target.hemiG.set(p.hemiG);target.hemiI=p.hemiI;
  target.fog.copy(uncomp(p.fog));target.fogD=p.fogD;
  target.top.copy(rawsrgb(p.top));target.hor.copy(rawsrgb(p.hor));target.skySun.copy(rawsrgb(p.skySun));
  target.glow=p.glow;target.spark=p.spark;target.exp=p.exp;target.beam=p.beam;
  scene.fog.color.copy(target.fog);
  farWater.material.color.copy(target.fog);
  document.querySelectorAll('#presets .chip').forEach(c=>c.setAttribute('aria-pressed',c.dataset.preset===name));
}
env.fog.copy(uncomp(PRE.golden.fog));farWater.material.color.copy(env.fog);scene.fog.color.copy(env.fog);
setPreset('golden');

/* ══════════════ 11. UI ══════════════ */
const VIEWS={
  stern:{p:[62,30,68],t:[-4,10,6]},
  quay :{p:[-2,13,26],t:[-16,7,-24]},
  light:{p:[74,26,60],t:[28,16,20]},
  chart:{p:[-8,96,44],t:[-6,4,-14]}
};
let fly=null;
function flyTo(v){
  fly={t0:performance.now(),d:1700,fp:camera.position.clone(),tp:new THREE.Vector3(...v.p),
    ft:controls.target.clone(),tt:new THREE.Vector3(...v.t)};
  controls.autoRotate=false;orbitBtn.setAttribute('aria-pressed','false');
  document.querySelectorAll('#views .chip').forEach(c=>c.setAttribute('aria-pressed',c.dataset.view===''));
}
document.querySelectorAll('#presets .chip').forEach(c=>c.onclick=()=>setPreset(c.dataset.preset));
document.querySelectorAll('#views .chip').forEach(c=>c.onclick=()=>{
  document.querySelectorAll('#views .chip').forEach(k=>k.setAttribute('aria-pressed',k!==c?'false':'true'));
  flyTo(VIEWS[c.dataset.view]);
});
const orbitBtn=document.getElementById('orbit');
orbitBtn.onclick=()=>{controls.autoRotate=!controls.autoRotate;orbitBtn.setAttribute('aria-pressed',controls.autoRotate);};
controls.addEventListener('start',()=>{controls.autoRotate=false;orbitBtn.setAttribute('aria-pressed','false');});
const notesBtn=document.getElementById('notes');let showNotes=true;
notesBtn.onclick=()=>{showNotes=!showNotes;notesBtn.setAttribute('aria-pressed',showNotes);
  document.getElementById('markers').style.opacity=showNotes?1:0;};
const wind=document.getElementById('wind'),windV=document.getElementById('windV');
const FORCE=['calm','force 1','force 2','force 3','force 4','force 5','force 6','force 7'];
let windV0=.34;
function updWind(){windV0=wind.value/100;windV.textContent=FORCE[Math.min(7,Math.floor(windV0*7.99))];
  uSailAmp.value=.06+windV0*.55;uFlagAmp.value=.18+windV0*1.2;}
wind.oninput=updWind;updWind();

const FEATURES=[
  {n:'Old Head Light',d:'Fl W 10s · keeper on watch since 1809',p:new THREE.Vector3(LX+1,26,LZ+1),v:VIEWS.light},
  {n:'Barque “Meridian”',d:'94 days out of the Cape · pilot flagged',p:new THREE.Vector3(-4,19,13),v:VIEWS.stern},
  {n:'Quay steps',d:'ebb making, wet stone and rope',p:new THREE.Vector3(-5.5,6.5,-11),v:VIEWS.quay},
  {n:'Chandlery & sail loft',d:'canvas, tar and six casks of spice',p:new THREE.Vector3(-12,13,-31),v:{p:[-8,20,-2],t:[-14,9,-34]}},
  {n:'Fish market',d:'the day’s catch, laid out on ice',p:new THREE.Vector3(-9,8,-18.5),v:VIEWS.quay},
  {n:'Inner pier light',d:'green, fixed — keep her to starboard',p:new THREE.Vector3(-54,13,3),v:{p:[-30,22,34],t:[-52,9,0]}}
];
const mk=document.getElementById('markers');
FEATURES.forEach((f,i)=>{
  const el=document.createElement('div');el.className='hs reveal';el.style.animationDelay=(.5+i*.06)+'s';
  el.innerHTML=`<div class="dot"></div><div class="card"><h4>${f.n}</h4><p>${f.d}</p></div>`;
  el.querySelector('.dot').onclick=()=>{
    document.querySelectorAll('#views .chip').forEach(k=>k.setAttribute('aria-pressed','false'));
    flyTo(f.v);
  };
  mk.appendChild(el);f.el=el;
});

/* instruments */
const brgEl=document.getElementById('brg'),rngEl=document.getElementById('rng'),
  fpsEl=document.getElementById('fps'),vxEl=document.getElementById('vx'),rose=document.getElementById('rose');
vxEl.textContent=(stone.size+sea.size+shipVox.size+sailVox.size+glow.size+foamStone.size).toLocaleString();

addEventListener('keydown',e=>{
  const k=e.key.toLowerCase();
  if('1234'.includes(k))setPreset(['early','golden','dusk','blue'][+k-1]);
  if(k==='c'){const ks=Object.keys(VIEWS);const cur=ks.findIndex(x=>VIEWS[x]===fly?.to);flyTo(VIEWS[ks[(ks.findIndex(x=>VIEWS[x]===(fly?.to??null))+1)%ks.length]]);}
  if(k==='o')orbitBtn.click();
});
addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

/* ══════════════ 12. loop ══════════════ */
const tv=new THREE.Vector3(),tmp=new THREE.Vector3();
let last=performance.now(),fAcc=0,fCnt=0,boatT=0,boatDir=1,boatDwell=0;
const PATH_A=new THREE.Vector3(-12,0,16),PATH_B=new THREE.Vector3(-5.5,0,-11.5);
function animate(){
  requestAnimationFrame(animate);
  const now=performance.now(),dt=Math.min(.05,(now-last)/1000);last=now;
  uTime.value+=dt;

  /* environment easing */
  const k=1-Math.exp(-dt*2.4);
  env.dir.lerp(target.dir,k);env.sun.lerp(target.sun,k);env.sunI=lerp(env.sunI,target.sunI,k);
  env.hemiS.lerp(target.hemiS,k);env.hemiG.lerp(target.hemiG,k);env.hemiI=lerp(env.hemiI,target.hemiI,k);
  env.fog.lerp(target.fog,k);env.fogD=lerp(env.fogD,target.fogD,k);
  env.top.lerp(target.top,k);env.hor.lerp(target.hor,k);env.skySun.lerp(target.skySun,k);
  env.glow=lerp(env.glow,target.glow,k);env.spark=lerp(env.spark,target.spark,k);
  env.exp=lerp(env.exp,target.exp,k);env.beam=lerp(env.beam,target.beam,k);
  sun.color.copy(env.sun);sun.intensity=env.sunI;
  sun.position.copy(env.dir).normalize().multiplyScalar(185).add(new THREE.Vector3(-4,0,-6));
  hemi.color.copy(env.hemiS);hemi.groundColor.copy(env.hemiG);hemi.intensity=env.hemiI;
  scene.fog.color.copy(env.fog);scene.fog.density=env.fogD;
  renderer.toneMappingExposure=env.exp;
  skyU.uTop.value.copy(env.top);skyU.uHor.value.copy(env.hor);
  skyU.uSun.value.copy(env.skySun);skyU.uSunDir.value.copy(env.dir).normalize();
  uSpark.value=env.spark;beamMat.uniforms.uOp.value=env.beam;
  lampA.intensity=lampB.intensity=lampC.intensity=10+env.glow*55;
  if(lampLight)lampLight.intensity=18+env.glow*90;
  if(pierLight)pierLight.intensity=8+env.glow*40;
  haloSprites.forEach(({s,h})=>{
    const fl=.82+.18*Math.sin(uTime.value*3.1+h.p)+.06*Math.sin(uTime.value*9.3+h.p*2);
    s.material.opacity=clamp(.12+env.glow*.5,0,1)*fl;
    s.scale.setScalar(h.s*(.94+.08*fl));
  });

  /* ship motion */
  const sw=.5+windV0*1.6;
  ship.position.y=Math.sin(uTime.value*.62)*.16*sw;
  ship.rotation.z=Math.sin(uTime.value*.47)*.022*sw;
  ship.rotation.x=Math.sin(uTime.value*.36+1.1)*.014*sw;
  ship.rotation.y=SHIP_ROT+Math.sin(uTime.value*.19)*.012;
  foamMat.opacity=.55+.25*Math.sin(uTime.value*1.7)+windV0*.1;
  beamGroup.rotation.y+=dt*.55;

  /* clouds */
  clouds.forEach(c=>{c.mesh.position.x+=dt*(.4+windV0*1.5)*c.v;
    if(c.mesh.position.x>130)c.mesh.position.x=-130;});

  /* gulls */
  gulls.forEach(g=>{
    g.ph+=dt*g.sp*(.7+windV0);
    const x=g.cx+Math.cos(g.ph)*g.r,z=g.cz+Math.sin(g.ph)*g.r;
    const nx=g.cx+Math.cos(g.ph+.05)*g.r,nz=g.cz+Math.sin(g.ph+.05)*g.r;
    g.g.position.set(x,g.y+Math.sin(uTime.value*.9+g.ph)*2.4,z);
    g.g.rotation.y=Math.atan2(nx-x,nz-z);
    g.g.rotation.z=Math.sin(g.ph*2)*.12;
    g.wing.rotation.z=Math.sin(uTime.value*(7+windV0*3)+g.ph)*.55;
  });

  /* people patrol */
  people.forEach(p=>{
    const n=p.path.length;
    p.t+=dt*p.speed/n;
    if(p.t>=1)p.t-=1;
    const i=Math.floor(p.t*n),f=p.t*n-i;
    const a=p.path[i%n],b=p.path[(i+1)%n];
    const x=lerp(a[0],b[0],f),z=lerp(a[1],b[1],f);
    const y=landTop(Math.round(x),Math.round(z));
    const yy=(z>=-32?QUAY_TOP:Math.max(y,(z>=-40?6:y)))+1;
    p.mesh.position.set(x,yy+Math.abs(Math.sin(uTime.value*7+i))*.09,z);
    p.mesh.rotation.y=Math.atan2(b[0]-a[0],b[1]-a[1]);
  });

  /* boat shuttle between ship and steps */
  if(boatDwell>0)boatDwell-=dt;
  else{boatT+=dt*.055*boatDir;if(boatT>1){boatT=1;boatDir=-1;boatDwell=2.2;}if(boatT<0){boatT=0;boatDir=1;boatDwell=2.2;}}
  const be=boatT*boatT*(3-2*boatT);
  tmp.lerpVectors(PATH_A,PATH_B,be);
  const dx=(PATH_B.x-PATH_A.x)*(boatDir),dz=(PATH_B.z-PATH_A.z)*(boatDir);
  boatG.position.set(tmp.x,.34+Math.sin(uTime.value*1.5)*.11*sw,tmp.z);
  boatG.rotation.y=Math.atan2(dx,dz);
  boatG.rotation.z=Math.sin(uTime.value*1.15)*.05*sw;

  /* smoke */
  smokePuffs.forEach(s=>{
    s.t+=dt*(.14+windV0*.22);
    if(s.t>1){s.t-=1;s.x=-11+(hash(Math.floor(uTime.value*7),0,0,9)-.5)*1.2;s.z=-43;}
    s.m.position.set(s.x+windV0*3.4*s.t,19.4+s.t*11,s.z+Math.sin(s.t*5)*1.2);
    s.m.material.opacity=.42*(1-s.t);
    s.m.scale.setScalar(1+s.t*3.4);
    s.m.rotation.y=s.t*2;
  });

  /* camera fly */
  if(fly){
    const t=clamp((now-fly.t0)/fly.d,0,1),e=t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
    camera.position.lerpVectors(fly.fp,fly.tp,e);
    controls.target.lerpVectors(fly.ft,fly.tt,e);
    if(t>=1){fly.to=fly.tp;fly=null;}
  }
  controls.target.x=clamp(controls.target.x,-70,50);
  controls.target.z=clamp(controls.target.z,-60,60);
  controls.target.y=clamp(controls.target.y,1,30);
  controls.update();

  /* markers + instruments */
  if(showNotes)FEATURES.forEach(f=>{
    tv.copy(f.p).project(camera);
    const behind=tv.z>1;
    const x=(tv.x*.5+.5)*innerWidth,y=(-tv.y*.5+.5)*innerHeight;
    f.el.style.transform=`translate3d(${x-6}px,${y-6}px,0)`;
    f.el.style.opacity=behind?0:1;f.el.style.pointerEvents=behind?'none':'auto';
  });
  const az=(Math.atan2(camera.position.x-controls.target.x,camera.position.z-controls.target.z)*180/Math.PI+360)%360;
  brgEl.textContent=String(Math.round((az+180)%360)).padStart(3,'0')+'°';
  rngEl.textContent=camera.position.distanceTo(controls.target).toFixed(0)+' u';
  rose.setAttribute('transform',`rotate(${-az} 50 50)`);

  renderer.render(scene,camera);
  fCnt++;fAcc+=dt;if(fAcc>.5){fpsEl.textContent=Math.round(fCnt/fAcc);fCnt=0;fAcc=0;}
}
setPreset('golden');
renderer.render(scene,camera);
animate();
setTimeout(()=>document.getElementById('boot').classList.add('gone'),260);
</script>
</body>
</html>
```

What's in it:

- **Real voxel pipeline** — every object lives in a numeric-keyed voxel store, then becomes one merged mesh with hidden-face culling and baked per-corner ambient occlusion in vertex colours (the whole harbour is a handful of draw calls).
- **The ship** — hull with flare, sheer, copper/ochre/white strakes, stern gallery with lit windows, forecastle, poop, capstan, hatches, barrels, crew, bowsprit, three masts, set topsails + a furled course, spanker, two jibs, shrouds and ratlines, anchor dropping, ensign and signal flag, collar of foam. She rocks at anchor, the sails breathe, the flags snap.
- **The harbour** — cobbled apron with bollards and steps worn down to the water, warehouses, sail loft, chandlery with awning and chimney smoke, customs house with a clock tower, market stalls with fish, drying nets, a rubble breakwater walked out to the striped **Old Head Light** (rotating beam, warm fill light), an inner pier light showing green, pines on the hill, distant headlands in haze.
- **Living details** — shader-animated water with sun glitter, drift-wood clouds, gulls (flying and perched), dockworkers on patrol, the pilot's boat shuttling from the ship to the steps, flickering lamp halos, four lighting hours that cross-fade, and a wind slider that changes sway, sail bellies, flutter, cloud speed and glitter.
- **Chart-plate UI** — compass rose that swings as you orbit, live bearing/range/voxel/FPS instruments, and six chart notes you can click to fly the camera to.