```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Voxel Harbor — A Sailing Ship Calling at Harbor</title>
<style>
  *{box-sizing:border-box}
  html,body{margin:0;padding:0;overflow:hidden;height:100%;font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:#87c5e8;color:#fff}
  #app{position:fixed;inset:0}
  canvas{display:block}
  .panel{position:fixed;z-index:10;background:rgba(8,24,40,.58);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border:1px solid rgba(255,255,255,.18);border-radius:16px;padding:14px 16px;box-shadow:0 12px 40px rgba(0,0,0,.28)}
  .title-card{top:18px;left:18px;max-width:380px}
  .title-card h1{margin:0 0 6px;font-size:26px;line-height:1.1;letter-spacing:.2px}
  .title-card h1 span{color:#ffd166}
  .title-card p{margin:0;font-size:14px;line-height:1.45;color:rgba(255,255,255,.88)}
  .badge{display:inline-flex;margin-top:10px;padding:6px 10px;border-radius:999px;background:#ffd166;color:#14293e;font-weight:800;font-size:12px}
  .info-card{top:18px;right:18px;width:230px}
  .info-card h2{margin:0 0 8px;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#ffd166}
  .info-card dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:6px 12px;font-size:13px}
  .info-card dt{color:rgba(255,255,255,.65)}
  .info-card dd{margin:0;font-weight:700;text-align:right}
  .controls{left:18px;bottom:18px;display:flex;flex-wrap:wrap;gap:8px;max-width:min(520px,calc(100vw - 36px))}
  .presets{right:18px;bottom:18px;display:flex;flex-wrap:wrap;gap:8px;justify-content:flex-end;max-width:min(420px,calc(100vw - 36px))}
  .btn{appearance:none;border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.13);color:#fff;padding:9px 13px;border-radius:999px;font-weight:700;font-size:13px;cursor:pointer;transition:.18s}
  .btn:hover{background:rgba(255,255,255,.25);transform:translateY(-1px)}
  .btn.active{background:#ffd166;color:#14293e;border-color:#ffd166}
  .hint{left:50%;transform:translateX(-50%);bottom:18px;padding:8px 12px;font-size:12px;color:rgba(255,255,255,.9);pointer-events:none;white-space:nowrap}
  .vignette{position:fixed;inset:0;pointer-events:none;z-index:5;background:radial-gradient(circle at 50% 42%,transparent 58%,rgba(0,0,0,.18) 100%)}
  @media (max-width:760px){
    .info-card{display:none}
    .hint{display:none}
    .title-card{max-width:calc(100vw - 36px)}
    .presets{left:18px;right:auto;bottom:86px;justify-content:flex-start}
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="app"></div>
<div class="vignette"></div>

<header class="panel title-card">
  <h1>⚓ <span>The Glimmer</span><br>at Harbor</h1>
  <p>A voxel sailing ship calls at a sunlit harbor — wooden piers, a striped lighthouse, fishing boats, market stalls and a village behind the quay.</p>
  <span class="badge">● LIVE 3D VOXEL SCENE</span>
</header>

<aside class="panel info-card">
  <h2>Ship's Log</h2>
  <dl>
    <dt>Vessel</dt><dd>SV Glimmer</dd>
    <dt>Rig</dt><dd>3-masted barque</dd>
    <dt>Sails</dt><dd id="sailStatus">Raised</dd>
    <dt>Harbor</dt><dd>Port Glimmer</dd>
    <dt>Tide</dt><dd>Rising</dd>
    <dt>Weather</dt><dd id="weatherStatus">Sunny</dd>
  </dl>
</aside>

<nav class="panel controls" aria-label="Scene controls">
  <button class="btn" id="btnPause" type="button">⏸ Pause</button>
  <button class="btn active" id="btnRotate" type="button">🔄 Auto-Rotate</button>
  <button class="btn" id="btnSunset" type="button">🌅 Sunset</button>
  <button class="btn" id="btnSails" type="button">⛵ Lower Sails</button>
  <button class="btn" id="btnReset" type="button">⌂ Reset View</button>
</nav>

<nav class="panel presets" aria-label="Camera views">
  <button class="btn active" data-view="overview" type="button">🌊 Overview</button>
  <button class="btn" data-view="ship" type="button">⛵ Ship</button>
  <button class="btn" data-view="lighthouse" type="button">🗼 Lighthouse</button>
  <button class="btn" data-view="dock" type="button">🛥 Dock</button>
</nav>

<div class="panel hint">🖱 Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene ---------- */
const container = document.getElementById('app');
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c5e8);
scene.fog = new THREE.Fog(0x87c5e8, 85, 185);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 400);
camera.position.set(30, 22, 36);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = Math.PI * 0.49;
controls.minDistance = 8;
controls.maxDistance = 115;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.55;

/* ---------- Lights ---------- */
const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x8a6f4d, 0.95);
scene.add(hemi);

const sunLight = new THREE.DirectionalLight(0xfff2cc, 2.4);
sunLight.position.set(32, 42, 24);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -55; sunLight.shadow.camera.right = 55;
sunLight.shadow.camera.top = 55; sunLight.shadow.camera.bottom = -55;
sunLight.shadow.camera.near = 1; sunLight.shadow.camera.far = 130;
sunLight.shadow.bias = -0.0004;
scene.add(sunLight);

const lighthouseLight = new THREE.PointLight(0xffee88, 0.6, 28, 1.2);
lighthouseLight.position.set(-27, 12, -24);
scene.add(lighthouseLight);

/* ---------- Voxel helpers ---------- */
function hashRand(x, y, z){
  const n = Math.sin(x*127.1 + y*311.7 + z*74.7) * 43758.5453;
  return n - Math.floor(n);
}
class VoxelBuilder {
  constructor(){ this.voxels = []; }
  add(x,y,z,color,jitter=0){
    let c = color;
    if(jitter > 0){
      const f = 1 - jitter/2 + hashRand(x,y,z)*jitter;
      const col = new THREE.Color(c); col.multiplyScalar(f); c = col.getHex();
    }
    this.voxels.push({x,y,z,color:c});
  }
  build(material){
    const geo = new THREE.BoxGeometry(0.96,0.96,0.96);
    const mesh = new THREE.InstancedMesh(geo, material, this.voxels.length);
    const dummy = new THREE.Object3D(); const col = new THREE.Color();
    this.voxels.forEach((v,i)=>{
      dummy.position.set(v.x,v.y,v.z); dummy.rotation.set(0,0,0); dummy.scale.set(1,1,1);
      dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix);
      col.setHex(v.color); mesh.setColorAt(i, col);
    });
    mesh.castShadow = true; mesh.receiveShadow = true;
    return mesh;
  }
}
function addBox(b,x0,y0,z0,x1,y1,z1,color,jitter=0){
  for(let y=y0;y<=y1;y++) for(let x=x0;x<=x1;x++) for(let z=z0;z<=z1;z++) b.add(x,y,z,color,jitter);
}
const voxelMat = new THREE.MeshStandardMaterial({ roughness:0.88, metalness:0.04 });
const sailMat  = new THREE.MeshStandardMaterial({ roughness:0.96, metalness:0.0 });
const cloudMat = new THREE.MeshStandardMaterial({ roughness:1.0, metalness:0.0 });

const SHIP_POS = new THREE.Vector3(11, 1, 7);
const SHIP_ROT_Y = -0.35;
const islands = [
  {x:-31, z:13, r:4},
  {x: 32, z:20, r:5}
];

/* ---------- Static world ---------- */
const staticB = new VoxelBuilder();

// Ground: x -38..38, z -38..-12  (top y=1)
for(let x=-38;x<=38;x++){
  for(let z=-38;z<=-12;z++){
    staticB.add(x,0,z, 0x8a6a4a, 0.06);
    let top;
    if(z >= -15 && z <= -13) top = 0x9a958a;
    else if(z === -12) top = 0x7d776c;
    else {
      const h = hashRand(x, 7, z);
      top = h > 0.66 ? 0x58a44a : h > 0.33 ? 0x4d9a43 : 0x63b050;
    }
    staticB.add(x,1,z, top, 0.07);
    if(z >= -22 && z <= -16 && hashRand(x*3.1, 9, z*1.7) > 0.985){
      staticB.add(x,2,z, [0xd94f4f,0xffd166,0xb565d8][Math.floor(hashRand(x,3,z)*3)], 0.05);
    }
  }
}

// Mountains
function makeMountain(b,cx,cz,baseSize,height){
  for(let i=0;i<height;i++){
    const size = baseSize - i*2; if(size<=0) break;
    const x0 = cx-Math.floor(size/2), z0 = cz-Math.floor(size/2);
    const color = i>=height-2 ? 0xf2f6f8 : i>=height-4 ? 0x9aa3a8 : i>=height-6 ? 0x6f7d6a : (i%2 ? 0x5d7d4f : 0x4f7046);
    for(let x=x0;x<x0+size;x++) for(let z=z0;z<z0+size;z++) b.add(x,2+i,z,color,0.07);
  }
}
makeMountain(staticB,-28,-33,9,10);
makeMountain(staticB,  0,-33,11,12);
makeMountain(staticB, 28,-33,9,10);

// Houses
function makeHouse(b,cx,cz,w,d,h,wall,roofColor){
  const x0=cx-Math.floor(w/2), x1=x0+w-1, z0=cz-Math.floor(d/2), z1=z0+d-1;
  for(let y=2;y<2+h;y++) for(let x=x0;x<=x1;x++) for(let z=z0;z<=z1;z++){
    let color = wall;
    if(z===z1){
      if(x===cx && y<2+Math.min(2,h)) color = 0x5a3a22;
      else if((x===x0+1 || x===x1-1) && y===2+Math.floor(h/2)) color = 0xffd94d;
    }
    if((x===x0||x===x1||z===z0||z===z1) && y===2+h-1) color = 0xf5f0e6;
    b.add(x,y,z,color,0.05);
  }
  let rw=w, rd=d, rx0=x0, rz0=z0;
  for(let i=0;i<3;i++){
    const y=2+h+i;
    for(let x=rx0;x<rx0+rw;x++) for(let z=rz0;z<rz0+rd;z++) b.add(x,y,z,roofColor,0.06);
    rx0++; rz0++; rw-=2; rd-=2; if(rw<=0||rd<=0) break;
  }
  b.add(cx+Math.floor(w/2)-1, 2+h+2, cz-1, 0x8a8a8a);
  b.add(cx+Math.floor(w/2)-1, 2+h+3, cz-1, 0x8a8a8a);
}
makeHouse(staticB,-18,-26,6,5,4, 0xe8dcc4, 0xb64a3a);
makeHouse(staticB,-11,-27,5,5,3, 0xf2ede0, 0x4a6fa5);
makeHouse(staticB, -4,-26,6,5,4, 0xf0c9a0, 0x7a4a2a);
makeHouse(staticB,  4,-27,5,5,3, 0xe8dcc4, 0x2f7d5b);
makeHouse(staticB, 11,-26,6,5,4, 0xf7f2e6, 0xb64a3a);
makeHouse(staticB, 18,-27,5,5,3, 0xf0c9a0, 0x4a6fa5);
makeHouse(staticB, 26,-26,6,5,4, 0xe8dcc4, 0x8a5a3a);
makeHouse(staticB, 34,-27,5,5,3, 0xf2ede0, 0x2f7d5b);

// Lighthouse
addBox(staticB,-29,1,-26,-25,2,-22, 0x8a8a8a, 0.06);
for(let y=3;y<=10;y++){
  const c = Math.floor((y-3)/2)%2===0 ? 0xf5f0e6 : 0xd23b2e;
  addBox(staticB,-28,y,-25,-26,y,-23, c, 0.04);
}
addBox(staticB,-29,11,-26,-25,11,-22, 0x333333);
addBox(staticB,-28,12,-25,-26,12,-23, 0xffe066, 0.03);
addBox(staticB,-28,13,-25,-26,13,-23, 0xd23b2e);
staticB.add(-27,14,-24, 0xd23b2e);

// Trees
function makeTree(b,cx,cz){
  addBox(b,cx,2,cz,cx,4,cz, 0x6b4423, 0.05);
  addBox(b,cx-1,5,cz-1,cx+1,5,cz+1, 0x3d7d32, 0.08);
  addBox(b,cx-2,6,cz-2,cx+2,6,cz+2, 0x4c9440, 0.08);
  addBox(b,cx-2,7,cz-1,cx+2,7,cz+1, 0x5aa84a, 0.08);
  addBox(b,cx-1,8,cz-1,cx+1,8,cz+1, 0x63b050, 0.08);
  b.add(cx,9,cz, 0x6cbd55);
}
[[-35,-18],[-14,-19],[7,-19],[23,-19],[35,-18],[-20,-15],[16,-15]].forEach(p=>makeTree(staticB,p[0],p[1]));

// Market stalls
function makeStall(b,cx,cz){
  addBox(b,cx-1,2,cz-1,cx+1,3,cz+1, 0x9a6a3a, 0.05);
  for(let x=cx-2;x<=cx+2;x++) for(let z=cz-1;z<=cz+1;z++)
    b.add(x,4,z, ((x+z)%2===0)?0xd94f4f:0xf5f0e6, 0.04);
  [0xff8c2a,0xd94f4f,0x5aa84a].forEach((c,i)=> b.add(cx-1+i,3,cz+1,c));
}
makeStall(staticB,-1,-14); makeStall(staticB,9,-14);

// Lamps & props
function makeLamp(b,x,z,baseY){
  addBox(b,x,baseY+1,z,x,baseY+3,z, 0x2b2b2b);
  b.add(x,baseY+4,z, 0xffd94d);
}
[-20,-10,0,10,20,30].forEach(x=>makeLamp(staticB,x,-12,1));
[[-6,-10],[-6,2],[-6,10]].forEach(p=>makeLamp(staticB,p[0],p[1],0));
function makeBarrel(b,x,y,z){ b.add(x,y,z,0x7a4a26); b.add(x,y+1,z,0x5a3618); }
function makeCrate(b,x,y,z){ b.add(x,y,z,0xc9a86a,0.05); }
makeBarrel(staticB,-6,1,-8); makeBarrel(staticB,-5,1,-8); makeCrate(staticB,-6,1,-6);
makeCrate(staticB,-4,1,-10); makeCrate(staticB,-4,2,-10); makeCrate(staticB,19,1,-6); makeBarrel(staticB,20,1,-8);

// Main pier + secondary dock
for(let z=-12;z<=14;z++){
  for(let x=-7;x<=-5;x++) staticB.add(x,0,z, (z%2===0)?0x9a6a3a:0x8a5d32, 0.05);
  if(z%4===0){ staticB.add(-7,-1,z,0x4a3320); staticB.add(-5,-1,z,0x4a3320); }
}
for(let z=-12;z<=-4;z++){
  for(let x=18;x<=20;x++) staticB.add(x,0,z, (z%2===0)?0x9a6a3a:0x8a5d32, 0.05);
}

// Crane on main pier
addBox(staticB,-7,1,2,-7,7,2, 0x6b4423, 0.05);
addBox(staticB,-7,7,2,1,7,2, 0x6b4423, 0.04);
[[-7,3],[-6,4],[-5,5],[-4,6]].forEach(p=>staticB.add(p[0],p[1],2,0x6b4423));
addBox(staticB,1,4,2,1,6,2, 0x333333); makeCrate(staticB,1,3,2);

// Fishing boats
function makeFishingBoat(b,cx,cz){
  for(let z=-2;z<=2;z++){
    addBox(b,cx-1,0,cz+z,cx+1,0,cz+z, 0x93332a);
    b.add(cx-1,1,cz+z,0x5a3220); b.add(cx+1,1,cz+z,0x5a3220);
    if(z!==-2 && z!==2) b.add(cx,1,cz+z,0xd9b06a);
  }
  addBox(b,cx-1,2,cz-1,cx,2,cz, 0x9a6a3a);
  addBox(b,cx,2,cz+1,cx,5,cz+1, 0x6b4423);
  addBox(b,cx-1,3,cz,cx+1,4,cz, 0xf7ecd2, 0.03);
}
makeFishingBoat(staticB,-16,6); makeFishingBoat(staticB,20,10);

// Islands
function makeIsland(b,cx,cz,r){
  for(let dx=-r;dx<=r;dx++) for(let dz=-r;dz<=r;dz++){
    if(dx*dx+dz*dz<=r*r){
      b.add(cx+dx,0,cz+dz, 0x7a6a5a, 0.06);
      b.add(cx+dx,1,cz+dz, (dx*dx+dz*dz>r*r-2r+1)?0x7a6a5a:0x58a44a, 0.07);
    }
  }
  makeTree(b,cx,cz);
}
islands.forEach(i=>makeIsland(staticB,i.x,i.z,i.r));

scene.add(staticB.build(voxelMat));

/* ---------- Water (animated) ---------- */
function isWaterSkipped(x,z){
  if(x>=-7 && x<=-5 && z>=-12 && z<=14) return true;
  if(x>=18 && x<=20 && z>=-12 && z<=-4) return true;
  for(const i of islands) if(Math.hypot(x-i.x,z-i.z) <= i.r+0.5) return true;
  const dx=x-SHIP_POS.x, dz=z-SHIP_POS.z;
  const lx= dx*Math.cos(0.35)+dz*Math.sin(0.35);
  const lz=-dx*Math.sin(0.35)+dz*Math.cos(0.35);
  if(Math.abs(lx)<=4.5 && Math.abs(lz)<=12.5) return true;
  if(Math.abs(x+16)<=2 && Math.abs(z-6)<=3.5) return true;
  if(Math.abs(x-20)<=2 && Math.abs(z-10)<=3.5) return true;
  return false;
}
const waterPositions=[];
for(let x=-38;x<=38;x++) for(let z=-11;z<=33;z++){
  if(isWaterSkipped(x,z)) continue;
  const h=hashRand(x,5,z);
  const color = z<=-10 ? 0x4fb0e0 : h>0.85 ? 0x3aa0d8 : h>0.5 ? 0x2e8ac4 : 0x257ab0;
  waterPositions.push({x,z,phase:h*Math.PI*2,color});
}
const waterMat = new THREE.MeshStandardMaterial({ roughness:0.28, metalness:0.08 });
const waterMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(0.97,0.5,0.97), waterMat, waterPositions.length);
{
  const dummy=new THREE.Object3D(), col=new THREE.Color();
  waterPositions.forEach((p,i)=>{ dummy.position.set(p.x,0,p.z); dummy.updateMatrix(); waterMesh.setMatrixAt(i,dummy.matrix); col.setHex(p.color); waterMesh.setColorAt(i,col); });
}
waterMesh.receiveShadow=true; waterMesh.castShadow=false;
scene.add(waterMesh);

/* ---------- The sailing ship ---------- */
const shipGroup = new THREE.Group();
shipGroup.position.copy(SHIP_POS); shipGroup.rotation.y = SHIP_ROT_Y;
scene.add(shipGroup);

const hullB = new VoxelBuilder();
function halfWidth(z){ const a=Math.abs(z); return a>=11?1 : a>=9?2 : 3; }
for(let z=-11;z<=11;z++){
  const hw=halfWidth(z);
  for(let y=-1;y<=2;y++) for(let x=-hw;x<=hw;x++){
    if(y===-1 && Math.abs(x)>hw-1) continue;
    if(y===2 && Math.abs(x)<hw) continue;
    let c = y===-1?0x93332a : y===0?0x5a3220 : y===1?(Math.abs(x)===hw?0xf5f0e6:0x5a3220) : 0x3d2314;
    hullB.add(x,y,z,c,0.05);
  }
  for(let x=-(hw-1);x<=hw-1;x++) hullB.add(x,2,z, ((x+z)%2===0)?0xc49a5b:0xb8894d, 0.03);
  if(hw>=2){
    const rail = Math.abs(z)>=10 ? 0xd9a441 : 0x3d2314;
    hullB.add(-hw,3,z,rail); hullB.add(hw,3,z,rail);
  }
}
for(let z=-10;z<=10;z++) hullB.add(0,-2,z,0x3d2314);
// Stern castle + bow forecastle
addBox(hullB,-2,3,-11,2,4,-9, 0x6b4423, 0.05);
[-1,0,1].forEach(x=>hullB.add(x,3,-8,0xffd94d));
addBox(hullB,-1,3,10,1,3,11, 0x6b4423, 0.05);
// Bowsprit
for(let i=0;i<=6;i++) hullB.add(0, 3+Math.floor(i/2), 12+i, 0x6b4423, 0.04);
// Masts & yards
const masts=[{z:8,top:14},{z:0,top:16},{z:-8,top:12}];
masts.forEach(m=>{ for(let y=3;y<=m.top;y++) hullB.add(0,y,m.z,0x6b4423,0.05); });
function addYard(b,y,z,len){ for(let x=-Math.floor(len/2);x<=Math.floor(len/2);x++) b.add(x,y,z,0x6b4423,0.04); }
addYard(hullB,8,8,7); addYard(hullB,13,8,6);
addYard(hullB,9,0,9); addYard(hullB,15,0,7);
addYard(hullB,8,-8,7);
// Flag (stays with mast, not with lowering sails)
hullB.add(1,15,0,0xd23b2e); hullB.add(2,15,0,0xd23b2e); hullB.add(3,15,0,0xd23b2e); hullB.add(2,14,0,0xd23b2e);
// Deck props: cannons, crates, barrels, lifeboat, lanterns
[-6,-3,0,3,6].forEach(z=>{ hullB.add(-2,3,z,0x222222); hullB.add(-3,3,z,0x333333); hullB.add(2,3,z,0x222222); hullB.add(3,3,z,0x333333); });
addBox(hullB,-1,3,7,1,3,8, 0xc9a86a, 0.05);
hullB.add(-2,3,-5,0x7a4a26); hullB.add(2,3,-6,0x7a4a26);
addBox(hullB,-1,3,4,1,3,5, 0xf5f0e6);
[-6,0,6].forEach(z=>{ hullB.add(-3,4,z,0xffd94d); hullB.add(3,4,z,0xffd94d); });
shipGroup.add(hullB.build(voxelMat));

// Sails (separate so they can be lowered)
const sailB = new VoxelBuilder();
function addSquareSail(sb,z,y0,y1,halfW){
  for(let y=y0;y<=y1;y++) for(let x=-halfW;x<=halfW;x++){
    const c = (y===y0||y===y1||Math.abs(x)===halfW) ? 0xe6d3a3 : (y%2===0?0xf7ecd2:0xf2e3bd);
    sb.add(x,y,z,c,0.03);
  }
}
addSquareSail(sailB,7,4,7,2);   addSquareSail(sailB,7,10,12,2);   // fore
addSquareSail(sailB,-1,4,8,3);  addSquareSail(sailB,-1,11,14,3);  // main
addSquareSail(sailB,-9,4,7,2);                                   // mizzen
for(let dz=0;dz<=6;dz++){ // jib triangle
  const z=12+dz, topY=13-dz, hw=Math.max(0,2-Math.floor(dz/2));
  for(let y=4;y<topY;y++) for(let x=-hw;x<=hw;x++) sailB.add(x,y,z,0xf7ecd2,0.03);
}
for(let dz=0;dz<=5;dz++){ // stern gaff triangle
  const z=-10-dz, topY=8-dz, hw=Math.max(0,2-Math.floor(dz/2));
  for(let y=4;y<topY;y++) for(let x=-hw;x<=hw;x++) sailB.add(x,y,z,0xf2e3bd,0.03);
}
const sailGroup = new THREE.Group();
sailGroup.add(sailB.build(sailMat));
shipGroup.add(sailGroup);

// Rigging lines
{
  const pts=[];
  const line=(a,b)=>pts.push(a[0],a[1],a[2], b[0],b[1],b[2]);
  const tops=[[0,15,8],[0,17,0],[0,13,-8]];
  tops.forEach(t=>{ line(t,[0,6,18]); line(t,[0,4,-12]); line(t,[-3,3,8]); line(t,[3,3,-8]); });
  line(tops[0],tops[1]); line(tops[1],tops[2]);
  const geo=new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pts,3));
  shipGroup.add(new THREE.LineSegments(geo, new THREE.LineBasicMaterial({color:0x222222, transparent:true, opacity:0.7})));
}

/* ---------- Clouds, buoys, gulls, sun, beam ---------- */
const cloudB=new VoxelBuilder();
function makeCloud(b,cx,cy,cz,w){
  for(let dx=-w;dx<=w;dx++) for(let dz=-1;dz<=1;dz++) if(hashRand(dx*3,cx,dz*5+cz)>0.22) b.add(cx+dx,cy,cz+dz,0xffffff,0.04);
  for(let dx=-w+1;dx<w;dx++) b.add(cx+dx,cy+1,cz,0xffffff,0.04);
  if(hashRand(cx,1,cz)>0.5) b.add(cx,cy+2,cz,0xf0f6fb);
}
[[-28,20,-18,4],[-8,22,-24,5],[14,19,-16,4],[30,23,-20,5],[0,24,8,4],[-18,21,12,3]].forEach(c=>makeCloud(cloudB,c[0],c[1],c[2],c[3]));
const cloudGroup=new THREE.Group(); cloudGroup.add(cloudB.build(cloudMat)); scene.add(cloudGroup);

const sunMesh=new THREE.Mesh(new THREE.BoxGeometry(4,4,4), new THREE.MeshBasicMaterial({color:0xffdd55}));
sunMesh.position.set(-38,34,-58); scene.add(sunMesh);

const beamPivot=new THREE.Group(); beamPivot.position.set(-27,12,-24); scene.add(beamPivot);
{
  const beam=new THREE.Mesh(new THREE.CylinderGeometry(4.5,0.6,24,20,1,true),
    new THREE.MeshBasicMaterial({color:0xfff2a0, transparent:true, opacity:0.18, side:THREE.DoubleSide, depthWrite:false}));
  beam.rotation.z=-Math.PI/2; beam.position.x=12; beamPivot.add(beam);
}

function makeBuoy(x,z){
  const g=new THREE.Group(); g.position.set(x,0,z);
  const base=new THREE.Mesh(new THREE.BoxGeometry(1.15,1.15,1.15), new THREE.MeshStandardMaterial({color:0xd23b2e,roughness:.7}));
  const top=new THREE.Mesh(new THREE.BoxGeometry(0.7,0.6,0.7), new THREE.MeshStandardMaterial({color:0xffffff,roughness:.7}));
  base.castShadow=true; top.position.y=0.85; g.add(base,top); scene.add(g); return {group:g, phase:Math.random()*6.28};
}
const buoys=[makeBuoy(-12,16), makeBuoy(16,18), makeBuoy(-20,26)];

const gulls=[];
function makeGull(cx,cz,radius,speed,offset){
  const g=new THREE.Group();
  const mat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.8});
  const body=new THREE.Mesh(new THREE.BoxGeometry(0.9,0.3,0.5),mat); g.add(body);
  const wl=new THREE.Mesh(new THREE.BoxGeometry(1.3,0.14,0.45),mat); wl.position.x=-0.95; g.add(wl);
  const wr=new THREE.Mesh(new THREE.BoxGeometry(1.3,0.14,0.45),mat); wr.position.x= 0.95; g.add(wr);
  scene.add(g); gulls.push({group:g,wingL:wl,wingR:wr,cx,cz,radius,speed,offset});
}
makeGull(0,-4,13,0.35,0); makeGull(-8,2,17,0.28,2.1); makeGull(12,4,11,0.42,4.2);

/* ---------- State & UI ---------- */
const state={ paused:false, autoRotate:true, sunset:false, sailsRaised:true, sailY:0, sailTarget:0 };
const $=id=>document.getElementById(id);
let tween=null;

function flyTo(pos, target){
  tween={ t:0, dur:1.35,
    fromPos:camera.position.clone(), toPos:new THREE.Vector3(...pos),
    fromTarget:controls.target.clone(), toTarget:new THREE.Vector3(...target) };
  controls.enabled=false; controls.autoRotate=false;
}
function ease(t){ return t<0.5 ? 4*t*t*t : 1-Math.pow(-2*t+2,3)/2; }

const views={
  overview:[[30,22,36],[0,3,-2]],
  ship:[[20,8,20],[11,4,7]],
  lighthouse:[[-18,10,-14],[-27,8,-24]],
  dock:[[4,7,18],[-6,3,0]]
};
document.querySelectorAll('[data-view]').forEach(btn=>{
  btn.addEventListener('click',()=>{
    document.querySelectorAll('[data-view]').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    const v=views[btn.dataset.view]; if(v) flyTo(v[0],v[1]);
  });
});

$('btnPause').addEventListener('click',e=>{
  state.paused=!state.paused;
  e.currentTarget.textContent = state.paused ? '▶ Resume' : '⏸ Pause';
  e.currentTarget.classList.toggle('active', state.paused);
});
$('btnRotate').addEventListener('click',e=>{
  state.autoRotate=!state.autoRotate; controls.autoRotate=state.autoRotate;
  e.currentTarget.classList.toggle('active', state.autoRotate);
});
$('btnReset').addEventListener('click',()=>flyTo(views.overview[0], views.overview[1]));

$('btnSunset').addEventListener('click',e=>{
  state.sunset=!state.sunset;
  e.currentTarget.classList.toggle('active', state.sunset);
  e.currentTarget.textContent = state.sunset ? '☀️ Daytime' : '🌅 Sunset';
  $('weatherStatus').textContent = state.sunset ? 'Golden hour' : 'Sunny';
  if(state.sunset){
    scene.background.set(0xff9a5c); scene.fog.color.set(0xff9a5c);
    sunLight.color.set(0xff8a4a); sunLight.intensity=2.0; sunLight.position.set(-28,16,28);
    hemi.color.set(0xffb080); hemi.groundColor.set(0x664433); hemi.intensity=0.65;
    sunMesh.material.color.set(0xff5a2a); sunMesh.position.y=12;
    lighthouseLight.intensity=3;
  } else {
    scene.background.set(0x87c5e8); scene.fog.color.set(0x87c5e8);
    sunLight.color.set(0xfff2cc); sunLight.intensity=2.4; sunLight.position.set(32,42,24);
    hemi.color.set(0xbfd9ff); hemi.groundColor.set(0x8a6f4d); hemi.intensity=0.95;
    sunMesh.material.color.set(0xffdd55); sunMesh.position.y=34;
    lighthouseLight.intensity=0.6;
  }
});

$('btnSails').addEventListener('click',e=>{
  state.sailsRaised=!state.sailsRaised;
  state.sailTarget = state.sailsRaised ? 0 : -4.4;
  e.currentTarget.textContent = state.sailsRaised ? '⛵ Lower Sails' : '⛵ Raise Sails';
  $('sailStatus').textContent = state.sailsRaised ? 'Raised' : 'Lowered';
});

/* ---------- Animation ---------- */
const clock=new THREE.Clock();
const animDummy=new THREE.Object3D();
let animTime=0;

function animate(){
  requestAnimationFrame(animate);
  const delta=Math.min(clock.getDelta(), 0.05);
  if(!state.paused) animTime+=delta;

  // Water
  waterPositions.forEach((p,i)=>{
    animDummy.position.set(p.x, -0.08 + Math.sin(animTime*1.25 + p.phase + p.x*0.25 + p.z*0.3)*0.12, p.z);
    animDummy.rotation.set(0,0,0); animDummy.scale.set(1,1,1);
    animDummy.updateMatrix(); waterMesh.setMatrixAt(i, animDummy.matrix);
  });
  waterMesh.instanceMatrix.needsUpdate=true;

  // Ship bobbing
  shipGroup.position.y = SHIP_POS.y + Math.sin(animTime*1.1)*0.16;
  shipGroup.rotation.z = Math.sin(animTime*0.7)*0.02;
  shipGroup.rotation.x = Math.cos(animTime*0.9)*0.015;
  shipGroup.rotation.y = SHIP_ROT_Y + Math.sin(animTime*0.3)*0.012;

  // Sails lowering / raising
  state.sailY += (state.sailTarget - state.sailY) * Math.min(1, delta*2.2);
  sailGroup.position.y = state.sailY;

  cloudGroup.position.x = Math.sin(animTime*0.06)*4;
  cloudGroup.position.z = Math.cos(animTime*0.04)*2;
  beamPivot.rotation.y += delta*0.6;

  buoys.forEach(b=>{
    b.group.position.y = Math.sin(animTime*1.4 + b.phase)*0.18;
    b.group.rotation.z = Math.sin(animTime*1.1 + b.phase)*0.1;
  });

  gulls.forEach(g=>{
    const a=animTime*g.speed + g.offset;
    g.group.position.set(g.cx + Math.cos(a)*g.radius, 14 + Math.sin(animTime*0.8+g.offset)*1.2, g.cz + Math.sin(a)*g.radius);
    g.group.rotation.y = -a;
    const flap = Math.sin(animTime*9 + g.offset)*0.45;
    g.wingL.rotation.z = flap; g.wingR.rotation.z = -flap;
  });

  // Camera fly-to tween
  if(tween){
    tween.t += delta / tween.dur;
    const e = ease(Math.min(tween.t,1));
    camera.position.lerpVectors(tween.fromPos, tween.toPos, e);
    controls.target.lerpVectors(tween.fromTarget, tween.toTarget, e);
    if(tween.t>=1){ tween=null; controls.enabled=true; controls.autoRotate=state.autoRotate; }
  }

  controls.update();
  renderer.render(scene, camera);
}
animate();

window.addEventListener('resize',()=>{
  camera.aspect = window.innerWidth/window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
</script>
</body>
</html>
```