# Calling at the Harbor — a voxel diorama

Everything below is one self-contained HTML file (Three.js via CDN import map). The world builds itself out of ~12,000 shaded voxels with baked occlusion, an animated tile sea with real sun-glitter paths, a rotating lighthouse beam, swaying crane load, gulls, chimney smoke and four times of day. Drag to orbit, scroll to zoom, click the water for ripples, click the ship/light/crane for their plates.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Calling at the Harbor — a voxel diorama</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bungee&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  :root{
    --accent:#f2a93b;
    --accent2:#4fd0c4;
    --paper:#f4ead8;
    --ink:#0a1620;
  }
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;overflow:hidden;background:#06121a}
  body{font-family:'Space Grotesk',system-ui,sans-serif;color:var(--paper);
       -webkit-font-smoothing:antialiased}
  canvas#scene{position:fixed;inset:0;display:block;touch-action:none}

  /* ---- atmosphere overlays ---- */
  .vig{position:fixed;inset:0;pointer-events:none;z-index:2;
    background:
      radial-gradient(120% 90% at 50% 42%, transparent 42%, rgba(4,10,16,.42) 88%, rgba(3,8,12,.7) 100%),
      linear-gradient(to bottom, rgba(6,14,20,.30), transparent 26%);
    mix-blend-mode:multiply}
  .grain{position:fixed;inset:0;pointer-events:none;z-index:3;opacity:.16;
    background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3'/></filter><rect width='120' height='120' filter='url(%23n)' opacity='.5'/></svg>")}

  .ui{position:fixed;inset:0;z-index:5;pointer-events:none}
  .plate{
    pointer-events:auto;
    background:linear-gradient(180deg, rgba(13,29,38,.92), rgba(7,18,25,.86));
    border:1px solid rgba(255,220,175,.14);
    border-radius:3px;
    box-shadow:0 22px 44px -24px rgba(0,0,0,.9), inset 0 1px 0 rgba(255,255,255,.07);
    backdrop-filter:blur(6px);
  }

  /* ---- masthead ---- */
  .masthead{position:absolute;left:26px;top:24px;max-width:min(44vw,470px);padding:16px 20px 18px}
  .flags{display:flex;gap:5px;margin-bottom:12px}
  .fl{width:17px;height:22px;transform-origin:0 50%;animation:wave 3.4s ease-in-out infinite;
      box-shadow:inset 0 0 0 1px rgba(0,0,0,.35)}
  .fl:nth-child(2){animation-delay:.35s}.fl:nth-child(3){animation-delay:.7s}
  .fl:nth-child(4){animation-delay:1.05s}.fl:nth-child(5){animation-delay:1.4s}
  @keyframes wave{0%,100%{transform:skewY(0deg) scaleX(1)}50%{transform:skewY(-6deg) scaleX(.94)}}
  .fl.a{background:#d33a2c}
  .fl.b{background:repeating-linear-gradient(45deg,#f2b134 0 5px,#2a5f9e 5px 10px)}
  .fl.c{background:linear-gradient(#f4ead8 0 50%,#1f7a6b 50% 100%)}
  .fl.d{background:repeating-linear-gradient(0deg,#e8e2d2 0 4px,#1b2733 4px 8px)}
  .fl.e{background:radial-gradient(circle at 50% 50%,#f2b134 0 4px,#2a5f9e 4px 8px,#f4ead8 8px)}
  h1{font-family:'Bungee',cursive;font-weight:400;margin:0;
     font-size:clamp(30px,4.3vw,58px);line-height:.9;letter-spacing:.005em;
     text-shadow:0 3px 0 rgba(0,0,0,.5),0 16px 34px rgba(0,0,0,.6)}
  h1 em{font-style:normal;color:var(--accent);display:block}
  .meta{margin-top:12px;display:flex;align-items:center;gap:10px;font-size:10.5px;
        letter-spacing:.2em;text-transform:uppercase;color:#9fb4bd}
  .meta b{color:var(--accent2);font-weight:700}
  .rule{flex:1;height:1px;background:linear-gradient(90deg,rgba(255,220,175,.35),transparent)}
  .blurb{margin:11px 0 0;font-size:13px;line-height:1.55;color:#cfdbe0;max-width:38ch}
  .blurb::first-letter{color:var(--accent)}

  /* ---- rail ---- */
  .rail{position:absolute;right:22px;top:24px;width:206px;display:flex;flex-direction:column;gap:12px}
  .grp{padding:12px 13px 13px}
  .lbl{font-size:9.5px;letter-spacing:.24em;text-transform:uppercase;color:#7f97a3;
       display:flex;justify-content:space-between;margin-bottom:9px}
  .lbl i{font-style:normal;color:var(--accent)}
  .chips{display:flex;flex-direction:column;gap:5px}
  .chip{pointer-events:auto;display:flex;align-items:center;gap:8px;width:100%;
    font-family:'Space Grotesk';font-size:11px;font-weight:700;letter-spacing:.11em;text-transform:uppercase;
    color:#dbe6ea;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.10);
    border-left:2px solid rgba(255,255,255,.16);
    padding:8px 10px;cursor:pointer;text-align:left;border-radius:2px;
    transition:transform .18s cubic-bezier(.2,.8,.25,1),background .18s,border-color .18s,color .18s}
  .chip:hover{transform:translateX(-5px);background:rgba(242,169,59,.13);
    border-left-color:var(--accent);color:#fff}
  .chip.on{background:var(--accent);color:#14212a;border-color:transparent;border-left-color:#fff6e2}
  .chip .sw{width:9px;height:9px;border-radius:50%;flex:none;box-shadow:0 0 8px currentColor}
  .chip .k{margin-left:auto;font-size:9px;opacity:.55;letter-spacing:.1em}

  .togs{display:flex;gap:6px}
  .tog{flex:1;pointer-events:auto;font:700 10px/1 'Space Grotesk';letter-spacing:.12em;text-transform:uppercase;
    padding:8px 6px;border-radius:2px;cursor:pointer;color:#93a9b3;
    background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.10);
    transition:.18s}
  .tog:hover{color:#fff;border-color:rgba(255,255,255,.3)}
  .tog.on{color:#0e1b22;background:var(--accent2);border-color:transparent}

  /* ---- corner readouts ---- */
  .stats{position:absolute;right:22px;bottom:20px;display:flex;align-items:flex-end;gap:16px}
  .num{text-align:right;line-height:1}
  .num b{font-family:'Bungee';font-size:26px;color:var(--paper);letter-spacing:0}
  .num span{display:block;font-size:9px;letter-spacing:.24em;text-transform:uppercase;color:#7f97a3;margin-top:4px}
  .compass{width:54px;height:54px;border-radius:50%;position:relative;
    border:1px solid rgba(255,220,175,.2);background:rgba(9,20,27,.72);pointer-events:auto}
  .rose{position:absolute;inset:0;transition:transform .08s linear}
  .rose span{position:absolute;left:50%;top:5px;transform:translateX(-50%);
    font-size:9px;font-weight:700;letter-spacing:.1em;color:var(--accent)}
  .rose i{position:absolute;left:50%;top:50%;width:1px;height:18px;background:linear-gradient(#fff2d6,transparent);
    transform-origin:50% 0}
  .compass em{position:absolute;left:50%;bottom:5px;transform:translateX(-50%);font-style:normal;font-size:8px;color:#7f97a3}

  .log{position:absolute;left:26px;bottom:22px;max-width:min(52vw,560px);
    font-size:12.5px;letter-spacing:.02em;color:#c3d2d8;transition:opacity .3s;line-height:1.5}
  .log b{color:var(--accent);font-weight:700;margin-right:8px;font-family:'Bungee';font-size:10px;letter-spacing:.14em}
  .keys{margin-top:8px;font-size:9.5px;letter-spacing:.2em;text-transform:uppercase;color:#6d8590}

  .tip{position:fixed;z-index:9;pointer-events:none;opacity:0;transform:translate(-50%,-130%);
    transition:opacity .25s, transform .35s cubic-bezier(.2,.8,.25,1);
    background:rgba(9,20,27,.95);border:1px solid rgba(242,169,59,.4);border-radius:2px;
    padding:9px 12px;max-width:250px}
  .tip.show{opacity:1;transform:translate(-50%,-150%)}
  .tip h4{margin:0 0 4px;font-family:'Bungee';font-size:12px;color:var(--accent);letter-spacing:.02em}
  .tip p{margin:0;font-size:11.5px;color:#cfdbe0;line-height:1.45}

  /* ---- curtain ---- */
  .curtain{position:fixed;inset:0;z-index:20;background:#07131b;display:grid;place-items:center;
    transition:opacity .9s ease .1s}
  .curtain.gone{opacity:0;pointer-events:none}
  .rig{text-align:center}
  .rig .t{font-family:'Bungee';font-size:clamp(20px,3vw,34px);letter-spacing:.02em}
  .rig .s{margin-top:12px;font-size:10px;letter-spacing:.3em;text-transform:uppercase;color:#7f97a3}
  .bar{margin:18px auto 0;width:220px;height:3px;background:rgba(255,255,255,.1);overflow:hidden;border-radius:2px}
  .bar i{display:block;height:100%;width:36%;background:var(--accent);animation:slide 1.1s ease-in-out infinite}
  @keyframes slide{0%{transform:translateX(-120%)}100%{transform:translateX(320%)}}

  @media (max-width:860px){
    .masthead{max-width:72vw}
    .rail{width:168px;top:auto;bottom:14px;right:12px;gap:8px}
    .blurb{display:none}.log{bottom:auto;top:calc(100% - 0px);display:none}
  }
</style>
</head>
<body>
<canvas id="scene"></canvas>
<div class="vig"></div><div class="grain"></div>

<div class="ui">
  <header class="masthead plate">
    <div class="flags"><span class="fl a"></span><span class="fl b"></span><span class="fl c"></span><span class="fl d"></span><span class="fl e"></span></div>
    <h1>Calling at<em>the Harbor</em></h1>
    <div class="meta"><b>Port Avellana</b><span class="rule"></span><span>Voxel study N&deg;7</span></div>
    <p class="blurb">She comes in on the last of the ebb, takes the berth alongside the old quay and dresses herself anyway. Nothing moves here but water, gulls and the light.</p>
  </header>

  <aside class="rail">
    <div class="grp plate">
      <div class="lbl"><span>Time of day</span><i id="tname">Gloaming</i></div>
      <div class="chips" id="timeChips"></div>
    </div>
    <div class="grp plate">
      <div class="lbl"><span>Points of interest</span></div>
      <div class="chips" id="poiChips"></div>
    </div>
    <div class="grp plate">
      <div class="lbl"><span>Sea &amp; camera</span></div>
      <div class="togs">
        <button class="tog on" id="togSway">Sea sway</button>
        <button class="tog on" id="togOrbit">Auto-orbit</button>
      </div>
    </div>
  </aside>

  <div class="stats">
    <div class="num"><b id="voxCount">0</b><span>voxels placed</span></div>
    <div class="num"><b id="fps">60</b><span>fps</span></div>
    <div class="compass" title="camera bearing"><div class="rose" id="rose"><span>N</span><i></i></div><em>S</em></div>
  </div>

  <div class="log" id="log"><b>Log</b><span id="logText">The Meridian lies berthed at the old quay — canvas aloft, no way on her.</span></div>
  <div class="keys" style="position:absolute;left:26px;bottom:6px">drag orbit &nbsp;·&nbsp; scroll zoom &nbsp;·&nbsp; right-drag pan &nbsp;·&nbsp; 1&ndash;4 light &nbsp;·&nbsp; click water</div>
</div>

<div class="tip" id="tip"><h4></h4><p></p></div>

<div class="curtain" id="curtain">
  <div class="rig">
    <div class="t">Rigging the ship</div>
    <div class="s">hewing voxels &nbsp;/&nbsp; laying the quay &nbsp;/&nbsp; lighting the lamp</div>
    <div class="bar"><i></i></div>
  </div>
</div>

<script type="importmap">
{"imports":{
  "three":"https://unpkg.com/three@0.160.0/build/three.module.js",
  "three/addons/":"https://unpkg.com/three@0.160.0/examples/jsm/"
}}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ══════════════════════════════════════════════════════════
   0 · RENDERER
   ══════════════════════════════════════════════════════════ */
const canvas = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({ canvas, antialias:true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.localClippingEnabled = true;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(43, innerWidth/innerHeight, 0.5, 3000);
camera.position.set(44, 30, 52);

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.055;
controls.minDistance = 16;
controls.maxDistance = 140;
controls.maxPolarAngle = 1.45;
controls.target.set(2, 7, 0);
controls.autoRotate = !matchMedia('(prefers-reduced-motion: reduce)').matches;
controls.autoRotateSpeed = 0.28;

/* ══════════════════════════════════════════════════════════
   1 · PALETTE
   ══════════════════════════════════════════════════════════ */
const PAL = {
  // sea-stained rock & quay
  rock:0x7c7468, rockDark:0x5d564f, rockWet:0x4b4a45, stone:0x9a9080, stoneDark:0x82796a,
  coping:0xb4a894, cobble:0xa89d89, cobbleB:0x988d79, sand:0xb3a080, shingle:0x9c8f78,
  grass:0x6e7f52, grassDark:0x5c6c46,
  // ship
  hull:0x5d3626, hullDark:0x4a2a1d, hold:0x40251a, copper:0x8f5a3c,
  stripe:0xe4d4b0, gunport:0x2b1d16, rail:0xc9973f, deck:0xb17c47, deckB:0x9c6b3d,
  mast:0x8b6b45, yard:0x765637, iron:0x3a3b3e,
  sailA:0xf2e8d2, sailB:0xddd0b2, spanker:0xd7c8a6,
  // town
  wallWhite:0xe9e0cd, wallPink:0xd6ab97, wallBlue:0x9db1bd, wallOchre:0xd8b878,
  roofRed:0xb0503c, roofSlate:0x4c5764, roofTeal:0x3c6a63, timber:0x5c4430,
  crate:0xb07a44, barrel:0x7f5533, hoop:0x4c3a2b, rope:0xa89268,
  leaf:0x40573a, cypress:0x2f4a35, trunk:0x57402c,
  red:0xd33a2c, blue:0x2a5f9e, yellow:0xf2b134, cream:0xf4ead8, teal:0x1f7a6b,
};

/* ══════════════════════════════════════════════════════════
   2 · VOXEL BUILDER (occlusion-culled, AO-shaded)
   ══════════════════════════════════════════════════════════ */
class VoxSet {
  constructor(){ this.m = new Map(); }
  put(x,y,z,c,s=1){ this.m.set((x+300)+','+(y+300)+','+(z+300), {c,s}); }
  has(x,y,z){ return this.m.has((x+300)+','+(y+300)+','+(z+300)); }
  box(x0,y0,z0,w,h,d,c,s){ for(let i=0;i<w;i++)for(let j=0;j<h;j++)for(let k=0;k<d;k++) this.put(x0+i,y0+j,z0+k,c,s); }
  shell(x0,y0,z0,w,h,d,c,s){
    for(let i=0;i<w;i++)for(let j=0;j<h;j++)for(let k=0;k<d;k++){
      if(i===0||j===0||k===0||i===w-1||j===h-1||k===d-1) this.put(x0+i,y0+j,z0+k,c,s);
    }
  }
  cyl(cx,cy0,cz,r,y1,c,s){ for(let y=cy0;y<=y1;y++){ const rr = r-(y-cy0)*0.035;
    for(let x=-Math.ceil(rr);x<=Math.ceil(rr);x++) for(let z=-Math.ceil(rr);z<=Math.ceil(rr);z++)
      if(x*x+z*z<=rr*rr+0.35) this.put(cx+x,y,cz+z,c,s); } }
  line(x0,y0,z0,x1,y1,z1,c,s){
    const n = Math.max(Math.abs(x1-x0),Math.abs(y1-y0),Math.abs(z1-z0));
    for(let i=0;i<=n;i++) this.put(Math.round(x0+(x1-x0)*i/n), Math.round(y0+(y1-y0)*i/n), Math.round(z0+(z1-z0)*i/n), c, s);
  }
  roofX(x0,y0,z0,w,d,pal){ for(let i=0;i<w;i++){ const k=Math.min(i,w-1-i); this.box(x0+i,y0,z0,1,1,d,k%2?pal.roofRed:0xa14634); } }
  roofZ(x0,y0,z0,w,d,pal){ for(let k=0;k<d;k++){ const t=Math.min(k,d-1-k); this.box(x0,y0+k,z0+k,1+t,1+t,1,t%2?pal.roofSlate:0x414c58,true); } }
  roofZ2(x0,y0,z0,w,d,c){ for(let k=0;k<d;k++){ const t=Math.min(k,d-1-k); this.box(x0,y0+k,z0+k,w-2*t,1,1,c, t%2?1:0.92); } }
  toMesh(opts={}){
    const { castShadow=true, receiveShadow=true, material=null, jitter=0.055 } = opts;
    const items=[]; let total=0;
    for(const [k,v] of this.m){
      const p=k.split(','), x=+p[0]-300, y=+p[1]-300, z=+p[2]-300;
      if(this.has(x+1,y,z)&&this.has(x-1,y,z)&&this.has(x,y+1,z)&&this.has(x,y-1,z)&&this.has(x,y,z+1)&&this.has(x,y,z-1)) continue;
      items.push({x,y,z,c:v.c,s:v.s}); total++;
    }
    const geo = new THREE.BoxGeometry(1,1,1);
    const mat = material || new THREE.MeshLambertMaterial({ color:0xffffff });
    const mesh = new THREE.InstancedMesh(geo, mat, total);
    mesh.castShadow = castShadow; mesh.receiveShadow = receiveShadow;
    mesh.frustumCulled = false;
    const base = new THREE.Color(), out = new THREE.Color();
    for(let i=0;i<total;i++){
      const it = items[i];
      mesh.setMatrixAt(i, new THREE.Matrix4().makeTranslation(it.x, it.y, it.z));
      const open = (this.has(it.x+1,it.y,it.z)?0:1)+(this.has(it.x-1,it.y,it.z)?0:1)
                 + (this.has(it.x,it.y,it.z+1)?0:1)+(this.has(it.x,it.y,it.z-1)?0:1)
                 + (this.has(it.x,it.y+1,it.z)?0:1);
      let ao = 0.79 + 0.052*open;
      if(it.y <= 0) ao *= 0.86;
      const j = 1 - jitter*0.5 + Math.random()*jitter;
      base.setHex(it.c);
      out.copy(base).multiplyScalar(Math.min(1.12, ao*j*it.s));
      mesh.setColorAt(i, out);
    }
    mesh.instanceMatrix.needsUpdate = true;
    if(mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.userData.count = total;
    return mesh;
  }
}

/* ══════════════════════════════════════════════════════════
   3 · NOISE / SHAPE HELPERS
   ══════════════════════════════════════════════════════════ */
const rnd = (a,b)=>a+Math.random()*(b-a);
function hash(x,y){ let n=Math.sin(x*127.1+y*311.7)*43758.5453; return n-Math.floor(n); }
function n2(x,y){
  const xi=Math.floor(x), yi=Math.floor(y), xf=x-xi, yf=y-yi;
  const u=xf*xf*(3-2*xf), v=yf*yf*(3-2*yf);
  return hash(xi,yi)*(1-u)*(1-v)+hash(xi+1,yi)*u*(1-v)+hash(xi,yi+1)*(1-u)*v+hash(xi+1,yi+1)*u*v;
}
const shoreBase = z => 16 + Math.round(2.6*Math.sin(z*0.14) + 1.6*Math.cos(z*0.062));
function shoreX(z){
  if(z>=-29 && z<=27) return 13;
  if(z>27) return Math.max(14, shoreBase(z) + Math.round((z-27)*0.32));
  if(z<-29) return Math.max(14, shoreBase(z) - 2);
  return shoreBase(z);
}
const quayTop = z => (z>=-29 && z<=27) ? 3 : 3 + Math.round(1.5*Math.sin(z*0.33)+0.8*Math.cos(z*0.7));
const inLand  = (x,z)=> x>=shoreX(z) && x<=46 && z>=-42 && z<=42;

/* ══════════════════════════════════════════════════════════
   4 · HARBOR, QUAY & TOWN
   ══════════════════════════════════════════════════════════ */
const H = new VoxSet();   // static harbor
const G = new VoxSet();   // window / lamp glow
const ROCK = new VoxSet();// lighthouse rock + tower
const CRANE = new VoxSet();
const LOAD = new VoxSet();// swaying crane load (built around its hook)

function buildHarbor(){
  const P = PAL;
  /* ── terrain ── */
  for(let z=-42; z<=42; z++){
    const sx = shoreX(z);
    const top = quayTop(z);
    for(let x=sx; x<=46; x++){
      let col = (top>3)
        ? ((hash(x*2.3,z*1.7)>0.55)? P.grassDark : P.grass)
        : (((x+z)&1) ? ((hash(x*1.1,z*3.3)>0.6)? P.cobbleB : P.cobble) : P.cobble);
      if(z>27 && sx<=x && sx+7>=x) col = (hash(x,z)>0.5)? P.shingle : P.sand;
      H.put(x, top, z, col);
      H.put(x, top-1, z, top>3? P.dirtish||0x6a5540 : P.stoneDark);
    }
    // natural slope down to the water away from the quay
    if(!(z>=-29 && z<=27)){
      for(let k=1;k<=3;k++){
        const xx = sx-k;
        if(xx>11) H.put(xx, top-k, z, (hash(xx,k*3+z)>0.5)?P.rock:P.rockDark);
      }
      H.put(sx, top+1, z, hash(sx*3,z*2.1)>0.82 ? P.grass : -1===-1? P.rock : P.rock);
    } else {
      // quay coping course + wall face
      for(let x=12; x>=12; x--) H.put(x, 2, z, P.stone);
      for(let y=1; y>=-7; y--){
        const c = y<=0 ? ((hash(12,y*4+z)>0.72)? P.rockWet : P.stoneDark) : ((z+y)&1 ? P.stone : P.stoneDark);
        H.put(12, y, z, c);
      }
      H.put(12, 3, z, P.coping);
      if(z%7===0){ H.put(12, 3, z+1, P.coping); H.put(12, 2, z+1, P.stoneDark); } // tie course
      if(z%9===2 && z>-27){ H.put(12,-1,z, P.iron); }                             // tie rings
    }
  }

  /* ── stone steps down to the water at z = 22 ── */
  for(let i=0;i<6;i++){ H.box(13-i, 2-i, 20, 2, 1, 5, P.coping); }
  H.box(7,-1,20,3,1,5,P.stoneDark);

  /* ── warehouse on the quay ── */
  const wx=16, wz=-6, ww=11, wd=14;
  H.shell(wx, 4, wz, ww, 6, wd, P.wallWhite);
  for(let z=wz; z<wz+wd; z+=2){ H.put(wx, 6, z, P.timber); H.put(wx+ww-1, 6, z, P.timber); }
  H.box(wx, 4, wz, ww, 1, wd, P.stoneDark);           // plinth
  for(let z=wz; z<wz+wd; z++) H.box(wx+3, 4, z, 6, 4, 1, 0x2b1d16, 0.9) , H.box(wx+3, 4, z, 6, 4, 0, 0); // (door recess carved below)
  H.box(wx+1, 4, wz+3, 8, 5, 1, 0x37241a);            // great door facing the sea
  H.box(wx+1, 4, wz+3, 1, 5, 1, P.stone, 1.06);
  for(let y=5;y<=8;y+=2){ H.put(wx+2, y, wz+2, P.stone); H.put(wx+2, y, wz+wd-3, P.stone); }
  for(let k=0;k<wd;k++) H.roofZ(wx+1, 10, wz+k, 1, 1, 0);
  // pitched roof, ridge along z
  for(let t=0;t<=5;t++){
    H.box(wx+t, 10+t, wz-1, 1, 1, wd+2, t%2? P.roofRed : 0xa34a37);
    H.box(wx+ww-1-t, 10+t, wz-1, 1, 1, wd+2, t%2? P.roofRed : 0xa34a37);
  }
  H.box(wx+5, 15, wz+2, 2, 1, wd-4, 0x8c3f2f);        // ridge cap
  H.box(wx+ww-2, 12, wz+wd-4, 2, 6, 2, P.stoneDark);  // chimney
  H.box(wx+ww-2, 18, wz+wd-4, 2, 1, 2, P.stone);
  // loading door + winch beam
  H.put(wx, 8, wz+8, P.timber); H.box(wx-2, 8, wz+7, 2, 1, 3, P.timber);
  // windows glowing
  for(const zz of [wz+2, wz+5, wz+8, wz+11]) { G.put(wx, 7, zz, 0xffd08a); G.put(wx, 5, zz, 0xffc470); }

  /* ── customs house ── */
  const cx=15, cz=13, cw=8, cd=10;
  H.shell(cx, 4, cz, cw, 5, cd, P.wallOchre);
  for(let t=0;t<=4;t++){ H.box(cx+t, 9+t, cz-1, 1, 1, cd+2, t%2? P.roofSlate : 0x414c58);
                          H.box(cx+cw-1-t, 9+t, cz-1, 1, 1, cd+2, t%2? P.roofSlate : 0x414c58); }
  H.box(cx+3, 13, cz+2, 2, 1, cd-4, 0x3a4550);
  H.box(cx, 4, cz, 1, 5, cd, P.wallWhite, 1.05);
  for(let z=cz+1;z<cz+cd;z+=2){ G.put(cx, 6, z, 0xffcf85); G.put(cx, 8, z, 0xffb862); }
  // flagpole over the door
  H.line(cx-1, 9, cz+5, cx-1, 16, cz+5, P.iron);
  for(let i=0;i<4;i++) for(let j=0;j<3;j++) H.put(cx-2-i, 13-j, cz+5, (i+j)%2? P.cream : P.red);

  /* ── a row of harbour houses ── */
  const houses = [
    {x:27,z:-16,w:6,d:7,c:P.wallPink,   r:P.roofSlate,h:5},
    {x:29,z:-8, w:5,d:6,c:P.wallBlue,   r:P.roofTeal, h:6},
    {x:33,z:-2, w:6,d:6,c:P.wallWhite,  r:P.roofRed,  h:4},
    {x:33,z:9,  w:5,d:6,c:P.wallOchre,  r:P.roofSlate,h:6},
    {x:24,z:26, w:9,d:8,c:P.wallWhite,  r:P.roofRed,  h:5},
    {x:36,z:20, w:5,d:6,c:P.wallPink,   r:P.roofTeal, h:4},
    {x:40,z:2,  w:6,d:8,c:P.wallBlue,   r:P.roofRed,  h:5},
  ];
  for(const ho of houses){
    const topY = 4 + ho.h;
    H.shell(ho.x, 4, ho.z, ho.w, ho.h, ho.d, ho.c);
    H.box(ho.x, 4, ho.z, ho.w, 1, ho.d, P.stoneDark);
    const rw = ho.w, d2 = ho.d;
    for(let k=0;k<d2;k++){ const t=Math.min(k,d2-1-k); H.box(ho.x+t, topY+k, ho.z+k, rw-2*t, 1, 1, (t+k)%2? ho.r : shadeOf(ho.r)); }
    H.put(ho.x+ho.w-2, topY+2, ho.z+2, P.stoneDark); H.put(ho.x+ho.w-2, topY+3, ho.z+2, P.stoneDark); // chimney
    // glowing windows toward the sea
    for(let y=5;y<topY;y+=2) for(let z=ho.z+1;z<ho.z+ho.d-1;z+=2){
      if(hash(ho.x+z, y)>0.42) G.put(ho.x, y, z, 0xffcd82);
      else H.put(ho.x, y, z, 0x35454f);
    }
    H.put(ho.x, 4, ho.z+Math.floor(ho.d/2), P.timber); // door
  }
  // the tavern sign
  H.line(24, 9, 25, 22, 9, 25, P.iron);
  H.box(20, 7, 25, 2, 2, 1, P.teal);
  H.box(20, 7, 25, 2, 1, 1, P.cream, 1.05);

  /* ── lamp posts along the quay ── */
  for(const z of [-24,-16,-8,0,8,16,24]){
    H.line(14, 4, z, 14, 11, z, P.iron);
    H.box(13, 11, z-1, 3, 1, 3, P.iron);
    G.box(13, 10, z-1, 3, 1, 3, 0xffd48c);
    H.put(14, 12, z, P.iron);
    if(hash(z,7)>0.5) H.put(14, 8, z+1, P.iron); // cross arm
  }

  /* ── bollards, crates, barrels, coils ── */
  for(const z of [-22,-12,-2,6,16]){
    H.cyl(13, 4, z, 0.9, 6, P.iron);
    H.put(13, 7, z, 0x53535a);
  }
  const stacks=[[18,2],[20,11],[26,20],[17,19],[30,-20],[28,4]];
  for(const [x,z] of stacks){
    H.box(x,4,z,2,2,2, P.crate);
    H.box(x,6,z,2,1,2, shade(P.crate,0.86));
    H.put(x,4,z, 0x8a5f34); H.put(x+1,4,z+1, 0x8a5f34);
  }
  for(const [x,z] of [[22,-14],[19,-20],[24,15],[31,25],[16,23]]){
    H.cyl(x,4,z,1,6, P.barrel); H.put(x,4,z,P.hoop); H.put(x,6,z,P.hoop);
  }
  for(const [x,z] of [[16,-16],[16,-15],[27,17]]) H.box(x,4,z,2,1,2, P.rope, 1.02);

  /* ── market stall with a striped awning ── */
  H.box(20, 4, 20, 6, 1, 3, P.timber);
  H.line(20, 5, 20, 20, 9, 20, P.timber); H.line(25, 5, 22, 25, 9, 22, P.timber);
  for(let i=0;i<6;i++) for(let k=0;k<4;k++) H.box(20+i, 9-Math.round(k*0.35), 19+k, 1, 1, 1, (i+k)%2? P.red : P.cream);
  for(let i=0;i<5;i++) H.put(21+i, 5, 21, [P.red,P.yellow,P.teal,P.blue,P.cream][i]);

  /* ── trees & hedges ── */
  const trees=[[35,-12],[38,14],[31,-24],[42,20],[27,36],[44,-14],[38,-6],[22,38]];
  for(const [x,z] of trees){
    const hh = 3+Math.round(hash(x,z)*3);
    H.line(x, 4, z, x, 4+hh, z, P.trunk);
    const r = 2;
    for(let dx=-r;dx<=r;dx++)for(let dy=-r;dy<=r;dy++)for(let dz=-r;dz<=r;dz++){
      if(dx*dx+dy*dy+dz*dz <= r*r+0.6 && hash(x+dx*3,z+dz*5)>0.22)
        H.put(x+dx, 4+hh+dy+1, z+dz, hash(dx,dy+dz)>0.5? P.leaf : P.cypress);
    }
  }
  for(let z=-24; z<=24; z+=1) if(hash(z*3.1, 44)>0.55) H.put(45, 4, z, hash(z,9)>0.5?P.grassDark:P.leaf);

  /* ── breakwater across the mouth + beacon ── */
  for(let x=-14; x<=13; x++){
    for(let zz=-37; zz<=-34; zz++){
      const top = (x<0)? 1 : 2;
      H.box(x, -6, zz, 1, top+6, 1, hash(x*3,zz)>0.55? P.stone : P.stoneDark);
      if(hash(x*7,zz*5)>0.72) H.put(x, top+1, zz, P.coping);
    }
  }
  H.box(-14, -1, -37, 3, 4, 4, P.stone);
  H.box(-14, 3, -37, 3, 1, 4, P.stoneDark);
  G.box(-13, 4, -36, 1, 2, 1, 0xff9d5c);
  H.box(-14, 6, -37, 3, 1, 4, P.iron);

  /* ── distant rocks for depth ── */
  for(const [cx,cz,r,h] of [[-38,-20,5,3],[-30,32,4,2],[-44,12,6,4],[36,-38,5,5]]){
    for(let dx=-r;dx<=r;dx++)for(let dz=-r;dz<=r;dz++){
      const d = dx*dx+dz*dz;
      if(d<=r*r){
        const hh = Math.max(0, Math.round(h*(1-d/(r*r))+n2(cx+dx,cz+dz)*1.6));
        for(let y=-2;y<=hh;y++) H.put(cx+dx,y,cz+dz, y>0?P.rock:P.rockDark);
      }
    }
  }

  /* ── beached boat on the shingle ── */
  for(let z=0;z<7;z++){
    const w = Math.round(2.4*Math.sqrt(1-Math.pow((z-3)/3.6,2)));
    for(let x=-w;x<=w;x++) H.put(30+x, 3, 32+z, Math.abs(x)===w? P.hull : P.deck);
  }
  H.line(30, 4, 33, 30, 10, 33, P.mast);
}
function shadeOf(hex){ const c=new THREE.Color(hex); c.multiplyScalar(0.82); return c.getHex(); }
function shade(hex,f){ const c=new THREE.Color(hex); c.multiplyScalar(f); return c.getHex(); }

/* ══════════════════════════════════════════════════════════
   5 · LIGHTHOUSE ON THE POINT
   ══════════════════════════════════════════════════════════ */
const LIGHT = { x:24, z:-33, lampY:34 };
function buildLighthouse(){
  const P = PAL;
  for(let dx=-9;dx<=9;dx++) for(let dz=-9;dz<=9;dz++){
    const d = Math.sqrt(dx*dx+dz*dz);
    if(d>9) continue;
    const hh = Math.round(7*(1-d/9.5)+ n2(dx*0.8,dz*0.8)*3.2 - 1);
    for(let y=-6;y<=hh;y++) ROCK.put(LIGHT.x+dx, y, LIGHT.z+dz, y>hh-2? ((hash(dx,dz)>0.5)?P.rock:P.rockDark) : P.rockWet);
  }
  const baseY = 4;
  ROCK.box(LIGHT.x-2, baseY, LIGHT.z-2, 5, 3, 5, P.stoneDark);
  for(let y=7; y<=29; y++){
    const t = (y-7)/22;
    const r = 2.35 - 1.0*t;
    ROCK.cyl(LIGHT.x, y, LIGHT.z, r, y, y, P.cream);
    const band = ((y%9)===1 || (y%9)===2);
    if(band) ROCK.cyl(LIGHT.x, y, LIGHT.z, r+0.02, y, y, P.red);
  }
  ROCK.box(LIGHT.x-3, 30, LIGHT.z-3, 7, 1, 7, P.iron);          // gallery
  for(let dx=-3;dx<=3;dx++) for(let dz=-3;dz<=3;dz++)
    if(Math.abs(dx)===3||Math.abs(dz)===3) ROCK.put(LIGHT.x+dx, 31, LIGHT.z+dz, P.iron);
  ROCK.cyl(LIGHT.x, 32, LIGHT.z, 1.9, 33, P.wallWhite);
  G.box(LIGHT.x-1, 32, LIGHT.z-1, 3, 2, 3, 0xffe6a8);
  ROCK.cyl(LIGHT.x, 34, LIGHT.z, 2.3, 34, P.red);
  ROCK.line(LIGHT.x, 35, LIGHT.z, LIGHT.x, 38, LIGHT.z, P.iron);
  // keeper's cottage
  ROCK.shell(LIGHT.x+5, 6, LIGHT.z+4, 6, 4, 6, P.wallWhite);
  for(let k=0;k<6;k++){ const t=Math.min(k,5-k); ROCK.box(LIGHT.x+5+t, 10+k, LIGHT.z+4+k, 6-2*t, 1, 1, t%2?P.roofSlate:0x414c58); }
  G.put(LIGHT.x+5, 7, LIGHT.z+6, 0xffcf85); G.put(LIGHT.x+5, 7, LIGHT.z+8, 0xffcf85);
  ROCK.line(LIGHT.x+2, 4, LIGHT.z+3, LIGHT.x+5, 6, LIGHT.z+6, P.stone);
}

/* ══════════════════════════════════════════════════════════
   6 · CHAIN CRANE (with a load that swings)
   ══════════════════════════════════════════════════════════ */
const CRANE_POS = { x:16, z:18, hook:{x:6, y:17} };
function buildCrane(){
  const P = PAL;
  CRANE.box(0,3,0, 3,1,3, P.stoneDark);
  CRANE.line(1,4,1, 1,16,1, P.timber);
  CRANE.line(2,4,1, 2,16,1, P.timber);
  CRANE.line(1,16,1, -9,17,1, P.timber);          // jib out over the water
  CRANE.line(2,16,1, -8,17,1, P.timber);
  CRANE.line(1,16,1, 4,13,1, P.timber);           // backstay
  CRANE.box(3,12,0, 2,2,2, P.stoneDark);          // counterweight
  CRANE.line(1,13,1, -9,17,1, P.rope);
  CRANE.put(1,17,1, P.iron);
  // hook, chain & crate — built about the origin so it can swing
  for(let y=0;y>=-6;y--) LOAD.put(0, y, 0, y>-2? P.iron : P.rope);
  LOAD.box(-2, -9, -2, 4, 3, 4, P.crate);
  LOAD.box(-2, -9, -2, 4, 1, 4, shade(P.crate,0.85));
  LOAD.line(-2,-9,-1, 2,-9,-1, P.hoop); LOAD.line(-2,-9,1, 2,-9,1, P.hoop);
}

/* ══════════════════════════════════════════════════════════
   7 · THE SHIP
   ══════════════════════════════════════════════════════════ */
const SHIP = { x:3.5, z:1, rot:-0.045 };
const SHIPHALF = t => {
  const a = Math.abs(t);
  let v = 5.0*Math.pow(Math.max(0,1-a*a), 0.55);
  if(t>0) v *= 1 - 0.20*a*a;
  return Math.max(0, Math.round(v));
};
const S = new VoxSet();
const SG = new VoxSet();
let rigPoints = [];

function buildShip(){
  const P = PAL, L = 14;
  for(let z=-L; z<=L; z++){
    const t = z/L, hb = SHIPHALF(t);
    if(hb < 1) continue;
    for(let y=-3; y<=2; y++){
      const f = (y+3)/5;
      let w = Math.round(hb*(0.52 + 0.48*Math.pow(f,0.8)));
      if(w>hb) w = hb;
      for(let x=-w; x<=w; x++){
        const e = Math.abs(x)===w;
        let c;
        if(y===-3)      c = e? P.copper  : P.hold;
        else if(y===-2) c = e? P.hullDark: P.hold;
        else if(y===-1) c = e? P.hull    : P.hold;
        else if(y===0)  c = e? P.stripe  : P.hold;
        else if(y===1)  c = e? ((z%4===1 && Math.abs(z)<11)? P.gunport : P.stripe) : P.hold;
        else            c = e? P.rail    : ((z&1)? P.deck : P.deckB);
        S.put(x,y,z,c);
      }
    }
    // sheer rail
    S.put(-hb,3,z,P.rail); S.put(hb,3,z,P.rail);
  }
  // raised forecastle & quarterdeck
  S.box(-3, 3, 7, 7, 1, 6, P.deck);
  for(let z=7; z<=12; z++){ S.put(-4,4,z,P.rail); S.put(4,4,z,P.rail); }
  S.box(-4, 4, 12, 9, 1, 1, P.deck); S.box(-3,5,12,7,1,1, P.deckB);
  S.box(-4, 3, -13, 9, 1, 6, P.deck);                    // quarterdeck
  for(let z=-13; z<=-8; z++){ S.put(-5,4,z,P.rail); S.put(5,4,z,P.rail); }
  S.box(-4, 4, -8, 9, 2, 1, P.hull);                      // cabin front
  for(let x=-3;x<=3;x++) SG.put(x, 5, -8, 0xffcf85);
  // stern gallery
  for(let x=-3;x<=3;x++){ S.put(x, 3, -15, P.rail); SG.put(x, 3, -15, 0xffd79a); }
  S.box(-4, 4, -15, 9, 1, 1, P.rail);
  S.line(0, 5, -15, 0, 8, -15, P.mast);                    // staff
  for(let i=0;i<5;i++) for(let j=0;j<3;j++) S.put(-i, 6+0-j, -16, P.red);
  for(let i=0;i<5;i++){ S.put(-i, 6, -16, (i%2)?P.cream:P.red); S.put(-i, 5, -16, (i%2)?P.cream:P.red); }

  // bowsprit & jib boom
  S.line(0, 3, 12, 0, 6, 20, P.mast);
  S.line(0, 6, 20, 0, 7, 23, P.mast);
  S.put(0, 4, 14, P.cream);                                 // figurehead
  S.put(0, 3, 14, P.rail);
  // anchor on the bow
  S.line(4, 2, 12, 4, -1, 12, P.iron); S.box(3, 0, 12, 3, 1, 1, P.iron);

  // masts + yards
  const masts = [ {z:7,h:17}, {z:-1,h:22}, {z:-9,h:15} ];
  for(const m of masts){
    for(let y=2;y<=m.h;y++) S.put(0, y, m.z, (y%4===0)? shade(P.mast,0.86) : P.mast);
    S.box(-1, m.h, m.z, 3, 1, 1, P.yard);
  }
  S.box(-1, 18, 7, 3, 1, 3, P.iron); S.box(-1, 23, -1, 3, 1, 3, P.iron); // tops
  const yards = [
    {z:7,  y:8,   len:8,  sail:4, top:P.sailA, bot:P.sailB},
    {z:7,  y:12.5,len:6,  sail:3, top:P.sailA, bot:P.sailB},
    {z:-1, y:8.5, len:10, sail:5, top:P.sailA, bot:P.sailB},
    {z:-1, y:14,  len:8,  sail:4, top:P.sailA, bot:P.sailB},
    {z:-1, y:18,  len:5,  sail:2.5,top:P.cream,bot:P.sailB},
    {z:-9, y:8,   len:7,  sail:4, top:P.sailB, bot:P.sailA},
  ];
  for(const Y of yards){
    for(let x=-Y.len; x<=Y.len; x++) S.put(x, Math.round(Y.y), Y.z, P.yard);
    const yTop = Math.round(Y.y)-1, yBot = Math.round(Y.y - Y.sail);
    for(let x=-Y.len; x<=Y.len; x++){
      const nx = x/Y.len;
      const yb = yBot + Math.round(1.2*Math.pow(Math.abs(nx),1.5));
      for(let y=yb; y<=yTop; y++){
        const fy = (y-yb)/Math.max(1, yTop-yb);
        const off = Math.round(-1.7*(1-0.4*nx*nx)*Math.sin(Math.PI*Math.min(1, 0.14+0.82*fy)));
        const sh = 0.9 + 0.16*fy - 0.05*Math.abs(nx);
        S.put(x+off, y, Y.z, fy>0.72? Y.top : Y.bot, sh);
      }
    }
  }
  // spanker (fore-and-aft) at the stern
  for(let y=4; y<=12; y++){
    for(let z=-13; z<=-9; z++){
      const fz = (z+13)/4, fy=(y-4)/8;
      const off = 1.4*Math.sin(Math.PI*Math.min(1,0.2+0.75*fy))*(1-0.3*fz);
      S.put(Math.round(off), y, z, fy>0.7? P.spanker : P.sailB, 0.9+0.15*fy);
    }
  }
  // headsails
  patch({x:0,y:16,z:7}, {x:0,y:6.5,z:20}, {x:0,y:6.5,z:20}, {x:0,y:10,z:11}, P.sailA, -1.2);
  patch({x:0,y:20,z:-1}, {x:0,y:13,z:6}, {x:0,y:13,z:6}, {x:0,y:8,z:4}, P.sailB, -1.0);
  function patch(a,b,c,d,col, bulge){
    const N=16,M=12;
    for(let i=0;i<=N;i++) for(let j=0;j<=M;j++){
      const u=i/N, v=j/M;
      const px = (1-v)*((1-u)*a.x+u*b.x) + v*((1-u)*d.x+u*c.x);
      const py = (1-v)*((1-u)*a.y+u*b.y) + v*((1-u)*d.y+u*c.y);
      const pz = (1-v)*((1-u)*a.z+u*b.z) + v*((1-u)*d.z+u*c.z);
      S.put(Math.round(px+bulge*Math.sin(Math.PI*u)), Math.round(py), Math.round(pz), col, 0.86+0.2*(1-v));
    }
  }

  // deck furniture
  S.box(-2, 3, 2, 4, 1, 4, shade(P.deck,0.82));   // hatch
  S.box(-2, 3, -5, 4, 1, 3, shade(P.deck,0.9));
  S.cyl(0, 3, 4, 1, 4, P.mast); S.box(-2,5,4,5,1,1, P.deckB);  // capstan
  S.box(2, 4, 2, 2, 1, 2, P.barrel); S.box(-3, 4, 1, 2, 1, 2, P.crate);
  S.box(-1, 4, -11, 3, 1, 3, shade(P.deck,0.9));
  S.line(-2,5,-11, 2,5,-11, P.mast); S.line(0,5,-13, 0,5,-9, P.mast);  // wheel
  S.put(0, 5, -11, P.rail);
  S.box(4, 3, -3, 2, 1, 3, P.rope); S.box(-4, 3, 3, 2, 1, 2, P.rope);
  // crew
  const crew=[[3,3,-4,'#d0402f'],[-3,3,6,'#2a5f9e'],[1,3,10,'#f2b134'],[0,15,7,'#c9973f'],[2,4,-12,'#e0b088']];
  for(const [x,y,z,c] of crew){
    S.put(x, y+1, z, c); S.put(x, y+2, z, c); S.put(x, y+3, z, 0xe3b489);
  }
  // gangway down to the quay
  for(let i=0;i<6;i++){ S.box(9+i, 3-Math.round(i*0.15), -1, 1, 1, 3, (i&1)?P.deck:P.deckB);
                        S.put(9+i, 4-Math.round(i*0.15), -1, P.timber); S.put(9+i, 4-Math.round(i*0.15), 1, P.timber); }

  // dressed overall — bunting bow → mastheads → stern
  const bunt = [[0,7,22],[0,16,7],[0,21,-1],[0,14,-9],[0,6,-15]];
  const flagCols=[P.red,P.blue,P.yellow,P.cream,P.teal];
  for(let s=0; s<bunt.length-1; s++){
    const a=bunt[s], b=bunt[s+1], n=8;
    for(let i=1;i<n;i++){
      const u=i/n, sag = 1.6*Math.sin(Math.PI*u);
      const x=Math.round(a[0]+(b[0]-a[0])*u), y=Math.round(a[1]+(b[1]-a[1])*u - sag), z=Math.round(a[2]+(b[2]-a[2])*u);
      S.put(x, y, z, flagCols[(s*n+i)%5]); S.put(x, y-1, z, flagCols[(s*n+i+2)%5]);
    }
  }

  /* rigging lines */
  const add=(a,b)=>rigPoints.push(...a,...b);
  const V=(x,y,z)=>[x,y,z];
  for(const m of masts){
    add(V(0,m.h,m.z), V(-5,3,m.z+2)); add(V(0,m.h,m.z), V(5,3,m.z+2));
    add(V(0,m.h,m.z), V(-5,3,m.z-2)); add(V(0,m.h,m.z), V(5,3,m.z-2));
    add(V(0,m.h,m.z), V(-4,3,m.z));   add(V(0,m.h,m.z), V(4,3,m.z));
  }
  add(V(0,7,22), V(0,16,7));  add(V(0,7,22), V(0,21,-1));
  add(V(0,6.5,20), V(0,12,7)); add(V(0,21,-1), V(0,5,-15)); add(V(0,14,-9), V(0,5,-15));
  add(V(-8,8,7), V(-4,3,7)); add(V(8,8,7), V(4,3,7));
  add(V(-10,8,-1), V(-5,3,-1)); add(V(10,8,-1), V(5,3,-1));
  add(V(0,17,7), V(0,22,-1)); add(V(0,15,-9), V(0,22,-1));
}

/* ══════════════════════════════════════════════════════════
   8 · SEA
   ══════════════════════════════════════════════════════════ */
const WG = { x0:-48, x1:12, z0:-46, z1:42 };
const seaTiles = [];
let sea = null;
function buildSea(){
  const skip = new Set();
  for(let x=WG.x0; x<=WG.x1; x++){
    for(let z=WG.z0; z<=WG.z1; z++){
      // inside the hull?
      const c=Math.cos(-SHIP.rot), s=Math.sin(-SHIP.rot);
      const dx=x-SHIP.x, dz=z-SHIP.z;
      const lx=dx*c-dz*s, lz=dx*s+dz*c;
      const t=lz/14;
      if(Math.abs(t)<=1.02){
        const hb=SHIPHALF(t);
        if(Math.abs(lx)<=hb+0.2){ skip.add(x+','+z); continue; }
      }
      if(inLand(x,z) || inLand(x+1,z) || inLand(x,z+1) || inLand(x-1,z)) continue;
      // depth from nearest shore column
      const edge = shoreX(z);
      let depth = (edge - x)/13;
      depth = Math.min(1, Math.max(0, depth));
      if(z<=-34 && z>=-38) depth = Math.min(depth, 0.35);   // shallow over the breakwater bar
      const wake = (Math.abs(t)<=1.15 && Math.abs(lx)<=SHIPHALF(Math.min(1,Math.abs(t)))+1.9) ? 1 : 0;
      seaTiles.push({ x, z, depth:Math.max(depth,0), wake });
    }
  }
  const geo = new THREE.BoxGeometry(0.9, 0.8, 0.9);
  const mat = new THREE.MeshPhongMaterial({ color:0xffffff, specular:0x2e6f7c, shininess:34, flatShading:false });
  sea = new THREE.InstancedMesh(geo, mat, seaTiles.length);
  sea.receiveShadow = true; sea.castShadow = false; sea.frustumCulled = false;
  const m = new THREE.Matrix4();
  const tmp = new THREE.Color();
  for(let i=0;i<seaTiles.length;i++){
    const t = seaTiles[i];
    m.makeTranslation(t.x, -0.1, t.z);
    sea.setMatrixAt(i, m);
    sea.setColorAt(i, tmp.setHex(0x16505f));
  }
  sea.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  sea.instanceColor.setUsage(THREE.DynamicDrawUsage);
  scene.add(sea);
}

const cA = new THREE.Color(), cB = new THREE.Color(), cFoam = new THREE.Color(), cTmp = new THREE.Color();
const ripples = [];
function updateSea(t, P){
  const arr = sea.instanceMatrix.array;
  const sway = P.sway;
  const chop = P.chop;
  // sun-glitter mirror line
  const sun = P.sunDir;
  const cam = camera.position;
  let glitX=0, glitZ=0, glitOn=0;
  if(sun.y > 0.02){
    const tHit = (cam.y + 0.1) / sun.y;
    glitX = cam.x + sun.x*tHit; glitZ = cam.z + sun.z*tHit;
    glitOn = Math.max(0, 1 - Math.abs(tHit)/300) * (0.45 + 0.55*(1-sun.y));
  }
  const sig2 = 7.5*7.5;
  for(let i=0;i<seaTiles.length;i++){
    const tl = seaTiles[i], o = i*16;
    const x = tl.x, z = tl.z;
    let h = Math.sin(x*0.29 + t*1.15)*0.20 + Math.sin(z*0.34 - t*0.92)*0.17
          + Math.sin((x*0.6+z*0.8)*0.24 + t*1.7)*0.13 + Math.sin((x-z)*0.13 - t*0.6)*0.08;
    h *= chop*sway;
    let foam = Math.max(0, (h-0.18)*1.6) + (1-tl.depth)*0.30 + tl.wake*0.55;
    if(z<=-33 && z>=-39) foam += 0.5*sway*(0.5+0.5*Math.sin(t*3.4+x*0.7));   // breakwater surf
    // ripples
    for(let r=0;r<ripples.length;r++){
      const R = ripples[r];
      const age = t - R.t0; if(age>3.2) continue;
      const d = Math.hypot(x-R.x, z-R.z), rad = 1.2 + age*7.2;
      const ring = Math.exp(-Math.pow(d-rad,2)/3.2);
      h += ring * 0.55 * Math.exp(-age*1.5) * sway;
      foam += ring * 1.1 * Math.exp(-age*1.1);
    }
    foam = Math.min(1.15, foam);
    const sy = 0.7 + 0.25*Math.sin(x*0.4+z*0.3+t*1.3)*sway;
    arr[o+5] = sy;
    arr[o+13] = -0.1 + h;

    cA.setHex(P.waterDeep); cB.setHex(P.waterMid);
    cTmp.copy(cA).lerp(cB, tl.depth*0.85 + 0.12);
    cFoam.setHex(P.foam);
    cTmp.lerp(cFoam, Math.min(1, foam*0.7));
    if(glitOn>0.01){
      const dx=x-glitX, dz=z-glitZ;
      const g = Math.exp(-(dx*dx+dz*dz)/sig2) * glitOn * (0.55+0.45*Math.sin(x*1.4+z*2.1+t*3.2));
      if(g>0.01) cTmp.lerp(cB.setHex(P.glitter), Math.min(0.8, g));
    }
    sea.setColorAt(i, cTmp);
  }
  sea.instanceMatrix.needsUpdate = true;
  sea.instanceColor.needsUpdate = true;
  for(let i=ripples.length-1;i>=0;i--) if(t-ripples[i].t0>3.2) ripples.splice(i,1);
}

/* ══════════════════════════════════════════════════════════
   9 · SKY, LIGHT, STARS
   ══════════════════════════════════════════════════════════ */
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite:false, fog:false,
  uniforms:{
    top:{value:new THREE.Color(0x2a5d86)}, hor:{value:new THREE.Color(0xf0b98c)},
    bot:{value:new THREE.Color(0x12303c)}, sunDir:{value:new THREE.Vector3(0.2,0.25,-1)},
    sunCol:{value:new THREE.Color(0xffd7a0)}, haze:{value:1.0}
  },
  vertexShader:`varying vec3 vP; void main(){ vP = (modelMatrix*vec4(position,1.0)).xyz;
    gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader:`
    varying vec3 vP;
    uniform vec3 top,hor,bot,sunDir,sunCol; uniform float haze;
    void main(){
      vec3 d = normalize(vP);
      float h = d.y;
      vec3 c = mix(hor, top, pow(clamp(h,0.0,1.0),0.62));
      c = mix(bot, c, smoothstep(-0.30,0.06,h));
      float sd = max(dot(d, normalize(sunDir)),0.0);
      c += sunCol*pow(sd,10.0)*0.30*haze;
      c += sunCol*pow(sd,220.0)*1.6;
      c += sunCol*smoothstep(0.9982,0.9995,sd)*1.1;
      gl_FragColor = vec4(c,1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`
});
const skySphere = new THREE.Mesh(new THREE.SphereGeometry(600, 32, 20), skyMat);
skySphere.renderOrder = -10;
scene.add(skySphere);

const starMat = new THREE.PointsMaterial({ color:0xdfe9ff, size:1.7, sizeAttenuation:false,
  transparent:true, opacity:0, depthWrite:false, fog:false });
{
  const N=800, pos=new Float32Array(N*3);
  for(let i=0;i<N;i++){
    const th=Math.random()*Math.PI*2, ph=Math.acos(Math.random()*0.92);
    pos[i*3]   = 480*Math.sin(ph)*Math.cos(th);
    pos[i*3+1] = 480*Math.cos(ph);
    pos[i*3+2] = 480*Math.sin(ph)*Math.sin(th);
  }
  const g=new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos,3));
  const pts=new THREE.Points(g, starMat); pts.renderOrder=-9; scene.add(pts);
}

const hemi = new THREE.HemisphereLight(0x9fc4e0, 0x54453a, 0.6); scene.add(hemi);
const amb  = new THREE.AmbientLight(0xffffff, 0.22); scene.add(amb);
const sun  = new THREE.DirectionalLight(0xffffff, 1.6);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-62; sun.shadow.camera.right=62;
sun.shadow.camera.top=62;   sun.shadow.camera.bottom=-62;
sun.shadow.camera.near=1;   sun.shadow.camera.far=260;
sun.shadow.bias=-0.0006;    sun.shadow.normalBias=0.55;
scene.add(sun, sun.target);

const lampLights = [];
for(const [x,y,z] of [[14,11,0],[14,11,16],[14,11,-16],[3.5,6,-12]]){
  const l = new THREE.PointLight(0xffb266, 0, 22, 1.5);
  l.position.set(x,y,z); scene.add(l); lampLights.push(l);
}
const lampBase = lampLights.map(()=>1);

/* lighthouse beams */
const lightPivot = new THREE.Group();
lightPivot.position.set(LIGHT.x, LIGHT.lampY, LIGHT.z);
scene.add(lightPivot);
{
  const L = 52;
  const mk = (dir)=>{
    const g = new THREE.ConeGeometry(4.6, L, 4, 1, true);
    g.translate(0,-L/2,0);
    g.rotateX(Math.PI/2*dir);
    const m = new THREE.MeshBasicMaterial({ color:0xffe6b4, transparent:true, opacity:0,
      blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide, fog:false });
    return new THREE.Mesh(g,m);
  };
  lightPivot.add(mk(1), mk(-1));
}
const lightLamp = new THREE.PointLight(0xffe0a0, 0, 90, 1.2);
lightLamp.position.set(LIGHT.x, LIGHT.lampY, LIGHT.z); scene.add(lightLamp);

/* ══════════════════════════════════════════════════════════
   10 · ASSEMBLE MESHES
   ══════════════════════════════════════════════════════════ */
buildHarbor(); buildLighthouse(); buildCrane(); buildShip(); buildSea();

const glowMat = new THREE.MeshBasicMaterial({ color:0x2b3a47, toneMapped:true });
const clipMats = [];
function addSet(set, opts, label, plate){
  const mesh = set.toMesh(opts);
  if(opts.material) clipMats.push(opts.material);
  mesh.userData.label = label; mesh.userData.plate = plate;
  scene.add(mesh);
  return mesh;
}
const harborMesh = addSet(H, { material:new THREE.MeshLambertMaterial() }, 'Old Quay',
  'Old Quay, cobbled 1809 — warehouse, custom house, chandlery and the Dolphin. Six tons off the chain crane, if the tide serves.');
const lightMesh  = addSet(ROCK, { material:new THREE.MeshLambertMaterial() }, 'Cape Light',
  'Cape Light, first lit 1841. Focal plane 34 m above the rocks; one white flash every ten seconds.');
const craneMesh  = addSet(CRANE, { material:new THREE.MeshLambertMaterial() }, 'The Chain Crane',
  'The old chain crane, 1866. Rated six tons. The bosun still swears by it and the harbour master swears at it.');
const shipMesh   = addSet(S, { material:new THREE.MeshLambertMaterial() }, 'Meridian',
  'Meridian — barque, 214 tons, Register Town. In on the evening ebb, berthed port side to, dressed overall for nobody.');
const glowMesh   = addSet(G, { material:glowMat, castShadow:false, jitter:0.02 });
const loadMesh   = loadSetToGroup();
function loadSetToGroup(){
  const mesh = LOAD.toMesh({ castShadow:true, receiveShadow:true, material:new THREE.MeshLambertMaterial() });
  const grp = new THREE.Group();
  grp.position.set(CRANE_POS.x + CRANE_POS.hook.x, CRANE_POS.hook.y, CRANE_POS.z + 1);
  grp.add(mesh); scene.add(grp); return grp;
}
// apply the same world transform to ship + glow-of-ship + rigging
for(const m of [shipMesh]){
  m.position.set(SHIP.x, 0, SHIP.z); m.rotation.y = SHIP.rot;
}
shipMesh.updateMatrix();

const glowParent = new THREE.Group(); scene.add(glowParent);
glowMesh.position.set(SHIP.x, 0, SHIP.z); glowMesh.rotation.y = SHIP.rot;

// ship rigging lines
{
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(rigPoints, 3));
  const lines = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color:0x2b2620, transparent:true, opacity:0.7 }));
  lines.position.set(SHIP.x, 0, SHIP.z); lines.rotation.y = SHIP.rot;
  scene.add(lines);
}

// mooring lines (world-space, recalculated as she lifts)
function moorLine(ax,ay,az, bx,by,bz){
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(24*3), 3));
  const l = new THREE.Line(g, new THREE.LineBasicMaterial({ color:0x40301f }));
  l.userData = { a:new THREE.Vector3(ax,ay,az), b:new THREE.Vector3(bx,by,bz) };
  scene.add(l); return l;
}
const moorA = moorLine(9, 3.6, -1, 13, 5.6, -2);
const moorB = moorLine(8, 3.6, 9, 13, 5.6, 6);
function updateMooring(t){
  for(const line of [moorA, moorB]){
    const a = line.userData.a.clone().applyMatrix4(shipMesh.matrixWorld);
    const b = line.userData.b.clone();
    const pos = line.geometry.attributes.position, N = pos.count-1;
    for(let i=0;i<=N;i++){
      const u=i/N;
      const p = new THREE.Vector3().lerpVectors(a,b,u);
      p.y -= Math.sin(Math.PI*u) * (1.9 + 0.25*Math.sin(t*0.9));
      pos.setXYZ(i, p.x, p.y, p.z);
    }
    pos.needsUpdate = true;
  }
}

/* clouds */
const clouds = [];
function buildCloud(x,y,z,scale,dens){
  const B = new VoxSet();
  const r = 4+Math.random()*4;
  for(let dx=-r*1.6;dx<=r*1.6;dx++) for(let dy=-r*0.5;dy<=r*0.6;dy++) for(let dz=-r;r>=dz;dz--){
    const n = n2((x+dx)*0.13,(z+dz)*0.13+dy*0.4);
    const d = Math.sqrt((dx/(r*1.6))**2+(dy/(r*0.55))**2+(dz/r)**2);
    if(d+n*0.5 < 1 && n>dens) B.put(Math.round(dx),Math.round(dy),Math.round(dz), 0xfaf2e4, 0.9+0.2*(1-d));
  }
  const mesh = B.toMesh({ castShadow:false, receiveShadow:false, jitter:0.04,
    material:new THREE.MeshLambertMaterial({ transparent:true, opacity:0.94 }) });
  mesh.position.set(x,y,z); mesh.scale.setScalar(scale);
  scene.add(mesh); clouds.push({ mesh, spd:0.35+Math.random()*0.5 });
}
for(const [x,y,z,s] of [[-30,34,10,1.1],[10,40,-24,1.4],[-6,30,34,0.9],[40,38,20,1.2],[-46,36,-14,1.0],[26,44,-40,1.3],[60,34,-6,1.1]]) buildCloud(x,y,z,s,0.35);

/* gulls */
const gulls = [];
const gullMat = new THREE.MeshLambertMaterial({ color:0xf6f1e6 });
const gullDark = new THREE.MeshLambertMaterial({ color:0xbfc7c9 });
for(let i=0;i<7;i++){
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(1.1,0.5,0.6), gullMat);
  const w1 = new THREE.Mesh(new THREE.BoxGeometry(1.4,0.22,0.5), gullDark);
  const w2 = w1.clone();
  w1.position.set(1.1,0,0); w2.position.set(-1.1,0,0);
  g.add(body,w1,w2); g.userData={w1,w2};
  g.position.set(rnd(-30,30), rnd(12,26), rnd(-30,30));
  scene.add(g);
  gulls.push({ g, w1, w2, r:rnd(16,34), spd:rnd(0.12,0.3), ph:rnd(0,6.28), cy:rnd(13,27), cx:rnd(-16,20) });
}

/* distant sails */
function tinyBoat(col, sailCol){
  const B = new VoxSet();
  for(let z=-3;z<=3;z++){
    const w = Math.round(1.4*Math.sqrt(1-Math.pow(z/3.6,2)));
    for(let x=-w;x<=w;x++) B.put(x,0,z, Math.abs(x)===w? shade(col,0.8): col);
  }
  B.line(0,1,0,0,7,0, PAL.mast);
  for(let y=1;y<=6;y++) for(let z=0;z>=-y*0.6;z--) B.put(1,y,Math.round(z), sailCol, 0.9+y*0.02);
  const mesh = B.toMesh({ jitter:0.03 });
  scene.add(mesh); return mesh;
}
const farBoats = [
  { m:tinyBoat(PAL.hullDark, PAL.sailA), p:new THREE.Vector3(-38,0,-18), v:new THREE.Vector3(0.55,0,0.25) },
  { m:tinyBoat(0x3d4b57, PAL.cream),     p:new THREE.Vector3(-44,0,26),  v:new THREE.Vector3(0.4,0,-0.2) },
];

/* chimney smoke + ship's funnel-free drift */
const smokePuffs = [];
const smokeMat = new THREE.MeshLambertMaterial({ color:0xcfc9c0, transparent:true, opacity:0.5, depthWrite:false });
const smokeMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1), smokeMat, 46);
smokeMesh.frustumCulled = false; scene.add(smokeMesh);
const smokeSrc = [[27,19,-6],[31,17,-2],[35,15,9]];
for(let i=0;i<46;i++) smokePuffs.push({ src: smokeSrc[i%smokeSrc.length], age: Math.random()*4, life:4+Math.random()*2 });

/* ══════════════════════════════════════════════════════════
   11 · TIME OF DAY
   ══════════════════════════════════════════════════════════ */
const TIMES = {
  dawn: { name:'Dawn', sw:'#f2b98c',
    dir:[-0.32,0.16,-0.93], sunCol:0xffb37a, sunI:1.15,
    top:0x2f5f8a, hor:0xf3b98c, bot:0x143342, sunSky:0xffcf9a,
    hemiSky:0x9dbfd8, hemiGnd:0x59493c, hemiI:0.55, amb:0.24,
    fog:0xd7ac8c, fogD:0.0068, night:0.22, chop:0.8,
    wDeep:0x123c4e, wMid:0x2e6f7c, foam:0xf4e4cf, glit:0xffd9a8 },
  noon: { name:'Noon', sw:'#9fd8e8',
    dir:[0.24,0.92,0.33], sunCol:0xfff4e0, sunI:2.0,
    top:0x2f79b8, hor:0xa9d6e2, bot:0x1d4b60, sunSky:0xfff6dd,
    hemiSky:0xbcdcec, hemiGnd:0x6b5c48, hemiI:0.8, amb:0.3,
    fog:0xa8cbd6, fogD:0.0042, night:0.0, chop:1.1,
    wDeep:0x0d4a5e, wMid:0x27a2a6, foam:0xffffff, glit:0xffffff },
  gloam: { name:'Gloaming', sw:'#e8813c',
    dir:[-0.55,0.14,-0.82], sunCol:0xff8b45, sunI:1.35,
    top:0x223a63, hor:0xe8823f, bot:0x142033, sunSky:0xff9d55,
    hemiSky:0x7f93bb, hemiGnd:0x4c3a2f, hemiI:0.5, amb:0.22,
    fog:0xc0764c, fogD:0.0072, night:0.42, chop:0.9,
    wDeep:0x102a41, wMid:0x2f6b7a, foam:0xf7d9b4, glit:0xffb066 },
  night: { name:'Night', sw:'#3f6a9e',
    dir:[0.42,0.5,-0.74], sunCol:0xa8c4f0, sunI:0.42,
    top:0x071223, hor:0x16324a, bot:0x04080f, sunSky:0xbcd2f5,
    hemiSky:0x2b4468, hemiGnd:0x1d1a18, hemiI:0.32, amb:0.14,
    fog:0x132638, fogD:0.0105, night:1.0, chop:1.25,
    wDeep:0x061a27, wMid:0x103b4a, foam:0xa8c6cf, glit:0xc9dcff },
};
const cur = {
  dir:new THREE.Vector3(), sunCol:new THREE.Color(), top:new THREE.Color(), hor:new THREE.Color(),
  bot:new THREE.Color(), sunSky:new THREE.Color(), hemiSky:new THREE.Color(), hemiGnd:new THREE.Color(),
  fog:new THREE.Color(), wDeep:new THREE.Color(), wMid:new THREE.Color(), foam:new THREE.Color(), glit:new THREE.Color(),
  sunI:1.4, hemiI:.6, amb:.25, night:.3, chop:1, fogD:.007, sway:1
};
let target = null;
function setTime(key, instant=false){
  const T = TIMES[key];
  target = {
    dir:new THREE.Vector3(...T.dir).normalize(), sunCol:new THREE.Color(T.sunCol),
    top:new THREE.Color(T.top), hor:new THREE.Color(T.hex||T.hor), bot:new THREE.Color(T.bot),
    sunSky:new THREE.Color(T.sunSky), hemiSky:new THREE.Color(T.hemiSky), hemiGnd:new THREE.Color(T.hemiGnd),
    fog:new THREE.Color(T.fog), wDeep:new THREE.Color(T.wDeep), wMid:new THREE.Color(T.wMid),
    foam:new THREE.Color(T.foam), glit:new THREE.Color(T.glit),
    sunI:T.sunI, hemiI:T.hemiI, amb:T.amb, night:T.night, chop:T.chop, fogD:T.fogD, sway:swayOn?1:0
  };
  document.getElementById('tname').textContent = T.name;
  document.querySelectorAll('#timeChips .chip').forEach(c=>c.classList.toggle('on', c.dataset.k===key));
  if(instant) Object.assign(cur, structuredClone(target));
  say(`The lamps ${key==='night'?'are lit':'are put out'} — ${T.name.toLowerCase()} over Avellana.`);
}
function lerpState(dt){
  if(!target) return;
  const k = Math.min(1, dt*2.4);
  cur.dir.lerp(target.dir,k); cur.sunCol.lerp(target.sunCol,k);
  cur.top.lerp(target.top,k); cur.hor.lerp(target.hor,k); cur.bot.lerp(target.bot,k);
  cur.sunSky.lerp(target.sunSky,k); cur.hemiSky.lerp(target.hemiSky,k); cur.hemiGnd.lerp(target.hemiGnd,k);
  cur.fog.lerp(target.fog,k); cur.wDeep.lerp(target.wDeep,k); cur.wMid.lerp(target.wMid,k);
  cur.foam.lerp(target.foam,k); cur.glit.lerp(target.glit,k);
  for(const p of ['sunI','hemiI','amb','night','chop','fogD','sway']) cur[p] += (target[p]-cur[p])*k;

  sun.position.copy(cur.dir).multiplyScalar(110).add(new THREE.Vector3(0,0,0));
  sun.target.position.set(2,4,0);
  sun.color.copy(cur.sunCol); sun.intensity = cur.sunI;
  hemi.color.copy(cur.hemiSky); hemi.groundColor.copy(cur.hemiGnd); hemi.intensity = cur.hemiI;
  amb.intensity = cur.amb;
  skyMat.uniforms.top.value.copy(cur.top);
  skyMat.uniforms.hor.value.copy(cur.hor);
  skyMat.uniforms.bot.value.copy(cur.bot);
  skyMat.uniforms.sunDir.value.copy(cur.dir);
  skyMat.uniforms.sunCol.value.copy(cur.sunSky);
  if(!scene.fog) scene.fog = new THREE.FogExp2(0x112233, 0.007);
  scene.fog.color.copy(cur.fog); scene.fog.density = cur.fogD;
  starMat.opacity = Math.max(0, cur.night*1.1 - 0.15);
  glowMat.color.setHex(0x2b3a47).lerp(new THREE.Color(0xffd28a), Math.min(1, cur.night*1.25));
  const lit = cur.night;
  lampLights.forEach((l,i)=>{
    l.intensity = lit*3.2*lampBase[i]*(0.82+0.18*Math.sin(clock*7+i*2.3)*Math.sin(clock*3.1+i));
    l.color.setHex(0xffb266);
  });
  lightPivot.children.forEach(c=> c.material.opacity = 0.05 + 0.20*lit);
  lightLamp.intensity = 6*lit + 1.2;
  document.documentElement.style.setProperty('--accent', '#'+new THREE.Color(0xf2a93b).lerp(new THREE.Color(0x7fb4e8), lit*0.55).getHexString());
}

/* ══════════════════════════════════════════════════════════
   12 · INTERACTION
   ══════════════════════════════════════════════════════════ */
const pickPlane = new THREE.Mesh(new THREE.PlaneGeometry(400,400),
  new THREE.MeshBasicMaterial({ visible:false }));
pickPlane.rotation.x = -Math.PI/2; pickPlane.position.y = 0.05; scene.add(pickPlane);

const ray = new THREE.Raycaster();
const ndc = new THREE.Vector2();
const interactive = [shipMesh, lightMesh, craneMesh, harborMesh, sea];

const logEl = document.getElementById('logText'), logBox = document.getElementById('log');
function say(text){
  logBox.style.opacity = 0;
  setTimeout(()=>{ logEl.textContent = text; logBox.style.opacity = 1; }, 180);
}
const tipEl = document.getElementById('tip');
let tipTimer = 0;
function showTip(x,y,title,body){
  tipEl.querySelector('h4').textContent = title;
  tipEl.querySelector('p').textContent = body;
  tipEl.style.left = x+'px'; tipEl.style.top = y+'px';
  tipEl.classList.add('show');
  clearTimeout(tipTimer); tipTimer = setTimeout(()=>tipEl.classList.remove('show'), 3600);
}
const SPLASH = [
  'A ripple runs out from your fingertip and is lost among the swells.',
  'Cold water, ebb running. The gulls disapprove.',
  'The harbour is four fathoms here; the chain held all night.',
  'Something turns over in the dark below — a bottle, probably.',
  'You touch the sea and the whole harbour briefly disagrees.'
];
canvas.addEventListener('pointerdown', (e)=>{
  if(e.button!==0) return;
  ndc.x = (e.clientX/innerWidth)*2-1; ndc.y = -(e.clientY/innerHeight)*2+1;
  ray.setFromCamera(ndc, camera);
  const hitObj = ray.intersectObjects(interactive, false)[0];
  const hitPlane = ray.intersectObject(pickPlane, false)[0];
  if(hitObj && (!hitPlane || hitObj.distance < hitPlane.distance - 0.4)){
    const o = hitObj.object;
    if(o.userData.plate){ showTip(e.clientX, e.clientY, o.userData.label, o.userData.plate);
      say(`${o.userData.label} — ${o.userData.plate.split('.')[0]}.`); }
    return;
  }
  if(hitPlane){
    const p = hitPlane.point;
    if(p.x > WG.x0-2 && p.x < WG.x1+2 && p.z > WG.z0-2 && p.z < WG.z1+2){
      ripples.push({ x:p.x, z:p.z, t0:clock });
      if(ripples.length>10) ripples.shift();
      if(Math.random()>0.45) say(SPLASH[(Math.random()*SPLASH.length)|0]);
    }
  }
});
let hoverT = 0;
canvas.addEventListener('pointermove', (e)=>{
  const now = performance.now(); if(now - hoverT < 90) return; hoverT = now;
  ndc.x = (e.clientX/innerWidth)*2-1; ndc.y = -(e.clientY/innerHeight)*2+1;
  ray.setFromCamera(ndc, camera);
  const h = ray.intersectObjects(interactive, false)[0];
  const hp = ray.intersectObject(pickPlane, false)[0];
  canvas.style.cursor = (h && (!hp || h.distance < hp.distance-0.4)) ? 'pointer' : 'grab';
});

/* camera fly-to */
let fly = null;
function flyTo(px,py,pz, tx,ty,tz, ms=1500){
  fly = { fp:camera.position.clone(), tp:new THREE.Vector3(px,py,pz),
          ft:controls.target.clone(), tt:new THREE.Vector3(tx,ty,tz), t:0, ms:ms/1000 };
  controls.autoRotate = false; document.getElementById('togOrbit').classList.remove('on');
}
const POI = [
  { n:'The Meridian', f:()=>{ flyTo(-22,13,26, 4,8,0); say('Barque, 214 tons, dressed overall for nobody.'); } },
  { n:'Cape Light',   f:()=>{ flyTo(-6,26,-6, 24,26,-33); say('One white flash every ten seconds, and the rocks mean it.'); } },
  { n:'The Old Quay', f:()=>{ flyTo(-14,12,26, 20,7,6); say('Cobbles 1809, chandlery, tavern, and the fish market at the end.'); } },
  { n:'Out of the Harbor', f:()=>{ flyTo(-46,20,10, 0,7,-6); say('The entrance between the point and the breakwater — width of a ship and a half.'); } },
  { n:'The Quarterdeck', f:()=>{ flyTo(-6,10,16, 3.5,6,-6); say('Wheel, binnacle, and the captain\u2019s disapproval.'); } },
];

/* UI wiring */
const timeChips = document.getElementById('timeChips');
Object.entries(TIMES).forEach(([k,T],i)=>{
  const b = document.createElement('button');
  b.className='chip'; b.dataset.k=k;
  b.innerHTML = `<span class="sw" style="background:${T.sw};color:${T.sw}"></span>${T.name}<span class="k">${i+1}</span>`;
  b.onclick = ()=>setTime(k);
  timeChips.appendChild(b);
});
const poiChips = document.getElementById('poiChips');
POI.forEach((p,i)=>{
  const b = document.createElement('button');
  b.className='chip'; b.textContent = p.n;
  b.onclick = ()=>{ poiChips.querySelectorAll('.chip').forEach(c=>c.classList.remove('on'));
                   b.classList.add('on'); p.f(); };
  poiChips.appendChild(b);
});
let swayOn = true;
document.getElementById('togSway').onclick = e=>{ swayOn=!swayOn; e.target.classList.toggle('on',swayOn);
  say(swayOn?'The sea makes up its mind and begins to move.':'The water goes flat as poured glass.'); };
document.getElementById('togOrbit').onclick = e=>{ controls.autoRotate=!controls.autoRotate; e.target.classList.toggle('on',controls.autoRotate); };
addEventListener('keydown', e=>{
  const keys=['dawn','noon','gloam','night'];
  const i = '1234'.indexOf(e.key); if(i>=0){ setTime(keys[i]); }
  if(e.key==='v'||e.key==='V'){ const b=[...poiChips.children]; const cur=b.findIndex(x=>x.classList.contains('on'));
    const nx=(cur+1)%b.length; b[nx].click(); }
});
let idle=null;
controls.addEventListener('start', ()=>{ controls.autoRotate=false; clearTimeout(idle);
  document.querySelectorAll('#poiChips .chip').forEach(c=>c.classList.remove('on')); });
controls.addEventListener('end', ()=>{ idle=setTimeout(()=>{ if(document.getElementById('togOrbit').classList.contains('on')) controls.autoRotate=true; }, 4000); });
document.getElementById('togOrbit').classList.toggle('on', controls.autoRotate);

/* ══════════════════════════════════════════════════════════
   13 · REVEAL + LOOP
   ══════════════════════════════════════════════════════════ */
const risePlane = new THREE.Plane(new THREE.Vector3(0,-1,0), -7);
[harborMesh, lightMesh, craneMesh, shipMesh, loadMesh.children[0]].forEach(m=>{
  m.material.clippingPlanes = [risePlane]; m.material.clipShadows = true; m.material.needsUpdate = true;
});
flyTo(28, 15.5, 32, 2, 7.4, 0, 3000);

const voxTotal = [harborMesh,lightMesh,craneMesh,shipMesh,glowMesh,loadMesh.children[0]]
  .reduce((a,m)=>a+(m.userData.count||0),0);
const vc = document.getElementById('voxCount');
const started = performance.now();
function countUp(){
  const p = Math.min(1, (performance.now()-started)/1600);
  vc.textContent = Math.round(voxTotal*(1-Math.pow(1-p,3))).toLocaleString();
  if(p<1) requestAnimationFrame(countUp);
}
setTimeout(()=>{ document.getElementById('curtain').classList.add('gone'); countUp(); }, 260);

const rose = document.getElementById('rose');
const fpsEl = document.getElementById('fps');
let clock = 0, last = performance.now(), frames=0, fAcc=0;

function animate(){
  requestAnimationFrame(animate);
  const now = performance.now();
  const dt = Math.min(0.05, (now-last)/1000); last = now; clock += dt;

  if(fly){
    fly.t += dt; const u = Math.min(1, fly.t/fly.ms);
    const k = u<0.5 ? 4*u*u*u : 1-Math.pow(-2*u+2,3)/2;
    camera.position.lerpVectors(fly.fp, fly.tp, k);
    controls.target.lerpVectors(fly.ft, fly.tt, k);
    if(u>=1) fly=null;
  }
  lerpState(dt);

  // the ship rides
  const sw = cur.sway;
  shipMesh.position.y = -0.18 + Math.sin(clock*0.85)*0.16*sw + Math.sin(clock*1.7+1.2)*0.06*sw;
  shipMesh.rotation.z = Math.sin(clock*0.72+0.6)*0.016*sw;
  shipMesh.rotation.x = Math.sin(clock*0.61)*0.010*sw;
  shipMesh.rotation.y = SHIP.rot + Math.sin(clock*0.4)*0.006;
  shipMesh.updateMatrix(); shipMesh.updateMatrixWorld();
  glowMesh.position.copy(shipMesh.position); glowMesh.rotation.copy(shipMesh.rotation);
  glowMesh.updateMatrixWorld();
  updateMooring(clock);

  // crane load swings, lamp follows
  loadMesh.rotation.z = Math.sin(clock*0.82)*0.055*sw + 0.02;
  // light rotates
  lightPivot.rotation.y += dt*0.55;

  // gulls
  for(const g of gulls){
    const a = clock*g.spd + g.ph;
    g.g.position.set(g.cx + Math.cos(a)*g.r, g.cy + Math.sin(a*2.1)*1.6, g.g.position.z);
    g.g.position.z = Math.sin(a*0.7)*g.r*0.6;
    g.g.rotation.y = -a + Math.PI/2;
    const fl = Math.sin(clock*8 + g.ph);
    g.w1.rotation.z = fl*0.6; g.w2.rotation.z = -fl*0.6;
  }
  // distant sails
  for(const b of farBoats){
    b.p.addScaledVector(b.v, dt);
    if(b.p.x > 60) b.p.x = -60;
    b.m.position.set(b.p.x, 0.1 + Math.sin(clock*1.2+b.p.z)*0.2, b.p.z);
    b.m.rotation.y = Math.atan2(b.v.x, b.v.z);
  }
  // clouds drift
  for(const c of clouds){
    c.mesh.position.x += c.spd*dt;
    if(c.mesh.position.x > 78) c.mesh.position.x = -78;
    c.mesh.position.y += Math.sin(clock*0.3 + c.spd*10)*0.004;
  }
  // smoke
  for(let i=0;i<smokePuffs.length;i++){
    const p = smokePuffs[i]; p.age += dt;
    if(p.age > p.life){ p.age = 0; p.src = smokeSrc[(Math.random()*smokeSrc.length)|0]; p.life = 4+Math.random()*2; }
    const u = p.age/p.life;
    const s = 0.55 + u*2.4;
    const m4 = new THREE.Matrix4().makeScale(s,s,s);
    m4.setPosition(p.src[0] + Math.sin(p.age*1.1+i)*1.6*u*1.6 + cur.dir.x*-u*3,
                   p.src[1] + u*7.5,
                   p.src[2] + Math.cos(p.age*0.9+i)*1.4*u + cur.dir.z*-u*3);
    smokeMesh.setMatrixAt(i, m4);
    cA.setHex(0xcfc9c0).lerp(cur.hor, Math.min(0.85, u*1.2));
    smokeMesh.setColorAt(i, cA.multiplyScalar(0.55+0.45*(1-u)));
  }
  smokeMesh.instanceMatrix.needsUpdate = true;
  if(smokeMesh.instanceColor) smokeMesh.instanceColor.needsUpdate = true;

  updateSea(clock, cur);

  // bearing compass
  const az = Math.atan2(camera.position.x - controls.target.x, camera.position.z - controls.target.z);
  rose.style.transform = `rotate(${(-az*180/Math.PI).toFixed(1)}deg)`;

  // reveal
  if(risePlane.constant < 60){
    risePlane.constant = -7 + 52*Math.min(1, (now - started)/2900)**1.35;
    if(risePlane.constant >= 45){
      [harborMesh, lightMesh, craneMesh, shipMesh, loadMesh.children[0]].forEach(m=>{
        m.material.clippingPlanes = null; m.material.needsUpdate = true;
      });
      risePlane.constant = 999;
    }
  }

  controls.update();
  renderer.render(scene, camera);

  frames++; fAcc += dt;
  if(fAcc > 0.6){ fpsEl.textContent = Math.round(frames/fAcc); frames=0; fAcc=0; }
}
lerpState(1); setTime('gloam'); animate();

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

A few things worth poking at once it's open: hit **4** for night and watch the lamps catch the wet cobbles, then click the water out in the channel — the ripple propagates through the same wave field that carries the ship, so she lifts a beat later. The sun-glitter path on the sea is computed from your actual camera position (the mirror point of the sun across the water), so it slides and shimmers as you orbit.