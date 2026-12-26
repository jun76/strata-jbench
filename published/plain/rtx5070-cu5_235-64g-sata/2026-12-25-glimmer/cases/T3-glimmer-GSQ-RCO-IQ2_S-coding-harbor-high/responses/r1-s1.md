Here is a complete single-file voxel scene. Save it as `index.html` and open it in Chrome — it renders immediately and can be orbited with the mouse.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>A sailing ship calling at a harbor — Voxel scene</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #87ceeb;
    font-family: system-ui, -apple-system, Segoe UI, Arial, sans-serif; }
  canvas { display: block; }
  .hud {
    position: absolute; top: 16px; left: 16px; pointer-events: none;
    color: #ffffff; text-shadow: 0 2px 8px rgba(0,0,0,.45);
  }
  .hud h1 { margin: 0; font-size: 26px; letter-spacing: .5px; }
  .hud p { margin: 6px 0 0; font-size: 14px; opacity: .92; }
  .hint {
    position: absolute; bottom: 14px; left: 16px; pointer-events: none;
    color: #ffffff; font-size: 13px; opacity: .9; text-shadow: 0 2px 8px rgba(0,0,0,.45);
  }
  #resetView {
    position: absolute; top: 16px; right: 16px;
    padding: 8px 12px; border: 1px solid rgba(255,255,255,.6); border-radius: 8px;
    background: rgba(0,0,0,.35); color: #fff; cursor: pointer; font-size: 14px;
  }
  #resetView:hover { background: rgba(0,0,0,.55); }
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
<div class="hud">
  <h1>A sailing ship calling at a harbor</h1>
  <p>Voxel diorama &middot; a ship alongside the dock, lighthouse, houses and trees</p>
</div>
<button id="resetView">Reset view</button>
<div class="hint">Drag &mdash; orbit &nbsp;&middot;&nbsp; Scroll &mdash; zoom &nbsp;&middot;&nbsp; Right-drag &mdash; pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Voxel data ----------
const world = [], shipVox = [], clouds = [];

function addTo(arr, x, y, z, c) { arr.push({ x, y, z, c }); }
function fill(arr, x0, y0, z0, x1, y1, z1, c) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      for (let z = z0; z <= z1; z++) addTo(arr, x, y, z, c);
}

// Water
for (let x = -28; x <= 28; x++)
  for (let z = -8; z <= 28; z++) {
    let c = ((x + z) % 2 === 0) ? '#2e7fd0' : '#2370c4';
    if ((x * 3 + z * 5) % 7 === 0) c = '#4aa8e8';
    addTo(world, x, 0, z, c);
  }

// Land
for (let x = -28; x <= 28; x++)
  for (let z = -28; z <= -9; z++) {
    let c = ((x + z) % 2 === 0) ? '#5da84a' : '#4f9a44';
    if (z === -9) c = '#e8c37a';            // shoreline sand
    else if (z === -13) c = '#9aa3a8';      // stone path
    else if ((x + z) % 9 === 0) c = '#d9c27a';
    addTo(world, x, 0, z, c);
  }

// Dock / pier
for (let x = -12; x <= 12; x++)
  for (let z = -7; z <= -4; z++)
    addTo(world, x, 1, z, x % 2 === 0 ? '#8a5a2b' : '#7a4e27');

// Foam around the ship
for (let x = -8; x <= 8; x++)
  for (const z of [-4, -3, 3, 4])
    if ((x + z) % 2 === 0) addTo(world, x, 1, z, '#ffffff');

// Dock crates, barrels and lamps
fill(world, -9, 2, -6, -8, 2, -5, '#c99a4a');
addTo(world, -9, 3, -6, '#b58a5a');
addTo(world, 9, 2, -6, '#8a5a2b'); addTo(world, 10, 2, -6, '#8a5a2b');
addTo(world, 9, 3, -6, '#6a4428');
for (const x of [-11, 11]) {
  addTo(world, x, 2, -5, '#3a3a3a'); addTo(world, x, 3, -5, '#3a3a3a');
  addTo(world, x, 4, -5, '#ffd94a');
}

// Buoys and a small boat
addTo(world, 10, 1, 5, '#e13b2e'); addTo(world, -10, 1, 6, '#e13b2e');
fill(world, 9, 1, -2, 12, 1, -1, '#6b3f27');
fill(world, 10, 2, -2, 11, 2, -1, '#c9975a');
addTo(world, 11, 3, -1, '#5a3a26'); addTo(world, 10, 3, -2, '#ffffff');

// Houses
function house(x0, z0, w, d, wall, roof) {
  for (let x = x0; x < x0 + w; x++)
    for (let y = 1; y <= 3; y++)
      for (let z = z0; z < z0 + d; z++) {
        let c = wall;
        if (z === z0 + d - 1 && x === x0 + Math.floor(w / 2))
          c = (y === 1 ? '#3a2a1e' : '#2a4a6a');
        addTo(world, x, y, z, c);
      }
  fill(world, x0 - 1, 4, z0 - 1, x0 + w, 4, z0 + d, roof);
  if (w >= 3 && d >= 3) {
    fill(world, x0, 5, z0, x0 + w - 1, 5, z0 + d - 1, roof);
    addTo(world, x0 + Math.floor(w / 2), 6, z0 + Math.floor(d / 2), roof);
  }
}
house(-20, -20, 4, 4, '#f2efe8', '#c84a3f');
house(-12, -20, 5, 4, '#c94a38', '#7a3a2e');
house(-2, -20, 4, 4, '#f2efe8', '#4a6ea8');
house(5, -20, 5, 4, '#e8c37a', '#c84a3f');
house(19, -20, 4, 4, '#f2efe8', '#c84a3f');
house(14, -15, 6, 4, '#e8c37a', '#7d8a93'); // warehouse

// Trees
function tree(x, z) {
  addTo(world, x, 1, z, '#6a4428');
  fill(world, x - 1, 2, z - 1, x + 1, 3, z + 1, '#3f8f3a');
  addTo(world, x, 4, z, '#5db84a');
}
tree(-16, -14); tree(-6, -14); tree(2, -14); tree(12, -14);
tree(22, -14); tree(-22, -18); tree(10, -18);

// Lighthouse
function lighthouse(x, z) {
  fill(world, x - 1, 1, z - 1, x + 1, 2, z + 1, '#ffffff');
  fill(world, x - 1, 3, z - 1, x + 1, 3, z + 1, '#d93a3a');
  fill(world, x - 1, 4, z - 1, x + 1, 4, z + 1, '#ffffff');
  fill(world, x - 1, 5, z - 1, x + 1, 5, z + 1, '#d93a3a');
  fill(world, x - 1, 6, z - 1, x + 1, 6, z + 1, '#ffffff');
  for (let dx = -1; dx <= 1; dx++)
    for (let dz = -1; dz <= 1; dz++)
      addTo(world, x + dx, 7, z + dz, (dx === 0 && dz === 0) ? '#ffd94a' : '#ffffff');
  fill(world, x - 1, 8, z - 1, x + 1, 8, z + 1, '#3a3a3a');
  addTo(world, x, 9, z, '#3a3a3a');
}
lighthouse(-24, -14);

// Clouds
function cloud(cx, cz) {
  fill(clouds, cx, 16, cz, cx + 4, 16, cz + 1, '#ffffff');
  fill(clouds, cx + 1, 17, cz, cx + 3, 17, cz, '#ffffff');
}
cloud(-14, -12); cloud(8, -6); cloud(-2, 10); cloud(18, 12);

// ---------- Ship ----------
for (let x = -6; x <= 6; x++) {
  const half = (x === 6) ? 0 : ((x === 5 || x === -6) ? 1 : 2);
  for (let z = -half; z <= half; z++) {
    addTo(shipVox, x, 1, z, '#4c2c1c');                 // hull bottom
    addTo(shipVox, x, 2, z, Math.abs(z) === half ? '#7a4a2a' : '#6b3f27');
    addTo(shipVox, x, 3, z, Math.abs(z) === half ? '#7a4a2a' : '#c9975a'); // deck
  }
}
// Cabin
for (let x = -5; x <= -3; x++)
  for (let y = 4; y <= 5; y++)
    for (let z = -1; z <= 1; z++)
      addTo(shipVox, x, y, z, (x === -4 && z === 1) ? '#2a4a6a' : '#f2efe8');
// Masts
for (let y = 4; y <= 12; y++) addTo(shipVox, 0, y, 0, '#5a3a26');
for (let y = 4; y <= 10; y++) addTo(shipVox, 4, y, 0, '#5a3a26');
for (let y = 4; y <= 9; y++)  addTo(shipVox, -4, y, 0, '#5a3a26');
// Main sail
for (let y = 6; y <= 11; y++) {
  const w = (y === 11) ? 1 : (y === 10 ? 2 : 3);
  for (let x = -w; x <= w; x++) {
    if (x === 0) continue;
    addTo(shipVox, x, y, 0, Math.abs(x) === w ? '#e6e6e6' : '#ffffff');
  }
}
// Fore sail
for (let y = 6; y <= 9; y++) {
  const w = (y === 9) ? 1 : 2;
  for (let dx = -w; dx <= w; dx++) {
    if (dx === 0) continue;
    addTo(shipVox, 4 + dx, y, 0, Math.abs(dx) === w ? '#e6e6e6' : '#ffffff');
  }
}
// Mizzen sail
for (let y = 5; y <= 8; y++)
  for (let dx = -1; dx <= 1; dx++) {
    if (dx === 0) continue;
    addTo(shipVox, -4 + dx, y, 0, '#ffffff');
  }
// Spars
for (let x = -3; x <= 3; x++) if (x !== 0) { addTo(shipVox, x, 12, 0, '#5a3a26'); addTo(shipVox, x, 5, 0, '#5a3a26'); }
for (let x = 2; x <= 6; x++) if (x !== 4) addTo(shipVox, x, 10, 0, '#5a3a26');
for (let x = -5; x <= -3; x++) if (x !== -4) addTo(shipVox, x, 9, 0, '#5a3a26');
// Flags, ropes, deck fittings
addTo(shipVox, 1, 13, 0, '#e13b2e'); addTo(shipVox, 2, 13, 0, '#e13b2e');
addTo(shipVox, 5, 11, 0, '#e13b2e'); addTo(shipVox, -3, 10, 0, '#d9a441');
for (let i = 1; i <= 5; i++) { addTo(shipVox, i, 12 - i, 1, '#3a2a1e'); addTo(shipVox, -i, 12 - i, 1, '#3a2a1e'); }
addTo(shipVox, 2, 4, 1, '#c99a4a'); addTo(shipVox, 3, 4, 1, '#c99a4a'); addTo(shipVox, 2, 5, 1, '#b58a5a');
addTo(shipVox, 1, 4, -1, '#8a5a2b'); addTo(shipVox, -1, 4, -1, '#8a5a2b');
addTo(shipVox, -2, 4, 0, '#3a2a1e'); addTo(shipVox, -2, 5, 0, '#3a2a1e');
addTo(shipVox, 5, 4, 0, '#d9a441'); addTo(shipVox, -6, 4, 0, '#ffd94a');

// ---------- Build InstancedMesh voxel sets ----------
function voxelMesh(voxels) {
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshLambertMaterial({ color: 0xffffff }),
    voxels.length
  );
  const dummy = new THREE.Object3D();
  voxels.forEach((v, i) => {
    dummy.position.set(v.x, v.y, v.z);
    dummy.rotation.set(0, 0, 0);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, new THREE.Color(v.c));
  });
  mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

// ---------- Scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x87ceeb, 60, 120);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.AmbientLight(0xffffff, 0.7));
scene.add(new THREE.HemisphereLight(0x87ceeb, 0x4a8f3d, 0.45));
const sun = new THREE.DirectionalLight(0xffffff, 1.4);
sun.position.set(20, 30, 12);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -35; sun.shadow.camera.right = 35;
sun.shadow.camera.top = 35; sun.shadow.camera.bottom = -35;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 80;
scene.add(sun);

const worldMesh = voxelMesh(world);
const shipMesh = voxelMesh(shipVox);
const cloudMesh = voxelMesh(clouds);
scene.add(worldMesh, shipMesh, cloudMesh);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(18, 14, 18);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, -4);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 8;
controls.maxDistance = 80;
controls.maxPolarAngle = Math.PI * 0.48;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.addEventListener('start', () => { controls.autoRotate = false; });

document.getElementById('resetView').addEventListener('click', () => {
  camera.position.set(18, 14, 18);
  controls.target.set(0, 2, -4);
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- Animation (gentle bobbing / drifting clouds) ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipMesh.position.y = Math.sin(t * 1.3) * 0.07;
  shipMesh.rotation.z = Math.sin(t * 0.9) * 0.012;
  shipMesh.rotation.x = Math.sin(t * 0.7 + 1) * 0.01;
  cloudMesh.position.x = Math.sin(t * 0.1) * 1.2;
  cloudMesh.position.z = Math.cos(t * 0.08) * 0.6;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```