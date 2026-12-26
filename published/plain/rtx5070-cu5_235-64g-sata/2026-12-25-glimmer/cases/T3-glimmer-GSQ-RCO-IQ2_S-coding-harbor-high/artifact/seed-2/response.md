```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  html, body { margin:0; padding:0; height:100%; overflow:hidden; font-family: Arial, sans-serif; background:#9fd3e8; }
  #app { position:fixed; inset:0; }
  canvas { display:block; }
  .panel {
    position:absolute; top:16px; left:16px; z-index:10;
    background:rgba(255,255,255,0.88); border-radius:12px; padding:14px 16px;
    box-shadow:0 4px 18px rgba(0,0,0,0.18); max-width:350px;
  }
  .panel h1 { margin:0 0 6px 0; font-size:20px; color:#123a5a; }
  .panel p { margin:0 0 10px 0; font-size:14px; line-height:1.45; color:#33475a; }
  #resetBtn {
    background:#2e7fb8; color:white; border:none; border-radius:8px;
    padding:8px 14px; font-size:14px; cursor:pointer;
  }
  #resetBtn:hover { background:#256a9e; }
  .hint {
    position:absolute; bottom:14px; right:16px; z-index:10;
    background:rgba(255,255,255,0.8); padding:8px 12px; border-radius:8px;
    font-size:13px; color:#33475a; box-shadow:0 2px 10px rgba(0,0,0,0.12);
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
  <h1>A sailing ship calling at a harbor</h1>
  <p>Voxel-art harbour with a three-masted sailing ship approaching the dock, lighthouse, houses, cranes and animated water.</p>
  <button id="resetBtn">Reset view</button>
</div>
<div class="hint">Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const container = document.getElementById('app');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd3e8);
scene.fog = new THREE.Fog(0x9fd3e8, 45, 95);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(20, 13, 20);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(-2, 1, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 8;
controls.maxDistance = 65;
controls.minPolarAngle = 0.12;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

scene.add(new THREE.HemisphereLight(0xeaf6ff, 0x3a6a4a, 0.85));
const sunLight = new THREE.DirectionalLight(0xfff1c9, 1.4);
sunLight.position.set(25, 35, 15);
scene.add(sunLight);
const fillLight = new THREE.DirectionalLight(0x9fc8ff, 0.35);
fillLight.position.set(-20, 12, -10);
scene.add(fillLight);

const seaPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(140, 140),
  new THREE.MeshStandardMaterial({ color: 0x2a6fa8, roughness: 1 })
);
seaPlane.rotation.x = -Math.PI / 2;
seaPlane.position.y = -1.65;
scene.add(seaPlane);

// ---------- Voxel helpers ----------
const dummy = new THREE.Object3D();

function addVoxel(list, x, y, z, color) {
  list.push({ x, y, z, c: color });
}

function buildFromVoxels(voxels, parent) {
  const byColor = new Map();
  for (const v of voxels) {
    if (!byColor.has(v.c)) byColor.set(v.c, []);
    byColor.get(v.c).push(v);
  }
  for (const [color, list] of byColor) {
    const mesh = new THREE.InstancedMesh(
      new THREE.BoxGeometry(1, 1, 1),
      new THREE.MeshStandardMaterial({ color, roughness: 0.85, metalness: 0.05 }),
      list.length
    );
    list.forEach((v, i) => {
      dummy.position.set(v.x, v.y, v.z);
      dummy.rotation.set(0, 0, 0);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
    parent.add(mesh);
  }
  return parent;
}

const greens = ['#4a9a3a', '#55ad45', '#3f8a35', '#4da143'];

// ---------- Static harbour ----------
const world = [];
const skipWater = new Set();
const buoyPos = [[-3, 10], [-13, 3], [10, 12], [-18, 12]];
buoyPos.forEach(([x, z]) => skipWater.add(`${x},${z}`));
skipWater.add('-6,4'); skipWater.add('6,4');
for (let x = 24; x <= 26; x++) for (let z = 13; z <= 15; z++) skipWater.add(`${x},${z}`);

// Land
for (let x = -26; x <= 26; x++) {
  for (let z = -22; z <= -11; z++) {
    let col;
    if (z === -11) col = '#d9c27a';
    else if (x >= -3 && x <= 3) col = '#b99a6a';
    else col = greens[Math.floor(Math.random() * greens.length)];
    addVoxel(world, x, -1, z, col);
  }
}

// Quay wall
for (let x = -26; x <= 26; x++) {
  if (x >= -5 && x <= 5) continue;
  addVoxel(world, x, -1, -10, '#6e6e6e');
  addVoxel(world, x, 0, -10, '#8a8a8a');
  if (x % 10 === 0) addVoxel(world, x, 1, -10, '#f1c40f');
}

// Dock / pier
for (let x = -5; x <= 5; x++) {
  for (let z = -11; z <= 3; z++) {
    addVoxel(world, x, 0, z, (x + z) % 2 === 0 ? '#a06a35' : '#8a5a30');
  }
}
for (const z of [-9, -6, -3, 0, 3]) {
  addVoxel(world, -5, -1, z, '#5a3a25');
  addVoxel(world, 5, -1, z, '#5a3a25');
}
// Dock crates and barrels
addVoxel(world, -3, 1, 1, '#c08a4a'); addVoxel(world, -3, 2, 1, '#c08a4a');
addVoxel(world, -2, 1, 1, '#c08a4a'); addVoxel(world, 3, 1, -2, '#c08a4a');
addVoxel(world, 3, 1, -1, '#c08a4a'); addVoxel(world, 1, 1, 2, '#c08a4a');
addVoxel(world, -4, 1, -5, '#7a4a2b'); addVoxel(world, 4, 1, -4, '#7a4a2b');

// Harbour crane
for (let y = 1; y <= 6; y++) {
  addVoxel(world, -3, y, 2, '#6b4a2f');
  addVoxel(world, 3, y, 2, '#6b4a2f');
  if (y <= 5) addVoxel(world, -4, y, 2, '#d9a02a');
}
for (let x = -4; x <= 4; x++) addVoxel(world, x, 6, 2, '#c08a4a');
addVoxel(world, -4, 5, 2, '#d9a02a');

// Houses
function addHouse(x, z, wall, roof) {
  for (let dx = -2; dx <= 2; dx++) {
    for (let dz = -2; dz <= 1; dz++) {
      for (let y = 0; y <= 2; y++) {
        let col = wall;
        if (y === 1 && dz === 1 && (dx === -1 || dx === 1)) col = '#2e6fb8';
        if (dz === 1 && dx === 0) col = '#6b4a2f';
        addVoxel(world, x + dx, y, z + dz, col);
      }
    }
  }
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 1; dz++) addVoxel(world, x + dx, 3, z + dz, roof);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 0; dz++) addVoxel(world, x + dx, 4, z + dz, roof);
  addVoxel(world, x, 5, z - 1, roof); addVoxel(world, x, 5, z, roof);
  addVoxel(world, x + 2, 4, z - 2, '#8a8a8a');
  addVoxel(world, x + 2, 5, z - 2, '#8a8a8a');
}
addHouse(-22, -16, '#f5efe6', '#b84436');
addHouse(-16, -16, '#f5efe6', '#8a4a35');
addHouse(-10, -16, '#ffffff', '#b84436');
addHouse(-4, -16, '#f5efe6', '#8a4a35');
addHouse(2, -16, '#ffffff', '#b84436');
addHouse(8, -16, '#f5efe6', '#8a4a35');
addHouse(14, -16, '#ffffff', '#b84436');
addHouse(-12, -19, '#f5efe6', '#8a4a35');
addHouse(0, -19, '#ffffff', '#b84436');
addHouse(12, -19, '#f5efe6', '#8a4a35');

// Trees
function addTree(x, z) {
  addVoxel(world, x, 0, z, '#7a4a2b');
  addVoxel(world, x, 1, z, '#7a4a2b');
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++)
    addVoxel(world, x + dx, 2, z + dz, greens[Math.floor(Math.random() * greens.length)]);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
    if (Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;
    addVoxel(world, x + dx, 3, z + dz, greens[Math.floor(Math.random() * greens.length)]);
  }
  addVoxel(world, x, 4, z, greens[0]); addVoxel(world, x + 1, 4, z, greens[1]);
  addVoxel(world, x, 4, z + 1, greens[2]); addVoxel(world, x + 1, 4, z + 1, greens[0]);
  addVoxel(world, x, 5, z, greens[1]);
}
addTree(-24, -14); addTree(-19, -19); addTree(-13, -13); addTree(-6, -19);
addTree(5, -13); addTree(11, -19); addTree(23, -18); addTree(-24, -18);
addTree(25, 14);

// Lighthouse
for (let x = 17; x <= 20; x++) {
  for (let z = -15; z <= -12; z++) {
    if (x >= 18 && x <= 19 && z >= -14 && z <= -13) continue;
    addVoxel(world, x, 0, z, '#8a8a8a');
  }
}
for (let y = 0; y <= 6; y++) {
  const col = (y === 2 || y === 4) ? '#c0392b' : '#ffffff';
  for (let x = 18; x <= 19; x++) for (let z = -14; z <= -13; z++) addVoxel(world, x, y, z, col);
}
for (let x = 18; x <= 19; x++) {
  for (let z = -14; z <= -13; z++) {
    addVoxel(world, x, 7, z, '#f1c40f');
    addVoxel(world, x, 8, z, '#ffe08a');
    addVoxel(world, x, 9, z, '#c0392b');
  }
}
addVoxel(world, 19, 10, -13, '#c0392b');

// Distant island
for (let x = 24; x <= 26; x++) for (let z = 13; z <= 15; z++) addVoxel(world, x, -1, z, '#d9c27a');

// Voxel sun
for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
  addVoxel(world, -28 + dx, 17, -36 + dz, dx === 0 && dz === 0 ? '#f39c12' : '#f1c40f');
}

// Entrance markers
addVoxel(world, -6, -1, 4, '#ffffff'); addVoxel(world, -6, 0, 4, '#c0392b'); addVoxel(world, -6, 1, 4, '#ffffff');
addVoxel(world, 6, -1, 4, '#ffffff'); addVoxel(world, 6, 0, 4, '#c0392b'); addVoxel(world, 6, 1, 4, '#ffffff');

buildFromVoxels(world, scene);

// ---------- Sailing ship ----------
const shipVoxels = [];
function halfWidthAt(x) { return (x <= -7 || x >= 7) ? 1 : 2; }

for (let x = -8; x <= 8; x++) {
  const hw = halfWidthAt(x);
  for (const y of [-1, 0]) {
    for (let z = -hw; z <= hw; z++) {
      let col = y === -1 ? '#6e2f24' : '#8b3a2e';
      if (y === 0 && (z === hw || z === -hw)) col = '#d9a02a';
      addVoxel(shipVoxels, x, y, z, col);
    }
  }
}
addVoxel(shipVoxels, 9, -1, 0, '#6e2f24');
addVoxel(shipVoxels, 9, 0, 0, '#8b3a2e');
addVoxel(shipVoxels, 9, 1, 0, '#b57e42');
for (let x = -8; x <= 8; x++) {
  const hw = halfWidthAt(x);
  for (let z = -hw; z <= hw; z++) addVoxel(shipVoxels, x, 1, z, '#b57e42');
}
// Bulwark / stern castle
for (let x = -8; x <= 8; x++) {
  const hw = halfWidthAt(x);
  if (x <= -6) {
    for (let z = -hw; z <= hw; z++) addVoxel(shipVoxels, x, 2, z, '#b57e42');
  } else {
    addVoxel(shipVoxels, x, 2, hw, '#c08a4a');
    addVoxel(shipVoxels, x, 2, -hw, '#c08a4a');
  }
}
addVoxel(shipVoxels, 8, 2, 0, '#d9a02a');
// Cabin
for (let x = -5; x <= -4; x++) {
  for (let y = 2; y <= 3; y++) {
    for (let z = -1; z <= 1; z++) {
      addVoxel(shipVoxels, x, y, z, (y === 2 && z === 1) ? '#2e6fb8' : '#ffffff');
    }
  }
}
// Deck details
addVoxel(shipVoxels, 6, 2, 0, '#c08a4a'); addVoxel(shipVoxels, 6, 2, 1, '#c08a4a');
addVoxel(shipVoxels, 5, 2, -1, '#c08a4a'); addVoxel(shipVoxels, 5, 2, 0, '#c08a4a');
addVoxel(shipVoxels, 3, 2, 1, '#7a4a2b'); addVoxel(shipVoxels, 3, 2, -1, '#7a4a2b');

// Masts
for (let y = 2; y <= 10; y++) addVoxel(shipVoxels, 6, y, 0, '#6b4a2f');
for (let y = 2; y <= 12; y++) addVoxel(shipVoxels, -1, y, 0, '#6b4a2f');
for (let y = 2; y <= 6; y++) addVoxel(shipVoxels, -7, y, 0, '#6b4a2f');

// Sails (offset to z=1)
for (let y = 4; y <= 10; y++) {
  for (let x = -4; x <= -1; x++) {
    addVoxel(shipVoxels, x, y, 1, y % 2 === 0 ? '#e3d5b0' : '#f2f0e6');
  }
}
for (let y = 4; y <= 10; y++) {
  const maxX = 6 - (y - 4);
  for (let x = 0; x <= maxX; x++) addVoxel(shipVoxels, x, y, 1, y % 2 === 0 ? '#e3d5b0' : '#f2f0e6');
}
for (let y = 11; y <= 12; y++) for (let x = -3; x <= -1; x++) addVoxel(shipVoxels, x, y, 1, '#f2f0e6');
for (let y = 8; y <= 10; y++) for (let x = 5; x <= 6; x++) addVoxel(shipVoxels, x, y, 1, '#f2f0e6');

// Flags and rigging
addVoxel(shipVoxels, -2, 13, 0, '#c0392b'); addVoxel(shipVoxels, -1, 13, 0, '#c0392b');
addVoxel(shipVoxels, 7, 11, 0, '#d9a02a'); addVoxel(shipVoxels, 6, 11, 0, '#d9a02a');
for (let x = 0; x <= 5; x++) addVoxel(shipVoxels, x, 12, 0, '#222222');
addVoxel(shipVoxels, 2, 11, 0, '#222222'); addVoxel(shipVoxels, 4, 10, 0, '#222222');
addVoxel(shipVoxels, -3, 11, 0, '#222222'); addVoxel(shipVoxels, -5, 10, 0, '#222222');
addVoxel(shipVoxels, -7, 9, 0, '#222222');

const shipGroup = new THREE.Group();
buildFromVoxels(shipVoxels, shipGroup);
shipGroup.position.set(-8, 0, 8.5);
const shipBaseRotY = 0.45;
shipGroup.rotation.y = shipBaseRotY;
scene.add(shipGroup);

// ---------- Animated water ----------
const waterSets = [];
function makeWaterSet(list, color) {
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ color, roughness: 0.9 }),
    list.length
  );
  list.forEach((p, i) => {
    dummy.position.set(p.x, -1, p.z);
    dummy.rotation.set(0, 0, 0);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
  });
  scene.add(mesh);
  waterSets.push({ mesh, positions: list });
}
const waterA = [], waterB = [];
for (let x = -28; x <= 28; x++) {
  for (let z = -9; z <= 18; z++) {
    if (x >= -5 && x <= 5 && z <= 3) continue;
    if (skipWater.has(`${x},${z}`)) continue;
    ((x + z) % 2 === 0 ? waterA : waterB).push({ x, z });
  }
}
makeWaterSet(waterA, '#2e7fb8');
makeWaterSet(waterB, '#3a8fd0');

// ---------- Buoys, clouds, gulls ----------
const bobbing = [];
function makeBuoy(x, z, color) {
  const g = new THREE.Group();
  buildFromVoxels([
    { x: 0, y: -1, z: 0, c: color },
    { x: 0, y: 0, z: 0, c: '#ffffff' }
  ], g);
  g.position.set(x, 0, z);
  scene.add(g);
  bobbing.push({ group: g, phase: Math.random() * Math.PI * 2 });
}
makeBuoy(-3, 10, '#c0392b'); makeBuoy(-13, 3, '#c0392b');
makeBuoy(10, 12, '#ffffff'); makeBuoy(-18, 12, '#c0392b');

const clouds = [];
function makeCloud(x, y, z) {
  const vox = [
    { x: 0, y: 0, z: 0, c: '#ffffff' }, { x: 1, y: 0, z: 0, c: '#ffffff' },
    { x: 2, y: 0, z: 0, c: '#ffffff' }, { x: 3, y: 0, z: 0, c: '#e8f2f5' },
    { x: 1, y: 0, z: 1, c: '#ffffff' }, { x: 2, y: 0, z: 1, c: '#ffffff' },
    { x: 1, y: 1, z: 0, c: '#ffffff' }, { x: 2, y: 1, z: 0, c: '#ffffff' },
    { x: 1, y: 1, z: 1, c: '#ffffff' }, { x: 0, y: 1, z: 1, c: '#e8f2f5' }
  ];
  const g = new THREE.Group();
  buildFromVoxels(vox, g);
  g.position.set(x, y, z);
  scene.add(g);
  clouds.push({ group: g, baseX: x, phase: Math.random() * Math.PI * 2 });
}
makeCloud(-15, 15, -20); makeCloud(5, 16, -25); makeCloud(20, 15, -15);
makeCloud(-20, 17, 10); makeCloud(15, 17, 12);

const gulls = [];
function makeGull(cx, cz, radius, height, speed, offset) {
  const g = new THREE.Group();
  buildFromVoxels([
    { x: -1, y: 0, z: 0, c: '#ffffff' },
    { x: 0, y: 0, z: 0, c: '#ffffff' },
    { x: 1, y: 0, z: 0, c: '#ffffff' }
  ], g);
  scene.add(g);
  gulls.push({ group: g, centerX: cx, centerZ: cz, radius, height, speed, offset });
}
makeGull(-2, -4, 8, 12, 0.45, 0);
makeGull(6, 2, 6, 13, -0.38, 2);
makeGull(-12, 6, 9, 11, 0.32, 4);

// Lighthouse beam
const beamGroup = new THREE.Group();
beamGroup.position.set(18.5, 7.5, -13.5);
const beamGeom = new THREE.ConeGeometry(2.2, 9, 16);
beamGeom.rotateZ(Math.PI / 2);
beamGeom.translate(4.5, 0, 0);
const beam = new THREE.Mesh(
  beamGeom,
  new THREE.MeshBasicMaterial({ color: 0xffeeaa, transparent: true, opacity: 0.18, depthWrite: false })
);
beamGroup.add(beam);
scene.add(beamGroup);

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  for (const set of waterSets) {
    for (let i = 0; i < set.positions.length; i++) {
      const p = set.positions[i];
      dummy.position.set(p.x, -1 + Math.sin(t * 1.3 + p.x * 0.35 + p.z * 0.25) * 0.07, p.z);
      dummy.rotation.set(0, 0, 0);
      dummy.updateMatrix();
      set.mesh.setMatrixAt(i, dummy.matrix);
    }
    set.mesh.instanceMatrix.needsUpdate = true;
  }

  shipGroup.position.x = -8 + Math.sin(t * 0.15) * 1.5;
  shipGroup.position.z = 8.5 + Math.cos(t * 0.12) * 1.0;
  shipGroup.position.y = Math.sin(t * 0.9) * 0.08;
  shipGroup.rotation.y = shipBaseRotY + Math.sin(t * 0.4) * 0.02;
  shipGroup.rotation.z = Math.sin(t * 0.7) * 0.015;
  shipGroup.rotation.x = Math.sin(t * 0.5) * 0.01;

  for (const b of bobbing) {
    b.group.position.y = Math.sin(t * 1.1 + b.phase) * 0.08;
    b.group.rotation.y = Math.sin(t * 0.8 + b.phase) * 0.1;
  }
  for (const c of clouds) c.group.position.x = c.baseX + Math.sin(t * 0.08 + c.phase) * 2.5;
  for (const g of gulls) {
    const a = t * g.speed + g.offset;
    g.group.position.set(
      g.centerX + Math.cos(a) * g.radius,
      g.height + Math.sin(t * 1.2 + g.offset) * 0.4,
      g.centerZ + Math.sin(a) * g.radius
    );
    g.group.rotation.y = -a;
  }
  beamGroup.rotation.y = t * 0.6;

  controls.update();
  renderer.render(scene, camera);
}
animate();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(20, 13, 20);
  controls.target.set(-2, 1, 0);
  controls.update();
});
</script>
</body>
</html>
```