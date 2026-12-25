Here is a complete single-file version — just save it as `harbor.html` and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { overflow: hidden; font-family: system-ui, sans-serif; background: #8ecce8; }
  #app { position: fixed; inset: 0; }
  #app canvas { display: block; width: 100%; height: 100%; }
  .hud {
    position: fixed; top: 18px; left: 18px; z-index: 2;
    color: white; pointer-events: none;
    text-shadow: 0 2px 8px rgba(0,0,0,.55);
  }
  .hud h1 { font-size: clamp(22px, 4vw, 42px); letter-spacing: .02em; }
  .hud p { margin-top: 6px; font-size: 14px; opacity: .95; }
  .toolbar {
    position: fixed; left: 18px; bottom: 18px; z-index: 3;
    display: flex; gap: 8px; align-items: center; flex-wrap: wrap;
  }
  .toolbar button {
    padding: 9px 14px; border: 0; border-radius: 999px;
    background: rgba(255,255,255,.92); color: #17324f;
    font-weight: 600; cursor: pointer; box-shadow: 0 3px 10px rgba(0,0,0,.2);
  }
  .toolbar button:hover { background: white; }
  .stats {
    padding: 9px 12px; border-radius: 999px; background: rgba(0,0,0,.35);
    color: white; font-weight: 600; font-size: 13px;
  }
  .hint {
    position: fixed; right: 18px; bottom: 18px; z-index: 2;
    color: white; font-size: 13px; text-align: right;
    pointer-events: none; text-shadow: 0 2px 8px rgba(0,0,0,.55);
  }
</style>
</head>
<body>
<div id="app"></div>

<div class="hud">
  <h1>Sailing Ship Calling at a Harbor</h1>
  <p>A 3D voxel scene built with Three.js</p>
</div>

<div class="toolbar">
  <button id="autoBtn">Auto-Rotate: On</button>
  <button id="motionBtn">Motion: On</button>
  <button id="resetBtn">Reset View</button>
  <span class="stats" id="voxelCount">… voxels</span>
</div>

<div class="hint">Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag to pan<br>Double-click to reset</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Setup ----------
const container = document.getElementById('app');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecce8);
scene.fog = new THREE.Fog(0x8ecce8, 60, 130);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(28, 18, 30);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.05;
controls.minDistance = 10;
controls.maxDistance = 80;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.update();

// Lights
scene.add(new THREE.HemisphereLight(0xbfe8ff, 0x4a7a3a, 1.1));
const sun = new THREE.DirectionalLight(0xffffff, 1.4);
sun.position.set(20, 30, 20);
scene.add(sun);

// ---------- Voxel helpers ----------
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
const materials = new Map();
let voxelCount = 0;

function getMaterial(color) {
  if (!materials.has(color)) {
    materials.set(color, new THREE.MeshLambertMaterial({ color }));
  }
  return materials.get(color);
}

function addVoxel(parent, x, y, z, color) {
  voxelCount++;
  const mesh = new THREE.Mesh(boxGeo, getMaterial(color));
  mesh.position.set(x + 0.5, y + 0.5, z + 0.5);
  parent.add(mesh);
  return mesh;
}

function fillBox(parent, x0, x1, y0, y1, z0, z1, color) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      for (let z = z0; z <= z1; z++)
        addVoxel(parent, x, y, z, color);
}

// ---------- Water ----------
const waterPalette = ['#2a7ab8', '#3a8ac6', '#4a9fd8', '#1e6fae'];
const waterVoxels = [];

fillBox(scene, -30, 30, -1, -1, -25, 13, '#0f4a7a');

for (let x = -30; x <= 30; x++) {
  for (let z = -25; z <= 13; z++) {
    const color = waterPalette[((x + z) % 4 + 4) % 4];
    const mesh = addVoxel(scene, x, 0, z, color);
    waterVoxels.push({ mesh, x, z });
  }
}

// ---------- Land ----------
fillBox(scene, -30, 30, 0, 0, 14, 30, '#4a7a3a');

for (let x = -30; x <= 30; x++) {
  for (let z = 14; z <= 30; z++) {
    let color;
    if (z >= 18 && z <= 20) color = '#d9c9a3';       // path
    else if (z === 14) color = '#d9c9a3';            // beach edge
    else color = ((x + z) % 2 === 0) ? '#6aa843' : '#5a9a3a';
    addVoxel(scene, x, 1, z, color);
  }
}

// ---------- Harbor pier ----------
for (let x = -9; x <= -5; x++) {
  for (let z = -2; z <= 14; z++) {
    addVoxel(scene, x, 1, z, ((x + z) % 2 === 0) ? '#8a5a33' : '#7a4a2a');
  }
}
for (const z of [-2, 0, 2, 4, 6, 8, 10, 12, 14]) {
  addVoxel(scene, -9, 2, z, '#6b4425');
  addVoxel(scene, -5, 2, z, '#6b4425');
}
fillBox(scene, -8, -7, 2, 2, 0, 1, '#c9a66a');       // crate
fillBox(scene, -8, -7, 2, 3, 4, 5, '#c9a66a');       // crate stack
addVoxel(scene, -6, 2, 7, '#7a4a2a');
addVoxel(scene, -6, 2, 8, '#7a4a2a');
addVoxel(scene, -6, 2, 9, '#7a4a2a');

// Buoy + rope from ship to pier
addVoxel(scene, -3, 1, -3, '#c94a3a');
addVoxel(scene, -3, 1, -4, '#ffd23a');
for (let z = -5; z <= -3; z++) addVoxel(scene, -4, 2, z, '#333333');

// ---------- Houses ----------
function makeHouse(x0, x1, z0, z1, topY, wall, roof) {
  fillBox(scene, x0, x1, 2, topY, z0, z1, wall);
  fillBox(scene, x0, x1, topY + 1, topY + 1, z0, z1, roof);
  fillBox(scene, x0 + 1, x1 - 1, topY + 2, topY + 2, z0 + 1, z1 - 1, roof);
  addVoxel(scene, x0 + 1, 3, z1 + 1, '#ffd23a');
  addVoxel(scene, x1 - 1, 3, z1 + 1, '#ffd23a');
  addVoxel(scene, x1 + 1, 3, z0 + 1, '#ffd23a');
  addVoxel(scene, x0 + 1, 2, z1 + 1, '#6b4425');
}

makeHouse(-25, -21, 22, 27, 3, '#f2e8d8', '#c94a3a');
makeHouse(-14, -10, 22, 27, 4, '#e8dcc0', '#8a5a33');
makeHouse(-4, 0, 22, 27, 3, '#f2e8d8', '#c94a3a');
makeHouse(6, 10, 22, 27, 4, '#e8dcc0', '#8a5a33');
makeHouse(16, 20, 22, 27, 3, '#f2e8d8', '#c94a3a');

// ---------- Lighthouse ----------
for (let y = 2; y <= 6; y++) {
  fillBox(scene, -28, -27, y, y, 19, 20, (y % 2 === 0) ? '#ffffff' : '#c94a3a');
}
fillBox(scene, -28, -27, 7, 7, 19, 20, '#ffd23a');
addVoxel(scene, -27, 8, 19, '#c94a3a');
addVoxel(scene, -27, 8, 20, '#c94a3a');

// ---------- Trees ----------
function makeTree(x, z) {
  addVoxel(scene, x, 2, z, '#6b4425');
  addVoxel(scene, x, 3, z, '#6b4425');
  fillBox(scene, x - 1, x + 1, 4, 5, z - 1, z + 1, '#4a9a3a');
  addVoxel(scene, x, 6, z, '#6ab84a');
}
makeTree(-18, 20);
makeTree(-6, 17);
makeTree(3, 24);
makeTree(12, 25);
makeTree(24, 18);
makeTree(-19, 25);

// ---------- Clouds ----------
const clouds = [];
function makeCloud(cx, cy, cz) {
  const g = new THREE.Group();
  scene.add(g);
  fillBox(g, cx, cx + 4, cy, cy, cz, cz + 2, '#ffffff');
  addVoxel(g, cx + 1, cy + 1, cz + 1, '#ffffff');
  addVoxel(g, cx + 3, cy + 1, cz + 1, '#ffffff');
  clouds.push({ group: g, phase: Math.random() * Math.PI * 2 });
}
makeCloud(-18, 12, -10);
makeCloud(0, 13, -18);
makeCloud(18, 12, -12);
makeCloud(-10, 13, 8);
makeCloud(12, 14, 12);

// ---------- Main sailing ship ----------
const shipGroup = new THREE.Group();
shipGroup.position.set(2, 0, -8);
scene.add(shipGroup);

// Hull + deck
for (let x = -12; x <= 12; x++) {
  let w;
  if (x <= -10) w = 1;
  else if (x <= -8) w = 2;
  else if (x <= 8) w = 3;
  else if (x <= 10) w = 2;
  else w = 1;

  for (let z = -w; z <= w; z++) addVoxel(shipGroup, x, 1, z, '#6b4326');
  for (let z = -w; z <= w; z++) {
    const isEdge = z === -w || z === w;
    addVoxel(shipGroup, x, 2, z, isEdge ? '#7a4a2a' : '#c49a5a');
  }
}
addVoxel(shipGroup, -13, 1, 0, '#d9a832'); // bow
addVoxel(shipGroup, -13, 2, 0, '#d9a832');
addVoxel(shipGroup, 13, 1, 0, '#7a4a2a');  // stern pole
addVoxel(shipGroup, 13, 2, 0, '#7a4a2a');
addVoxel(shipGroup, 13, 3, 0, '#7a4a2a');

// Deck rails
for (let x = -9; x <= 9; x++) {
  addVoxel(shipGroup, x, 3, -3, '#8a5a33');
  addVoxel(shipGroup, x, 3, 3, '#8a5a33');
}

// Cabin
fillBox(shipGroup, -2, 1, 3, 4, -1, 1, '#f0e6d0');
fillBox(shipGroup, -2, 1, 5, 5, -1, 1, '#c94a3a');
addVoxel(shipGroup, -1, 3, 2, '#ffd23a');
addVoxel(shipGroup, 1, 3, 2, '#ffd23a');

// Masts
fillBox(shipGroup, 2, 2, 3, 10, 0, 0, '#7a4a2a');
fillBox(shipGroup, -6, -6, 3, 9, 0, 0, '#7a4a2a');

// Sails (skip the mast voxel itself)
for (let x = -1; x <= 5; x++) {
  if (x !== 2) for (let y = 5; y <= 9; y++) addVoxel(shipGroup, x, y, 0, '#f8f8f0');
}
for (let x = -9; x <= -3; x++) {
  if (x !== -6) for (let y = 4; y <= 8; y++) addVoxel(shipGroup, x, y, 0, '#f8f8f0');
}

// Flags
addVoxel(shipGroup, 3, 11, 0, '#c94a3a');
addVoxel(shipGroup, 4, 11, 0, '#c94a3a');
addVoxel(shipGroup, 5, 11, 0, '#c94a3a');
addVoxel(shipGroup, -5, 10, 0, '#c94a3a');
addVoxel(shipGroup, -4, 10, 0, '#c94a3a');

// Ropes
for (const [x, y, z] of [[1,9,1],[0,8,1],[-1,7,1],[-2,6,1],[-7,8,1],[-8,7,1],[-9,6,1],[-10,5,1]]) {
  addVoxel(shipGroup, x, y, z, '#333333');
}

// Deck cargo
addVoxel(shipGroup, 6, 3, 2, '#7a4a2a');
addVoxel(shipGroup, 6, 3, -2, '#7a4a2a');
addVoxel(shipGroup, 7, 3, 2, '#7a4a2a');
fillBox(shipGroup, -4, -3, 3, 3, 2, 2, '#c9a66a');

// ---------- Small boat ----------
fillBox(scene, 11, 15, 1, 1, -1, 1, '#6b4326');
fillBox(scene, 11, 15, 2, 2, 0, 0, '#c49a5a');
addVoxel(scene, 10, 1, 0, '#d9a832');
fillBox(scene, 13, 13, 3, 5, 0, 0, '#7a4a2a');
for (let x = 12; x <= 14; x++) {
  if (x !== 13) for (let y = 3; y <= 4; y++) addVoxel(scene, x, y, 0, '#f8f8f0');
}

// ---------- UI ----------
document.getElementById('voxelCount').textContent = `${voxelCount} voxels`;

let autoRotateOn = true;
let motionOn = true;
const autoBtn = document.getElementById('autoBtn');
const motionBtn = document.getElementById('motionBtn');
const resetBtn = document.getElementById('resetBtn');

function resetView() {
  camera.position.set(28, 18, 30);
  controls.target.set(0, 2, 0);
  controls.update();
}

autoBtn.addEventListener('click', () => {
  autoRotateOn = !autoRotateOn;
  controls.autoRotate = autoRotateOn;
  autoBtn.textContent = `Auto-Rotate: ${autoRotateOn ? 'On' : 'Off'}`;
});
motionBtn.addEventListener('click', () => {
  motionOn = !motionOn;
  motionBtn.textContent = `Motion: ${motionOn ? 'On' : 'Off'}`;
});
resetBtn.addEventListener('click', resetView);
renderer.domElement.addEventListener('dblclick', resetView);
controls.addEventListener('start', () => {
  if (autoRotateOn) {
    autoRotateOn = false;
    controls.autoRotate = false;
    autoBtn.textContent = 'Auto-Rotate: Off';
  }
});

// ---------- Animation ----------
const clock = new THREE.Clock();

function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  if (motionOn) {
    shipGroup.position.y = Math.sin(t * 1.0) * 0.12;
    shipGroup.rotation.z = Math.sin(t * 0.8) * 0.02;
    shipGroup.rotation.x = Math.cos(t * 0.9) * 0.015;

    for (const wv of waterVoxels) {
      wv.mesh.position.y = 0.5 + Math.sin(t * 1.2 + wv.x * 0.6 + wv.z * 0.6) * 0.07;
    }
    for (const c of clouds) {
      c.group.position.x = Math.sin(t * 0.25 + c.phase) * 1.2;
    }
  }

  controls.update();
  renderer.render(scene, camera);
}
animate();

// ---------- Resize ----------
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
</script>
</body>
</html>
```