Paste this into a single HTML file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; font-family: Arial, sans-serif; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,.85); backdrop-filter: blur(6px);
    padding: 14px 16px; border-radius: 12px; box-shadow: 0 4px 18px rgba(0,0,0,.18);
    max-width: 320px;
  }
  .panel h1 { margin: 0 0 6px; font-size: 22px; }
  .panel p { margin: 0; font-size: 13px; color: #444; }
  .views { margin-top: 12px; display: flex; gap: 8px; }
  .views button {
    padding: 7px 12px; border: 0; border-radius: 8px; background: #1c7bd6; color: white;
    cursor: pointer; font-size: 13px;
  }
  .views button:hover { background: #0f5db0; }
  .hint {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    z-index: 10; padding: 8px 14px; background: rgba(20,30,40,.75); color: white;
    border-radius: 999px; font-size: 13px; white-space: nowrap;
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
  <h1>⚓ A Sailing Ship Calling at a Harbor</h1>
  <p>A voxel-built harbor scene with a sailing ship, dock, lighthouse and village.</p>
  <div class="views">
    <button id="btnOverview">Overview</button>
    <button id="btnShip">Ship</button>
    <button id="btnHarbor">Harbor</button>
  </div>
</div>
<div class="hint">Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fd2f0);
scene.fog = new THREE.Fog(0x8fd2f0, 45, 85);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(18, 13, 18);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = Math.PI * 0.49;
controls.minDistance = 6;
controls.maxDistance = 60;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.update();
controls.addEventListener('start', () => { controls.autoRotate = false; });

// Lights
scene.add(new THREE.HemisphereLight(0xdff0ff, 0x6a7a5a, 0.95));
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(14, 22, 10);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -28; sun.shadow.camera.right = 28;
sun.shadow.camera.top = 28; sun.shadow.camera.bottom = -28;
sun.shadow.camera.far = 80;
scene.add(sun);

// Voxel helper
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
const matCache = new Map();
function mat(color) {
  if (!matCache.has(color)) {
    matCache.set(color, new THREE.MeshLambertMaterial({ color }));
  }
  return matCache.get(color);
}
function voxel(parent, x, y, z, color) {
  const mesh = new THREE.Mesh(boxGeo, mat(color));
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}
function hash(x, z) { return Math.abs((x * 31 + z * 17 + 13) % 7); }

const world = new THREE.Group();
scene.add(world);
const waterVoxels = [];

const waterPalette = ['#2f7fd6', '#3d8fe0', '#4aa3e8', '#2e6bb0', '#59a8e8'];
const grassPalette = ['#5a8a3d', '#6aa84a', '#4f7d38', '#7aa54c'];

// Water
for (let x = -18; x <= 18; x++) {
  for (let z = -12; z <= 11; z++) {
    voxel(world, x, -1, z, '#1a4d8a'); // deep water
    const m = voxel(world, x, 0, z, waterPalette[hash(x, z) % waterPalette.length]);
    waterVoxels.push({ mesh: m, phase: x * 0.45 + z * 0.35 });
  }
}

// Land / shore
for (let x = -18; x <= 18; x++) {
  for (let z = 12; z <= 20; z++) {
    voxel(world, x, -1, z, '#7a5a3a');
    const color = z === 12 ? '#d9c07a' : grassPalette[hash(x, z) % grassPalette.length];
    voxel(world, x, 0, z, color);
  }
}

// Pier / dock
for (let x = 2; x <= 7; x++) {
  for (let z = 8; z <= 11; z++) {
    voxel(world, x, 1, z, hash(x, z) % 2 ? '#7a5230' : '#8a5f38');
  }
}
[[2,8],[7,8],[2,11],[7,11]].forEach(([x,z]) => voxel(world, x, 0, z, '#5a3d24'));

// Crates and barrels on the pier
voxel(world, 3, 2, 10, '#9a6a35');
voxel(world, 4, 2, 10, '#8a5a2e');
voxel(world, 3, 3, 10, '#a97a42');
voxel(world, 6, 2, 10, '#6b4a2a');
voxel(world, 6, 2, 11, '#6b4a2a');

// Crane on the pier
for (let y = 2; y <= 6; y++) voxel(world, 4, y, 8, '#8a8a8a');
for (let x = 2; x <= 5; x++) voxel(world, x, 6, 8, '#8a8a8a');
voxel(world, 2, 5, 8, '#9a6a35'); // hanging hook load

// Houses
function buildHouse(x0, z0, wall, roof) {
  const g = new THREE.Group();
  world.add(g);
  for (let dx = 0; dx <= 3; dx++) {
    for (let dz = 0; dz <= 3; dz++) {
      for (let y = 1; y <= 2; y++) {
        let c = wall;
        if (y === 2 && (dz === 0 || dz === 3) && (dx === 1 || dx === 2)) c = '#f2d94a'; // windows
        if (y === 1 && dz === 0 && dx === 1) c = '#6b4a2a'; // door
        voxel(g, x0 + dx, y, z0 + dz, c);
      }
    }
  }
  for (let dx = 0; dx <= 3; dx++) for (let dz = 0; dz <= 3; dz++) voxel(g, x0 + dx, 3, z0 + dz, roof);
  for (let dx = 1; dx <= 2; dx++) for (let dz = 1; dz <= 2; dz++) voxel(g, x0 + dx, 4, z0 + dz, roof);
}
buildHouse(-14, 16, '#e8e8e8', '#b44a3a');
buildHouse(-8, 16, '#f3e6d0', '#8a4a3a');
buildHouse(5, 17, '#e8e8e8', '#b44a3a');

// Lighthouse
const lighthouse = new THREE.Group();
world.add(lighthouse);
for (let dx = 0; dx <= 1; dx++) {
  for (let dz = 0; dz <= 1; dz++) {
    const x = 12 + dx, z = 16 + dz;
    voxel(lighthouse, x, 1, z, '#ffffff');
    voxel(lighthouse, x, 2, z, '#c93a2e');
    voxel(lighthouse, x, 3, z, '#ffffff');
    voxel(lighthouse, x, 4, z, '#c93a2e');
    voxel(lighthouse, x, 5, z, '#ffffff');
    voxel(lighthouse, x, 6, z, '#f2d94a');
  }
}
const beacon = voxel(lighthouse, 12, 7, 16, '#ffe600');
voxel(lighthouse, 13, 7, 16, '#f2d94a');

// Trees
function tree(x, z) {
  voxel(world, x, 1, z, '#6b4a2a');
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
    if (dx === 0 && dz === 0) continue;
    voxel(world, x + dx, 2, z + dz, '#3d7a2e');
  }
  voxel(world, x, 3, z, '#4a8a35');
  voxel(world, x + 1, 3, z, '#4a8a35');
  voxel(world, x, 3, z + 1, '#4a8a35');
}
tree(-16, 19); tree(-4, 19); tree(10, 19); tree(16, 19); tree(-1, 18);

// Clouds
function cloud(cx, cy, cz) {
  for (let dx = -2; dx <= 2; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (hash(cx + dx, cz + dz) < 2) continue;
      voxel(world, cx + dx, cy, cz + dz, '#ffffff');
    }
  }
}
cloud(-9, 15, -6); cloud(6, 16, -8); cloud(12, 15, 5); cloud(-4, 17, 8);

// Sailing ship
const ship = new THREE.Group();
ship.position.set(-2, 0, 4);
world.add(ship);

// Hull
for (let dz = -6; dz <= 6; dz++) {
  let w = Math.abs(dz) >= 6 ? 0 : Math.abs(dz) >= 5 ? 1 : 2;
  for (let dx = -w; dx <= w; dx++) {
    voxel(ship, dx, 1, dz, '#6b3f24');
    if (Math.abs(dx) === w && Math.abs(dz) <= 5) voxel(ship, dx, 2, dz, '#d9a63a'); // gold trim
    if (Math.abs(dx) === w && Math.abs(dz) === 6) voxel(ship, dx, 2, dz, '#d9a63a');
  }
}
// Deck
for (let dx = -1; dx <= 1; dx++) for (let dz = -5; dz <= 5; dz++) voxel(ship, dx, 3, dz, '#c9a06a');

// Cabin
for (let dx = -1; dx <= 1; dx++) {
  for (let dz = -1; dz <= 1; dz++) {
    let c = '#ffffff';
    if (dz === -1 && dx !== 0) c = '#f2d94a'; // windows
    if (dz === 1 && dx !== 0) c = '#f2d94a';
    voxel(ship, dx, 4, dz, c);
  }
}

// Main mast
for (let y = 5; y <= 12; y++) voxel(ship, 0, y, 0, '#8a8a8a');
voxel(ship, 1, 12, 0, '#c93a2e'); // flag
voxel(ship, 1, 12, 1, '#c93a2e');

// Main sail (in x=0 plane, mast line excluded)
for (let y = 5; y <= 11; y++) {
  const half = Math.max(1, Math.round(4 - (y - 5) * 0.6));
  for (let dz = -half; dz <= half; dz++) {
    if (dz === 0) continue;
    voxel(ship, 0, y, dz, '#ffffff');
  }
}

// Fore mast + smaller sail
for (let y = 5; y <= 9; y++) voxel(ship, 0, y, 4, '#8a8a8a');
for (let y = 5; y <= 9; y++) {
  const half = Math.max(1, Math.round(2 - (y - 5) * 0.35));
  for (let dz = 4 - half; dz <= 4 + half; dz++) {
    if (dz === 4) continue;
    voxel(ship, 0, y, dz, '#ffffff');
  }
}

// Deck cargo
voxel(ship, -1, 4, 5, '#6b4a2a');
voxel(ship, 1, 4, -5, '#6b4a2a');
voxel(ship, -1, 4, -4, '#9a6a35');

// Small boat
const boat = new THREE.Group();
boat.position.set(10, 0, -6);
world.add(boat);
for (let dx = -1; dx <= 1; dx++) for (let dz = -2; dz <= 2; dz++) voxel(boat, dx, 1, dz, '#b44a3a');
for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) voxel(boat, dx, 2, dz, '#c9a06a');
for (let y = 3; y <= 5; y++) voxel(boat, 0, y, 0, '#8a8a8a');
for (let y = 3; y <= 5; y++) {
  voxel(boat, 0, y, -1, '#ffffff');
  voxel(boat, 0, y, 1, '#ffffff');
}

// Camera presets
function setView(x, y, z, tx, ty, tz) {
  camera.position.set(x, y, z);
  controls.target.set(tx, ty, tz);
  controls.update();
}
document.getElementById('btnOverview').addEventListener('click', () => setView(18, 13, 18, 0, 2, 2));
document.getElementById('btnShip').addEventListener('click', () => setView(-2, 6, 12, -2, 3, 4));
document.getElementById('btnHarbor').addEventListener('click', () => setView(8, 8, 14, 4, 2, 12));

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// Animation
const clock = new THREE.Clock();
function animate() {
  const t = clock.getElapsedTime();

  // Bobbing ship
  ship.position.y = Math.sin(t * 1.2) * 0.12;
  ship.rotation.z = Math.sin(t * 1.1) * 0.02;
  ship.rotation.x = Math.cos(t * 0.9) * 0.015;
  boat.position.y = Math.sin(t * 1.5 + 1) * 0.08;

  // Rippling water
  for (const w of waterVoxels) {
    w.mesh.position.y = Math.sin(t * 1.6 + w.phase) * 0.08;
  }

  // Pulsing lighthouse beacon
  const s = 1 + Math.sin(t * 3) * 0.18;
  beacon.scale.set(s, s, s);

  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}
animate();
</script>
</body>
</html>
```

