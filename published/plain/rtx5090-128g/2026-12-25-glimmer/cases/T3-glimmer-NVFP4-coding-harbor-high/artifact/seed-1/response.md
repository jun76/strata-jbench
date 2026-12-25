```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  html, body { margin:0; padding:0; width:100%; height:100%; overflow:hidden; background:#87CEEB; font-family: system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif; }
  canvas { display:block; }
  #ui {
    position:absolute; top:18px; left:18px; z-index:10; color:#fff;
    background:rgba(8, 35, 62, 0.62); backdrop-filter: blur(8px);
    border:1px solid rgba(255,255,255,0.28); border-radius:16px;
    padding:16px 18px; max-width:360px; box-shadow:0 12px 30px rgba(0,0,0,.25);
  }
  #ui .badge { font-size:11px; letter-spacing:.18em; font-weight:800; color:#FFE9A3; text-transform:uppercase; }
  #ui h1 { margin:6px 0 6px; font-size:24px; line-height:1.15; font-weight:800; }
  #ui p { margin:0; font-size:13px; line-height:1.5; color:#DFF1FF; }
  #ui button {
    margin-top:12px; border:0; cursor:pointer; border-radius:999px; padding:9px 14px;
    background:#FFD166; color:#203040; font-weight:800; font-size:13px;
  }
  #ui button:hover { background:#FFE29A; }
  #hint {
    position:absolute; left:50%; bottom:18px; transform:translateX(-50%); z-index:10;
    color:#fff; background:rgba(8,35,62,.62); backdrop-filter: blur(8px);
    border:1px solid rgba(255,255,255,.25); border-radius:999px; padding:9px 16px;
    font-size:13px; font-weight:600; white-space:nowrap; box-shadow:0 8px 24px rgba(0,0,0,.2);
  }
  @media (max-width: 640px){ #ui h1{font-size:20px} #hint{font-size:12px; max-width:92vw; white-space:normal; text-align:center;} }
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
  <div class="badge">Voxel Art • Three.js</div>
  <h1>⚓ A Sailing Ship<br>Calling at a Harbor</h1>
  <p>A fully procedural voxel harbor, sailing ship, lighthouse, quay and market — generated in your browser. No external models.</p>
  <button id="resetView">↺ Reset view</button>
</div>
<div id="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene / Camera ---------- */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87CEEB);
scene.fog = new THREE.Fog(0x87CEEB, 65, 130);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 300);
camera.position.set(24, 17, 30);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 12;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;

/* ---------- Lights ---------- */
scene.add(new THREE.HemisphereLight(0xBFE3FF, 0x6B8A5A, 0.95));

const sun = new THREE.DirectionalLight(0xFFF2C4, 1.7);
sun.position.set(25, 35, 20);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38; sun.shadow.camera.right = 38;
sun.shadow.camera.top = 38;   sun.shadow.camera.bottom = -38;
sun.shadow.camera.near = 1;    sun.shadow.camera.far = 110;
scene.add(sun);

/* ---------- Voxel helpers ---------- */
function rnd(x, z) {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

class VoxelSet {
  constructor(){ this.map = new Map(); }
  add(x,y,z,color){
    this.map.set(x + '_' + y + '_' + z, { x, y, z, color });
  }
  build(){
    const voxels = [...this.map.values()];
    const geo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
    const mat = new THREE.MeshLambertMaterial();
    const mesh = new THREE.InstancedMesh(geo, mat, voxels.length);
    const dummy = new THREE.Object3D();
    const col = new THREE.Color();
    voxels.forEach((v,i)=>{
      dummy.position.set(v.x, v.y, v.z);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      mesh.setColorAt(i, col.set(v.color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }
}

function addBox(set, x0,x1, y0,y1, z0,z1, color){
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++){
    if(Array.isArray(color)){
      const c = color[Math.floor(rnd(x*1.7 + y*3.1, z*1.9) * color.length) % color.length];
      set.add(x,y,z,c);
    } else set.add(x,y,z,color);
  }
}

const staticSet = new VoxelSet();
const shipSet   = new VoxelSet();
const cloudSet  = new VoxelSet();

/* ---------- Water ---------- */
{
  const blues = [0x2E7CB8, 0x3593CC, 0x1E6AA8, 0x3A9AD9, 0x2B82BC];
  for(let x=-26;x<=26;x++){
    for(let z=-10;z<=26;z++){
      let c = blues[Math.floor(rnd(x,z)*blues.length)];
      if(rnd(x*2.3, z*2.1) > 0.93) c = 0xEAF6FF; // foam
      staticSet.add(x, 0, z, c);
      if(rnd(x*3.7+10, z*4.3) > 0.986) staticSet.add(x, 1, z, 0x57B8E6); // wave crest
    }
  }
}

/* ---------- Land / Quay ---------- */
{
  for(let x=-26;x<=26;x++){
    for(let z=-22;z<=-11;z++){
      staticSet.add(x, 0, z, 0xC9B280);
      if(z <= -15) staticSet.add(x, 1, z, [0x6AB04C, 0x5CA341, 0x7AB85C, 0x63A84B][Math.floor(rnd(x,z)*4)]);
      else staticSet.add(x, 1, z, [0xB8B8B0, 0xA9A9A0, 0xC2C2B8, 0xB0ADA2][Math.floor(rnd(x*1.3,z)*4)]);
    }
  }
}

/* ---------- Buildings ---------- */
function addHouse(cx, cz, w, d, h, wall, roof){
  const x0 = cx - Math.floor(w/2), x1 = x0 + w - 1;
  const z0 = cz - Math.floor(d/2), z1 = z0 + d - 1;
  addBox(staticSet, x0,x1, 2, 2+h-1, z0,z1, wall);
  // roof, shrinking each layer
  let rx0=x0, rx1=x1, rz0=z0, rz1=z1, y=2+h;
  while(rx0<=rx1 && rz0<=rz1){
    addBox(staticSet, rx0,rx1, y,y, rz0,rz1, roof);
    rx0++; rx1--; rz0++; rz1--; y++;
  }
  // door + windows on front face
  staticSet.add(cx, 2, z1, 0x5A3A22);
  staticSet.add(cx, 3, z1, 0x5A3A22);
  staticSet.add(cx-1, 3, z1, 0xFFD95E);
  staticSet.add(cx+1, 3, z1, 0xFFD95E);
  if(h >= 3) staticSet.add(cx, 4, z1, 0xFFD95E);
  // chimney
  staticSet.add(x0+1, 2+h, z0+1, 0x8B4A3A);
  staticSet.add(x0+1, 3+h, z0+1, 0x8B4A3A);
}
addHouse(-19, -18, 5, 4, 3, 0xF2E8D5, 0x8B3A2F);
addHouse(-11, -18, 4, 4, 2, 0xC96A4A, 0x3A5A8B);
addHouse(-3,  -19, 5, 4, 3, 0xE8B84B, 0xD97A2B);
addHouse( 4,  -18, 4, 4, 2, 0x5AA9A0, 0x8B3A2F);
addHouse( 9,  -19, 5, 4, 4, 0xF2E8D5, 0x8B3A2F);
addHouse(20,  -18, 4, 4, 2, 0xE8D8C0, 0x3A5A8B);

/* ---------- Lighthouse ---------- */
{
  for(let y=2; y<=10; y++){
    addBox(staticSet, 14,16, y,y, -19,-17, y % 2 === 0 ? 0xF5F2E8 : 0xC0392B);
  }
  addBox(staticSet, 14,16, 11,11, -19,-17, 0xFFD95E); // lamp room
  addBox(staticSet, 14,16, 12,12, -19,-17, 0x8B3A2F); // roof
  staticSet.add(15, 13, -18, 0x8B3A2F);
}

/* ---------- Trees / Lamps / Market / Props ---------- */
function addTree(x,z){
  addBox(staticSet, x,x, 2,4, z,z, 0x6B4226);
  const greens = [0x3E8E4F, 0x4CAF5F, 0x357A42, 0x5DBB6A];
  addBox(staticSet, x-1,x+1, 5,5, z-1,z+1, greens);
  addBox(staticSet, x-1,x+1, 6,6, z-1,z+1, greens);
  staticSet.add(x, 6, z-1, 0x3E8E4F); staticSet.add(x, 6, z+1, 0x3E8E4F);
  staticSet.add(x, 7, z, 0x4CAF5F);
}
addTree(-22,-16); addTree(-6,-16); addTree(12,-16); addTree(22,-16); addTree(-15,-13);

function addLamp(x,z){
  addBox(staticSet, x,x, 2,5, z,z, 0x222222);
  staticSet.add(x, 6, z, 0xFFD95E);
}
addLamp(-17,-12); addLamp(-7,-12); addLamp(6,-12); addLamp(16,-12);

// Market stall
{
  addBox(staticSet, 1,3, 2,2, -12,-12, 0x8A5E33); // table
  [[1,-13],[3,-13],[1,-11],[3,-11]].forEach(([x,z]) => addBox(staticSet, x,x, 2,4, z,z, 0x5A3A22));
  for(let x=1;x<=3;x++) for(let z=-13;z<=-11;z++) staticSet.add(x,5,z, (x+z)%2===0 ? 0xC0392B : 0xF5EFE0);
  staticSet.add(1,3,-12, 0xE74C3C); staticSet.add(2,3,-12, 0xFFD95E); staticSet.add(3,3,-12, 0x2E86C1);
}

// Pier (west of the ship's stern)
addBox(staticSet, -14,-10, 1,1, -11,-2, [0x8A5E33, 0x7A522D, 0x9A6B3D]);
[[-14,-11],[-12,-11],[-10,-11],[-14,-7],[-12,-7],[-10,-7],[-14,-3],[-12,-3],[-10,-3]]
  .forEach(([x,z]) => staticSet.add(x, 0, z, 0x4A2E15));
for(let x=-14;x<=-10;x++) staticSet.add(x, 2, -2, 0x6B4226); // rail

// Crates & barrels on quay + pier
addBox(staticSet, -18,-17, 2,2, -12,-12, 0xB98A4F);
staticSet.add(-8, 2, -13, 0x8B5A2B);
staticSet.add(12, 2, -12, 0xB98A4F);
staticSet.add(-13, 2, -4, 0xB98A4F);
staticSet.add(-11, 2, -6, 0x8B5A2B);

// Seagulls
staticSet.add(8,13,4, 0x222222); staticSet.add(9,14,4, 0x222222);
staticSet.add(-4,15,7, 0x222222); staticSet.add(-3,16,7, 0x222222);

/* ---------- Clouds ---------- */
function addCloud(cx, cy, cz){
  for(let x=cx-3;x<=cx+3;x++){
    for(let z=cz-1;z<=cz+1;z++){
      if(rnd(x*2, z*2) > 0.35) cloudSet.add(x, cy, z, 0xFFFFFF);
      if(Math.abs(x-cx) <= 1 && Math.abs(z-cz) <= 1 && rnd(x, z*3) > 0.5) cloudSet.add(x, cy+1, z, 0xFFFFFF);
    }
  }
}
addCloud(-15, 19, -6); addCloud(0, 20, 8); addCloud(14, 19, 0);
addCloud(-8, 21, 12); addCloud(20, 20, -2); addCloud(-22, 20, 5);

/* ---------- The Ship ---------- */
{
  const hw = { '-9':1, '-8':2, '-7':2, '-6':2, '-5':3, '-4':3, '-3':3, '-2':3, '-1':3, '0':3, '1':3, '2':3, '3':3, '4':3, '5':3, '6':2, '7':2, '8':1, '9':1 };

  // Hull
  for(let x=-9; x<=9; x++){
    const half = hw[x];
    const yBot = (x >= 8 || x <= -8) ? 2 : 1;
    for(let z=-half; z<=half; z++){
      for(let y=yBot; y<=3; y++){
        let c = 0x5D3A1A;
        if(y === 3) c = 0xA67C44;
        else if(y === 2) c = 0xB03A2E;
        else if((x + z) % 3 === 0) c = 0x4A2E15;
        shipSet.add(x, y, z, c);
      }
    }
  }
  // Bow / figurehead
  shipSet.add(10, 2, 0, 0x7A4E26);
  shipSet.add(10, 3, 0, 0xF5EFE0);
  shipSet.add(11, 3, 0, 0xF5EFE0);
  shipSet.add(11, 2, 0, 0xB03A2E);

  // Deck
  for(let x=-8; x<=8; x++){
    for(let z=-hw[x]; z<=hw[x]; z++){
      shipSet.add(x, 4, z, (x+z)%2===0 ? 0xC49A5E : 0xB8894A);
    }
  }
  // Stern castle
  addBox(shipSet, -9,-7, 5,6, -2,2, 0x7A4E26);
  shipSet.add(-7, 5, -1, 0xFFD95E);
  shipSet.add(-7, 5,  1, 0xFFD95E);
  shipSet.add(-7, 5,  0, 0x3A2310);

  // Masts & yards
  addBox(shipSet, -3,-3, 5,15, 0,0, 0x5D3A1A); // main
  addBox(shipSet,  4, 4, 5,14, 0,0, 0x5D3A1A); // fore
  addBox(shipSet, -7,-7, 5,11, 0,0, 0x5D3A1A); // mizzen
  addBox(shipSet, -6, 0, 14,14, 0,0, 0x4A2E15);
  addBox(shipSet, -6, 0,  8, 8, 0,0, 0x4A2E15);
  addBox(shipSet,  2, 6, 13,13, 0,0, 0x4A2E15);
  addBox(shipSet,  2, 6,  7, 7, 0,0, 0x4A2E15);
  addBox(shipSet, -8,-6, 10,10, 0,0, 0x4A2E15);

  // Sails (billowing slightly in +z)
  function sail(x0,x1,y0,y1){
    for(let x=x0;x<=x1;x++){
      const t = (x-x0)/Math.max(1, x1-x0);
      const z = Math.sin(t*Math.PI) > 0.6 ? 1 : 0;
      for(let y=y0;y<=y1;y++){
        let c = 0xF5EFE0;
        if(y % 3 === 0) c = 0xE8DDC8;
        if(x===x0 || x===x1) c = 0xD9C9A8;
        shipSet.add(x, y, z, c);
      }
    }
  }
  sail(-5, -1, 9, 13); // main
  sail( 2,  6, 8, 12); // fore
  sail(-8, -6, 7,  9); // mizzen

  // Jib — triangular sail between fore mast and bow
  for(let y=6; y<=12; y++){
    const xEnd = Math.round(9 - (y-6)*0.6);
    for(let x=5; x<=xEnd; x++) shipSet.add(x, y, 0, 0xF5EFE0);
  }

  // Flag
  for(let z=1; z<=3; z++) for(let y=15; y<=16; y++) shipSet.add(-3, y, z, 0xC0392B);
  shipSet.add(-3, 15, 2, 0xFFD95E);

  // Railing, cannons, sailors, deck cargo
  for(let x=-7; x<=7; x+=2){ shipSet.add(x,5, 3, 0xA67C44); shipSet.add(x,5,-3, 0xA67C44); }
  [-5,-3,-1,1,3,5].forEach(x => { shipSet.add(x,5, 3, 0x222222); shipSet.add(x,5,-3, 0x222222); });
  function sailor(x,z,shirt){ shipSet.add(x,5,z,shirt); shipSet.add(x,6,z,0xE8B88A); shipSet.add(x,7,z,0xF5EFE0); }
  sailor(0, 1, 0x2E5FA3); sailor(-2, -1, 0xC0392B);
  shipSet.add(1, 5, 2, 0xB98A4F); shipSet.add(2, 5, -2, 0x8B5A2B); shipSet.add(-1, 5, -1, 0xB98A4F);

  // Gangplank down to the pier
  shipSet.add(-9, 4, 0, 0xC49A5E);
  shipSet.add(-10, 3, 0, 0xC49A5E);
  shipSet.add(-11, 2, 0, 0xC49A5E);
}

/* ---------- Build meshes ---------- */
const staticMesh = staticSet.build();
scene.add(staticMesh);
const cloudMesh = cloudSet.build();
scene.add(cloudMesh);

const shipGroup = new THREE.Group();
const shipMesh = shipSet.build();
shipGroup.add(shipMesh);

// Rigging lines
{
  const pts = [];
  const rig = (a,b)=> pts.push(a[0],a[1],a[2], b[0],b[1],b[2]);
  rig([-3,16,0],[11,3,0]); rig([-3,16,0],[-9,6,0]);
  rig([ 4,15,0],[11,3,0]); rig([ 4,15,0],[-9,6,0]);
  rig([-3,16,0],[ 4,15,0]); rig([-3,8,0],[ 4,7,0]);
  rig([-7,12,0],[-3,14,0]); rig([-7,12,0],[ 4,13,0]);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  shipGroup.add(new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color:0x222222 })));
}
scene.add(shipGroup);

/* ---------- Buoys & lighthouse beam ---------- */
const buoys = [];
function makeBuoy(x, z, color){
  const g = new THREE.Group();
  const base = new THREE.Mesh(new THREE.BoxGeometry(1,1,1), new THREE.MeshLambertMaterial({ color }));
  const top  = new THREE.Mesh(new THREE.BoxGeometry(0.6,0.6,0.6), new THREE.MeshLambertMaterial({ color:0x222222 }));
  top.position.y = 0.8; base.castShadow = true;
  g.add(base, top); g.position.set(x, 0.7, z);
  scene.add(g); buoys.push({ g, phase: Math.random()*6 });
}
makeBuoy(12, 6, 0xC0392B);
makeBuoy(-16, 9, 0x2E86C1);

const beamPivot = new THREE.Group();
beamPivot.position.set(15, 11.5, -18);
const coneGeo = new THREE.ConeGeometry(2.2, 12, 16, 1, true);
coneGeo.rotateZ(-Math.PI/2);
const beam = new THREE.Mesh(coneGeo, new THREE.MeshBasicMaterial({
  color:0xFFE98A, transparent:true, opacity:0.16,
  side:THREE.DoubleSide, depthWrite:false, blending:THREE.AdditiveBlending
}));
beam.position.x = 6;
beamPivot.add(beam);
scene.add(beamPivot);

/* ---------- Animation ---------- */
const clock = new THREE.Clock();
renderer.setAnimationLoop(()=>{
  const t = clock.getElapsedTime();

  // Ship gently rocking
  shipGroup.position.y = Math.sin(t * 0.8) * 0.16;
  shipGroup.rotation.z = Math.sin(t * 0.6) * 0.02;
  shipGroup.rotation.x = Math.sin(t * 0.5 + 1) * 0.015;

  cloudMesh.position.x = Math.sin(t * 0.07) * 1.5;
  beamPivot.rotation.y = t * 0.4;

  buoys.forEach(b=>{
    b.g.position.y = 0.7 + Math.sin(t * 1.2 + b.phase) * 0.15;
    b.g.rotation.y += 0.008;
  });

  controls.update();
  renderer.render(scene, camera);
});

/* ---------- UI / Resize ---------- */
document.getElementById('resetView').addEventListener('click', ()=>{
  camera.position.set(24, 17, 30);
  controls.target.set(0, 4, -2);
});
addEventListener('resize', ()=>{
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```