Paste this into a single `.html` file and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; font-family: sans-serif; background: #8ecbe8; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,0.85); padding: 14px 16px; border-radius: 10px;
    max-width: 340px; pointer-events: none;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  }
  .panel h1 { margin: 0; font-size: 22px; color: #1a4a6b; }
  .panel p { margin: 8px 0 0; font-size: 14px; color: #444; line-height: 1.45; }
  .hint {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    z-index: 10; background: rgba(0,0,0,0.55); color: #fff;
    padding: 8px 14px; border-radius: 20px; font-size: 13px; pointer-events: none;
  }
</style>
</head>
<body>

<div class="panel">
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>Voxel-art harbor scene: sailing ship, dock, houses, lighthouse, waves and seagulls.</p>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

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

// Scene, camera, renderer
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecbe8);
scene.fog = new THREE.Fog(0x8ecbe8, 40, 90);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(18, 14, 18);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.05;
controls.minDistance = 8;
controls.maxDistance = 60;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = false;

// Lights
scene.add(new THREE.AmbientLight(0xffffff, 0.55));
scene.add(new THREE.HemisphereLight(0x87ceeb, 0x8a9a6a, 0.9));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(12, 20, 12);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -25; sun.shadow.camera.right = 25;
sun.shadow.camera.top = 25; sun.shadow.camera.bottom = -25;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 60;
scene.add(sun);

// Voxel helpers
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
const matCache = new Map();
function getMat(color) {
  if (!matCache.has(color)) {
    matCache.set(color, new THREE.MeshLambertMaterial({ color }));
  }
  return matCache.get(color);
}
function voxel(parent, x, y, z, color) {
  const m = new THREE.Mesh(boxGeo, getMat(color));
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}
function fill(parent, x0, x1, y0, y1, z0, z1, color) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      for (let z = z0; z <= z1; z++)
        voxel(parent, x, y, z, color);
}

// Water (animated)
const waterGroup = new THREE.Group(); scene.add(waterGroup);
const waterVoxels = [];
const waterColors = ['#2a9bd6', '#3cb0e8', '#1e8ac9', '#4db8ec'];
for (let x = -15; x <= 15; x++) {
  for (let z = -7; z <= 15; z++) {
    const idx = ((x * 2 + z) % 4 + 4) % 4;
    const m = voxel(waterGroup, x, 0, z, waterColors[idx]);
    waterVoxels.push({ mesh: m, x, z });
    voxel(waterGroup, x, -1, z, '#146a9e'); // depth layer
  }
}

// Land (south shore)
const landGroup = new THREE.Group(); scene.add(landGroup);
for (let x = -15; x <= 15; x++) {
  for (let z = -20; z <= -8; z++) {
    let color;
    if (z >= -9) color = '#e6d38a'; // sandy shore
    else color = ((x + z) % 2 === 0) ? '#5da64a' : '#4a9a3f';
    voxel(landGroup, x, 0, z, color);
  }
}

// Dock / pier
fill(scene, -9, 9, 1, 1, -11, -8, '#8a6a45');
fill(scene, -7, -6, 2, 3, -10, -9, '#a67a4a'); // crate
fill(scene, -4, -3, 2, 3, -10, -9, '#b88a55'); // crate
fill(scene, 5, 6, 2, 3, -10, -9, '#7a5230'); // barrel
fill(scene, 5, 6, 4, 4, -10, -9, '#5a3a20');
fill(scene, 8, 9, 2, 3, -10, -9, '#7a5230'); // barrel
fill(scene, 8, 9, 4, 4, -10, -9, '#5a3a20');

// Houses
function makeHouse(x0, x1, z0, wallColor) {
  fill(scene, x0, x1, 1, 3, z0, z0 + 3, wallColor);
  fill(scene, x0, x1, 4, 4, z0, z0 + 3, '#c0392b'); // roof
  fill(scene, x0 + 1, x1 - 1, 5, 5, z0 + 1, z0 + 2, '#c0392b'); // ridge
  voxel(scene, x0 + 1, 2, z0 + 4, '#2a6fd6'); // windows
  voxel(scene, x1 - 1, 2, z0 + 4, '#2a6fd6');
  voxel(scene, Math.floor((x0 + x1) / 2), 1, z0 + 4, '#6a4a30'); // door
}
makeHouse(-12, -8, -16, '#f5f5f0');
makeHouse(-4, 0, -16, '#e8d5b0');
makeHouse(4, 8, -16, '#c46a4a');

// Trees
function tree(x, z) {
  fill(scene, x, x, 1, 3, z, z, '#6a4a30');
  fill(scene, x - 1, x + 1, 4, 4, z - 1, z + 1, '#3a8a3a');
  fill(scene, x - 1, x + 1, 5, 5, z - 1, z + 1, '#4a9a3a');
  voxel(scene, x, 6, z, '#5da64a');
}
tree(-14, -18); tree(-2, -18); tree(2, -18); tree(12, -18);

// Lighthouse (mainland, east)
for (let y = 1; y <= 6; y++) {
  fill(scene, 13, 14, y, y, -15, -14, y % 2 === 0 ? '#ffffff' : '#e53935');
}
fill(scene, 13, 14, 7, 7, -15, -14, '#ffffff');
const lightMeshes = [];
for (let x = 13; x <= 14; x++) {
  for (let z = -15; z <= -14; z++) {
    lightMeshes.push(voxel(scene, x, 8, z, '#ffd200'));
  }
}

// Sailing ship
const ship = new THREE.Group(); scene.add(ship);

// Hull
for (let x = -6; x <= 6; x++) {
  const w = Math.abs(x) >= 6 ? 3 : Math.abs(x) >= 5 ? 4 : 5;
  const zStart = -Math.floor(w / 2);
  for (let i = 0; i < w; i++) {
    const z = zStart + i;
    voxel(ship, x, 1, z, '#5a3a26');
    voxel(ship, x, 2, z, '#6b4a2f');
  }
  if (Math.abs(x) <= 5) {
    for (let z = -1; z <= 1; z++) voxel(ship, x, 3, z, '#d9b38c'); // deck
    if (w === 5) {
      voxel(ship, x, 3, -2, '#4a3520');
      voxel(ship, x, 3, 2, '#4a3520');
    }
  }
}
// Stern cabin + windows
fill(ship, -5, -3, 4, 5, -1, 1, '#f5f5f0');
voxel(ship, -4, 4, -2, '#2a6fd6');
voxel(ship, -4, 4, 2, '#2a6fd6');
voxel(ship, -4, 6, 0, '#8a6a45'); // chimney
// Bow figurehead
voxel(ship, 7, 2, 0, '#e6b800');
voxel(ship, 7, 3, 0, '#e6b800');

// Masts (start above deck)
fill(ship, 0, 0, 4, 12, 0, 0, '#4a3520'); // main
fill(ship, 3, 3, 4, 9, 0, 0, '#4a3520');  // front
fill(ship, -3, -3, 4, 8, 0, 0, '#4a3520'); // rear

// Sails (skip mast column)
function sail(xMin, xMax, yMin, yMax, mastX) {
  for (let x = xMin; x <= xMax; x++) {
    if (x === mastX) continue;
    for (let y = yMin; y <= yMax; y++) voxel(ship, x, y, 0, '#ffffff');
  }
  for (let x = xMin; x <= xMax; x++) {
    if (x === mastX) continue;
    voxel(ship, x, yMax + 1, 0, '#4a3520'); // yard
  }
}
sail(-3, 3, 7, 11, 0);   // main sail
sail(1, 5, 5, 8, 3);     // front sail
sail(-5, -1, 5, 7, -3); // rear sail

// Flags
fill(ship, 1, 2, 13, 13, 0, 0, '#e53935');
voxel(ship, 4, 10, 0, '#ffffff');

// Small rowboat
const boat = new THREE.Group(); scene.add(boat);
fill(boat, 6, 10, 1, 1, 6, 7, '#6b4a2f');
fill(boat, 6, 10, 2, 2, 6, 7, '#d9b38c');
fill(boat, 8, 8, 3, 4, 6, 6, '#4a3520');
voxel(boat, 7, 3, 6, '#ffffff');
voxel(boat, 9, 3, 6, '#ffffff');

// Buoys
voxel(scene, -11, 1, 9, '#e53935'); voxel(scene, -11, 2, 9, '#ffffff');
voxel(scene, 11, 1, 8, '#e53935');  voxel(scene, 11, 2, 8, '#ffffff');

// Seagulls
const birds = [];
function makeBird(radius, phase) {
  const g = new THREE.Group();
  voxel(g, 0, 0, 0, '#ffffff');
  voxel(g, -1, 0, 0, '#ffffff');
  voxel(g, 1, 0, 0, '#ffffff');
  voxel(g, 0, 0, 1, '#ffffff');
  scene.add(g);
  birds.push({ group: g, radius, phase });
}
makeBird(9, 0); makeBird(11, 2); makeBird(13, 4);

// Animation
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  for (const w of waterVoxels) {
    w.mesh.position.y = 0.12 * Math.sin(t * 1.8 + w.x * 0.35 + w.z * 0.45);
  }
  ship.position.y = 0.15 * Math.sin(t * 1.2);
  ship.rotation.z = 0.02 * Math.sin(t * 1.2);
  ship.rotation.x = 0.02 * Math.cos(t * 1.1);
  boat.position.y = 0.12 * Math.sin(t * 1.5 + 1);

  lightMeshes.forEach(m => m.visible = Math.sin(t * 3) > 0);

  birds.forEach(b => {
    const angle = t * 0.5 + b.phase;
    b.group.position.set(
      Math.cos(angle) * b.radius,
      8 + Math.sin(t * 2 + b.phase) * 0.5,
      Math.sin(angle) * b.radius
    );
    b.group.rotation.y = -angle;
  });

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