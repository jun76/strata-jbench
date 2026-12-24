Paste the code below into a single `.html` file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  body { margin:0; overflow:hidden; background:#87ceeb; font-family:system-ui, sans-serif; }
  canvas { display:block; }
  .panel {
    position:absolute; top:16px; left:16px; z-index:10;
    background:rgba(12,24,38,.82); color:#fff; padding:14px 16px;
    border-radius:12px; max-width:340px; backdrop-filter: blur(6px);
    box-shadow:0 8px 24px rgba(0,0,0,.25);
  }
  .panel h1 { margin:0 0 6px; font-size:22px; letter-spacing:.5px; }
  .panel p { margin:0; opacity:.85; font-size:14px; line-height:1.45; }
  .controls { position:absolute; top:16px; right:16px; z-index:10; display:flex; gap:8px; }
  .controls button {
    padding:9px 13px; border-radius:999px; border:1px solid rgba(255,255,255,.5);
    background:rgba(12,24,38,.85); color:#fff; cursor:pointer; font-size:14px;
  }
  .controls button.active { background:#d9a441; border-color:#d9a441; color:#111; }
  .hint {
    position:absolute; bottom:16px; left:50%; transform:translateX(-50%); z-index:10;
    background:rgba(12,24,38,.75); color:#fff; padding:8px 16px; border-radius:999px;
    font-size:14px; white-space:nowrap;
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
<div class="panel">
  <h1>⚓ A Sailing Ship at a Harbor</h1>
  <p>Voxel-art harbor: a three-masted sailing ship alongside the quay, lighthouse, town, crane, boats and clouds. Everything is built from cubes.</p>
</div>
<div class="controls">
  <button id="rotateBtn" class="active">Auto-Rotate</button>
  <button id="nightBtn">Night</button>
  <button id="resetBtn">Reset View</button>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / Scene ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x87ceeb, 65, 130);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 300);
camera.position.set(28, 18, 32);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.minDistance = 10;
controls.maxDistance = 85;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

// Lights
const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x6a8a55, 0.75);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffe8c0, 1.45);
sun.position.set(25, 35, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38; sun.shadow.camera.right = 38;
sun.shadow.camera.top = 38; sun.shadow.camera.bottom = -38;
sun.shadow.camera.far = 90;
scene.add(sun);

// Sea floor plane beyond the voxel grid
const seaPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(240, 240),
  new THREE.MeshLambertMaterial({ color: 0x2f6aa8 })
);
seaPlane.rotation.x = -Math.PI/2;
seaPlane.position.y = -1.2;
seaPlane.receiveShadow = true;
scene.add(seaPlane);

// ---------- Voxel helpers ----------
const C = {
  waterDeep:'#1a6fa8', waterMid:'#2f8fc4', waterLight:'#5bb3d9', foam:'#ffffff',
  grassDark:'#3f8a3a', grassMid:'#57a84a', grassLight:'#7fc45e', dirt:'#8a6a4a', sand:'#d9c48a',
  stoneDark:'#6b6b6b', stoneLight:'#9a9a9a', stoneMid:'#7f7f7f', black:'#222222', grey:'#555555',
  hullRed:'#7a2e2e', hullDark:'#3a2420', gold:'#d9a441',
  woodLight:'#c9a06a', woodMid:'#a87a4a', woodDark:'#6e4a2e', woodBrown:'#8a5a35',
  sailWhite:'#f2ead9', sailShade:'#d9cbb0', sailEdge:'#b8a88a', sailSeam:'#c9b48e',
  wallWhite:'#f0e8d8', wallCream:'#e8d9b0', wallPink:'#e8b8a8', wallYellow:'#e8c86a',
  roofRed:'#a63a35', roofBlue:'#3a5a8a', roofGrey:'#6a6a6a', roofBrown:'#7a4a2e', brick:'#a05040',
  windowDark:'#203a5a', windowLit:'#ffd86a', door:'#5a3a2a',
  greenDark:'#2f7a2e', greenMid:'#3f9a3e', greenLight:'#6fbf5a', trunk:'#5a3a24',
  yellowLight:'#ffd86a', sunYellow:'#ffdf5a', cloudWhite:'#ffffff', mast:'#5a3a24'
};

function newColl(){ return new Map(); }
function addVoxel(coll, x, y, z, color){
  if(!coll.has(color)) coll.set(color, []);
  coll.get(color).push([x, y, z]);
}
function addBox(coll, x0, x1, y0, y1, z0, z1, color){
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++)
    addVoxel(coll, x, y, z, color);
}
function buildMeshes(coll){
  const geom = new THREE.BoxGeometry(1,1,1);
  const dummy = new THREE.Object3D();
  const meshes = [];
  coll.forEach((list, color) => {
    const mat = new THREE.MeshLambertMaterial({ color });
    const mesh = new THREE.InstancedMesh(geom, mat, list.length);
    list.forEach((p, i) => {
      dummy.position.set(p[0], p[1], p[2]);
      dummy.rotation.set(0,0,0); dummy.scale.set(1,1,1);
      dummy.updateMatrix(); mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.castShadow = true; mesh.receiveShadow = true;
    meshes.push(mesh);
  });
  return meshes;
}
function rnd(x, z){ const h = Math.sin(x*127.1 + z*311.7)*43758.5453; return h - Math.floor(h); }
function diagonal(coll, x1,y1,z1, x2,y2,z2, color){
  const steps = Math.max(Math.abs(x2-x1), Math.abs(y2-y1), Math.abs(z2-z1));
  for(let i=0;i<=steps;i++){
    addVoxel(coll,
      Math.round(x1 + (x2-x1)*i/steps),
      Math.round(y1 + (y2-y1)*i/steps),
      Math.round(z1 + (z2-z1)*i/steps), color);
  }
}
function sailRect(coll, cx, yBottom, yTop, wBottom, wTop){
  for(let y=yBottom; y<=yTop; y++){
    const t = (y-yBottom)/(yTop-yBottom);
    const w = wBottom + (wTop-wBottom)*t;
    const half = Math.floor(w/2);
    for(let x=cx-half; x<=cx+half; x++){
      let c = (y%2===0) ? C.sailWhite : C.sailShade;
      if(y%3===0) c = C.sailSeam;
      if(x===cx-half || x===cx+half) c = C.sailEdge;
      addVoxel(coll, x, y, 0, c);
    }
  }
}
function makeHouse(coll, cx, cz, w, d, h, wall, roof){
  const x0 = cx - Math.floor(w/2), x1 = x0 + w - 1;
  const z0 = cz - Math.floor(d/2), z1 = z0 + d - 1;
  for(let x=x0;x<=x1;x++) for(let y=1;y<=h;y++) for(let z=z0;z<=z1;z++){
    let c = wall;
    if(z===z1 && (y===2 || y===4) && x!==cx) c = (y===2 ? C.windowLit : C.windowDark);
    if(z===z1 && y===1 && x===cx) c = C.door;
    addVoxel(coll, x, y, z, c);
  }
  let level = 1;
  while(true){
    const rx0=x0+level, rx1=x1-level, rz0=z0+level, rz1=z1-level;
    if(rx0>rx1 || rz0>rz1) break;
    addBox(coll, rx0, rx1, h+level, h+level, rz0, rz1, roof);
    level++;
  }
  addVoxel(coll, x0+1, h+1, z0, C.brick);
  addVoxel(coll, x0+1, h+2, z0, C.brick);
}
function makeTree(coll, x, z){
  addVoxel(coll, x, 1, z, C.trunk); addVoxel(coll, x, 2, z, C.trunk);
  addBox(coll, x-1, x+1, 3, 3, z-1, z+1, C.greenDark);
  addBox(coll, x-1, x+1, 4, 4, z-1, z+1, C.greenMid);
  addVoxel(coll, x-1, 4, z-1, C.greenLight); addVoxel(coll, x+1, 4, z+1, C.greenLight);
  addVoxel(coll, x, 5, z, C.greenLight);
}
function makeCrateStack(coll, x, z, levels){
  for(let l=0;l<levels;l++){
    const y = 2+l;
    for(let dx=0;dx<2;dx++) for(let dz=0;dz<2;dz++)
      addVoxel(coll, x+dx, y, z+dz, (dx+dz)%2===0 ? C.woodLight : C.woodDark);
  }
}
function makeBarrel(coll, x, z){
  addVoxel(coll, x, 2, z, C.woodDark);
  addVoxel(coll, x, 3, z, C.woodBrown);
  addVoxel(coll, x, 4, z, C.woodDark);
}

// ---------- World: water, land, dock, town ----------
const world = newColl();

// Water
for(let x=-32;x<=32;x++) for(let z=-4;z<=28;z++){
  const r = rnd(x,z);
  addVoxel(world, x, 0, z, r<0.12 ? C.waterLight : r<0.35 ? C.waterMid : C.waterDeep);
  if(rnd(x*2,z*3)<0.015 && !(x>=-11 && x<=11 && z>=0 && z<=6))
    addVoxel(world, x, 1, z, C.foam);
}
// Land
for(let x=-32;x<=32;x++) for(let z=-28;z<=-15;z++){
  if(z===-15) addVoxel(world, x, 0, z, C.dirt);
  else {
    const r = rnd(x,z);
    addVoxel(world, x, 0, z, r<0.3 ? C.grassLight : r<0.65 ? C.grassMid : C.grassDark);
  }
}
// Dock / quay
for(let x=-20;x<=20;x++) for(let z=-14;z<=-5;z++){
  addVoxel(world, x, 0, z, C.stoneDark);
  addVoxel(world, x, 1, z, rnd(x,z)<0.2 ? C.stoneMid : C.stoneLight);
}
// Bollards & lamps
for(let x=-18;x<=18;x+=4){ addVoxel(world,x,2,-5,C.black); addVoxel(world,x,3,-5,C.grey); }
for(let x of [-16,-8,0,8,16]){
  addVoxel(world,x,2,-6,C.grey); addVoxel(world,x,3,-6,C.grey); addVoxel(world,x,4,-6,C.grey);
  addVoxel(world,x,5,-6,C.yellowLight);
}
// Crates & barrels on quay
makeCrateStack(world, -14, -11, 2); makeCrateStack(world, -12, -10, 1);
makeCrateStack(world, 13, -11, 2); makeCrateStack(world, 15, -10, 1);
makeCrateStack(world, -4, -10, 1); makeCrateStack(world, 6, -12, 1);
makeBarrel(world, -10, -8); makeBarrel(world, 10, -9); makeBarrel(world, -17, -8); makeBarrel(world, 18, -9);
// Crane
addBox(world, -15, -13, 2, 2, -10, -8, C.stoneDark);
for(let y=2;y<=8;y++) addVoxel(world, -14, y, -9, C.grey);
for(let x=-17;x<=-11;x++) addVoxel(world, x, 8, -9, C.woodDark);
for(let y=4;y<=7;y++) addVoxel(world, -16, y, -9, C.black);
addVoxel(world, -16, 3, -9, C.gold);
// Lighthouse at (-18,-9)
addBox(world, -20, -16, 2, 2, -11, -7, C.stoneDark);
for(let y=3;y<=10;y++) addBox(world, -19, -17, y, y, -10, -8, y%2===0 ? C.wallWhite : C.roofRed);
addBox(world, -20, -16, 11, 11, -11, -7, C.black);
addBox(world, -19, -18, 12, 12, -10, -9, C.yellowLight);
addBox(world, -19, -18, 13, 13, -10, -9, C.black);
addVoxel(world, -18, 14, -9, C.roofRed);
// Town houses
makeHouse(world, -22, -20, 7, 5, 4, C.wallCream, C.roofRed);
makeHouse(world, -14, -20, 6, 5, 3, C.wallWhite, C.roofBlue);
makeHouse(world, -6, -20, 7, 5, 4, C.wallPink, C.roofRed);
makeHouse(world, 2, -20, 6, 5, 3, C.wallCream, C.roofGrey);
makeHouse(world, 10, -20, 7, 5, 4, C.wallWhite, C.roofRed);
makeHouse(world, 18, -20, 6, 5, 3, C.wallYellow, C.roofBrown);
makeHouse(world, 26, -20, 7, 5, 4, C.wallCream, C.roofBlue);
makeHouse(world, -18, -25, 6, 4, 3, C.wallWhite, C.roofRed);
makeHouse(world, -2, -25, 6, 4, 3, C.wallCream, C.roofBlue);
makeHouse(world, 14, -25, 6, 4, 3, C.wallPink, C.roofGrey);
makeHouse(world, 24, -25, 6, 4, 3, C.wallYellow, C.roofBrown);
// Trees
for(let x of [-19,-11,-2,6,15,23]) makeTree(world, x, -17);
makeTree(world, -30, -18); makeTree(world, 30, -18); makeTree(world, -30, -24); makeTree(world, 30, -24);
// Voxel sun
addBox(world, -27, -25, 26, 26, -23, -21, C.sunYellow);
// Small rowboat
for(let x=11;x<=15;x++) addVoxel(world, x, 1, -2, C.hullDark);
for(let y=2;y<=4;y++) addVoxel(world, 13, y, -2, C.mast);
addVoxel(world, 13, 3, -2, C.sailWhite);
// Distant islands
addBox(world, -30, -26, 0, 0, 36, 40, C.grassMid);
addBox(world, 26, 30, 0, 0, 40, 44, C.grassMid);
makeTree(world, -28, 38); makeTree(world, 28, 42);

buildMeshes(world).forEach(m => scene.add(m));

// ---------- Sailing ship (separate group so it can bob) ----------
const ship = newColl();
const profile = [[-10,0],[-9,1],[-8,2],[-7,2],[-6,2],[-5,2],[-4,2],[-3,2],[-2,2],
                 [-1,2],[0,2],[1,2],[2,2],[3,2],[4,2],[5,2],[6,2],[7,2],[8,1],[9,1],[10,0]];
for(const [x,h] of profile){
  for(let y=1;y<=2;y++) for(let dz=-h;dz<=h;dz++){
    let c = y===1 ? C.hullDark : C.hullRed;
    if(y===2 && Math.abs(dz)===h && h>0) c = C.gold;
    addVoxel(ship, x, y, dz, c);
  }
  for(let dz=-h;dz<=h;dz++){
    addVoxel(ship, x, 3, dz, Math.abs(dz)===h ? C.hullDark : (x%2===0 ? C.woodLight : C.woodMid));
    if(y!==undefined){}
  }
  // foam crest around hull
  addVoxel(ship, x, 1, h+1, C.foam); addVoxel(ship, x, 1, -h-1, C.foam);
}
addVoxel(ship, -10, 4, 0, C.gold);               // figurehead
addVoxel(ship, 10, 4, 0, C.hullDark); addVoxel(ship, 10, 5, 0, C.hullDark); // stern post
addVoxel(ship, -9, 3, 2, C.grey);               // anchor

// Deck cabins
addBox(ship, -8, -6, 4, 5, -1, 1, C.wallCream);
addBox(ship, -8, -6, 6, 6, -1, 1, C.roofBrown);
addBox(ship, -1, 1, 4, 5, -1, 1, C.wallWhite);
addBox(ship, -1, 1, 6, 6, -1, 1, C.roofRed);
addBox(ship, 5, 8, 4, 6, -1, 1, C.wallCream);
addBox(ship, 5, 8, 7, 7, -1, 1, C.roofBrown);
addVoxel(ship, -7, 4, 1, C.windowDark); addVoxel(ship, 0, 4, 1, C.windowDark);
addVoxel(ship, 6, 4, 1, C.windowLit); addVoxel(ship, 7, 5, 1, C.windowDark);
addVoxel(ship, 1, 4, 0, C.black); addVoxel(ship, 1, 5, 0, C.black); // wheel
// Deck cargo
for(let [x,z] of [[-4,2],[-4,-2],[3,2],[3,-2]]){
  addVoxel(ship, x, 4, z, C.woodDark); addVoxel(ship, x, 5, z, C.woodBrown); addVoxel(ship, x, 6, z, C.woodDark);
}
addVoxel(ship, -5, 4, 1, C.woodLight); addVoxel(ship, -5, 5, 1, C.woodDark);
addVoxel(ship, 4, 4, -1, C.woodLight); addVoxel(ship, 4, 5, -1, C.woodDark);
// Masts
for(let y=4;y<=14;y++) addVoxel(ship, -2, y, 0, C.mast);
for(let y=4;y<=12;y++) addVoxel(ship, -6, y, 0, C.mast);
for(let y=4;y<=10;y++) addVoxel(ship, 7, y, 0, C.mast);
addVoxel(ship, -3, 10, 0, C.mast); addVoxel(ship, -1, 10, 0, C.mast);
// Sails
sailRect(ship, -2, 6, 13, 9, 5);   // main sail
sailRect(ship, -6, 6, 11, 7, 3);   // fore sail
sailRect(ship, 7, 5, 9, 5, 3);     // mizzen sail
for(let y=4;y<=11;y++){            // jib (triangle)
  const xd = Math.round(-6 - (11-y)*(4/7));
  for(let x=xd;x<=-6;x++) addVoxel(ship, x, y, 0, y%2===0 ? C.sailWhite : C.sailShade);
}
for(let y=5;y<=9;y++){             // spanker (triangle)
  const xd = Math.round(7 + (9-y)*0.75);
  for(let x=7;x<=xd;x++) addVoxel(ship, x, y, 0, y%2===0 ? C.sailWhite : C.sailShade);
}
// Rigging
diagonal(ship, -2, 14, 0, -10, 4, 0, C.black);
diagonal(ship, -2, 14, 0, 10, 5, 0, C.black);
diagonal(ship, -6, 12, 0, -10, 4, 0, C.black);
diagonal(ship, -6, 12, 0, -2, 14, 0, C.black);
diagonal(ship, 7, 10, 0, 10, 5, 0, C.black);
diagonal(ship, 7, 10, 0, -2, 14, 0, C.black);
// Flags
addVoxel(ship, 11, 6, 0, C.roofRed); addVoxel(ship, 12, 6, 0, C.roofRed);
addVoxel(ship, -3, 15, 0, C.roofRed); addVoxel(ship, -4, 15, 0, C.roofRed);

const shipGroup = new THREE.Group();
buildMeshes(ship).forEach(m => shipGroup.add(m));
shipGroup.position.set(0, 0, 3);
scene.add(shipGroup);

// ---------- Clouds ----------
const clouds = newColl();
for(let [cx,cz] of [[-20,-15],[-8,-20],[5,-12],[18,-18],[28,-10]]){
  for(let dx=-3;dx<=3;dx++) for(let dz=-2;dz<=2;dz++){
    if(rnd(cx+dx, cz+dz) < 0.65) addVoxel(clouds, cx+dx, 0, cz+dz, C.cloudWhite);
    if(rnd(cx*2+dx, cz*3+dz) < 0.22) addVoxel(clouds, cx+dx, 1, cz+dz, C.cloudWhite);
  }
}
const cloudGroup = new THREE.Group();
buildMeshes(clouds).forEach(m => cloudGroup.add(m));
cloudGroup.position.set(0, 22, 0);
scene.add(cloudGroup);

// ---------- Lighthouse beam ----------
const beamMat = new THREE.MeshBasicMaterial({ color: 0xffe28a, transparent: true, opacity: 0.28, depthWrite: false });
const beamGroup = new THREE.Group();
beamGroup.position.set(-18, 12, -9);
const beam = new THREE.Mesh(new THREE.ConeGeometry(2.2, 12, 20, 1, true), beamMat);
beam.rotation.z = Math.PI/2;
beam.position.x = 6;
beamGroup.add(beam);
scene.add(beamGroup);

// ---------- Birds ----------
const birds = [];
const birdGeom = new THREE.BoxGeometry(0.8, 0.3, 0.3);
for(let i=0;i<4;i++){
  const b = new THREE.Mesh(birdGeom, new THREE.MeshLambertMaterial({ color: 0x222222 }));
  scene.add(b); birds.push(b);
}

// ---------- UI ----------
let isNight = false;
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(28, 18, 32);
  controls.target.set(0, 3, 0);
  controls.update();
});
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.classList.toggle('active', controls.autoRotate);
});
document.getElementById('nightBtn').addEventListener('click', (e) => {
  isNight = !isNight;
  e.target.textContent = isNight ? 'Day' : 'Night';
  e.target.classList.toggle('active', isNight);
  if(isNight){
    scene.background.set(0x0b1e33); scene.fog.color.set(0x0b1e33);
    sun.intensity = 0.25; hemi.intensity = 0.35; beamMat.opacity = 0.45;
  } else {
    scene.background.set(0x87ceeb); scene.fog.color.set(0x87ceeb);
    sun.intensity = 1.45; hemi.intensity = 0.75; beamMat.opacity = 0.28;
  }
});

addEventListener('resize', () => {
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t*0.9)*0.12;
  shipGroup.rotation.z = Math.sin(t*0.5)*0.015;
  shipGroup.rotation.x = Math.sin(t*0.7)*0.012;
  cloudGroup.position.x = Math.sin(t*0.05)*2.5;
  cloudGroup.position.z = Math.cos(t*0.04)*1.5;
  beamGroup.rotation.y += 0.01;
  if(isNight) beamMat.opacity = 0.45 + Math.sin(t*3)*0.08;
  birds.forEach((b, i) => {
    const a = t*0.25 + i*1.57;
    b.position.set(Math.cos(a)*18, 18 + Math.sin(t*2+i)*0.5, Math.sin(a)*12 - 12);
  });
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

