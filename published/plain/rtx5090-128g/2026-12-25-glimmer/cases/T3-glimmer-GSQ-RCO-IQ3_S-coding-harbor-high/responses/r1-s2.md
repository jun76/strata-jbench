Paste this entire file into a single HTML file and open it in Chrome. It uses Three.js from a CDN and renders immediately — drag to orbit, scroll to zoom, right-drag to pan.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — A Sailing Ship Calling</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:100%; height:100%; overflow:hidden; background:#87c5e8;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }
  canvas { display:block; }
  .panel {
    position:fixed; z-index:10; color:#fff;
    background:rgba(12,32,48,.55); backdrop-filter: blur(10px);
    border:1px solid rgba(255,255,255,.22); border-radius:14px;
    box-shadow:0 10px 30px rgba(0,0,0,.25); padding:14px 16px;
  }
  #title { top:16px; left:16px; max-width:340px; }
  #title h1 { font-size:22px; letter-spacing:.4px; }
  #title h1 span { color:#ffd95a; }
  #title p { font-size:13px; line-height:1.45; opacity:.92; margin-top:6px; }
  #stats { font-size:12px; opacity:.8; margin-top:6px; }
  #views { left:50%; transform:translateX(-50%); bottom:18px;
    display:flex; gap:8px; align-items:center; padding:10px; }
  #modes { top:16px; right:16px; display:flex; gap:8px; padding:10px; }
  #hint { right:16px; bottom:18px; font-size:12px; padding:10px 12px; }
  button {
    appearance:none; border:1px solid rgba(255,255,255,.25);
    background:rgba(255,255,255,.12); color:#fff; cursor:pointer;
    padding:8px 12px; border-radius:999px; font-size:13px; font-weight:600;
    transition:.18s;
  }
  button:hover { background:rgba(255,255,255,.28); transform:translateY(-1px); }
  button.active { background:#ffd95a; color:#1b2a38; border-color:#ffd95a; }
  .label { font-size:12px; font-weight:700; opacity:.85; margin-right:2px; }
  @media (max-width:760px) {
    #title { max-width:250px; } #hint { display:none; }
    #views { flex-wrap:wrap; justify-content:center; max-width:92vw; }
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>

<div class="panel" id="title">
  <h1>Voxel Harbor <span>⚓</span></h1>
  <p>A sailing ship calling at a harbor — moored between wooden piers,
     lighthouse, warehouses, lanterns, waves and gulls.</p>
  <p id="stats"></p>
</div>

<div class="panel" id="modes">
  <span class="label">TIME</span>
  <button data-mode="day" class="active">☀ Day</button>
  <button data-mode="golden">🌅 Golden</button>
  <button data-mode="night">🌙 Night</button>
</div>

<div class="panel" id="views">
  <span class="label">VIEW</span>
  <button data-view="overview" class="active">Overview</button>
  <button data-view="ship">Ship</button>
  <button data-view="harbor">Harbor</button>
  <button data-view="lighthouse">Lighthouse</button>
  <button data-view="pier">Pier</button>
  <button id="spinBtn" class="active">⟳ Auto-rotate</button>
</div>

<div class="panel" id="hint">Drag&nbsp;•&nbsp;orbit&nbsp;&nbsp;|&nbsp;&nbsp;Scroll&nbsp;•&nbsp;zoom&nbsp;&nbsp;|&nbsp;&nbsp;Right-drag&nbsp;•&nbsp;pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene / Camera ---------- */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c5e8);
scene.fog = new THREE.Fog(0x87c5e8, 85, 190);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 300);
camera.position.set(38, 26, 48);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 6, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 14;
controls.maxDistance = 120;
controls.maxPolarAngle = 1.52;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;

const hemi = new THREE.HemisphereLight(0xbfe3ff, 0x6a5a3a, 0.9);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff2d0, 2.0);
sun.position.set(42, 58, 34);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -60; sun.shadow.camera.right = 60;
sun.shadow.camera.top = 60; sun.shadow.camera.bottom = -60;
sun.shadow.camera.near = 5; sun.shadow.camera.far = 160;
scene.add(sun);

/* ---------- Palette & voxel helpers ---------- */
const C = {
  waterDeep:'#1f6fa5', waterLight:'#399ec6', foam:'#dff3ff',
  sand:'#e2c98a', sand2:'#d9c183', stone:'#9aa3a8', stoneDark:'#6f777d',
  wood:'#8a5a32', woodDark:'#5d3f22', woodLight:'#c79a5b',
  hull:'#7a4a26', hullDark:'#53301a', deck:'#d2b078', gold:'#e3b64f',
  white:'#f4f0e6', cream:'#f6ead0', sail:'#f7efdc', sailShade:'#e9dcb8',
  red:'#c93a32', blue:'#3a6fb5', green:'#4da34a', greenDark:'#2f7a3a',
  yellow:'#ffd95a', black:'#24262a', grey:'#8b9096',
  roofRed:'#b84a3e', roofBlue:'#5d7d9a', roofDark:'#4a4f57', purple:'#7a6aa8'
};
let seed = 42;
const rnd = () => { seed = (seed*1664525 + 1013904223) >>> 0; return seed/4294967296; };

const staticVoxels = [], shipVoxels = [], waterDeep = [], waterLight = [], waterFoam = [];
function addV(list,x,y,z,c){ list.push({x,y,z,c}); }
function boxV(list,x,y,z,sx,sy,sz,c){
  for(let dx=0;dx<sx;dx++) for(let dy=0;dy<sy;dy++) for(let dz=0;dz<sz;dz++)
    addV(list, x+dx, y+dy, z+dz, c);
}
function lineV(list,x1,y1,z1,x2,y2,z2,c){
  const steps = Math.max(Math.abs(x2-x1), Math.abs(y2-y1), Math.abs(z2-z1));
  for(let i=1;i<=steps;i++) addV(list,
    Math.round(x1+(x2-x1)*i/steps), Math.round(y1+(y2-y1)*i/steps),
    Math.round(z1+(z2-z1)*i/steps), c);
}
function makeBarrel(list,x,y,z){
  for(let dy=0;dy<3;dy++) for(let dx=0;dx<2;dx++) for(let dz=0;dz<2;dz++)
    addV(list, x+dx, y+dy, z+dz, dy===1 ? '#6b4423' : C.wood);
}
function makeCrate(list,x,y,z){
  for(let dy=0;dy<2;dy++) for(let dx=0;dx<2;dx++) for(let dz=0;dz<2;dz++)
    addV(list, x+dx, y+dy, z+dz, dy===1 ? C.woodDark : C.woodLight);
}
function lanternPost(list,x,z,baseY){
  for(let y=baseY+1;y<=baseY+3;y++) addV(list,x,y,z,C.black);
  addV(list,x,baseY+4,z,C.yellow);
  addV(list,x,baseY+5,z,C.black);
}

/* ---------- Materials & InstancedMesh builder ---------- */
const materialCache = new Map();
function getMaterial(c){
  if(materialCache.has(c)) return materialCache.get(c);
  const m = new THREE.MeshStandardMaterial({ color:c, roughness:0.88, metalness:0.02 });
  if(c===C.yellow){ m.emissive = new THREE.Color(0xffaa00); m.emissiveIntensity = 0.25; }
  materialCache.set(c,m); return m;
}
function makeInstanced(list, {cast=true, receive=true}={}){
  const map = new Map(); // de-duplicate, last wins
  for(const v of list) map.set(`${v.x},${v.y},${v.z}`, v.c);
  const byColor = new Map();
  for(const [key,c] of map){
    const [x,y,z] = key.split(',').map(Number);
    if(!byColor.has(c)) byColor.set(c, []);
    byColor.get(c).push([x,y,z]);
  }
  const group = new THREE.Group();
  const geo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
  const dummy = new THREE.Object3D();
  for(const [c, positions] of byColor){
    const mesh = new THREE.InstancedMesh(geo, getMaterial(c), positions.length);
    positions.forEach((p,i)=>{ dummy.position.set(p[0],p[1],p[2]); dummy.updateMatrix(); mesh.setMatrixAt(i,dummy.matrix); });
    mesh.castShadow = cast; mesh.receiveShadow = receive;
    mesh.instanceMatrix.needsUpdate = true;
    group.add(mesh);
  }
  return group;
}

/* ---------- Buildings ---------- */
function makeHouse(x,z,w,d,h,wall,roof){
  for(let dy=0;dy<h;dy++){
    const y = 2+dy;
    for(let dx=0;dx<w;dx++) for(let dz=0;dz<d;dz++){
      let col = wall;
      if(dz===d-1 && dy<2 && dx>=Math.floor(w/2)-1 && dx<=Math.floor(w/2)) col = '#4a2f1a';
      else if(dz===d-1 && (dy===1||dy===2) && dx%3===1) col = C.yellow;
      else if(dz===0 && dy===1 && (dx===0||dx===w-1)) col = C.yellow;
      addV(staticVoxels, x+dx, y, z+dz, col);
    }
  }
  for(let lvl=1; lvl<=3; lvl++){
    const x0=x+lvl, x1=x+w-1-lvl, z0=z+lvl, z1=z+d-1-lvl;
    if(x0>x1 || z0>z1) break;
    for(let xx=x0;xx<=x1;xx++) for(let zz=z0;zz<=z1;zz++)
      addV(staticVoxels, xx, 2+h+lvl-1, zz, roof);
  }
  for(let dy=0;dy<=3;dy++) addV(staticVoxels, x+1, 2+h+dy, z+1, C.stoneDark);
}
function makeTree(x,z){
  for(let y=2;y<=4;y++) addV(staticVoxels,x,y,z,C.woodDark);
  for(let dx=-2;dx<=2;dx++) for(let dz=-2;dz<=2;dz++)
    if(!(Math.abs(dx)===2 && Math.abs(dz)===2)) addV(staticVoxels,x+dx,5,z+dz,C.green);
  for(let dx=-1;dx<=1;dx++) for(let dz=-1;dz<=1;dz++) addV(staticVoxels,x+dx,6,z+dz,C.greenDark);
  addV(staticVoxels,x,7,z,C.green); addV(staticVoxels,x+1,7,z,C.green);
  addV(staticVoxels,x,7,z+1,C.green); addV(staticVoxels,x,7,z-1,C.green);
}

/* ---------- Land, quay, piers, lighthouse ---------- */
for(let x=-45;x<=15;x++) for(let z=-35;z<=-15;z++){
  const r = rnd();
  addV(staticVoxels, x, 1, z, z===-15 ? C.stone : (r<0.35 ? C.sand : r<0.7 ? C.sand2 : '#c8b37a'));
}
for(let x=-45;x<=15;x++){
  if((x>=-10&&x<=-6)||(x>=6&&x<=10)) continue; // pier gaps
  addV(staticVoxels, x, 2, -15, C.stoneDark);
}
function makePier(cx){
  for(let x=cx-2;x<=cx+2;x++) for(let z=-14;z<=2;z++)
    addV(staticVoxels, x, 1, z, (z%2===0 ? C.wood : C.woodLight));
  for(const px of [cx-2, cx+2]) for(const pz of [-14,-10,-6,-2,2])
    addV(staticVoxels, px, 0, pz, C.woodDark);
  lanternPost(staticVoxels, cx, 0, 1);
  makeCrate(staticVoxels, cx-2, 2, 1); makeBarrel(staticVoxels, cx+1, 2, 1);
  makeCrate(staticVoxels, cx, 2, -12);
}
makePier(-8); makePier(8);
for(let x=-40;x<=14;x+=8) lanternPost(staticVoxels, x, -14, 1);

makeHouse(-38,-28,10,7,4, '#e8ddd0', C.roofRed);
makeHouse(-24,-28,12,8,5, '#d9c39a', C.roofDark);      // warehouse
makeHouse(-10,-28, 8,6,3, '#f2f0e6', C.roofBlue);
makeHouse(  3,-28, 8,6,4, '#e8d9b8', C.roofRed);
makeHouse( 12,-31, 3,3,2, '#dfe6e0', C.purple);
makeTree(-18,-20); makeTree(-3,-20); makeTree(6,-19); makeTree(-36,-20); makeTree(13,-20);
makeCrate(staticVoxels,-14,2,-18); makeBarrel(staticVoxels,-12,2,-18);
makeBarrel(staticVoxels, 10,2,-18); makeCrate(staticVoxels, -2,2,-17);

// Lighthouse island
for(let x=28;x<=42;x++) for(let z=-30;z<=-18;z++){
  addV(staticVoxels,x,1,z, rnd()<0.5 ? C.stone : '#7d6a52');
  if(x>=31&&x<=39&&z>=-27&&z<=-21) addV(staticVoxels,x,2,z, rnd()<0.5 ? C.sand : C.stone);
}
for(let lvl=0;lvl<10;lvl++){
  const y=3+lvl, col = (lvl%4<2 ? C.white : C.red);
  for(let dx=-2;dx<=2;dx++) for(let dz=-2;dz<=2;dz++)
    if(!(Math.abs(dx)===2&&Math.abs(dz)===2)) addV(staticVoxels,35+dx,y,-24+dz,col);
}
for(let dx=-2;dx<=2;dx++) for(let dz=-2;dz<=2;dz++)
  if(!(Math.abs(dx)===2&&Math.abs(dz)===2)) addV(staticVoxels,35+dx,13,-24+dz,C.black);
for(let dx=-1;dx<=1;dx++) for(let dz=-1;dz<=1;dz++) addV(staticVoxels,35+dx,14,-24+dz,C.yellow);
for(let dx=-1;dx<=1;dx++) for(let dz=-1;dz<=1;dz++) addV(staticVoxels,35+dx,15,-24+dz,C.red);
addV(staticVoxels,35,16,-24,C.red);
makeCrate(staticVoxels,32,3,-21); makeBarrel(staticVoxels,38,3,-21);

// Rocks & a small rowboat
[[24,-10],[25,-9],[26,-10],[-20,10],[-19,11],[-21,10]].forEach(([x,z])=>addV(staticVoxels,x,1,z,C.grey));
for(let x=18;x<=22;x++) for(let z=11;z<=12;z++) addV(staticVoxels,x,1,z,C.woodDark);
for(let x=19;x<=21;x++) addV(staticVoxels,x,2,11,C.wood);
for(let y=2;y<=4;y++) addV(staticVoxels,20,y,11,C.woodDark);
addV(staticVoxels,20,4,12,C.sail); addV(staticVoxels,20,3,12,C.sail);

// Mooring ropes: pier ends -> ship deck
lineV(staticVoxels,-8,2,2,-8,5,4,C.black);
lineV(staticVoxels, 8,2,2, 8,5,4,C.black);

/* ---------- Sailing ship (local coords, centre z=0) ---------- */
const HALF = [4,4,4,4,4,4,4,4,4,4,4,4,3,3,2,1,1];
for(let x=-16;x<=16;x++){
  const half = HALF[Math.abs(x)];
  for(let y=1;y<=4;y++) for(let z=-half;z<=half;z++){
    let col;
    if(y===1) col=C.hullDark; else if(y===2) col=C.hull;
    else if(y===3) col = Math.abs(z)===half ? C.white : C.hull;
    else col = Math.abs(z)===half ? C.gold : C.deck;
    addV(shipVoxels,x,y,z,col);
  }
  if(Math.abs(x)>=13){
    const ch = Math.max(1, half-1);
    for(let z=-ch;z<=ch;z++) addV(shipVoxels,x,5,z,C.deck);
    if(Math.abs(x)>=15) for(let z=-1;z<=1;z++) addV(shipVoxels,x,6,z,C.woodDark);
  }
}
for(let x=-12;x<=12;x++) for(const z of [-HALF[Math.abs(x)], HALF[Math.abs(x)]])
  addV(shipVoxels,x,5,z,C.woodDark);

// Stern cabin & forecastle
boxV(shipVoxels,-13,5,-2,6,3,5,C.woodLight);
for(const x of [-12,-10,-8]){ addV(shipVoxels,x,6,2,C.yellow); addV(shipVoxels,x,6,-2,C.yellow); }
boxV(shipVoxels,-13,8,-2,6,1,5,'#7a3a2e');
boxV(shipVoxels,11,5,-2,4,2,5,C.wood);
boxV(shipVoxels,11,7,-2,4,1,5,C.roofDark);

function makeMast(x, top, yards){
  for(let y=5;y<=top;y++) addV(shipVoxels,x,y,0,C.woodDark);
  boxV(shipVoxels,x-1,5,-1,3,1,3,C.woodDark);
  for(const {y,half} of yards){
    for(let z=-half;z<=half;z++) addV(shipVoxels,x,y,z,C.woodDark);
    for(let dy=1;dy<=4;dy++){
      const sh = Math.max(1, half - (dy>=3 ? 1 : 0));
      for(let z=-sh;z<=sh;z++) addV(shipVoxels,x,y-dy,z, dy%2===0 ? C.sailShade : C.sail);
    }
  }
  for(let dx=1;dx<=3;dx++){ addV(shipVoxels,x+dx,top,0,C.red); addV(shipVoxels,x+dx,top-1,0,C.red); }
}
makeMast( 11, 22, [{y:20,half:5},{y:15,half:5}]);          // fore
makeMast(  0, 27, [{y:25,half:6},{y:20,half:6},{y:15,half:6}]); // main
makeMast(-11, 20, [{y:18,half:4},{y:13,half:4}]);          // mizzen

lineV(shipVoxels, 0,27,0, 16,6,0, C.black); lineV(shipVoxels, 0,27,0,-16,6,0, C.black);
lineV(shipVoxels,11,22,0, 16,6,0, C.black); lineV(shipVoxels,-11,20,0,-16,6,0, C.black);
for(const [mx,top] of [[11,22],[0,27],[-11,20]]){
  lineV(shipVoxels,mx,top,0,mx,5, 4,C.black); lineV(shipVoxels,mx,top,0,mx,5,-4,C.black);
}
makeBarrel(shipVoxels, 5,5, 2); makeBarrel(shipVoxels, 6,5,-2);
makeCrate(shipVoxels,-5,5,-2); makeCrate(shipVoxels,-6,5, 2);
boxV(shipVoxels,4,5, 3,1,1,2,C.black); boxV(shipVoxels,4,5,-3,1,1,2,C.black);
addV(shipVoxels,16,5,0,C.black); addV(shipVoxels,15,5,0,C.black);
addV(shipVoxels,-16,7,0,C.blue); addV(shipVoxels,-15,7,0,C.blue); addV(shipVoxels,-14,7,0,C.blue);

/* ---------- Water ---------- */
function excludedWater(x,z){
  if(z<=-15 && x>=-45 && x<=15) return true;
  if(z>=-15 && z<=2 && ((x>=-10&&x<=-6)||(x>=6&&x<=10))) return true;
  if(z>=3 && z<=13 && x>=-17 && x<=17) return true;
  if(z>=-31 && z<=-17 && x>=27 && x<=43) return true;
  if(z>=10 && z<=13 && x>=17 && x<=23) return true;
  return false;
}
for(let x=-45;x<=45;x++) for(let z=-35;z<=35;z++){
  if(excludedWater(x,z)) continue;
  const r = rnd();
  (r<0.05 ? waterFoam : r<0.48 ? waterLight : waterDeep).push({x,z});
}

/* ---------- Build meshes ---------- */
scene.add(makeInstanced(staticVoxels));

const shipGroup = makeInstanced(shipVoxels);
shipGroup.position.set(0,0,8);
scene.add(shipGroup);

const waterGeo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
const waterMeshes = [];
function makeWater(shade, data){
  const mesh = new THREE.InstancedMesh(waterGeo, getMaterial(shade), data.length);
  const d = new THREE.Object3D();
  data.forEach((p,i)=>{ d.position.set(p.x,0,p.z); d.updateMatrix(); mesh.setMatrixAt(i,d.matrix); });
  mesh.receiveShadow = true; mesh.castShadow = false;
  scene.add(mesh); waterMeshes.push({mesh, data});
}
makeWater(C.waterDeep, waterDeep); makeWater(C.waterLight, waterLight); makeWater(C.foam, waterFoam);

// Lighthouse beam + light
const beamGroup = new THREE.Group(); beamGroup.position.set(35,14,-24); scene.add(beamGroup);
const beamMat = new THREE.MeshBasicMaterial({ color:0xffd95a, transparent:true, opacity:0.14, depthWrite:false, side:THREE.DoubleSide });
for(const s of [1,-1]){
  const g = new THREE.ConeGeometry(5, 22, 16, 1, true); g.translate(0,-11,0);
  const m = new THREE.Mesh(g, beamMat); m.rotation.z = s*Math.PI/2; beamGroup.add(m);
}
const lighthouseLight = new THREE.PointLight(0xffd95a, 0, 38, 2);
lighthouseLight.position.set(35,14,-24); scene.add(lighthouseLight);

// Clouds
const clouds = [];
function makeCloud(cx,cy,cz){
  const list=[];
  for(let dx=-5;dx<=5;dx++) for(let dz=-3;dz<=3;dz++)
    if((dx/5)**2+(dz/3)**2<=0.95 && rnd()<0.85) addV(list,dx,0,dz,C.white);
  for(let dx=-3;dx<=3;dx++) for(let dz=-2;dz<=2;dz++)
    if((dx/3)**2+(dz/2)**2<=0.9 && rnd()<0.7) addV(list,dx,1,dz,C.white);
  const g = makeInstanced(list,{cast:false,receive:false});
  g.position.set(cx,cy,cz); g.userData.speed = 1 + rnd()*0.8; scene.add(g); clouds.push(g);
}
makeCloud(-30,38,-20); makeCloud(5,42,-30); makeCloud(32,37,5); makeCloud(-12,40,20);

// Seagulls
const birds = [];
function makeBird(radius,height,speed,phase){
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.35,0.35,0.9), getMaterial(C.white)); g.add(body);
  const wingGeo = new THREE.BoxGeometry(1.5,0.15,0.3);
  const w = new THREE.Mesh(wingGeo, getMaterial(C.white)); g.add(w);
  const tail = new THREE.Mesh(new THREE.BoxGeometry(0.4,0.15,0.4), getMaterial(C.black));
  tail.position.set(0,0,-0.6); g.add(tail);
  scene.add(g); birds.push({g, radius, height, speed, phase});
}
makeBird(22,19,0.35,0); makeBird(28,22,0.28,2.1); makeBird(18,17,0.42,4.0); makeBird(26,24,0.31,5.2);

document.getElementById('stats').textContent =
  `≈ ${(staticVoxels.length + shipVoxels.length + waterDeep.length + waterLight.length + waterFoam.length).toLocaleString()} voxels · Three.js`;

/* ---------- Modes ---------- */
function setMode(name){
  const yellowMat = materialCache.get(C.yellow);
  if(name==='day'){
    scene.background.set(0x87c5e8); scene.fog.color.set(0x87c5e8);
    sun.color.set(0xfff2d0); sun.intensity = 2.0; hemi.intensity = 0.9;
    renderer.toneMappingExposure = 1.1;
    materialCache.get(C.waterDeep).color.set(C.waterDeep);
    materialCache.get(C.waterLight).color.set(C.waterLight);
    materialCache.get(C.foam).color.set(C.foam);
    yellowMat.emissiveIntensity = 0.25; beamMat.opacity = 0.14; lighthouseLight.intensity = 0;
  } else if(name==='golden'){
    scene.background.set(0xe8a06a); scene.fog.color.set(0xe8a06a);
    sun.color.set(0xff8f4d); sun.intensity = 1.6; hemi.intensity = 0.5;
    renderer.toneMappingExposure = 1.05;
    materialCache.get(C.waterDeep).color.set('#2e7a8a');
    materialCache.get(C.waterLight).color.set('#6fb8c0');
    materialCache.get(C.foam).color.set('#fff0d0');
    yellowMat.emissiveIntensity = 0.8; beamMat.opacity = 0.22; lighthouseLight.intensity = 15;
  } else {
    scene.background.set(0x0e1e35); scene.fog.color.set(0x0e1e35);
    sun.color.set(0x8fb8ff); sun.intensity = 0.3; hemi.intensity = 0.25;
    renderer.toneMappingExposure = 0.95;
    materialCache.get(C.waterDeep).color.set('#123a5e');
    materialCache.get(C.waterLight).color.set('#1d5a7a');
    materialCache.get(C.foam).color.set('#cfe4f5');
    yellowMat.emissiveIntensity = 1.7; beamMat.opacity = 0.35; lighthouseLight.intensity = 45;
  }
  document.querySelectorAll('[data-mode]').forEach(b=>b.classList.toggle('active', b.dataset.mode===name));
}
document.querySelectorAll('[data-mode]').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.mode)));

/* ---------- Camera flights ---------- */
let tween = null;
function flyTo(pos, target){
  tween = { t0: performance.now(), dur: 1300,
    fromPos: camera.position.clone(), toPos: new THREE.Vector3(...pos),
    fromTarget: controls.target.clone(), toTarget: new THREE.Vector3(...target) };
  controls.autoRotate = false;
  document.getElementById('spinBtn').classList.remove('active');
}
const VIEWS = {
  overview: [[38,26,48],[0,6,-2]], ship: [[22,14,34],[0,7,8]],
  harbor: [[-30,18,32],[-10,5,-18]], lighthouse: [[20,16,12],[35,8,-24]],
  pier: [[-18,10,18],[-8,2,-6]]
};
document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>{
  document.querySelectorAll('[data-view]').forEach(x=>x.classList.remove('active'));
  b.classList.add('active'); flyTo(...VIEWS[b.dataset.view]);
}));
const spinBtn = document.getElementById('spinBtn');
spinBtn.addEventListener('click',()=>{
  controls.autoRotate = !controls.autoRotate;
  spinBtn.classList.toggle('active', controls.autoRotate);
});
controls.addEventListener('start', ()=> tween = null);

/* ---------- Animate ---------- */
const dummy = new THREE.Object3D();
const clock = new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;

  if(tween){
    const p = Math.min(1, (performance.now()-tween.t0)/tween.dur);
    const e = p*p*(3-2*p);
    camera.position.lerpVectors(tween.fromPos, tween.toPos, e);
    controls.target.lerpVectors(tween.fromTarget, tween.toTarget, e);
    if(p>=1) tween = null;
  }

  // Ship gently bobbing & pitching
  shipGroup.position.y = Math.sin(t*0.9)*0.07;
  shipGroup.rotation.z = Math.sin(t*0.7)*0.012;
  shipGroup.rotation.x = Math.sin(t*0.6+1)*0.008;

  // Animated water
  for(const {mesh, data} of waterMeshes){
    data.forEach((p,i)=>{
      dummy.position.set(p.x, Math.sin(t*1.3 + p.x*0.35 + p.z*0.27)*0.09, p.z);
      dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
  }

  beamGroup.rotation.y = t*0.6;
  for(const c of clouds){
    c.position.x += dt*c.userData.speed;
    if(c.position.x > 55) c.position.x = -55;
    c.position.y += Math.sin(t*0.5 + c.position.z)*0.002;
  }
  for(const b of birds){
    const a = t*b.speed + b.phase;
    b.g.position.set(Math.cos(a)*b.radius, b.height + Math.sin(t*2+b.phase)*0.5, Math.sin(a)*b.radius + 10);
    b.g.rotation.y = -a;
  }
  controls.update();
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```