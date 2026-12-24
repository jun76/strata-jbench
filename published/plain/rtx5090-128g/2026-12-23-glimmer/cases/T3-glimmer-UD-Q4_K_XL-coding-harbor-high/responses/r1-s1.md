Paste this into a single HTML file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#8ed0f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif}
  #app{position:fixed;inset:0}
  .panel{position:fixed;top:18px;left:18px;z-index:10;pointer-events:none;color:#fff;
    background:rgba(8,35,60,.48);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
    border:1px solid rgba(255,255,255,.25);border-radius:16px;padding:16px 18px;max-width:360px;
    box-shadow:0 12px 32px rgba(0,0,0,.25)}
  .panel h1{margin:0 0 6px;font-size:24px;line-height:1.15;letter-spacing:.2px}
  .panel p{margin:4px 0;font-size:14px;line-height:1.45;opacity:.92}
  .badge{display:inline-block;margin-top:8px;padding:4px 9px;border-radius:999px;background:rgba(255,255,255,.18);
    font-size:12px;border:1px solid rgba(255,255,255,.2)}
  .controls{position:fixed;left:18px;bottom:18px;z-index:10;display:flex;gap:8px;flex-wrap:wrap}
  button{pointer-events:auto;cursor:pointer;border:1px solid rgba(255,255,255,.35);color:#fff;
    background:rgba(8,35,60,.55);backdrop-filter:blur(10px);padding:10px 14px;border-radius:999px;
    font-size:14px;font-weight:600;box-shadow:0 8px 20px rgba(0,0,0,.22);transition:transform .15s,background .15s}
  button:hover{background:rgba(20,70,115,.75);transform:translateY(-1px)}
  button:active{transform:translateY(0)}
  .hint{position:fixed;right:18px;bottom:18px;z-index:10;color:#fff;font-size:13px;pointer-events:none;
    background:rgba(8,35,60,.45);backdrop-filter:blur(10px);padding:9px 12px;border-radius:999px;
    border:1px solid rgba(255,255,255,.22)}
  @media(max-width:640px){.panel{max-width:calc(100vw - 36px)}.hint{display:none}}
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

<div class="panel">
  <h1>⛵ A Sailing Ship<br>Calling at a Harbor</h1>
  <p>A fully voxel-built harbor: a three-masted ship moored by the pier, lighthouse, town, palms and animated water.</p>
  <p>Drag to orbit, scroll to zoom, right-drag to pan.</p>
  <span class="badge" id="voxelCount">0 voxels</span>
</div>

<div class="controls">
  <button id="rotateBtn">⏸ Auto-rotate</button>
  <button id="moodBtn">🌇 Sunset</button>
  <button id="resetBtn">⌂ Reset view</button>
</div>
<div class="hint">🖱 Drag &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene / Camera ---------- */
const container = document.getElementById('app');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ed0f5);
scene.fog = new THREE.Fog(0x8ed0f5, 95, 185);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);
const HOME_POS = new THREE.Vector3(32, 22, 34);
const HOME_TGT = new THREE.Vector3(2, 2, -6);
camera.position.copy(HOME_POS);

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(HOME_TGT);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 95;
controls.maxPolarAngle = Math.PI * 0.495;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.7;

/* ---------- Lights ---------- */
const hemi = new THREE.HemisphereLight(0xbfe3ff, 0x8a9a6a, 0.95);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2cc, 2.6);
sun.position.set(35, 45, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55; sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55;   sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 1;   sun.shadow.camera.far = 130;
sun.shadow.bias = -0.0004;
scene.add(sun);
scene.add(new THREE.AmbientLight(0xffffff, 0.15));

/* ---------- Helpers ---------- */
function hash(x, z){
  const n = Math.sin(x*127.1 + z*311.7) * 43758.5453;
  return n - Math.floor(n);
}
const staticVoxels = [];
const shipVoxels = [];
const V  = (x,y,z,c) => staticVoxels.push({x,y,z,c});
const SV = (x,y,z,c) => shipVoxels.push({x,y,z,c});

function fill(list, x1,y1,z1, x2,y2,z2, color){
  for(let x=x1;x<=x2;x++) for(let y=y1;y<=y2;y++) for(let z=z1;z<=z2;z++){
    list.push({x,y,z,c: typeof color === 'function' ? color(x,y,z) : color});
  }
}
function createVoxelMesh(voxels, size=0.96, opts={}){
  const geo = new THREE.BoxGeometry(size, size, size);
  const mat = new THREE.MeshStandardMaterial({
    roughness: opts.roughness ?? 0.85,
    metalness: opts.metalness ?? 0.02
  });
  const mesh = new THREE.InstancedMesh(geo, mat, voxels.length);
  const dummy = new THREE.Object3D();
  const col = new THREE.Color();
  voxels.forEach((v,i)=>{
    dummy.position.set(v.x, v.y, v.z);
    dummy.rotation.set(0,0,0); dummy.scale.set(1,1,1);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, col.set(v.c));
  });
  mesh.instanceMatrix.needsUpdate = true;
  if(mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = opts.castShadow !== false;
  mesh.receiveShadow = opts.receiveShadow !== false;
  return mesh;
}

/* ---------- Water ---------- */
for(let x=-48;x<=48;x++) for(let z=-19;z<=48;z++){
  const h = hash(x,z);
  const c = h<0.33 ? '#1f6bb3' : h<0.66 ? '#256fb8' : '#1a5da8';
  V(x,-1,z,c);
  if(hash(x*3.7, z*2.9) < 0.05) V(x,0,z,'#7ec8ff'); // static foam flecks
}

/* ---------- North shore / town ground ---------- */
const grass = ['#5aa94f','#63b257','#529c48','#6cba5a'];
for(let x=-48;x<=48;x++) for(let z=-48;z<=-20;z++){
  let c;
  if(z === -20) c = '#e8d49a';                 // beach
  else if(z === -22) c = '#c9a86a';            // dirt path
  else c = grass[Math.floor(hash(x,z)*grass.length)];
  V(x,0,z,c);
  // flowers / shrubs on the grass
  if(z <= -21 && hash(x*2.1, z*3.3) < 0.025){
    V(x,1,z, ['#ff7eb6','#ffd95e','#ffffff','#ff9a5c'][Math.floor(hash(x*7,z)*4)]);
  } else if(z <= -30 && (x<-36 || x>36) && hash(x,z*1.7) < 0.22){
    V(x,1,z,'#4c8f43'); // far hills
  }
}

/* ---------- Houses ---------- */
function makeHouse(cx, cz, w, d, h, wall, roof){
  const x1=cx-Math.floor(w/2), x2=cx+Math.floor(w/2);
  const z1=cz-Math.floor(d/2), z2=cz+Math.floor(d/2);
  fill(staticVoxels, x1,1,z1, x2,h,z2, wall);
  // roof, shrinking each layer
  for(let layer=0; layer<3; layer++){
    fill(staticVoxels, x1+layer, h+1+layer, z1+layer, x2-layer, h+1+layer, z2-layer, roof);
  }
  // chimney
  fill(staticVoxels, x1+1, h+1, z1+1, x1+1, h+3, z1+1, '#b0563a');
  // front windows + door (south face)
  V(cx-1,2,z2,'#ffd95e'); V(cx+1,2,z2,'#ffd95e');
  V(cx,1,z2,'#5a3418'); V(cx,2,z2,'#5a3418');
}
makeHouse(-22,-26, 6,5,3, '#f4e3c0', '#c23a2e');
makeHouse(-14,-27, 7,5,4, '#f9e8d8', '#8a4a2e');
makeHouse( -5,-25, 6,5,3, '#e8f0e8', '#2a6a8a');
makeHouse(  4,-26, 7,5,4, '#f4d9b0', '#d97a3a');
makeHouse( 13,-27, 6,5,3, '#e8e6f0', '#7a4a9a');
makeHouse( 22,-25, 6,5,3, '#f9e8d8', '#c23a2e');
makeHouse( 30,-26, 7,5,4, '#f4e3c0', '#2a8a5a');
makeHouse( 38,-25, 6,5,3, '#e8f0e8', '#8a4a2e');
makeHouse(-28,-34, 6,5,3, '#f4d9b0', '#2a6a8a');
makeHouse(-12,-35, 7,5,3, '#f9e8d8', '#c23a2e');
makeHouse(  2,-34, 6,5,3, '#e8e6f0', '#d97a3a');
makeHouse( 18,-35, 7,5,3, '#f4e3c0', '#7a4a9a');
makeHouse( 34,-34, 6,5,3, '#e8f0e8', '#8a4a2e');

/* ---------- Lighthouse ---------- */
fill(staticVoxels, -36,1,-28, -32,1,-24, '#8a8a8a');
for(let y=2;y<=12;y++){
  const r = y>=9 ? 1 : 2;
  fill(staticVoxels, -34-r,y,-26-r, -34+r,y,-26+r, (y%2===0 ? '#e8e8e8' : '#d64545'));
}
fill(staticVoxels, -35,13,-27, -33,13,-25, '#ffe27a'); // lantern glass
fill(staticVoxels, -36,14,-28, -32,14,-24, '#c23a2e'); // roof
fill(staticVoxels, -35,15,-27, -33,15,-25, '#c23a2e');
V(-34,16,-26,'#e8b83a');

/* ---------- Trees & shore lamps ---------- */
function makeTree(x,z){
  fill(staticVoxels, x,1,z, x,3,z, '#6b4423');
  for(let y=4;y<=6;y++){
    const r = 6-y; // 2,1,0
    for(let dx=-2;dx<=2;dx++) for(let dz=-2;dz<=2;dz++){
      if(dx*dx+dz*dz <= (r+1)*(r+1) && !(y===6 && Math.abs(dx)>1 || y===6 && Math.abs(dz)>1)){
        V(x+dx, y, z+dz, hash(x+dx,z+dz)<0.5 ? '#3fa84f' : '#4cbf5a');
      }
    }
  }
}
[[-30,-32],[-18,-33],[-10,-29],[8,-33],[18,-31],[27,-32],[36,-32],[-40,-24],[42,-28],[-42,-34]].forEach(([x,z])=>makeTree(x,z));

function lamp(x,z){
  fill(staticVoxels, x,1,z, x,4,z, '#3a3a42');
  V(x,5,z,'#ffe27a');
}
lamp(-16,-21); lamp(0,-21); lamp(28,-21);

/* ---------- Pier / dock ---------- */
for(const sx of [12,15,18]) for(const sz of [-18,-10,-2,4])
  fill(staticVoxels, sx,-1,sz, sx,0,sz, '#5a3a22');
for(let x=12;x<=18;x++) for(let z=-20;z<=4;z++)
  V(x,1,z, (x+z)%2 ? '#8a5a33' : '#9a6a3d');
// edge rails
for(let z=-20;z<=4;z++){ V(12,2,z,'#6b4423'); V(18,2,z,'#6b4423'); V(12,3,z,'#6b4423'); V(18,3,z,'#6b4423'); }
// pier lantern
fill(staticVoxels, 18,2,-18, 18,4,-18, '#3a3a42'); V(18,5,-18,'#ffe27a');
// crates & barrels on the pier
[[14,2,-16],[15,2,-16],[14,2,-15],[16,2,-8],[17,2,-8],[13,2,0],[16,2,2]].forEach(([x,y,z])=>V(x,y,z, '#b07a3f'));
[[15,2,-16],[16,2,-8],[17,2,2]].forEach(([x,y,z])=>V(x,y,z, '#8a5a2e'));
// market stall
fill(staticVoxels, 14,2,-13, 16,2,-11, '#f2e6c9');
[[13,-14],[17,-14],[13,-10],[17,-10]].forEach(([x,z])=>fill(staticVoxels, x,3,z, x,4,z, '#6b4423'));
for(let x=13;x<=17;x++) for(let z=-14;z<=-10;z++) V(x,5,z, (x+z)%2 ? '#d64545' : '#ffffff');

/* ---------- Breakwater ---------- */
for(let i=0;i<=14;i++){
  const x = Math.round(-20 - i*1.4), z = Math.round(-18 + i*1.5);
  V(x,0,z, ['#8a8a8a','#7a7a7a','#9a9a9a'][i%3]);
  if(i%3===0) V(x,1,z,'#8a8a8a');
}

/* ---------- Small island ---------- */
for(let dx=-6;dx<=6;dx++) for(let dz=-6;dz<=6;dz++){
  const d = Math.hypot(dx,dz);
  if(d<=6) V(-30+dx,0,8+dz, d>4.5 ? '#e8d49a' : '#5aa94f');
  if(d<=2.5 && hash(dx,dz)<0.3) V(-30+dx,1,8+dz,'#4c8f43');
}
makeHouse(-33,9, 4,4,2, '#fff2cc', '#c96a4a'); // island hut
// palm tree
fill(staticVoxels, -27,1,6, -27,4,6, '#7a5230');
[[0,0],[1,0],[-1,0],[0,1],[0,-1],[2,0],[-2,0],[0,2],[0,-2],[1,1],[-1,-1]].forEach(([dx,dz],i)=>
  V(-27+dx,5,6+dz, i%2 ? '#4cbf5a' : '#3fa84f'));

/* ---------- THE SHIP ---------- */
function buildShip(){
  // Hull — length along Z (bow = +Z), width along X
  for(let L=-11; L<=11; L++){
    let half;
    if(L<=7 && L>=-8) half = 3;
    else if(L===8 || L===9 || L<=-9) half = 2;
    else half = 1; // L = 10,11 and -10,-11
    for(let x=-half;x<=half;x++){
      SV(x,-2,L,'#5a3418');
      if(Math.abs(x)===half) for(let y=-1;y<=0;y++) SV(x,y,L, (L%2 ? '#6b4020' : '#5f381d'));
      SV(x,1,L, L%2 ? '#c9a06a' : '#bb9258'); // deck
      if(Math.abs(x)===half) SV(x,2,L,'#7a3a22'); // bulwark
    }
  }
  SV(0,2,12,'#e8b83a'); SV(0,3,12,'#e8b83a'); // figurehead
  // stern castle
  fill(shipVoxels, -2,2,-11, 2,3,-8, '#f2e6c9');
  fill(shipVoxels, -2,4,-11, 2,4,-8, '#7a3a22');
  SV(2,3,-10,'#ffd95e'); SV(-2,3,-10,'#ffd95e'); SV(2,3,-9,'#ffd95e'); SV(-2,3,-9,'#ffd95e');
  // fore cabin
  fill(shipVoxels, -1,2,6, 1,2,8, '#e8dcc0');
  fill(shipVoxels, -1,3,6, 1,3,8, '#8a4a2e');
  // cannons
  for(const z of [-6,-3,0,3,6]){ SV(3,2,z,'#22222a'); SV(-3,2,z,'#22222a'); }
  // deck barrels
  SV(2,2,-2,'#8a5a2e'); SV(-2,2,2,'#8a5a2e'); SV(2,2,-5,'#b07a3f');
  // crew
  const crew=(x,z,shirt)=>{ SV(x,2,z,shirt); SV(x,3,z,'#f2c89a'); };
  crew(1,3,'#d64545'); crew(-1,-4,'#2a6a8a'); crew(1,-1,'#3a9a4a');
  // anchor
  SV(-3,1,9,'#22222a'); SV(-4,1,9,'#22222a'); SV(-4,0,9,'#22222a');

  // masts: fore z=8, main z=0, mizzen z=-7
  const masts = [[8,12],[0,14],[-7,10]];
  for(const [mz, top] of masts) fill(shipVoxels, 0,2,mz, 0,top,mz, '#4a3018');
  SV(0,15,0,'#e8b83a'); // main mast top knob
  // red flag
  for(let z=1;z<=3;z++) SV(0,15,z,'#d64545');

  // sails: plane at x=1, spanning Z and Y
  function sail(centerZ, topY, len, height){
    const z1 = Math.round(centerZ-len/2), z2 = Math.round(centerZ+len/2);
    for(let z=z1;z<=z2;z++) for(let y=topY-height+1;y<=topY;y++)
      SV(1,y,z, y%2===0 ? '#dfe9ee' : '#ffffff');
    for(let z=z1;z<=z2;z++) SV(1,topY+1,z,'#5a3a22'); // yard
  }
  sail( 8,11,6,5); sail( 8,6,5,4);   // fore
  sail( 0,13,8,6); sail( 0,7,7,5);   // main
  sail(-7, 9,5,4); sail(-7,5,4,3);   // mizzen

  // jib triangle: fore mast -> bow
  const jibMax = {9:10, 10:8, 11:5, 12:3};
  for(const z in jibMax) for(let y=3;y<=jibMax[z];y++) SV(1,y,Number(z),'#ffffff');

  // wake foam behind the stern
  for(let z=-13;z<=-17;z++) for(let x=-2;x<=2;x++)
    if(hash(x*5, z*3) < 0.65) SV(x,0,z,'#eaf6ff');
}
buildShip();

const shipGroup = new THREE.Group();
shipGroup.add(createVoxelMesh(shipVoxels, 0.96));
// rigging
const ropePts = [];
function rope(x1,y1,z1, x2,y2,z2){ ropePts.push(x1,y1,z1, x2,y2,z2); }
rope(0,12,8,  0,2,12);  rope(0,14,0,  0,2,12);  rope(0,14,0,  0,3,-11);
rope(0,10,-7, 0,2,12);  rope(0,12,8,  0,2,-11);
for(const [mz,top] of [[8,12],[0,14],[-7,10]]){
  rope(0,top,mz,  3,2,mz+2); rope(0,top,mz, -3,2,mz+2);
  rope(0,top,mz,  3,2,mz-2); rope(0,top,mz, -3,2,mz-2);
}
const ropeGeo = new THREE.BufferGeometry();
ropeGeo.setAttribute('position', new THREE.Float32BufferAttribute(ropePts, 3));
shipGroup.add(new THREE.LineSegments(ropeGeo, new THREE.LineBasicMaterial({ color:0x3a2a1a })));
shipGroup.position.set(7, 0, -6);
scene.add(shipGroup);

/* ---------- Static world + safety sea floor ---------- */
scene.add(createVoxelMesh(staticVoxels, 0.96));
const seaFloor = new THREE.Mesh(
  new THREE.PlaneGeometry(500,500),
  new THREE.MeshStandardMaterial({ color:0x16406f, roughness:1 })
);
seaFloor.rotation.x = -Math.PI/2; seaFloor.position.y = -2.3;
seaFloor.receiveShadow = true;
scene.add(seaFloor);

document.getElementById('voxelCount').textContent =
  `${(staticVoxels.length + shipVoxels.length).toLocaleString()} voxels`;

/* ---------- Animated waves ---------- */
const wavesData = [];
while(wavesData.length < 550){
  const x = Math.floor(Math.random()*93 - 46);
  const z = Math.floor(Math.random()*65 - 18);
  if(x>=12 && x<=18 && z>=-20 && z<=4) continue;                       // pier
  if(Math.hypot(x+30, z-8) < 7) continue;                               // island
  wavesData.push({ x, z, phase: Math.random()*Math.PI*2,
    c: Math.random()<0.35 ? '#ffffff' : '#7ec8ff' });
}
const waves = createVoxelMesh(wavesData.map(w=>({x:w.x,y:0,z:w.z,c:w.c})), 0.96,
  { castShadow:false, receiveShadow:false, roughness:0.4 });
scene.add(waves);

/* ---------- Clouds ---------- */
const cloudOffsets = [[0,0,0],[1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[1,0,1],[-1,0,1],[0,1,0],[1,1,0],[-1,1,0],[2,0,0],[-2,0,0],[0,1,1]];
const clouds = [];
for(let i=0;i<6;i++){
  const mesh = createVoxelMesh(cloudOffsets.map(o=>({x:o[0],y:o[1],z:o[2],c:'#ffffff'})), 1.6,
    { castShadow:false, receiveShadow:false, roughness:1 });
  mesh.position.set(Math.random()*110-55, 19+Math.random()*7, Math.random()*70-40);
  mesh.material.transparent = true; mesh.material.opacity = 0.95;
  scene.add(mesh);
  clouds.push({ mesh, speed: 0.3 + Math.random()*0.45 });
}

/* ---------- Birds ---------- */
const birdMat = new THREE.MeshBasicMaterial({ color:0x1c1c22 });
const birds = [];
for(let i=0;i<4;i++){
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.9,0.18,0.25), birdMat); g.add(body);
  const wL = new THREE.Mesh(new THREE.BoxGeometry(0.9,0.1,0.2), birdMat); wL.position.x=-0.6; g.add(wL);
  const wR = new THREE.Mesh(new THREE.BoxGeometry(0.9,0.1,0.2), birdMat); wR.position.x= 0.6; g.add(wR);
  scene.add(g);
  birds.push({ g, wL, wR, radius: 14+i*2.5, speed: 0.25+i*0.05, phase: i*1.7, height: 15+i*1.2 });
}

/* ---------- UI ---------- */
const rotateBtn = document.getElementById('rotateBtn');
const moodBtn   = document.getElementById('moodBtn');
const resetBtn  = document.getElementById('resetBtn');
let isSunset = false;

function updateRotateBtn(){ rotateBtn.textContent = controls.autoRotate ? '⏸ Auto-rotate' : '▶ Auto-rotate'; }
rotateBtn.onclick = ()=>{ controls.autoRotate = !controls.autoRotate; updateRotateBtn(); };
controls.addEventListener('start', ()=>{ if(controls.autoRotate){ controls.autoRotate=false; updateRotateBtn(); } });

function setSunset(on){
  isSunset = on;
  moodBtn.textContent = on ? '☀ Day' : '🌇 Sunset';
  if(on){
    scene.background.set(0xffb26b); scene.fog.color.set(0xffb26b);
    hemi.color.set(0xffd9a8); hemi.groundColor.set(0x6a4a3a); hemi.intensity = 0.6;
    sun.color.set(0xff8c42); sun.intensity = 2.3; sun.position.set(-40,14,-25);
  } else {
    scene.background.set(0x8ed0f5); scene.fog.color.set(0x8ed0f5);
    hemi.color.set(0xbfe3ff); hemi.groundColor.set(0x8a9a6a); hemi.intensity = 0.95;
    sun.color.set(0xfff2cc); sun.intensity = 2.6; sun.position.set(35,45,25);
  }
}
moodBtn.onclick = ()=> setSunset(!isSunset);
resetBtn.onclick = ()=>{ camera.position.copy(HOME_POS); controls.target.copy(HOME_TGT); };

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ---------- Animate ---------- */
const clock = new THREE.Clock();
const dummy = new THREE.Object3D();

function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // ship bobbing (pitch around X = length axis, roll around Z)
  shipGroup.position.y = Math.sin(t*0.9) * 0.22;
  shipGroup.rotation.x = Math.sin(t*0.7 + 1) * 0.015;
  shipGroup.rotation.z = Math.cos(t*0.8) * 0.02;

  // waves
  wavesData.forEach((w,i)=>{
    const y = -0.15 + Math.max(0, Math.sin(t*1.6 + w.phase)) * 0.45;
    dummy.position.set(w.x, y, w.z); dummy.rotation.set(0,0,0); dummy.scale.set(1,1,1);
    dummy.updateMatrix(); waves.setMatrixAt(i, dummy.matrix);
  });
  waves.instanceMatrix.needsUpdate = true;

  // clouds drift
  for(const c of clouds){
    c.mesh.position.x += c.speed * 0.016;
    if(c.mesh.position.x > 65) c.mesh.position.x = -65;
  }

  // birds
  for(const b of birds){
    const a = t*b.speed + b.phase;
    b.g.position.set(-5 + Math.cos(a)*b.radius, b.height + Math.sin(t*2+b.phase)*0.5, -10 + Math.sin(a)*b.radius*0.6);
    b.g.rotation.y = -a;
    const flap = Math.sin(t*12 + b.phase) * 0.55;
    b.wL.rotation.z =  flap; b.wR.rotation.z = -flap;
  }

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

