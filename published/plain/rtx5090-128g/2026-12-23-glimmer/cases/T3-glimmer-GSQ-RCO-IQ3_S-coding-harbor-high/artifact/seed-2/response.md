Paste this entire file into a single `.html` file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Voxel Harbor — Sailing Ship</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:100%; height:100%; overflow:hidden; background:#87c9e8; font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif; }
  canvas { display:block; }
  #ui {
    position:fixed; top:16px; left:16px; z-index:10; pointer-events:none;
    color:#fff; background:rgba(10,22,38,.58); border:1px solid rgba(255,255,255,.22);
    border-radius:14px; padding:14px 16px; backdrop-filter:blur(10px);
    box-shadow:0 10px 30px rgba(0,0,0,.25); max-width:340px;
  }
  #ui h1 { font-size:20px; letter-spacing:.4px; }
  #ui p { font-size:13px; line-height:1.45; opacity:.92; margin-top:5px; }
  #ui .meta { margin-top:8px; font-size:12px; opacity:.85; }
  #badge {
    position:fixed; top:16px; right:16px; z-index:10; pointer-events:none;
    color:#fff; background:rgba(10,22,38,.45); border:1px solid rgba(255,255,255,.2);
    border-radius:999px; padding:8px 12px; font-size:12px; backdrop-filter:blur(10px);
  }
  #controls {
    position:fixed; bottom:18px; left:50%; transform:translateX(-50%); z-index:10;
    display:flex; gap:8px; flex-wrap:wrap; justify-content:center; padding:8px;
    background:rgba(10,22,38,.45); border:1px solid rgba(255,255,255,.2);
    border-radius:999px; backdrop-filter:blur(10px);
  }
  button {
    appearance:none; border:1px solid rgba(255,255,255,.22); background:rgba(255,255,255,.12);
    color:#fff; border-radius:999px; padding:8px 13px; font-size:13px; cursor:pointer;
    transition:.15s;
  }
  button:hover { background:rgba(255,255,255,.28); transform:translateY(-1px); }
  button.active { background:#ffd84d; color:#1a2430; border-color:#ffd84d; font-weight:700; }
  @media (max-width:640px){
    #ui{ max-width:250px; padding:10px 12px; } #ui h1{font-size:16px;} #badge{display:none;}
    #controls{ bottom:10px; width:94%; }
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
<div id="ui">
  <h1>⛵ Sailing Ship at Harbor</h1>
  <p>A voxel harbour town, pier, lighthouse, and a three-masted sailing ship moored alongside.</p>
  <p class="meta">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan<br><span id="voxelCount"></span></p>
</div>
<div id="badge">VOXEL SCENE • THREE.JS</div>
<div id="controls">
  <button data-view="overview" class="active">Overview</button>
  <button data-view="ship">Ship</button>
  <button data-view="harbor">Harbor</button>
  <button data-view="town">Town</button>
  <button id="btnAuto" class="active">⏸ Auto-Rotate</button>
  <button id="btnNight">🌙 Night</button>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / Scene ----------
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c9e8);
scene.fog = new THREE.Fog(0x87c9e8, 70, 150);

const camera = new THREE.PerspectiveCamera(45, innerWidth/innerHeight, 0.1, 300);
camera.position.set(38, 26, 44);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 4);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 12;
controls.maxDistance = 120;
controls.maxPolarAngle = 1.45;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.7;

const hemi = new THREE.HemisphereLight(0xbfe6ff, 0x6b5a3a, 1.1);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2d0, 2.8);
sun.position.set(45, 60, 35);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55; sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55; sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 10; sun.shadow.camera.far = 160;
sun.shadow.bias = -0.0005;
scene.add(sun);

const lighthouseLight = new THREE.PointLight(0xffd84d, 10, 45, 2);
lighthouseLight.position.set(-28, 12, -12);
scene.add(lighthouseLight);

const lampLight = new THREE.PointLight(0xffd84d, 8, 28, 2);
lampLight.position.set(3, 6, 12);
scene.add(lampLight);

// Distant ocean plane under the voxel water
const ocean = new THREE.Mesh(
  new THREE.PlaneGeometry(320, 180),
  new THREE.MeshStandardMaterial({ color:0x2a7f9e, roughness:1 })
);
ocean.rotation.x = -Math.PI/2;
ocean.position.set(0, -0.55, 90);
ocean.receiveShadow = true;
scene.add(ocean);

// ---------- Voxel helpers ----------
const env = new Map();
const shipMap = new Map();
let seed = 12345;
function rand(){ seed = (seed * 9301 + 49297) % 233280; return seed / 233280; }
function pick(a){ return a[Math.floor(rand() * a.length)]; }
function setV(map,x,y,z,c){ map.set(x+','+y+','+z, {x,y,z,c}); }
function fill(map,x0,y0,z0,x1,y1,z1,color){
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++)
    setV(map,x,y,z, Array.isArray(color) ? pick(color) : color);
}
function box(map,x0,y0,z0,w,h,d,color){ fill(map,x0,y0,z0,x0+w-1,y0+h-1,z0+d-1,color); }

function crate(map,x,y,z){
  box(map,x,y,z,2,2,2,'#9a6f42');
  fill(map,x,y+1,z,x+1,y+1,z+1,'#b08a55');
}
function barrel(map,x,y,z){
  box(map,x,y,z,2,3,2,'#8f5c2f');
  fill(map,x,y+1,z,x+1,y+1,z+1,'#5b3a22');
  fill(map,x,y+2,z,x+1,y+2,z+1,'#7a4a26');
}
function sailor(map,x,y,z,shirt){
  setV(map,x,y,z,'#2e4a7a'); setV(map,x,y+1,z,'#2e4a7a');
  setV(map,x,y+2,z,shirt); setV(map,x,y+3,z,'#e8b88a'); setV(map,x,y+4,z,'#222222');
}
function lamp(x,z,baseY=1){
  fill(env,x,baseY+1,z,x,baseY+4,z,'#2b2b35');
  setV(env,x,baseY+5,z,'#ffd84d'); setV(env,x,baseY+6,z,'#2b2b35');
}
function tree(x,z){
  fill(env,x,1,z,x,3,z,'#5b3a22');
  for(let dx=-3;dx<=3;dx++) for(let dy=4;dy<=7;dy++) for(let dz=-3;dz<=3;dz++){
    const dist = Math.sqrt(dx*dx + (dy-5.5)*(dy-5.5) + dz*dz);
    if(dist <= 3.3 && rand() > 0.18) setV(env,x+dx,dy,z+dz, pick(['#3f8f45','#55a653','#63b25e','#2f7a3a']));
  }
}
function cloud(cx,cy,cz){
  for(let dx=-3;dx<=3;dx++) for(let dy=0;dy<=1;dy++) for(let dz=-2;dz<=2;dz++)
    if(rand() > 0.35) setV(env,cx+dx,cy+dy,cz+dz, pick(['#ffffff','#f2f6f8','#dfe9ee']));
}
function house(cx,cz,w,d,h,wall,roof){
  const x0 = cx - Math.floor(w/2), z0 = cz - Math.floor(d/2);
  fill(env,x0,1,z0,x0+w-1,h,z0+d-1,wall);
  for(let level=1; level<=4; level++){
    const xL=x0+level, xR=x0+w-1-level, zL=z0+level, zR=z0+d-1-level;
    if(xL>xR || zL>zR) break;
    fill(env,xL,h+level,zL,xR,h+level,zR,roof);
  }
  for(let x=x0+1; x<x0+w-1; x+=2){
    setV(env,x,2,z0+d,'#ffd968'); if(h>3) setV(env,x,4,z0+d,'#ffd968');
  }
  for(let z=z0+1; z<z0+d-1; z+=2){
    setV(env,x0-1,2,z,'#ffd968'); setV(env,x0+w,2,z,'#ffd968');
  }
  fill(env,cx,1,z0+d,cx,2,z0+d,'#5b3a22');
  fill(env,x0+1,h+1,z0+1,x0+1,h+3,z0+1,'#6b6b6b');
}
function rowboat(x,z){
  fill(env,x-2,1,z-1,x+2,1,z+1,'#4a2e1c');
  fill(env,x-1,1,z,x+1,1,z,'#8a6138');
  setV(env,x-2,2,z,'#5b3a22'); setV(env,x+2,2,z,'#5b3a22');
  setV(env,x,2,z-1,'#5b3a22'); setV(env,x,2,z+1,'#5b3a22');
}
function buoy(x,z,c){ setV(env,x,1,z,c); setV(env,x,2,z,'#ffffff'); }

// ---------- Environment ----------
const waterPal = ['#2a7f9e','#2e8cae','#1f6f8f','#3aa0b8','#257a96'];
for(let x=-36;x<=36;x++) for(let z=-5;z<=36;z++){
  setV(env,x,0,z, rand()<0.12 ? '#3ea9c6' : pick(waterPal));
  if(Math.sin(x*0.45)+Math.sin(z*0.38)+Math.sin((x+z)*0.2) > 1.55 && rand()>0.35)
    setV(env,x,1,z, pick(['#d9f2f5','#9fd8e6','#c5e9ef']));
}
// Wake / foam around the ship
for(let x=6;x<=18;x++) for(let z=-6;z<=26;z++)
  if(((x-12)/6.5)**2 + ((z-10)/15)**2 < 1.15 && rand()>0.45)
    setV(env,x,1,z, pick(['#eef7f5','#d8f0f0']));

const grassPal = ['#4a9a4a','#55a653','#3f8f45','#63b25e'];
const sandPal = ['#d9c28a','#e2cf9c','#cbb381'];
for(let x=-36;x<=36;x++) for(let z=-36;z<=-6;z++){
  setV(env,x,0,z, z>=-9 ? pick(sandPal) : pick(grassPal));
  if(z<-9 && rand()<0.03) setV(env,x,1,z, pick(['#ff5a4e','#ffd84d','#ffffff']));
}

// Path from dock into town
fill(env,-1,1,-30,1,1,-7,sandPal);

// Pier / dock
fill(env,-4,1,-6,4,1,20,['#9a6f42','#8a6138','#a87a4a']);
fill(env,-4,1,-6,-4,1,20,'#6e4a28'); fill(env,4,1,-6,4,1,20,'#6e4a28');
for(let z=-6;z<=20;z+=4){ setV(env,-4,2,z,'#4a2e1c'); setV(env,4,2,z,'#4a2e1c'); }
lamp(-3,-4); lamp(3,12); lamp(-3,18);

// Crane
fill(env,-3,2,0,-3,6,0,'#6e4a28');
fill(env,-3,7,0,2,7,0,'#6e4a28');
setV(env,-1,6,0,'#6e4a28'); setV(env,0,6,0,'#6e4a28');
fill(env,2,4,0,2,6,0,'#222222');
box(env,1,2,-1,2,1,2,'#8a6138');

// Gangplank to the ship
for(let i=0;i<=4;i++) setV(env,4+i,1+i,10,'#b08a55');

// Buildings
house(-16,-20,12,8,5,'#b08a6a','#4a4f5a');
fill(env,-17,1,-16,-15,3,-16,'#4a2e1c');
house(-6,-18,6,5,4,'#e8dcc0','#a64a3a');
house(6,-17,6,5,4,'#d9a066','#3d6b8f');
house(20,-18,7,6,5,'#e6e0d0','#6b4a7a');
house(28,-12,5,4,3,'#c98a5a','#7a3b2e');
house(-26,-24,6,5,3,'#e8dcc0','#3d6b8f');

// Church tower
fill(env,11,1,-27,17,8,-21,'#e8e2d5');
setV(env,13,2,-20,'#ffd968'); setV(env,15,4,-20,'#ffd968'); setV(env,13,6,-20,'#ffd968');
fill(env,12,9,-26,16,9,-22,'#3d4a6b'); fill(env,13,10,-25,15,10,-23,'#3d4a6b');
fill(env,14,11,-24,14,11,-24,'#3d4a6b');
setV(env,14,12,-24,'#ffd84d'); setV(env,14,13,-24,'#ffd84d');
setV(env,13,13,-24,'#ffd84d'); setV(env,15,13,-24,'#ffd84d');

// Market stall
fill(env,-10,2,-10,-10,2,-10,'#4a2e1c'); fill(env,-6,2,-10,-6,2,-10,'#4a2e1c');
fill(env,-10,2,-8,-10,2,-8,'#4a2e1c'); fill(env,-6,2,-8,-6,2,-8,'#4a2e1c');
for(let x=-10;x<=-6;x++) for(let z=-10;z<=-8;z++)
  setV(env,x,3,z, ((x+z)%2===0) ? '#d33c2a' : '#ffffff');
crate(env,-9,1,-9);

// Lighthouse
(function lighthouse(x,z){
  for(let y=1;y<=10;y++){
    const r = 4.2 - y*0.32;
    for(let dx=-4;dx<=4;dx++) for(let dz=-4;dz<=4;dz++)
      if(dx*dx+dz*dz <= r*r)
        setV(env,x+dx,y,z+dz, (y%3===0) ? '#c33c30' : (rand()<0.1 ? '#e6e0d0' : '#f2efe6'));
  }
  fill(env,x-2,11,z-2,x+2,11,z+2,'#2b2b35');
  fill(env,x-1,12,z-1,x+1,12,z+1,'#ffd84d');
  fill(env,x-2,13,z-2,x+2,13,z+2,'#2b2b35');
  fill(env,x-1,14,z-1,x+1,14,z+1,'#2b2b35');
  setV(env,x,15,z,'#2b2b35');
  setV(env,x,1,z+3,'#5b3a22'); setV(env,x,2,z+3,'#5b3a22');
  for(let dx=-6;dx<=6;dx++) for(let dz=-5;dz<=5;dz++)
    if(dx*dx+dz*dz>20 && rand()<0.28) setV(env,x+dx,1,z+dz,'#8a8a8a');
})(-28,-12);

tree(-28,-14); tree(-24,-28); tree(8,-28); tree(-12,-29); tree(26,-26);
tree(-30,-24); tree(30,-20); tree(-20,-10); tree(18,-28);

// Props
barrel(env,-3,2,6); barrel(env,3,2,14); crate(env,-2,2,14); crate(env,2,2,-3);
crate(env,-20,1,-12); barrel(env,24,1,-10);
sailor(env,-2,2,-2,'#3a6aa8'); sailor(env,2,2,16,'#d33c2a'); sailor(env,-6,1,-9,'#ffffff');
rowboat(-14,14); rowboat(-20,24); rowboat(22,28);
buoy(-6,26,'#d33c2a'); buoy(20,4,'#ffffff'); buoy(-26,8,'#d33c2a'); buoy(26,20,'#ffd84d');
cloud(-20,26,-10); cloud(15,28,10); cloud(25,25,-20); cloud(-10,27,25); cloud(0,29,-25);

function island(cx,cz){
  for(let dx=-5;dx<=5;dx++) for(let dz=-4;dz<=4;dz++){
    if(dx*dx+dz*dz<=26) setV(env,cx+dx,0,cz+dz,pick(sandPal));
    if(dx*dx+dz*dz<=10) setV(env,cx+dx,1,cz+dz,pick(grassPal));
  }
  tree(cx,cz);
}
island(-52,52); island(48,58);

// ---------- Ship ----------
const CX = 12, BOW = -4, STERN = 24;
for(let zi=BOW; zi<=STERN; zi++){
  const t = (zi-BOW)/(STERN-BOW);
  let half = t<0.3 ? 1+(t/0.3)*2.6 : t<0.75 ? 4 : 4-((t-0.75)/0.25)*1.2;
  const hi = Math.max(1, Math.round(half));
  for(let dx=-hi; dx<=hi; dx++){
    const x = CX+dx;
    for(let y=1;y<=4;y++)
      setV(shipMap,x,y,zi, y===1 ? '#8f3b2a' : y===2 ? '#4a2e1e' : y===3 ? '#23232e' : '#e8e6dc');
    if(hi>1 && dx>-(hi-1) && dx<(hi-1)) setV(shipMap,x,5,zi,pick(['#b08a55','#a87a4a','#c09a64']));
    setV(shipMap,x,6,zi,'#23232e');
  }
  if(zi===BOW || zi===STERN) for(let dx=-hi;dx<=hi;dx++) setV(shipMap,CX+dx,6,zi,'#23232e');
}
// Bowsprit
for(let i=0;i<=6;i++) setV(shipMap,CX,5-Math.floor(i/2),BOW-1-i,'#3a2a1a');

function mast(z,top){ fill(shipMap,CX,6,z,CX,top,z,'#3a2a1a'); }
mast(1,18); mast(10,22); mast(17,17);

function squareSail(z,yardY,half,height){
  fill(shipMap,CX-half,yardY,z,CX+half,yardY,z,'#3a2a1a');
  for(let r=1;r<=height;r++){
    const w = (r===height) ? half-1 : half;
    for(let dx=-w;dx<=w;dx++)
      setV(shipMap,CX+dx,yardY-r,z, dx%3===0 ? '#d8c48e' : pick(['#f6ead0','#f1e2bd','#eee0b8']));
  }
}
squareSail(1,17,5,4); squareSail(1,13,4,3); squareSail(1,9,3,3);
squareSail(10,21,6,4); squareSail(10,17,5,4); squareSail(10,13,4,3); squareSail(10,9,3,3);
squareSail(17,16,4,3); squareSail(17,12,3,3);

function triangleSail(z0,y0,z1,yTop1,yBot1){
  for(let z=z0;z<=z1;z++){
    const t=(z-z0)/(z1-z0);
    const yTop=Math.round(y0+(yTop1-y0)*t), yBot=Math.round(y0+(yBot1-y0)*t);
    for(let y=yBot;y<=yTop;y++) setV(shipMap,CX,y,z, y%3===0 ? '#d8c48e' : '#f6ead0');
  }
}
triangleSail(-10,4,1,17,6);   // jib
triangleSail(10,22,17,17,6);  // spanker

// Stern cabin
fill(shipMap,10,6,20,14,7,24,'#e8e6dc');
fill(shipMap,10,8,20,14,8,24,'#8f3b2a');
setV(shipMap,9,6,22,'#ffd84d'); setV(shipMap,15,6,22,'#ffd84d');
setV(shipMap,11,6,25,'#ffd84d'); setV(shipMap,13,6,25,'#ffd84d'); setV(shipMap,12,7,25,'#ffd84d');

// Cargo, lifeboat, anchor, people
crate(shipMap,9,6,4); crate(shipMap,13,6,6);
barrel(shipMap,9,6,13); barrel(shipMap,13,6,14);
box(shipMap,10,6,12,4,1,2,'#4a2e1c');
fill(shipMap,8,3,-1,8,5,-1,'#111111');
setV(shipMap,7,3,-1,'#111111'); setV(shipMap,9,3,-1,'#111111'); setV(shipMap,8,2,-1,'#111111');
sailor(shipMap,10,6,8,'#d33c2a'); sailor(shipMap,14,6,15,'#3a6aa8'); sailor(shipMap,12,9,22,'#ffffff');

// Flag
setV(shipMap,CX,23,10,'#3a2a1a');
setV(shipMap,13,22,10,'#d33c2a'); setV(shipMap,14,23,10,'#d33c2a');
setV(shipMap,15,22,10,'#d33c2a'); setV(shipMap,16,23,10,'#ffffff'); setV(shipMap,17,22,10,'#d33c2a');

// ---------- Build InstancedMeshes ----------
function makeVoxelMesh(map){
  const voxels = Array.from(map.values());
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1,1,1),
    new THREE.MeshStandardMaterial({ roughness:0.9, metalness:0 }),
    voxels.length
  );
  const dummy = new THREE.Object3D(), col = new THREE.Color();
  voxels.forEach((v,i)=>{
    dummy.position.set(v.x,v.y,v.z); dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, col.set(v.c));
  });
  mesh.castShadow = true; mesh.receiveShadow = true;
  mesh.instanceMatrix.needsUpdate = true;
  if(mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  return { mesh, voxels };
}
const envBuilt = makeVoxelMesh(env); scene.add(envBuilt.mesh);
const shipGroup = new THREE.Group(); scene.add(shipGroup);
const shipBuilt = makeVoxelMesh(shipMap); shipGroup.add(shipBuilt.mesh);

// Rigging
const pts = [];
function seg(x1,y1,z1,x2,y2,z2){ pts.push(x1,y1,z1,x2,y2,z2); }
seg(12,18,1, 12,3,-10); seg(12,22,10, 12,5,-4); seg(12,22,10, 12,5,24);
seg(12,18,1, 12,22,10); seg(12,22,10, 12,17,17); seg(12,18,1, 12,5,24);
[[1,18],[10,22],[17,17]].forEach(([z,top])=>{ seg(12,top,z, 8,5,z); seg(12,top,z, 16,5,z); });
const rigging = new THREE.LineSegments(
  new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color:0x111111, transparent:true, opacity:0.7 })
);
rigging.geometry.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
shipGroup.add(rigging);

const rope = new THREE.Line(
  new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(8,4,10), new THREE.Vector3(4,1,10)]),
  new THREE.LineBasicMaterial({ color:0x222222 })
);
scene.add(rope);

// Animated water waves
const foamColors = new Set(['#d9f2f5','#9fd8e6','#c5e9ef','#eef7f5','#d8f0f0']);
const waves = [];
envBuilt.voxels.forEach((v,i)=>{ if(v.y===1 && foamColors.has(v.c)) waves.push({i,x:v.x,z:v.z}); });
const waveDummy = new THREE.Object3D();

// Gulls
const gulls = [];
function makeGull(x,y,z,phase){
  const g = new THREE.Group();
  const white = new THREE.MeshStandardMaterial({ color:0xffffff, roughness:0.8 });
  const dark = new THREE.MeshStandardMaterial({ color:0x222222, roughness:0.8 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(1,0.4,2), white); g.add(body);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.6,0.6,0.6), white); head.position.set(0,0.2,1.2); g.add(head);
  const beak = new THREE.Mesh(new THREE.BoxGeometry(0.3,0.2,0.6), new THREE.MeshStandardMaterial({color:0xffd84d}));
  beak.position.set(0,0.2,1.8); g.add(beak);
  const left = new THREE.Group(); left.position.set(-0.5,0,0);
  const lw = new THREE.Mesh(new THREE.BoxGeometry(2.2,0.15,1.1), white); lw.position.x=-1.1; left.add(lw);
  const lt = new THREE.Mesh(new THREE.BoxGeometry(0.7,0.15,1.1), dark); lt.position.x=-2.0; left.add(lt); g.add(left);
  const right = new THREE.Group(); right.position.set(0.5,0,0);
  const rw = new THREE.Mesh(new THREE.BoxGeometry(2.2,0.15,1.1), white); rw.position.x=1.1; right.add(rw);
  const rt = new THREE.Mesh(new THREE.BoxGeometry(0.7,0.15,1.1), dark); rt.position.x=2.0; right.add(rt); g.add(right);
  g.position.set(x,y,z); g.rotation.y = phase; scene.add(g);
  gulls.push({g,left,right,phase,baseY:y});
}
makeGull(5,20,8,0.4); makeGull(-12,22,2,1.4); makeGull(20,18,18,2.5); makeGull(-30,20,-5,3.4);

// ---------- UI ----------
document.getElementById('voxelCount').textContent = (env.size + shipMap.size).toLocaleString() + ' voxels';

const views = {
  overview: { pos:[38,26,44], target:[0,4,4] },
  ship:     { pos:[30,13,34], target:[12,9,10] },
  harbor:   { pos:[-38,14,20], target:[-24,6,-10] },
  town:     { pos:[8,18,-42], target:[0,4,-18] }
};
function goTo(name){
  camera.position.set(...views[name].pos);
  controls.target.set(...views[name].target);
  controls.update();
  document.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('active', b.dataset.view===name));
}
document.querySelectorAll('[data-view]').forEach(b=> b.addEventListener('click', ()=>goTo(b.dataset.view)));

let auto = true;
const btnAuto = document.getElementById('btnAuto');
function setAuto(v){
  auto = v; controls.autoRotate = v;
  btnAuto.textContent = v ? '⏸ Auto-Rotate' : '▶ Auto-Rotate';
  btnAuto.classList.toggle('active', v);
}
btnAuto.addEventListener('click', ()=>setAuto(!auto));
renderer.domElement.addEventListener('pointerdown', ()=>{ if(auto) setAuto(false); });

let isNight = false;
const btnNight = document.getElementById('btnNight');
btnNight.addEventListener('click', ()=>{
  isNight = !isNight;
  scene.background.set(isNight ? 0x101c33 : 0x87c9e8);
  scene.fog.color.set(isNight ? 0x101c33 : 0x87c9e8);
  sun.intensity = isNight ? 0.35 : 2.8;
  sun.color.set(isNight ? 0x8fb6ff : 0xfff2d0);
  hemi.intensity = isNight ? 0.25 : 1.1;
  lighthouseLight.intensity = isNight ? 60 : 10;
  lampLight.intensity = isNight ? 30 : 8;
  btnNight.textContent = isNight ? '☀ Day' : '🌙 Night';
  btnNight.classList.toggle('active', isNight);
});

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

// ---------- Animate ----------
const clock = new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  waves.forEach(w=>{
    waveDummy.position.set(w.x, 1 + Math.sin(t*1.8 + w.x*0.35 + w.z*0.45)*0.12, w.z);
    waveDummy.updateMatrix(); envBuilt.mesh.setMatrixAt(w.i, waveDummy.matrix);
  });
  if(waves.length) envBuilt.mesh.instanceMatrix.needsUpdate = true;

  shipGroup.position.y = Math.sin(t*0.9)*0.08;
  shipGroup.rotation.z = Math.sin(t*0.9)*0.012;
  shipGroup.rotation.x = Math.sin(t*0.7)*0.008;

  gulls.forEach(({g,left,right,phase,baseY})=>{
    const flap = Math.sin(t*6 + phase)*0.45;
    left.rotation.z = -flap; right.rotation.z = flap;
    g.position.y = baseY + Math.sin(t*1.2 + phase)*0.5;
    g.rotation.y = phase + Math.sin(t*0.15 + phase)*0.3;
  });

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

