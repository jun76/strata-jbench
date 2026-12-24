```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #9fd4e8; font-family: system-ui, sans-serif; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 16px; left: 16px; padding: 12px 16px;
    background: rgba(255,255,255,.88); border-radius: 12px; box-shadow: 0 4px 16px rgba(0,0,0,.15);
    pointer-events: none; max-width: 340px;
  }
  .panel h1 { margin: 0 0 4px; font-size: 22px; }
  .panel p { margin: 0; font-size: 13px; color: #444; }
  .hint {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    background: rgba(20,40,60,.75); color: white; padding: 8px 14px; border-radius: 20px;
    font-size: 13px; pointer-events: none; white-space: nowrap;
  }
</style>
</head>
<body>
<div class="panel">
  <h1>Voxel Harbor</h1>
  <p>A sailing ship calling at the harbor — built entirely from voxels.</p>
</div>
<div class="hint">Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag to pan</div>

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

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd4e8);
scene.fog = new THREE.Fog(0xcfe8f5, 45, 95);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(18, 14, 24);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 4);
controls.enableDamping = true;
controls.minDistance = 8;
controls.maxDistance = 60;
controls.maxPolarAngle = Math.PI * 0.49;

const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(15, 25, 10);
sun.castShadow = true;
sun.shadow.camera.left = -30; sun.shadow.camera.right = 30;
sun.shadow.camera.top = 30; sun.shadow.camera.bottom = -30;
sun.shadow.mapSize.set(2048, 2048);
scene.add(sun);
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x6a8a5a, 1.0));
scene.add(new THREE.AmbientLight(0xffffff, 0.35));

// --- Voxel helper ---
const geo = new THREE.BoxGeometry(1, 1, 1);
const matCache = new Map();
function mat(color) {
  if (!matCache.has(color)) {
    matCache.set(color, new THREE.MeshLambertMaterial({ color }));
  }
  return matCache.get(color);
}
function voxel(x, y, z, color, parent = scene, castShadow = true) {
  const m = new THREE.Mesh(geo, mat(color));
  m.position.set(x, y, z);
  m.castShadow = castShadow;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}
const pick = arr => arr[Math.floor(Math.random() * arr.length)];

// --- Water ---
for (let x = -20; x < 20; x++) {
  for (let z = 0; z < 20; z++) {
    let c = pick(['#1e7bb8', '#2a8fd0', '#3aa8d8', '#4bb8e6', '#1a6aa8']);
    if (x >= -9 && x <= -3 && z >= 2 && z <= 14 && Math.random() < 0.14) c = '#d8f0f0'; // foam around ship
    voxel(x, 0, z, c, scene, false);
    if (Math.random() < 0.03) voxel(x, 1, z, '#5cc8f0', scene, false);
  }
}

// --- Land ---
for (let x = -20; x < 20; x++) {
  for (let z = -20; z < 0; z++) {
    const c = z === -1 ? '#e6d9a0' : pick(['#4a8a3a', '#5a9c3f', '#7ab04e', '#3d7a38']);
    voxel(x, 0, z, c, scene, false);
  }
}

// --- Pier ---
for (let x = -2; x <= 2; x++) {
  for (let z = -2; z <= 12; z++) {
    const c = (x === -2 || x === 2) ? '#5a3d22' : pick(['#8a5a30', '#9a6a3a', '#7a4a22']);
    voxel(x, 1, z, c);
  }
}
for (let z = -2; z <= 12; z += 2) {
  voxel(-2, 0, z, '#4a3320', scene, false);
  voxel( 2, 0, z, '#4a3320', scene, false);
}
// Crates and barrels on the pier
voxel(-1, 2, 0, '#a67c3a'); voxel(0, 2, 0, '#a67c3a');
voxel(-1, 2, 1, '#a67c3a'); voxel(0, 2, 1, '#a67c3a');
voxel(-1, 3, 0, '#8a6a3a');
voxel(1, 2, 4, '#7a4a22'); voxel(1, 3, 4, '#8a5a30');
// Lamp posts
voxel(-2, 2, 8, '#3a3a3a'); voxel(-2, 3, 8, '#3a3a3a'); voxel(-2, 4, 8, '#ffd700');
voxel( 2, 2, -1, '#3a3a3a'); voxel( 2, 3, -1, '#3a3a3a'); voxel( 2, 4, -1, '#ffd700');

// --- Sailing ship ---
const ship = new THREE.Group();
ship.position.set(-6, 0.5, 8);
scene.add(ship);

// Hull
for (let z = -5; z <= 5; z++) {
  const half = (z === -5 || z === 5) ? 1 : 2;
  for (let x = -half; x <= half; x++) {
    voxel(x, 0, z, '#6a2a1a', ship);
    voxel(x, 1, z, '#7a3a22', ship);
    if (x === -half || x === half || z === -5 || z === 5) voxel(x, 2, z, '#8a2a1a', ship);
    else voxel(x, 2, z, '#c9a36a', ship);
  }
}
voxel(0, 3, -5, '#e6b400', ship); // golden prow
voxel(0, 3, 5, '#ffd700', ship); // stern lantern

// Cabin
for (let x = -1; x <= 1; x++) {
  for (let z = -1; z <= 1; z++) {
    for (let y = 3; y <= 4; y++) {
      const c = (y === 4 && x !== 0) ? '#2a6a9a' : '#f5f0e0';
      voxel(x, y, z, c, ship);
    }
    voxel(x, 5, z, '#8a4a2a', ship);
  }
}

// Masts
for (let y = 3; y <= 9; y++) voxel(0, y, 1, '#6a4a3a', ship); // main
for (let y = 3; y <= 7; y++) voxel(0, y, -3, '#6a4a3a', ship); // fore

// Main sail (red stripe)
for (let z = -2; z <= 3; z++) {
  if (z === 1) continue; // mast column
  for (let y = 5; y <= 8; y++) {
    const c = y === 6 ? '#d93a2a' : ((z + y) % 2 === 0 ? '#ffffff' : '#e8e8e8');
    voxel(0, y, z, c, ship);
  }
}
// Fore sail
for (let z = -5; z <= -1; z++) {
  if (z === -3) continue;
  for (let y = 4; y <= 7; y++) {
    const c = y === 5 ? '#d93a2a' : ((z + y) % 2 === 0 ? '#ffffff' : '#e8e8e8');
    voxel(0, y, z, c, ship);
  }
}
// Flag and deck barrels
voxel(1, 9, 1, '#d93a2a', ship); voxel(2, 9, 1, '#d93a2a', ship);
voxel(-1, 3, 3, '#7a4a22', ship);
voxel( 1, 3, -3, '#7a4a22', ship);

// --- Houses ---
function house(x, z, w, d, h, wall, roof) {
  for (let dx = 0; dx < w; dx++) {
    for (let dz = 0; dz < d; dz++) {
      for (let y = 1; y <= h; y++) {
        const window = dz === d - 1 && y === 2 && (dx === 1 || dx === w - 2);
        voxel(x + dx, y, z + dz, window ? '#3a6a9a' : wall);
      }
      voxel(x + dx, h + 1, z + dz, roof);
    }
  }
  const mid = Math.floor(d / 2);
  for (let dx = 0; dx < w; dx++) voxel(x + dx, h + 2, z + mid, roof);
}
house(-14, -14, 5, 4, 3, '#f2e8d0', '#b03a2a');
house(-8, -13, 4, 4, 2, '#e8d8b0', '#8a4a2a');
house( 6, -14, 5, 4, 3, '#d8e8f0', '#4a6a8a');
house(12, -10, 4, 4, 2, '#f2e8d0', '#b03a2a');
house(-2, -10, 3, 3, 2, '#c9a36a', '#6a4a2a');

// --- Lighthouse ---
for (let x = 15; x <= 17; x++) for (let z = -13; z <= -11; z++) voxel(x, 1, z, '#9a9a9a');
for (let y = 2; y <= 7; y++) voxel(16, y, -12, (y === 4 || y === 6) ? '#d93a2a' : '#ffffff');
for (let dx = -1; dx <= 1; dx++) {
  for (let dz = -1; dz <= 1; dz++) {
    voxel(16 + dx, 8, -12 + dz, dx === 0 && dz === 0 ? '#ffd700' : '#2a2a2a');
  }
}
voxel(16, 9, -12, '#b03a2a');

// --- Trees ---
function tree(x, z) {
  voxel(x, 1, z, '#6a4a2a'); voxel(x, 2, z, '#6a4a2a');
  for (let dx = -1; dx <= 1; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      voxel(x + dx, 3, z + dz, pick(['#3a8a3a', '#4a9a4a', '#5aa84a']));
      if (dx === 0 || dz === 0) voxel(x + dx, 4, z + dz, '#4a9a4a');
    }
  }
  voxel(x, 5, z, '#5aa84a');
}
tree(-18, -16); tree(-16, -6); tree(-11, -9);
tree(2, -8); tree(10, -6); tree(18, -5);

// Shore fence, crates and barrels
[-18, -15, -12, -9, -6, 3, 6, 9, 12, 15, 18].forEach(x => voxel(x, 1, -1, '#7a4a22'));
function crateStack(x, z) {
  for (let dx = 0; dx < 2; dx++) for (let dz = 0; dz < 2; dz++) {
    voxel(x + dx, 1, z + dz, '#a67c3a');
    voxel(x + dx, 2, z + dz, '#8a6a3a');
  }
}
crateStack(-4, -5); crateStack(8, -9); crateStack(14, -6);
voxel(-5, 1, -5, '#7a4a22'); voxel(-5, 2, -5, '#8a5a30');

// Small rowboat beside the pier
voxel(4, 1, 5, '#8a2a1a'); voxel(4, 1, 6, '#8a2a1a'); voxel(4, 1, 7, '#8a2a1a');
voxel(4, 2, 6, '#c9a36a');

// Clouds and birds
const clouds = new THREE.Group();
scene.add(clouds);
function cloud(cx, cy, cz) {
  for (let dx = -1; dx <= 1; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (Math.abs(dx) === 1 && Math.abs(dz) === 1 && Math.random() < 0.5) continue;
      voxel(cx + dx, cy, cz + dz, pick(['#ffffff', '#e8e8e8']), clouds);
      if (Math.random() < 0.5) voxel(cx + dx, cy + 1, cz + dz, '#ffffff', clouds);
    }
  }
}
cloud(-12, 12, -8); cloud(8, 13, -4); cloud(15, 12, 6); cloud(-5, 14, 10);
voxel(-10, 11, 5, '#222222'); voxel(-9, 11, 5, '#222222');
voxel(12, 10, -2, '#222222'); voxel(13, 10, -2, '#222222');

// --- Animation ---
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  ship.position.y = 0.5 + Math.sin(t * 1.1) * 0.12;
  ship.rotation.z = Math.sin(t * 0.9) * 0.02;
  ship.rotation.x = Math.cos(t * 1.0) * 0.015;
  clouds.position.x = Math.sin(t * 0.15) * 3;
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