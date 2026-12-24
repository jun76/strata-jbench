Here is a complete single-file version — paste it into an `.html` file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; font-family: system-ui, sans-serif; background: #87c9e8; }
  #app { width: 100vw; height: 100vh; display: block; }
  .panel {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,0.88); border: 1px solid rgba(0,0,0,0.12);
    border-radius: 12px; padding: 14px 16px; max-width: 330px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.18); backdrop-filter: blur(6px);
  }
  .panel h1 { margin: 0 0 4px; font-size: 20px; letter-spacing: 0.5px; }
  .panel p { margin: 0 0 10px; font-size: 13px; line-height: 1.45; color: #334155; }
  .row { display: flex; gap: 8px; }
  button {
    flex: 1; padding: 8px 10px; border: 1px solid #d0d7de; border-radius: 8px;
    background: #ffffff; cursor: pointer; font-size: 13px; font-weight: 600;
  }
  button:hover { background: #eef6ff; }
  .hint {
    position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%);
    z-index: 10; background: rgba(20,30,45,0.72); color: #fff;
    padding: 8px 14px; border-radius: 999px; font-size: 13px; white-space: nowrap;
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
  <h1>⚓ A Sailing Ship Calling at Harbor</h1>
  <p>Voxel harbor scene: moored ship, twin piers, lighthouse, houses, cranes, buoys and drifting clouds. The ship gently bobs on the water.</p>
  <div class="row">
    <button id="resetBtn">Reset View</button>
    <button id="spinBtn">Auto-Rotate: Off</button>
  </div>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- voxel helpers ---------- */
const staticVoxels = [];
const shipVoxels = [];
const cloudVoxels = [];

function addVoxel(arr, x, y, z, color) { arr.push([x, y, z, color]); }
function addBox(arr, x, y, z, w, h, d, color) {
  for (let dx = 0; dx < w; dx++)
    for (let dy = 0; dy < h; dy++)
      for (let dz = 0; dz < d; dz++)
        addVoxel(arr, x + dx, y + dy, z + dz, color);
}
function rand(x, y, z) {
  const v = Math.sin(x * 12.9898 + y * 78.233 + z * 37.719) * 43758.5453;
  return v - Math.floor(v);
}
function addLine(arr, x1, y1, z1, x2, y2, z2, color = '#222222') {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
  for (let i = 0; i <= steps; i++) {
    addVoxel(arr,
      Math.round(x1 + (x2 - x1) * i / steps),
      Math.round(y1 + (y2 - y1) * i / steps),
      Math.round(z1 + (z2 - z1) * i / steps), color);
  }
}
function makeFigure(arr, x, y, z, coat) {
  addVoxel(arr, x, y, z, coat);
  addVoxel(arr, x, y + 1, z, '#e8b88a');
  addVoxel(arr, x, y + 2, z, '#333333');
}
function makeTree(arr, x, z, baseY = 2) {
  addBox(arr, x, baseY, z, 1, 3, 1, '#6b3f22');
  addBox(arr, x - 1, baseY + 3, z - 1, 3, 1, 3, '#3d8a35');
  addBox(arr, x - 1, baseY + 4, z - 1, 3, 1, 3, '#4a9c3f');
  addBox(arr, x, baseY + 5, z, 2, 1, 2, '#57b04a');
}
function makeHouse(arr, x, z, w, d, h, wall, roof) {
  addBox(arr, x, 2, z, w, h, d, wall);
  addVoxel(arr, x + w - 1, 3, z + 1, '#ffdf6b');
  addVoxel(arr, x + w - 1, 3, z + d - 2, '#ffdf6b');
  addVoxel(arr, x + w - 1, 2, z + Math.floor(d / 2), '#6b3f22');
  const topY = 2 + h;
  for (let level = 0; level < 4; level++) {
    if (w - 2 * level <= 0 || d - 2 * level <= 0) break;
    addBox(arr, x + level, topY + level, z + level, w - 2 * level, 1, d - 2 * level, roof);
  }
  addBox(arr, x + 1, topY + 1, z + 1, 1, 2, 1, '#8d9299');
}
function makeCrane(x, z) {
  addBox(staticVoxels, x, 2, z, 1, 9, 1, '#6b3f22');
  addBox(staticVoxels, x, 10, z, 6, 1, 1, '#6b3f22');
  addLine(staticVoxels, x, 2, z, x + 5, 10, z, '#4a3220');
  addBox(staticVoxels, x + 5, 6, z, 1, 4, 1, '#222222');
  addBox(staticVoxels, x + 5, 5, z, 2, 1, 2, '#8a5a32');
}
function makeIsland(cx, cz) {
  addBox(staticVoxels, cx, 1, cz, 8, 1, 8, '#4a9c3f');
  addBox(staticVoxels, cx + 1, 2, cz + 1, 6, 1, 6, '#57b04a');
  makeTree(staticVoxels, cx + 3, cz + 3, 3);
}

/* ---------- water & land ---------- */
const waterPalette = ['#2a7f9e', '#2e8fb0', '#3aa0c0', '#1e6a8a', '#164e6b', '#2f8fa8'];
for (let x = -42; x <= 42; x++) {
  for (let z = -42; z <= 42; z++) {
    if (x > -13) {
      addVoxel(staticVoxels, x, 0, z, waterPalette[Math.floor(rand(x, 0, z) * waterPalette.length)]);
    }
  }
}
const grassPalette = ['#4a9c3f', '#57b04a', '#3d8a35', '#5fa94c'];
for (let x = -42; x <= -13; x++) {
  for (let z = -38; z <= 38; z++) {
    addVoxel(staticVoxels, x, 0, z, '#5a3d27');
    let col;
    if (x === -13) col = '#8d9299';                       // quay edge
    else if (z >= -3 && z <= 3 && x >= -30) col = '#c9a86a'; // path
    else col = grassPalette[Math.floor(rand(x, 1, z) * grassPalette.length)];
    addVoxel(staticVoxels, x, 1, z, col);
  }
}
// high western hill
addBox(staticVoxels, -42, 2, -12, 4, 2, 25, '#3f8a34');
addBox(staticVoxels, -42, 4, -8, 4, 1, 17, '#57b04a');

/* ---------- piers ---------- */
addBox(staticVoxels, -12, 1, -14, 23, 1, 4, '#8d9299');
addBox(staticVoxels, -12, 1, 11, 23, 1, 4, '#8d9299');
addBox(staticVoxels, -12, 1, -14, 23, 1, 1, '#6b3f22');
addBox(staticVoxels, -12, 1, -11, 23, 1, 1, '#6b3f22');
addBox(staticVoxels, -12, 1, 11, 23, 1, 1, '#6b3f22');
addBox(staticVoxels, -12, 1, 14, 23, 1, 1, '#6b3f22');

makeCrane(8, -13);
makeCrane(8, 13);

// crates, barrels, lamps, dock figures
for (const pz of [-13, 13]) {
  addBox(staticVoxels, -8, 2, pz, 2, 2, 2, '#8a5a32');
  addBox(staticVoxels, -4, 2, pz, 1, 2, 1, '#a67a45');
  addBox(staticVoxels, 0, 2, pz, 2, 2, 2, '#9c6b3f');
  addBox(staticVoxels, 4, 2, pz, 1, 2, 1, '#7a4a2e');
  addBox(staticVoxels, -10, 2, pz, 1, 4, 1, '#333a45');
  addVoxel(staticVoxels, -10, 6, pz, '#ffdf6b');
  makeFigure(staticVoxels, -2, 2, pz, '#2a6f9e');
  makeFigure(staticVoxels, 6, 2, pz, '#c94f42');
}

/* ---------- lighthouse ---------- */
const lx = -36, lz = -28;
for (let y = 2; y <= 13; y++) {
  const band = Math.floor((y - 2) / 3) % 2 === 0 ? '#f5f5f0' : '#c94f42';
  addBox(staticVoxels, lx, y, lz, 3, 1, 3, band);
}
for (const wy of [5, 8, 11]) addVoxel(staticVoxels, lx + 3, wy, lz + 1, '#ffdf6b');
addBox(staticVoxels, lx - 1, 14, lz - 1, 5, 1, 5, '#333a45');
addBox(staticVoxels, lx, 15, lz, 3, 1, 3, '#ffdf6b');
addBox(staticVoxels, lx, 16, lz, 3, 1, 3, '#222222');
addBox(staticVoxels, lx + 1, 17, lz + 1, 1, 1, 1, '#222222');

/* ---------- houses, trees, buoys, islands ---------- */
makeHouse(staticVoxels, -38, -15, 6, 5, 4, '#f2e8d8', '#c94f42');
makeHouse(staticVoxels, -28, -18, 5, 5, 3, '#ffffff', '#7a4a2e');
makeHouse(staticVoxels, -20, -10, 6, 4, 4, '#e8dcc8', '#2f5a7a');
makeHouse(staticVoxels, -38, 8, 5, 6, 4, '#ffffff', '#c94f42');
makeHouse(staticVoxels, -28, 12, 6, 5, 3, '#f2e8d8', '#7a4a2e');
makeHouse(staticVoxels, -19, 20, 5, 5, 4, '#ffffff', '#c94f42');
makeHouse(staticVoxels, -32, 28, 6, 4, 3, '#e8dcc8', '#7a4a2e');

makeTree(staticVoxels, -30, 22);
makeTree(staticVoxels, -20, -25);
makeTree(staticVoxels, -35, 12);
makeTree(staticVoxels, -18, 30);

for (const [bx, bz] of [[-2, -20], [20, 18], [28, -18], [-5, 24]]) {
  addBox(staticVoxels, bx, 1, bz, 2, 1, 2, '#c94f42');
  addVoxel(staticVoxels, bx + 1, 2, bz + 1, '#ffffff');
}
makeIsland(34, -34);
makeIsland(32, 34);

/* ---------- ship (separate group so it can bob) ---------- */
function hullHalf(i) {
  if (i <= 3) return Math.min(3, 1 + i);
  if (i >= 24) return Math.max(0, 3 - (i - 23));
  return 3;
}
const hullColors = ['#6b3f22', '#8a5a32', '#a67a45'];
for (let i = 0; i <= 27; i++) {
  const x = i - 14, hw = hullHalf(i);
  for (let y = 1; y <= 3; y++)
    for (let dz = -hw; dz <= hw; dz++)
      addVoxel(shipVoxels, x, y, dz, hullColors[y - 1]);
  if (hw >= 1)
    for (let dz = -(hw - 1); dz <= hw - 1; dz++)
      addVoxel(shipVoxels, x, 4, dz, (i + dz) % 3 === 0 ? '#b8915a' : '#c9a86a');
  if (hw >= 1) {
    addVoxel(shipVoxels, x, 5, -hw, '#4a3220');
    addVoxel(shipVoxels, x, 5, hw, '#4a3220');
  }
}
// stern castle
addBox(shipVoxels, -14, 5, -2, 4, 1, 5, '#c9a86a');
addBox(shipVoxels, -13, 6, -1, 3, 2, 3, '#f2e8d8');
addVoxel(shipVoxels, -10, 6, 0, '#ffdf6b');
addVoxel(shipVoxels, -10, 7, 0, '#ffdf6b');
addBox(shipVoxels, -14, 8, -2, 4, 1, 5, '#7a4a2e');
// bow figurehead
addBox(shipVoxels, 14, 4, 0, 1, 2, 1, '#d9a441');

function addSail(x, yBottom, yTop, zHalf) {
  for (let y = yBottom; y <= yTop; y++) {
    for (let z = -zHalf; z <= zHalf; z++) {
      let col;
      if (y === yBottom) col = '#c94f42';
      else if (z === -zHalf || z === zHalf) col = '#d9d5c8';
      else col = rand(x, y, z) < 0.5 ? '#ffffff' : '#f5f0e6';
      addVoxel(shipVoxels, x, y, z, col);
    }
  }
  addBox(shipVoxels, x, yTop + 1, -zHalf - 1, 1, 1, 2 * zHalf + 3, '#3a2a1a');
}
function addMast(x, topY) {
  addBox(shipVoxels, x, 4, 0, 1, topY - 3, 1, '#4a3220');
  addBox(shipVoxels, x, topY + 1, -2, 1, 2, 3, '#c94f42');
}
addMast(-4, 20); // main
addMast(6, 16);  // fore
addSail(-4, 6, 10, 3);   // main lower
addSail(-4, 12, 18, 4);  // main upper
addSail(6, 6, 9, 2);     // fore lower
addSail(6, 11, 14, 3);   // fore upper
addSail(-10, 8, 12, 2);  // spanker
// jib sail between masts
for (let x = -4; x <= 6; x++) {
  const top = Math.round(19 - (x + 4) * 0.4);
  for (let y = 12; y <= top; y++) addVoxel(shipVoxels, x, y, 0, '#f5f0e6');
}
// rigging
addLine(shipVoxels, -4, 20, 0, 14, 5, 0);
addLine(shipVoxels, -4, 20, 0, -14, 7, 0);
addLine(shipVoxels, 6, 16, 0, -4, 20, 0);
addLine(shipVoxels, 6, 16, 0, 14, 5, 0);
addLine(shipVoxels, -4, 20, 0, -4, 5, 3);
addLine(shipVoxels, -4, 20, 0, -4, 5, -3);
addLine(shipVoxels, 6, 16, 0, 6, 5, 3);
addLine(shipVoxels, 6, 16, 0, 6, 5, -3);
// cannons, crew, mooring lines, foam
for (const cx of [-8, 0, 8, 12]) {
  addVoxel(shipVoxels, cx, 4, 4, '#333a45');
  addVoxel(shipVoxels, cx, 4, -4, '#333a45');
}
makeFigure(shipVoxels, -10, 5, 1, '#2a6f9e');
makeFigure(shipVoxels, 2, 5, -1, '#2a6f9e');
makeFigure(shipVoxels, 8, 5, 1, '#c94f42');
makeFigure(shipVoxels, -6, 5, -1, '#3d8a35');
addLine(shipVoxels, -2, 4, 3, -2, 2, 10);
addLine(shipVoxels, -2, 4, -3, -2, 2, -10);
for (let i = 0; i <= 27; i++) {
  const x = i - 14, hw = hullHalf(i);
  if (rand(x, 0, hw + 1) < 0.7) addVoxel(shipVoxels, x, 0, hw + 1, '#e8f4f8');
  if (rand(x, 0, -hw - 1) < 0.7) addVoxel(shipVoxels, x, 0, -hw - 1, '#e8f4f8');
}

/* ---------- clouds ---------- */
function makeCloud(x, z) {
  addBox(cloudVoxels, x, 22, z, 6, 1, 4, '#dbe6ee');
  addBox(cloudVoxels, x, 23, z, 6, 1, 4, '#ffffff');
  addBox(cloudVoxels, x + 1, 24, z + 1, 4, 1, 3, '#ffffff');
}
for (const [cx, cz] of [[-25, -20], [10, -25], [25, 10], [-10, 20], [30, -10], [-30, 15]])
  makeCloud(cx, cz);

/* ---------- three.js setup ---------- */
const container = document.getElementById('app');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color('#87c9e8');
scene.fog = new THREE.Fog('#87c9e8', 70, 160);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(28, 20, 28);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 5, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 12;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;

scene.add(new THREE.HemisphereLight(0xbfd9ff, 0x5a6b4a, 0.9));
const sun = new THREE.DirectionalLight(0xffe0b0, 2.4);
sun.position.set(-25, 35, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -60; sun.shadow.camera.right = 60;
sun.shadow.camera.top = 60; sun.shadow.camera.bottom = -60;
sun.shadow.bias = -0.001;
scene.add(sun);
const beacon = new THREE.PointLight(0xffdf6b, 20, 25, 2);
beacon.position.set(-36, 16, -28);
scene.add(beacon);

function buildVoxels(voxels, castShadow = true) {
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0.05 });
  const mesh = new THREE.InstancedMesh(geo, mat, voxels.length);
  const dummy = new THREE.Object3D();
  const color = new THREE.Color();
  voxels.forEach((v, i) => {
    dummy.position.set(v[0], v[1], v[2]);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, color.set(v[3]));
  });
  mesh.castShadow = castShadow;
  mesh.receiveShadow = true;
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  return mesh;
}

scene.add(buildVoxels(staticVoxels));

const shipGroup = new THREE.Group();
shipGroup.position.set(10, 0, 0);
shipGroup.add(buildVoxels(shipVoxels));
scene.add(shipGroup);

const cloudMesh = buildVoxels(cloudVoxels, false);
scene.add(cloudMesh);

/* ---------- UI ---------- */
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(28, 20, 28);
  controls.target.set(0, 5, 0);
});
const spinBtn = document.getElementById('spinBtn');
spinBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  controls.autoRotateSpeed = 1.2;
  spinBtn.textContent = `Auto-Rotate: ${controls.autoRotate ? 'On' : 'Off'}`;
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ---------- animation ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 0.9) * 0.18;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.012;
  shipGroup.rotation.x = Math.sin(t * 0.7 + 1) * 0.008;
  cloudMesh.position.x = Math.sin(t * 0.05) * 4;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

