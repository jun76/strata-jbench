```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbour — Sailing Ship</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; overflow: hidden; font-family: Inter, system-ui, -apple-system, sans-serif; background: #8fd6f2; }
  #app { width: 100vw; height: 100vh; display: block; }
  .panel {
    position: absolute; top: 18px; left: 18px; z-index: 10;
    background: rgba(255,255,255,.78); backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,.7); border-radius: 16px;
    padding: 14px 18px; max-width: 360px; box-shadow: 0 10px 30px rgba(0,0,0,.15);
  }
  .panel h1 { margin: 0; font-size: 24px; letter-spacing: -.02em; }
  .panel p { margin: 6px 0 0; font-size: 13px; line-height: 1.45; color: #334155; }
  .controls {
    position: absolute; top: 18px; right: 18px; z-index: 10;
    display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end;
  }
  button {
    border: 1px solid rgba(255,255,255,.8); background: rgba(255,255,255,.85);
    border-radius: 999px; padding: 9px 14px; font-weight: 700; font-size: 13px;
    cursor: pointer; box-shadow: 0 6px 18px rgba(0,0,0,.12); transition: .15s;
  }
  button:hover { transform: translateY(-1px); background: #fff; }
  button.active { background: #0ea5e9; color: white; }
  .hint {
    position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%);
    z-index: 10; background: rgba(15,23,42,.55); color: white;
    padding: 9px 16px; border-radius: 999px; font-size: 13px; white-space: nowrap;
    backdrop-filter: blur(8px);
  }
  @media (max-width: 640px) {
    .panel { max-width: calc(100vw - 36px); padding: 12px 14px; }
    .panel h1 { font-size: 20px; }
    .controls { top: auto; bottom: 62px; right: 12px; }
    .hint { font-size: 11px; }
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
<canvas id="app"></canvas>

<div class="panel">
  <h1>⛵ Voxel Harbour</h1>
  <p>A sailing ship calling at a harbour — built entirely from voxels in Three.js. Drag to explore the pier, lighthouse, town, and bobbing ship.</p>
</div>

<div class="controls">
  <button id="resetBtn">Reset View</button>
  <button id="rotateBtn">Auto-Rotate</button>
  <button id="modeBtn">🌙 Night</button>
</div>

<div class="hint">Drag: orbit &nbsp;•&nbsp; Scroll: zoom &nbsp;•&nbsp; Right-drag: pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene ---------- */
const canvas = document.getElementById('app');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;

const scene = new THREE.Scene();
scene.background = new THREE.Color('#8fd6f2');
scene.fog = new THREE.Fog('#8fd6f2', 90, 190);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(38, 27, 44);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(-2, 9, 5);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 12;
controls.maxDistance = 130;
controls.maxPolarAngle = Math.PI * 0.495;
controls.autoRotateSpeed = 0.8;

/* ---------- Lights ---------- */
const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x5a7a4a, 0.85);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2d0, 1.35);
sun.position.set(30, 55, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -70;
sun.shadow.camera.right = 70;
sun.shadow.camera.top = 70;
sun.shadow.camera.bottom = -70;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 160;
scene.add(sun);

const lighthouseLight = new THREE.PointLight(0xffd970, 0, 30);
lighthouseLight.position.set(-44, 12, -22);
scene.add(lighthouseLight);

/* ---------- Voxel helpers ---------- */
const staticVoxels = [];
const shipVoxels = [];
const cloudVoxels = [];

function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }

function add(arr, x, y, z, hex, jitter = 0.04) {
  const c = new THREE.Color(hex);
  if (jitter) c.offsetHSL(0, 0, (Math.random() - 0.5) * jitter);
  arr.push({ x, y, z, c });
}

function box(arr, x1, y1, z1, x2, y2, z2, hex, jitter = 0.04) {
  for (let x = x1; x <= x2; x++)
    for (let y = y1; y <= y2; y++)
      for (let z = z1; z <= z2; z++)
        add(arr, x, y, z, hex, jitter);
}

function line(arr, x1, y1, z1, x2, y2, z2, hex) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
  if (steps === 0) { add(arr, x1, y1, z1, hex, 0); return; }
  for (let i = 0; i <= steps; i++) {
    add(arr,
      Math.round(x1 + (x2 - x1) * i / steps),
      Math.round(y1 + (y2 - y1) * i / steps),
      Math.round(z1 + (z2 - z1) * i / steps),
      hex, 0.02);
  }
}

function blob(arr, cx, cy, cz, r, hex) {
  for (let dx = -r; dx <= r; dx++)
    for (let dy = -r; dy <= r; dy++)
      for (let dz = -r; dz <= r; dz++)
        if (dx * dx + dy * dy + dz * dz <= r * r + 0.5)
          add(arr, cx + dx, cy + dy, cz + dz, hex, 0.06);
}

function sail(arr, bottomLeft, bottomRight, topLeft, topRight, yBottom, yTop) {
  for (let y = yBottom; y <= yTop; y++) {
    const t = (y - yBottom) / (yTop - yBottom);
    const left = Math.round(bottomLeft + (topLeft - bottomLeft) * t);
    const right = Math.round(bottomRight + (topRight - bottomRight) * t);
    for (let x = left; x <= right; x++) {
      const col = (x % 3 === 0 || y % 3 === 0) ? '#e6e3d8' : '#faf6e8';
      add(arr, x, y, 14, col, 0.015);
    }
  }
}

/* ---------- Ground, water, quay ---------- */
for (let x = -50; x <= -20; x++) {
  for (let z = -30; z <= 30; z++) {
    if (x === -18 || x === -19) add(staticVoxels, x, 0, z, '#c9b98a', 0.05);
    else add(staticVoxels, x, 0, z, pick(['#5daa4d', '#4f9e47', '#6bb954', '#579b42']), 0.05);
  }
}
box(staticVoxels, -20, 1, -30, -17, 1, 30, '#8e939e', 0.05); // quay platform
for (let z = -30; z <= 30; z++) {
  if (z < -2 || z > 2) add(staticVoxels, -17, 2, z, '#6f757e', 0.03); // parapet
}

for (let x = -17; x <= 50; x++) {
  for (let z = -30; z <= 30; z++) {
    add(staticVoxels, x, 0, z, pick(['#2d7dc6', '#2a74b8', '#3a8fd1', '#357bbd']), 0.04);
    if (Math.random() < 0.04) add(staticVoxels, x, 1, z, '#8ec8ee', 0.03); // foam sparkles
  }
}

/* ---------- Pier ---------- */
box(staticVoxels, -17, 1, -2, 8, 1, 2, '#7a5230', 0.06);
[-16, -12, -8, -4, 0, 4, 8].forEach(x => {
  add(staticVoxels, x, 2, -2, '#4a301c', 0.02);
  add(staticVoxels, x, 2, 2, '#4a301c', 0.02);
});
function lampPost(x, z) {
  box(staticVoxels, x, 2, z, x, 4, z, '#2e2e2e', 0.01);
  add(staticVoxels, x, 5, z, '#ffd970', 0.01);
}
lampPost(-16, -2); lampPost(-16, 2);
lampPost(-6, -2);  lampPost(-6, 2);
lampPost(4, -2);   lampPost(4, 2);
add(staticVoxels, 0, 2, 0, '#a67c44', 0.03);
add(staticVoxels, 6, 2, 1, '#6a3d22', 0.03);
add(staticVoxels, -12, 2, 0, '#a67c44', 0.03);

/* Mooring ropes: pier -> ship */
line(staticVoxels, 2, 2, 2, 2, 2, 12, '#3a2e22');
line(staticVoxels, -8, 2, 2, -8, 2, 12, '#3a2e22');
line(staticVoxels, 10, 2, 2, 10, 2, 12, '#3a2e22');

/* ---------- Houses ---------- */
function house(bx, bz, w, d, h, wall, roof) {
  box(staticVoxels, bx, 1, bz, bx + w - 1, h, bz + d - 1, wall, 0.03);
  let x1 = bx, z1 = bz, x2 = bx + w - 1, z2 = bz + d - 1, ry = h + 1;
  while (x2 >= x1 && z2 >= z1) {
    box(staticVoxels, x1, ry, z1, x2, ry, z2, roof, 0.03);
    x1++; z1++; x2--; z2--; ry++;
  }
  for (let wy = 2; wy <= h - 1; wy += 2)
    for (let zz = bz + 1; zz < bz + d - 1; zz += 2)
      add(staticVoxels, bx + w - 1, wy, zz, '#ffd970', 0.02);
  for (let wx = bx + 1; wx < bx + w - 1; wx += 2)
    add(staticVoxels, wx, 2, bz, '#ffd970', 0.02);
  add(staticVoxels, bx + w - 1, 1, bz + Math.floor(d / 2), '#4a2e1a', 0.02);
  add(staticVoxels, bx + 1, h + 2, bz + 1, '#8a4a3a', 0.02);
}
house(-38, -18, 5, 6, 5, '#f2e2b8', '#8b3a2f');
house(-38, -6, 6, 5, 6, '#b55a3f', '#6b3a2e');
house(-38, 8, 5, 6, 4, '#4f7ea8', '#3a3a4a');
house(-45, 14, 8, 10, 5, '#9a7a55', '#4a3a2a');
house(-32, -22, 4, 4, 3, '#f5f5f5', '#d93a3a');
house(-32, 18, 5, 5, 6, '#7a5a8a', '#3a2e38');

/* ---------- Lighthouse ---------- */
(function lighthouse() {
  const x1 = -45, z1 = -23;
  for (let y = 1; y <= 10; y++) {
    const col = ((y - 1) % 4 < 2) ? '#f5f5f5' : '#d93a3a';
    box(staticVoxels, x1, y, z1, x1 + 2, y, z1 + 2, col, 0.02);
  }
  box(staticVoxels, x1 - 1, 11, z1 - 1, x1 + 3, 11, z1 + 3, '#6a6a6a', 0.03);
  box(staticVoxels, x1, 12, z1, x1 + 2, 12, z1 + 2, '#ffd970', 0.01);
  box(staticVoxels, x1 - 1, 13, z1 - 1, x1 + 3, 13, z1 + 3, '#2e2e38', 0.02);
  box(staticVoxels, x1, 14, z1, x1 + 2, 14, z1 + 2, '#2e2e38', 0.02);
  add(staticVoxels, -44, 15, -22, '#2e2e38', 0.01);
  add(staticVoxels, -45, 1, -22, '#3a2a1a', 0.02);
  box(staticVoxels, -49, 1, -28, -48, 2, -26, '#4f9e47', 0.05); // hill
})();

/* ---------- Trees, crates, barrels ---------- */
function tree(x, z) {
  box(staticVoxels, x, 1, z, x, 3, z, '#5a3a20', 0.03);
  blob(staticVoxels, x, 5, z, 2, '#3d8a3a');
  blob(staticVoxels, x, 6, z, 1, '#4da34a');
}
tree(-24, -12); tree(-24, 4); tree(-24, 20);
tree(-30, -20); tree(-35, 22); tree(-28, 12);

function crateStack(x, z) {
  box(staticVoxels, x, 2, z, x + 1, 2, z + 1, '#a67c44', 0.05);
  box(staticVoxels, x, 3, z, x + 1, 3, z + 1, '#b78e52', 0.05);
  add(staticVoxels, x, 4, z, '#8a5e34', 0.03);
}
crateStack(-19, -12); crateStack(-18, 6); crateStack(-19, 16);
add(staticVoxels, -18, 2, 10, '#6a3d22', 0.03);
add(staticVoxels, -18, 2, -6, '#6a3d22', 0.03);
add(staticVoxels, -19, 2, 24, '#6a3d22', 0.03);

/* ---------- Buoys, small boat, seagulls ---------- */
[[22, 22], [-10, 26], [30, -20]].forEach(([x, z]) => {
  add(staticVoxels, x, 1, z, '#d93a3a', 0.01);
  add(staticVoxels, x, 2, z, '#f2f2f2', 0.01);
});
box(staticVoxels, 3, 1, -7, 7, 1, -6, '#5a3a22', 0.04);
for (let x = 3; x <= 7; x++) {
  add(staticVoxels, x, 2, -7, '#8a5e34', 0.02);
  add(staticVoxels, x, 2, -6, '#8a5e34', 0.02);
}
box(staticVoxels, 5, 3, -7, 5, 6, -7, '#5a3820', 0.01);
box(staticVoxels, 4, 4, -7, 6, 5, -7, '#faf6e8', 0.01);

function gull(x, y, z) {
  add(staticVoxels, x, y, z, '#ffffff', 0.01);
  add(staticVoxels, x + 1, y, z, '#ffffff', 0.01);
  add(staticVoxels, x, y + 1, z, '#ffffff', 0.01);
}
gull(15, 18, 22); gull(5, 20, -10); gull(25, 16, 5);

/* ---------- The sailing ship ---------- */
const widths = [3,4,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,4,3,2,1,1];
for (let i = 0; i < widths.length; i++) {
  const x = -12 + i;
  const w = widths[i];
  const zStart = Math.round(14 - w / 2);
  const zEnd = zStart + w - 1;
  for (let z = zStart; z <= zEnd; z++) {
    add(shipVoxels, x, 1, z, '#3d2418', 0.03);
    const edge = (z === zStart || z === zEnd);
    add(shipVoxels, x, 2, z, edge && i % 3 === 1 ? '#f7d67a' : '#5c3520', 0.03);
    add(shipVoxels, x, 3, z, edge ? '#c9973f' : '#6e4026', 0.03);
    if (w > 1) {
      const dStart = w >= 3 ? zStart + 1 : zStart;
      const dEnd = w >= 3 ? zEnd - 1 : zEnd;
      if (z >= dStart && z <= dEnd) add(shipVoxels, x, 4, z, '#d8c9a3', 0.03);
    }
  }
}
/* Bow figurehead */
add(shipVoxels, 14, 2, 14, '#d4a843', 0.01);
add(shipVoxels, 14, 3, 14, '#d4a843', 0.01);
add(shipVoxels, 15, 3, 14, '#d4a843', 0.01);

/* Stern & bow cabins */
box(shipVoxels, -12, 5, 13, -9, 6, 15, '#f2ede0', 0.02);
box(shipVoxels, -12, 7, 13, -9, 7, 15, '#6e3a2a', 0.03);
add(shipVoxels, -11, 5, 15, '#ffd970', 0.01);
add(shipVoxels, -10, 5, 15, '#ffd970', 0.01);
add(shipVoxels, -11, 5, 13, '#ffd970', 0.01);
box(shipVoxels, 10, 5, 13, 11, 5, 15, '#b88a5a', 0.03);
box(shipVoxels, 10, 6, 13, 11, 6, 15, '#7a4a2a', 0.03);
add(shipVoxels, 11, 5, 15, '#ffd970', 0.01);

/* Deck cargo */
add(shipVoxels, -8, 5, 13, '#6a3d22', 0.03);
add(shipVoxels, -8, 5, 15, '#6a3d22', 0.03);
add(shipVoxels, 2, 5, 13, '#a67c44', 0.03);
add(shipVoxels, 6, 5, 15, '#a67c44', 0.03);
add(shipVoxels, 4, 5, 13, '#6a3d22', 0.03);

/* Masts, yards, platforms */
box(shipVoxels, -5, 4, 14, -5, 24, 14, '#4a2e1a', 0.02);
box(shipVoxels, 8, 4, 14, 8, 20, 14, '#4a2e1a', 0.02);
box(shipVoxels, -10, 20, 14, 0, 20, 14, '#5a3820', 0.02);
box(shipVoxels, -9, 16, 14, -1, 16, 14, '#5a3820', 0.02);
box(shipVoxels, 4, 17, 14, 12, 17, 14, '#5a3820', 0.02);
box(shipVoxels, 5, 13, 14, 11, 13, 14, '#5a3820', 0.02);
box(shipVoxels, -6, 22, 14, -4, 22, 14, '#5a3820', 0.02);
box(shipVoxels, 7, 19, 14, 9, 19, 14, '#5a3820', 0.02);

/* Sails */
sail(shipVoxels, -10, 0, -7, -3, 8, 19);   // main
sail(shipVoxels, 4, 12, 6, 10, 8, 16);     // fore

/* Rigging */
line(shipVoxels, -5, 24, 14, 13, 5, 14, '#222222');
line(shipVoxels, -5, 24, 14, -12, 5, 14, '#222222');
line(shipVoxels, 8, 20, 14, 13, 5, 14, '#222222');
line(shipVoxels, -5, 24, 14, 8, 20, 14, '#222222');
line(shipVoxels, 8, 20, 14, -5, 16, 14, '#222222');
line(shipVoxels, -5, 24, 13, 13, 5, 13, '#222222');

/* Flags */
box(shipVoxels, -6, 25, 14, -4, 25, 14, '#d93a3a', 0.01);
box(shipVoxels, -6, 26, 14, -4, 26, 14, '#d93a3a', 0.01);
box(shipVoxels, 7, 21, 14, 9, 21, 14, '#d93a3a', 0.01);
box(shipVoxels, -12, 8, 14, -11, 8, 14, '#3a6ad9', 0.01);

/* ---------- Clouds ---------- */
function cloud(cx, cy, cz) {
  for (let dx = -4; dx <= 4; dx++)
    for (let dy = -1; dy <= 1; dy++)
      for (let dz = -2; dz <= 2; dz++)
        if (dx * dx / 16 + dy * dy / 1.5 + dz * dz / 4 <= 1 && Math.random() > 0.1)
          add(cloudVoxels, cx + dx, cy + dy, cz + dz, '#ffffff', 0.02);
}
cloud(-10, 30, -10); cloud(20, 32, 10); cloud(35, 29, -15);
cloud(-35, 31, 15); cloud(10, 34, 25);

/* ---------- Instanced voxel meshes ---------- */
function makeVoxelMesh(arr) {
  const seen = new Set();
  const unique = [];
  for (const v of arr) {
    const key = `${v.x},${v.y},${v.z}`;
    if (!seen.has(key)) { seen.add(key); unique.push(v); }
  }
  const geo = new THREE.BoxGeometry(0.95, 0.95, 0.95);
  const mat = new THREE.MeshLambertMaterial();
  const mesh = new THREE.InstancedMesh(geo, mat, unique.length);
  const m = new THREE.Matrix4();
  unique.forEach((v, i) => {
    m.makeTranslation(v.x, v.y, v.z);
    mesh.setMatrixAt(i, m);
    mesh.setColorAt(i, v.c);
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

scene.add(makeVoxelMesh(staticVoxels));

const shipGroup = new THREE.Group();
shipGroup.add(makeVoxelMesh(shipVoxels));
scene.add(shipGroup);

const cloudsGroup = new THREE.Group();
cloudsGroup.add(makeVoxelMesh(cloudVoxels));
scene.add(cloudsGroup);

const lampMesh = new THREE.Mesh(
  new THREE.BoxGeometry(1.35, 1.35, 1.35),
  new THREE.MeshBasicMaterial({ color: 0xffd970, transparent: true, opacity: 0.9 })
);
lampMesh.position.set(-44, 12, -22);
scene.add(lampMesh);

/* ---------- UI ---------- */
let isNight = false;
const modeBtn = document.getElementById('modeBtn');
const rotateBtn = document.getElementById('rotateBtn');

function setNight(n) {
  isNight = n;
  modeBtn.textContent = n ? '☀️ Day' : '🌙 Night';
  modeBtn.classList.toggle('active', n);
  scene.background.set(n ? '#0d1226' : '#8fd6f2');
  scene.fog.color.set(n ? '#0d1226' : '#8fd6f2');
  sun.intensity = n ? 0.25 : 1.35;
  sun.color.set(n ? '#a8b8ff' : '#fff2d0');
  hemi.intensity = n ? 0.25 : 0.85;
  lighthouseLight.intensity = n ? 2 : 0;
}
modeBtn.addEventListener('click', () => setNight(!isNight));

rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.classList.toggle('active', controls.autoRotate);
});

document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(38, 27, 44);
  controls.target.set(-2, 9, 5);
  controls.update();
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ---------- Animation ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  shipGroup.position.y = Math.sin(t * 0.9) * 0.18;
  shipGroup.rotation.z = Math.sin(t * 0.7) * 0.015;
  shipGroup.rotation.x = Math.sin(t * 0.85 + 1) * 0.01;

  cloudsGroup.position.x = Math.sin(t * 0.08) * 8;
  cloudsGroup.position.z = Math.sin(t * 0.06) * 4;

  lampMesh.scale.setScalar(1 + Math.sin(t * 3) * 0.15);
  lighthouseLight.intensity = isNight ? 2 + Math.sin(t * 3) * 0.6 : 0;

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```