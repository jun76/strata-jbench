```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Scene</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #87ceeb; font-family: Arial, sans-serif; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 16px; left: 16px; max-width: 330px;
    background: rgba(255,255,255,.88); padding: 14px 16px; border-radius: 12px;
    box-shadow: 0 8px 24px rgba(0,0,0,.18);
  }
  .panel h1 { margin: 0 0 6px; font-size: 22px; }
  .panel p { margin: 0; color: #444; line-height: 1.45; }
  .hint {
    position: absolute; left: 16px; bottom: 16px;
    background: rgba(0,0,0,.65); color: #fff; padding: 10px 14px;
    border-radius: 10px; font-size: 14px;
  }
  button { margin-top: 10px; padding: 8px 12px; border: 0; border-radius: 8px; background: #14698a; color: #fff; cursor: pointer; }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div class="panel">
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>A voxel harbor with a moored sailing ship, pier, lighthouse, houses, trees, buoys and boats.</p>
  <button id="rotateBtn">Pause auto-rotation</button>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x87ceeb, 65, 115);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(28, 22, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.minDistance = 15;
controls.maxDistance = 85;
controls.maxPolarAngle = Math.PI * 0.49;

scene.add(new THREE.AmbientLight(0xffffff, 0.55));
scene.add(new THREE.HemisphereLight(0xbfd8ff, 0x8a6a4a, 0.45));

const sun = new THREE.DirectionalLight(0xffe9b0, 1.6);
sun.position.set(25, 35, 18);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38;
sun.shadow.camera.right = 38;
sun.shadow.camera.top = 38;
sun.shadow.camera.bottom = -38;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 90;
scene.add(sun);

function rand(a, b, c = 0) {
  const s = Math.sin(a * 12.9898 + b * 78.233 + c * 37.17) * 43758.5453;
  return s - Math.floor(s);
}

class VoxelBuilder {
  constructor() { this.map = new Map(); }
  add(x, y, z, color) { this.map.set(x + ',' + y + ',' + z, color); }
  box(x, y, z, w, h, d, color) {
    for (let dy = 0; dy < h; dy++)
      for (let dx = 0; dx < w; dx++)
        for (let dz = 0; dz < d; dz++)
          this.add(x + dx, y + dy, z + dz, color);
  }
}

function buildMesh(builder) {
  const byColor = new Map();
  for (const [key, color] of builder.map.entries()) {
    const [x, y, z] = key.split(',').map(Number);
    if (!byColor.has(color)) byColor.set(color, []);
    byColor.get(color).push([x, y, z]);
  }
  const group = new THREE.Group();
  const geometry = new THREE.BoxGeometry(0.96, 0.96, 0.96);
  const dummy = new THREE.Object3D();
  for (const [color, positions] of byColor.entries()) {
    const mesh = new THREE.InstancedMesh(geometry, new THREE.MeshLambertMaterial({ color }), positions.length);
    positions.forEach((p, i) => {
      dummy.position.set(p[0], p[1], p[2]);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  }
  return group;
}

const base = new THREE.Mesh(
  new THREE.PlaneGeometry(90, 90),
  new THREE.MeshLambertMaterial({ color: 0x1e5c84 })
);
base.rotation.x = -Math.PI / 2;
base.position.y = -0.55;
base.receiveShadow = true;
scene.add(base);

// ---------------- Environment ----------------
const env = new VoxelBuilder();

// Water
for (let x = -32; x <= 32; x++) {
  for (let z = -11; z <= 32; z++) {
    const r = rand(x, z, 1);
    env.add(x, 0, z, r < 0.45 ? '#2f7fb8' : r < 0.75 ? '#3fa3c4' : r < 0.92 ? '#5bb7d8' : '#e8f4f8');
  }
}

// Shore land
for (let x = -32; x <= 32; x++) {
  for (let z = -30; z <= -11; z++) {
    const r = rand(x, z, 2);
    env.add(x, 1, z, (z >= -12) ? '#e3c89b' : (r < 0.45 ? '#7ab35a' : r < 0.8 ? '#8fbf6a' : '#6aa84e'));
  }
}
// Back cliffs
for (let x = -32; x <= 32; x++) {
  for (let z = -27; z <= -30; z++) env.add(x, 2, z, rand(x, z, 3) < 0.5 ? '#8a7a68' : '#776852');
  for (let z = -29; z <= -30; z++) env.add(x, 3, z, '#6b5d50');
}
// Road along shore
for (let x = -30; x <= 30; x++) env.add(x, 2, -13, '#9aa3a8');

// Houses
function buildHouse(x, z, w, d, h, wall, roof) {
  for (let dy = 0; dy < h; dy++)
    for (let dx = 0; dx < w; dx++)
      for (let dz = 0; dz < d; dz++)
        if (dx === 0 || dz === 0 || dx === w - 1 || dz === d - 1)
          env.add(x + dx, 2 + dy, z + dz, wall);
  for (let dx = 1; dx < w - 1; dx += 2) env.add(x + dx, 3, z + d - 1, '#ffd166');
  env.add(x + Math.floor(w / 2), 2, z + d - 1, '#6b4420');
  env.add(x + Math.floor(w / 2), 3, z + d - 1, '#6b4420');
  let inset = 0, layer = 0;
  while (w - 2 * inset >= 1 && d - 2 * inset >= 1) {
    env.box(x + inset, 2 + h + layer, z + inset, w - 2 * inset, 1, d - 2 * inset, roof);
    inset++; layer++;
  }
  env.add(x + 1, 2 + h + 1, z + 1, '#8a8a8a');
  env.add(x + 1, 2 + h + 2, z + 1, '#8a8a8a');
}
buildHouse(-24, -20, 5, 4, 3, '#f2e8d8', '#c0392b');
buildHouse(-17, -21, 4, 4, 3, '#e8dcc8', '#e67e22');
buildHouse(-10, -19, 6, 4, 4, '#f5f0e6', '#8e44ad');
buildHouse(-3, -21, 4, 4, 3, '#e8dcc8', '#2980b9');
buildHouse(4, -20, 5, 4, 3, '#f2e8d8', '#c0392b');
buildHouse(12, -21, 4, 4, 4, '#e8dcc8', '#27ae60');
buildHouse(26, -20, 5, 4, 3, '#f5f0e6', '#e67e22');
buildHouse(-9, -13, 7, 4, 3, '#b5533c', '#3a4a5a'); // warehouse

// Lighthouse
env.box(19, 2, -25, 5, 1, 5, '#8a7a68');
for (let y = 2; y <= 11; y++) env.box(20, y, -24, 3, 1, 3, y % 3 === 0 ? '#c0392b' : '#f2f2f2');
env.box(20, 12, -24, 3, 1, 3, '#333333');
env.box(20, 13, -24, 3, 1, 3, '#ffd166');
env.box(20, 14, -24, 3, 1, 3, '#c0392b');
env.add(21, 15, -23, '#c0392b');

// Trees
function buildTree(x, z, h) {
  for (let y = 2; y < 2 + h; y++) env.add(x, y, z, '#6b4420');
  const cy = 2 + h + 1;
  for (let dx = -2; dx <= 2; dx++)
    for (let dz = -2; dz <= 2; dz++)
      for (let dy = -1; dy <= 1; dy++) {
        if (dx * dx + dz * dz > 4) continue;
        env.add(x + dx, cy + dy, z + dz, rand(x + dx, z + dz, 3) < 0.5 ? '#4caf50' : '#66bb44');
      }
  env.add(x, cy + 2, z, '#4caf50');
  env.add(x + 1, cy + 2, z, '#66bb44');
  env.add(x - 1, cy + 2, z, '#66bb44');
}
buildTree(-28, -17, 3); buildTree(-14, -14, 2); buildTree(-1, -14, 3);
buildTree(18, -14, 2); buildTree(27, -14, 3); buildTree(-26, -24, 3);
buildTree(9, -24, 2); buildTree(-20, -24, 2);

// Small island
for (let x = -28; x <= -25; x++)
  for (let z = 22; z <= 24; z++)
    env.add(x, 1, z, rand(x, z, 4) < 0.5 ? '#7a9a5a' : '#8a7a68');
buildTree(-27, 23, 2);

// Pier
for (let z = -12; z <= 12; z++)
  for (let x = -2; x <= 1; x++)
    env.add(x, 1, z, z % 2 === 0 ? '#8a5a2b' : '#7a4f28');
for (const z of [-12, -8, -4, 0, 4, 8, 12]) {
  env.add(-2, 2, z, '#4a3218'); env.add(1, 2, z, '#4a3218');
}
for (const [lx, lz] of [[-1, -8], [-1, 0], [-1, 8]]) {
  for (let y = 2; y <= 4; y++) env.add(lx, y, lz, '#333333');
  env.add(lx, 5, lz, '#ffd166');
}
env.add(-1, 2, -4, '#c9a05a'); env.add(-1, 3, -4, '#b58d4a');
env.add(-1, 2, -3, '#c9a05a'); env.add(0, 2, 4, '#c0392b');
env.add(0, 2, 5, '#c9a05a'); env.add(0, 2, 6, '#7a4f28'); env.add(0, 3, 6, '#6b4420');
env.add(-1, 2, 11, '#c9a05a');
// Harbor crane
for (let y = 2; y <= 7; y++) env.add(0, y, -10, '#4a3218');
for (let x = -3; x <= 3; x++) env.add(x, 7, -10, '#4a3218');
env.add(-2, 6, -10, '#333333'); env.add(-2, 5, -10, '#333333');

// Foam, gangplank, boat, buoys
for (let x = 3; x <= 19; x++) { env.add(x, 0, 5, '#e8f4f8'); env.add(x, 0, 11, '#e8f4f8'); }
for (let z = -11; z <= 12; z += 2) { env.add(-3, 0, z, '#e8f4f8'); env.add(2, 0, z, '#e8f4f8'); }
env.add(2, 1, 8, '#8a5a2b'); env.add(2, 2, 8, '#8a5a2b');
env.box(-13, 1, 16, 3, 1, 3, '#c0392b');
env.add(-12, 2, 17, '#c9a05a'); env.add(-14, 0, 17, '#ffffff'); env.add(-11, 0, 17, '#ffffff');
function addBuoy(x, z, color) {
  env.add(x, 1, z, color); env.add(x, 2, z, '#ffffff'); env.add(x, 3, z, '#333333');
}
addBuoy(-22, 10, '#c0392b'); addBuoy(22, 22, '#27ae60');
addBuoy(-4, 24, '#c0392b'); addBuoy(14, 14, '#27ae60');

scene.add(buildMesh(env));

// ---------------- Sailing ship (local coordinates) ----------------
const ship = new VoxelBuilder();
const widths = [2, 3, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 4, 3, 2];

for (let dx = -8; dx <= 8; dx++) {
  const w = widths[dx + 8];
  const zStart = Math.ceil(-w / 2);
  for (let dz = 0; dz < w; dz++) {
    ship.add(dx, 1, zStart + dz, '#6b4420');
    ship.add(dx, 2, zStart + dz, '#8a5a2b');
  }
  if (w > 2)
    for (let dz = 1; dz < w - 1; dz++)
      ship.add(dx, 3, zStart + dz, dx % 2 === 0 ? '#c9a05a' : '#b58d4a');
  ship.add(dx, 3, zStart, '#4a3218');
  ship.add(dx, 3, zStart + w - 1, '#4a3218');
  if (dx % 2 === 0) {
    ship.add(dx, 2, zStart, '#ffd166');
    ship.add(dx, 2, zStart + w - 1, '#ffd166');
  }
}
// Bow and stern posts
for (let y = 3; y <= 6; y++) ship.add(-8, y, 0, '#4a3218');
ship.add(-9, 5, 0, '#4a3218'); ship.add(-9, 6, 0, '#4a3218'); ship.add(-9, 7, 0, '#ffd166');
for (let y = 3; y <= 9; y++) ship.add(8, y, 0, '#4a3218');
ship.add(8, 9, 1, '#c0392b'); ship.add(8, 9, 2, '#c0392b');
// Stern cabin
ship.box(6, 4, -1, 2, 2, 3, '#9c6b3a');
ship.box(6, 6, -2, 2, 1, 5, '#3a2f25');
ship.add(6, 5, -1, '#ffd166'); ship.add(6, 5, 1, '#ffd166');
ship.add(7, 5, -1, '#ffd166'); ship.add(7, 5, 1, '#ffd166');
// Deck cargo
ship.add(-4, 4, 0, '#7a4f28'); ship.add(-4, 5, 0, '#6b4420');
ship.add(4, 4, 1, '#7a4f28'); ship.add(4, 5, 1, '#6b4420');
ship.add(2, 4, -1, '#c9a05a'); ship.add(-2, 4, 1, '#c9a05a');
// Masts
for (let y = 4; y <= 14; y++) ship.add(0, y, 0, '#4a3218');
ship.add(0, 15, 0, '#ffd166');
for (let y = 4; y <= 12; y++) ship.add(-5, y, 0, '#4a3218');
ship.add(-5, 13, 0, '#ffd166');
// Sails (plane z = 1)
for (let x = -4; x <= 1; x++)
  for (let y = 7; y <= 11; y++)
    ship.add(x, y, 1, y % 2 === 0 ? '#f8ecd0' : '#eadcb0');
for (let x = 2; x <= 6; x++)
  for (let y = 7; y <= 10; y++)
    ship.add(x, y, 1, y % 2 === 0 ? '#f2e6c8' : '#e3d2a8');
for (const [x, lo, hi] of [[-8, 8, 9], [-7, 7, 10], [-6, 7, 11], [-5, 7, 11]])
  for (let y = lo; y <= hi; y++)
    ship.add(x, y, 1, y % 2 === 0 ? '#f8ecd0' : '#eadcb0');
// Yards
ship.box(-4, 12, 1, 6, 1, 1, '#4a3218'); ship.box(-4, 6, 1, 6, 1, 1, '#4a3218');
ship.box(2, 11, 1, 5, 1, 1, '#4a3218'); ship.box(2, 6, 1, 5, 1, 1, '#4a3218');
ship.box(-8, 11, 1, 4, 1, 1, '#4a3218'); ship.box(-8, 6, 1, 4, 1, 1, '#4a3218');
// Flags
ship.add(0, 14, 2, '#c0392b'); ship.add(0, 14, 3, '#c0392b');
ship.add(-5, 12, 1, '#c0392b'); ship.add(-5, 12, 2, '#c0392b');

const shipGroup = buildMesh(ship);
shipGroup.position.set(11, 0, 8);
scene.add(shipGroup);

function addRigging(points) {
  const line = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(points.map(p => new THREE.Vector3(...p))),
    new THREE.LineBasicMaterial({ color: 0x222222 })
  );
  shipGroup.add(line);
}
addRigging([[0, 14, 0], [-8, 6, 0]]);
addRigging([[0, 14, 0], [8, 6, 0]]);
addRigging([[0, 14, 0], [-5, 12, 0]]);
addRigging([[-5, 12, 0], [-8, 6, 0]]);
addRigging([[-5, 12, 0], [8, 6, 0]]);
addRigging([[0, 6, 0], [-8, 3, 2]]);

// Clouds
const clouds = new VoxelBuilder();
function addCloud(cx, cy, cz) {
  for (let dx = -4; dx <= 4; dx++)
    for (let dy = -1; dy <= 1; dy++)
      for (let dz = -3; dz <= 3; dz++)
        if ((dx / 4) ** 2 + (dy / 1.3) ** 2 + (dz / 3) ** 2 <= 1)
          clouds.add(cx + dx, cy + dy, cz + dz, rand(cx + dx, cz + dz, cy + dy) < 0.5 ? '#ffffff' : '#e8e8e8');
}
addCloud(-18, 20, -8); addCloud(0, 21, 12); addCloud(18, 19, 18);
addCloud(-8, 22, 24); addCloud(24, 21, -14); addCloud(-28, 19, 14);
const cloudsGroup = buildMesh(clouds);
scene.add(cloudsGroup);

// Birds
const birds = new VoxelBuilder();
function addBird(x, y, z) {
  birds.add(x, y, z, '#ffffff');
  birds.add(x - 1, y, z, '#ffffff');
  birds.add(x + 1, y, z, '#ffffff');
  birds.add(x, y, z + 1, '#e8e8e8');
}
addBird(-12, 11, 12); addBird(-8, 12, 16); addBird(6, 11, 20);
addBird(14, 12, 14); addBird(-16, 10, 4);
const birdsGroup = buildMesh(birds);
scene.add(birdsGroup);

// Lighthouse glow and mooring rope
const glow = new THREE.Mesh(
  new THREE.SphereGeometry(1.25, 16, 12),
  new THREE.MeshBasicMaterial({ color: 0xffd166, transparent: true, opacity: 0.85 })
);
glow.position.set(21, 13, -23);
scene.add(glow);

const rope = new THREE.Line(
  new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(2, 2, 8), new THREE.Vector3(3, 3, 8)]),
  new THREE.LineBasicMaterial({ color: 0x222222 })
);
scene.add(rope);

document.getElementById('rotateBtn').addEventListener('click', (e) => {
  controls.autoRotate = !controls.autoRotate;
  e.target.textContent = controls.autoRotate ? 'Pause auto-rotation' : 'Resume auto-rotation';
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 0.8) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 0.8) * 0.008;
  shipGroup.rotation.x = Math.cos(t * 0.7) * 0.006;
  cloudsGroup.position.x = Math.sin(t * 0.08) * 1.2;
  cloudsGroup.position.z = Math.cos(t * 0.06) * 0.8;
  birdsGroup.position.y = Math.sin(t * 1.3) * 0.18;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```