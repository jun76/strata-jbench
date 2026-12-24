```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship at the Harbor — Voxel Art</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; overflow: hidden; background: #87c8e8; font-family: Arial, Helvetica, sans-serif; }
  #app { position: fixed; inset: 0; }
  #app canvas { display: block; }
  .panel {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,0.88); padding: 14px 18px;
    border-radius: 12px; box-shadow: 0 6px 20px rgba(0,0,0,0.18);
    pointer-events: none; max-width: 340px;
  }
  .panel h1 { margin: 0 0 6px; font-size: 22px; color: #16394f; }
  .panel p { margin: 0; font-size: 14px; line-height: 1.45; color: #34566b; }
  .hint {
    position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%);
    z-index: 10; background: rgba(0,0,0,0.55); color: #fff;
    padding: 8px 14px; border-radius: 999px; font-size: 13px;
    pointer-events: none; white-space: nowrap;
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

<div class="panel">
  <h1>A Sailing Ship at the Harbor</h1>
  <p>Voxel-art harbour scene: a three-masted sailing ship bobbing beside a stone dock, pier, lighthouse, houses, trees and a small rowboat.</p>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Scene ----------
const container = document.getElementById('app');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c8e8);
scene.fog = new THREE.Fog(0x87c8e8, 60, 130);

const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(28, 18, 28);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, -3);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 10;
controls.maxDistance = 80;
controls.maxPolarAngle = Math.PI * 0.49;

scene.add(new THREE.HemisphereLight(0xffffff, 0x445577, 0.95));
const sun = new THREE.DirectionalLight(0xffffff, 1.1);
sun.position.set(20, 30, 15);
scene.add(sun);

// ---------- Voxel storage (Map = overwrite duplicates cleanly) ----------
function setV(map, x, y, z, c) { map.set(x + ',' + y + ',' + z, { x, y, z, c }); }

const world = new Map();
const shipMap = new Map();
const clouds = new Map();

// ---------- Water ----------
const blues = ['#2e7fb8', '#2f84c2', '#3589c9', '#267aab', '#3a8cd0'];
for (let x = -32; x <= 32; x++) {
  for (let z = -32; z <= 32; z++) {
    setV(world, x, 0, z, blues[Math.abs((x * 7 + z * 13) % blues.length)]);
    const isDock = z >= -26 && z <= -14 && x >= -26 && x <= 26;
    if (!isDock && Math.random() < 0.07) {
      setV(world, x, 1, z, Math.random() < 0.5 ? '#7ec8e8' : '#ffffff');
    }
  }
}

// ---------- Stone dock ----------
const stone = ['#8c8c8c', '#9a9a9a', '#878787', '#a0a0a0'];
for (let x = -26; x <= 26; x++) {
  for (let z = -26; z <= -14; z++) {
    setV(world, x, 1, z, stone[Math.abs((x * 3 + z * 5) % stone.length)]);
  }
}
for (let x = -26; x <= 26; x++) {
  setV(world, x, 2, -26, '#7a7a7a');
  setV(world, x, 2, -25, '#7a7a7a');
  setV(world, x, 1, -14, '#6b6b6b');
}
for (let x = -24; x <= 24; x += 4) setV(world, x, 2, -14, '#5a3a20');

// ---------- Wooden pier (toward the ship) ----------
for (let z = -14; z <= -3; z++) {
  setV(world, 12, 1, z, '#8a5a2e');
  setV(world, 13, 1, z, '#8a5a2e');
}
for (const z of [-12, -8, -4]) {
  setV(world, 12, 0, z, '#5a3a20');
  setV(world, 13, 0, z, '#5a3a20');
}

// ---------- Hills behind the dock ----------
for (let x = -32; x <= 32; x++) {
  for (let z = -32; z <= -27; z++) {
    setV(world, x, 1, z, x % 2 ? '#3a8a4a' : '#4a9a55');
    if (x % 5 === 0 || x % 7 === 3) setV(world, x, 2, z, '#3a8a4a');
    if (x % 11 === 0) setV(world, x, 3, z, '#4a9a55');
  }
}

// ---------- Lighthouse ----------
for (let x = -25; x <= -21; x++) for (let z = -26; z <= -22; z++) setV(world, x, 2, z, '#8a8a8a');
for (let y = 2; y <= 10; y++) {
  const c = (y === 2 || y === 3 || y === 6 || y === 7 || y === 10) ? '#f2f2f2' : '#c0392b';
  for (let dx = -1; dx <= 0; dx++) for (let dz = -1; dz <= 0; dz++) setV(world, -23 + dx, y, -25 + dz, c);
}
for (let dx = -1; dx <= 0; dx++) for (let dz = -1; dz <= 0; dz++) setV(world, -23 + dx, 11, -25 + dz, '#ffd94a');
for (let dx = -1; dx <= 0; dx++) for (let dz = -1; dz <= 0; dz++) setV(world, -23 + dx, 12, -25 + dz, '#7a2e20');
setV(world, -23, 13, -24, '#7a2e20');

// ---------- Houses ----------
function addHouse(cx, cz, w, h, wall, roof) {
  for (let x = cx; x <= cx + w; x++)
    for (let z = cz; z <= cz + 2; z++)
      for (let y = 2; y <= 2 + h - 1; y++) setV(world, x, y, z, wall);

  for (let x = cx + 1; x <= cx + w - 1; x += 2) setV(world, x, 3, cz + 2, '#ffd94a');
  setV(world, cx + Math.floor(w / 2), 2, cz + 2, '#6b4420');

  let rx1 = cx, rx2 = cx + w, rz1 = cz, rz2 = cz + 2, ry = 2 + h;
  while (rx1 <= rx2 && rz1 <= rz2) {
    for (let x = rx1; x <= rx2; x++) for (let z = rz1; z <= rz2; z++) setV(world, x, ry, z, roof);
    rx1++; rx2--; rz1++; rz2--; ry++;
  }
  setV(world, cx, 2 + h, cz, '#8a5a2e');
  setV(world, cx, 3 + h, cz, '#8a5a2e');
}
addHouse(-19, -26, 4, 3, '#e8dcc3', '#b03a2e');
addHouse(-14, -26, 4, 4, '#d9e6f2', '#c0392b');
addHouse(6, -26, 5, 3, '#e8dcc3', '#a83232');
addHouse(16, -26, 4, 3, '#f2e8d0', '#8a4a2e');
addHouse(22, -26, 3, 2, '#d9e6f2', '#c0392b');

// ---------- Trees ----------
function addTree(x, z) {
  setV(world, x, 2, z, '#6b4420');
  setV(world, x, 3, z, '#6b4420');
  setV(world, x, 4, z, '#6b4420');
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) setV(world, x + dx, 5, z + dz, '#2d8a3f');
  for (let dx = -1; dx <= 1; dx++) setV(world, x + dx, 6, z, '#35a04d');
  for (let dz = -1; dz <= 1; dz++) setV(world, x, 6, z + dz, '#35a04d');
  setV(world, x, 7, z, '#2d8a3f');
}
addTree(-21, -22); addTree(-10, -22); addTree(2, -22);
addTree(12, -22); addTree(20, -22); addTree(25, -22);

// ---------- Dock lamps, crates, barrels ----------
for (const x of [-20, -10, 0, 10, 20]) {
  setV(world, x, 2, -15, '#3a3a3a');
  setV(world, x, 3, -15, '#ffd94a');
}
setV(world, -6, 2, -15, '#c47f32'); setV(world, -6, 3, -15, '#c47f32');
setV(world, -5, 2, -16, '#c47f32');
setV(world, 5, 2, -15, '#c47f32'); setV(world, 5, 3, -15, '#c47f32');
setV(world, 8, 2, -15, '#8a5a2e'); setV(world, 8, 3, -15, '#6b4420');
setV(world, 9, 2, -15, '#8a5a2e');

// ---------- Small rowboat ----------
for (let x = 17; x <= 21; x++) for (let z = -9; z <= -7; z++) setV(world, x, 1, z, '#8a4a32');
for (let x = 17; x <= 21; x++) { setV(world, x, 2, -9, '#6b3523'); setV(world, x, 2, -7, '#6b3523'); }
for (let y = 3; y <= 4; y++) for (let z = -9; z <= -7; z++) setV(world, 19, y, z, '#f7f2e8');
for (let y = 2; y <= 4; y++) setV(world, 19, y, -8, '#5a3a26');

// ---------- Foam behind the ship ----------
for (let x = -13; x <= -11; x++) for (let z = 0; z <= 4; z++) if (Math.random() < 0.5) setV(world, x, 1, z, '#ffffff');

// ---------- Clouds ----------
function addCloud(cx, cz, cy, w) {
  for (let x = cx; x <= cx + w; x++) for (let z = cz; z <= cz + 2; z++) setV(clouds, x, cy, z, '#ffffff');
  for (let x = cx + 1; x <= cx + w - 1; x++) for (let z = cz; z <= cz + 2; z++) setV(clouds, x, cy + 1, z, '#ffffff');
}
addCloud(-20, -8, 21, 5); addCloud(-5, 6, 22, 6);
addCloud(12, -12, 21, 5); addCloud(22, 8, 22, 4);

// ================= SHIP (local coords; mesh at x=0, z=2) =================
// Sails first, then masts overwrite the centre column.
function addSail(x, y1, y2, z1, z2) {
  for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) {
    let c = (y + z) % 3 === 0 ? '#e6ddc9' : '#f7f2e8';
    if (y === y1) c = '#b03a2e';
    setV(shipMap, x, y, z, c);
  }
}
addSail(0, 7, 12, -4, 4);   // main sail
addSail(7, 5, 9, -3, 3);    // fore sail
addSail(-7, 4, 7, -2, 2);   // mizzen sail
for (let x = 1; x <= 6; x++) { // triangular jib
  const ymax = Math.round(5 + (x / 7) * 5);
  for (let y = 5; y <= ymax; y++) setV(shipMap, x, y, 0, '#f7f2e8');
}

// Hull
for (let x = -10; x <= 10; x++) {
  const hw = Math.abs(x) <= 7 ? 3 : Math.abs(x) === 8 ? 2 : Math.abs(x) === 9 ? 1 : 0;
  for (let z = -hw; z <= hw; z++) setV(shipMap, x, 1, z, Math.abs((x + z) % 2) ? '#7a3d28' : '#8a4a32');
  const hw2 = Math.abs(x) <= 7 ? 2 : Math.abs(x) === 8 ? 1 : -1;
  if (hw2 >= 0) for (let z = -hw2; z <= hw2; z++) setV(shipMap, x, 2, z, '#6b3523');
}
// Deck
for (let x = -9; x <= 9; x++) for (let z = -2; z <= 2; z++) setV(shipMap, x, 3, z, '#d2a96e');
// Bulwark
for (let x = -9; x <= 9; x++) { setV(shipMap, x, 4, -3, '#5a3a26'); setV(shipMap, x, 4, 3, '#5a3a26'); }
for (let z = -2; z <= 2; z++) { setV(shipMap, -9, 4, z, '#5a3a26'); setV(shipMap, 9, 4, z, '#5a3a26'); }
// Stern castle
for (let x = -9; x <= -7; x++) for (let z = -1; z <= 1; z++) { setV(shipMap, x, 4, z, '#c9a06a'); setV(shipMap, x, 5, z, '#c9a06a'); }
setV(shipMap, -9, 4, 0, '#ffd94a');
setV(shipMap, 10, 4, 0, '#5a3a26');

// Masts
function addMast(x, top) {
  for (let y = 4; y <= top; y++) setV(shipMap, x, y, 0, '#5a3a26');
  const width = top >= 14 ? 4 : top >= 12 ? 3 : 2;
  for (let z = -width; z <= width; z++) setV(shipMap, x, top - 2, z, '#5a3a26');
  for (let z = 1; z <= 2; z++) setV(shipMap, x, top, z, '#c0392b');
}
addMast(0, 15); addMast(7, 12); addMast(-7, 10);

// Ropes
function line(x1, y1, z1, x2, y2, z2) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    setV(shipMap, Math.round(x1 + (x2 - x1) * t), Math.round(y1 + (y2 - y1) * t), Math.round(z1 + (z2 - z1) * t), '#3a2a1a');
  }
}
line(0, 15, 0, 10, 4, 0); line(0, 15, 0, -10, 4, 0);
line(7, 12, 0, 10, 4, 0); line(-7, 10, 0, -10, 4, 0);

// Deck cargo & details
setV(shipMap, 4, 4, 2, '#8a5a2e'); setV(shipMap, 4, 5, 2, '#6b4420');
setV(shipMap, 5, 4, 2, '#8a5a2e');
setV(shipMap, -2, 4, -2, '#8a5a2e'); setV(shipMap, -2, 5, -2, '#6b4420');
setV(shipMap, 3, 4, -1, '#c47f32'); setV(shipMap, 3, 5, -1, '#c47f32');
setV(shipMap, -4, 4, 1, '#c47f32'); setV(shipMap, -5, 4, 1, '#c47f32');
setV(shipMap, 1, 4, 0, '#222222'); setV(shipMap, 2, 4, 0, '#222222');
setV(shipMap, -9, 5, 3, '#ffd94a'); setV(shipMap, 9, 5, -3, '#ffd94a');
setV(shipMap, -10, 5, 0, '#ffd94a'); setV(shipMap, 10, 4, 0, '#222222');

// ---------- Build InstancedMesh voxels ----------
function createVoxelMesh(map) {
  const voxels = Array.from(map.values());
  const geometry = new THREE.BoxGeometry(0.96, 0.96, 0.96);
  const material = new THREE.MeshLambertMaterial({ color: 0xffffff });
  const mesh = new THREE.InstancedMesh(geometry, material, voxels.length);
  const dummy = new THREE.Object3D();
  const color = new THREE.Color();
  voxels.forEach((v, i) => {
    dummy.position.set(v.x, v.y, v.z);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(1, 1, 1);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, color.set(v.c));
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  return mesh;
}

const worldMesh = createVoxelMesh(world);
const shipMesh = createVoxelMesh(shipMap);
const cloudMesh = createVoxelMesh(clouds);
shipMesh.position.set(0, 0, 2);

scene.add(worldMesh, shipMesh, cloudMesh);

// ---------- Animate ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipMesh.position.y = Math.sin(t * 1.2) * 0.12;
  shipMesh.rotation.z = Math.sin(t * 0.9) * 0.012;
  shipMesh.rotation.x = Math.sin(t * 0.7) * 0.008;
  cloudMesh.position.x = Math.sin(t * 0.25) * 1.5;
  controls.update();
  renderer.render(scene, camera);
}
animate();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
</script>
</body>
</html>
```