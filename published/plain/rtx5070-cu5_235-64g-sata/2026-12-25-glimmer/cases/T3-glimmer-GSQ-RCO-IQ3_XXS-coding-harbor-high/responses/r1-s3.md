```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  body { margin:0; overflow:hidden; background:#87ceeb; font-family:Arial, Helvetica, sans-serif; }
  canvas { display:block; }
  .panel {
    position:absolute; top:18px; left:18px; z-index:10;
    background:rgba(255,255,255,.82); backdrop-filter:blur(8px);
    border:1px solid rgba(0,0,0,.15); border-radius:14px;
    padding:14px 18px; max-width:340px; box-shadow:0 8px 30px rgba(0,0,0,.18);
  }
  .panel h1 { margin:0 0 6px; font-size:22px; }
  .panel p { margin:0; font-size:14px; line-height:1.45; color:#243b55; }
  .controls {
    position:absolute; bottom:20px; left:50%; transform:translateX(-50%); z-index:10;
    display:flex; gap:8px; flex-wrap:wrap; justify-content:center;
  }
  button {
    padding:10px 14px; border:1px solid rgba(0,0,0,.18); border-radius:999px;
    background:rgba(255,255,255,.9); cursor:pointer; font-weight:700;
    box-shadow:0 4px 14px rgba(0,0,0,.15);
  }
  button:hover { background:#fff3b0; }
  .hint {
    position:absolute; bottom:20px; right:18px; z-index:10; color:#fff;
    text-shadow:0 2px 6px rgba(0,0,0,.6); font-size:13px; text-align:right;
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
  <p>Voxel harbor with a bobbing sailing ship, white sails, wooden dock, houses, a striped lighthouse, trees and drifting clouds.</p>
</div>

<div class="controls">
  <button id="btnHarbor">Harbor View</button>
  <button id="btnShip">Ship Close-Up</button>
  <button id="btnAerial">Aerial</button>
  <button id="btnLighthouse">Lighthouse</button>
  <button id="btnDay">🌙 Night</button>
  <button id="btnRotate">⟳ Auto-Rotate</button>
</div>

<div class="hint">Drag to orbit<br>Scroll to zoom<br>Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- helpers ---------- */
function rnd(x, y, z) {
  const v = Math.sin(x * 12.9898 + y * 78.233 + z * 37.719) * 43758.5453;
  return v - Math.floor(v);
}
function add(arr, x, y, z, color) { arr.push([x, y, z, color]); }
function addBox(arr, x1, y1, z1, x2, y2, z2, color) {
  for (let x = x1; x <= x2; x++)
    for (let y = y1; y <= y2; y++)
      for (let z = z1; z <= z2; z++) add(arr, x, y, z, color);
}

const staticVoxels = [];
const shipVoxels = [];
const cloudVoxels = [];

/* ---------- water ---------- */
for (let x = -28; x <= 15; x++) {
  for (let z = -28; z <= 28; z++) {
    if (x >= 7 && x <= 19 && z >= -4 && z <= 4) continue; // dock
    const r = rnd(x, 0, z);
    add(staticVoxels, x, 0, z,
      r < 0.33 ? '#2b6cb0' : r < 0.66 ? '#2f7dbe' : '#1f5d9e');
    if (r > 0.94) add(staticVoxels, x, 1, z, '#7ec8e3'); // wave crest
  }
}

/* foam around the ship (ship is offset -2 in X) */
for (let x = -11; x <= 7; x++) {
  for (let z = -3; z <= 3; z++) {
    if (x === -11 || x === 7 || z === -3 || z === 3)
      add(staticVoxels, x, 1, z, '#ffffff');
  }
}

/* ---------- beach & land ---------- */
for (let z = -28; z <= 28; z++) {
  add(staticVoxels, 16, 1, z, rnd(16, 1, z) > .5 ? '#e6d189' : '#d9c27a');
  add(staticVoxels, 17, 1, z, '#e6d189');
}
for (let x = 18; x <= 32; x++) {
  for (let z = -28; z <= 28; z++) {
    if (x === 23) add(staticVoxels, x, 1, z, '#9c7a4a'); // path
    else {
      const r = rnd(x, 1, z);
      add(staticVoxels, x, 1, z,
        r < .33 ? '#4caf50' : r < .66 ? '#388e3c' : '#66bb6a');
    }
  }
}

/* ---------- dock / pier ---------- */
for (let x = 7; x <= 19; x++) {
  for (let z = -4; z <= 4; z++) {
    add(staticVoxels, x, 1, z, ((x + z) % 2 === 0) ? '#8b5a2b' : '#79553a');
    if ((z === -4 || z === 4) && x % 3 === 1) add(staticVoxels, x, 2, z, '#5d4037');
  }
}
add(staticVoxels, 7, 2, -4, '#e53935'); add(staticVoxels, 7, 2, 4, '#e53935');
add(staticVoxels, 19, 2, -4, '#e53935'); add(staticVoxels, 19, 2, 4, '#e53935');

function crate(x, z, h) {
  for (let i = 0; i < h; i++)
    add(staticVoxels, x, 2 + i, z, i % 2 ? '#a67c2e' : '#8d6e63');
}
crate(11, -2, 2); crate(12, -2, 1); crate(13, 2, 2); crate(14, 2, 1);
crate(11, 3, 1); crate(16, -3, 2); crate(16, 3, 1);

function barrel(x, z) {
  add(staticVoxels, x, 2, z, '#7a4a2a');
  add(staticVoxels, x, 3, z, '#5d4037');
}
barrel(9, 2); barrel(9, -3); barrel(17, 1);

function lamp(x, z) {
  add(staticVoxels, x, 2, z, '#263238');
  add(staticVoxels, x, 3, z, '#ffdf6b');
}
lamp(10, -4); lamp(16, 4); lamp(19, -8); lamp(19, 12); lamp(25, 0);

/* ---------- houses ---------- */
function house(x0, z0, w, d, wall, roof) {
  const doorZ = Math.floor(z0 + d / 2);
  for (let x = x0; x < x0 + w; x++) {
    for (let z = z0; z < z0 + d; z++) {
      if (!(x === x0 || x === x0 + w - 1 || z === z0 || z === z0 + d - 1)) continue;
      for (let y = 2; y <= 4; y++) {
        if (x === x0 && z === doorZ && y <= 3) add(staticVoxels, x, y, z, '#5d4037');
        else if (x === x0 && y === 3 && (z === z0 + 1 || z === z0 + d - 2))
          add(staticVoxels, x, y, z, '#ffca28');
        else add(staticVoxels, x, y, z, wall);
      }
    }
  }
  addBox(staticVoxels, x0, 5, z0, x0 + w - 1, 5, z0 + d - 1, roof);
  addBox(staticVoxels, x0 + 1, 6, z0 + 1, x0 + w - 2, 6, z0 + d - 2, roof);
  if (w > 4 && d > 4) addBox(staticVoxels, x0 + 2, 7, z0 + 2, x0 + w - 3, 7, z0 + d - 3, roof);
  add(staticVoxels, x0 + 1, 7, z0 + 1, '#9e9e9e');
  add(staticVoxels, x0 + 1, 8, z0 + 1, '#9e9e9e');
}
house(20, -20, 6, 5, '#f5f5f5', '#b71c1c');
house(26, -12, 5, 5, '#ffe0b2', '#795548');
house(20,  6, 6, 5, '#90caf9', '#4e342e');
house(27, 12, 5, 5, '#fff59d', '#8d6e63');
house(21, 20, 6, 5, '#e1bee7', '#6d4c41');

/* ---------- lighthouse ---------- */
for (let y = 2; y <= 9; y++) {
  const c = (y % 4 < 2) ? '#ffffff' : '#e53935';
  for (let dx = 27; dx <= 29; dx++)
    for (let dz = -26; dz <= -24; dz++) add(staticVoxels, dx, y, dz, c);
}
addBox(staticVoxels, 27, 10, -26, 29, 10, -24, '#ffca28');
add(staticVoxels, 28, 11, -26, '#e53935');
add(staticVoxels, 28, 11, -25, '#e53935');
add(staticVoxels, 28, 11, -24, '#e53935');
add(staticVoxels, 27, 11, -25, '#e53935');
add(staticVoxels, 29, 11, -25, '#e53935');
add(staticVoxels, 28, 12, -25, '#4e342e');

/* ---------- trees ---------- */
function tree(x, z) {
  add(staticVoxels, x, 2, z, '#6d4c2f');
  add(staticVoxels, x, 3, z, '#6d4c2f');
  add(staticVoxels, x, 4, z, '#6d4c2f');
  for (let y = 5; y <= 6; y++)
    for (let dx = -1; dx <= 1; dx++)
      for (let dz = -1; dz <= 1; dz++)
        add(staticVoxels, x + dx, y, z + dz,
          rnd(x + dx, y, z + dz) > .5 ? '#2e7d32' : '#43a047');
  for (let dx = -1; dx <= 1; dx++)
    for (let dz = -1; dz <= 1; dz++) add(staticVoxels, x + dx, 7, z + dz, '#388e3c');
  add(staticVoxels, x, 8, z, '#43a047');
}
tree(20, -22); tree(28, 6); tree(19, 20); tree(30, 22); tree(24, -26); tree(31, -6);

/* ---------- clouds ---------- */
function cloud(cx, cz, cy) {
  for (let dx = -3; dx <= 3; dx++) {
    for (let dz = -1; dz <= 2; dz++) {
      if ((dx === -3 || dx === 3) && (dz === -1 || dz === 2)) continue;
      add(cloudVoxels, cx + dx, cy, cz + dz, '#ffffff');
      if (dx >= -2 && dx <= 2) add(cloudVoxels, cx + dx, cy + 1, cz + dz, '#e3f2fd');
    }
  }
}
cloud(-18, -12, 14); cloud(8, 12, 15); cloud(22, -8, 14);
cloud(-8, 18, 16); cloud(12, -20, 15);

/* ---------- ship ---------- */
// lower hull
for (let x = -8; x <= 8; x++) {
  const half = (x === -8) ? 0 : (x === -7 || x === 7 || x === 8) ? 1 : 2;
  for (let z = -half; z <= half; z++) {
    add(shipVoxels, x, 0, z, '#4e342e');
    add(shipVoxels, x, 1, z, (z === half || z === -half) ? '#b71c1c' : '#6d4c41');
  }
}
// upper hull + gold trim
for (let x = -7; x <= 7; x++) {
  const half = (x === -7 || x === 7) ? 1 : 2;
  for (let z = -half; z <= half; z++)
    add(shipVoxels, x, 2, z, Math.abs(z) === 2 ? '#ffca28' : '#5d4037');
}
// deck + rails
for (let x = -7; x <= 7; x++) {
  for (let z = -1; z <= 1; z++)
    add(shipVoxels, x, 3, z, ((x + z) % 2 === 0) ? '#c89b6d' : '#bb8a5a');
  if (x >= -6 && x <= 6) {
    add(shipVoxels, x, 3, 2, '#5d4037');
    add(shipVoxels, x, 3, -2, '#5d4037');
  }
}
add(shipVoxels, -9, 3, 0, '#ffca28');
add(shipVoxels, -9, 4, 0, '#ffca28');
add(shipVoxels, -8, 4, 0, '#ffca28');

// stern cabin
for (let x = 5; x <= 8; x++) {
  for (let z = -1; z <= 1; z++) {
    for (let y = 4; y <= 5; y++) {
      const win = (z === 1 || z === -1) && y === 4 && (x === 6 || x === 7);
      add(shipVoxels, x, y, z, win ? '#ffca28' : '#f5f5f5');
    }
  }
}
addBox(shipVoxels, 5, 6, -1, 8, 6, 1, '#4e342e');
addBox(shipVoxels, 6, 7, 0, 7, 7, 0, '#4e342e');
add(shipVoxels, 8, 7, 0, '#ffca28');

// masts, yards, sails
for (let y = 4; y <= 12; y++) add(shipVoxels, -4, y, 0, '#4a2f22');
for (let y = 4; y <= 11; y++) add(shipVoxels, 3, y, 0, '#4a2f22');

addBox(shipVoxels, -7, 11, 1, -1, 11, 1, '#3e2723');
addBox(shipVoxels, -7, 5, 1, -1, 5, 1, '#3e2723');
addBox(shipVoxels, 0, 10, 1, 6, 10, 1, '#3e2723');
addBox(shipVoxels, 0, 5, 1, 6, 5, 1, '#3e2723');

function sailRow(y, x1, x2) {
  for (let x = x1; x <= x2; x++)
    add(shipVoxels, x, y, 1, rnd(x, y, 1) > .3 ? '#ffffff' : '#eceff1');
}
sailRow(6, -6, -2); sailRow(7, -6, -2); sailRow(8, -6, -2);
sailRow(9, -6, -3); sailRow(10, -5, -3);
sailRow(6, 1, 5); sailRow(7, 1, 5); sailRow(8, 2, 4); sailRow(9, 2, 4);
sailRow(11, 2, 4);

// flags
add(shipVoxels, -4, 13, 0, '#4a2f22');
addBox(shipVoxels, -5, 13, 1, -3, 13, 1, '#e53935');
add(shipVoxels, 3, 12, 0, '#4a2f22');
addBox(shipVoxels, 2, 12, 1, 4, 12, 1, '#ffffff');

// cannons, crew
for (const x of [-2, 0, 2]) {
  add(shipVoxels, x, 4, 2, '#212121');
  add(shipVoxels, x, 4, -2, '#212121');
}
function crew(x, z, body) {
  add(shipVoxels, x, 4, z, body);
  add(shipVoxels, x, 5, z, '#ffccbc');
}
crew(-1, 0, '#1976d2'); crew(2, -1, '#e53935'); crew(-6, 0, '#43a047');

// rigging
add(shipVoxels, -5, 10, 0, '#263238');
add(shipVoxels, -6, 8, 0, '#263238');
add(shipVoxels, -7, 6, 0, '#263238');
add(shipVoxels, -8, 4, 0, '#263238');
for (const p of [[-3,12],[-2,12],[-1,11],[0,11],[1,11],[2,11],
                 [4,10],[5,9],[6,8],[7,7],[8,6]]) add(shipVoxels, p[0], p[1], 0, '#263238');

/* ---------- build voxel meshes ---------- */
function makeVoxelMesh(voxels) {
  const geo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0.05 });
  const mesh = new THREE.InstancedMesh(geo, mat, voxels.length);
  const m = new THREE.Matrix4();
  const col = new THREE.Color();
  voxels.forEach((v, i) => {
    m.makeTranslation(v[0], v[1], v[2]);
    mesh.setMatrixAt(i, m);
    mesh.setColorAt(i, col.set(v[3]));
  });
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

/* ---------- scene ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color('#87ceeb');
scene.fog = new THREE.Fog('#87ceeb', 60, 120);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 200);
camera.position.set(28, 18, 30);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = Math.PI * 0.49;
controls.minDistance = 8;
controls.maxDistance = 90;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.5;

const hemi = new THREE.HemisphereLight('#ffffff', '#4455aa', 0.7);
scene.add(hemi);

const sun = new THREE.DirectionalLight('#fff3c4', 1.3);
sun.position.set(30, 42, 20);
sun.castShadow = true;
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
sun.shadow.mapSize.set(2048, 2048);
scene.add(sun);

scene.add(makeVoxelMesh(staticVoxels));

const shipGroup = new THREE.Group();
shipGroup.position.set(-2, 0.5, 0);
shipGroup.add(makeVoxelMesh(shipVoxels));
scene.add(shipGroup);

const cloudGroup = new THREE.Group();
cloudGroup.add(makeVoxelMesh(cloudVoxels));
scene.add(cloudGroup);

/* ---------- UI ---------- */
let isNight = false;
function setView(pos, target) {
  camera.position.set(...pos);
  controls.target.set(...target);
  controls.update();
}
document.getElementById('btnHarbor').onclick = () => setView([28, 18, 30], [0, 3, 0]);
document.getElementById('btnShip').onclick   = () => setView([-14, 6, 12], [-2, 5, 0]);
document.getElementById('btnAerial').onclick  = () => setView([0, 40, 1], [0, 0, 0]);
document.getElementById('btnLighthouse').onclick = () => setView([24, 8, -16], [28, 6, -25]);

document.getElementById('btnDay').onclick = function () {
  isNight = !isNight;
  this.textContent = isNight ? '☀️ Day' : '🌙 Night';
  sun.intensity = isNight ? 0.25 : 1.3;
  hemi.intensity = isNight ? 0.2 : 0.7;
  scene.background.set(isNight ? '#0b1026' : '#87ceeb');
  scene.fog.color.set(isNight ? '#0b1026' : '#87ceeb');
};
document.getElementById('btnRotate').onclick = function () {
  controls.autoRotate = !controls.autoRotate;
  this.textContent = controls.autoRotate ? '⟳ Auto-Rotate: On' : '⟳ Auto-Rotate: Off';
};

/* ---------- animation ---------- */
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = 0.5 + Math.sin(t * 0.9) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 0.7) * 0.015;
  shipGroup.rotation.x = Math.cos(t * 0.6) * 0.012;
  cloudGroup.position.x = Math.sin(t * 0.15) * 1.5;
  cloudGroup.position.y = Math.sin(t * 0.2) * 0.3;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```