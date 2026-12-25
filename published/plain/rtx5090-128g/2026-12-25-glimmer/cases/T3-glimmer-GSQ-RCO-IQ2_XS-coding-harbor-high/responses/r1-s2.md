Here is a complete, self-contained scene. Save it as `index.html` and open it in Chrome — drag to orbit, scroll to zoom.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor - Sailing Ship</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #87b8d9;
    font-family: system-ui, -apple-system, sans-serif; }
  .panel {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    padding: 14px 16px; border-radius: 12px; color: #fff;
    background: rgba(10,40,60,.65); backdrop-filter: blur(8px);
    pointer-events: none; max-width: 320px;
  }
  .panel h1 { margin: 0 0 6px; font-size: 22px; }
  .panel p { margin: 0; font-size: 14px; line-height: 1.4; opacity: .9; }
  .buttons { margin-top: 12px; display: flex; gap: 8px; }
  button {
    pointer-events: auto; cursor: pointer; border: 0; border-radius: 8px;
    padding: 8px 12px; background: #fff; color: #123; font-weight: 600;
  }
  .hint {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    z-index: 10; padding: 8px 14px; border-radius: 999px; color: #fff;
    background: rgba(10,40,60,.55); font-size: 13px; pointer-events: none;
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.min.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div class="panel">
  <h1>⚓ Voxel Harbor</h1>
  <p>A sailing ship calling at a harbor — moored alongside the pier,
  with lighthouse, houses, trees and a small boat.</p>
  <div class="buttons">
    <button id="resetBtn">Reset View</button>
    <button id="rotateBtn">Auto-Rotate</button>
  </div>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Renderer / camera
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87b8d9);
scene.fog = new THREE.Fog(0x87b8d9, 55, 110);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(22, 14, 22);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 10;
controls.maxDistance = 60;
controls.maxPolarAngle = Math.PI / 2 - 0.05;
controls.autoRotate = false;

// Lights
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3a6a4a, 1.1));
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(20, 30, 10);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -30; sun.shadow.camera.right = 30;
sun.shadow.camera.top = 30; sun.shadow.camera.bottom = -30;
scene.add(sun);

// Voxel helper
const world = new THREE.Group();
scene.add(world);

const geo = new THREE.BoxGeometry(1, 1, 1);
const mats = new Map();
function getMat(color) {
  if (!mats.has(color)) {
    mats.set(color, new THREE.MeshStandardMaterial({ color, roughness: 0.85, metalness: 0.05 }));
  }
  return mats.get(color);
}
function voxel(parent, x, y, z, color, shadow = true) {
  const m = new THREE.Mesh(geo, getMat(color));
  m.position.set(x, y, z);
  m.castShadow = shadow;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}
function pick(arr, seed) { return arr[Math.abs(seed) % arr.length]; }

// Water
const blues = ['#2e7aa8', '#3a8ac6', '#1e6fa8', '#4a9fd6'];
for (let x = -20; x <= 20; x++) {
  for (let z = -10; z <= 20; z++) {
    voxel(world, x, 0, z, pick(blues, x * 7 + z * 3), false);
    if ((x * 11 + z * 7) % 17 === 0) voxel(world, x, 1, z, '#ffffff', false);
  }
}

// Land
const greens = ['#5a8a3d', '#6a9a45', '#4a7a35', '#7aa95a'];
for (let x = -20; x <= 20; x++) {
  for (let z = -20; z <= -11; z++) {
    voxel(world, x, 0, z, z === -11 ? '#d9c49a' : pick(greens, x * 5 + z * 3), false);
  }
}

// Pier / dock
const woods = ['#8a6a3d', '#9a7a4d', '#7a5a2e'];
for (let x = -2; x <= 2; x++) {
  for (let z = -11; z <= 6; z++) {
    voxel(world, x, 1, z, pick(woods, x * 3 + z * 2));
  }
}
for (const z of [-10, -5, 0, 5]) {
  voxel(world, -2, 0, z, '#5e3a1e');
  voxel(world,  2, 0, z, '#5e3a1e');
}
// Lamp, crates, barrels on pier
voxel(world, -2, 2, -8, '#222222'); voxel(world, -2, 3, -8, '#222222'); voxel(world, -2, 4, -8, '#ffe066');
voxel(world, -1, 2, -6, '#a67c4a'); voxel(world, -1, 2, -5, '#a67c4a'); voxel(world, 1, 2, -4, '#8a4a2a');
// Crane
for (let y = 2; y <= 6; y++) voxel(world, 0, y, -7, '#c33a2b');
for (let x = -2; x <= 2; x++) voxel(world, x, 6, -7, '#c33a2b');
voxel(world, 2, 5, -7, '#222222');

// Houses
function buildHouse(x, z, w, d, h, wall, roof) {
  for (let dx = 0; dx < w; dx++) for (let dz = 0; dz < d; dz++) {
    for (let y = 1; y <= h; y++) {
      const isWindow = dz === d - 1 && y === 2 && dx % 2 === 0;
      voxel(world, x + dx, y, z + dz, isWindow ? '#ffe066' : wall);
    }
  }
  for (let dx = 0; dx < w; dx++) for (let dz = 0; dz < d; dz++) voxel(world, x + dx, h + 1, z + dz, roof);
  if (w > 2 && d > 2) for (let dx = 1; dx < w - 1; dx++) for (let dz = 1; dz < d - 1; dz++) voxel(world, x + dx, h + 2, z + dz, roof);
  voxel(world, x + w - 1, h + 2, z + 1, '#888888');
}
buildHouse(-16, -16, 4, 4, 2, '#f5f5f0', '#c33a2b');
buildHouse(-11, -16, 4, 4, 2, '#ffe6c0', '#c33a2b');
buildHouse(-6,  -16, 5, 4, 3, '#ffffff',   '#8a4a2a');
buildHouse(0,    -16, 4, 4, 2, '#f5f5f0', '#c33a2b');
buildHouse(6,    -16, 4, 4, 2, '#ffe6c0', '#c33a2b');
buildHouse(11,   -16, 5, 4, 3, '#ffffff',   '#8a4a2a');
buildHouse(16,   -16, 4, 4, 2, '#f5f5f0', '#c33a2b');

// Trees
function tree(x, z) {
  voxel(world, x, 1, z, '#6b4226'); voxel(world, x, 2, z, '#6b4226');
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
    voxel(world, x + dx, 3, z + dz, pick(greens, dx * 3 + dz));
    if (dx === 0 || dz === 0) voxel(world, x + dx, 4, z + dz, '#4a7a35');
  }
  voxel(world, x, 5, z, '#4a7a35');
}
for (const [x, z] of [[-19, -19], [-14, -19], [-3, -19], [3, -19], [9, -19], [19, -19]]) tree(x, z);

// Lighthouse
for (let y = 1; y <= 6; y++) for (let x = -18; x <= -17; x++) for (let z = -14; z <= -13; z++) {
  voxel(world, x, y, z, y === 3 ? '#c33a2b' : '#f5f5f0');
}
for (let x = -18; x <= -17; x++) for (let z = -14; z <= -13; z++) voxel(world, x, 7, z, '#c33a2b');
for (let x = -18; x <= -17; x++) for (let z = -14; z <= -13; z++) voxel(world, x, 8, z, '#ffe066');

// --- The sailing ship (local coords, length along Z) ---
const ship = new THREE.Group();
ship.position.set(8, 0, 0);
scene.add(ship);

for (let z = -8; z <= 8; z++) {
  const h1 = Math.abs(z) >= 7 ? 1 : 2;
  for (let x = -h1; x <= h1; x++) voxel(ship, x, 1, z, '#5e3a1e');
  const h2 = Math.abs(z) === 8 ? 1 : Math.abs(z) === 7 ? 2 : 3;
  for (let x = -h2; x <= h2; x++) voxel(ship, x, 2, z, Math.abs(x) === h2 ? '#c33a2b' : '#7a4a26');
  const h3 = Math.abs(z) >= 7 ? 1 : 2;
  for (let x = -h3; x <= h3; x++) voxel(ship, x, 3, z, '#c9a06b');
}
// Stern cabin
for (let z = -6; z <= -3; z++) for (let x = -1; x <= 1; x++) {
  voxel(ship, x, 4, z, Math.abs(x) === 1 ? '#ffe066' : '#f5f5f0');
  voxel(ship, x, 5, z, '#f5f5f0');
}
for (let z = -6; z <= -3; z++) for (let x = -1; x <= 1; x++) voxel(ship, x, 6, z, '#c33a2b');
// Bow cabin
voxel(ship, 0, 4, 6, '#f5f5f0'); voxel(ship, 0, 5, 6, '#f5f5f0');

// Masts and yards
for (let y = 4; y <= 11; y++) voxel(ship, 0, y, 4, '#8a5a2b'); // front
for (let y = 4; y <= 10; y++) voxel(ship, 0, y, -4, '#8a5a2b'); // rear
for (let z = 1; z <= 7; z++) voxel(ship, 0, 10, z, '#8a5a2b');
for (let z = -7; z <= -1; z++) voxel(ship, 0, 9, z, '#8a5a2b');

// Sails (thin in X, planes in Y-Z)
for (let y = 6; y <= 9; y++) for (let z = 2; z <= 6; z++)
  voxel(ship, 0, y, z, (y + z) % 2 ? '#e8e8e8' : '#ffffff');
for (let y = 5; y <= 8; y++) for (let z = -6; z <= -2; z++)
  voxel(ship, 0, y, z, (y + z) % 2 ? '#e8e8e8' : '#ffffff');
// Jib sail (diagonal)
voxel(ship, 0, 6, 7, '#ffffff'); voxel(ship, 0, 7, 6, '#ffffff'); voxel(ship, 0, 8, 5, '#ffffff');
// Flags
for (let x = 1; x <= 3; x++) voxel(ship, x, 11, 4, '#c33a2b');
for (let x = 1; x <= 2; x++) voxel(ship, x, 10, -4, '#3a6ac3');

// Deck details
voxel(ship, -2, 4, 1, '#8a4a2a'); voxel(ship, -2, 4, 2, '#8a4a2a');
voxel(ship,  1, 4, -1, '#a67c4a'); voxel(ship,  1, 4, 0, '#a67c4a'); voxel(ship, 2, 4, -1, '#8a6a3d');
voxel(ship, 0, 4, 0, '#222222'); voxel(ship, 0, 4, 1, '#222222'); // cannon
voxel(ship, -1, 4, 2, '#3a6ac3'); voxel(ship, -1, 5, 2, '#f2c9a0'); // crew
voxel(ship,  1, 4, 3, '#c33a2b'); voxel(ship,  1, 5, 3, '#f2c9a0'); // crew

// Ropes to the pier
for (const z of [0, 4]) { voxel(world, 3, 1, z, '#222222'); voxel(world, 4, 1, z, '#222222'); }

// Small boat
const boat = new THREE.Group();
boat.position.set(-12, 0, 10);
scene.add(boat);
for (let x = -3; x <= 3; x++) for (let z = -1; z <= 1; z++) if (!(Math.abs(x) === 3 && Math.abs(z) === 1)) voxel(boat, x, 1, z, '#7a4a26');
for (let x = -2; x <= 2; x++) for (let z = -1; z <= 1; z++) voxel(boat, x, 2, z, '#c9a06b');
for (let y = 3; y <= 5; y++) voxel(boat, 0, y, 0, '#8a5a2b');
for (let x = 1; x <= 2; x++) for (let y = 3; y <= 4; y++) voxel(boat, x, y, 0, '#ffffff');
voxel(boat, 1, 5, 0, '#c33a2b');

// Buoy, gulls, clouds
voxel(world, -10, 1, 12, '#c33a2b'); voxel(world, -10, 2, 12, '#ffffff');
function gull(x, y, z) {
  voxel(world, x, y, z, '#ffffff'); voxel(world, x + 1, y, z, '#ffffff'); voxel(world, x - 1, y, z, '#ffffff'); voxel(world, x, y + 1, z, '#e8e8e8');
}
gull(-6, 12, 8); gull(4, 11, 12); gull(10, 12, 6);
function cloud(cx, cy, cz) {
  for (const [dx, dy, dz] of [[0,0,0],[1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[1,0,1],[-1,0,1]]) voxel(world, cx + dx, cy + dy, cz + dz, '#ffffff', false);
}
cloud(-12, 15, -6); cloud(6, 16, -10); cloud(14, 15, 10); cloud(-2, 17, 14);

// UI buttons
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(22, 14, 22); controls.target.set(0, 3, 0); controls.update();
});
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = controls.autoRotate ? 'Stop Auto-Rotate' : 'Auto-Rotate';
});

// Resize + animation
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
function animate() {
  const t = clock.getElapsedTime();
  ship.position.y = Math.sin(t * 1.2) * 0.12;
  ship.rotation.z = Math.sin(t * 1.0) * 0.015;
  ship.rotation.x = Math.cos(t * 0.9) * 0.01;
  boat.position.y = Math.sin(t * 1.5 + 1) * 0.12;
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}
animate();
</script>
</body>
</html>
```