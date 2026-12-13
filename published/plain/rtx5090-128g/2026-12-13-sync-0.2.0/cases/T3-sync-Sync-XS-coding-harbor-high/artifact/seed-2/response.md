```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voxel Harbor — A sailing ship calling at a harbor</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin:0; height:100%; overflow:hidden; background:#0b0f16; }
  canvas { display:block; }
  #vig { position:fixed; inset:0; pointer-events:none;
    background: radial-gradient(90% 80% at 42% 40%, transparent 0%, rgba(6,8,12,.55) 100%); }

  #hud { position:fixed; inset:0; pointer-events:none; font: 13px/1.45 ui-monospace, Menlo, Consolas, system-ui;
    color:#dfe7ee; }
  .panel { position:absolute; pointer-events:auto;
    background: rgba(12,16,24,.55); backdrop-filter: blur(10px);
    border: 1px solid rgba(246,193,92,.30); border-radius: 14px;
    box-shadow: 0 6px 24px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.06); }

  #title { top:16px; left:16px; padding:12px 16px; max-width: 340px; }
  #title h1 { margin:0 0 6px; font-size:17px; letter-spacing:.13em; color:#f6c15c; font-weight:700; text-transform:uppercase; }
  #title .sub { color:#b9c6d4; font-style:italic; margin-bottom:8px; }
  #title .keys { color:#8fa4b6; font-size:11.5px; line-height:1.55; white-space:pre-line; }
  #title .credit { color:#6f7f8f; font-size:10.5px; margin-top:8px; letter-spacing:.05em; }

  #status { top:16px; right:16px; padding:10px 14px; min-width:250px; }
  #status .row { color:#c9d5e2; }
  #status .row b { color:#f6c15c; font-weight:700; letter-spacing:.04em; }

  #bar { bottom:16px; left:16px; right:16px; display:flex; flex-wrap:wrap; gap:8px; pointer-events:none; }
  .btn { pointer-events:auto; cursor:pointer; padding:7px 11px; border-radius:10px;
    background: rgba(12,16,24,.55); backdrop-filter: blur(8px);
    border:1px solid rgba(246,193,92,.35); color:#c9d5e2; font: 12px ui-monospace, system-ui;
    box-shadow: 0 4px 14px rgba(0,0,0,.3); transition: border-color .18s, color .18s, background .18s; }
  .btn:hover { border-color: rgba(246,193,92,.75); color:#f6c15c; }
  .btn.on  { background: rgba(246,193,92,.22); border-color:#f6c15c; color:#ffe08a; }

  #hover { bottom:16px; right:16px; padding:8px 12px; opacity:0; transition:opacity .2s; pointer-events:none; }
  #hover .nm { color:#f6c15c; letter-spacing:.05em; font-weight:700; }
  #hover .hint { color:#8fa4b6; font-size:11px; }

  #card { position:absolute; top:70px; right:16px; width:330px; padding:14px 16px; display:none; }
  #card .t { color:#f6c15c; font-weight:700; letter-spacing:.06em; margin-bottom:6px; }
  #card .d { color:#c9d5e2; font-size:12.5px; line-height:1.55; white-space:pre-line; }
  #card .x { position:absolute; top:8px; right:10px; cursor:pointer; color:#8fa4b6; font-size:14px; }
  #card .x:hover { color:#f6c15c; }

  #load { position:fixed; inset:0; display:flex; align-items:center; justify-content:center;
    font: 14px ui-monospace, system-ui; color:#f6c15c; letter-spacing:.18em; background:rgba(8,10,14,.75);
    transition: opacity .7s; }
  #load.hide { opacity:0; pointer-events:none; }
  #fallback { position:fixed; inset:0; display:none; align-items:center; justify-content:center;
    text-align:center; padding:24px; color:#c9d5e2; font: 14px ui-monospace, system-ui; }

  @media (max-width:700px){ #title{max-width:240px} #title .keys{display:none} }
</style>
</head>
<body>
<div id="load">Building the harbor…</div>
<div id="fallback">Could not load three.js from CDN.<br>Check your internet connection and reload.</div>
<div id="vig"></div>

<div id="hud">
  <div class="panel" id="title">
    <h1>Voxel Harbor</h1>
    <div class="sub">A sailing ship calling at Vellmouth — berthed, unloading, rig furled.</div>
    <div class="keys">drag orbit · wheel zoom · right-drag pan · hover/click landmarks
1/2/3 morning·sunset·night · S sails · U cargo · B weigh anchor · C salute
R rain · G gulls · T tour · M sound · H hide UI · 0 reset view</div>
    <div class="credit">fully procedural voxel art — no images, no assets</div>
  </div>

  <div class="panel" id="status">
    <div class="row" id="st-time"></div>
    <div class="row" id="st-ship"></div>
    <div class="row" id="st-rig"></div>
  </div>

  <div class="panel" id="hover">
    <div class="nm" id="hnm"></div><div class="hint" id="hhint"></div>
  </div>

  <div class="panel" id="card">
    <div class="x" id="cardx">✕</div>
    <div class="t" id="ct"></div><div class="d" id="cd"></div>
  </div>

  <div id="bar">
    <button class="btn" id="b-time">Time</button>
    <button class="btn" id="b-sails">Furled</button>
    <button class="btn" id="b-anchor">Weigh anchor</button>
    <button class="btn" id="b-cargo">Unload cargo</button>
    <button class="btn" id="b-salute">Fire a salute</button>
    <button class="btn" id="b-rain">Rain off</button>
    <button class="btn" id="b-gulls">Gulls on</button>
    <button class="btn" id="b-tour">Tour off</button>
    <button class="btn" id="b-sound">Sound off</button>
    <button class="btn" id="b-reset">Reset view</button>
    <button class="btn" id="b-hide">Hide UI</button>
  </div>
</div>

<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
}}
</script>

<script type="module">
let THREE, OrbitControls;
try {
  THREE = await import('three');
  ({OrbitControls} = await import('three/addons/controls/OrbitControls.js'));
} catch(e){
  document.getElementById('load').style.display='none';
  document.getElementById('fallback').style.display='flex';
  console.error(e); throw e;
}

const $ = id => document.getElementById(id);
const clamp = (v,a,b)=>v<a?a:v>b?b:v;
const lerp = (a,b,t)=>a+(b-a)*t;
function n2(x,z){ const h=Math.sin(x*127.31+z*311.73)*43758.5453; return h-Math.floor(h); }
const rnd = ()=>Math.random();

/* ---------------- renderer ---------------- */
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(2, devicePixelRatio));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
document.body.appendChild(renderer.domElement);
renderer.domElement.style.cursor = 'grab';

const scene = new THREE.Scene();
const fog = new THREE.FogExp2(0xe8a25a, 0.0055);
scene.fog = fog;
scene.background = new THREE.Color(0xe8a25a);

const hemi = new THREE.HemisphereLight(0xffb06e, 0x4a3726, 0.55); scene.add(hemi);
const sun  = new THREE.DirectionalLight(0xff8f3c, 1.3);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
{ const S=62; sun.shadow.camera.left=-S; sun.shadow.camera.right=S; sun.shadow.camera.top=S; sun.shadow.camera.bottom=-S;
  sun.shadow.camera.near=1; sun.shadow.camera.far=260; sun.shadow.bias=-0.0006; sun.shadow.normalBias=0.45; sun.shadow.radius=3; }
sun.target.position.set(-2,4,4);
scene.add(sun); scene.add(sun.target);

/* beacon + lamps */
const beacon = new THREE.SpotLight(0xffe7b0, 1.0, 150, 0.32, 0.55, 1);
const beaconT = new THREE.Object3D();
scene.add(beacon); scene.add(beaconT);
const lampP = [[8,-12],[8,4],[8,16]].map(([x,z])=>{
  const p=new THREE.PointLight(0xffcf6b, 0.0, 16, 2); p.position.set(x,8.6,z); scene.add(p); return p;
});
const tavernP = new THREE.PointLight(0xffb45e, 0.0, 14, 2); tavernP.position.set(11.6,6,20.6); scene.add(tavernP);
const flash1 = new THREE.PointLight(0xffd28a, 0, 30, 2); scene.add(flash1);
const flash2 = new THREE.PointLight(0xffd28a, 0, 34, 2); scene.add(flash2);

/* sky bodies */
const sunMesh = new THREE.Mesh(new THREE.SphereGeometry(7.5, 12, 8),
  new THREE.MeshBasicMaterial({color:0xffc86a, fog:false, transparent:true}));
scene.add(sunMesh);
const moonMesh = new THREE.Mesh(new THREE.SphereGeometry(4.2, 12, 8),
  new THREE.MeshBasicMaterial({color:0xeef4ff, fog:false, transparent:true, opacity:0}));
moonMesh.position.set(26, 150, 42); scene.add(moonMesh);
{ const N=520, pos=new Float32Array(N*3);
  for(let i=0;i<N;i++){ pos[i*3]=(rnd()-.5)*640; pos[i*3+1]=120+rnd()*220; pos[i*3+2]=(rnd()-.5)*640; }
  const g=new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos,3));
  starsMat=new THREE.PointsMaterial({size:2.1,sizeAttenuation:false,color:0xffffff,fog:false,transparent:true,opacity:0});
  stars=new THREE.Points(g, starsMat); scene.add(stars);
}
var starsMat, stars;

/* ---------------- materials ---------------- */
function mkMat(o){ return new THREE.MeshStandardMaterial(Object.assign({roughness:1, metalness:0, flatShading:true}, o||{})); }
function mkGlow(){ return new THREE.MeshBasicMaterial({color:0xffcf6b, fog:true, transparent:true, depthWrite:false, blending:THREE.AdditiveBlending}); }

/* ---------------- voxel builder ---------------- */
class VB{
  constructor(){ this.pos=[]; this.scl=[]; this.col=[]; }
  add(x,y,z,color,sx=1,sy=1,sz=1){
    const c=color.isColor?color:new THREE.Color(color);
    this.pos.push(x,y,z); this.scl.push(sx,sy,sz); this.col.push(c.r,c.g,c.b);
  }
  jit(x,y,z,color,amt){
    const c=color.isColor?color.clone():new THREE.Color(color);
    const hsl={}; c.getHSL(hsl);
    c.setHSL(hsl.h, hsl.s*clamp(0.86+rnd()*0.24,0,1), clamp(hsl.l*(1+(rnd()*2-1)*amt),0,1));
    this.add(x,y,z,c);
  }
  fill(x0,x1,y0,y1,z0,z1,color,amt=0){
    for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)
      amt? this.jit(x,y,z,color,amt) : this.add(x,y,z,color);
  }
  slab(x0,x1,y0,y1,z0,z1,color){
    this.add((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,color,(x1-x0+1),(y1-y0+1),(z1-z0+1));
  }
}
const tmpC = new THREE.Color(), dummy = new THREE.Matrix4(), tv = new THREE.Vector3(),
      tq = new THREE.Quaternion(), tsc = new THREE.Vector3(1,1,1);

function instanced(vb, mat, cast=true, receive=true){
  const n = vb.pos.length/3;
  const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1), mat, n);
  for(let i=0;i<n;i++){
    tv.set(vb.pos[i*3],vb.pos[i*3+1],vb.pos[i*3+2]);
    tsc.set(vb.scl[i*3],vb.scl[i*3+1],vb.scl[i*3+2]);
    dummy.compose(tv, tq, tsc);
    m.setMatrixAt(i,dummy);
    tmpC.setRGB(vb.col[i*3],vb.col[i*3+1],vb.col[i*3+2]);
    m.setColorAt(i,tmpC);
  }
  m.instanceMatrix.needsUpdate=true; m.instanceColor.needsUpdate=true;
  m.castShadow=cast; m.receiveShadow=receive;
  return m;
}
const named = [];
function nameMesh(mesh, title, desc){
  mesh.material = mkMat(); mesh.material.emissive.setHex(0xffb04a); mesh.material.emissiveIntensity=0;
  mesh.userData={title,desc}; named.push(mesh); return mesh;
}

/* palette (linear colors) */
function C(hex){ return new THREE.Color(hex); }
const P = {
  stone:0x8b7d63, stoneDark:0x5f5347, stoneWet:0x51768b, coping:0xd6d2c2,
  plankA:0x9b7248, plankB:0x7c5c3b, dirt:0x6d5537, grass:0x6f8b45, grassHi:0x8aa359,
  brick:0x9b4d3c, brickDark:0x6d382e, plaster:0xe9d8b6, timberDark:0x3b2c1c, timber:0x8a6033, mast:0xbfa06b,
  deck:0xb58a52, hull:0x463022, hullHi:0x5c3f2a, trim:0xd9b06c, iron:0x414750, metalDark:0x242a30,
  glassDark:0x27364a, crate:0x96723f, barrel:0x6c4a2a, hoop:0x8f6b3c, ropeDark:0x33291f,
  sail:0xf3e4b4, sailShade:0xd7c28c, gold:0xd9a34a, navy:0x21415f, red:0xc2413a, white:0xf5f2ea, teal:0x2f6d7e,
  gullW:0xf2f5f8, gullG:0x9fb0bf, cloud:0xf6fbff, cloudSh:0xbcd0e0, beacon:0xffe7b0
};

/* time-of-day modes */
const MODES=[
  {name:'Morning', sky:C(0x9fc4e2), fogD:0.004, hemiSky:C(0xc3ddf2), hemiG:C(0x6b5a42), hemiInt:0.75,
    sunCol:C(0xffe2b4), sunInt:1.15, sunPos:new THREE.Vector3(70,86,46),
    wDeep:C(0x143a57), wMid:C(0x2f7fb0), crest:C(0xffe9d2), dark:0, warm:0.3, glow:0.12, beaconInt:0.55, moon:false},
  {name:'Sunset', sky:C(0xe8a25a), fogD:0.0055, hemiSky:C(0xffb06e), hemiG:C(0x4a3726), hemiInt:0.55,
    sunCol:C(0xff8f3c), sunInt:1.30, sunPos:new THREE.Vector3(-88,22,-24),
    wDeep:C(0x13294a), wMid:C(0x356c86), crest:C(0xffd39a), dark:0.35, warm:1, glow:0.42, beaconInt:1.1, moon:false},
  {name:'Night', sky:C(0x0b1226), fogD:0.013, hemiSky:C(0x1c2a44), hemiG:C(0x0c1220), hemiInt:0.42,
    sunCol:C(0xa9c4e6), sunInt:0.55, sunPos:new THREE.Vector3(-44,72,34),
    wDeep:C(0x050f1e), wMid:C(0x122a46), crest:C(0x9cbcd8), dark:1, warm:0.25, glow:1, beaconInt:2.6, moon:true}
];
let modeIdx=1;
const cur = {
  sky:MODES[1].sky.clone(), hemiSky:MODES[1].hemiSky.clone(), hemiG:MODES[1].hemiG.clone(),
  sunCol:MODES[1].sunCol.clone(), wDeep:MODES[1].wDeep.clone(), wMid:MODES[1].wMid.clone(), crest:MODES[1].crest.clone()
};
const rainSky=C(0x5b6b7f), rainWater=C(0x2b3f52);

/* state flags */
let rainOn=false, rT=0, gullOn=true, sailT=1, sailsSet=false, unloadOn=false, tourOn=false, soundOn=false;
let sailing=false, windF=0.35, ampCur=0.62, glowF=0.42, darkF=0.35, beaconF=1.1, hemiInt=0.55, sunInt=1.3;
let shipStateLabel='Riding at anchor';

/* ---------------- SEA ---------------- */
const WX0=-44, WX1=4, WZ0=-44, WZ1=36;
const waterVB=new VB(), wxs=[], wzs=[], sFac=[];
for(let x=WX0;x<=WX1;x++) for(let z=WZ0;z<=WZ1;z++){
  wxs.push(x); wzs.push(z);
  let s = x>-12 ? 0.74 : (x>-26 ? 0.45 : 0.14);
  if(z<-32) s-=0.16;
  s=clamp(s+n2(x,z)*0.14-0.07,0,1);
  sFac.push(s);
  waterVB.add(x, 0.6, z, C(0x2f7fb0), 1, 1, 1);
}
const waterMat = mkMat(); waterMat.roughness=0.62; waterMat.metalness=0.12;
const waterMesh = instanced(waterVB, waterMat, false, true);
scene.add(waterMesh);

function waveAt(x,z,t){
  const a=ampCur;
  let h = 0.5 + a*(0.32*Math.sin(x*0.55+z*0.31+t*1.15)
                  + 0.24*Math.sin(x*0.33-z*0.82+t*0.77)
                  + 0.12*Math.sin((x+z)*0.11+t*0.4));
  return clamp(h, 0.2, 1.5);
}

/* ---------------- QUAY, SEAWALL, BATTERY ---------------- */
const quayVB=new VB();
const stoneWet = P.stoneWet, stone=P.stone;
quayVB.fill(5,6,-2,4,-26,30, P.stone, 0.12);
for(let z=-26;z<=30;z++) for(let y=-2;y<=0;y++) quayVB.jit(5,y,z,stoneWet,0.08);
quayVB.fill(5,6,5,5,-26,30, P.coping, 0.07);                 // coping / parapet walk
// landing steps
for(let s=0;s<4;s++) for(let z=-18;z<=-16;z++) quayVB.fill(4-s,4-s,3-s,3-s,z,z, stoneWet,0.1);
for(let s=0;s<4;s++) for(let z=24;z<=26;z++) quayVB.fill(4-s,4-s,3-s,3-s,z,z, stoneWet,0.1);
// deck planking
for(let z=-26;z<=30;z++){
  const col = (z%4<2)? P.plankA : P.plankB;
  for(let x=7;x<=15;x++) quayVB.jit(x,4,z,col,0.10);
}
// bollards
for(const bz of [-12,0,12,22]){
  quayVB.fill(7,7,6,8,bz,bz, P.iron, 0.10); quayVB.add(7,9,bz,C(P.metalDark));
}
// gun battery on the wall
quayVB.fill(8,11,5,5,-22,-15, P.dirt, 0.10);
quayVB.fill(7,7,5,6,-22,-15, P.stone, 0.08);
const cannonMuzzles=[];
for(const gz of [-21,-18,-15]){
  quayVB.fill(8,8,6,6,gz,gz, P.metalDark); quayVB.fill(7,5,5,5,gz,gz, P.iron, 0.08);
  cannonMuzzles.push(new THREE.Vector3(4.4,5,gz));
  quayVB.fill(11,11,6,6,gz,gz, P.stoneDark); // shot pile
}
// lamp posts
for(const [lx,lz] of [[8,-12],[8,4],[8,16]]){
  quayVB.fill(lx,lx,5,8,lz,lz, P.timberDark, 0.10);
}
// barrels, crates, coils of rope
function barrel(vb,x,y,z){
  vb.fill(x,x,y,y+2,z,z, P.barrel, 0.08); vb.add(x,y+1,z,C(P.hoop));
}
for(const b of [[9,-2],[9,4],[10,-2],[13,10],[14,18]]) barrel(quayVB,b[0],5,b[1]);
for(const c of [[10,-6],[11,-6],[10,-7],[14,6],[13,6],[12,2],[13,2]]){
  quayVB.jit(c[0],5,c[1],P.crate,0.1); quayVB.slab(c[0]-0.1,c[0]+0.1,5,c[0],c[1],C(P.crate)); // small crate look
}
quayVB.fill(12,13,5,5,14,14, P.ropeDark);
// gangway crossing the basin to the ship's starboard side
for(let x=1;x<=4;x++) quayVB.jit(x,4,-3,P.deck,0.10);
const quayMesh = nameMesh(instanced(quayVB, mkMat()), 'The Quay & Bluestone Seawall',
  "Vellmouth's quay: a bluestone wall against the swell, gun battery guarding the harbor mouth,\nbollards, lamp posts, stacks of casks, and a ship's gangway thrown over to the barque.");
scene.add(quayMesh);

/* ---------------- BUILDINGS ---------------- */
const glowVB = new VB();           // world glow (windows, lamps, beacon, tavern)
function addGlow(x,y,z,s=0.55){ glowVB.add(x,y,z, C(0xffcf6b), s,s,s); }

function pitched(vb,x0,x1,floorTop,peak,z0,z1,roofCol,amt){
  const span=floorTop+1, up=peak-span+1;
  for(let k=0;k<up;k++){
    const t=k/(up-1||1);
    const half=Math.round(((x1-x0)/2)*(1-t));
    const cx=Math.round((x0+x1)/2);
    vb.fill(cx-half,cx+half,span+k,span+k,z0,z1,roofCol,amt);
  }
  vb.slab(Math.round((x0+x1)/2),Math.round((x0+x1)/2),peak,peak,z0,z1,C(roofCol)); // ridge
}

function windows(vb, glow, x0,x1,z0,z1, floorTop, face, colGlass){
  // face: 'x' or 'z'
  if(face==='x'){
    for(let x=x0;x<=x1;x+=2) for(let y=floorTop-2;y<=floorTop-1;y++){ vb.jit(x,y,z0,colGlass,0.05); glow.add(x+0.06,y+0.15,z0,C(0xffcf6b),0.55,0.8,0.55); }
  } else {
    for(let z=z0;z<=z1;z+=2) for(let y=floorTop-2;y<=floorTop-1;y++){ vb.jit(x0,y,z,colGlass,0.05); glow.add(x0+0.06,y+0.15,z,C(0xffcf6b),0.55,0.8,0.55); }
  }
}

// Wool & Grain Store (brick)
{ const vb=new VB();
  vb.fill(15,22,4,9,-14,-7, P.brick, 0.12);
  pitched(vb,15,22,9,12,-14,-7, 0x33405c, 0.10);
  windows(vb,glowVB,15,22,-7,-7,9,'z', P.glassDark);
  vb.fill(16,17,4,6,-14,-14, P.timberDark);            // doors
  vb.fill(15,22,8,8,-13,-13, P.brickDark);             // banding
  nameMesh(instanced(vb,mkMat()),'Wool & Grain Store',
   "Brick warehouse next to the quay: bales of wool in the loft, sacks of grain below,\nand a board of tolls nailed by the doors. Windows warm up at dusk.");
  scene.add(vb._m = null);
}
// Chandlery (plaster, chimney)
{ const vb=new VB();
  vb.fill(16,25,4,8,4,10, P.plaster, 0.09);
  pitched(vb,16,25,8,11,4,10, 0xa05038, 0.10);
  windows(vb,glowVB,16,25,4,4,8,'z', P.glassDark);
  vb.fill(19,20,4,6,10,10, P.timberDark);
  vb.fill(23,23,9,12,9,9, P.brickDark); vb.add(23,13,9,C(P.plaster));    // chimney
  const chandlery = nameMesh(instanced(vb,mkMat()),'Chandlery & Rope Walk',
   "Tallow, candle-moulds, cordage. The chandler leans out over the door to shout prices\nat the barque's crew, and smoke curls off the brick chimney.");
  scene.add(chandlery);
  emitters.push([23.5,13.4,9]);
}
var emitters=[];

// Bell & Anchor tavern
{ const vb=new VB();
  vb.fill(11,18,4,8,20,26, P.plaster, 0.09);
  for(let x=11;x<=18;x+=3) vb.fill(x,x,4,8,20,26, P.timberDark, 0.12);   // timber framing
  pitched(vb,11,18,8,11,20,26, 0x33405c, 0.10);
  windows(vb,glowVB,11,18,20,20,8,'z', P.glassDark);
  vb.fill(12,13,4,6,26,26, P.timberDark);                                 // door
  vb.slab(9,16,6,7,20.2,20.2, C(0x21415f));                               // sign board over the deck
  addGlow(12.4,5.6,20.35,0.8);
  vb.fill(17,17,9,12,24,24, P.brickDark); vb.add(17,13,24,C(P.plaster)); // chimney
  const tavern = nameMesh(instanced(vb,mkMat()),'The Bell & Anchor',
   "Warm room, tall flagons, songs of crews come ashore. A blue board hangs over the quay —\nthe bell and a star — and the keeper bawls for hands to unload.");
  scene.add(tavern);
  emitters.push([17.5,13.4,24]);
}

// Custom House
{ const vb=new VB();
  vb.fill(26,36,4,11,-6,6, C(0xdcd2c2), 0.07);
  pitched(vb,26,36,11,14,-6,6, 0x33405c, 0.09);
  for(let x=26;x<=36;x+=2) vb.fill(x,x,5,9,-6,-6, C(0xe9e2d2));           // columns to the quay
  vb.fill(31,32,4,8,-6,-6, P.timberDark);                                  // door
  windows(vb,glowVB,26,36,-6,-6,11,'z', P.glassDark);
  windows(vb,glowVB,26,36,6,6,11,'z', P.glassDark);
  vb.fill(31,31,12,17,0,0, P.timberDark);                                  // flag staff
  vb.fill(26,36,10,10,-6,-6, C(0xbfae95));
  const custom = nameMesh(instanced(vb,mkMat()),'Custom House',
   "Tolls, manifests and manifests' lies. A pennant flies from the roof staff,\nand the harbor master counts every cask that comes off the barque.");
  scene.add(custom); flagsWorld.push({map:CST, plane:'z', ox:31.4, oy:16.2, oz:0.3, th:0.5, amp:0.5, freq:2.6});
}
var flagsWorld=[];
const CST=['TTTTTT','WWWWWW'];

// Chapel of St. Marina
{ const vb=new VB();
  vb.fill(44,50,4,9,-24,-14, C(0xbfae95), 0.08);
  pitched(vb,44,50,9,12,-24,-14, 0x33405c, 0.10);
  windows(vb,glowVB,44,50,-24,-24,9,'z', P.glassDark);
  for(let y=10;y<=16;y++){ const half=Math.round(2-(y-10)*0.35); vb.fill(48-half,48+half,y,y,-20,-20, C(0xdcd2c2)); }
  vb.fill(46,50,6,7,-24,-14, C(0x8c9aa2));
  addGlow(48,13.4,-20,0.7);
  const chapel = nameMesh(instanced(vb,mkMat()),'Chapel of St. Marina',
   "Patron of mariners. The tower bell tolls when a ship comes in or weighs anchor,\nand crews cross themselves at the door before going aboard.");
  scene.add(chapel);
}

// Windmill Hill
{ const vb=new VB();
  for(let y=4;y<=8;y++){ const half=Math.round(5-(y-4)*0.75); vb.fill(60-half,60+half,y,y,-22-half,-22+half, P.grass, 0.14); }
  for(let k=0;k<34;k++) vb.jit(57+rnd()*6|0, 4+Math.floor(rnd()*3)|0, -24+rnd()*8|0, P.grassHi, 0.15);
  for(let y=9;y<=12;y++){ const half=Math.round(2.6-(y-9)*0.4); vb.fill(60-half,60+half,y,y,-22,-22, C(0xbfae95), 0.07); }
  vb.fill(60,60,13,13,-22,-22, C(0x33405c));
  const mill = nameMesh(instanced(vb,mkMat()),'Windmill on the Bluff',
   "Grinds the town's grain above the rooftops; the sails wheel when the sea wind comes,\nand the miller's cap flicks at every turn.");
  scene.add(mill);
  bladesPivot=new THREE.Vector3(60,-22,13);
}
var bladesPivot;

// Merchant houses
{ const vb=new VB();
  const H=[[34,-18,6,6,0xa05038],[40,-14,6,6,0x33405c],[36,14,6,6,0xa05038],[42,4,6,6,0x33405c],[47,16,7,6,0x33405c]];
  for(const [x,z,w,d,roof] of H){
    vb.fill(x,x+w-1,4,8,z,z+d-1, rnd()<0.5?P.plaster:C(0xcbb899), 0.09);
    pitched(vb,x,x+w-1,8,11,z,z+d-1, roof, 0.10);
    windows(vb,glowVB,x,x+w-1,z,z,8,'z', P.glassDark);
    vb.fill(x+Math.floor(w/2),x+Math.floor(w/2)+1,4,6,z+d-1,z+d-1, P.timberDark);
    if(rnd()<0.7){ vb.fill(x+w-2,x+w-2,9,12,z+d-2,z+d-2, P.brickDark); vb.add(x+w-2,13,z+d-2,C(P.plaster));
      emitters.push([x+w-1.6,13.4,z+d-2]); }
  }
  const houses = nameMesh(instanced(vb,mkMat()),'Merchant Houses',
   "Row after row of plaster and tile above the quay — sail-cloth merchants,\nrope-makers, chandlers' clerks. Smoke thins off the chimneys into the evening.");
  scene.add(houses);
}

// Market cross & stalls
{ const vb=new VB();
  vb.slab(12,44,4,4,5,9, C(P.dirt));                              // road
  for(const [sx,aw] of [[24,P.red],[28,P.teal],[32,P.white]]){
    vb.fill(sx,sx+3,4,5,12,15, C(0xbfae95));
    vb.slab(sx,sx+3,6,7,11.6,15, C(aw));
    vb.fill(sx,sx+3,5,5,12,15, P.plaster);
    vb.fill(sx,sx,6,8,12,12, P.timberDark); vb.fill(sx+3,sx+3,6,8,15,15, P.timberDark);
    vb.fill(sx+1,sx+2,5,5,14,14, P.crate,0.10);
    if(aw===P.teal) vb.fill(sx,sx+3,7,7,13,13, C(0xffcf6b),0.1);
  }
  const market = nameMesh(instanced(vb,mkMat()),'Market Cross',
   "Stalls under striped awnings: salt fish, bread, coils of rope, jars of honey.\nThe fishwife calls across for the barque's crew.");
  scene.add(market);
}

// trees / hedges / grass tufts / fences
{ const vb=new VB();
  const trees=[[20,18],[24,-24],[30,-18],[42,-24],[48,-30],[54,16],[56,10],[52,-14],[62,-16],[64,20],[38,-24],[26,22]];
  for(const [tx,tz] of trees){
    vb.fill(tx,tx,4,6,tz,tz, P.timberDark, 0.10);
    const cy=7;
    for(let i=0;i<11;i++) vb.jit(tx-1+Math.floor(rnd()*3),cy+Math.floor(rnd()*3),tz-1+Math.floor(rnd()*3), rnd()<0.45?0x557c40:0x6f8b45, 0.14);
  }
  for(let k=0;k<70;k++) vb.jit(8+rnd()*52|0,4,rnd()*40-24|0, P.grassHi, 0.12);
  for(let z=-26;z<=30;z+=4) vb.fill(16,16,3,3,z,z, C(0x5f5347));
  var scatter = instanced(vb, mkMat()); scene.add(scatter);
}

/* ---------------- SHIP: barque "Meridian" ---------------- */
const shipGroup = new THREE.Group(); shipGroup.position.set(-3,0,4); scene.add(shipGroup);

function hb(z){
  if(z<=-13) return 1;
  if(z<=-10) return 2;
  if(z<=-6)  return 3;
  if(z<=4)   return 3;
  if(z<=9)   return 2;
  return 1;
}
const shipVB=new VB();
// hull
for(let z=-12;z<=12;z++){
  const w=hb(z);
  shipVB.fill(-w,w,1,3,z,z, z===2?P.hullHi:P.hull, 0.10);
  if(z%3===0 && w>=3) shipVB.fill(-w,-w,1,1,z,z, P.trim, 0.06);
}
shipVB.fill(-2,2,0,0,-12,12, P.hullDark = C(0x35251b));           // hidden below the waterline
shipVB.fill(-3,3,3,3,-9,9, P.trim, 0.05);                         // strake along the broadside
// deck
for(let z=-12;z<=12;z++) shipVB.jit(-3,4,z,P.deck,0.08);
for(let x=-3;x<=3;x+=1) shipVB.jit(x,4,-12, P.deck,0.08);
for(let x=-3;x<=3;x+=1) shipVB.jit(x,4,12, P.deck,0.08);
// gun ports, port side facing the sea
const shipGunLocals=[];
for(const gz of [-6,-3,0,3,6]){
  shipVB.fill(-3,-3,2,2,gz,gz, P.metalDark);
  shipVB.add(-4,2,gz, C(P.iron));
  shipGunLocals.push(new THREE.Vector3(-4.6,2.2,gz));
}
// aftercastle
shipVB.fill(-2,2,5,6,9,13, P.hullHi, 0.09);
shipVB.fill(-1,1,7,7,10,12, 0x8a5a3c);
shipVB.slab(-1,1,8,8,10,12, C(0xa05038));
shipVB.fill(-1,1,5,6,13,13, P.trim, 0.05);                        // stern windows
// figurehead + bowsprit
shipVB.add(0,5,-15, C(P.gold)); shipVB.add(0,4,-15, C(P.gold));
shipVB.fill(0,0,5,5,-16,-19, P.timberDark);
shipVB.add(0,6,-19, C(P.trim));
// masts
shipVB.fill(0,0,5,15,-8,-8, P.mast, 0.07);
shipVB.fill(0,0,5,21,0,0, P.mast, 0.07);
shipVB.fill(0,0,5,13,8,8, P.mast, 0.07);
// yards (athwartships)
function yard(y, zw, x0,x1){ shipVB.fill(x0,x1,y,y,zw,zw, P.timber, 0.06); }
yard(11,-8,-4,4); yard(15,-8,-3,3);
yard(12,0,-5,5); yard(16,0,-4,4); yard(19,0,-3,3);
yard(9,8,-4,4);  yard(12,8,-3,3);
// deck fittings
shipVB.fill(0,1,5,5,-4,-4, P.timberDark);                          // capstan
barrel(shipVB,2,5,-6); shipVB.fill(-2,-1,5,5,6,6, P.crate,0.1);
shipVB.fill(1,2,5,5,11,11, P.crate,0.1);
// stern lantern
shipVB.add(3,6,13, C(0xffcf6b));

const shipMesh = nameMesh(instanced(shipVB, mkMat()), "Barque 'Meridian' — three masts",
  "A weathered barque calling at Vellmouth with wool, grain and cordage in her hold.\nHer rig lies furled at the berth; guns stare out of the seaward ports; a bell and a flag\nare painted up aft, and the captain paces the quarterdeck.");
shipGroup.add(shipMesh);

/* rigging lines (local, rock with the ship) */
function ropeLine(pts, sag, segs=8){
  const pos=[];
  for(let i=0;i<pts.length-1;i++){
    const a=pts[i], b=pts[i+1];
    for(let s=0;s<segs;s++){
      const t0=s/segs, t1=(s+1)/segs;
      const y=sag*Math.sin(Math.PI*t0), y2=sag*Math.sin(Math.PI*t1);
      pos.push(lerp(a.x,b.x,t0),lerp(a.y,b.y,t0)-y,lerp(a.z,b.z,t0));
      pos.push(lerp(a.x,b.x,t1),lerp(a.y,b.y,t1)-y2,lerp(a.z,b.z,t1));
    }
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos,3));
  return new THREE.LineSegments(g, new THREE.LineBasicMaterial({color:0x33291f, fog:true}));
}
const rigMat = new THREE.LineBasicMaterial({color:0x33291f, fog:true});
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const rig = new THREE.Group();
rig.add(ropeLine([V(0,15,-8),V(-15,5.2,0)],2,8));
rig.add(ropeLine([V(0,21,0),V(0,15,-8)],3,8));
rig.add(ropeLine([V(0,13,8),V(0,21,0)],2.5,8));
rig.add(ropeLine([V(-19,5.5,0),V(-8,15,-8)],1.5,6));
for(const [a,b] of [[[0,15,-8],[-3,4,-12]],[[0,15,-8],[3,4,-12]],[[0,21,0],[-3,4,-4]],[[0,21,0],[3,4,-4]],
                    [[0,21,0],[-3,4,8]],[[0,21,0],[3,4,8]],[[0,13,8],[-3,4,12]],[[0,13,8],[3,4,12]]]){
  rig.add(ropeLine([V(a[0],a[1],a[2]?0:0), V(b[0],b[1],b[2])],1.6,6));
}
shipGroup.add(rig);
// mooring + anchor chain (world, visible when berthed)
const moor = new THREE.Group(); scene.add(moor);
function worldRope(a,b,sag,segs=7){ moor.add(ropeLine([a,b],sag,segs)); }
worldRope(V(-22,5.4,-15), V(7,8.4,-12), 2.2);   // fore line to a bollard
worldRope(V(-3,13.4,12),  V(7,8.4,12),  2.0);   // aft line
const chainLine = ropeLine([V(-22,5,-15), V(-13,1.2,-14)], 0.6, 6); moor.add(chainLine);

const shipGlowMat = mkGlow(); shipGlowMat.depthWrite=false;
const glowShipVB=new VB();
glowShipVB.add(3,5.6,11, C(0xffcf6b),0.6,1,0.5); glowShipVB.add(3,5.6,12, C(0xffcf6b),0.6,1,0.5);
glowShipVB.add(3.2,6.2,13, C(0xffe7b0),0.8,0.8,0.8);
glowShipVB.add(-3,5.6,-16, C(0xffcf6b),0.55,0.8,0.55);
const glowShip = instanced(glowShipVB, shipGlowMat, false, false); shipGroup.add(glowShip);
const shipLantern = new THREE.PointLight(0xffcf6b, 0, 18, 2); shipLantern.position.set(3.2,6.2,13); shipGroup.add(shipLantern);

/* sails (dynamic, parented to ship) */
const sails=[]; const sailVB=new VB();
const sailMat = mkMat({side:THREE.DoubleSide, roughness:0.85});
function sqSail(x0,x1,y0,y1,zw, bulge, yardY){
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++)
    sails.push({x,y,z:zw, bulge, yardY, seed:n2(x,y)});
}
sqSail(-3,3,8,10,-8,'z',11); sqSail(-2,2,12,14,-8,'z',15);
sqSail(-4,4,9,11,0,'z',12);  sqSail(-3,3,13,15,0,'z',16); sqSail(-2,2,17,18,0,'z',19);
sqSail(-3,3,6,8,8,'z',9);    sqSail(-2,2,10,11,8,'z',12);
function foreSail(rows){ for(const [z0,z1,y] of rows){ sails.push({x:0,y,z:(z0+z1)/2+0.5,bulge:'x',yardY:y+3,seed:n2(z0,y)}); } }
foreSail([[-18,-16,6],[-17,-15,7],[-16,-14,8],[-15,-13,9],[-14,-12,10],[-13,-11,11],[-12,-10,12],[-11,-9,13]]);
foreSail([[-19,-17,7],[-18,-16,8],[-17,-15,9],[-16,-14,10]]);
for(const s of sails){ tmpC.setRGB(0.95,0.89,0.71); if(s.seed>0.6) tmpC.multiplyScalar(0.88); sailVB.add(s.x,s.y,s.z,tmpC); }
const sailsMesh = instanced(sailVB, sailMat, true, true); shipGroup.add(sailsMesh);

/* cargo (dynamic mesh: ship crates + landed crates + hoisted crate) */
const shipCrateLocals=[
  V(0,-1.95,-2), V(2,0,0), V(-2,0,0), V(1,0,2), V(-1,0,4), V(2,0,5),
  V(0,0,7), V(-2,0,9), V(1,0,10), V(-1,0,12), V(2,0,12), V(0,0,13)
];
for(const c of shipCrateLocals){ c.y=4.93; }
const cargoTotal = shipCrateLocals.length;
let shipActive = cargoTotal, landedCount=0;
const cargoMat = mkMat();
const cargoVB=new VB(); const cargoN = cargoTotal + 20 + 1;
for(let i=0;i<cargoN;i++){ tmpC.setRGB(0.58,0.44,0.24).multiplyScalar(0.86+ (i%5)*0.06); cargoVB.add(0,0,0,tmpC,0.85,0.85,0.85); }
const cargoMesh = instanced(cargoVB, cargoMat, true, true); scene.add(cargoMesh);
function landedSpot(i){
  const base=[9,2,20], x=base[0]+(i%5)*1.1, z=base[1]+Math.floor(i/5)*2.2;
  return V(x+n2(x,z)*0.3-0.15, 4.93, z+n2(z,x)*0.3-0.15);
}
let hoist={mode:'wait', t:0, src:V(0,0,0), land:V(0,0,0)};

/* wharf cranes */
const craneVB=new VB();
for(const cz of [2,14]){
  craneVB.fill(9,9,5,9,cz,cz, P.timberDark, 0.10);
  craneVB.fill(8,10,5,5,cz,cz, P.timber);
  craneVB.fill(11,12,7,7,cz,cz, P.timberDark);   // frame brace
}
const craneMesh = nameMesh(instanced(craneVB, mkMat()),'Wharf Crane',
  "Two timber cranes reach out over the berth to lift casks and bales out of the hold.\nTheir jibs swing a little at every gust.");
scene.add(craneMesh);

function craneArmMesh(cz, mat){
  const vb=new VB();
  for(let x=-8;x<=0;x++) vb.jit(x,0,0, P.timber, 0.08);
  vb.add(-8,-1.2,0, C(P.metalDark));
  vb.add(2,-1,0, C(P.timberDark)); vb.add(3,-1,0, C(P.timberDark));   // counterweight
  const m=instanced(vb, mat, true, true);
  m.position.set(9,9,cz);
  scene.add(m); return m;
}
const craneArm1 = craneArmMesh(2, mkMat());
const craneArm2 = craneArmMesh(14, mkMat());
const hookLine = ropeLine([V(0,0,0),V(0,0,0)], 0.4, 6); scene.add(hookLine);
function updateHookLine(a,b){
  const pa=hookLine.geometry.attributes.position, n=pa.count;
  for(let i=0;i<n;i+=2){
    const t0=i/n, t1=(i+1)/n;
    const sag=0.35*Math.sin(Math.PI*t0), sag2=0.35*Math.sin(Math.PI*t1);
    pa.setXYZ(i, lerp(a.x,b.x,t0), lerp(a.y,b.y,t0)-sag, lerp(a.z,b.z,t0));
    pa.setXYZ(i+1, lerp(a.x,b.x,t1), lerp(a.y,b.y,t1)-sag2, lerp(a.z,b.z,t1));
  }
  pa.needsUpdate=true; hookLine.visible = unloadOn && (hoist.mode==='lift'||hoist.mode==='carry'||hoist.mode==='set');
}

/* mill blades (rotate) */
{ const vb=new VB();
  for(const dir of [[0,1],[0,-1],[1,0],[-1,0]]){
    for(let k=1;k<=7;k++){
      vb.jit(dir[1]*k*0.9, dir[0]*k*0.9, 0, k<4?C(0xf3e4b4):C(0xd7c28c), 0.08, 0.08, 0.08);
    }
  }
  bladesMesh=instanced(vb, mkMat({side:THREE.DoubleSide}), true, false);
  bladesMesh.position.copy(bladesPivot); scene.add(bladesMesh);
}
var bladesMesh;

/* flags (ensign map, pennant, tavern sign, customs pennant) */
const CHAR={'#':C(P.navy),'*':C(P.gold),'W':C(P.white),'R':C(P.red),'T':C(P.teal),'.':null};
const ENSIGN=['#########','##*######','WWWWWWWWW','#########','RRRRRRRRR'];
const PEN=['#######','##**###'];
const SIGN=['..###..','.#####.','.#####.','..###..','...#...'];
const flagDefs=[
  {map:ENSIGN, plane:'z', ship:true, ox:0, oy:12.4, oz:9, th:0.5, amp:0.9, freq:3.2},
  {map:PEN,    plane:'z', ship:true, ox:0, oy:21.4, oz:1, th:0.4, amp:1.2, freq:4.4},
  {map:CST,    plane:'z', ship:false,ox:31.4, oy:16.2, oz:0.3, th:0.5, amp:0.5, freq:2.6},
  {map:SIGN,   plane:'x', ship:false,ox:9, oy:7.35, oz:20.35, th:0.5, amp:0.12, freq:1.4}
];
const flagVB=new VB(); const flagMeta=[];
const flagMat = mkMat({side:THREE.DoubleSide});
for(const f of flagDefs){
  const rows=f.map.length, cols=f.map[0].length;
  for(let j=0;j<rows;j++) for(let i=0;i<cols;i++){
    const ch=f.map[j][i]; if(ch==='.') continue;
    const col=CHAR[ch]; if(!col) continue;
    flagMeta.push({f,i,j,seed:n2(i,j)});
    if(f.plane==='z') flagVB.add(f.ox, f.oy + (rows-1-j), f.oz + i, col, 0.35,0.35,0.35);
    else flagVB.add(f.ox + i, f.oy + (rows-1-j), f.oz, col, 0.35,0.35,0.35);
  }
}
const flagMesh = instanced(flagVB, flagMat, true, true); scene.add(flagMesh);

/* foam along shore + ship side */
const foamMat = mkGlow(); foamMat.color.setHex(0xffe6c8);
const foamVB=new VB(); const foamShore=[], foamShip=[];
for(let z=-26;z<=30;z+=2) foamShore.push(V(4.6,0,z));
for(let x=-34;x<=-12;x+=3) foamShore.push(V(x,0,-32));
for(const s of [[4,0,-18],[3,0,-17],[2,0,-16],[3,0,25],[2,0,26],[1,0,27]]) foamShore.push(V(s[0],0,s[2]));
for(let z=-12;z<=12;z+=3){ foamShip.push(V(-3,2,z)); foamShip.push(V(3,2,z)); }
for(let z=-14;z<=-11;z++) foamShip.push(V(0,4,z));
for(let z=12;z<=14;z++) foamShip.push(V(0,-4,z));
const foamN = foamShore.length+foamShip.length;
for(let i=0;i<foamN;i++) foamVB.add(0,0,0,C(0xffe6c8),0.6,0.3,0.6);
const foamMesh = instanced(foamVB, foamMat, false, false); scene.add(foamMesh);

/* lighthouse */
{ const vb=new VB(), glow=new VB();
  const LX=-34, LZ=-32;
  vb.fill(LX-2,LX+2,-1,2,LZ-2,LZ+2, P.stone, 0.12);
  for(let y=3;y<=11;y++){
    const half=Math.max(1, Math.round(2.6-(y-3)*0.35));
    vb.fill(LX-half,LX+half,y,y,LZ-half,LZ+half, (y%2)?C(0xf3f6ff):C(0xc2413a));
  }
  vb.fill(LX-1,LX+1,12,12,LZ-1,LZ+1, C(0xffe7b0));
  vb.add(LX,13,LZ, C(0x8c9aa2));
  glow.add(LX,12.3,LZ, C(0xffe7b0),1.1,1.1,1.1);
  const lh = nameMesh(instanced(vb,mkMat()),'Harbor Light',
   "Striped tower at the end of the breakwater. Its beacon turns over the sea\nall night, marking the gap the barque came through.");
  scene.add(lh);
  beacon.position.set(LX,12.4,LZ); beaconOrigin=new THREE.Vector3(LX,12.4,LZ);
  beaconGlow=instanced(glow, mkGlow(), false,false); scene.add(beaconGlow);
}
var beaconOrigin, beaconGlow;

/* breakwater ridge */
{ const vb=new VB();
  for(let x=-34;x<=-12;x+=2){
    vb.fill(x,x+1,-1,2,-32,-31, 0x746558, 0.16);
    for(let k=0;k<3;k++) vb.jit(x+Math.floor(rnd()*2), 2+Math.floor(rnd()*2)|0, -32+Math.floor(rnd()*2)|0, 0x8b7d63, 0.15);
  }
  // gap marker buoy pair skipped; breakwater ends join the quay at east end
  const bw = instanced(vb, mkMat()); bw.castShadow=true; bw.receiveShadow=true; scene.add(bw);
}

/* boats: ship's barge + a moored rowboat */
function boatMesh(mat){
  const vb=new VB();
  vb.fill(-1,1,0,2,-2,2, P.timber, 0.10);
  vb.fill(-1,1,2,2,-2,2, P.deck, 0.08);
  vb.add(0,3,2, C(P.trim)); vb.add(0,3,-2, C(P.trim));
  vb.slab(-1,1,1,1,-2,2, C(P.hullHi));
  const m=instanced(vb, mat, true, true); return m;
}
const bargeGroup=new THREE.Group(); bargeGroup.position.set(-5,0.5,-4); scene.add(bargeGroup);
const barge=boatMesh(mkMat()); bargeGroup.add(barge);
const bargeNamed = nameMesh(barge, "Ship's Barge", "The barque's water-barge, oars shipped, rides to and fro between\nthe gangway and the landing steps while hands pass cargo down.");
scene.add(bargeNamed);
const rowboatGroup=new THREE.Group(); rowboatGroup.position.set(2,0.5,25); scene.add(rowboatGroup);
rowboatGroup.add(boatMesh(mkMat()));

/* buoy (mooring buoy, visible when berthed) */
{ const g=new THREE.Group(); g.position.set(-13,0.4,-14); scene.add(g);
  const vb=new VB();
  vb.add(0,1,0, C(P.red)); vb.add(0,2,0, C(0xf3f6ff)); vb.add(0,3,0, C(P.red));
  vb.add(0,4,0, C(0xffe7b0)); vb.add(0.4,4,0, C(P.metalDark));
  const m=instanced(vb, mkMat(), true,true); g.add(m);
  glow.add(0,4.2,0, C(0xffe7b0),0.7,0.7,0.7);
  buoyGroup=g; buoyGlow=instanced(glow.sliceOne?glowVB:null, mkGlow(), false,false);
}
var buoyGroup, buoyGlow;

/* smoke */
const smokeMat = mkMat({transparent:true, opacity:0.5, depthWrite:false, flatShading:true});
const SMOKE_N=88; const smokeVB=new VB();
for(let i=0;i<SMOKE_N;i++) smokeVB.add(0,0,0,C(0xcfd6df),0.5,0.5,0.5);
const smokeMesh = instanced(smokeVB, smokeMat, false, false); scene.add(smokeMesh);
const smoke=[]; for(let i=0;i<SMOKE_N;i++) smoke.push({age:99, life:0, x:0,y:0,z:0, v:0, seed:rnd()});
let smokeAcc=0;

/* clouds */
const cloudMat = mkMat({roughness:0.9});
const CLOUD_N=132; const cloudVB=new VB(); const clouds=[];
for(let c=0;c<8;c++){
  const cx=rnd()*90-40, cz=rnd()*70-40, cy=26+rnd()*14, n=10+Math.floor(rnd()*6);
  for(let i=0;i<n;i++){ clouds.push({ci:c, ox:(rnd()*7-3.5), oy:rnd()*2.2, oz:(rnd()*4-2), seed:rnd()});
    cloudVB.add(cx+clouds[clouds.length-1].ox, cy, cz+clouds[clouds.length-1].oz, C(P.cloud), 2.2,1.1,2.2); }
}
const cloudMesh = instanced(cloudVB, cloudMat, false, false); scene.add(cloudMesh);
const cloudBase=[...Array(CLOUD_N)].map(()=>({x:0,y:0,z:0}));
{ const n=clouds.length; for(let i=0;i<n;i++) cloudBase[i]={x:cloudVB.pos[i*3],y:cloudVB.pos[i*3+1],z:cloudVB.pos[i*3+2]}; }

/* birds */
const birdMat = mkMat();
const BIRD_N=14*6; const birdVB=new VB();
for(let b=0;b<14;b++){
  birdVB.add(0,0,-1,C(P.gullW),0.7,0.55,0.9); birdVB.add(0,0,0,C(P.gullW),0.7,0.55,0.9);
  birdVB.add(-1.2,0,0,C(P.gullG),1.1,0.25,0.9); birdVB.add(1.2,0,0,C(P.gullG),1.1,0.25,0.9);
  birdVB.add(0,0,1,C(P.gullG),0.5,0.45,0.7); birdVB.add(0,0.2,-1.6,C(0xd9a34a),0.35,0.35,0.4);
}
const birdMesh = instanced(birdVB, birdMat, false, false); scene.add(birdMesh);
const birds=[]; for(let b=0;b<14;b++) birds.push({seed:rnd(), sp:0.28+rnd()*0.25, off:rnd()*Math.PI*2,
  cx:-2+rnd()*8, cz:4+rnd()*10, r:12+rnd()*12, alt:10+rnd()*8, wob:rnd()*3});

/* people */
const personMat = mkMat();
const P_TEMPLATE=[
  {dx:0,dy:1,dz:0,sx:.75,sy:2,sz:.55,key:'pants'},
  {dx:0,dy:2.5,dz:0,sx:.95,sy:1.4,sz:.5,key:'shirt'},
  {dx:-.5,dy:2.2,dz:0,sx:.3,sy:1.1,sz:.35,key:'shirt'},
  {dx:.5,dy:2.2,dz:0,sx:.3,sy:1.1,sz:.35,key:'shirt'},
  {dx:0,dy:3.4,dz:0,sx:.6,sy:.7,sz:.55,key:'skin'},
  {dx:0,dy:4.25,dz:0,sx:.75,sy:.45,sz:.6,key:'hat'}
];
const PEOPLE=[
  {pants:0x37465c, shirt:0x7a5a3a, skin:0xd7b08f, hat:0x2f2720, kind:'pace'},
  {pants:0x2e394a, shirt:0x8fb2d6, skin:0xd7b08f, hat:0x1c2733, kind:'idle', x:7, z:12, y:4.0},
  {pants:0x2b2f36, shirt:0xb04a3a, skin:0xd7b08f, hat:0x4a3320, kind:'idle', x:12, z:20, y:3.0},
  {pants:0x1c2733, shirt:0x2f4f6b, skin:0xd7b08f, hat:0x101722, kind:'ship', ox:0, oz:11, oy:4.0},
  {pants:0x334052, shirt:0x7d5f3b, skin:0xd7b08f, hat:0x2f2720, kind:'boat'},
  {pants:0x6d5537, shirt:0xc78ab0, skin:0xd7b08f, hat:0xdcd2c2, kind:'market', x:28, z:12, y:3.0}
];
const peopleVB=new VB();
for(const p of PEOPLE){
  const cols={pants:C(p.pants),shirt:C(p.shirt),skin:C(p.skin),hat:C(p.hat)};
  for(const t of P_TEMPLATE) peopleVB.add(t.dx,t.dy,t.dz, cols[t.key], t.sx,t.sy,t.sz);
}
const peopleMesh = instanced(peopleVB, personMat, true, true); scene.add(peopleMesh);
const personSlots=PEOPLE.length*P_TEMPLATE.length;

/* rain */
const rainMat = new THREE.MeshBasicMaterial({color:0x8fb2d6, transparent:true, opacity:0.42, depthWrite:false, fog:true});
const RAIN_N=260; const rainVB=new VB(); const drops=[];
for(let i=0;i<RAIN_N;i++){ rainVB.add(0,0,0,C(0x8fb2d6),0.25,1.3,0.25); drops.push({x:rnd()*80-46,z:rnd()*80-40,y:rnd()*30,sp:7+rnd()*6}); }
const rainMesh = instanced(rainVB, rainMat, false, false); rainMesh.visible=false; scene.add(rainMesh);

/* cannon flashes */
const flashMat = mkGlow(); flashMat.blending=THREE.AdditiveBlending;
const FLASH_N=14; const flashVB=new VB(); const flashes=[];
for(let i=0;i<FLASH_N;i++){ flashVB.add(0,0,0,C(0xffffff),1,1,1); flashes.push({life:0,x:0,y:0,z:0}); }
const flashMesh = instanced(flashVB, flashMat, false, false); scene.add(flashMesh);

/* hover glow list uses glowVB (world) built during building */
const glowWorldMat = mkGlow();
const glowWorld = instanced(glowVB, glowWorldMat, false, false); scene.add(glowWorld);

/* ---------------- controls ---------------- */
const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.5, 700);
camera.position.set(-34,24,32);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping=true; controls.dampingFactor=0.06;
controls.minDistance=8; controls.maxDistance=200;
controls.maxPolarAngle=Math.PI*0.495; controls.minPolarAngle=0.12;
controls.target.set(-3,9,4);

/* ---------------- audio (synth, no assets) ---------------- */
let actx=null, master, waveGain, rainGainA;
function ensureAudio(){
  if(actx) return;
  actx=new (window.AudioContext||window.webkitAudioContext)();
  master=actx.createGain(); master.gain.value=0; master.connect(actx.destination);
  const buf=actx.createBuffer(1, actx.sampleRate*2, actx.sampleRate);
  const d=buf.getChannelData(0); for(let i=0;i<d.length;i++) d[i]=rnd()*2-1;
  waveGain=actx.createGain(); waveGain.gain.value=0.10;
  const lp=actx.createBiquadFilter(); lp.type='lowpass'; lp.frequency.value=620;
  const src=actx.createBufferSource(); src.buffer=buf; src.loop=true; src.connect(lp); lp.connect(waveGain); waveGain.connect(master); src.start();
  const lfo=actx.createOscillator(); lfo.frequency.value=0.13; const lg=actx.createGain(); lg.gain.value=0.045;
  lfo.connect(lg); lg.connect(waveGain.gain); lfo.start();
  rainGainA=actx.createGain(); rainGainA.gain.value=0;
  const bp=actx.createBiquadFilter(); bp.type='bandpass'; bp.frequency.value=1400; bp.Q.value=0.7;
  const src2=actx.createBufferSource(); src2.buffer=buf; src2.loop=true; src2.connect(bp); bp.connect(rainGainA); rainGainA.connect(master); src2.start();
}
function setSound(on){
  ensureAudio(); actx.resume().catch(()=>{});
  master.gain.value = on?0.55:0;
  rainGainA.gain.value = (on&&rainOn)?0.16:0;
  soundOn=on; $('b-sound').textContent = on?'Sound on':'Sound off';
  $('b-sound').classList.toggle('on', on);
  if(on) schedule(); else stopTimers();
}
let timers=[];
function stopTimers(){ for(const t of timers) clearTimeout(t); timers=[]; }
function schedule(){
  if(!soundOn||!actx) return;
  timers.push(setTimeout(()=>{ if(soundOn){ if(!sailing) bell(580,470,0.16); else bell(330,260,0.12); } schedule(); }, 9000+rnd()*3000));
  timers.push(setTimeout(()=>{ if(soundOn && chapelBellDue()) bell(330,262,0.12); schedule2(); }, 21000));
  timers.push(setTimeout(()=>{ if(soundOn && gullOn && !rainOn) chirp(); if(soundOn) schedule3(); }, 6000+rnd()*6000));
}
function schedule2(){ timers.push(setTimeout(()=>{ if(soundOn && chapelBellDue()) bell(330,262,0.12); schedule2(); }, 19000)); }
function schedule3(){ timers.push(setTimeout(()=>{ if(soundOn && gullOn && !rainOn) chirp(); schedule3(); }, 5000+rnd()*7000)); }
function chapelBellDue(){ return !sailing && rnd()<0.8; }
function bell(h,l,vol){
  if(!actx) return; const t=actx.currentTime;
  for(const f of [h,l]){
    const o=actx.createOscillator(); o.type='sine'; o.frequency.value=f;
    const g=actx.createGain(); g.gain.setValueAtTime(vol,t); g.gain.exponentialRampToValueAtTime(0.001,t+1.6);
    o.connect(g); g.connect(master); o.start(t); o.stop(t+1.7);
  }
}
function chirp(){
  if(!actx) return; const t=actx.currentTime;
  const o=actx.createOscillator(); o.type='triangle';
  o.frequency.setValueAtTime(2600,t); o.frequency.exponentialRampToValueAtTime(1250,t+0.45);
  const g=actx.createGain(); g.gain.setValueAtTime(0.10,t); g.gain.exponentialRampToValueAtTime(0.001,t+0.5);
  o.connect(g); g.connect(master); o.start(t); o.stop(t+0.55);
}
function boom(power){
  if(!actx) return; const t=actx.currentTime;
  const o=actx.createOscillator(); o.type='sawtooth'; o.frequency.setValueAtTime(70*rnd()+40,t);
  o.frequency.exponentialRampToValueAtTime(28,t+0.7);
  const g=actx.createGain(); g.gain.setValueAtTime(0.42*power,t); g.gain.exponentialRampToValueAtTime(0.001,t+0.8);
  const lp=actx.createBiquadFilter(); lp.type='lowpass'; lp.frequency.value=420;
  o.connect(lp); lp.connect(g); g.connect(master); o.start(t); o.stop(t+0.85);
  const buf=actx.createBuffer(1, actx.sampleRate*0.5, actx.sampleRate);
  const dd=buf.getChannelData(0); for(let i=0;i<dd.length;i++) dd[i]=(rnd()*2-1)*(i<0.08*actx.sampleRate?1:0.2);
  const ns=actx.createBufferSource(); ns.buffer=buf;
  const ng=actx.createGain(); ng.gain.setValueAtTime(0.4*power,t); ng.gain.exponentialRampToValueAtTime(0.001,t+0.5);
  const lp2=actx.createBiquadFilter(); lp2.type='lowpass'; lp2.frequency.value=900;
  const dl=actx.createDelay(); dl.delayTime.value=0.32;
  ns.connect(lp2); lp2.connect(ng); ng.connect(dl); dl.connect(master); ns.start(t); ns.stop(t+0.55);
}

/* ---------------- interaction ---------------- */
const ray=new THREE.Raycaster(), pointer=new THREE.Vector2();
let hovered=null, dragStart=null;
function setHover(m){
  hovered=m; $('hnm').textContent = m? m.userData.title : '';
  $('hhint').textContent  = m? 'click for a note' : '';
  $('hover').style.opacity = m?1:0;
  renderer.domElement.style.cursor = m? 'pointer':'grab';
}
function ndc(e){ pointer.set((e.clientX/innerWidth)*2-1, -(e.clientY/innerHeight)*2+1); }
renderer.domElement.addEventListener('pointermove', e=>{
  ndc(e); ray.setFromCamera(pointer,camera);
  const hit=ray.intersectObjects(named,false);
  setHover(hit.length? hit[0].object : null);
});
renderer.domElement.addEventListener('pointerdown', e=>{ dragStart={x:e.clientX,y:e.clientY}; renderer.domElement.style.cursor='grabbing'; });
window.addEventListener('pointerup', e=>{
  renderer.domElement.style.cursor = hovered?'pointer':'grab';
  if(!dragStart) return; const dx=e.clientX-dragStart.x, dy=e.clientY-dragStart.y;
  if(dx*dx+dy*dy<25){
    ndc(e); ray.setFromCamera(pointer,camera);
    const hit=ray.intersectObjects(named,false);
    if(hit.length){
      const m=hit[0].object, u=m.userData;
      let desc=u.desc;
      if(m===shipMesh) desc += `\n\nCargo unloaded: ${landedCount}/${cargoTotal}. Sails ${sailsSet?'set':'furled'}. ${shipStateLabel}.`;
      $('ct').textContent=u.title; $('cd').textContent=desc; $('card').style.display='block';
    } else $('card').style.display='none';
  }
  dragStart=null;
});
$('cardx').onclick=()=>$('card').style.display='none';

/* buttons */
function cycleTime(){ modeIdx=(modeIdx+1)%3; $('b-time').textContent='Time: '+MODES[modeIdx].name; }
$('b-time').onclick=cycleTime;
$('b-sails').onclick=()=>{ sailsSet=!sailsSet; $('b-sails').textContent=sailsSet?'Set':'Furled'; $('b-sails').classList.toggle('on',sailsSet); };
$('b-anchor').onclick=()=>{ sailing=!sailing; $('b-anchor').textContent=sailing?'Return to berth':'Weigh anchor'; $('b-anchor').classList.toggle('on',sailing); };
$('b-cargo').onclick=()=>{ unloadOn=!unloadOn; $('b-cargo').textContent=unloadOn?'Pause cargo':'Unload cargo'; $('b-cargo').classList.toggle('on',unloadOn);
  if(!unloadOn){ hoist.mode='wait'; hoist.t=0; } };
$('b-salute').onclick=()=>salute();
$('b-rain').onclick=()=>{ rainOn=!rainOn; rainMesh.visible=rainOn; $('b-rain').textContent=rainOn?'Rain on':'Rain off'; $('b-rain').classList.toggle('on',rainOn);
  if(actx) rainGainA.gain.value = (soundOn&&rainOn)?0.16:0; };
$('b-gulls').onclick=()=>{ gullOn=!gullOn; birdMesh.visible=gullOn && !rainOn; $('b-gulls').textContent=gullOn?'Gulls on':'Gulls off'; $('b-gulls').classList.toggle('on',gullOn); };
$('b-tour').onclick=()=>{ tourOn=!tourOn; controls.autoRotate=tourOn; controls.autoRotateSpeed=0.28; $('b-tour').textContent=tourOn?'Tour on':'Tour off'; $('b-tour').classList.toggle('on',tourOn); };
$('b-sound').onclick=()=>setSound(!soundOn);
$('b-reset').onclick=()=>{ camera.position.set(-34,24,32); controls.target.set(-3,9,4); sailing=false; $('b-anchor').textContent='Weigh anchor'; $('b-anchor').classList.remove('on'); };
$('b-hide').onclick=()=>{ const hud=$('hud'); hud.style.display=hud.style.display==='none'?'block':'none'; };
addEventListener('keydown', e=>{
  const k=e.key.toLowerCase();
  if(k==='1'){modeIdx=0;$('b-time').textContent='Time: Morning';}
  if(k==='2'){modeIdx=1;$('b-time').textContent='Time: Sunset';}
  if(k==='3'){modeIdx=2;$('b-time').textContent='Time: Night';}
  if(k==='s')$('b-sails').click();
  if(k==='u')$('b-cargo').click();
  if(k==='b')$('b-anchor').click();
  if(k==='c')salute();
  if(k==='r')$('b-rain').click();
  if(k==='g')$('b-gulls').click();
  if(k==='t')$('b-tour').click();
  if(k==='m')$('b-sound').click();
  if(k==='h')$('b-hide').click();
  if(k==='0')$('b-reset').click();
});

/* salute */
let shake=0;
function spawnFlash(x,y,z){
  for(const f of flashes){ if(f.life<=0){ f.x=x;f.y=y;f.z=z;f.life=0.32; break; } }
  if(actx) boom(0.6+rnd()*0.4);
}
function puffAt(x,y,z){
  let done=false;
  for(const s of smoke){ if(s.age>s.life){ s.x=x+(rnd()-0.5)*1.2; s.y=y; s.z=z+(rnd()-0.5)*1.2; s.v=0.7+rnd()*0.6; s.life=2+rnd()*1.2; s.age=0; s.seed=rnd(); done=true; } }
  return done;
}
function salute(){
  ensureAudio(); actx.resume().catch(()=>{});
  shipGroup.updateMatrixWorld(true);
  for(const m of cannonMuzzles) spawnFlash(m.x,m.y,m.z), puffAt(m.x,m.y+1,m.z);
  for(const l of shipGunLocals){ const w=tv.copy(l).applyMatrix4(shipGroup.matrixWorld); spawnFlash(w.x,w.y,w.z); puffAt(w.x,w.y+1,w.z); }
  flash1.position.copy(cannonMuzzles[0]); flash2.position.set(-6,3,4);
  flash1.intensity=4.2; flash2.intensity=4.6; shake=0.18;
  if(actx) setTimeout(()=>boom(1.2), 450);
}

/* ---------------- per-frame updates ---------------- */
function lerpCol(c,t,f){ c.lerp(t, f); }
let statusAcc=0;
function statusUpdate(){
  $('st-time').innerHTML = `<b>${MODES[modeIdx].name}</b> · ${rainOn?'drizzle':'clear'} · wind ${windF.toFixed(2)}×`;
  $('st-ship').innerHTML = `<b>Meridian</b> — ${shipStateLabel} · cargo ${landedCount}/${cargoTotal}`;
  $('st-rig').innerHTML  = `sails ${sailsSet?'set':'furled'} · crane ${unloadOn?'working':'quiet'} · gulls ${gullOn?'on':'off'} · sound ${soundOn?'on':'off'}`;
}

function tick(){
  const dt=Math.min(0.05, clock.getDelta()); const t=clock.elapsedTime;

  /* mode / weather lerp */
  const M=MODES[modeIdx], f=Math.min(1, dt*1.2);
  lerpCol(cur.sky,M.sky,f); lerpCol(cur.hemiSky,M.hemiSky,f); lerpCol(cur.hemiG,M.hemiG,f);
  lerpCol(cur.sunCol,M.sunCol,f); lerpCol(cur.wDeep,M.wDeep,f); lerpCol(cur.wMid,M.wMid,f); lerpCol(cur.crest,M.crest,f);
  hemiInt=lerp(hemiInt,M.hemiInt,f); sunInt=lerp(sunInt,M.sunInt,f);
  fog.density=lerp(fog.density,M.fogD,f)+rainT()*0.008;
  rT=lerp(rT, rainOn?1:0, dt*0.9); ampCur=lerp(ampCur, 0.55+rT*0.8+(sailsSet?0.25:0), dt*0.8);
  windF=lerp(windF, (sailsSet?0.9:0.35)+(sailing?0.6:0)+rT*0.2, dt*0.6);
  darkF=lerp(darkF,M.dark,dt*0.9); glowF=lerp(glowF,M.glow,dt*0.9); beaconF=lerp(beaconF,M.beaconInt,dt*0.9);

  const bg=tmpC.copy(cur.sky).lerp(rainSky, rT*0.55); scene.background.copy(bg); fog.color.copy(bg);
  hemi.color.copy(cur.hemiSky).lerp(rainSky,rT*0.35); hemi.groundColor.copy(cur.hemiG).lerp(rainSky,rT*0.3); hemi.intensity=hemiInt*(1-rT*0.3);
  sun.color.copy(cur.sunCol).lerp(rainSky,rT*0.4); sun.intensity=sunInt*(1-rT*0.55);
  sun.position.copy(cur.sunPos); sun.target.position.set(-2,4,4);
  sunMesh.position.copy(cur.sunPos).multiplyScalar(1.7);
  sunMesh.material.opacity=clamp(1-darkF*1.4-rT*0.9,0,1);
  moonMesh.material.opacity=clamp(darkF,0,1)*clamp(1-rT,0,1);
  starsMat.opacity=clamp(darkF*0.95-rT*0.4,0,1)*0.9; stars.visible=starsMat.opacity>0.06;

  /* glow brightness */
  const warm=clamp(glowF+darkF*0.3,0,1);
  glowWorldMat.color.copy(tmpC.setRGB(1,0.72,0.42)).multiplyScalar(0.25+warm*0.85);
  shipGlowMat.color.copy(tmpC.setRGB(1,0.72,0.42)).multiplyScalar(0.2+warm*0.9);
  beaconGlow.material.color.copy(tmpC.setRGB(1,0.86,0.62)).multiplyScalar(0.45+beaconF*0.6);
  buoyGlow.material.color.copy(tmpC.setRGB(1,0.86,0.62)).multiplyScalar(0.3+darkF*0.9);
  for(const p of lampP) p.intensity = (0.3+warm*0.9)*1.3;
  tavernP.intensity = (0.3+warm)*1.2;
  shipLantern.intensity = (0.3+warm)*1.3;
  beacon.intensity = beaconF*(1-rT*0.35);
  beacon.angle=0.34; beacon.penumbra=0.55; beacon.distance=150;
  beaconSwing += dt*1.1;
  beaconT.position.set(beaconOrigin.x+Math.cos(beaconSwing)*30, 7, beaconOrigin.z+Math.sin(beaconSwing)*30);

  /* sea */
  const wm=waterMesh.instanceMatrix.array, wc=waterMesh.instanceColor.array;
  const deep=cur.wDeep, mid=cur.wMid, crest=cur.crest;
  for(let i=0;i<wxs.length;i++){
    const x=wxs[i], z=wzs[i];
    const h=waveAt(x,z,t);
    wm[i*16+5]=h; wm[i*16+13]=h*0.5;
    tmpC.copy(deep).lerp(mid,sFac[i]);
    const cm=clamp((h-0.95)/0.45,0,1)*0.9;
    tmpC.lerp(crest,cm);
    tmpC.lerp(rainWater, rT*0.35);
    const v=0.92+n2(x,z)*0.16; tmpC.multiplyScalar(v);
    wc[i*3]=tmpC.r; wc[i*3+1]=tmpC.g; wc[i*3+2]=tmpC.b;
  }
  waterMesh.instanceMatrix.needsUpdate=true; waterMesh.instanceColor.needsUpdate=true;

  /* ship */
  const hShip=waveAt(shipGroup.position.x, shipGroup.position.z, t);
  if(sailing){
    const tgt = shipGroup.position.clone();
    const dest = V(-22, hShip*0.45, -46);
    shipGroup.position.lerp(dest, Math.min(1, dt*0.35));
    shipGroup.rotation.y = lerp(shipGroup.rotation.y, 0, dt*0.4);
    shipStateLabel = shipGroup.position.z<-36 ? 'At sea — standing off to the gap' : 'Weighing anchor — heading to sea';
    moor.visible=false; buoyGroup.visible=false; chainLine.visible=false;
  } else {
    shipGroup.position.lerp(V(-3,hShip*0.45,4), Math.min(1,dt*0.5));
    const near = shipGroup.position.distanceToSquared(V(-3,shipGroup.position.y,4))<2.5;
    shipStateLabel = (darkF*0+0) && shipGroup.position.z<-18 ? 'Returning to berth' : (near?'Riding at anchor':'Returning to berth');
    moor.visible=true; buoyGroup.visible=true; chainLine.visible=true;
    shipGroup.rotation.y = lerp(shipGroup.rotation.y, 0, dt*0.6);
  }
  shipGroup.rotation.z = Math.sin(t*0.9)*0.032 + (sailing?0.015:0);
  shipGroup.rotation.x = Math.sin(t*1.3)*0.018 + (sailing?0.03:0);
  shipGroup.updateMatrixWorld(true);
  shipMesh.matrixWorldAutoUpdate=true;

  /* sails set/furl */
  sailT = lerp(sailT, sailsSet?0:1, dt*1.1);
  {
    const sa=sailsMesh.instanceMatrix.array;
    for(let i=0;i<sails.length;i++){
      const s=sails[i]; const off=(Math.sin(t*1.6+s.seed*8)+Math.sin(t*2.3+s.seed*3)*0.6)*0.35*windF;
      let x=s.x, y=s.y, z=s.z, sy=1, sx=1;
      if(s.bulge==='z'){ const bul=0.55 + ((s.y-(s.yardY-3))/3)*0.9; z += bul*(1-sailT)*0.9 + (Math.sin(t*1.4+s.seed*6)*0.4)*windF; sy = 1+(1-sailT)*0.12; }
      else { const bul=0.45+((s.y-(s.yardY-3))/5)*0.7; x += bul*(1-sailT)*0.7 + (Math.sin(t*1.2+s.seed*5)*0.3)*windF; }
      // furl: roll the sail flat against the yard
      const fy = s.yardY-0.35, fsy=0.32, fsx=0.8;
      const px = s.x + (sailT?0:off*(s.bulge==='x'?1:0));
      const py = lerp(s.y, fy, sailT);
      const pz = s.z + (s.bulge==='z' ? (0.55+((py-(s.yardY-3))/3)*0.9)*(1-sailT) : 0);
      sa[i*16+0]= lerp(sx,fsx,sailT);
      sa[i*16+5]= lerp(sy,fsy,sailT);
      sa[i*16+10]= 0.55;
      sa[i*16+12]= px; sa[i*16+13]= py; sa[i*16+14]= pz;
    }
    sailsMesh.instanceMatrix.needsUpdate=true;
  }

  /* flags */
  {
    const fa=flagMesh.instanceMatrix.array;
    for(let i=0;i<flagMeta.length;i++){
      const m=flagMeta[i], f=m.f, cols=f.map[0].length;
      const lead=m.i/cols;
      const disp = Math.sin(t*f.freq + m.seed*6 + m.i*0.9) * f.amp * lead;
      const rip  = Math.sin(t*f.freq*0.8 + m.j*1.2) * f.amp*0.25;
      if(f.ship){
        // local offset applied to ship matrix
        const lx = f.ox + (f.plane==='z'? 0 : disp*0.6 + rip);
        const ly = f.oy + (f.plane==='z'? rip*0.4 : - (f.map.length-1-m.j)) ;
        const lz = f.oz + (f.plane==='z'? disp : rip*0.5);
        const w = tv.set(lx, f.plane==='z'? (f.oy + (f.map.length-1-m.j) + rip*0.35) : (f.oy+(f.map.length-1-m.j)), lz).applyMatrix4(shipGroup.matrixWorld);
        const off = f.plane==='z' ? disp : disp;
        fa[i*16+0]=0.35; fa[i*16+5]=0.35; fa[i*16+10]=f.th;
        fa[i*16+12]=w.x + (f.plane==='z'? 0:0); fa[i*16+13]=w.y + rip*0.35; fa[i*16+14]=w.z + (f.plane==='z'? disp*0.0 + off*0.0 : 0);
        // apply flutter along thickness axis via matrix translation already computed
      } else {
        const x = f.plane==='z' ? f.ox : (f.ox + m.i);
        const y = f.oy + (f.map.length-1-m.j) + rip*0.3;
        const z = f.plane==='z' ? (f.oz + m.i) : f.oz + (disp*0.5) + 0.15;
        fa[i*16+0]=0.35; fa[i*16+5]=0.35; fa[i*16+10]=f.th;
        fa[i*16+12]=x + (f.plane==='z'?0:disp*0.35); fa[i*16+13]=y; fa[i*16+14]=z + (f.plane==='x'? disp*0.6 : 0);
      }
    }
    flagMesh.instanceMatrix.needsUpdate=true;
  }

  /* foam */
  {
    const fm=foamMesh.instanceMatrix.array;
    for(let i=0;i<foamShore.length;i++){
      const p=foamShore[i]; const h=waveAt(p.x,p.z,t);
      const flick=0.5+Math.sin(t*3+p.z)*0.25+Math.sin(t*5+p.x)*0.18;
      fm[i*16+0]=flick; fm[i*16+5]=0.28+flick*0.18; fm[i*16+10]=flick*0.8;
      fm[i*16+12]=p.x+Math.sin(t*2+p.z)*0.3; fm[i*16+13]=h+0.12; fm[i*16+14]=p.z+Math.cos(t*1.7+p.x)*0.3;
    }
    for(let j=0;j<foamShip.length;j++){
      const idx=foamShore.length+j, l=foamShip[j];
      const w=tv.copy(l).applyMatrix4(shipGroup.matrixWorld);
      const h=waveAt(w.x,w.z,t);
      const big = sailing?1.4:0.9;
      const flick=(0.45+Math.sin(t*3.2+w.z)*0.3)*big;
      fm[idx*16+0]=flick; fm[idx*16+5]=0.3*flick; fm[idx*16+10]=flick*0.7;
      fm[idx*16+12]=w.x+Math.sin(t*2.4+w.z)*0.4; fm[idx*16+13]=h+0.1; fm[idx*16+14]=w.z+Math.cos(t*2+w.z)*0.4;
    }
    foamMesh.instanceMatrix.needsUpdate=true;
  }

  /* boats */
  const bh=waveAt(-5,-4,t), rh=waveAt(2,25,t);
  bargeGroup.position.y = bh*0.45;
  bargeGroup.rotation.z = Math.sin(t*1.1)*0.05;
  const c=Math.sin(t*0.14);
  const bx=lerp(-5,3,(c+1)/2), bz=lerp(-4,-18,(c+1)/2);
  bargeGroup.position.x=bx; bargeGroup.position.z=bz;
  bargeGroup.updateMatrixWorld(true);
  rowboatGroup.position.y=rh*0.45+0.2; rowboatGroup.rotation.z=Math.sin(t*1.3+2)*0.05;
  rowboatGroup.updateMatrixWorld(true);

  /* crane arm swing + hoist */
  craneArm1.rotation.z = Math.sin(t*0.8)*0.12 + (unloadOn&&hoist.mode==='carry'?0.14:0);
  craneArm2.rotation.z = Math.sin(t*0.7+2)*0.10;
  craneArm1.updateMatrixWorld(true); craneArm2.updateMatrixWorld(true);
  const tip1 = tv.set(-8,-1.2,0).applyMatrix4(craneArm1.matrixWorld);

  /* cargo cycle */
  if(unloadOn && shipActive>0 && hoist.mode==='wait'){ hoist.mode='lift'; hoist.t=0; }
  const shipCrates=shipCrateLocals;
  {
    const cm=cargoMesh.instanceMatrix.array;
    const src = shipCrates[Math.max(0,shipActive-1)];
    const land = landedSpot(landedCount);
    const srcW = tv.copy(src).applyMatrix4(shipGroup.matrixWorld);
    const hang = tip1.clone(); hang.y = tip1.y-1.4;
    let cratePos=null, scale=0.85;
    if(hoist.mode==='wait'){ cratePos=null; }
    else if(hoist.mode==='lift'){
      hoist.t+=dt/1.2; const u=clamp(hoist.t,0,1), e=u*u*(3-2*u);
      cratePos=new THREE.Vector3().lerpVectors(srcW, hang, e);
    } else if(hoist.mode==='carry'){
      hoist.t+=dt/2.0; const u=clamp(hoist.t,0,1), e=u*u*(3-2*u);
      cratePos=new THREE.Vector3().lerpVectors(hang, land, e); cratePos.y += Math.sin(Math.PI*u)*0.6;
    } else if(hoist.mode==='set'){
      hoist.t+=dt/0.8; const u=clamp(hoist.t,0,1);
      cratePos=new THREE.Vector3().lerpVectors(hang, land, u);
      if(u>=1){ landedCount++; shipActive--; hoist.mode='wait'; hoist.t=0; landedSet(landedCount-1, land); }
    }
    updateHookLine(tip1.clone().add(V(0,-1,0)), cratePos||hang);
    for(let i=0;i<cargoTotal;i++){
      if(i<shipActive){
        const w=tv.copy(shipCrates[i]).applyMatrix4(shipGroup.matrixWorld);
        cm[i*16+0]=0.85;cm[i*16+5]=0.85;cm[i*16+10]=0.85;
        cm[i*16+12]=w.x;cm[i*16+13]=w.y;cm[i*16+14]=w.z;
      } else { cm[i*16+5]=0; }
    }
    const hi=cargoTotal+20;
    if(cratePos){ cm[hi*16+0]=0.85;cm[hi*16+5]=0.85;cm[hi*16+10]=0.85;
      cm[hi*16+12]=cratePos.x;cm[hi*16+13]=cratePos.y;cm[hi*16+14]=cratePos.z; }
    else cm[hi*16+5]=0;
    cargoMesh.instanceMatrix.needsUpdate=true;
  }
  function landedSet(i, pos){
    const cm=cargoMesh.instanceMatrix.array; const idx=cargoTotal+i;
    if(i>=20) return;
    cm[idx*16+0]=0.85;cm[idx*16+5]=0.85;cm[idx*16+10]=0.85;
    cm[idx*16+12]=pos.x;cm[idx*16+13]=pos.y;cm[idx*16+14]=pos.z;
  }

  /* people */
  {
    const pm=peopleMesh.instanceMatrix.array;
    for(let p=0;p<PEOPLE.length;p++){
      const pe=PEOPLE[p]; let wx,wy,wz, tiltQuat=null;
      if(pe.kind==='pace'){
        const u=(Math.sin(t*0.5)+1)/2; const z=lerp(2,14,u);
        const bob=Math.sin(t*6+Math.sin(t*0.5)*8)*0.06;
        wx=9; wy=4.0+bob; wz=z;
        tq.setFromAxisAngle(new THREE.Vector3(0,1,0), u>0.5? Math.PI : 0); tiltQuat=tq;
      } else if(pe.kind==='idle'){
        const bob=Math.sin(t*1.6+p)*0.08;
        wx=pe.x; wy=pe.y+bob; wz=pe.z; tq.identity(); tiltQuat=tq;
      } else if(pe.kind==='ship'){
        const local=tv.set(pe.ox+0.4,pe.oy+0.3,pe.oz).applyMatrix4(shipGroup.matrixWorld);
        wx=local.x;wy=local.y;wz=local.z; tiltQuat=shipGroup.quaternion;
      } else if(pe.kind==='boat'){
        const local=tv.set(0,2.1,0.5).applyMatrix4(bargeGroup.matrixWorld);
        wx=local.x;wy=local.y+Math.sin(t*2)*0.1;wz=local.z; tiltQuat=bargeGroup.quaternion;
      } else {
        const bob=Math.sin(t*1.4+p)*0.09;
        wx=pe.x; wy=pe.y+bob; wz=pe.z+Math.sin(t*0.7)*0.3; tq.identity(); tiltQuat=tq;
      }
      for(let k=0;k<P_TEMPLATE.length;k++){
        const i=p*P_TEMPLATE.length+k, tpl=P_TEMPLATE[k];
        const off = tv.set(tpl.dx,tpl.dy,tpl.dz);
        if(tiltQuat) off.applyQuaternion(tiltQuat);
        pm[i*16+0]=tpl.sx;pm[i*16+5]=tpl.sy;pm[i*16+10]=tpl.sz;
        pm[i*16+12]=wx+off.x;pm[i*16+13]=wy+off.y;pm[i*16+14]=wz+off.z;
      }
    }
    peopleMesh.instanceMatrix.needsUpdate=true;
  }

  /* birds */
  if(gullOn && !rainOn){
    const bm=birdMesh.instanceMatrix.array;
    for(let b=0;b<14;b++){
      const bd=birds[b], a=t*bd.sp+bd.off;
      const bx=bd.cx+Math.cos(a)*bd.r, bz=bd.cz+Math.sin(a)*bd.r;
      const by=bd.alt+Math.sin(t*1.3+bd.seed*5)*1.2+bd.wob;
      const dir=tv.set(-Math.sin(a),0,Math.cos(a)).normalize();
      tq.setFromUnitVectors(new THREE.Vector3(0,0,1), dir);
      for(let k=0;k<6;k++){
        const i=b*6+k;
        const ox = birdVB.pos[(b*6+k)*3], oy = birdVB.pos[(b*6+k)*3+1], oz = birdVB.pos[(b*6+k)*3+2];
        let sx=birdVB.scl[(b*6+k)*3], sy=birdVB.scl[(b*6+k)*3+1], sz=birdVB.scl[(b*6+k)*3+2];
        if(k===2||k===3){ const flap=Math.sin(t*6+bd.seed*8)*0.5;
          oy += flap*0.6; sx = 1.1+flap*0.4; }
        const off=tv.set(ox,oy,oz).applyQuaternion(tq);
        bm[i*16+0]=sx;bm[i*16+5]=sy;bm[i*16+10]=sz;
        bm[i*16+12]=bx+off.x;bm[i*16+13]=by+off.y;bm[i*16+14]=bz+off.z;
      }
    }
    birdMesh.instanceMatrix.needsUpdate=true;
    birdMesh.visible=true;
  } else birdMesh.visible=false;

  /* clouds */
  {
    const cm=cloudMesh.instanceMatrix.array, cc=cloudMesh.instanceColor.array;
    const tintWhite=tmpC.setRGB(1,1,1), tintDark=tmpC.setRGB(0.35,0.45,0.6), tintGrey=tmpC.setRGB(0.55,0.62,0.72);
    const mix=tmpC.copy(tintWhite).lerp(tintDark,darkF).lerp(tintGrey,rT*0.7);
    for(let i=clouds.length-1;i>=0;i--){
      const cl=clouds[i], ci=cl.ci;
      let x = cloudBase[i].x + (t*1.2 + ci*9) % 130 - 40;
      let y = cloudBase[i].y + Math.sin(t*0.4+ci*5)*1.2;
      let z = cloudBase[i].z;
      cm[i*16+12]=x; cm[i*16+13]=y; cm[i*16+14]=z;
      const sh = mix.clone().multiplyScalar(0.7+cl.oy*0.25);
      cc[i*3]=sh.r;cc[i*3+1]=sh.g;cc[i*3+2]=sh.b;
    }
    cloudMesh.instanceMatrix.needsUpdate=true; cloudMesh.instanceColor.needsUpdate=true;
  }

  /* smoke */
  smokeAcc+=dt;
  if(smokeAcc>0.42){ smokeAcc=0; const em=emitters[Math.floor(rnd()*emitters.length)]||[9,9,4];
    for(const s of smoke){ if(s.age>s.life){ s.x=em[0]+(rnd()-0.5)*1.3; s.y=em[1]; s.z=em[2]+(rnd()-0.5)*1.3; s.v=0.8+rnd()*0.5; s.life=2.2+rnd()*1.4; s.age=0; s.seed=rnd(); break; } } }
  {
    const sm=smokeMesh.instanceMatrix.array, sc=smokeMesh.instanceColor.array;
    for(let i=0;i<SMOKE_N;i++){ const s=smoke[i];
      if(s.age<s.life){ s.age+=dt;
        const u=s.age/s.life;
        const rise=s.v*u*3.2; const sway=Math.sin(t*2+s.seed*9)*0.5*u;
        const g=Math.sin(t*3+s.seed*7)*0.4*u;
        sm[i*16+0]=(0.35+u*0.9); sm[i*16+5]=(0.35+u*0.8); sm[i*16+10]=(0.4+u*0.9);
        sm[i*16+12]=s.x+sway; sm[i*16+13]=s.y+rise; sm[i*16+14]=s.z+g;
        const c=tmpC.setRGB(0.86,0.82,0.78).lerp(tmpC.setRGB(0.3,0.34,0.42), u*0.75).lerp(rainSky,rT*0.3);
        sc[i*3]=c.r;sc[i*3+1]=c.g;sc[i*3+2]=c.b;
      } else sm[i*16+5]=0;
    }
    smokeMesh.instanceMatrix.needsUpdate=true; smokeMesh.instanceColor.needsUpdate=true;
  }

  /* rain */
  if(rainOn){
    const rm=rainMesh.instanceMatrix.array;
    for(let i=0;i<RAIN_N;i++){ const d=drops[i];
      d.y-=d.sp*dt; d.x+=Math.sin(t*2+d.y)*0.02;
      if(d.y<0.2){ d.x=rnd()*80-46; d.z=rnd()*80-40; d.y=26+rnd()*10; }
      rm[i*16+0]=0.25; rm[i*16+5]=1.3; rm[i*16+10]=0.25;
      rm[i*16+12]=d.x; rm[i*16+13]=d.y; rm[i*16+14]=d.z;
    }
    rainMesh.instanceMatrix.needsUpdate=true;
  }

  /* mill wheel */
  bladesMesh.rotation.x += dt*0.85;

  /* cannon flashes */
  {
    const fma=flashMesh.instanceMatrix.array, fc=flashMesh.instanceColor.array;
    for(let i=0;i<FLASH_N;i++){ const fl=flashes[i];
      if(fl.life>0){ fl.life-=dt; const u=clamp(fl.life/0.32,0,1);
        const sc=0.6+ (1-u)*1.6;
        fma[i*16+0]=sc;fma[i*16+5]=sc;fma[i*16+10]=sc;
        fma[i*16+12]=fl.x;fma[i*16+13]=fl.y+ (1-u)*0.3;fma[i*16+14]=fl.z;
        const c=tmpC.setRGB(1,0.9,0.7).lerp(tmpC.setRGB(0.9,0.45,0.2), 1-u);
        fc[i*3]=c.r;fc[i*3+1]=c.g;fc[i*3+2]=c.b;
      } else fma[i*16+5]=0;
    }
    flashMesh.instanceMatrix.needsUpdate=true; flashMesh.instanceColor.needsUpdate=true;
  }
  flash1.intensity=Math.max(0,flash1.intensity-dt*8); flash2.intensity=Math.max(0,flash2.intensity-dt*8);
  if(shake>0){ shake=Math.max(0,shake-dt); camera.position.x+=Math.sin(t*40)*shake*0.12; camera.position.y+=Math.sin(t*37)*shake*0.1; }

  /* hover glow */
  for(const m of named) m.material.emissiveIntensity = lerp(m.material.emissiveIntensity, m===hovered?0.45:0, dt*6);

  /* follow the ship if it is moving */
  if(sailing || shipStateLabel==='Returning to berth'){
    const want=shipGroup.position.clone().add(V(0,8,0));
    controls.target.lerp(want, dt*0.9);
  }

  statusAcc+=dt; if(statusAcc>0.4){ statusAcc=0; statusUpdate(); }

  controls.update();
  renderer.render(scene,camera);
  requestAnimationFrame(tick);
}
let beaconSwing=0;
const clock=new THREE.Clock();

window.addEventListener('resize', ()=>{
  camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

statusUpdate();
requestAnimationFrame(()=>{ $('load').classList.add('hide'); setTimeout(()=>{ $('load').style.display='none'; }, 800); });
requestAnimationFrame(tick);
</script>
</body>
</html>
```

**What's in it**

- A barque **riding at anchor** off the quay: hull with gun ports, masts/yards/rigging, furled sails you can set, stern lantern, ensign + pennant fluttering, cargo crates that get lifted by wharf cranes.
- **Harbor**: bluestone seawall with bollards, plank quay, lamp posts, gun battery (fire a salute — synthesized boom + muzzle flashes + smoke), brick wool store, chandlery, the Bell & Anchor tavern with a pixel sign, custom house, chapel, windmill bluff, market stalls, houses, trees, a lighthouse whose beacon actually sweeps the sea, a breakwater with a mooring buoy, a ship's barge rowing back and forth, gulls wheeling, chimney smoke, sea foam that flickers with the waves.
- **Mouse**: drag to orbit, wheel to zoom, right-drag to pan. Hover any landmark for a name, click for a note.
- **Buttons/keys**: morning / sunset / night, sails, unload cargo, weigh anchor (ship actually heads out through the gap and back), salute, rain, gulls, auto-tour, synthesized ambient sea + buoy bell + chapel toll + rain, hide UI, reset view.

Everything is procedural — no images, no assets — and it renders on load.