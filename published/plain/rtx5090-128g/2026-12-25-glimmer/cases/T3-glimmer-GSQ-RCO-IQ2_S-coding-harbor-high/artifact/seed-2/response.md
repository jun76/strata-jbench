```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship at the Harbor — Voxel Art</title>
<style>
  body { margin: 0; overflow: hidden; font-family: system-ui, sans-serif; }
  .card {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,.88); backdrop-filter: blur(8px);
    padding: 14px 16px; border-radius: 14px; max-width: 330px;
    box-shadow: 0 8px 24px rgba(0,0,0,.18);
  }
  .card h1 { margin: 0 0 4px; font-size: 20px; }
  .card p { margin: 0 0 10px; color: #444; font-size: 13px; line-height: 1.45; }
  .card button {
    background: #1b6fa6; color: white; border: 0; border-radius: 999px;
    padding: 8px 14px; cursor: pointer; font-weight: 600;
  }
  .hint {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    background: rgba(0,0,0,.55); color: white; padding: 7px 14px;
    border-radius: 999px; font-size: 13px; z-index: 10;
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
<div class="card">
  <h1>⚓ A Sailing Ship at the Harbor</h1>
  <p>A voxel-art sailing ship calling at a harbor — with a dock, lighthouse, houses, trees, buoys, clouds and a small boat.</p>
  <button id="reset">Reset View</button>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9ad6e8);
scene.fog = new THREE.Fog(0x9ad6e8, 55, 120);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 200);
const HOME_POS = new THREE.Vector3(18, 14, 19);
const HOME_TARGET = new THREE.Vector3(0, 2, -4);
camera.position.copy(HOME_POS);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(HOME_TARGET);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8;
controls.maxDistance = 55;
controls.maxPolarAngle = Math.PI * 0.49;

scene.add(new THREE.HemisphereLight(0xffffff, 0x5a8a6a, 0.75));
const sunLight = new THREE.DirectionalLight(0xffffff, 1.4);
sunLight.position.set(20, 30, 15);
scene.add(sunLight);

// ---------- Voxel builder (one InstancedMesh per colour) ----------
class VoxelBuilder {
  constructor() { this.voxels = new Map(); }
  add(x, y, z, color) {
    if (!this.voxels.has(color)) this.voxels.set(color, []);
    this.voxels.get(color).push([x, y, z]);
  }
  build() {
    const group = new THREE.Group();
    const dummy = new THREE.Object3D();
    for (const [color, positions] of this.voxels) {
      const mesh = new THREE.InstancedMesh(
        new THREE.BoxGeometry(0.98, 0.98, 0.98),
        new THREE.MeshStandardMaterial({ color, roughness: 0.9, metalness: 0.05 }),
        positions.length
      );
      positions.forEach(([x, y, z], i) => {
        dummy.position.set(x, y, z);
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();
        mesh.setMatrixAt(i, dummy.matrix);
      });
      mesh.instanceMatrix.needsUpdate = true;
      group.add(mesh);
    }
    return group;
  }
}

const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];

// ---------- Static scene: water, land, harbor, buildings ----------
const staticB = new VoxelBuilder();

// Water
for (let x = -20; x <= 20; x++) {
  for (let z = -11; z <= 20; z++) {
    staticB.add(x, 0, z, pick(['#2f7fd6', '#2196d1', '#2ea3e8', '#2b83d2']));
    const nearShip = x >= -9 && x <= 9 && z >= -5 && z <= 1;
    if (!nearShip && Math.random() < 0.035) staticB.add(x, 1, z, '#e6f6ff'); // foam
  }
}

// Sand shoreline + grass land
for (let x = -20; x <= 20; x++) staticB.add(x, 0, -12, '#e8d1a0');
for (let x = -20; x <= 20; x++) {
  for (let z = -20; z <= -13; z++) {
    staticB.add(x, 0, z, pick(['#3a9a5b', '#2e8b57', '#45a96e', '#3d9c5c']));
  }
  if (Math.random() < 0.65) staticB.add(x, 1, -20, '#2c7a4a');
  if (Math.random() < 0.3)  staticB.add(x, 1, -19, '#2c7a4a');
}

// Main pier + east pier
for (let x = -3; x <= 3; x++) for (let z = -19; z <= -8; z++)
  staticB.add(x, 1, z, pick(['#8a8a8a', '#969696', '#7f7f7f']));
for (let x = 10; x <= 12; x++) for (let z = -19; z <= -14; z++)
  staticB.add(x, 1, z, pick(['#8a8a8a', '#969696']));

// Pier lamps, crane, cargo
staticB.add(-3, 2, -9, '#555555'); staticB.add(-3, 3, -9, '#ffd93a');
staticB.add( 3, 2, -15, '#555555'); staticB.add( 3, 3, -15, '#ffd93a');
for (let y = 2; y <= 6; y++) staticB.add(3, y, -10, '#777777');
for (let x = 1; x <= 5; x++) staticB.add(x, 6, -10, '#777777');
staticB.add(2, 5, -10, '#ffd93a'); staticB.add(2, 4, -10, '#2e6f9e');
staticB.add(-2, 2, -12, '#8a5a33'); staticB.add(-1, 2, -12, '#2e6f9e');
staticB.add( 2, 2, -13, '#3a9a5b'); staticB.add(-2, 2, -15, '#ffd93a');
staticB.add(-2, 3, -15, '#ffd93a');

// Houses
function addHouse(cx, cz, wall, roof) {
  for (let dx = -2; dx <= 2; dx++) for (let dz = -1; dz <= 1; dz++) {
    for (let y = 1; y <= 3; y++) {
      let c = wall;
      if (dz === 1 && y === 2 && (dx === -1 || dx === 1)) c = '#223344';
      if (dz === 1 && y === 1 && dx === 0) c = '#8a5a33';
      staticB.add(cx + dx, y, cz + dz, c);
    }
  }
  for (let dx = -2; dx <= 2; dx++) for (let dz = -1; dz <= 1; dz++) staticB.add(cx + dx, 4, cz + dz, roof);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) staticB.add(cx + dx, 5, cz + dz, roof);
  for (let dx = -1; dx <= 1; dx++) staticB.add(cx + dx, 6, cz, roof);
  staticB.add(cx, 7, cz, roof);
  staticB.add(cx - 1, 6, cz - 1, '#888888'); staticB.add(cx - 1, 7, cz - 1, '#888888');
}
addHouse(-14, -16, '#f5ead6', '#b03a2e');
addHouse(-9,  -17, '#e8e0c8', '#c0392b');
addHouse( 7,  -17, '#f9f3e3', '#2e6b4f');
addHouse(13,  -16, '#f5ead6', '#d4ac0d');

// Lighthouse
for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) staticB.add(-18 + dx, 1, -13 + dz, '#8a8a8a');
for (let y = 2; y <= 6; y++) staticB.add(-18, y, -13, (y === 3 || y === 5) ? '#c0392b' : '#ffffff');
staticB.add(-18, 7, -13, '#ffd93a');
staticB.add(-18, 8, -13, '#222222');

// Trees
function addTree(x, z) {
  staticB.add(x, 1, z, '#7a4a2e');
  for (let y = 2; y <= 3; y++) for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++)
    staticB.add(x + dx, y, z + dz, pick(['#2e8b57', '#3a9a5b', '#45a96e']));
  for (let dx = -1; dx <= 1; dx++) staticB.add(x + dx, 4, z, '#2e8b57');
  staticB.add(x, 4, z - 1, '#2e8b57'); staticB.add(x, 4, z + 1, '#2e8b57');
  staticB.add(x, 5, z, '#2e8b57');
}
[[-16,-18],[-12,-19],[-5,-18],[5,-19],[17,-18],[-19,-15],[19,-15]].forEach(([x,z]) => addTree(x,z));

// Buoys
function buoy(x, z, c) { staticB.add(x, 1, z, c); staticB.add(x, 2, z, '#ffffff'); }
buoy(-11, 3, '#c0392b'); buoy(11, -4, '#2e8b57'); buoy(-7, -9, '#c0392b'); buoy(15, 5, '#2e8b57');

// Small rowing boat
for (let x = 11; x <= 15; x++) { staticB.add(x, 1, 4, '#4a2f1f'); staticB.add(x, 2, 4, '#c99a5e'); }
for (let y = 3; y <= 5; y++) staticB.add(13, y, 4, '#8a5a33');
staticB.add(12, 3, 4, '#2e6f9e'); staticB.add(12, 4, 4, '#e8b48a');

// Birds
[[-6, 11, -6], [-4, 12, -8], [5, 11, 4]].forEach(([cx, cy, cz]) => {
  staticB.add(cx - 1, cy, cz, '#222222');
  staticB.add(cx, cy + 1, cz, '#222222');
  staticB.add(cx + 1, cy, cz, '#222222');
});

// Sun
for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++)
  staticB.add(15 + dx, 14 + dy, -16, dx === 0 && dy === 0 ? '#ff9f1c' : '#ffd93a');

scene.add(staticB.build());

// ---------- Clouds (drifting) ----------
const cloudB = new VoxelBuilder();
[[-14, 15, -10], [-5, 16, -14], [6, 15, 2], [13, 16, -8], [-10, 15, 6]].forEach(([cx, cy, cz]) => {
  for (let dx = -2; dx <= 2; dx++) for (let dz = -1; dz <= 1; dz++)
    if (Math.random() < 0.8) cloudB.add(cx + dx, cy, cz + dz, '#ffffff');
  for (let dx = -1; dx <= 1; dx++) if (Math.random() < 0.6) cloudB.add(cx + dx, cy + 1, cz, '#e8f4ff');
});
const cloudGroup = cloudB.build();
scene.add(cloudGroup);

// ---------- The sailing ship (bobbing) ----------
const shipB = new VoxelBuilder();
const profile = { '-8':0, '-7':1, '-6':1, '-5':2, '-4':2, '-3':2, '-2':2, '-1':2, '0':2, '1':2, '2':2, '3':2, '4':2, '5':2, '6':1, '7':1, '8':0 };
for (let x = -8; x <= 8; x++) {
  const hw = profile[x];
  for (let z = -hw; z <= hw; z++) {
    shipB.add(x, 1, z, '#4a2f1f');   // hull bottom
    shipB.add(x, 2, z, '#7d2a23');   // hull
    shipB.add(x, 3, z, '#c99a5e');   // deck
  }
  if (hw > 0 && x >= -7 && x <= 7) { shipB.add(x, 4, -hw, '#5a3a2a'); shipB.add(x, 4, hw, '#5a3a2a'); }
}
shipB.add(8, 3, 0, '#ffd93a'); shipB.add(8, 4, 0, '#ffd93a'); // figurehead

// Stern cabin
for (let x = -7; x <= -6; x++) for (let z = -1; z <= 1; z++) for (let y = 4; y <= 5; y++)
  shipB.add(x, y, z, (z === 1 && y === 4) ? '#223344' : '#9a6a3a');

// Masts
for (let y = 4; y <= 12; y++) shipB.add(-2, y, 0, '#8a5a33'); // main
for (let y = 4; y <= 9; y++)  shipB.add( 4, y, 0, '#8a5a33'); // fore
for (let y = 4; y <= 7; y++)  shipB.add(-6, y, 0, '#8a5a33'); // stern
shipB.add(-2, 13, 0, '#ffd93a'); // mast top

function addSail(xMin, xMax, yMin, yMax, mastX) {
  for (let y = yMin; y <= yMax; y++) for (let x = xMin; x <= xMax; x++) {
    if (x === mastX) continue;
    shipB.add(x, y, 0, ((x + y) % 2 === 0) ? '#f8f8f0' : '#e6e6dc');
  }
  for (let x = xMin; x <= xMax; x++) { shipB.add(x, yMax + 1, 0, '#5a3a2a'); shipB.add(x, yMin - 1, 0, '#5a3a2a'); }
}
addSail(-4, 0, 6, 9, -2);   // main sail
addSail( 2, 5, 6, 8,  4);   // fore sail
addSail(-7, -5, 6, 6, -6);  // small stern sail

// Flag + cargo + crew
shipB.add(0, 11, 0, '#c0392b'); shipB.add(1, 11, 0, '#c0392b');
shipB.add(-4, 4, -1, '#8a5a33'); shipB.add(-4, 4, 1, '#8a5a33');
shipB.add(-5, 4, 0, '#ffd93a'); shipB.add(1, 4, -1, '#8a5a33');
function crew(x, z, shirt) { shipB.add(x, 4, z, shirt); shipB.add(x, 5, z, '#e8b48a'); }
crew(-3, 1, '#2e6f9e'); crew(0, 1, '#c0392b'); crew(3, -1, '#2e6b4f');

const shipGroup = shipB.build();
shipGroup.position.set(0, 0, -2);
scene.add(shipGroup);

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate() {
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 1.1) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 1.1) * 0.02;
  shipGroup.rotation.x = Math.cos(t * 0.9) * 0.015;
  cloudGroup.position.x = Math.sin(t * 0.07) * 2;
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}
animate();

document.getElementById('reset').addEventListener('click', () => {
  camera.position.copy(HOME_POS);
  controls.target.copy(HOME_TARGET);
});

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```