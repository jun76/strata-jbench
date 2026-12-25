```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; overflow: hidden; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: #8fd0e8; }
  canvas { display: block; touch-action: none; }
  .panel {
    position: absolute; pointer-events: none; z-index: 10;
    background: rgba(255,255,255,0.88); border-radius: 14px;
    padding: 14px 18px; box-shadow: 0 8px 28px rgba(0,0,0,0.18);
    backdrop-filter: blur(6px);
  }
  .title { top: 18px; left: 18px; max-width: 420px; }
  .title h1 { margin: 0 0 6px; font-size: 26px; line-height: 1.15; color: #17324a; }
  .title p { margin: 0; color: #4b6b82; font-size: 14px; line-height: 1.45; }
  .hint { bottom: 18px; left: 18px; color: #33465a; font-size: 13px; }
  .controls {
    position: absolute; right: 18px; bottom: 18px; z-index: 11;
    display: flex; gap: 8px;
  }
  .controls button {
    border: 0; border-radius: 10px; cursor: pointer; padding: 10px 14px;
    background: #1f6d9e; color: white; font-weight: 600; font-size: 14px;
    box-shadow: 0 6px 16px rgba(0,0,0,0.18);
  }
  .controls button:hover { background: #2a84c0; }
  .badge {
    position: absolute; top: 18px; right: 18px; z-index: 10;
    background: rgba(24,80,110,0.85); color: white; padding: 8px 12px;
    border-radius: 999px; font-size: 12px; font-weight: 700; letter-spacing: 0.06em;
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

<div class="panel title">
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>A 3D voxel harbor scene — a three-masted sailing ship moored beside the pier, with a lighthouse, houses, crane, crates, and bobbing water.</p>
</div>
<div class="badge">VOXEL HARBOR</div>
<div class="panel hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>
<div class="controls">
  <button id="resetBtn">Reset View</button>
  <button id="rotateBtn">Pause Rotation</button>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Voxel builder ----------
class VoxelBuilder {
  constructor() { this.map = new Map(); }
  add(x, y, z, color) { this.map.set(`${x},${y},${z}`, { x, y, z, color }); }
  addBox(x0, y0, z0, x1, y1, z1, color) {
    for (let x = x0; x <= x1; x++)
      for (let y = y0; y <= y1; y++)
        for (let z = z0; z <= z1; z++) this.add(x, y, z, color);
  }
  line(x0, y0, z0, x1, y1, z1, color) {
    const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0));
    if (steps === 0) { this.add(x0, y0, z0, color); return; }
    for (let i = 0; i <= steps; i++) {
      this.add(
        Math.round(x0 + (x1 - x0) * i / steps),
        Math.round(y0 + (y1 - y0) * i / steps),
        Math.round(z0 + (z1 - z0) * i / steps),
        color
      );
    }
  }
  buildMesh() {
    const voxels = [...this.map.values()];
    const geo = new THREE.BoxGeometry(0.92, 0.92, 0.92);
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0.05 });
    const mesh = new THREE.InstancedMesh(geo, mat, voxels.length);
    const m = new THREE.Matrix4();
    voxels.forEach((v, i) => {
      m.makeTranslation(v.x, v.y, v.z);
      mesh.setMatrixAt(i, m);
      mesh.setColorAt(i, new THREE.Color(v.color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }
}

function halfWidth(z) {
  if (z === -12) return 2;
  if (z === -11) return 3;
  if (z <= 8) return 3;
  if (z === 9) return 2;
  if (z === 10 || z === 11) return 1;
  if (z === 12) return 0;
  return 3;
}
function hash2(x, z) {
  const v = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453;
  return v - Math.floor(v);
}

// ---------- Harbor ----------
const harbor = new VoxelBuilder();

// Water
for (let x = -30; x <= 11; x++) {
  for (let z = -22; z <= 22; z++) {
    harbor.add(x, 0, z, ((x + z) % 4 === 0) ? 0x4fb0e0 : 0x2e7fc6);
    if (hash2(x, z) > 0.88) harbor.add(x, 1, z, 0x7ec8e8);
  }
}

// Land
for (let x = 12; x <= 32; x++) {
  for (let z = -22; z <= 22; z++) {
    harbor.add(x, 0, z, 0x9c8a5a);
    if (x === 12) harbor.add(x, 1, z, 0xd9c28a);
    else harbor.add(x, 1, z, ((x + z) % 3 === 0) ? 0x4a8a3a : 0x5da84a);
    if (x >= 31) {
      harbor.add(x, 2, z, 0x3e7a34);
      if (z % 4 === 0) harbor.add(x, 3, z, 0x3e7a34);
    }
  }
}

// Foam around the ship
for (let z = -12; z <= 12; z++) {
  const h = halfWidth(z);
  harbor.add(-h - 1, 1, z, 0xffffff);
  harbor.add(h + 1, 1, z, 0xffffff);
}
harbor.add(0, 1, 13, 0xffffff);
harbor.add(0, 1, -13, 0xffffff);

// Pier / quay
for (let x = 5; x <= 11; x++) {
  for (let z = -6; z <= 6; z++) {
    harbor.add(x, 1, z, (x % 2 === 0) ? 0x8a5a2e : 0x7a4a28);
  }
}
for (const z of [-6, 0, 6]) { harbor.add(5, 0, z, 0x4a3320); harbor.add(11, 0, z, 0x4a3320); }
for (let z = -6; z <= 6; z++) harbor.add(5, 1, z, 0x5a3420);

harbor.addBox(7, 2, -4, 8, 3, -3, 0xa07a3f);
harbor.addBox(7, 3, -4, 8, 3, -3, 0x7a5a2e);
harbor.addBox(9, 2, 3, 10, 3, 4, 0x6b4226);
harbor.add(6, 2, -5, 0x222222);
harbor.add(6, 2, 5, 0x222222);
harbor.add(11, 2, -5, 0x222222);

// Harbor crane
for (let y = 1; y <= 8; y++) harbor.add(11, y, 0, 0x777777);
for (let x = 6; x <= 11; x++) harbor.add(x, 8, 0, 0x777777);
harbor.line(11, 1, 0, 6, 8, 0, 0x333333);
harbor.line(6, 8, 0, 6, 3, 0, 0x333333);
harbor.addBox(5, 2, -1, 6, 2, 0, 0xa07a3f);

// Lighthouse
harbor.addBox(22, 2, 14, 26, 2, 18, 0x9a9a9a);
harbor.addBox(23, 3, 15, 25, 4, 17, 0xf5f0e6);
harbor.addBox(23, 5, 15, 25, 6, 17, 0xd8342a);
harbor.addBox(23, 7, 15, 25, 8, 17, 0xf5f0e6);
harbor.addBox(23, 9, 15, 25, 10, 17, 0xd8342a);
harbor.addBox(23, 11, 15, 25, 12, 17, 0xf5f0e6);
harbor.addBox(22, 13, 14, 26, 13, 18, 0x6a6a6a);
harbor.addBox(23, 14, 15, 25, 14, 17, 0xf5f0e6);
harbor.add(24, 14, 16, 0xffd94d);
harbor.addBox(23, 15, 15, 25, 15, 17, 0xd8342a);
harbor.add(24, 16, 16, 0xd8342a);
for (let x = 13; x <= 22; x++) harbor.add(x, 2, 16, 0xd9c28a);

// Houses
function addHouse(b, x0, z0, w, d, wall, roof) {
  b.addBox(x0, 2, z0, x0 + w - 1, 4, z0 + d - 1, wall);
  b.addBox(x0 - 1, 5, z0 - 1, x0 + w, 5, z0 + d, roof);
  b.addBox(x0, 6, z0, x0 + w - 1, 6, z0 + d - 1, roof);
  if (w >= 4 && d >= 4) b.addBox(x0 + 1, 7, z0 + 1, x0 + w - 2, 7, z0 + d - 2, roof);
  b.add(x0, 3, z0 + 1, 0xffd94d);
  b.add(x0, 3, z0 + d - 2, 0xffd94d);
  b.add(x0, 2, z0 + Math.floor(d / 2), 0x6b4226);
  b.add(x0 + w - 2, 6, z0 + 1, 0x8a5a2e);
}
addHouse(harbor, 16, -18, 5, 4, 0xf0e0c0, 0xa83a2e);
addHouse(harbor, 22, -18, 5, 4, 0xf5f0e6, 0x6a3a2a);
addHouse(harbor, 16, 10, 5, 4, 0xf3d9b8, 0xa83a2e);
addHouse(harbor, 23, 8, 5, 4, 0xe8e0d0, 0x7a3a2a);

// Warehouse
harbor.addBox(27, 2, -8, 30, 5, -3, 0xa05a3a);
harbor.addBox(26, 6, -9, 31, 6, -2, 0x6a3a2a);
harbor.add(27, 3, -6, 0xffd94d);
harbor.add(27, 3, -5, 0xffd94d);
harbor.add(27, 4, -6, 0xffffff);
harbor.addBox(25, 2, -6, 26, 3, -5, 0xa07a3f);

// Church tower
harbor.addBox(29, 2, 12, 30, 8, 13, 0xf5f0e6);
harbor.addBox(28, 9, 11, 31, 9, 14, 0xa83a2e);
harbor.addBox(29, 10, 12, 30, 10, 13, 0xa83a2e);
harbor.add(29, 11, 12, 0xf5f0e6);
harbor.add(29, 12, 12, 0xf5f0e6);
harbor.add(28, 11, 12, 0xf5f0e6);
harbor.add(30, 11, 12, 0xf5f0e6);
harbor.add(29, 4, 12, 0xffd94d);

// Trees
function addTree(b, x, z) {
  b.add(x, 2, z, 0x5a3420);
  b.add(x, 3, z, 0x5a3420);
  b.addBox(x - 1, 4, z - 1, x + 1, 4, z + 1, 0x3e8a3a);
  b.addBox(x - 2, 5, z - 2, x + 2, 5, z + 2, 0x5aa845);
  b.addBox(x - 1, 6, z - 1, x + 1, 6, z + 1, 0x3e8a3a);
  b.add(x, 7, z, 0x5aa845);
  b.add(x - 1, 5, z, 0x7ab85a);
  b.add(x + 1, 5, z, 0x7ab85a);
}
addTree(harbor, 14, -12);
addTree(harbor, 14, 12);
addTree(harbor, 30, -13);
addTree(harbor, 30, 3);
addTree(harbor, 19, -7);
addTree(harbor, 19, 17);
addTree(harbor, 28, -15);

// Lamps
function addLamp(b, x, z) {
  b.add(x, 2, z, 0x222222);
  b.add(x, 3, z, 0x222222);
  b.add(x, 4, z, 0x222222);
  b.add(x, 5, z, 0xffd94d);
}
addLamp(harbor, 6, -5);
addLamp(harbor, 6, 5);
addLamp(harbor, 11, -5);
addLamp(harbor, 14, 0);
addLamp(harbor, 14, -10);

// Small boat
harbor.addBox(6, 1, 9, 10, 1, 10, 0x7e2f20);
harbor.addBox(6, 2, 9, 10, 2, 10, 0xa87e4a);
harbor.add(8, 3, 9, 0x4a3320);
harbor.add(8, 4, 9, 0x4a3320);
harbor.add(8, 5, 9, 0x4a3320);
harbor.addBox(7, 4, 10, 9, 4, 10, 0xf5f0e6);

// Buoys
function buoy(x, z) { harbor.add(x, 1, z, 0xd8342a); harbor.add(x, 2, z, 0xffffff); }
buoy(-10, 10); buoy(-12, -8); buoy(4, 13);

// Seagulls
function gull(x, y, z) {
  harbor.add(x, y, z, 0xffffff);
  harbor.add(x + 1, y, z, 0xffffff);
  harbor.add(x - 1, y, z, 0xffffff);
  harbor.add(x, y, z + 1, 0xffffff);
}
gull(-8, 15, 5); gull(-5, 16, -3); gull(5, 14, 10); gull(12, 15, -8);

// Clouds
function addCloud(b, x, z, y) {
  b.addBox(x - 3, y, z - 1, x + 3, y, z + 1, 0xffffff);
  b.addBox(x - 2, y + 1, z, x + 2, y + 1, z, 0xffffff);
  b.add(x, y + 1, z - 1, 0xffffff);
  b.add(x, y + 1, z + 1, 0xffffff);
}
addCloud(harbor, -18, -10, 19);
addCloud(harbor, 5, 8, 20);
addCloud(harbor, 18, -14, 19);
addCloud(harbor, -12, 12, 20);
addCloud(harbor, 25, 10, 21);

// ---------- Sailing ship ----------
const ship = new VoxelBuilder();

// Hull
for (let z = -12; z <= 12; z++) {
  const h = halfWidth(z);
  for (let x = -h; x <= h; x++) {
    ship.add(x, 1, z, 0x4a2818);
    ship.add(x, 2, z, 0x7e2f20);
    if (Math.abs(x) === h) ship.add(x, 3, z, 0x8a3524);
    else ship.add(x, 3, z, 0xa87e4a);
  }
}

// Cabins
ship.addBox(-2, 4, -11, 2, 6, -8, 0xf0e8dc);
ship.add(-2, 5, -9, 0xffd94d); ship.add(2, 5, -9, 0xffd94d);
ship.add(-2, 5, -10, 0xffd94d); ship.add(2, 5, -10, 0xffd94d);
ship.addBox(-2, 7, -11, 2, 7, -8, 0xa83a2e);
ship.add(1, 8, -10, 0x222222); ship.add(1, 9, -10, 0x222222);

ship.addBox(-2, 4, 8, 2, 5, 10, 0x6b4226);
ship.add(-2, 4, 9, 0xffd94d); ship.add(2, 4, 9, 0xffd94d);
ship.addBox(-2, 6, 8, 2, 6, 10, 0x5a3420);

ship.add(0, 4, 12, 0xd4a017);
ship.add(0, 3, 12, 0xd4a017);

// Deck cargo & cannons
ship.add(-2, 4, -3, 0x6b4226); ship.add(-2, 5, -3, 0x8a5a2e);
ship.add(2, 4, -3, 0x6b4226); ship.add(2, 5, -3, 0x8a5a2e);
ship.addBox(-1, 4, 4, 0, 4, 5, 0xa07a3f);
ship.add(-3, 4, 2, 0x222222); ship.add(-2, 4, 2, 0x222222);
ship.add(3, 4, 2, 0x222222); ship.add(2, 4, 2, 0x222222);
ship.add(-3, 4, -5, 0x222222); ship.add(-2, 4, -5, 0x222222);
ship.add(3, 4, -5, 0x222222); ship.add(2, 4, -5, 0x222222);

// Sails
for (let y = 6; y <= 11; y++) {
  const xmin = y === 6 ? -3 : -4, xmax = y === 6 ? 3 : 4;
  for (let x = xmin; x <= xmax; x++) ship.add(x, y, 1, y === 6 ? 0xe8c99a : 0xf5f0e6);
}
ship.addBox(-2, 13, 1, 2, 14, 1, 0xf5f0e6);

for (let y = 6; y <= 10; y++) {
  const xmin = y === 6 ? -2 : -3, xmax = y === 6 ? 2 : 3;
  for (let x = xmin; x <= xmax; x++) ship.add(x, y, 10, 0xf5f0e6);
}
ship.addBox(-2, 12, 10, 2, 13, 10, 0xf5f0e6);

for (let y = 6; y <= 9; y++) {
  const xmin = y === 6 ? -2 : -3, xmax = y === 6 ? 2 : 3;
  for (let x = xmin; x <= xmax; x++) ship.add(x, y, -10, 0xf5f0e6);
}
ship.addBox(-1, 11, -10, 1, 11, -10, 0xf5f0e6);

// Jib sail (fore mast to bow)
for (let y = 5; y <= 12; y++) {
  const front = Math.round(12 - (y - 4) * (3 / 8));
  for (let z = 9; z <= front; z++) ship.add(1, y, z, 0xe8c99a);
}

// Masts
for (let y = 4; y <= 16; y++) ship.add(0, y, 0, 0x4a3320);
for (let y = 4; y <= 13; y++) ship.add(0, y, 9, 0x4a3320);
for (let y = 4; y <= 12; y++) ship.add(0, y, -9, 0x4a3320);

// Yards
ship.addBox(-4, 12, 0, 4, 12, 0, 0x4a3320);
ship.addBox(-3, 9, 0, 3, 9, 0, 0x4a3320);
ship.addBox(-2, 15, 0, 2, 15, 0, 0x4a3320);
ship.addBox(-3, 11, 9, 3, 11, 9, 0x4a3320);
ship.addBox(-2, 8, 9, 2, 8, 9, 0x4a3320);
ship.addBox(-1, 13, 9, 1, 13, 9, 0x4a3320);
ship.addBox(-3, 10, -9, 3, 10, -9, 0x4a3320);
ship.addBox(-2, 7, -9, 2, 7, -9, 0x4a3320);

// Flag
ship.addBox(1, 16, 0, 3, 17, 0, 0xd8342a);
ship.add(0, 17, 0, 0x4a3320);

// Rigging
ship.line(0, 16, 0, 0, 4, 12, 0x1a1a1a);
ship.line(0, 16, 0, 0, 4, -12, 0x1a1a1a);
ship.line(0, 13, 9, 0, 4, 12, 0x1a1a1a);
ship.line(0, 13, 9, 0, 4, -12, 0x1a1a1a);
ship.line(0, 12, -9, 0, 4, 12, 0x1a1a1a);
ship.line(0, 16, 0, 3, 4, 6, 0x1a1a1a);
ship.line(0, 16, 0, -3, 4, 6, 0x1a1a1a);
ship.line(0, 13, 9, 3, 4, 9, 0x1a1a1a);
ship.line(0, 13, 9, -3, 4, 9, 0x1a1a1a);
ship.line(0, 12, -9, 3, 4, -9, 0x1a1a1a);
ship.line(0, 12, -9, -3, 4, -9, 0x1a1a1a);

// ---------- Scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fd0e8);
scene.fog = new THREE.Fog(0x87c5e8, 60, 120);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(24, 18, 30);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 5, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 10;
controls.maxDistance = 80;
controls.maxPolarAngle = 1.45;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.update();

const hemi = new THREE.HemisphereLight(0xbfdfff, 0x6a8a5a, 1.0);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(25, 35, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -40; sun.shadow.camera.right = 40;
sun.shadow.camera.top = 40; sun.shadow.camera.bottom = -40;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 100;
scene.add(sun);

scene.add(harbor.buildMesh());

const shipGroup = new THREE.Group();
shipGroup.add(ship.buildMesh());
scene.add(shipGroup);

// Lighthouse glow
const glow = new THREE.Mesh(
  new THREE.SphereGeometry(0.45, 16, 16),
  new THREE.MeshBasicMaterial({ color: 0xffd94d })
);
glow.position.set(24, 14, 16);
scene.add(glow);

const lighthouseLight = new THREE.PointLight(0xffd94d, 25, 35, 1.5);
lighthouseLight.position.set(24, 14, 16);
scene.add(lighthouseLight);

// Buttons
const resetBtn = document.getElementById('resetBtn');
const rotateBtn = document.getElementById('rotateBtn');
resetBtn.addEventListener('click', () => {
  camera.position.set(24, 18, 30);
  controls.target.set(0, 5, 0);
  controls.update();
});
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = controls.autoRotate ? 'Pause Rotation' : 'Resume Rotation';
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// Animate
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 0.8) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 0.6) * 0.015;
  shipGroup.rotation.x = Math.sin(t * 0.5 + 1) * 0.01;
  lighthouseLight.intensity = 25 + Math.sin(t * 2) * 8;
  glow.scale.setScalar(1 + Math.sin(t * 2) * 0.15);
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```