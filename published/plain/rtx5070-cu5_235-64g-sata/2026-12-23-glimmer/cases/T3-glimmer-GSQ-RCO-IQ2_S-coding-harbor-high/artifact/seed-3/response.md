```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: Arial, sans-serif; overflow: hidden; background: #8fc9e8; }
  #scene-container { position: fixed; inset: 0; width: 100%; height: 100%; }
  .panel {
    position: absolute; top: 18px; left: 18px; z-index: 10;
    max-width: 340px; padding: 16px 18px; border-radius: 14px;
    background: rgba(255,255,255,0.88); box-shadow: 0 8px 24px rgba(0,0,0,0.18);
    backdrop-filter: blur(6px);
  }
  .panel h1 { margin: 0 0 6px; font-size: 24px; color: #173b5a; }
  .panel p { margin: 0 0 12px; color: #35566f; font-size: 14px; line-height: 1.45; }
  .buttons { display: flex; gap: 8px; flex-wrap: wrap; }
  button {
    padding: 8px 12px; border: 0; border-radius: 999px; cursor: pointer;
    background: #173b5a; color: white; font-weight: 700; font-size: 13px;
  }
  button:hover { background: #255c85; }
  .hint {
    position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%); z-index: 10;
    padding: 9px 16px; border-radius: 999px; background: rgba(0,0,0,0.55); color: white;
    font-size: 13px; white-space: nowrap;
  }
  @media (max-width: 600px) {
    .panel { max-width: calc(100% - 36px); }
    .panel h1 { font-size: 20px; }
    .hint { font-size: 12px; }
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
<div id="scene-container"></div>

<div class="panel">
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>Voxel-art scene with a crewed sailing ship, quay, lighthouse, harbour crane,
     buildings, trees, a small boat, buoys, clouds and animated water.</p>
  <div class="buttons">
    <button id="autoRotateBtn">⏸ Pause Spin</button>
    <button id="dayNightBtn">🌙 Night</button>
    <button id="resetBtn">⟲ Reset View</button>
  </div>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const container = document.getElementById('scene-container');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color('#8fc9e8');
scene.fog = new THREE.Fog('#8fc9e8', 65, 130);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(26, 16, 26);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, -6);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 85;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;

const hemi = new THREE.HemisphereLight('#cfe8ff', '#6f8a5f', 0.9);
scene.add(hemi);

const sun = new THREE.DirectionalLight('#fff3d6', 1.6);
sun.position.set(22, 32, 18);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -42; sun.shadow.camera.right = 42;
sun.shadow.camera.top = 42; sun.shadow.camera.bottom = -42;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 90;
scene.add(sun);

const lighthouseLight = new THREE.PointLight('#ffe08a', 0.8, 18);
lighthouseLight.position.set(-25.5, 11, -20.5);
scene.add(lighthouseLight);

const unitBox = new THREE.BoxGeometry(1, 1, 1);
const dummy = new THREE.Object3D();
const materialCache = new Map();
function createMaterial(color) {
  if (!materialCache.has(color)) {
    materialCache.set(color, new THREE.MeshStandardMaterial({
      color, roughness: 0.85, metalness: 0.04
    }));
  }
  return materialCache.get(color);
}

function addIndividualVoxel(parent, x, y, z, color) {
  const mesh = new THREE.Mesh(unitBox, createMaterial(color));
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

function buildInstancedList(list, parent) {
  const byColor = new Map();
  for (const v of list) {
    if (!byColor.has(v.color)) byColor.set(v.color, []);
    byColor.get(v.color).push(v);
  }
  for (const [color, positions] of byColor) {
    const mesh = new THREE.InstancedMesh(unitBox, createMaterial(color), positions.length);
    positions.forEach((v, i) => {
      dummy.position.set(v.x, v.y, v.z);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    parent.add(mesh);
  }
  return byColor;
}

const C = {
  water: '#2a7bd4', water2: '#3a8de0', waterLight: '#5aa3e6',
  sand: '#e8c99a', stone: '#9aa3ad', stoneDark: '#7d8791',
  grass: '#4da24a', grass2: '#58b84e', dirt: '#8a7a55',
  dock: '#8b6a4f', dock2: '#a67c55',
  woodDark: '#5a3a28', wood: '#8a5f3d',
  hullRed: '#b8322a', hullBlack: '#22252e', gold: '#d9a441',
  deck: '#c9a06b', ivory: '#f2ede3', sailShade: '#d8d0c2',
  white: '#f5f5f5', red: '#c0392b', blue: '#2c5aa8',
  yellow: '#ffd54a', skin: '#e8b58c', brick: '#b85c4a', brick2: '#c97a5e',
  roof: '#8e3f34', green: '#3e8e3a', green2: '#4fa84d', trunk: '#6a4a30',
  lamp: '#ffe08a', gray: '#6f7780'
};

const staticVoxels = [];
function addStatic(x, y, z, color) { staticVoxels.push({ x, y, z, color }); }
function collectVoxel(list, x, y, z, color) { list.push({ x, y, z, color }); }

/* ---------------- Harbour: water, land, quay ---------------- */
for (let x = -35; x <= 35; x++) {
  for (let z = -12; z <= 30; z++) {
    const col = Math.random() < 0.12 ? C.waterLight : ((x + z) % 2 === 0 ? C.water : C.water2);
    addStatic(x, 0, z, col);
  }
}
for (let x = -32; x <= 32; x++) {
  for (let z = -34; z <= -13; z++) {
    let col = ((x + z) % 2 === 0 ? C.grass : C.grass2);
    if (Math.random() < 0.08) col = C.dirt;
    addStatic(x, 1, z, col);
  }
}
for (let x = -28; x <= 28; x++) addStatic(x, 0, -13, C.stoneDark); // quay wall
for (let x = -26; x <= 26; x++) {
  for (let z = -16; z <= -13; z++) {
    addStatic(x, 2, z, ((x + z) % 2 === 0 ? C.dock : C.dock2));
  }
}
for (let x = -26; x <= 26; x++) addStatic(x, 2, -18, C.stone); // path

function personStatic(x, z, body) {
  addStatic(x, 3, z, C.hullBlack);
  addStatic(x, 4, z, body);
  addStatic(x, 5, z, C.skin);
  addStatic(x, 6, z, C.gold);
}

function crateStack(x, z) {
  for (let dx = 0; dx <= 1; dx++) for (let dz = 0; dz <= 1; dz++) {
    addStatic(x + dx, 3, z + dz, dx === dz ? C.wood : C.dock2);
  }
  addStatic(x, 4, z, C.woodDark);
}

function tree(x, z) {
  addStatic(x, 2, z, C.trunk);
  addStatic(x, 3, z, C.trunk);
  for (let dx = -2; dx <= 2; dx++) {
    for (let dz = -2; dz <= 2; dz++) {
      for (let dy = 4; dy <= 6; dy++) {
        if (Math.abs(dx) + Math.abs(dz) <= 2 && !(dy === 6 && Math.abs(dx) + Math.abs(dz) > 1)) {
          addStatic(x + dx, dy, z + dz, Math.random() < 0.5 ? C.green : C.green2);
        }
      }
    }
  }
}

/* ---------------- Buildings ---------------- */
function buildBuilding(cx, cz, w, d, h, roofColor) {
  const front = Math.floor(d / 2);
  for (let dx = -Math.floor(w / 2); dx <= Math.floor(w / 2); dx++) {
    for (let dz = -Math.floor(d / 2); dz <= Math.floor(d / 2); dz++) {
      for (let dy = 2; dy < 2 + h; dy++) {
        let col = ((dx + dz) % 2 === 0) ? C.brick : C.brick2;
        if (dz === front && dy % 2 === 0 && dx !== 0) col = C.yellow;
        if (dz === front && dy === 2 && dx === 0) col = C.woodDark;
        addStatic(cx + dx, dy, cz + dz, col);
      }
    }
  }
  let layerY = 2 + h, rw = w, rd = d;
  while (rw > 0 && rd > 0) {
    for (let dx = -Math.floor(rw / 2); dx <= Math.floor(rw / 2); dx++) {
      for (let dz = -Math.floor(rd / 2); dz <= Math.floor(rd / 2); dz++) {
        addStatic(cx + dx, layerY, cz + dz, roofColor);
      }
    }
    layerY++; rw -= 2; rd -= 2;
  }
  addStatic(cx + Math.floor(w / 2) - 1, 2 + h + 1, cz - Math.floor(d / 2) + 1, C.stoneDark);
}

buildBuilding(-20, -28, 6, 4, 3, C.roof);
buildBuilding(-12, -30, 5, 4, 4, '#a84a3e');
buildBuilding(-4, -28, 6, 4, 3, C.roof);
buildBuilding(4, -30, 5, 4, 4, '#a84a3e');
buildBuilding(12, -28, 6, 4, 3, C.roof);
buildBuilding(20, -30, 5, 4, 4, '#a84a3e');

/* ---------------- Lighthouse ---------------- */
for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) addStatic(-25 + dx, 2, -20 + dz, C.stoneDark);
for (let dy = 3; dy <= 9; dy++) {
  const col = dy % 2 === 0 ? C.red : C.white;
  addStatic(-26, dy, -21, col); addStatic(-25, dy, -21, col);
  addStatic(-26, dy, -20, col); addStatic(-25, dy, -20, col);
}
addStatic(-26, 10, -21, C.yellow); addStatic(-25, 10, -21, C.yellow);
addStatic(-26, 10, -20, C.yellow); addStatic(-25, 10, -20, C.yellow);
addStatic(-26, 11, -21, C.red); addStatic(-25, 11, -21, C.red);
addStatic(-26, 11, -20, C.red); addStatic(-25, 11, -20, C.red);
addStatic(-25, 12, -20, C.red);

/* ---------------- Harbour crane ---------------- */
for (let y = 3; y <= 9; y++) addStatic(15, y, -15, C.gray);
for (let z = -15; z <= -9; z++) addStatic(15, 9, z, C.gray);
addStatic(14, 8, -15, C.gray); addStatic(16, 8, -15, C.gray);
addStatic(15, 8, -14, C.gray); addStatic(15, 7, -13, C.gray);
addStatic(15, 6, -12, C.gray); addStatic(15, 5, -11, C.gray);
for (let y = 4; y <= 8; y++) addStatic(15, y, -10, C.stoneDark);
addStatic(15, 3, -10, C.gold);

/* ---------------- Dock props ---------------- */
crateStack(-6, -15); crateStack(-3, -14); crateStack(8, -15); crateStack(20, -14); crateStack(24, -15);
personStatic(-8, -14, C.blue); personStatic(-3, -15, C.red);
personStatic(6, -14, C.green); personStatic(12, -15, C.blue); personStatic(18, -14, C.red);
for (const lx of [-12, 12]) {
  addStatic(lx, 3, -14, C.gray); addStatic(lx, 4, -14, C.yellow); addStatic(lx, 5, -14, C.gray);
}
tree(-28, -23); tree(-17, -25); tree(-9, -25); tree(9, -25); tree(17, -25); tree(28, -23); tree(-22, -23);

/* ---------------- Ship ---------------- */
const shipGroup = new THREE.Group();
shipGroup.position.set(0, 0, -6);
scene.add(shipGroup);
const shipVoxels = [];

const half = { -9:1, -8:2, -7:2, -6:3, -5:3, -4:4, -3:4, -2:4, -1:4, 0:4, 1:4, 2:4, 3:4, 4:4, 5:3, 6:3, 7:2, 8:2, 9:1 };
for (let x = -9; x <= 9; x++) {
  const hw = half[x];
  for (let z = -hw; z <= hw; z++) {
    collectVoxel(shipVoxels, x, 1, z, C.hullBlack);
    collectVoxel(shipVoxels, x, 2, z, Math.abs(z) === hw ? C.gold : C.hullRed);
    collectVoxel(shipVoxels, x, 3, z, Math.abs(z) === hw ? C.gold : C.woodDark);
    collectVoxel(shipVoxels, x, 4, z, Math.abs(z) === hw ? C.wood : C.deck);
  }
  collectVoxel(shipVoxels, x, 5, hw, C.woodDark);
  collectVoxel(shipVoxels, x, 5, -hw, C.woodDark);
}
collectVoxel(shipVoxels, 10, 2, 0, C.hullRed); collectVoxel(shipVoxels, 10, 3, 0, C.gold); collectVoxel(shipVoxels, 10, 4, 0, C.deck); collectVoxel(shipVoxels, 10, 5, 0, C.woodDark);
collectVoxel(shipVoxels, -10, 2, 0, C.hullRed); collectVoxel(shipVoxels, -10, 3, 0, C.woodDark); collectVoxel(shipVoxels, -10, 4, 0, C.deck);

for (let x = -8; x <= -7; x++) { for (let z = -1; z <= 1; z++) collectVoxel(shipVoxels, x, 5, z, C.deck); }
for (let x = -8; x <= -7; x++) { collectVoxel(shipVoxels, x, 6, 2, C.woodDark); collectVoxel(shipVoxels, x, 6, -2, C.woodDark); }
for (let x = 7; x <= 8; x++) { collectVoxel(shipVoxels, x, 5, 0, C.deck); collectVoxel(shipVoxels, x, 6, 2, C.woodDark); collectVoxel(shipVoxels, x, 6, -2, C.woodDark); }

function addMast(x, top) {
  for (let y = 5; y <= top; y++) collectVoxel(shipVoxels, x, y, 0, C.woodDark);
  collectVoxel(shipVoxels, x, top + 1, 0, C.gold);
}
addMast(8, 12); addMast(2, 15); addMast(-7, 11);

for (let x = -4; x <= 2; x++) collectVoxel(shipVoxels, x, 6, 0, C.woodDark);
for (let x = 4; x <= 8; x++) collectVoxel(shipVoxels, x, 6, 0, C.woodDark);
for (let x = -9; x <= -6; x++) collectVoxel(shipVoxels, x, 6, 0, C.woodDark);

function buildSail(xStart, xEnd, yBottom, yTop) {
  for (let x = xStart; x <= xEnd; x++) {
    for (let y = yBottom; y <= yTop; y++) {
      let col = (x + y) % 2 === 0 ? C.ivory : C.sailShade;
      if (x === xStart || x === xEnd || y === yBottom || y === yTop) col = C.gold;
      if (x === xStart + 1 && y === yBottom + 2) col = C.red;
      collectVoxel(shipVoxels, x, y, 0, col);
    }
  }
}
buildSail(-4, 1, 7, 13);   // main sail
buildSail(4, 7, 7, 11);    // fore sail
buildSail(-9, -6, 7, 10);  // mizzen sail
collectVoxel(shipVoxels, 9, 9, 0, C.ivory); collectVoxel(shipVoxels, 9, 8, 0, C.ivory); collectVoxel(shipVoxels, 10, 7, 0, C.ivory); // jib

for (let i = 0; i <= 8; i++) collectVoxel(shipVoxels, 2 + i, 15 - Math.round(i * 1.25), 1, '#3a3a3a');
for (let i = 0; i <= 9; i++) collectVoxel(shipVoxels, 2 - i, 15 - Math.round(i * 1.1), 1, '#3a3a3a');

collectVoxel(shipVoxels, 0, 5, 2, C.wood); collectVoxel(shipVoxels, 0, 6, 2, C.woodDark);
collectVoxel(shipVoxels, -2, 5, -2, C.wood); collectVoxel(shipVoxels, 4, 5, 2, C.wood);
collectVoxel(shipVoxels, -1, 5, -3, C.hullBlack); collectVoxel(shipVoxels, -1, 6, -3, C.hullBlack);
collectVoxel(shipVoxels, -8, 7, 0, C.yellow); collectVoxel(shipVoxels, 7, 7, 0, C.yellow);

function shipPerson(x, z, body) {
  collectVoxel(shipVoxels, x, 5, z, C.hullBlack);
  collectVoxel(shipVoxels, x, 6, z, body);
  collectVoxel(shipVoxels, x, 7, z, C.skin);
  collectVoxel(shipVoxels, x, 8, z, C.red);
}
shipPerson(1, 2, C.blue); shipPerson(-4, -2, C.red); shipPerson(6, 2, C.green);
buildInstancedList(shipVoxels, shipGroup);

const flagGroup = new THREE.Group();
flagGroup.position.set(2, 16, 0);
shipGroup.add(flagGroup);
for (let fx = 1; fx <= 3; fx++) for (let fy = 0; fy <= 1; fy++) {
  addIndividualVoxel(flagGroup, fx, fy, 0, fx === 3 ? C.gold : C.red);
}

/* ---------------- Small boat ---------------- */
const smallBoatGroup = new THREE.Group();
smallBoatGroup.position.set(-16, 0, 10);
scene.add(smallBoatGroup);
const smallVoxels = [];
for (let x = -3; x <= 3; x++) {
  collectVoxel(smallVoxels, x, 1, 0, Math.abs(x) === 3 ? C.hullRed : C.hullBlack);
  collectVoxel(smallVoxels, x, 2, 0, C.deck);
}
for (let y = 3; y <= 6; y++) collectVoxel(smallVoxels, 0, y, 0, C.woodDark);
collectVoxel(smallVoxels, 0, 7, 0, C.gold);
for (let x = -2; x <= 1; x++) for (let y = 4; y <= 6; y++) {
  collectVoxel(smallVoxels, x, y, 0, x === -2 || x === 1 || y === 6 ? C.gold : C.ivory);
}
collectVoxel(smallVoxels, -1, 3, 0, C.blue);
collectVoxel(smallVoxels, -1, 4, 0, C.skin);
buildInstancedList(smallVoxels, smallBoatGroup);

/* ---------------- Static world ---------------- */
const staticMaterials = buildInstancedList(staticVoxels, scene);

/* ---------------- Clouds, buoys, waves, beam ---------------- */
const clouds = [];
function makeCloud(cx, cy, cz) {
  const g = new THREE.Group();
  g.position.set(cx, cy, cz);
  for (let dx = -3; dx <= 3; dx++) for (let dz = -1; dz <= 1; dz++) for (let dy = 0; dy <= 1; dy++) {
    if (Math.random() < 0.65) addIndividualVoxel(g, dx, dy, dz, C.white);
  }
  scene.add(g);
  clouds.push({ group: g, speed: 0.015 + Math.random() * 0.02 });
}
makeCloud(-25, 18, -20); makeCloud(-10, 20, -10); makeCloud(8, 19, 5);
makeCloud(20, 20, -5); makeCloud(0, 19, 20);

const buoys = [];
for (const [bx, bz, col] of [[-20, 5, C.red], [-12, 18, C.green], [18, 12, C.red], [24, -2, C.green], [10, 20, C.red]]) {
  const g = new THREE.Group();
  g.position.set(bx, 0, bz);
  addIndividualVoxel(g, 0, 0, 0, col);
  addIndividualVoxel(g, 0, 1, 0, C.white);
  scene.add(g);
  buoys.push({ group: g, phase: Math.random() * Math.PI * 2 });
}

const waves = [];
for (let i = 0; i < 16; i++) {
  const edge = i % 2 === 0 ? -11 : -1;
  const m = new THREE.Mesh(unitBox, createMaterial(C.white));
  m.position.set(-11 + i * 1.4, 0.45, edge);
  m.castShadow = false;
  scene.add(m);
  waves.push({ mesh: m, phase: Math.random() * Math.PI * 2 });
}

const beamGroup = new THREE.Group();
beamGroup.position.set(-25.5, 10.5, -20.5);
scene.add(beamGroup);
const beamMat = new THREE.MeshBasicMaterial({
  color: '#ffe27a', transparent: true, opacity: 0.14, side: THREE.DoubleSide, depthWrite: false
});
const beam = new THREE.Mesh(new THREE.ConeGeometry(2.2, 7, 20, 1, true), beamMat);
beam.rotation.x = Math.PI / 2;
beam.position.z = 2.5;
beamGroup.add(beam);

const starPositions = new Float32Array(600);
for (let i = 0; i < 200; i++) {
  starPositions[i * 3] = (Math.random() - 0.5) * 90;
  starPositions[i * 3 + 1] = 24 + Math.random() * 18;
  starPositions[i * 3 + 2] = (Math.random() - 0.5) * 90;
}
const stars = new THREE.Points(
  new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(starPositions, 3)),
  new THREE.PointsMaterial({ color: '#ffffff', size: 1.4, transparent: true, opacity: 0.85 })
);
stars.visible = false;
scene.add(stars);

/* ---------------- Day / night ---------------- */
let isNight = false;
function setMode(night) {
  isNight = night;
  scene.background = new THREE.Color(night ? '#0d1526' : '#8fc9e8');
  scene.fog.color.set(night ? '#0d1526' : '#8fc9e8');
  hemi.intensity = night ? 0.35 : 0.9;
  sun.intensity = night ? 0.45 : 1.6;
  lighthouseLight.intensity = night ? 2.5 : 0.8;
  beamMat.opacity = night ? 0.35 : 0.14;
  stars.visible = night;
  const yellowMat = materialCache.get(C.yellow);
  if (yellowMat) {
    yellowMat.emissive = new THREE.Color('#ffd54a');
    yellowMat.emissiveIntensity = night ? 1.2 : 0.15;
  }
  document.getElementById('dayNightBtn').textContent = night ? '☀️ Day' : '🌙 Night';
}

document.getElementById('autoRotateBtn').addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  document.getElementById('autoRotateBtn').textContent = controls.autoRotate ? '⏸ Pause Spin' : '▶ Auto-Spin';
});
document.getElementById('dayNightBtn').addEventListener('click', () => setMode(!isNight));
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(26, 16, 26);
  controls.target.set(0, 3, -6);
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

setMode(false);

/* ---------------- Animation ---------------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  shipGroup.position.y = Math.sin(t * 1.3) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.012;
  shipGroup.rotation.x = Math.sin(t * 1.1 + 1) * 0.008;
  flagGroup.rotation.y = Math.sin(t * 3) * 0.35;
  flagGroup.rotation.z = Math.sin(t * 4) * 0.08;

  smallBoatGroup.position.y = Math.sin(t * 1.7 + 2) * 0.1;
  smallBoatGroup.rotation.z = Math.sin(t * 1.4 + 2) * 0.015;

  for (const c of clouds) {
    c.group.position.x += c.speed;
    if (c.group.position.x > 38) c.group.position.x = -38;
  }
  for (const b of buoys) b.group.position.y = Math.sin(t * 1.5 + b.phase) * 0.12;
  for (const w of waves) w.mesh.position.y = 0.45 + Math.sin(t * 2 + w.phase) * 0.12;

  beamGroup.rotation.y = t * 0.7;

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```