Paste this into a single HTML file and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor - Sailing Ship</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; font-family: system-ui, sans-serif; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 14px; left: 14px; padding: 12px 16px;
    background: rgba(0,0,0,.55); color: white; border-radius: 10px;
    pointer-events: none;
  }
  .panel h1 { margin: 0; font-size: 22px; }
  .panel p { margin: 6px 0 0; font-size: 13px; opacity: .9; }
  .controls {
    position: absolute; top: 14px; right: 14px; display: flex; gap: 8px;
  }
  .controls button {
    padding: 8px 12px; border: 0; border-radius: 8px; cursor: pointer;
    background: rgba(255,255,255,.9); font-weight: 600;
  }
  .hint {
    position: absolute; bottom: 12px; left: 50%; transform: translateX(-50%);
    padding: 8px 14px; background: rgba(0,0,0,.55); color: white;
    border-radius: 8px; font-size: 13px; pointer-events: none;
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
  <h1>Voxel Harbor</h1>
  <p>A sailing ship calling at a harbor</p>
</div>
<div class="controls">
  <button id="rotateBtn">Pause Rotation</button>
  <button id="resetBtn">Reset View</button>
</div>
<div class="hint">Drag mouse to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / Scene ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c5e8);
scene.fog = new THREE.Fog(0xa8d8f0, 45, 120);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(18, 14, 24);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 5;
controls.maxDistance = 70;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;

// Lights
scene.add(new THREE.HemisphereLight(0xffffff, 0x88aaff, 0.9));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(20, 30, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
scene.add(sun);
const beaconLight = new THREE.PointLight(0xffdd33, 30, 25, 1.5);
beaconLight.position.set(-14, 7, -14);
scene.add(beaconLight);

// ---------- Voxel helper ----------
function buildInstanced(voxels) {
  const byColor = new Map();
  for (const v of voxels) {
    if (!byColor.has(v.c)) byColor.set(v.c, []);
    byColor.get(v.c).push(v);
  }
  const group = new THREE.Group();
  const geo = new THREE.BoxGeometry(1, 1, 1);
  for (const [color, list] of byColor) {
    const mat = new THREE.MeshLambertMaterial({ color });
    const mesh = new THREE.InstancedMesh(geo, mat, list.length);
    const m = new THREE.Matrix4();
    list.forEach((v, i) => {
      m.makeTranslation(v.x, v.y, v.z);
      mesh.setMatrixAt(i, m);
    });
    mesh.instanceMatrix.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  }
  return group;
}

// ---------- World ----------
const world = [];
const W = (x, y, z, c) => world.push({ x, y, z, c });

// Ground (land) + Water
for (let x = -18; x <= 18; x++) {
  for (let z = -18; z <= 18; z++) {
    if (z <= -1) {
      // Land
      if (x >= -2 && x <= 2) W(x, 0, z, '#8a8a8a'); // road
      else if (z >= -2) W(x, 0, z, '#d9c9a3'); // beach
      else {
        const r = Math.random();
        W(x, 0, z, r < 0.15 ? '#5aa84a' : r < 0.45 ? '#4a9a3f' : '#3e8a35');
      }
    } else {
      // Water
      const r = Math.random();
      if (r < 0.08) W(x, 0, z, '#cfeaf6'); // foam
      else if (r < 0.45) W(x, 0, z, '#1e90d0');
      else W(x, 0, z, '#1680c0');
    }
  }
}

// Dock / pier
for (let x = -4; x <= 4; x++) {
  for (let z = 0; z <= 10; z++) {
    W(x, 1, z, Math.random() < 0.5 ? '#8b5a2b' : '#7a4e26');
  }
}
for (let z = 0; z <= 10; z += 2) {
  W(-4, 0, z, '#4a3a22'); W(4, 0, z, '#4a3a22');
}
for (const z of [3, 7]) {
  W(-4, 2, z, '#3a2a1a'); W(-4, 3, z, '#ffd94d');
  W(4, 2, z, '#3a2a1a');  W(4, 3, z, '#ffd94d');
}
// Crates & barrels on dock
for (let x = -2; x <= -1; x++) for (let z = 4; z <= 5; z++) {
  W(x, 2, z, '#a67c3a'); W(x, 3, z, '#8a6a2e');
}
for (let x = 2; x <= 3; x++) for (let z = 2; z <= 3; z++) {
  W(x, 2, z, '#e67e22'); W(x, 3, z, '#c95a12');
}

// Lighthouse
for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
  for (let y = 1; y <= 5; y++) W(-14 + dx, y, -14 + dz, y % 2 ? '#f2f2f2' : '#c0392b');
}
for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) W(-14 + dx, 6, -14 + dz, '#222222');

// Houses
function house(cx, cz) {
  for (let dx = -1; dx <= 2; dx++) for (let dz = -1; dz <= 2; dz++) {
    W(cx + dx, 1, cz + dz, '#f2e8d5');
    W(cx + dx, 2, cz + dz, '#f2e8d5');
  }
  W(cx, 1, cz + 2, '#ffd94d'); W(cx + 2, 1, cz + 2, '#ffd94d');
  W(cx, 2, cz + 2, '#4a3a22');
  for (let dx = -1; dx <= 2; dx++) for (let dz = -1; dz <= 2; dz++) W(cx + dx, 3, cz + dz, '#b0402a');
  for (let dx = 0; dx <= 1; dx++) for (let dz = 0; dz <= 1; dz++) W(cx + dx, 4, cz + dz, '#b0402a');
  W(cx, 5, cz, '#8a3020'); W(cx + 1, 5, cz, '#8a3020');
}
house(11, -8); house(-11, -8); house(13, -14); house(-9, -15);

// Trees
function tree(x, z) {
  W(x, 1, z, '#5e3a1a'); W(x, 2, z, '#5e3a1a');
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
    if (Math.random() < 0.85) W(x + dx, 3, z + dz, Math.random() < 0.5 ? '#2e7d2e' : '#3a9a3a');
  }
  W(x, 4, z, '#2e7d2e'); W(x - 1, 4, z, '#3a9a3a'); W(x + 1, 4, z, '#3a9a3a');
  W(x, 5, z, '#2e7d2e');
}
tree(-6, -10); tree(6, -12); tree(15, -6); tree(-17, -6); tree(8, -5);

// Rocks on shore
for (const [x, z] of [[-7, -1], [3, -1], [9, -1], [-13, -1]]) W(x, 1, z, '#9a9a9a');

// Small boat
for (let x = 8; x <= 11; x++) for (let z = 6; z <= 8; z++) {
  W(x, 1, z, '#8a2e2e'); W(x, 2, z, '#d9b98a');
}
W(10, 3, 7, '#3a2a1a'); W(10, 4, 7, '#3a2a1a'); W(10, 5, 7, '#3a2a1a');
W(9, 4, 8, '#ffffff'); W(10, 4, 8, '#ffffff');
W(9, 5, 8, '#ffffff'); W(10, 5, 8, '#ffffff');

// Clouds
for (const [cx, cy, cz] of [[-10, 12, -6], [8, 13, 4], [0, 12, 12], [14, 12, -10]]) {
  for (let dx = -2; dx <= 2; dx++) for (let dz = -1; dz <= 1; dz++) {
    if (Math.random() < 0.8) W(cx + dx, cy, cz + dz, '#ffffff');
  }
  W(cx, cy + 1, cz, '#ffffff');
}

// ---------- Ship ----------
const shipVoxels = [];
const S = (x, y, z, c) => shipVoxels.push({ x, y, z, c });

// Hull
for (let x = -6; x <= 6; x++) {
  const half = Math.abs(x) <= 4 ? 3 : Math.abs(x) === 5 ? 2 : 1;
  for (let z = -half; z <= half; z++) {
    S(x, 0, z, '#5e3a1a');
    S(x, 1, z, Math.abs(z) === half ? '#8a2e2e' : '#6b4a2a');
    S(x, 2, z, Math.abs(z) === half ? '#8a5a2a' : '#d9b98a');
  }
}
S(6, 1, 0, '#e6b800'); S(6, 2, 0, '#e6b800'); // gold bow
S(-6, 1, 0, '#e6b800'); S(-6, 2, 0, '#e6b800'); // gold stern

// Stern cabin
for (let x = -5; x <= -3; x++) for (let z = -1; z <= 1; z++) {
  S(x, 3, z, '#f2f2f2'); S(x, 4, z, '#f2f2f2');
}
S(-4, 3, 1, '#ffd94d'); S(-4, 4, 1, '#ffd94d');
for (let x = -5; x <= -3; x++) for (let z = -1; z <= 1; z++) S(x, 5, z, '#b0402a');

// Cannons
for (const x of [-2, 0, 2]) { S(x, 3, 3, '#222222'); S(x, 3, -3, '#222222'); }

// Masts
for (const [x, top] of [[-4, 8], [0, 10], [4, 8]]) {
  for (let y = 3; y <= top; y++) S(x, y, 0, '#3a2a1a');
}
// Main sail
for (let x = -3; x <= 3; x++) for (let y = 4; y <= 9; y++) {
  S(x, y, 1, y === 4 ? '#c0392b' : '#ffffff');
}
// Side sails
for (let x = -6; x <= -2; x++) for (let y = 4; y <= 7; y++) S(x, y, 1, y === 4 ? '#c0392b' : '#ffffff');
for (let x = 2; x <= 6; x++) for (let y = 4; y <= 7; y++) S(x, y, 1, y === 4 ? '#c0392b' : '#ffffff');
// Flag on main mast
S(1, 10, 0, '#c0392b'); S(2, 10, 0, '#c0392b'); S(3, 10, 0, '#c0392b');

scene.add(buildInstanced(world));

const ship = buildInstanced(shipVoxels);
ship.position.set(0, 1.2, 8);
scene.add(ship);

// Animated lighthouse beacon
const beacon = new THREE.Mesh(
  new THREE.BoxGeometry(1.3, 1.3, 1.3),
  new THREE.MeshStandardMaterial({ color: 0xffdd33, emissive: 0xffcc00, emissiveIntensity: 1.2 })
);
beacon.position.set(-14, 7, -14);
scene.add(beacon);

// ---------- UI ----------
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = controls.autoRotate ? 'Pause Rotation' : 'Resume Rotation';
});
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(18, 14, 24);
  controls.target.set(0, 2, 2);
});

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate() {
  const t = clock.getElapsedTime();
  // Gentle bobbing
  ship.position.y = 1.2 + Math.sin(t * 1.3) * 0.12;
  ship.rotation.z = Math.sin(t * 1.3) * 0.02;
  ship.rotation.x = Math.cos(t * 1.1) * 0.015;
  // Pulsing beacon
  const s = 1 + Math.sin(t * 3) * 0.15;
  beacon.scale.set(s, s, s);
  beaconLight.intensity = 25 + Math.sin(t * 3) * 10;

  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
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