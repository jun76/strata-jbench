# A Sailing Ship Calling at a Harbour — voxel diorama

Save as `harbour.html` and open in Chrome. Everything (three.js via CDN import map, all geometry, all UI) is in the one file. The barque *Meridian* arrives under canvas, sails up the channel past the light, and ties up to the Long Wharf — drag to orbit, scroll to zoom.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Port of Veskra — a sailing ship calling at a harbour</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  --ink:#eef5f6; --dim:#8ea6b2; --dimmer:#5f7887;
  --amber:#ffb45c; --rust:#d2673f; --line:rgba(160,200,215,.18);
  --panel:linear-gradient(180deg,rgba(9,23,32,.90),rgba(6,15,22,.82));
}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:#050d14;overflow:hidden;
  font-family:'IBM Plex Mono',ui-monospace,SFMono-Regular,monospace;color:var(--ink)}
canvas#c{position:fixed;inset:0;display:block;opacity:0;transition:opacity 1.1s ease .1s}
canvas#c.live{opacity:1}
.grain{position:fixed;inset:0;pointer-events:none;z-index:2;opacity:.055;mix-blend-mode:overlay;
  background-image:repeating-linear-gradient(0deg,rgba(255,255,255,.7) 0 1px,transparent 1px 3px),
                   repeating-linear-gradient(90deg,rgba(255,255,255,.5) 0 1px,transparent 1px 4px)}
.vig{position:fixed;inset:0;pointer-events:none;z-index:2;
  background:radial-gradient(120% 90% at 50% 45%,transparent 40%,rgba(3,9,14,.55) 100%)}
.frame{position:fixed;inset:12px;border:1px solid rgba(150,195,210,.13);pointer-events:none;z-index:3}
.frame i{position:absolute;width:20px;height:20px;border:1px solid rgba(255,180,92,.55)}
.frame i:nth-child(1){left:-1px;top:-1px;border-right:0;border-bottom:0}
.frame i:nth-child(2){right:-1px;top:-1px;border-left:0;border-bottom:0}
.frame i:nth-child(3){left:-1px;bottom:-1px;border-right:0;border-top:0}
.frame i:nth-child(4){right:-1px;bottom:-1px;border-left:0;border-top:0}

/* ---------- signal board, top left ---------- */
.board{position:fixed;left:30px;top:30px;z-index:6;padding:13px 15px 12px;background:var(--panel);
  border:1px solid var(--line);box-shadow:0 18px 44px rgba(0,0,0,.5);max-width:290px}
.board:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--amber);opacity:.85}
.board h2{font-family:'Bebas Neue',sans-serif;font-size:26px;letter-spacing:.14em;margin:0;line-height:1;color:#fff}
.board .sub{font-size:9px;letter-spacing:.3em;color:var(--dim);margin-top:5px;text-transform:uppercase}
.flags{display:flex;gap:5px;margin:11px 0 10px;align-items:flex-end;height:26px}
.flag{width:16px;height:22px;border-radius:1px;box-shadow:0 2px 6px rgba(0,0,0,.4);
  transform-origin:bottom center;animation:hoist .7s cubic-bezier(.2,1.4,.4,1) backwards}
@keyframes hoist{from{transform:translateY(16px) scaleY(.2);opacity:0}}
.readout{display:grid;grid-template-columns:1fr 1fr;gap:7px 14px;font-size:10px;letter-spacing:.07em}
.readout div span{display:block;font-size:8.5px;color:var(--dimmer);letter-spacing:.22em}
.readout div b{font-weight:500;color:var(--ink)}
.readout div b.hot{color:var(--amber)}

/* ---------- title, bottom left ---------- */
.title{position:fixed;left:30px;bottom:26px;z-index:6;max-width:min(52vw,620px)}
.title .kick{font-size:9.5px;letter-spacing:.4em;color:var(--amber);text-transform:uppercase}
.title h1{font-family:'Bebas Neue',sans-serif;margin:8px 0 0;line-height:.84;
  font-size:clamp(40px,6.6vw,92px);letter-spacing:.012em;color:#fff;text-shadow:0 6px 30px rgba(0,0,0,.6)}
.title h1 em{font-style:normal;color:var(--amber);display:block;font-size:.63em;letter-spacing:.03em;margin-top:4px}
.title p{margin:12px 0 0;font-size:11px;line-height:1.65;color:var(--dim);max-width:46ch}
.title p b{color:#cfe0e6;font-weight:500}
.reveal{clip-path:inset(0 0 100% 0);animation:rise 1.05s cubic-bezier(.16,.8,.24,1) forwards}
.reveal:nth-child(2){animation-delay:.12s}.reveal:nth-child(3){animation-delay:.24s}
.reveal:nth-child(4){animation-delay:.38s}
@keyframes rise{to{clip-path:inset(0 0 -10% 0)}}

/* ---------- control rail, right ---------- */
.rail{position:fixed;right:26px;top:30px;bottom:26px;width:262px;z-index:6;background:var(--panel);
  border:1px solid var(--line);box-shadow:0 20px 50px rgba(0,0,0,.5);display:flex;flex-direction:column;
  overflow:hidden}
.rail header{display:flex;justify-content:space-between;align-items:baseline;padding:13px 15px 11px;
  border-bottom:1px solid var(--line)}
.rail header b{font-family:'Bebas Neue',sans-serif;font-size:19px;letter-spacing:.13em;font-weight:400}
.rail header time{font-size:12px;color:var(--amber);letter-spacing:.08em}
.sec{padding:12px 15px;border-bottom:1px solid rgba(150,195,210,.1)}
.sec>h3{margin:0 0 9px;font-size:8.5px;letter-spacing:.28em;color:var(--dimmer);font-weight:500;text-transform:uppercase;
  display:flex;justify-content:space-between}
.sec>h3 u{text-decoration:none;color:var(--dim);letter-spacing:.1em}
.track{height:5px;background:rgba(160,200,215,.13);position:relative;overflow:hidden}
.track i{position:absolute;inset:0 auto 0 0;background:linear-gradient(90deg,var(--rust),var(--amber));width:0%}
.etarow{display:flex;justify-content:space-between;align-items:center;margin-top:8px;font-size:10px;color:var(--dim)}
.etarow b{color:var(--ink);font-weight:500}
input[type=range]{-webkit-appearance:none;width:100%;height:16px;background:transparent;cursor:ew-resize}
input[type=range]::-webkit-slider-runnable-track{height:3px;background:rgba(160,200,215,.2)}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:13px;height:13px;margin-top:-5px;
  background:var(--amber);border:2px solid #16232c;box-shadow:0 0 10px rgba(255,180,92,.6);border-radius:1px;
  transform:rotate(45deg)}
input[type=range]:hover::-webkit-slider-thumb{background:#ffd79a}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:5px}
.btn{font:inherit;font-size:9.5px;letter-spacing:.15em;text-transform:uppercase;padding:7px 6px;color:#cfe0e6;
  background:rgba(160,200,215,.05);border:1px solid rgba(160,200,215,.16);cursor:pointer;position:relative;
  transition:transform .2s,color .2s,border-color .2s,background .2s}
.btn:hover{color:#fff;border-color:var(--amber);transform:translateY(-1px)}
.btn:after{content:"";position:absolute;left:0;right:0;bottom:0;height:2px;background:var(--amber);
  transform:scaleX(0);transform-origin:left;transition:transform .3s}
.btn:hover:after{transform:scaleX(1)}
.btn.on{background:rgba(255,180,92,.14);border-color:rgba(255,180,92,.5);color:#ffdcae}
.btn.wide{grid-column:1/-1}
.log{flex:1;padding:11px 15px;overflow:hidden;display:flex;flex-direction:column;gap:8px;justify-content:flex-end}
.log div{font-size:9.5px;line-height:1.5;color:#a8c0ca;padding-left:9px;border-left:1px solid rgba(255,180,92,.45);
  animation:slide .55s cubic-bezier(.16,.8,.24,1) both}
.log div b{color:var(--amber);font-weight:500;display:block;font-size:8.5px;letter-spacing:.18em}
@keyframes slide{from{opacity:0;transform:translateX(10px)}}
.hint{position:fixed;left:50%;bottom:26px;transform:translateX(-50%);z-index:6;font-size:9px;letter-spacing:.28em;
  color:var(--dimmer);text-transform:uppercase;transition:opacity .7s;pointer-events:none}
.hint.gone{opacity:0}

/* ---------- hotspots ---------- */
.hs{position:absolute;left:0;top:0;z-index:5;pointer-events:auto;cursor:pointer;will-change:transform;
  transition:opacity .3s}
.hs .d{width:9px;height:9px;margin:-4.5px;border:1px solid #ffd8a1;background:rgba(255,200,120,.2);
  transform:rotate(45deg);box-shadow:0 0 12px rgba(255,190,110,.55);transition:transform .25s,background .25s}
.hs .ring{position:absolute;left:-11px;top:-11px;width:22px;height:22px;border:1px solid rgba(255,200,130,.35);
  transform:rotate(45deg) scale(.6);opacity:0;transition:.35s}
.hs:hover .d{transform:rotate(45deg) scale(1.45);background:var(--amber)}
.hs:hover .ring{opacity:1;transform:rotate(45deg) scale(1)}
.hs span{position:absolute;left:16px;top:-11px;white-space:nowrap;font-size:9.5px;letter-spacing:.16em;
  padding:3px 8px;background:rgba(6,16,22,.92);border:1px solid var(--line);color:#dfeef2;
  opacity:0;transform:translateX(-6px);transition:.3s;pointer-events:none}
.hs:hover span{opacity:1;transform:none}
.hs.off{opacity:0;pointer-events:none}
#veil{position:fixed;inset:0;z-index:20;background:#050d14;display:grid;place-items:center;
  transition:opacity .8s;font-size:9.5px;letter-spacing:.34em;color:var(--dim);text-transform:uppercase}
#veil.gone{opacity:0;pointer-events:none}
#veil div{width:150px;text-align:center}
#veil .t2{margin-top:12px;height:2px;background:rgba(160,200,215,.16);overflow:hidden}
#veil .t2 i{position:absolute;height:2px;background:var(--amber);width:40%;animation:sweep 1.1s linear infinite}
@keyframes sweep{from{left:-40%}to{left:100%}}
@media (max-width:900px){
  .rail{width:210px}.board{max-width:230px}.title{max-width:60vw}
}
@media (max-width:640px){.rail{display:none}.log{display:none}.frame{display:none}}
</style>
<script type="importmap">
{"imports":{
  "three":"https://cdn.jsdelivr.net/npm/three@0.161.0/build/three.module.js",
  "three/addons/":"https://cdn.jsdelivr.net/npm/three@0.161.0/examples/jsm/"
}}
</script>
</head>
<body>
<canvas id="c"></canvas>
<div class="grain"></div><div class="vig"></div>
<div class="frame"><i></i><i></i><i></i><i></i></div>

<section class="board">
  <h2>PORT OF VESKRA</h2>
  <div class="sub">Harbour authority · signal board</div>
  <div class="flags" id="flags"></div>
  <div class="readout">
    <div><span>WIND</span><b id="rWind">WSW 11 kn</b></div>
    <div><span>TIDE</span><b class="hot" id="rTide">FLOOD 1.4</b></div>
    <div><span>VISIBILITY</span><b id="rVis">9.2 km</b></div>
    <div><span>BERTH</span><b id="rBerth">LONG WHARF</b></div>
  </div>
</section>

<section class="title">
  <div class="kick reveal">Voxel diorama — study nº 3 · mouse orbit</div>
  <h1 class="reveal">A SAILING SHIP<em>calling at a harbour</em></h1>
  <p class="reveal">Barque <b>Meridian</b>, 214 tons, making the narrow channel with the evening flood,
  the light at Veskra turning off her weather quarter.</p>
</section>

<aside class="rail">
  <header><b>HARBOUR BOARD</b><time id="clock">18:12</time></header>
  <div class="sec">
    <h3>Approach <u id="apLbl">under canvass</u></h3>
    <div class="track"><i id="apFill"></i></div>
    <div class="etarow"><span>ETA BERTH <b id="eta">00:46</b></span>
      <button class="btn" id="replay">Replay</button></div>
  </div>
  <div class="sec">
    <h3>Time of day <u id="todLbl">golden hour</u></h3>
    <input id="tod" type="range" min="0" max="1000" value="580">
  </div>
  <div class="sec">
    <h3>Sail trim <u id="sailLbl">full canvas</u></h3>
    <input id="sail" type="range" min="0" max="100" value="100">
  </div>
  <div class="sec">
    <h3>Viewpoint</h3>
    <div class="grid" id="views">
      <button class="btn on" data-v="0">Arrival</button>
      <button class="btn" data-v="1">The bar</button>
      <button class="btn" data-v="2">The light</button>
      <button class="btn" data-v="3">Long wharf</button>
      <button class="btn" data-v="4">Aloft</button>
      <button class="btn" data-v="5">Chart table</button>
    </div>
  </div>
  <div class="sec">
    <div class="grid">
      <button class="btn on" id="beamBtn">Beam</button>
      <button class="btn" id="orbitBtn">Auto orbit</button>
    </div>
  </div>
  <div class="log" id="log"></div>
</aside>

<div class="hint" id="hint">drag to orbit · scroll to zoom · click a chart mark</div>
<div id="veil"><div>Sounding the basin<div class="t2"><i></i></div></div></div>

<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

/* ═══════════════ 0 · helpers ═══════════════ */
const clamp=(v,a,b)=>v<a?a:(v>b?b:v);
const smooth=(a,b,x)=>{const t=clamp((x-a)/((b-a)||1e-6),0,1);return t*t*(3-2*t);};
const gauss=(d,s)=>Math.exp(-(d*d)/(2*s*s));
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);
  t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const rnd=mulberry32(2897509004);
const jit=(a,b)=>a+(b-a)*rnd();
const pick=a=>a[Math.floor(rnd()*a.length)];

/* ═══════════════ 1 · renderer / scene ═══════════════ */
const canvas=document.getElementById('c');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.02;

const scene=new THREE.Scene();
scene.fog=new THREE.Fog(0x8fa2b4,90,380);
const camera=new THREE.PerspectiveCamera(40,innerWidth/innerHeight,0.8,1600);
camera.position.set(-100,50,78);
const controls=new OrbitControls(camera,canvas);
controls.target.set(12,9,0);
controls.enableDamping=true;controls.dampingFactor=.055;
controls.minDistance=22;controls.maxDistance=320;
controls.minPolarAngle=.12;controls.maxPolarAngle=Math.PI*.492;

/* ═══════════════ 2 · voxel collector ═══════════════ */
class Col{
  constructor(){this.m=[];}
  push(cx,cy,cz,sx,sy,sz,c,jitv=.05){
    if(sx<=0||sy<=0||sz<=0)return;
    const col=new THREE.Color(c);
    if(jitv>0)col.offsetHSL((rnd()-.5)*.012,(rnd()-.5)*.06,(rnd()-.5)*jitv);
    this.m.push(cx,cy,cz,sx,sy,sz,col.r,col.g,col.b);
  }
  box(x0,y0,z0,x1,y1,z1,c,j){this.push((x0+x1+1)/2,(y0+y1+1)/2,(z0+z1+1)/2,x1-x0+1,y1-y0+1,z1-z0+1,c,j);}
  vox(x,y,z,c,j){this.push(x+.5,y+.5,z+.5,1,1,1,c,j);}
  col(cx,y0,y1,cz,sx,sz,c,j){this.push(cx,(y0+y1)/2,cz,sx,y1-y0,sz,c,j);}
  mesh(mat,{cast=true,receive=true}={}){
    const n=Math.floor(this.m.length/9);
    const im=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),mat,n);
    const M=new THREE.Matrix4(),C=new THREE.Color();
    for(let i=0;i<n;i++){const o=i*9;
      M.makeScale(this.m[o+3],this.m[o+4],this.m[o+5]);M.setPosition(this.m[o],this.m[o+1],this.m[o+2]);
      im.setMatrixAt(i,M);C.setRGB(this.m[o+6],this.m[o+7],this.m[o+8]);im.setColorAt(i,C);}
    im.instanceMatrix.needsUpdate=true;if(im.instanceColor)im.instanceColor.needsUpdate=true;
    im.castShadow=cast;im.receiveShadow=receive;im.frustumCulled=false;
    im.computeBoundingSphere();
    return im;
  }
}
const matSolid=new THREE.MeshLambertMaterial({color:0xffffff});
const matGlow=new THREE.MeshBasicMaterial({color:0xffffff});
const T=new Col(),G=new Col();

/* ═══════════════ 3 · terrain function ═══════════════ */
const BASIN={x0:18,x1:46,z0:-16,z1:14};
const shoreX=z=>14+3.0*Math.sin(z*.062)+1.6*Math.sin(z*.19+1.7);
const inBasin=(x,z)=>x>=BASIN.x0-1.5&&x<=BASIN.x1+1.5&&z>=BASIN.z0-1.5&&z<=BASIN.z1+1.5;
const inChannel=(x,z)=>x<=16.5&&Math.abs(z)<=8.5;
function terrainRaw(x,z){
  if(inBasin(x,z))return -6;
  if(inChannel(x,z))return -4.5;
  const s=shoreX(z);
  if(x>=s){
    let h=3+6*smooth(0,1,(x-s)/8);
    h=Math.max(h,8*smooth(16.5,26,x));
    h+=20*gauss(x-46,16)*gauss(z+44,15);
    h+=12*gauss(x-14,20)*gauss(z+54,14);
    h+=8*gauss(x-58,13)*gauss(z-8,17);
    h+=6*gauss(x+6,15)*gauss(z+50,12);
    return Math.round(h);
  }
  return Math.max(-7,-7+19*gauss(x+56,9)*gauss(z+40,8));
}
function terrain(x,z){
  let h=terrainRaw(x,z);
  if(h<0)return h;
  if(x>4&&Math.abs(z)<31){
    for(const[dx,dz]of[[2,0],[-2,0],[0,2],[0,-2]])
      if(terrainRaw(x+dx,z+dz)<0){h=Math.max(h,9);break;}
  }
  return h;
}
const groundAt=(x,z)=>terrain(Math.round(x),Math.round(z));

/* ═══════════════ 4 · land ═══════════════ */
for(let x=-56;x<=62;x+=2)for(let z=-62;z<=62;z+=2){
  const h=terrain(x,z); if(h<-.5)continue;
  const nb=[terrain(x+2,z),terrain(x-2,z),terrain(x,z+2),terrain(x,z-2)];
  const nearW=Math.min(...nb)<0, steep=Math.max(...nb)-h>3;
  let cap;
  if(h>=13||steep)cap=pick(['#6d6559','#77705f','#5f584e']);
  else if(x>=17&&x<=56&&z>=-30&&z<=28&&h<=11)cap=pick(['#9c968a','#8f897d','#a5a096']);
  else if(h<=5&&nearW)cap=pick(['#c7b48d','#d0bd95','#bda987']);
  else cap=rnd()<.72?'#4d6b42':'#405d38';
  T.col(x,h-1,h,z,2,2,cap,.07);
  T.col(x,-14,h-1,z,2,2,nearW?'#565049':'#5a5348',.05);
}
/* harbour steps / slipway */
for(let i=0;i<5;i++)T.box(25-i,9-i*1.6,15,27+i,9-i*1.6+1,16,'#8d8779',.05);

/* ═══════════════ 5 · breakwaters ═══════════════ */
const STONE=['#7f786b','#6b6459','#8b8478','#5d5a52','#736d61'];
function rubble(pts){
  const cur=new THREE.CatmullRomCurve3(pts.map(p=>new THREE.Vector3(p[0],0,p[1])));
  const N=44;
  for(let i=0;i<=N;i++){
    const t=i/N,P=cur.getPoint(t),Tn=cur.getTangent(t);
    const px=-Tn.z,pz=Tn.x,L=Math.hypot(px,pz)||1,w=3.4-1.5*t;
    for(let k=0;k<8;k++){
      const off=(rnd()*2-1)*w;
      const bx=Math.round(P.x+px/L*off),bz=Math.round(P.z+pz/L*off);
      const top=Math.round(jit(9.5,12.2)-1.6*t);
      T.col(bx,-2,top,bz,2,2,pick(STONE),.09);
      if(top<8)T.col(bx,-2,4,bz,2.2,2.2,'#3f5a4c',.08);
    }
  }
}
rubble([[20,21],[10,20],[0,19],[-9,17],[-17,14]]);
rubble([[18,-19],[8,-18],[-2,-17],[-11,-15],[-17,-13]]);
/* pier heads */
T.box(-20,11,-2,-13,12,20,'#8d8779',.05);
T.box(-20,11,-16,-13,12,-11,'#8d8779',.05);

/* ═══════════════ 6 · lighthouse & beacon ═══════════════ */
function lighthouse(cx,cz,baseY){
  const H=21;
  for(let y=0;y<H;y++){
    const r=2.95-1.15*(y/H),n=Math.max(9,Math.round(2*Math.PI*r/1.3));
    const c=(Math.floor(y/4)%2)?'#c2483a':'#eae3d5';
    for(let i=0;i<n;i++){
      const a=i/n*Math.PI*2+(y%2)*.22;
      T.push(cx+Math.cos(a)*r,baseY+y+.5,cz+Math.sin(a)*r,1.45,1,1.45,c,.04);
    }
  }
  T.box(cx-3,baseY+H,cz-3,cx+3,baseY+H,'#39424b',.03);      // gallery
  for(let i=0;i<4;i++){const a=i/4*Math.PI*2+.7;
    T.vox(Math.round(cx+Math.cos(a)*2.1),baseY+H+1,Math.round(cz+Math.sin(a)*2.1),'#2e363e',.02);
    T.vox(Math.round(cx+Math.cos(a)*2.1),baseY+H+2,Math.round(cz+Math.sin(a)*2.1),'#2e363e',.02);}
  G.push(cx,baseY+H+2,cz,3.4,2.6,3.4,'#ffd489',0);           // lamp
  G.push(cx,baseY+H+2,cz,1.6,1.4,1.6,'#fff6df',0);
  for(let i=0;i<4;i++)T.box(cx-3+i,cx+3-i>=cx-3?baseY+H+3:0,cz-3+i,0,0,0,'#3a434c',0); // (spacer)
  T.box(cx-3,baseY+H+3,cz-3,cx+3,baseY+H+3,'#4b555f',.03);
  T.box(cx-2,baseY+H+4,cz-2,cx+2,baseY+H+4,'#8c4a3c',.04);
  T.box(cx-1,baseY+H+5,cz-1,cx+1,baseY+H+5,'#8c4a3c',.04);
  T.vox(cx,baseY+H+6,cz,'#c9d2d8',.02);
  return new THREE.Vector3(cx,baseY+H+2,cz);
}
const lampPos=lighthouse(-16,15,12);
/* north beacon */
T.box(-18,12,-16,-14,17,-13,'#7f786b',.06);
T.box(-18,17,-16,-14,18,-13,'#39424b',.03);
G.push(-16,18.6,-14.5,1.6,1.4,1.6,'#63e6a8',0);
/* entrance post lights */
G.push(18,11.2,10,1.2,1.6,1.2,'#ff6b52',0);
G.push(18,11.2,-10.5,1.2,1.6,1.2,'#5fe3a2',0);

/* ═══════════════ 7 · town ═══════════════ */
const smokeSrc=[];
function building(cx,cz,w,d,h,o={}){
  const base=groundAt(cx,cz);
  if(base<6)return;
  const wall=o.wall||pick(['#d9ceb6','#c8bda2','#b9ac9b','#a89378']);
  T.box(Math.round(cx-w/2),base,Math.round(cz-d/2),Math.round(cx+w/2),base+h,Math.round(cz+d/2),wall,.05);
  const roof=o.roof||pick(['#474e58','#5a483f','#3d5461','#7d4636']);
  T.box(Math.round(cx-w/2-1),base+h+1,Math.round(cz-d/2-1),Math.round(cx+w/2+1),base+h+1,Math.round(cz+d/2+1),roof,.05);
  const rh=Math.max(2,Math.round(w*.38));
  for(let i=1;i<rh;i++){
    const y=base+h+1+i;
    if(Math.round(cz+d/2-i)<Math.round(cz-d/2+i))break;
    T.box(Math.round(cx-w/2),y,Math.round(cz-d/2+i),Math.round(cx+w/2),y,Math.round(cz+d/2-i),roof,.06);
  }
  const wy=[base+3,base+h-1];
  for(const face of[[-1,0],[1,0],[0,-1],[0,1]]){
    const span=face[0]?d:w;
    for(let s=-Math.floor(span/2)+1;s<span/2;s+=3){
      if(rnd()<.28)continue;
      const gx=face[0]?cx+s:cx+face[1]*(w/2+.07);
      const gz=face[0]?cz+face[1]*(d/2+.07):cz+s;
      for(const y of wy)if(rnd()<.75)G.push(gx,y,gz,face[0]?1:.16,1.25,face[0]?.16:1,'#ffc madeup'.replace(' madeup','07a'),0);
    }
  }
  if(o.door)T.box(Math.round(cx-1),base,Math.round(cz+d/2),Math.round(cx+1),base+3,Math.round(cz+d/2+.1),'#4a3626',.04);
  if(o.chim){const chx=Math.round(cx+w/2-1),chz=Math.round(cz);
    T.box(chx,base+h,chz,chx+1,base+h+4,chz+1,'#6f6558',.05);
    smokeSrc.push(new THREE.Vector3(chx+.5,base+h+4.6,chz+.5));}
  return base;
}
/* warehouses on the north quay */
building(25,-20,13,7,8,{wall:'#b4574a',roof:'#3d4a55',door:true,chim:true});
building(39,-20,11,7,7,{wall:'#c9bda2',roof:'#4b5259',door:true});
building(50,-19,9,6,6,{wall:'#8f7a63',roof:'#5a483f',door:true});
/* old custom house */
building(21,-27,11,8,7,{wall:'#ddd3bc',roof:'#8d4a3c',chim:true});
T.box(18,groundAt(21,-27),-30,20,groundAt(21,-27)+13,-28,'#ddd3bc',.05);
T.box(17,groundAt(21,-27)+13,-31,21,groundAt(21,-27)+14,-27,'#4b5259',.04);
G.push(19,groundAt(21,-27)+11,-29,1.4,1.6,1.4,'#ffcf8a',0);
/* town climbing the hill */
const placed=[];
let tries=0;
while(placed.length<24&&tries++<400){
  const cx=jit(22,58),cz=jit(-18,-50),h=groundAt(cx,cz);
  if(h<7||h>22)continue;
  if(placed.some(p=>Math.hypot(p[0]-cx,p[1]-cz)<6.4))continue;
  placed.push([cx,cz]);
  const w=Math.round(jit(4,7)),d=Math.round(jit(4,7)),hh=Math.round(jit(3,6));
  building(cx,cz,w,d,hh,{roof:pick(['#4a5560','#6d4a3d','#3f5a52','#5c5348']),
    wall:pick(['#dfd5be','#c9bda2','#b0a28c','#9c8f7d']),chim:rnd()<.5});
}
/* church on the ridge */
(function(){
  const cx=44,cz=-38,b=groundAt(cx,cz);
  T.box(cx-5,b,cz-8,cx+5,b+9,cz+8,'#dcd2bb',.05);
  for(let i=0;i<6;i++)T.box(cx-6+i,b+10+i,cz-8,cx+6-i,b+10+i,cz+8,'#4a5560',.06);
  T.box(cx-3,b,cz+5,cx+3,b+19,cz+11,'#cfc5ae',.04);
  for(let i=0;i<5;i++)T.box(cx-3+i,b+19+i,cz+5+i,cx+3-i,b+19+i,cz+11-i,'#5c4a41',.05);
  T.vox(cx,b+25,cz+8,'#c9a24f',.02);
  G.push(cx,b+16,cz+11.1,3,3,.16,'#ffe0a2',0);
})();
/* two cottages on the near wharf */
building(48,21,5,5,4,{wall:'#c9bda2',roof:'#4a5560',chim:true});
building(54,28,6,5,4,{wall:'#b0a28c',roof:'#6d4a3d'});

/* quay kit ------------------------------------------------ */
function lamp(x,z){
  const b=groundAt(x,z);
  T.box(x,b,z,x,b+5,z,'#31383f',.03);
  T.box(x-1,b+5,z,x+1,b+5.6,z,'#31383f',.03);
  G.push(x,b+6.4,z,1.5,1.6,1.5,'#ffc272',0);
  return new THREE.Vector3(x,b+6.4,z);
}
const lamps=[];
for(const x of[21,27,33,39,45])lamps.push(lamp(x,19));
for(const x of[24,32,41])lamps.push(lamp(x,-25));
for(const x of[22,26,30,34,38,42,46]){const b=groundAt(x,16);
  T.box(x,b+9,17,x,b+11,17,'#2f363d',.03);T.vox(x,b+11.4,17,'#464f57',.03);}
/* crates, barrels, sacks */
function crate(x,z,s,c){const b=groundAt(x,z);T.box(x,b,z,x+s-1,b+s-1,z+s-1,c,.08);}
for(let i=0;i<38;i++){
  const x=Math.round(jit(19,48)),z=Math.round(jit(17,26));
  if(terrain(x,z)<8)continue;
  const s=Math.round(jit(1,3));
  crate(x,z,s,pick(['#a37c4e','#8b6a44','#6f5c46','#7a6c52','#96754c']));
}
for(let i=0;i<14;i++){
  const x=jit(20,48),z=jit(17,25);if(terrain(Math.round(x),Math.round(z))<8)continue;
  const b=groundAt(x,z);
  T.push(x,b+.8,z,1.3,1.6,1.3,'#8a5f39',.07);
  T.push(x,b+.45,z,1.42,.16,1.42,'#4a3423',.04);
  T.push(x,b+1.15,z,1.42,.16,1.42,'#4a3423',.04);
}
/* market stalls, south wharf */
function stall(x,z,rot){
  const b=groundAt(x,z);
  T.box(x,b,z,x+5,b+2,z+3,'#7a6045',.05);
  for(let i=0;i<=5;i++)T.box(x+i,b+3,z-1,x+i,b+3,z+4,i%2?'#d7d0c0':'#b8460f',.03);
  T.vox(x,b+2,z,'#c9522f',.05);T.vox(x+5,b+2,z+3,'#e0c17a',.05);
}
stall(24,21);stall(31,22);
/* quayside figures */
function person(x,y,z,c1,c2,face){
  const f=Math.round(face);
  const sx=f===0?.45:(f===2?.42:.3), sz=f===0?.3:(f===2?.45:.3);
  T.push(x,y+.32,z,.55,.64,.42,c2,.04);
  T.push(x,y+.92,z,.62,.6,.46,c1,.05);
  T.push(x,y+1.38,z,.36,.34,.34,'#c08a5c',.03);
}
person(23,9,18,'#3d5a70','#3a4450',0);
person(28,9,17.6,'#8d4a3c','#33404a',0);
person(34,9,19,'#5d6b4b','#2f3a42',2);
person(36,9,18.4,'#a9762f','#39434b',0);
person(26,groundAt(24,-24),-24,'#4a5f78','#2b343c',2);
person(43,9,17.6,'#7a4a55','#333c44',0);
/* timber crane over the wharf */
(function(){
  const b=groundAt(44,17);
  T.box(43,b,16,45,b+9,18,'#6b4f34',.05);
  T.box(42,b+9,16,46,b+10,18,'#5b4229',.04);
  for(let i=0;i<8;i++)T.push(44,b+10-i*.35,17-i,1.4,1.4,1.4,'#6b4f34',.04);
  T.box(42,b+8,16,46,b+8.6,18,'#4a3524',.04);
})();
/* moored fishing boats */
function smack(x,z,baseLen,rot){
  for(let i=0;i<baseLen;i++){
    const t=i/(baseLen-1)-.5, w=Math.max(1,Math.round(2.4*(1-Math.abs(t)*1.5)));
    for(let s=-w;s<=w;s++){
      const shell=Math.abs(s)>=w;
      T.push(x+i,2.6,z+s*1.1,1,3,1.1,shell?'#3f5560':'#8b7250',.06);
    }
  }
  T.vox(Math.round(x+baseLen/2),6,z,'#5b4229',.04);
  T.push(x+baseLen/2,8.4,z,.5,5,.5,'#6b4f34',.04);
}
smack(29,-13,7);smack(37,-13,6);

/* pines */
for(let i=0;i<34;i++){
  const x=Math.round(jit(20,60)),z=Math.round(jit(-24,-56));
  const h=terrain(x,z); if(h<8||h>20)continue;
  if(placed.some(p=>Math.hypot(p[0]-x,p[1]-z)<5))continue;
  const hh=Math.round(jit(3,6));
  T.vox(x,h,z,'#4a3a2c',.05);T.vox(x,h+1,z,'#4a3a2c',.05);
  for(let k=0;k<3;k++){
    const s=Math.max(1,3-k);
    T.box(x-s,h+2+k*2,z-s,x+s,h+2+k*2+s,z+s,pick(['#2f4c39','#365a41','#2a4433']),.07);
  }
}

/* ═══════════════ 8 · sky dome ═══════════════ */
const skyU={
  uTop:{value:new THREE.Color('#3f7cae')},uBot:{value:new THREE.Color('#c8dfe9')},
  uSun:{value:new THREE.Color('#fff2d4')},uSunDir:{value:new THREE.Vector3(1,.5,.3)},
  uNight:{value:0},uTime:{value:0}
};
const sky=new THREE.Mesh(new THREE.SphereGeometry(600,36,20),new THREE.ShaderMaterial({
  uniforms:skyU,side:THREE.BackSide,depthWrite:false,
  vertexShader:`varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}`,
  fragmentShader:`
   uniform vec3 uTop,uBot,uSun,uSunDir;uniform float uNight,uTime;varying vec3 vD;
   float h3(vec3 p){p=fract(p*0.3183099+0.1);p*=17.0;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
   void main(){
     vec3 d=normalize(vD);float e=clamp(d.y,0.0,1.0);
     vec3 c=mix(uBot,uTop,pow(e,0.6));
     float sd=max(dot(d,normalize(uSunDir)),0.0);
     c+=uSun*pow(sd,7.0)*0.30;
     c+=uSun*smoothstep(0.9985,0.9996,sd)*2.0;
     c=mix(c,uBot*1.06,pow(1.0-e,7.0)*0.7);
     float md=max(dot(d,-normalize(uSunDir)),0.0);
     c+=vec3(0.86,0.9,1.0)*smoothstep(0.9990,0.9997,md)*uNight*1.5;
     float s=h3(floor(d*230.0));
     c+=vec3(smoothstep(0.9986,1.0,s)*(0.55+0.45*sin(uTime*2.2+s*50.0)))*uNight*smoothstep(0.02,0.4,e)*1.7;
     gl_FragColor=vec4(c,1.0);
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
   }`
}));
sky.frustumCulled=false;scene.add(sky);

/* ═══════════════ 9 · sea ═══════════════ */
const seaMat=new THREE.MeshPhongMaterial({color:0xffffff,shininess:46,specular:0x8fc9d6,flatShading:true});
const fine=[],coarse=[];
for(let x=-110;x<=52;x+=2)for(let z=-66;z<=66;z+=2){
  if(terrain(x,z)>=-.5)continue;
  const edge=smooth(-110,-92,x)*smooth(52,34,x)*(1-smooth(54,66,Math.abs(z)));
  let a=.68;
  if(x>=17&&x<=47&&z>=-17&&z<=15)a=.10;
  else if(x<17&&Math.abs(z)<=9)a=.12+.5*smooth(18,-14,x);
  else if(x>8&&Math.abs(z)<32)a*=.72;
  const foam=(Math.abs(z)<11&&x>-24&&x<18)||(x<14&&Math.abs(z)>10&&Math.abs(z)<20&&rnd()<.45);
  fine.push({x,z,a:a*edge,base:-.9*(1-edge),foam});
}
for(let x=-340;x<=340;x+=8)for(let z=-340;z<=340;z+=8){
  const r=Math.hypot(x,z);if(r<52||r>345)continue;
  if(terrain(x,z)>=-.5)continue;
  coarse.push({x,z,y:-.95+(rnd()-.5)*.5});
}
const sea=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),seaMat,fine.length);
const waterLvL=[],waterLvF=[];
for(let i=0;i<9;i++){
  waterLvL.push(new THREE.Color().setHSL(.545-.012*i/9,.62-.06*i/9,.13+.052*i));
  waterLvF.push(new THREE.Color().setHSL(.50,.28,.42+.05*i));
}
{const M=new THREE.Matrix4(),C=new THREE.Color();
 for(let i=0;i<fine.length;i++){const w=fine[i];
   M.makeScale(2,26,2);M.setPosition(w.x,w.base-13,w.z);sea.setMatrixAt(i,M);sea.setColorAt(i,waterLvL[4]);}
 sea.castShadow=false;sea.receiveShadow=true;sea.frustumCulled=false;}
scene.add(sea);
{const cm=new THREE.MeshPhongMaterial({color:0x1b4f66,shininess:30,specular:0x6fa8bd,flatShading:true});
 const far=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),cm,coarse.length);
 const M=new THREE.Matrix4();
 for(let i=0;i<coarse.length;i++){M.makeScale(8,30,8);M.setPosition(coarse[i].x,coarse[i].y-15,coarse[i].z);
   far.setMatrixAt(i,M);}
 far.frustumCulled=false;far.receiveShadow=false;scene.add(far);}

/* ═══════════════ 10 · ship ═══════════════ */
const shipG=new THREE.Group();scene.add(shipG);
const P=new Col(),SG=new Col();
const hullHalf=x=>{const t=clamp(x/13,-1,1);let w=4.35*Math.pow(Math.max(0,1-t*t),.42);
  if(t>.5)w*=1-.62*Math.pow((t-.5)/.5,1.7);
  if(t<-.72)w*=1-.30*Math.pow((-t-.72)/.28,2);return w;};
const deckY=x=>{const t=clamp(x/13,-1,1);return 4.6+1.35*t*t+(t>.5?(t-.5)*.9:0);};
for(let x=-11;x<=12;x++){
  const w=hullHalf(x),dy=Math.round(deckY(x));
  for(let z=-5;z<=5;z++){
    const az=Math.abs(z);if(az>w+.05)continue;
    const shell=az>w-1.25;
    if(shell){
      for(let y=-4;y<=dy;y++){
        let c='#2a2019';
        if(y<0)c='#233038';
        else if(y<=1)c='#3a241f';
        else if(y<=3){c=((x+26)%4===0)?'#150f0d':'#dfc489';}
        else c=(y===dy)?'#4b3629':'#2b201b';
        P.push(x+.5,y+.5,z+.5,1,1,1,c,.05);
      }
    }else{
      P.box(x,-4,z,x,dy-2,z,'#241a15',.05);
      P.box(x,dy-1,z,x,dy,z,pick(['#a8825a','#9c7850','#b08d63']),.06);
    }
  }
}
/* bulwark stanchions & rails */
for(let x=-10;x<=11;x+=2){const w=hullHalf(x);if(w<1)continue;const dy=Math.round(deckY(x));
  for(const s of[-1,1]){P.push(x+.5,dy+1.2,(s*(w-.2))+.0,0.35,1.6,.35,'#4b3629',.04);}}
/* sterncastle + cabin */
P.box(-11,5,-3,-5,9,3,'#5a3d2c',.05);
P.box(-12,9,-3.4,-4.5,9.6,3.4,'#3f2c20',.04);
for(let i=0;i<4;i++)G.push(-11.9,7,-2.4+i*1.6,.16,1.5,1.2,'#ffd08a',0);
G.push(-12.3,8.4,0,1.4,1.5,1.4,'#ffd08a',0);
P.box(-4,5,-3.2,2,7.6,3.2,'#6b4f34',.05);
P.box(-11,9.6,-2,-4,10.4,2,'#7a5a3c',.04);
/* forecastle + hatches + kit */
P.box(8,5.4,-3.2,12,7.2,3.2,'#5a3d2c',.05);
for(const hx of[-2,3,9])P.box(hx,Math.round(deckY(hx))+1,-2,hx+2,Math.round(deckY(hx))+1,2,'#7a5f40',.06);
for(const bx of[4,-6])for(const bz of[-2.6,2.6]){
  P.push(bx,deckY(bx)+1,bz,1.2,1.5,1.2,'#8a5f39',.07);}
P.push(0.5,deckY(0.5)+1.4,0,1.1,1.2,1.1,'#4a3524',.05);
/* crew */
person(2.2,deckY(2.2)+1,-1.4,'#c9522f','#2b333b',0);
person(-8.6,9.7,1.6,'#e0c17a','#39434b',2);
person(10.2,7.3,0.9,'#4a6b78','#2b343c',0);
/* figurehead + bowsprit */
P.push(13.4,3.9,0,1.6,2,1.2,'#e6dcc4',.05);P.push(14.4,4.6,0,.9,1,.8,'#e6dcc4',.04);
for(let i=0;i<=10;i++){const t=i/10;
  P.push(11.5+7.5*t,5.6+3.4*t,0,1.2,1.1,1.1,'#6b4f34',.04);}
/* masts, yards */
const masts=[{x:7.6,top:25,base:deckY(7.6)},{x:0.4,top:30,base:deckY(.4)},{x:-6.6,top:21,base:deckY(-6.6)}];
for(const m of masts){
  P.push(m.x,(m.base+m.top*.55)/2,0,1.6,m.top*.55-m.base*0+m.top*.55-m.base,1.6,'#6b4f34',.03);
  P.push(m.x,m.top*.6+ (m.top-m.top*.6)/2,0,1.05,(m.top-m.top*.6),1.05,'#5b4229',.03);
  P.push(m.x,m.top+.7,0,.5,1.6,.5,'#4a3524',.03);
}
const sq=[
  {x:7.6,y:15,h:6.6,w:8.4,b:1.7,c:'#ece3cf'},{x:7.6,y:21.4,h:5,w:6.2,b:1.2,c:'#e6dcc6'},
  {x:7.6,y:25.2,h:3,w:4,b:.9,c:'#ded4be'},
  {x:.4,y:16,h:7.6,w:9.6,b:2.0,c:'#f0e8d6'},{x:.4,y:23.6,h:6.6,w:7.2,b:1.5,c:'#e8dfc9'},
  {x:.4,y:28.4,h:3.4,w:4.6,b:1.0,c:'#ded4be'},
  {x:-6.6,y:16.4,h:4.6,w:5.6,b:1.1,c:'#e2d8c2'}
];
sq[0].stripe='#bf5b3d';
const sailSpecs=[];
for(const s of sq){
  const hw=Math.floor(s.w/2);
  for(let z=-hw;z<=hw;z++)sailSpecs.push({k:'sq',x:s.x,y:s.y,h:s.h,hw,z,belly:s.b});
}
/* jibs & spanker (fore-and-aft, thin in z) */
function fa(l0,l1,r0,r1,zz){
  const y0=Math.ceil(Math.max(l0[1],r0[1])),y1=Math.floor(Math.min(l1[1],r1[1]));
  for(let y=y0;y<=y1;y++){
    const tl=(y-l0[1])/((l1[1]-l0[1])||1),tr=(y-r0[1])/((r1[1]-r0[1])||1);
    const xl=l0[0]+(l1[0]-l0[0])*tl,xr=r0[0]+(r1[0]-r0[0])*tr;
    if(Math.abs(xr-xl)<.7)continue;
    sailSpecs.push({k:'fa',y,z:zz,anchor:xl,end:xr});
  }
}
fa([18.6,8.8],[7.6,24.4],[12.4,6.4],[7.6,24.4],.25);
fa([7.6,24.4],[.4,29.4],[12.2,7.2],[.4,29.4],.25);
fa([-6.6,10],[-6.6,20],[-11.6,8],[-6.6,20],.3);
const sailMat=new THREE.MeshLambertMaterial({color:0xffffff,side:THREE.DoubleSide});
const sailMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),sailMat,sailSpecs.length);
{const M=new THREE.Matrix4(),C=new THREE.Color();
 for(let i=0;i<sailSpecs.length;i++){
   M.makeScale(1,1,1);M.setPosition(0,6,0);sailMesh.setMatrixAt(i,M);
   const s=sailSpecs[i];
   let c=s.k==='sq'?sq.find(q=>q.x===s.x&&Math.abs(q.y-s.y)<9)?.c:'#e9e0cb';
   if(s.k==='sq'){const par=sq.find(q=>q.x===s.x&&Math.abs(q.y-s.y)<9);
     if(par&&par.stripe&&s.y-par.y<2)c=par.stripe;}
   C.set(c);C.offsetHSL(0,0,(rnd()-.5)*.06);sailMesh.setColorAt(i,C);}
 sailMesh.instanceMatrix.needsUpdate=true;sailMesh.castShadow=true;sailMesh.receiveShadow=true;
 sailMesh.frustumCulled=false;}
shipG.add(sailMesh);
/* rigging */
const rig=[];const ln=(a,b)=>rig.push(a[0],a[1],a[2],b[0],b[1],b[2]);
const mF=[7.6,25,0],mM=[.4,30,0],mZ=[-6.6,21,0];
ln(mF,[18.6,8.8,0]);ln(mF,mM);ln(mM,mZ);ln(mZ,[-11.8,7.6,0]);
for(const m of[mF,mM,mZ]){const w=m===mM?4.6:4.2;
  for(const s of[-1,1]){ln(m,[m[0]-2.4,deckY(m[0]-2.4),s*w]);ln(m,[m[0]+2.4,deckY(m[0]+2.4),s*w]);
    ln(m,[m[0],m[1]*.6,s*(w+.3)]);}}
for(const s of sq){ln([s.x,s.y,Math.floor(s.w/2)],[s.x,s.y+2.6,0]);ln([s.x,s.y,-Math.floor(s.w/2)],[s.x,s.y+2.6,0]);}
const rigMesh=new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position',
  new THREE.Float32BufferAttribute(rig,3)),new THREE.LineBasicMaterial({color:0x241d18,transparent:true,opacity:.85}));
shipG.add(rigMesh);
/* flags (animated) */
function flag(px,py,pz,cols,w=5,h=3){
  const g=new THREE.Group();g.position.set(px,py,pz);shipG.add(g);
  const parts=[];
  for(let i=0;i<w;i++)for(let j=0;j<h;j++){
    let c=cols.pattern(i,j);
    const m=new THREE.Mesh(new THREE.BoxGeometry(1.05,.95,.22),new THREE.MeshLambertMaterial({color:c}));
    m.position.set(-i*1.05,0,0);g.add(m);parts.push(m);
  }
  return{g,parts,w};
}
const ensign=flag(-7.4,20.4,0,{pattern:(i,j)=>(i===2||j===1)?'#f2ead6':'#b8332b'});
const jack  =flag(18.4,9.6,0,{pattern:(i,j)=>(i+j)%2?'#1f5f74':'#e6dcc4'},4,3);
const penn  =flag(.4,30.6,0,{pattern:(i)=>i<2?'#e0a24a':'#c9522f'},4,1);
/* bow foam (ship-local) */
const foamMat=new THREE.MeshBasicMaterial({color:0xe6f5f7,transparent:true,opacity:.55,depthWrite:false});
const foam=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),foamMat,9);
foam.frustumCulled=false;shipG.add(foam);
/* assemble ship meshes */
shipG.add(P.mesh(matSolid));
shipG.add(SG.mesh(matGlow,{cast:false,receive:false}));

/* wake trail */
const wakeMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.5,depthWrite:false});
const N_WK=16;
const wake=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),wakeMat,N_WK);
wake.frustumCulled=false;scene.add(wake);
const hist=[];

/* ═══════════════ 11 · clouds, gulls, smoke ═══════════════ */
const cloudMat=new THREE.MeshLambertMaterial({color:0xffffff});
const clouds=[];
for(let c=0;c<10;c++){
  const cc=new Col(),bx=jit(-180,140),by=jit(44,74),bz=jit(-150,120);
  const lumps=Math.round(jit(7,15));
  for(let i=0;i<lumps;i++){
    const s=Math.round(jit(3,7));
    cc.push(i*jit(2,5)-lumps*2,jit(-1.5,3)+Math.sin(i)*2,jit(-5,5),s*1.8,s*1.2,s*1.5,
      rnd()<.5?'#f3f6f8':'#dfe7ec',.05);
  }
  const m=cc.mesh(cloudMat,{cast:false,receive:false});
  m.position.set(bx,by,bz);scene.add(m);
  clouds.push({m,spd:jit(.5,1.3)});
}
const gullMat=new THREE.MeshLambertMaterial({color:0xf1f5f6});
const gullMat2=new THREE.MeshLambertMaterial({color:0x33404a});
const gulls=[];
for(let i=0;i<8;i++){
  const g=new THREE.Group();
  const b=new THREE.Mesh(new THREE.BoxGeometry(.6,.5,1.9),gullMat);g.add(b);
  const wl=new THREE.Group(),wr=new THREE.Group();
  const ml=new THREE.Mesh(new THREE.BoxGeometry(2.1,.22,.65),gullMat);ml.position.x=-1.15;
  const mr=ml.clone();mr.position.x=1.15;
  wl.add(ml);wr.add(mr);wl.position.x=-.3;wr.position.x=.3;
  g.add(wl,wr);scene.add(g);
  gulls.push({g,wl,wr,cx:jit(10,44),cz:jit(-18,26),r:jit(14,34),y:jit(17,34),
    a:rnd()*6.28,spd:jit(.12,.26)*(rnd()<.5?-1:1),ph:rnd()*6.28});
}
const smokeMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.5,depthWrite:false});
const smoke=[];
smokeSrc.slice(0,3).forEach(src=>{for(let i=0;i<7;i++)
  smoke.push({o:src.clone(),t:rnd()*1,spd:jit(.5,.9),drift:jit(.4,1.1)});});
const smokeMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),smokeMat,smoke.length);
smokeMesh.frustumCulled=false;scene.add(smokeMesh);

/* ═══════════════ 12 · lights, beams, glows ═══════════════ */
const sun=new THREE.DirectionalLight(0xffffff,1.1);
sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-95;sun.shadow.camera.right=95;
sun.shadow.camera.top=95;sun.shadow.camera.bottom=-95;
sun.shadow.camera.near=1;sun.shadow.camera.far=340;
sun.shadow.bias=-0.0006;sun.shadow.normalBias=.7;
scene.add(sun,sun.target);
const moon=new THREE.DirectionalLight(0x9dbcda,0);scene.add(moon);
const hemi=new THREE.HemisphereLight(0xa3c9e2,0x4c5a52,.55);scene.add(hemi);
const lampLight=new THREE.PointLight(0xffc477,0,150,1.7);lampLight.position.copy(lampPos);scene.add(lampLight);
const quayLight=new THREE.PointLight(0xffb066,0,90,1.8);quayLight.position.set(32,15,19);scene.add(quayLight);

function glowTexture(){
  const cv=document.createElement('canvas');cv.width=cv.height=128;
  const g=cv.getContext('2d'),r=g.createRadialGradient(64,64,0,64,64,64);
  r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.22,'rgba(255,214,150,.6)');
  r.addColorStop(1,'rgba(255,180,90,0)');g.fillStyle=r;g.fillRect(0,0,128,128);
  const t=new THREE.CanvasTexture(cv);t.colorSpace=THREE.SRGBColorSpace;return t;
}
const gtex=glowTexture();
const halos=[];
function halo(pos,scale,col=.9){
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:gtex,color:0xffffff,
    blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,opacity:col}));
  s.scale.setScalar(scale);s.position.copy(pos);scene.add(s);halos.push(s);return s;
}
halo(lampPos,42);halo(new THREE.Vector3(-16,18.6,-14.5),14);
halo(new THREE.Vector3(18,11.2,10),9);halo(new THREE.Vector3(18,11.2,-10.5),9);
lamps.forEach((l,i)=>halo(l,i<2?16:11));
const shipHalo=halo(new THREE.Vector3(-12.3,8.4,0),11);shipHalo.material.color.set(0xffcf8a);
shipG.add(shipHalo);shipHalo.position.set(-12.3,8.4,0);

const beamG=new THREE.Group();beamG.position.copy(lampPos);scene.add(beamG);
function beamGeo(){
  const g=new THREE.ConeGeometry(9,78,16,1,true);
  g.translate(0,-39,0);g.rotateZ(Math.PI/2);g.scale(1,.62,1);return g;
}
const beamMat=new THREE.MeshBasicMaterial({color:0xffd79a,transparent:true,opacity:0,
  blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide});
for(const ry of[0,Math.PI]){
  const b=new THREE.Mesh(beamGeo(),beamMat);b.rotation.y=ry;beamG.add(b);
  const c=new THREE.Mesh(beamGeo(),new THREE.MeshBasicMaterial({color:0xfff0cc,transparent:true,opacity:0,
    blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}));
  c.scale.set(1,.35,.35);c.rotation.y=ry;beamG.add(c);b.userData.core=c;
}
/* mooring lines (world space, fade in on berth) */
const moorMat=new THREE.LineBasicMaterial({color:0x3b2f24,transparent:true,opacity:0});
const moor=new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position',
  new THREE.Float32BufferAttribute(new Float32Array(24),3)),moorMat);
moor.frustumCulled=false;scene.add(moor);
const moorPairs=[[[12,7,2],[38,11.6,17]],[[12,7,-2],[46,11.6,17]],[[-10.5,9.6,2],[26,11.6,17]],[[-10.5,9.6,-2],[22,11.6,17]]];

/* ═══════════════ 13 · time of day ═══════════════ */
const TOD=[
 {t:.00,l:'first light',a:'#123a5e',b:'#e6a074',s:'#ffb070',si:.55,ht:'#33536b',hb:'#1e2a33',f:'#8a8391',n:.42},
 {t:.16,l:'morning',    a:'#3f7fb5',b:'#c9dfe9',s:'#ffe9c4',si:1.18,ht:'#8fb8d6',hb:'#4c5a52',f:'#bcd3df',n:0},
 {t:.36,l:'high sun',   a:'#2f77b8',b:'#bcdae6',s:'#fff7e6',si:1.45,ht:'#a8cde6',hb:'#5b6559',f:'#c8dbe6',n:0},
 {t:.48,l:'afternoon',  a:'#3b7cae',b:'#d6cfb8',s:'#ffe2ac',si:1.2,ht:'#9dbcd2',hb:'#606254',f:'#cfcabc',n:0},
 {t:.58,l:'golden hour',a:'#4a6f96',b:'#f2b072',s:'#ffb15e',si:1.05,ht:'#8ea3bb',hb:'#5c4c3c',f:'#dcaa80',n:.12},
 {t:.69,l:'sunsetting', a:'#2b4a72',b:'#e8804f',s:'#ff8946',si:.6,ht:'#5f6f8e',hb:'#3b3230',f:'#a56e5b',n:.42},
 {t:.79,l:'blue hour',  a:'#132b4e',b:'#56688f',s:'#88a6cd',si:.2,ht:'#2b3c5c',hb:'#20262e',f:'#3a4a6b',n:.86},
 {t:.90,l:'night watch',a:'#071629',b:'#1d3150',s:'#93b2d8',si:.1,ht:'#1a2942',hb:'#141a20',f:'#172742',n:1},
 {t:1.0,l:'first light',a:'#123a5e',b:'#e6a074',s:'#ffb070',si:.55,ht:'#33536b',hb:'#1e2a33',f:'#8a8391',n:.42}
];
const cA=new THREE.Color(),cB=new THREE.Color();
const mix=(x,y,k)=>cA.set(x).lerp(cB.set(y),k).clone();
let phase=.58,beamOn=true;
function applyTOD(p){
  let a=TOD[0],b=TOD[TOD.length-1];
  for(let i=0;i<TOD.length-1;i++)if(p>=TOD[i].t&&p<=TOD[i+1].t){a=TOD[i];b=TOD[i+1];break;}
  const k=(p-a.t)/Math.max(1e-6,b.t-a.t),nm=(x,y)=>x+(y-x)*k;
  skyU.uTop.value.copy(mix(a.a,b.a,k));skyU.uBot.value.copy(mix(a.b,b.b,k));
  skyU.uSun.value.copy(mix(a.s,b.s,k));skyU.uNight.value=nm(a.n,b.n);
  sun.color.copy(mix(a.s,b.s,k));sun.intensity=nm(a.si,b.si);
  hemi.color.copy(mix(a.ht,b.ht,k));hemi.groundColor.copy(mix(a.hb,b.hb,k));
  hemi.intensity=.55-.32*nm(a.n,b.n);
  scene.fog.color.copy(mix(a.f,b.f,k));
  moon.intensity=.3*nm(a.n,b.n);
  const n=nm(a.n,b.n);
  matGlow.color.setRGB(.30+1.15*n,.32+.82*n,.38+.32*n);
  seaMat.color.setRGB(.86-.16*n,.93-.16*n,1-.06*n);
  lampLight.intensity=280*(.06+n);quayLight.intensity=120*(.05+n);
  const bo=beamOn?(.02+n*.16):0;
  beamG.children.forEach(b=>{b.material.opacity=bo;b.userData.core.material.opacity=bo*.8;});
  halos.forEach(h=>h.material.opacity=.10+.85*n*(h.scale.x>30?1:.8));
  /* sun / moon direction */
  const u=clamp((p-.03)/.67,0,1),el=Math.sin(Math.PI*u)*1.12;
  const d=new THREE.Vector3(Math.cos(Math.PI*u),Math.sin(el),-.34).normalize();
  skyU.uSunDir.value.copy(d);
  sun.position.copy(d).multiplyScalar(170).add(new THREE.Vector3(24,0,0));
  sun.target.position.set(24,6,0);
  moon.position.copy(d).multiplyScalar(-150).add(new THREE.Vector3(24,0,0));
  document.getElementById('todLbl').textContent=k<.5?a.l:b.l;
  const hr=(5+p*22)%24;
  document.getElementById('clock').textContent=
    String(Math.floor(hr)).padStart(2,'0')+':'+String(Math.floor((hr%1)*60)).padStart(2,'0');
  document.getElementById('rVis').textContent=(9.2-2.4*n).toFixed(1)+' km';
  return n;
}

/* ═══════════════ 14 · arrival ═══════════════ */
const route=new THREE.CatmullRomCurve3([
  new THREE.Vector3(-66,0,8),new THREE.Vector3(-50,0,2),new THREE.Vector3(-34,0,-2),
  new THREE.Vector3(-20,0,-2.5),new THREE.Vector3(-6,0,-1),new THREE.Vector3(6,0,.5),
  new THREE.Vector3(14,0,3),new THREE.Vector3(21,0,7),new THREE.Vector3(25.5,0,10),
  new THREE.Vector3(31,0,10.5)],false,'catmullrom',.5);
const DUR=46;
let prog=0,arriving=true,userTrim=false,trim=1,dockT=0;
let elapsed=0;
const LOGS=[
 [0.00,'SIGHTED','Barque under all sail, four cables west-south-west, shaping for the channel.'],
 [0.20,'PILOT','Pilot flagged off the light. Flood making 1.4 knots over the outer shoal.'],
 [0.44,'THE BAR','Passing the entrance — a ship and a half of water on the swell.'],
 [0.62,'BASIN','Inside the harbour mouth. Crew aloft, laying aback the topsails.'],
 [0.82,'BERTH','Long Wharf made fast. Lines thrown to the bollards.'],
 [1.00,'SECURED','Meridian secured alongside. 214 tons: canvas, salt and word of the outer sea.']
];
let logIdx=0;
const logEl=document.getElementById('log');
function pushLog(b,t){
  const d=document.createElement('div');d.innerHTML=`<b>${b}</b>${t}`;logEl.appendChild(d);
  while(logEl.children.length>4)logEl.removeChild(logEl.firstChild);
}
const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;

/* ═══════════════ 15 · HUD ═══════════════ */
const $=id=>document.getElementById(id);
const FLAGC=['#c9522f','#e0c17a','#1f5f74','#f2ead6','#3d5a70','#8d4a3c','#e8dfc9'];
function hoist(){
  const f=$('flags');f.innerHTML='';
  for(let i=0;i<6;i++){
    const d=document.createElement('div');d.className='flag';
    const a=pick(FLAGC),b=pick(FLAGC);
    const style=rnd();
    d.style.background=style<.33?`linear-gradient(180deg,${a} 0 50%,${b} 50% 100%)`
      :style<.66?`linear-gradient(135deg,${a} 0 50%,${b} 50% 100%)`
      :`radial-gradient(circle at 50% 50%,${b} 0 32%,${a} 33% 100%)`;
    d.style.animationDelay=(i*.09)+'s';f.appendChild(d);
  }
}
hoist();
const VIEWS=[
  [[-100,50,78],[12,9,0]],[[-26,17,34],[-6,11,6]],[[-1,27,31],[-16,29,15]],
  [[42,13,34],[38,8,12]],[[24,30,-6],[30,15,9]],[[16,150,12],[18,6,0]]
];
let tween=null;
function flyTo(i){
  const v=VIEWS[i];
  tween={t0:performance.now(),d:1750,p0:camera.position.clone(),g0:controls.target.clone(),
    p1:new THREE.Vector3(...v[0]),g1:new THREE.Vector3(...v[1])};
  controls.enabled=false;
  document.querySelectorAll('#views .btn').forEach((b,j)=>b.classList.toggle('on',j===i));
}
$('views').addEventListener('click',e=>{const b=e.target.closest('button');if(b)flyTo(+b.dataset.v);});
$('beamBtn').onclick=e=>{beamOn=!beamOn;e.currentTarget.classList.toggle('on',beamOn);applyTOD(phase);};
let autoOrbit=false;
$('orbitBtn').onclick=e=>{autoOrbit=!autoOrbit;controls.autoRotate=autoOrbit;
  controls.autoRotateSpeed=.22;e.currentTarget.classList.toggle('on',autoOrbit);};
$('tod').addEventListener('input',e=>{phase=e.target.value/1000;applyTOD(phase);});
$('sail').addEventListener('input',e=>{userTrim=true;trim=e.target.value/100;});
$('replay').onclick=()=>{prog=0;arriving=true;userTrim=false;logIdx=0;logEl.innerHTML='';hist.length=0;
  $('hint').classList.remove('gone');};
addEventListener('keydown',e=>{
  if(e.key>='1'&&e.key<='6')flyTo(+e.key-1);
  if(e.code==='Space'){e.preventDefault();$('replay').click();}
});
let touched=false;
canvas.addEventListener('pointerdown',()=>{touched=true;$('hint').classList.add('gone');});
canvas.addEventListener('wheel',()=>{touched=true;$('hint').classList.add('gone');},{passive:true});

/* hotspots */
const HOTS=[
  {p:new THREE.Vector3(-16,32,15),t:'Veskra Light · est. 1798',v:2},
  {p:new THREE.Vector3(-6,7,-1),t:'The Narrows — flood 1.4 kn',v:1},
  {p:new THREE.Vector3(21,17,-27),t:'Old Custom House',v:0},
  {p:new THREE.Vector3(44,15,17),t:'Long Wharf — discharging canvas & salt',v:3},
  {p:new THREE.Vector3(),off:new THREE.Vector3(0,31,0),t:'Barque “Meridian” · 214 tons',v:4,follow:true}
];
const hotLayer=document.createElement('div');hotLayer.style.cssText='position:fixed;inset:0;z-index:5;pointer-events:none';
document.body.appendChild(hotLayer);
HOTS.forEach(h=>{
  const d=document.createElement('div');d.className='hs';d.innerHTML=`<div class="ring"></div><div class="d"></div><span>${h.t}</span>`;
  d.onclick=()=>flyTo(h.v);hotLayer.appendChild(d);h.el=d;
});

/* ═══════════════ 16 · loop ═══════════════ */
const tmpM=new THREE.Matrix4(),tmpC=new THREE.Color();
const seaMatArr=sea.instanceMatrix.array,seaColArr=sea.instanceColor.array;
const sailArr=sailMesh.instanceMatrix.array;
const wakeArr=wake.instanceMatrix.array;
let last=performance.now(),cinema=true,foamC=new THREE.Color('#e4f4f6');

function frame(now){
  const dt=Math.min(.05,(now-last)/1000);last=now;elapsed+=dt;
  const t=elapsed;
  /* arrival */
  if(arriving){
    prog=Math.min(1,ease(clamp(t/DUR,0,1)));
    if(t>=DUR){arriving=false;dockT=0;}
  }else dockT+=dt;
  while(logIdx<LOGS.length&&prog>=LOGS[logIdx][0]){pushLog(LOGS[logIdx][1],LOGS[logIdx][2]);logIdx++;}
  const autoTrim=arriving?(prog<.55?1:1-smooth(.55,.98,prog)*.72):.28;
  if(!userTrim)trim+=(autoTrim-trim)*Math.min(1,dt*1.6);
  $('sail').value=Math.round(trim*100);
  $('sailLbl').textContent=trim>.86?'full canvas':trim>.55?'easy':trim>.25?'close-reefed':'all furled';
  $('apFill').style.width=(prog*100).toFixed(1)+'%';
  $('apLbl').textContent=arriving?(prog<.35?'off the bar':prog<.7?'in the channel':'berthing'):'secured alongside';
  const rem=Math.max(0,Math.ceil((1-prog)*DUR));
  $('eta').textContent=arriving?`${String(Math.floor(rem/60)).padStart(2,'0')}:${String(rem%60).padStart(2,'0')}`:'00:00';
  $('rBerth').textContent=arriving?(prog>.8?'MAKING WHARF':'LONG WHARF'):'WHARF NO. 1';
  $('rWind').textContent=`WSW ${(11+Math.round(2*Math.sin(t*.13))).toString().padStart(2,' ')} kn`;
  $('rTide').textContent=`FLOOD ${(1.1+.5*Math.sin(t*.07)).toFixed(1)}`;

  /* ship transform */
  const pt=route.getPoint(prog),tg=route.getTangent(prog);
  const wantYaw=Math.atan2(-tg.z,tg.x);
  shipG.userData.yaw=shipG.userData.yaw===undefined?wantYaw:
    shipG.userData.yaw+(((wantYaw-shipG.userData.yaw+Math.PI*3)%(Math.PI*2))-Math.PI)*Math.min(1,dt*2.4);
  const speed=arriving?clamp(1-prog*1.05,0,1):0;
  const wY=(x,z)=>{const a=.55;return a*(Math.sin(.13*x+.9*t)*.6+Math.sin(.11*z-.7*t+1.3)*.45+Math.sin(.19*(x+z)+1.6*t)*.3);};
  shipG.position.set(pt.x,wY(pt.x,pt.z)*.5+.30*Math.sin(t*.8)+.25,pt.z);
  shipG.rotation.set(.014*Math.sin(t*.9+.7),shipG.userData.yaw,.022*Math.sin(t*.66)+.02*speed);

  /* sails */
  for(let i=0;i<sailSpecs.length;i++){
    const s=sailSpecs[i],o=i*16;let cx,cy,cz,sx,sy,sz;
    if(s.k==='sq'){
      const h=Math.max(.2,s.h*trim),bl=s.belly*(.3+.7*trim);
      cx=s.x+bl*(1-(s.z/(s.hw||1))**2);cy=s.y-h/2;cz=s.z;sx=.6;sy=h;sz=1.08;
    }else{
      const tt=Math.max(.05,trim),ex=s.anchor+(s.end-s.anchor)*tt;
      cx=(s.anchor+ex)/2;cy=s.y;cz=s.z;sx=Math.max(.2,Math.abs(ex-s.anchor));sy=.95;sz=.72;
    }
    sailArr[o]=sx;sailArr[5]=sy;sailArr[10]=sz;sailArr[12]=cx;sailArr[13]=cy;sailArr[14]=cz;
  }
  sailMesh.instanceMatrix.needsUpdate=true;

  /* flags flutter */
  [[ensign,4.2],[jack,5.1],[penn,3.4]].forEach(([f,sp],k)=>{
    f.parts.forEach(m=>{
      const i=Math.abs(m.position.x)/1.05;
      m.position.y=Math.sin(t*sp-i*.9+k)*.42*(i/f.w+.15);
      m.rotation.z=Math.sin(t*sp-i*.9)*.16;
    });
  });

  /* bow foam */
  const fa2=foam.instanceMatrix.array;
  for(let i=0;i<9;i++){
    const o=i*16,a=i/9*6.28,s=(.6+speed*1.6)*(.6+.5*Math.sin(t*6+i*2));
    tmpM.makeScale(s*1.6,s*.7,s*1.6);
    tmpM.setPosition(12.6+speed*1.2,1.1+.7*Math.sin(t*4+i),Math.sin(a)*2.2*(1+i/9));
    foam.setMatrixAt(i,tmpM);
  }
  foam.instanceMatrix.needsUpdate=true;
  foamMat.opacity=.55*speed+.05;

  /* sea */
  for(let i=0;i<fine.length;i++){
    const w=fine[i],o=i*16;
    const hh=w.a*(Math.sin(.13*w.x+.9*t)*.6+Math.sin(.11*w.z-.7*t+1.3)*.45+Math.sin(.19*(w.x+w.z)+1.6*t)*.3);
    seaMatArr[13]=w.base+hh-13;
    let lv=clamp(Math.round((hh/w.a+1.2)*3.6),0,8);
    const c=w.foam?waterLvF[lv]:waterLvL[lv],q=i*3;
    seaColArr[q]=c.r;seaColArr[q+1]=c.g;seaColArr[q+2]=c.b;
  }
  sea.instanceMatrix.needsUpdate=true;sea.instanceColor.needsUpdate=true;

  /* wake */
  if(!wake.userData.t)wake.userData.t=0;
  wake.userData.t+=dt;
  if(wake.userData.t>.35&&speed>.02){wake.userData.t=0;hist.unshift(shipG.position.clone());if(hist.length>N_WK)hist.pop();}
  if(hist.length<N_WK&&speed<=.02&&hist.length)hist.pop();
  for(let i=0;i<N_WK;i++){
    const o=i*16,hp=hist[i];
    if(!hp){tmpM.makeScale(0,0,0);tmpM.setPosition(0,-50,0);}
    else{
      const age=i/N_WK,s=(1.6+age*6);
      tmpM.makeScale(s,.2,s*.55);
      tmpM.setPosition(hp.x-6-age*22,-.15,hp.z+Math.sin(i*1.7+t*.5)*age*3.2);
    }
    wake.setMatrixAt(i,tmpM);
    tmpC.copy(foamC).lerp(seaMat.color,Math.min(1,.25+(i/N_WK)*.9));
    wake.setColorAt(i,tmpC);
  }
  wake.instanceMatrix.needsUpdate=true;if(wake.instanceColor)wake.instanceColor.needsUpdate=true;

  /* clouds / gulls / smoke */
  for(const c of clouds){c.m.position.x+=dt*c.spd;if(c.m.position.x>190)c.m.position.x=-190;}
  for(const b of gulls){
    b.a+=dt*b.spd;
    b.g.position.set(b.cx+Math.cos(b.a)*b.r,b.y+Math.sin(b.a*2)*1.8,b.cz+Math.sin(b.a)*b.r);
    b.g.rotation.y=-b.a+(b.spd>0?Math.PI:0);
    const f=Math.sin(t*6.5+b.ph);b.wl.rotation.z=f*.62;b.wr.rotation.z=-f*.62;
  }
  const sc=new THREE.Color(skyU.uBot.value);
  smoke.forEach((s,i)=>{
    s.t+=dt*.16;if(s.t>1)s.t=0;
    const y=s.o.y+s.t*9,x=s.o.x+s.t*s.drift*6,z=s.o.z+s.t*2.2,sz=.7+s.t*3.2;
    tmpM.makeScale(sz,sz*.7,sz);tmpM.setPosition(x,y,z);smokeMesh.setMatrixAt(i,tmpM);
    tmpC.set('#d9dde0').lerp(sc,s.t*.92);smokeMesh.setColorAt(i,tmpC);
  });
  smokeMesh.instanceMatrix.needsUpdate=true;if(smokeMesh.instanceColor)smokeMesh.instanceColor.needsUpdate=true;

  /* beam + mooring */
  beamG.rotation.y=t*.85;
  const moorK=clamp((prog-.9)/.09,0,1)*(arriving?1:1);
  moorMat.opacity=moorK*.95;
  if(moorK>0){
    const pos=moor.geometry.attributes.position.array;
    moorPairs.forEach((pr,i)=>{
      const a=new THREE.Vector3(...pr[0]);shipG.localToWorld(a);
      const b=new THREE.Vector3(...pr[1]);
      pos[i*6]=a.x;pos[i*6+1]=a.y;pos[i*6+2]=a.z;
      pos[i*6+3]=b.x;pos[i*6+4]=b.y;pos[i*6+5]=b.z;
    });
    moor.geometry.attributes.position.needsUpdate=true;
  }

  /* camera */
  if(cinema&&!touched){
    const k=clamp(t/34,0,1);
    const goal=new THREE.Vector3(-100+26*k,50-14*k,78-22*k);
    camera.position.lerp(goal,Math.min(1,dt*.9));
  }
  if(tween){
    const k=clamp((now-tween.t0)/tween.d,0,1),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;
    camera.position.lerpVectors(tween.p0,tween.p1,e);
    controls.target.lerpVectors(tween.g0,tween.g1,e);
    if(k>=1){tween=null;controls.enabled=true;}
  }
  if(!autoOrbit&&touched&&!tween&&dockT>8){controls.autoRotate=true;controls.autoRotateSpeed=.12;}
  else if(!autoOrbit&&!tween)controls.autoRotate=false;
  controls.update();
  sky.position.copy(camera.position);
  skyU.uTime.value=t;

  /* hotspots */
  const W=innerWidth,H=innerHeight,v3=new THREE.Vector3();
  for(const h of HOTS){
    v3.copy(h.p);if(h.follow)v3.copy(shipG.position).add(h.off);
    v3.project(camera);
    const off=v3.z>1;
    h.el.classList.toggle('off',off);
    h.el.style.transform=`translate(${(v3.x*.5+.5)*W}px,${(-v3.y*.5+.5)*H}px)`;
  }
  renderer.render(scene,camera);
  requestAnimationFrame(frame);
}

/* ═══════════════ 17 · go ═══════════════ */
addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});
applyTOD(phase);
renderer.render(scene,camera);
requestAnimationFrame(()=>{
  canvas.classList.add('live');
  const v=document.getElementById('veil');v.classList.add('gone');setTimeout(()=>v.remove(),900);
  pushLog(LOGS[0][1],LOGS[0][2]);logIdx=1;
  last=performance.now();requestAnimationFrame(frame);
});
</script>
</body>
</html>
```

**What's in the build**

- **Voxel world:** procedural coastline with stone quay edging, a dredged basin cut into the land, two rubble breakwaters funneling the channel, a banded lighthouse with a rotating volumetric beam, a north beacon, red/green entrance lights, warehouses, a hill town of 24 stepped houses, a ridge church with a lit clock, pines, market stalls, crates, barrels, a timber crane and lanterns down the wharf.
- **The ship:** banded hull with gunports, sheer and bulwark rails, sterncastle with lit cabin windows, figurehead, bowsprit, three masts with yards, seven square sails plus jibs and a spanker (each sail column bellies downwind and *reefs down* per-instance), rigging lines, fluttering ensign/jack/pennant, crew on deck, bow foam and a decaying wake.
- **Living bits:** animated voxel sea (choppy outside, flat calm inside the harbour), drifting clouds, circling gulls with flapping wings, chimney smoke that fades into the haze, a signal board that hoists flags, a harbour log that writes itself as the ship makes the berth, mooring lines that snap to the bollards on arrival, and idle camera drift after you let go.
- **Controls:** drag/scroll to orbit, six camera presets (or keys 1–6), time-of-day slider driving sun, sky shader, stars, fog, window glow and lamp halos, sail-trim slider, beam and auto-orbit toggles, clickable chart marks that fly the camera, `Space` to replay the arrival.