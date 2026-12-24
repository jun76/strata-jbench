Here is a complete single-file version — paste it into an `.html` file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — 3D Voxel Art</title>
<style>
  html, body { margin: 0; overflow: hidden; font-family: Arial, sans-serif; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,0.88); border-radius: 12px;
    padding: 14px 16px; max-width: 340px;
    box-shadow: 0 6px 24px rgba(0,0,0,0.18);
  }
  .panel h1 { margin: 0 0 6px; font-size: 20px; }
  .panel p { margin: 0 0 10px; font-size: 13px; line-height: 1.45; color: #333; }
  button {
    padding: 8px 12px; margin: 4px 4px 0 0; border: 0; border-radius: 8px;
    background: #2e7fc2; color: white; cursor: pointer; font-size: 13px;
  }
  button:hover { background: #245f96; }
  .hint {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    z-index: 10; background: rgba(0,0,0,0.55); color: white;
    padding: 8px 14px; border-radius: 999px; font-size: 13px;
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
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>Voxel-art harbour, pier, lighthouse, warehouses and a three-masted sailing ship moored alongside the pier. The ship gently bobs on the water.</p>
  <button id="resetBtn">Reset View</button>
  <button id="animBtn">Pause Animation</button>
  <button id="sunsetBtn">Sunset</button>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecfe8);
scene.fog = new THREE.Fog(0x8ecfe8, 55, 135);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(32, 24, 34);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 6, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 10;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;

/* ---------- Lights ---------- */
const hemi = new THREE.HemisphereLight(0xcfeeff, 0x5a7a55, 0.9);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(30, 42, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50;
sun.shadow.camera.right = 50;
sun.shadow.camera.top = 50;
sun.shadow.camera.bottom = -50;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 130;
sun.shadow.bias = -0.0005;
scene.add(sun);

/* ---------- Voxel Builder ---------- */
const voxelMaterial = new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0 });

class VoxelBuilder {
  constructor() { this.items = []; this.keys = new Set(); }
  add(x, y, z, color) {
    const key = `${x},${y},${z}`;
    if (this.keys.has(key)) return this;
    this.keys.add(key);
    this.items.push({ x, y, z, color });
    return this;
  }
  build() {
    if (!this.items.length) return null;
    const geo = new THREE.BoxGeometry(1, 1, 1);
    const mesh = new THREE.InstancedMesh(geo, voxelMaterial, this.items.length);
    const dummy = new THREE.Object3D();
    this.items.forEach((v, i) => {
      dummy.position.set(v.x, v.y, v.z);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      mesh.setColorAt(i, new THREE.Color(v.color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }
}

function fillBox(b, x1, y1, z1, x2, y2, z2, color) {
  for (let x = x1; x <= x2; x++)
    for (let y = y1; y <= y2; y++)
      for (let z = z1; z <= z2; z++) b.add(x, y, z, color);
}

function hash(x, y, z) {
  const v = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453;
  return v - Math.floor(v);
}

function addPerson(b, x, baseY, z, shirt) {
  b.add(x, baseY, z, '#333333');
  b.add(x, baseY + 1, z, shirt);
  b.add(x, baseY + 2, z, '#e8b88a');
}

/* ---------- Static harbour scene ---------- */
const staticBuilder = new VoxelBuilder();

// Water
for (let x = -38; x <= 38; x++) {
  for (let z = -38; z <= 38; z++) {
    const h = hash(x, 0, z);
    const col = h < 0.3 ? '#2e7fc2' : h < 0.6 ? '#3584c9' : h < 0.85 ? '#2b6fb0' : '#4aa3d8';
    staticBuilder.add(x, 0, z, col);
    if (x < 18 && hash(x, 1, z) > 0.97) staticBuilder.add(x, 1, z, '#ffffff'); // foam sparkles
  }
}

// Sandy shore + land / quay
for (let z = -28; z <= 28; z++) {
  staticBuilder.add(18, 1, z, '#e6d29a');
  staticBuilder.add(19, 1, z, '#e6d29a');
}
for (let x = 20; x <= 38; x++) {
  for (let z = -28; z <= 28; z++) {
    staticBuilder.add(x, 1, z, '#8a8d93');
    const top = x <= 23 ? '#9a9da3' : (hash(x, 2, z) < 0.3 ? '#6bb85a' : '#5fae4e');
    staticBuilder.add(x, 2, z, top);
  }
}

// Pier
for (let x = 8; x <= 19; x++) {
  for (let z = -3; z <= 3; z++) {
    staticBuilder.add(x, 1, z, hash(x, 1, z) < 0.5 ? '#8a6238' : '#7a5533');
    if (z === -3 || z === 3) staticBuilder.add(x, 2, z, '#5d3a1f');
  }
  if (x % 3 === 0) {
    staticBuilder.add(x, 3, -3, '#4a2e16');
    staticBuilder.add(x, 3, 3, '#4a2e16');
  }
}
// Crates on pier
fillBox(staticBuilder, 10, 2, -2, 11, 2, -1, '#a67c44');
fillBox(staticBuilder, 10, 3, -2, 11, 3, -1, '#8a6238');
fillBox(staticBuilder, 13, 2, 1, 14, 2, 2, '#8a6238');

// Buildings
function addBuilding(b, x0, z0, w, d, h, wall, roof) {
  for (let y = 3; y < 3 + h; y++)
    for (let x = x0; x < x0 + w; x++)
      for (let z = z0; z < z0 + d; z++) b.add(x, y, z, wall);

  let rx = x0, rz = z0, rw = w, rd = d, ry = 3 + h;
  while (rw > 0 && rd > 0) {
    fillBox(b, rx, ry, rz, rx + rw - 1, ry, rz + rd - 1, roof);
    ry++; rx++; rz++; rw -= 2; rd -= 2;
  }
  for (let wx = x0 + 1; wx < x0 + w - 1; wx += 2) {
    for (let wy = 4; wy < 3 + h; wy += 2) {
      b.add(wx, wy, z0 - 1, '#cfe8f5');
      b.add(wx, wy, z0 + d, '#cfe8f5');
    }
  }
  b.add(x0 + 1, 3, z0 - 1, '#4a2e16');
}

addBuilding(staticBuilder, 24, -22, 10, 8, 4, '#b45a3e', '#3a3a42'); // warehouse
addBuilding(staticBuilder, 24, 4, 8, 7, 3, '#f2ede2', '#a83c2f');   // house
addBuilding(staticBuilder, 30, 13, 7, 6, 2, '#f5d9a8', '#6b4426'); // cottage
addBuilding(staticBuilder, 28, -12, 8, 7, 3, '#d9c9a8', '#2f6b6b'); // market hall

// Lighthouse
for (let y = 3; y <= 10; y++) {
  fillBox(staticBuilder, 34, y, -26, 36, y, -24, (y % 4 < 2) ? '#f5f5f0' : '#c0392b');
}
fillBox(staticBuilder, 33, 11, -27, 37, 11, -23, '#222222');
fillBox(staticBuilder, 34, 12, -26, 36, 12, -24, '#ffd93d');
fillBox(staticBuilder, 34, 13, -26, 36, 13, -24, '#a83c2f');
staticBuilder.add(35, 14, -25, '#a83c2f');

// Harbour crane
for (let y = 2; y <= 9; y++) staticBuilder.add(16, y, 2, '#6b4426');
for (let x = 11; x <= 16; x++) staticBuilder.add(x, 9, 2, '#6b4426');
for (let y = 4; y <= 8; y++) staticBuilder.add(11, y, 2, '#222222');
staticBuilder.add(11, 3, 2, '#222222');
staticBuilder.add(11, 2, 2, '#8a6238');

// Trees
function addTree(b, x, z) {
  staticBuilder.add(x, 3, z, '#5d3a1f');
  staticBuilder.add(x, 4, z, '#5d3a1f');
  fillBox(b, x - 1, 5, z - 1, x + 1, 5, z + 1, '#3f9a3f');
  fillBox(b, x - 1, 6, z - 1, x + 1, 6, z + 1, '#4cb84c');
  b.add(x, 7, z, '#2f7a2f');
}
addTree(staticBuilder, 27, 20);
addTree(staticBuilder, 35, 21);
addTree(staticBuilder, 26, -18);
addTree(staticBuilder, 34, 10);

// Lamp posts
[[-20], [-10], [0], [10], [20]].forEach(([z]) => {
  staticBuilder.add(22, 3, z, '#333333');
  staticBuilder.add(22, 4, z, '#333333');
  staticBuilder.add(22, 5, z, '#333333');
  staticBuilder.add(22, 6, z, '#ffd93d');
});

// Flag pole
for (let y = 3; y <= 8; y++) staticBuilder.add(36, y, 6, '#8a8d93');
staticBuilder.add(36, 8, 7, '#c0392b');
staticBuilder.add(36, 8, 8, '#c0392b');

// People on pier and quay
addPerson(staticBuilder, 11, 2, -2, '#c0392b');
addPerson(staticBuilder, 14, 2, 1, '#2e6bc2');
addPerson(staticBuilder, 18, 2, 0, '#f5f5f0');
addPerson(staticBuilder, 25, 3, 18, '#2e6bc2');
addPerson(staticBuilder, 32, 3, -6, '#c0392b');

// Buoys
staticBuilder.add(-10, 1, -16, '#c0392b');
staticBuilder.add(-2, 1, -16, '#f5f5f0');
staticBuilder.add(8, 1, -16, '#c0392b');

scene.add(staticBuilder.build());

// Mooring ropes (static approximation)
const ropeGeo = new THREE.BufferGeometry().setFromPoints([
  new THREE.Vector3(5, 4, -9), new THREE.Vector3(10, 2, -3),
  new THREE.Vector3(-1, 4, -9), new THREE.Vector3(9, 2, -3),
  new THREE.Vector3(6, 3, -9), new THREE.Vector3(12, 2, -3)
]);
scene.add(new THREE.LineSegments(ropeGeo, new THREE.LineBasicMaterial({ color: 0x222222 })));

/* ---------- Ship ---------- */
const shipBuilder = new VoxelBuilder();

function halfWidth(x) {
  if (x === -12 || x === 12) return 1;
  if (x === -11 || x === 11) return 2;
  if (x === -10 || x === 10) return 3;
  return 4;
}

for (let x = -12; x <= 12; x++) {
  const hw = halfWidth(x);
  for (let dz = -hw; dz <= hw; dz++) {
    shipBuilder.add(x, 1, dz, '#7a3a22');
    shipBuilder.add(x, 2, dz, '#5d2f1e');
    shipBuilder.add(x, 3, dz, (dz === -hw || dz === hw) ? '#4a2a18' : '#a67c44');
    if (dz === -hw || dz === hw) shipBuilder.add(x, 4, dz, '#4a2a18');
  }
}
// Bowsprit
for (let i = 0; i <= 6; i++) shipBuilder.add(13 + i, 3 + Math.floor(i / 2), 0, '#6b4426');
// Stern cabin
fillBox(shipBuilder, -11, 4, -2, -8, 6, 2, '#f5f5f0');
fillBox(shipBuilder, -11, 7, -2, -8, 7, 2, '#6b4426');
fillBox(shipBuilder, -10, 8, -1, -9, 8, 1, '#6b4426');
shipBuilder.add(-10, 5, 3, '#cfe8f5');
shipBuilder.add(-8, 5, 3, '#cfe8f5');
// Cannons
[[6, 2], [-6, 2], [6, -2], [-6, -2]].forEach(([x, z]) => shipBuilder.add(x, 4, z, '#222222'));
// Crew
addPerson(shipBuilder, 4, 4, 2, '#2e6bc2');
addPerson(shipBuilder, -4, 4, -2, '#c0392b');
addPerson(shipBuilder, 6, 4, -1, '#f5f5f0');

// Masts, yards, square sails
const masts = [[8, 12], [0, 16], [-8, 11]];
masts.forEach(([mx, top]) => {
  for (let y = 4; y <= top; y++) shipBuilder.add(mx, y, 0, '#6b4426');
});
const sails = [
  { x: 0, yardY: 15, yardW: 6, y1: 10, y2: 14, zW: 5 },
  { x: 8, yardY: 11, yardW: 5, y1: 7, y2: 10, zW: 4 },
  { x: -8, yardY: 10, yardW: 4, y1: 6, y2: 9, zW: 3 }
];
sails.forEach(s => {
  for (let z = -s.yardW; z <= s.yardW; z++) shipBuilder.add(s.x, s.yardY, z, '#6b4426');
  for (let y = s.y1; y <= s.y2; y++)
    for (let z = -s.zW; z <= s.zW; z++)
      shipBuilder.add(s.x, y, z, z % 2 === 0 ? '#ffffff' : '#e8e8e0');
});

// Jib (fore triangular sail)
for (let x = 1; x <= 7; x++) {
  const yLow = 5 + Math.round((x / 8) * 7);
  for (let y = yLow; y <= 11; y++) shipBuilder.add(x, y, 1, '#f5f5f0');
}
// Spanker (aft triangular sail)
for (let x = -1; x >= -7; x--) {
  const ax = Math.abs(x);
  const yLow = 9 + Math.round(ax / 8);
  const yHigh = 14 - Math.round(ax * 4 / 8);
  for (let y = yLow; y <= yHigh; y++) shipBuilder.add(x, y, -1, '#f5f5f0');
}
// Flags
shipBuilder.add(0, 17, 1, '#c0392b');
shipBuilder.add(0, 17, 2, '#c0392b');
shipBuilder.add(0, 17, 3, '#c0392b');
shipBuilder.add(8, 13, 1, '#c0392b');
shipBuilder.add(8, 13, 2, '#c0392b');

const shipGroup = new THREE.Group();
shipGroup.position.set(-3, 0, -9);
shipGroup.add(shipBuilder.build());

// Rigging
const rigGeo = new THREE.BufferGeometry().setFromPoints([
  new THREE.Vector3(8, 12, 0), new THREE.Vector3(14, 4, 0),
  new THREE.Vector3(8, 12, 0), new THREE.Vector3(0, 16, 0),
  new THREE.Vector3(0, 16, 0), new THREE.Vector3(-12, 4, 0),
  new THREE.Vector3(-8, 11, 0), new THREE.Vector3(-12, 4, 0),
  new THREE.Vector3(0, 16, 0), new THREE.Vector3(8, 12, 0),
  new THREE.Vector3(-8, 11, 0), new THREE.Vector3(0, 16, 0),
  new THREE.Vector3(8, 12, 0), new THREE.Vector3(8, 12, 3),
  new THREE.Vector3(8, 12, 0), new THREE.Vector3(8, 12, -3)
]);
shipGroup.add(new THREE.LineSegments(rigGeo, new THREE.LineBasicMaterial({ color: 0x222222 })));
scene.add(shipGroup);

/* ---------- Clouds ---------- */
const clouds = [];
function makeCloud(cx, cy, cz, speed) {
  const b = new VoxelBuilder();
  for (let dx = -3; dx <= 3; dx++)
    for (let dz = -1; dz <= 1; dz++) b.add(dx, 0, dz, '#ffffff');
  for (let dx = -2; dx <= 2; dx++)
    for (let dz = -1; dz <= 1; dz++) b.add(dx, 1, dz, '#eef7ff');
  b.add(0, 2, 0, '#ffffff');
  const g = new THREE.Group();
  g.position.set(cx, cy, cz);
  g.add(b.build());
  scene.add(g);
  clouds.push({ group: g, speed });
}
makeCloud(-20, 24, -15, 0.03);
makeCloud(10, 26, 12, 0.02);
makeCloud(28, 25, -10, 0.025);
makeCloud(-35, 27, 10, 0.015);

/* ---------- Birds ---------- */
const birds = [];
function makeBird(offset) {
  const b = new VoxelBuilder();
  b.add(0, 0, 0, '#ffffff');
  b.add(-1, 0, 0, '#222222');
  b.add(1, 0, 0, '#222222');
  b.add(0, 0, 1, '#ffffff');
  const g = new THREE.Group();
  g.add(b.build());
  scene.add(g);
  birds.push({ group: g, offset });
}
makeBird(0);
makeBird(2.2);
makeBird(4.4);

/* ---------- Animation / UI ---------- */
let animated = true;
let isSunset = false;

document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(32, 24, 34);
  controls.target.set(0, 6, -2);
});
document.getElementById('animBtn').addEventListener('click', (e) => {
  animated = !animated;
  e.target.textContent = animated ? 'Pause Animation' : 'Resume Animation';
});
document.getElementById('sunsetBtn').addEventListener('click', (e) => {
  isSunset = !isSunset;
  sun.color.set(isSunset ? 0xffaa55 : 0xffffff);
  scene.background.set(isSunset ? 0x3a4a7a : 0x8ecfe8);
  scene.fog.color.set(isSunset ? 0x3a4a7a : 0x8ecfe8);
  hemi.intensity = isSunset ? 0.6 : 0.9;
  e.target.textContent = isSunset ? 'Daytime' : 'Sunset';
});

const clock = new THREE.Clock();

function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  if (animated) {
    shipGroup.position.y = Math.sin(t * 0.8) * 0.18;
    shipGroup.rotation.z = Math.sin(t * 0.55) * 0.012;
    shipGroup.rotation.x = Math.sin(t * 0.7 + 1.2) * 0.01;

    clouds.forEach(c => {
      c.group.position.x += c.speed;
      if (c.group.position.x > 45) c.group.position.x = -45;
    });

    birds.forEach(b => {
      const a = t * 0.6 + b.offset;
      b.group.position.set(33 + Math.cos(a) * 18, 18 + Math.sin(t * 0.8 + b.offset) * 1.5, -24 + Math.sin(a) * 14);
    });
  }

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

