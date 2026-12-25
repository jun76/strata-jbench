Here is a complete, single-file voxel harbor scene — just paste it into an `.html` file and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; overflow: hidden; font-family: ui-sans-system, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif; background: #87ceeb; color: #123; }
  #scene { position: fixed; inset: 0; }
  canvas { display: block; }

  .glass {
    position: fixed; z-index: 10;
    background: rgba(255,255,255,.78);
    backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,.8);
    box-shadow: 0 12px 32px rgba(0,40,80,.18);
    border-radius: 18px;
  }
  #titleCard { top: 18px; left: 18px; padding: 16px 18px; max-width: 350px; }
  #titleCard h1 { margin: 0 0 6px; font-size: 24px; line-height: 1.15; letter-spacing: -.02em; }
  #titleCard p { margin: 0; font-size: 14px; line-height: 1.5; color: #38506a; }
  .badge {
    display: inline-block; margin-top: 12px; padding: 6px 10px;
    border-radius: 999px; background: #ffe9a8; color: #5a4300;
    font-size: 12px; font-weight: 700; letter-spacing: .02em;
  }
  body.sunset .glass { background: rgba(255,214,190,.82); }
  body.sunset .badge { background: #ffb56b; color: #4a2000; }

  #tag { top: 18px; right: 18px; padding: 9px 13px; font-size: 13px; font-weight: 700; }
  #tag span { opacity: .65; font-weight: 500; }

  #controls {
    left: 50%; bottom: 20px; transform: translateX(-50%);
    display: flex; gap: 8px; padding: 10px; flex-wrap: wrap; justify-content: center;
  }
  button {
    border: 0; cursor: pointer; border-radius: 999px;
    padding: 10px 15px; font-size: 14px; font-weight: 700;
    background: #fff; color: #173a5e;
    box-shadow: 0 4px 12px rgba(0,40,80,.14);
    transition: transform .12s ease, background .15s ease, color .15s ease;
  }
  button:hover { transform: translateY(-1px); background: #eaf5ff; }
  button.active { background: #ffcf5e; color: #4a3000; }
  button.primary { background: #1f7ac2; color: white; }
  button.primary:hover { background: #18689f; }

  #hint {
    right: 18px; bottom: 20px; padding: 10px 13px;
    font-size: 13px; color: #38506a;
  }
  @media (max-width: 760px) {
    #titleCard { max-width: calc(100vw - 36px); }
    #tag, #hint { display: none; }
    #controls { bottom: 12px; width: calc(100vw - 24px); }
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
<div id="scene"></div>

<div id="titleCard" class="glass">
  <h1>⚓ A Sailing Ship<br>Calling at a Harbor</h1>
  <p>A voxel tall ship moored beside a timber pier — with lighthouse, cottages, bobbing waves, clouds and gulls.</p>
  <span class="badge"><span id="voxelCount">…</span> voxels</span>
</div>

<div id="tag" class="glass">Voxel Art <span>· Three.js · OrbitControls</span></div>

<div id="controls" class="glass">
  <button id="modeBtn" class="primary">🌇 Sunset</button>
  <button id="sailsBtn" class="active">⛵ Sails Up</button>
  <button id="rotateBtn">🔄 Auto-Rotate</button>
  <button id="resetBtn">⌂ Reset View</button>
</div>

<div id="hint" class="glass">🖱 Drag to orbit · Scroll to zoom · Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- deterministic random ---------- */
let _seed = 1234567;
function rnd(){ _seed = (_seed * 1664525 + 1013904223) >>> 0; return _seed / 4294967296; }
function pick(a){ return a[Math.floor(rnd() * a.length)]; }
function rint(min, max){ return min + Math.floor(rnd() * (max - min + 1)); }

/* ---------- renderer / scene / camera ---------- */
const container = document.getElementById('scene');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x87ceeb, 65, 125);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 300);
const HOME_POS = new THREE.Vector3(26, 18, 32);
const HOME_TARGET = new THREE.Vector3(0, 3, 0);
camera.position.copy(HOME_POS);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(HOME_TARGET);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 85;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotateSpeed = 1.0;

/* ---------- lights ---------- */
const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x3a6b4f, 0.95);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2cc, 1.7);
sun.position.set(24, 32, 16);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -42; sun.shadow.camera.right = 42;
sun.shadow.camera.top = 42; sun.shadow.camera.bottom = -42;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 110;
scene.add(sun);

const lanternLight = new THREE.PointLight(0xffdf5a, 14, 26, 1.6);
lanternLight.position.set(-12, 10, -19);
scene.add(lanternLight);

/* ---------- voxel builder ---------- */
function createVoxelGroup(list){
  const group = new THREE.Group();
  const byColor = new Map();
  for (const v of list){
    if (!byColor.has(v.c)) byColor.set(v.c, []);
    byColor.get(v.c).push(v);
  }
  const geo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
  for (const [color, items] of byColor){
    const mat = new THREE.MeshLambertMaterial({ color });
    const mesh = new THREE.InstancedMesh(geo, mat, items.length);
    const m = new THREE.Matrix4();
    items.forEach((it, i) => { m.setPosition(it.x, it.y, it.z); mesh.setMatrixAt(i, m); });
    mesh.instanceMatrix.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    group.add(mesh);
  }
  return group;
}

/* ---------- static world ---------- */
const W = [];
const wv = (x,y,z,c) => W.push({x,y,z,c});

const waterColors = ['#2e8bd1','#2a7fc6','#3596dc','#2372b4','#3aa0e0'];
for (let x=-24; x<=38; x++) for (let z=-27; z<=27; z++){
  if (x <= -10 && z >= -23 && z <= 23) continue;              // land
  if (x >= -10 && x <= -1 && z >= -3 && z <= 3) continue;     // under pier
  let c = pick(waterColors);
  if (rnd() < 0.05) c = '#7ec8f5';
  wv(x, -1, z, c);
  if (rnd() < 0.05) wv(x, 0, z, '#dff3ff');                    // wave crest
}

/* deep-water base plane */
const basePlane = new THREE.Mesh(
  new THREE.PlaneGeometry(130, 90),
  new THREE.MeshLambertMaterial({ color: 0x174f86 })
);
basePlane.rotation.x = -Math.PI / 2;
basePlane.position.y = -1.6;
basePlane.receiveShadow = true;
scene.add(basePlane);

/* land */
const grass = ['#5da24a','#57a040','#66b254','#4f9440'];
for (let x=-24; x<=-10; x++) for (let z=-23; z<=23; z++){
  wv(x, -1, z, '#7a5230'); // dirt
  const isPath = (z >= -2 && z <= 2 && x >= -16) || (x >= -13 && x <= -12 && z >= 0 && z <= 8);
  if (x === -10) wv(x, 0, z, pick(['#d9c090','#cbb382']));
  else if (isPath) wv(x, 0, z, pick(['#d9c090','#cbb382','#e2cd9e']));
  else wv(x, 0, z, pick(grass));
}

/* pier */
for (let x=-10; x<=-1; x++) for (let z=-3; z<=3; z++){
  const edge = (x === -10 || x === -1 || z === -3 || z === 3);
  wv(x, 0, z, edge ? '#6b4526' : pick(['#8a613a','#7d5633','#946a40']));
}
for (const px of [-9,-5,-1]) for (const pz of [-3,0,3]) wv(px, -1, pz, '#4a2f18');
for (const px of [-9,-5,-1]) for (const pz of [-3,3]) wv(px, 1, pz, '#2b2b2b');
function lamp(x,z){
  wv(x,1,z,'#3a3a3a'); wv(x,2,z,'#3a3a3a'); wv(x,3,z,'#3a3a3a'); wv(x,4,z,'#ffe27a');
}
lamp(-8,3); lamp(-4,-3); lamp(-1,3);

/* houses */
function house(cx, cz, w, d, h, wall, roof){
  const x0 = cx - Math.floor(w/2), x1 = x0 + w - 1;
  const z0 = cz - Math.floor(d/2), z1 = z0 + d - 1;
  for (let x=x0; x<=x1; x++) for (let z=z0; z<=z1; z++) for (let y=1; y<=h; y++){
    if (x === x1 && y === 2 && (z === z0+1 || z === z1-1)) wv(x,y,z,'#ffd94d');
    else if (x === x1 && z === cz && y <= 2) wv(x,y,z,'#6b421f');
    else wv(x,y,z,wall);
  }
  for (let x=x0-1; x<=x1+1; x++) for (let z=z0-1; z<=z1+1; z++) wv(x,h+1,z,roof);
  for (let x=x0; x<=x1; x++) for (let z=z0; z<=z1; z++) wv(x,h+2,z,roof);
  if (x1 - x0 >= 2) for (let x=x0+1; x<=x1-1; x++) for (let z=z0+1; z<=z1-1; z++) wv(x,h+3,z,roof);
  wv(x0+1, h+4, z0+1, '#a44a3a');
  wv(x0+1, h+5, z0+1, '#7a362c');
}
house(-19, -13, 5, 6, 3, '#f2ead8', '#b84a38');
house(-19,   5, 5, 6, 3, '#f5e6c8', '#8a4a2e');
house(-20,  17, 6, 5, 3, '#e8dcc8', '#6b8a3a');
house(-16, -20, 4, 5, 2, '#f2ead8', '#b84a38');

/* lighthouse */
(function lighthouse(x,z){
  for (let dx=-1; dx<=1; dx++) for (let dz=-1; dz<=1; dz++) wv(x+dx,0,z+dz,pick(['#8a8a8a','#7a7a7a','#9a9a9a']));
  wv(x-2,0,z,'#7a7a7a'); wv(x+2,0,z,'#7a7a7a'); wv(x,0,z-2,'#8a8a8a'); wv(x,0,z+2,'#8a8a8a');
  for (let y=1; y<=8; y++){
    const col = (Math.floor((y-1)/2) % 2 === 0) ? '#f2f2f2' : '#d94a3a';
    for (let dx=-1; dx<=1; dx++) for (let dz=-1; dz<=1; dz++) wv(x+dx,y,z+dz,col);
  }
  for (let dx=-1; dx<=1; dx++) for (let dz=-1; dz<=1; dz++) wv(x+dx,9,z+dz,'#3a3a3a');
  wv(x,10,z,'#ffdf5a'); wv(x-1,10,z,'#ffec8b'); wv(x+1,10,z,'#ffec8b');
  wv(x,10,z-1,'#ffec8b'); wv(x,10,z+1,'#ffec8b');
  wv(x-1,10,z-1,'#3a3a3a'); wv(x+1,10,z-1,'#3a3a3a'); wv(x-1,10,z+1,'#3a3a3a'); wv(x+1,10,z+1,'#3a3a3a');
  for (let dx=-1; dx<=1; dx++) for (let dz=-1; dz<=1; dz++) wv(x+dx,11,z+dz,'#b84a38');
  wv(x,12,z,'#8a2f22');
})(-12, -19);

/* trees + hill */
function tree(x,z){
  const greens = ['#3f8a3a','#4da34a','#357a32','#5cb85a'];
  wv(x,1,z,'#6b421f'); wv(x,2,z,'#6b421f'); wv(x,3,z,'#5d3a1a');
  for (let dx=-2; dx<=2; dx++) for (let dz=-2; dz<=2; dz++)
    if (Math.abs(dx)+Math.abs(dz) <= 3 && rnd() > 0.25) wv(x+dx,4,z+dz,pick(greens));
  for (let dx=-1; dx<=1; dx++) for (let dz=-1; dz<=1; dz++) wv(x+dx,5,z+dz,pick(greens));
  wv(x,6,z,pick(greens)); wv(x,6,z+1,pick(greens)); wv(x,7,z,pick(greens));
}
tree(-15,-6); tree(-22,8); tree(-14,15); tree(-21,-3); tree(-13,21); tree(-22,20);
(function hill(x,z){
  for (let dx=-2; dx<=2; dx++) for (let dz=-2; dz<=2; dz++) wv(x+dx,1,z+dz,pick(['#4da34a','#3f8a3a']));
  for (let dx=-1; dx<=1; dx++) for (let dz=-1; dz<=1; dz++) wv(x+dx,2,z+dz,pick(['#4da34a','#3f8a3a']));
  wv(x,3,z,'#5cb85a'); wv(x+1,3,z,'#5cb85a');
})(-22,-21);

/* pier props + fence */
wv(-2,1,-2,'#a67a3f'); wv(-2,1,0,'#a67a3f'); wv(-3,2,0,'#8a613a');
wv(-6,1,2,'#a67a3f'); wv(-6,2,2,'#b07a35'); wv(-8,1,-2,'#a67a3f');
wv(-4,1,-2,'#2a6fb8'); wv(-4,1,2,'#b84a38'); wv(-3,1,2,'#2a6fb8'); wv(-7,1,-1,'#2a6fb8');
for (let z=-20; z<=20; z+=3) if (Math.abs(z) > 3) wv(-10,1,z,'#8a613a');

/* voxel sun */
for (let x=32; x<=36; x++) for (let y=25; y<=29; y++) wv(x,y,-39,'#ff9a3d');
for (let x=33; x<=35; x++) for (let y=26; y<=28; y++) wv(x,y,-38,'#ffdf5a');

scene.add(createVoxelGroup(W));

/* animated foam */
const foamList = [];
for (let i=0; i<70; i++){
  const x = rint(-18, 36), z = rint(-25, 25);
  if (x <= -10 && z >= -23 && z <= 23) continue;
  if (x >= -10 && x <= -1 && z >= -3 && z <= 3) continue;
  foamList.push({x, y:0, z, c: pick(['#dff3ff','#a8dcff','#ffffff'])});
}
const foamGroup = createVoxelGroup(foamList);
scene.add(foamGroup);

/* ---------- the tall ship ---------- */
const S = [], Sa = [];
const sv = (x,y,z,c) => S.push({x,y,z,c});
const sailV = (x,y,z,c) => Sa.push({x,y,z,c});

for (let z=-8; z<=8; z++){
  const az = Math.abs(z);
  const half = az <= 5 ? 2 : az <= 7 ? 1 : 0;
  for (let y=0; y<=2; y++){
    let hw = half; if (y === 0 && half > 0) hw = half - 1;
    const col = y === 0 ? '#2e1a0c' : y === 1 ? '#4a2c14' : '#6b421f';
    for (let x=-hw; x<=hw; x++) sv(x,y,z,col);
  }
  if (z >= -7 && z <= 7) for (let x=-half; x<=half; x++)
    sv(x,3,z,pick(['#c99a5b','#bd8f4e','#d2a565']));
  if (z >= -6 && z <= 4) for (const x of [-half, half]) if (half > 0) sv(x,4,z,'#8a5a2b');
}
sv(0,3,-9,'#ffd94d'); sv(0,4,-9,'#ffd94d'); // figurehead
/* stern cabin */
for (let z=5; z<=7; z++) for (let x=-1; x<=1; x++) for (let y=4; y<=6; y++) sv(x,y,z,'#f2ead8');
for (let z=5; z<=7; z++) for (let x=-1; x<=1; x++) sv(x,7,z,'#6b421f');
sv(-2,5,5,'#ffd94d'); sv(2,5,5,'#ffd94d'); sv(-2,5,6,'#ffd94d'); sv(2,5,6,'#ffd94d');
sv(0,8,7,'#ffdf5a');
/* cannons + deck cargo */
for (const z of [-4,-2,0,2]){ sv(-3,3,z,'#222222'); sv(3,3,z,'#222222'); }
sv(1,4,-3,'#a67a3f'); sv(-1,4,-3,'#2a6fb8'); sv(1,4,3,'#b84a38'); sv(-1,4,-6,'#a67a3f');

function mast(z, topY){ for (let y=4; y<=topY; y++) sv(0,y,z,'#5d3a1a'); }
mast(-5,13); mast(0,15); mast(4,11);

function addSail(z, yBot, yTop, hw){
  for (let y=yBot; y<=yTop; y++){
    let eff = hw; if (y === yBot || y === yTop) eff = Math.max(1, hw-1);
    for (let x=-eff; x<=eff; x++){
      if (x === 0) continue; // mast shows through
      const c = Math.abs(x) === eff ? '#e6d9b8' : '#f7f1dd';
      sailV(x,y,z,c);
    }
  }
  for (let x=-hw-1; x<=hw+1; x++) if (x !== 0) sv(x, yTop+1, z, '#4a2c14'); // yard
}
addSail(-5, 4, 7, 3);
addSail(-5, 9, 12, 3);
addSail( 0, 4, 8, 3);
addSail( 0, 10, 13, 3);
addSail( 0, 14, 15, 2);
addSail( 4, 4, 7, 2);
addSail( 4, 9, 10, 2);

sv(1,17,0,'#d94a3a'); sv(2,17,0,'#d94a3a');   // main flag
sv(1,14,-5,'#2a6fb8'); sv(2,14,-5,'#2a6fb8'); // fore flag

const shipGroup = createVoxelGroup(S);
const sailsGroup = createVoxelGroup(Sa);
shipGroup.add(sailsGroup);

/* rigging */
const rigPts = [];
const rig = (x1,y1,z1,x2,y2,z2) => rigPts.push(new THREE.Vector3(x1,y1,z1), new THREE.Vector3(x2,y2,z2));
rig(0,13,-5, 0,4,-9);  rig(0,15,0, 0,4,-9);  rig(0,15,0, 0,8,7);
rig(0,11,4, 0,8,7);    rig(0,15,0, -2,4,-5); rig(0,15,0, 2,4,-5);
rig(0,15,0, -2,4,4);   rig(0,15,0, 2,4,4);   rig(0,13,-5, -2,4,-7); rig(0,13,-5, 2,4,-7);
const rigLines = new THREE.LineSegments(
  new THREE.BufferGeometry().setFromPoints(rigPts),
  new THREE.LineBasicMaterial({ color: 0x222222, transparent: true, opacity: 0.55 })
);
shipGroup.add(rigLines);
shipGroup.position.set(3, 0, 0);
scene.add(shipGroup);

/* mooring ropes to the pier */
const ropeGeo = new THREE.BufferGeometry().setFromPoints([
  new THREE.Vector3(-1,1,0), new THREE.Vector3(1,3,1),
  new THREE.Vector3(-1,1,-2), new THREE.Vector3(1,3,-2)
]);
scene.add(new THREE.LineSegments(ropeGeo, new THREE.LineBasicMaterial({ color: 0x2b2b2b })));

/* ---------- small fishing boat ---------- */
const B = [];
const bv = (x,y,z,c) => B.push({x,y,z,c});
for (let z=-3; z<=3; z++){
  const half = Math.abs(z) <= 2 ? 2 : 1;
  for (let x=-half; x<=half; x++){ bv(x,0,z,'#1f4a7a'); bv(x,1,z,'#2a6fb8'); bv(x,2,z,'#c99a5b'); }
}
for (let x=-1; x<=1; x++) for (let z=-1; z<=1; z++){ bv(x,3,z,'#f2ead8'); bv(x,4,z,'#6b421f'); }
for (let y=3; y<=5; y++) bv(0,y,2,'#5d3a1a');
bv(1,4,2,'#f7f1dd'); bv(1,5,2,'#f7f1dd'); bv(-1,4,2,'#f7f1dd');
const boatGroup = createVoxelGroup(B);
boatGroup.position.set(18, 0, 12);
boatGroup.rotation.y = 0.6;
scene.add(boatGroup);

/* ---------- clouds ---------- */
function makeCloud(cx, cy, cz){
  const list = [];
  for (let dx=-3; dx<=3; dx++) for (let dz=-1; dz<=2; dz++)
    if (rnd() > 0.3) list.push({x:cx+dx, y:cy, z:cz+dz, c: pick(['#ffffff','#f2f7ff','#e6eef7'])});
  for (let dx=-2; dx<=2; dx++) list.push({x:cx+dx, y:cy+1, z:cz+1, c:'#ffffff'});
  list.push({x:cx, y:cy+2, z:cz+1, c:'#ffffff'});
  const g = createVoxelGroup(list);
  g.userData.baseY = cy;
  return g;
}
const clouds = [makeCloud(-20,20,-15), makeCloud(10,22,10), makeCloud(25,19,-10), makeCloud(-5,23,18)];
clouds.forEach(c => scene.add(c));

/* ---------- gulls ---------- */
const gulls = [];
function makeGull(){
  const g = new THREE.Group();
  const mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
  const left = new THREE.Mesh(new THREE.BoxGeometry(1, 0.15, 0.35), mat);
  const right = left.clone();
  left.position.x = -0.55; right.position.x = 0.55;
  g.add(left, right);
  g.userData = { left, right };
  scene.add(g);
  return g;
}
for (let i=0; i<3; i++) gulls.push(makeGull());

/* ---------- lighthouse beam ---------- */
const beamGroup = new THREE.Group();
beamGroup.position.set(-12, 10, -19);
const beam = new THREE.Mesh(
  new THREE.ConeGeometry(3.5, 20, 20, 1, true),
  new THREE.MeshBasicMaterial({ color: 0xffeeb0, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false })
);
beam.rotation.z = -Math.PI / 2;
beam.position.x = -10;
beamGroup.add(beam);
scene.add(beamGroup);

/* ---------- UI ---------- */
document.getElementById('voxelCount').textContent =
  (W.length + S.length + Sa.length + B.length + foamList.length).toLocaleString();

let sunset = false;
const modeBtn = document.getElementById('modeBtn');
modeBtn.addEventListener('click', () => {
  sunset = !sunset;
  document.body.classList.toggle('sunset', sunset);
  if (sunset){
    scene.background.set('#ff9a62'); scene.fog.color.set('#ffab7a');
    hemi.intensity = 0.55; sun.color.set('#ff8c42'); sun.intensity = 1.25; sun.position.set(-25, 14, 10);
    modeBtn.textContent = '☀️ Daytime';
  } else {
    scene.background.set('#87ceeb'); scene.fog.color.set('#87ceeb');
    hemi.intensity = 0.95; sun.color.set('#fff2cc'); sun.intensity = 1.7; sun.position.set(24, 32, 16);
    modeBtn.textContent = '🌇 Sunset';
  }
});

const sailsBtn = document.getElementById('sailsBtn');
sailsBtn.addEventListener('click', () => {
  sailsGroup.visible = !sailsGroup.visible;
  sailsBtn.classList.toggle('active', sailsGroup.visible);
  sailsBtn.textContent = sailsGroup.visible ? '⛵ Sails Up' : '⛵ Sails Down';
});

const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.classList.toggle('active', controls.autoRotate);
});

document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.copy(HOME_POS);
  controls.target.copy(HOME_TARGET);
});

/* ---------- animate ---------- */
const clock = new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;

  shipGroup.position.y = Math.sin(t * 0.9) * 0.12;
  shipGroup.rotation.x = Math.sin(t * 0.6) * 0.02;
  shipGroup.rotation.z = Math.sin(t * 0.8 + 1) * 0.025;

  boatGroup.position.y = Math.sin(t * 1.1 + 1) * 0.1;
  boatGroup.rotation.x = Math.sin(t * 0.8) * 0.02;
  boatGroup.rotation.z = Math.cos(t) * 0.02;

  foamGroup.position.y = Math.sin(t * 1.6) * 0.06;
  beamGroup.rotation.y = t * 0.5;

  clouds.forEach((c, i) => {
    c.position.x += dt * (0.45 + i * 0.15);
    if (c.position.x > 55) c.position.x = -55;
    c.position.y = c.userData.baseY + Math.sin(t * 0.5 + i) * 0.3;
  });

  gulls.forEach((g, i) => {
    const a = t * 0.6 + i * 2.1;
    g.position.set(8 + Math.cos(a) * 13, 14 + Math.sin(t * 1.3 + i) * 1.1, 2 + Math.sin(a) * 13);
    g.rotation.y = -a;
    const flap = Math.sin(t * 9 + i) * 0.5;
    g.userData.left.rotation.z = flap;
    g.userData.right.rotation.z = -flap;
  });

  controls.update();
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```