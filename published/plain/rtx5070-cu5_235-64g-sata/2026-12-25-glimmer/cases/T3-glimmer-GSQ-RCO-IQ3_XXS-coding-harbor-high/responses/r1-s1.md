```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — 3D Voxel Art</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; overflow: hidden; background: #87c5e8;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 16px; left: 16px; z-index: 10; max-width: 340px;
    background: rgba(255,255,255,.72); border: 1px solid rgba(255,255,255,.6);
    border-radius: 14px; padding: 14px 16px; backdrop-filter: blur(10px);
    box-shadow: 0 8px 24px rgba(0,0,0,.15);
  }
  .panel h1 { margin: 0 0 6px; font-size: 20px; line-height: 1.2; }
  .panel p { margin: 0; font-size: 13px; line-height: 1.45; color: #334155; }
  .panel .stats { margin-top: 8px; font-size: 12px; font-weight: 600; color: #0f4c81; }
  .controls {
    position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%);
    z-index: 10; display: flex; gap: 8px; flex-wrap: wrap; justify-content: center;
  }
  button {
    border: 1px solid rgba(255,255,255,.7); background: rgba(255,255,255,.85);
    border-radius: 999px; padding: 9px 14px; font-size: 13px; font-weight: 600;
    cursor: pointer; box-shadow: 0 4px 14px rgba(0,0,0,.12);
  }
  button:hover { background: #fff; }
  .hint {
    position: absolute; bottom: 16px; right: 16px; z-index: 10;
    background: rgba(15,42,67,.65); color: white; border-radius: 10px;
    padding: 8px 11px; font-size: 12px; backdrop-filter: blur(8px);
  }
  @media (max-width: 700px) {
    .panel { max-width: calc(100vw - 32px); }
    .hint { display: none; }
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
  <p>Voxel art built from thousands of cubes: a three-masted ship at anchor,
     animated water, piers, warehouses, a lighthouse, and a working harbour quay.</p>
  <div class="stats" id="stats">Building scene…</div>
</div>

<div class="controls">
  <button id="resetBtn">Reset view</button>
  <button id="dayNightBtn">Night</button>
  <button id="rotateBtn">Auto-rotate: off</button>
</div>

<div class="hint">Drag: orbit &nbsp;•&nbsp; Scroll: zoom &nbsp;•&nbsp; Right-drag: pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- helpers ---------- */
const pick = (arr, x, y, z) => arr[Math.abs(x * 31 + y * 17 + z * 13) % arr.length];
function addVoxel(map, x, y, z, color) { map.set(`${x}|${y}|${z}`, { x, y, z, color }); }
function box(map, x1, y1, z1, x2, y2, z2, colors) {
  for (let x = x1; x <= x2; x++)
    for (let y = y1; y <= y2; y++)
      for (let z = z1; z <= z2; z++)
        addVoxel(map, x, y, z, Array.isArray(colors) ? pick(colors, x, y, z) : colors);
}
function lineVoxel(map, x1, y1, z1, x2, y2, z2, color) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
  if (!steps) { addVoxel(map, x1, y1, z1, color); return; }
  for (let i = 0; i <= steps; i++)
    addVoxel(map, Math.round(x1 + (x2 - x1) * i / steps),
                   Math.round(y1 + (y2 - y1) * i / steps),
                   Math.round(z1 + (z2 - z1) * i / steps), color);
}

function makeInstancedMesh(voxels, material) {
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), material, voxels.length);
  const dummy = new THREE.Object3D();
  voxels.forEach((v, i) => {
    dummy.position.set(v.x, v.y, v.z);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, new THREE.Color(v.color));
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true; mesh.receiveShadow = true; mesh.frustumCulled = false;
  return mesh;
}

/* ---------- ship ---------- */
const shipMap = new Map();

for (let x = -12; x <= 12; x++) {
  let half = x <= -10 ? x + 13 : x >= 10 ? 13 - x : 3; // tapered bow & stern
  for (let y = 0; y <= 2; y++)
    for (let z = -half; z <= half; z++)
      addVoxel(shipMap, x, y, z, y === 0 ? 0x4a2e15 : y === 1 ? pick([0x6b3f1e, 0x74451f], x, y, z) : 0x8a5a2a);
  for (let z = -half; z <= half; z++) addVoxel(shipMap, x, 3, z, pick([0xc79a5a, 0xb88a4e], x, 3, z));
  if (x >= -10 && x <= 10) {
    addVoxel(shipMap, x, 4, -half, 0xf2e8d8);
    addVoxel(shipMap, x, 4,  half, 0xf2e8d8);
  }
}
for (let y = 3; y <= 7; y++) addVoxel(shipMap, -13, y, 0, 0x4a2e15); // bow pole

function addMast(x, top) { for (let y = 4; y <= top; y++) addVoxel(shipMap, x, y, 0, 0x3f2a14); }
addMast(0, 22); addMast(-8, 19); addMast(8, 16);

function sail(x, zMin, zMax, yMin, yMax) {
  for (let z = zMin; z <= zMax; z++)
    for (let y = yMin; y <= yMax; y++) {
      const border = z === zMin || z === zMax || y === yMin || y === yMax;
      addVoxel(shipMap, x, y, z, border ? 0xd9c49a : (Math.abs(z * 7 + y * 3) % 9 === 0 ? 0xe3d2a8 : pick([0xfbf6e9, 0xf3ecd8], x, y, z)));
    }
}
sail(0, -5, 5, 10, 19); sail(-8, -4, 4, 9, 17); sail(8, -3, 3, 8, 14);
sail(0, -3, 3, 20, 23); sail(-8, -2, 2, 18, 21);

function addYard(x, y, half) { for (let z = -half; z <= half; z++) addVoxel(shipMap, x, y, z, 0x3f2a14); }
addYard(0, 20, 3); addYard(0, 14, 5); addYard(0, 9, 5);
addYard(-8, 18, 2); addYard(-8, 13, 4); addYard(-8, 8, 4);
addYard(8, 15, 3); addYard(8, 11, 3); addYard(8, 7, 3);

for (let x = -12; x <= -8; x++) { // jib sail
  const top = 9 - (-8 - x);
  for (let y = 5; y <= top; y++) addVoxel(shipMap, x, y, 0, y === 5 || y === top ? 0xd9c49a : 0xfbf6e9);
}

for (let y = 23; y <= 25; y++) addVoxel(shipMap, 0, y, 0, 0x3f2a14);
box(shipMap, 0, 24, 1, 0, 25, 2, 0xc13a2e); // flag

box(shipMap, 7, 4, -2, 11, 6, 2, 0xf5f0e6);       // stern cabin
box(shipMap, 6, 7, -3, 12, 7, 3, 0x9e3328);      // roof
for (const x of [8, 10]) { addVoxel(shipMap, x, 5, 2, 0x273d5e); addVoxel(shipMap, x, 5, -2, 0x273d5e); }
addVoxel(shipMap, 10, 8, 0, 0x777777); addVoxel(shipMap, 10, 9, 0, 0x777777);

function barrel(x, z) { addVoxel(shipMap, x, 4, z, 0x7a4a24); addVoxel(shipMap, x, 5, z, 0x5d3a1a); }
barrel(-5, 2); barrel(-5, -2); barrel(3, 2); barrel(3, -2); barrel(-3, 1);
box(shipMap, -6, 4, -1, -5, 5, 0, [0xb87a3f, 0x9e6a35]);
box(shipMap, 4, 4, -1, 5, 4, 0, 0xb87a3f);
box(shipMap, -3, 4, 2, -2, 4, 2, 0x222222); box(shipMap, -3, 4, -2, -2, 4, -2, 0x222222); // cannons

function person(x, z, coat) {
  addVoxel(shipMap, x, 4, z, coat); addVoxel(shipMap, x, 5, z, coat);
  addVoxel(shipMap, x, 6, z, 0xe8b88a); addVoxel(shipMap, x, 7, z, 0x222222);
}
person(-4, 1, 0x274a7a); person(2, -1, 0xc13a2e); person(9, 0, 0x6b4a2a); person(-1, 1, 0x3e6b3e);

lineVoxel(shipMap, 0, 22, 0, -12, 7, 0, 0x222222);
lineVoxel(shipMap, 0, 22, 0, 12, 7, 0, 0x222222);
lineVoxel(shipMap, -8, 19, 0, -13, 7, 0, 0x222222);
lineVoxel(shipMap, -8, 19, 0, 0, 22, 0, 0x222222);
lineVoxel(shipMap, 8, 16, 0, 12, 7, 0, 0x222222);
lineVoxel(shipMap, 0, 22, 0, -3, 4, 3, 0x222222);
lineVoxel(shipMap, 0, 22, 0, -3, 4, -3, 0x222222);
lineVoxel(shipMap, -8, 19, 0, -10, 4, 3, 0x222222);
lineVoxel(shipMap, -8, 19, 0, -10, 4, -3, 0x222222);

/* ---------- harbour world ---------- */
const worldMap = new Map(), windowMap = new Map();

for (let x = -40; x <= 40; x++)
  for (let z = 15; z <= 40; z++) {
    addVoxel(worldMap, x, 0, z, pick([0x6b4f35, 0x74553c, 0x5e4630], x, 0, z));
    if (z <= 18) addVoxel(worldMap, x, 1, z, pick([0x8f8f8f, 0x7f7f7f, 0x9a9a9a], x, 1, z));
    else addVoxel(worldMap, x, 1, z, pick([0x4a9e3f, 0x57b04a, 0x3e8f38, 0x6ab84d], x, 1, z));
  }
for (let x = -40; x <= 40; x++) addVoxel(worldMap, x, 0, 14, pick([0xdcc27a, 0xd9c07a, 0xe0c98a], x, 0, 14));
for (let x = -40; x <= 40; x++) addVoxel(worldMap, x, 2, 15, 0x6a6a6a);
for (let x = -36; x <= 36; x += 6) addVoxel(worldMap, x, 3, 15, 0xc13a2e);

function pier(x1, x2, z1, z2) {
  box(worldMap, x1, 1, z1, x2, 1, z2, [0x5d3a1a, 0x4a2e15]);
  box(worldMap, x1, 2, z1, x2, 2, z2, [0xb87a3f, 0x9e6a35]);
}
pier(-13, -11, 0, 15); pier(18, 20, 5, 15);

function house(x1, z1, x2, z2, height, wall, roof) {
  box(worldMap, x1, 2, z1, x2, 1 + height, z2, wall);
  const mid = Math.floor((x1 + x2) / 2);
  addVoxel(worldMap, mid, 2, z1, 0x5d3a1a);
  for (let x = x1 + 1; x < x2; x += 2) {
    addVoxel(windowMap, x, 3, z1, 0x243a5a); addVoxel(windowMap, x, 3, z2, 0x243a5a);
    if (height >= 4) { addVoxel(windowMap, x, 5, z1, 0x243a5a); addVoxel(windowMap, x, 5, z2, 0x243a5a); }
  }
  let cx1 = x1, cx2 = x2, cz1 = z1, cz2 = z2, y = 2 + height;
  for (let level = 0; level < 3; level++) {
    if (cx1 > cx2 || cz1 > cz2) break;
    box(worldMap, cx1, y, cz1, cx2, y, cz2, pick ? roof : roof);
    cx1++; cx2--; cz1++; cz2--; y++;
  }
  addVoxel(worldMap, x2 - 1, 2 + height, z1 + 1, 0x777777);
  addVoxel(worldMap, x2 - 1, 3 + height, z1 + 1, 0x777777);
}
house(-30, 22, -22, 31, 5, 0xa84a3a, 0x45454f);
house(-18, 22, -10, 31, 4, 0xc9a86b, 0x3f3f4a);
house(-4, 24, 4, 33, 4, 0x7a8aa0, 0x4a4a55);
house(10, 22, 16, 28, 3, 0xf2e6c8, 0xa83c30);
house(20, 22, 26, 28, 3, 0xf5f0e6, 0x3e6b3e);
house(30, 22, 36, 28, 3, 0xe8a86a, 0x6b4a2a);
house(12, 32, 18, 38, 3, 0xd8c8a8, 0x8a3a2e);
house(-32, 32, -26, 38, 3, 0xbfa88a, 0x5a3a2a);
house(-12, 34, -6, 39, 3, 0xe8e0d0, 0x4a5a6a);

// lighthouse
for (let y = 2; y <= 11; y++) {
  const c = (y === 4 || y === 5 || y === 8 || y === 9) ? 0xc13a2e : 0xf5f0e6;
  box(worldMap, 34, y, 17, 35, y, 18, c);
}
box(worldMap, 34, 12, 17, 35, 12, 18, 0x222222);
addVoxel(worldMap, 34, 13, 17, 0xffd76a); addVoxel(worldMap, 34, 13, 18, 0xffd76a);
addVoxel(worldMap, 34, 14, 17, 0x222222);

// crane
box(worldMap, -7, 2, 16, -5, 2, 18, 0x55565a);
for (let y = 2; y <= 9; y++) addVoxel(worldMap, -6, y, 17, 0x3a3f45);
for (let x = -12; x <= -5; x++) addVoxel(worldMap, x, 9, 17, 0x3a3f45);
lineVoxel(worldMap, -5, 2, 17, -12, 9, 17, 0x222222);
for (let y = 5; y <= 8; y++) addVoxel(worldMap, -11, y, 17, 0x222222);
addVoxel(worldMap, -11, 4, 17, 0xc13a2e);
box(worldMap, -4, 8, 17, -3, 9, 17, 0x3a3f45);

function crate(x, z, base = 2) { box(worldMap, x, base, z, x + 1, base + 1, z + 1, [0xb87a3f, 0x9e6a35]); }
function barrelQ(x, z, base = 2) { addVoxel(worldMap, x, base, z, 0x7a4a24); addVoxel(worldMap, x, base + 1, z, 0x5d3a1a); }
crate(-20, 16); crate(-14, 16); crate(9, 16); crate(23, 16); crate(-12, 10, 3); crate(19, 10, 3);
barrelQ(-16, 17); barrelQ(11, 17); barrelQ(26, 17); barrelQ(-5, 19);

function lamp(x) {
  for (let y = 2; y <= 5; y++) addVoxel(worldMap, x, y, 16, 0x222222);
  addVoxel(worldMap, x, 6, 16, 0xffd76a); addVoxel(worldMap, x, 7, 16, 0x222222);
}
lamp(-22); lamp(-8); lamp(14); lamp(26);

function tree(x, z) {
  for (let y = 2; y <= 4; y++) addVoxel(worldMap, x, y, z, 0x6b4a2a);
  for (let dy = 5; dy <= 7; dy++)
    for (let dx = -2; dx <= 2; dx++)
      for (let dz = -2; dz <= 2; dz++)
        if (dx * dx + dz * dz <= 4) addVoxel(worldMap, x + dx, dy, z + dz, pick([0x3e8f38, 0x57b04a, 0x2f7a2e], x + dx, dy, z + dz));
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) addVoxel(worldMap, x + dx, 8, z + dz, 0x3e8f38);
}
tree(-35, 35); tree(-20, 35); tree(8, 35); tree(24, 35); tree(38, 35); tree(-35, 24); tree(38, 24);

// small rowboat
for (let x = 14; x <= 19; x++) {
  const zs = (x === 14 || x === 19) ? [6] : [5, 6, 7];
  zs.forEach(z => { addVoxel(worldMap, x, 0, z, 0x4a2e15); addVoxel(worldMap, x, 1, z, 0x6b3f1e); });
  if (zs.length > 1) addVoxel(worldMap, x, 2, 6, 0xc79a5a);
}
for (let y = 2; y <= 5; y++) addVoxel(worldMap, 16, y, 6, 0x3f2a14);
addVoxel(worldMap, 16, 3, 6, 0xfbf6e9); addVoxel(worldMap, 16, 4, 6, 0xfbf6e9);

/* ---------- scene ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c5e8);
scene.fog = new THREE.Fog(0x87c5e8, 60, 140);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 200);
camera.position.set(30, 18, 32);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 5, 2);
controls.enableDamping = true; controls.dampingFactor = 0.06;
controls.minDistance = 10; controls.maxDistance = 100;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotateSpeed = 1.0;

const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x8a6a4a, 0.9); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffe3b0, 2.2);
sun.position.set(30, 45, 25); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50; sun.shadow.camera.right = 50;
sun.shadow.camera.top = 50; sun.shadow.camera.bottom = -50;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 120;
scene.add(sun);
const lighthouseLight = new THREE.PointLight(0xffd76a, 0, 35, 1.4);
lighthouseLight.position.set(34.5, 13.5, 17.5); scene.add(lighthouseLight);

const stdMat = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0.05 });
scene.add(makeInstancedMesh(Array.from(worldMap.values()), stdMat));

const windowVoxels = Array.from(windowMap.values());
const windowMesh = makeInstancedMesh(windowVoxels,
  new THREE.MeshStandardMaterial({ roughness: 0.4, metalness: 0.1 }));
scene.add(windowMesh);

const shipGroup = new THREE.Group();
shipGroup.add(makeInstancedMesh(Array.from(shipMap.values()), stdMat));
shipGroup.position.y = -0.7; scene.add(shipGroup);

// animated water
const waterData = [];
for (let x = -40; x <= 40; x++)
  for (let z = -40; z <= 13; z++)
    waterData.push({ x, z, color: Math.abs(x + z) % 17 === 0 ? 0xeaf6ff : Math.abs(x * 7 + z * 11) % 3 === 0 ? 0x2a6ea8 : 0x3590c8 });
const waterMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1),
  new THREE.MeshStandardMaterial({ roughness: 0.55, metalness: 0.1 }), waterData.length);
waterMesh.castShadow = false; waterMesh.receiveShadow = true; waterMesh.frustumCulled = false;
waterData.forEach((w, i) => waterMesh.setColorAt(i, new THREE.Color(w.color)));
if (waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate = true;
scene.add(waterMesh);
const waterDummy = new THREE.Object3D();
function updateWater(t) {
  waterData.forEach((w, i) => {
    waterDummy.position.set(w.x, Math.sin(w.x * 0.3 + t) * 0.15 + Math.cos(w.z * 0.4 + t * 1.2) * 0.15, w.z);
    waterDummy.updateMatrix(); waterMesh.setMatrixAt(i, waterDummy.matrix);
  });
  waterMesh.instanceMatrix.needsUpdate = true;
}
updateWater(0);

// buoys
const buoyGroups = [];
[[ -15, -5, 0xc13a2e ], [ 15, -10, 0xf5b42e ], [ 8, 10, 0xc13a2e ]].forEach(([bx, bz, col]) => {
  const voxels = [
    { x: 0, y: 0, z: 0, color: col }, { x: 1, y: 0, z: 0, color: col },
    { x: 0, y: 0, z: 1, color: col }, { x: 1, y: 0, z: 1, color: col },
    { x: 0, y: 1, z: 0, color: 0xffd76a }, { x: 1, y: 1, z: 1, color: 0xffd76a }
  ];
  const g = new THREE.Group(); g.position.set(bx, -0.6, bz);
  g.add(makeInstancedMesh(voxels, stdMat)); scene.add(g); buoyGroups.push(g);
});

// clouds
const cloudVoxels = [];
[[-20, 26, -10], [10, 28, -20], [25, 27, 10], [-30, 29, 20]].forEach(([cx, cy, cz]) => {
  for (let dx = 0; dx < 5; dx++) for (let dz = 0; dz < 3; dz++)
    cloudVoxels.push({ x: cx + dx, y: cy, z: cz + dz, color: dx === 0 || dx === 4 ? 0xd9e2e8 : 0xffffff });
  for (let dx = 1; dx < 4; dx++) for (let dz = 0; dz < 3; dz += 2)
    cloudVoxels.push({ x: cx + dx, y: cy + 1, z: cz + dz, color: 0xffffff });
});
const cloudGroup = new THREE.Group();
cloudGroup.add(makeInstancedMesh(cloudVoxels,
  new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 })));
scene.add(cloudGroup);

// stars & moon
const starGeo = new THREE.BufferGeometry();
const starPos = [];
for (let i = 0; i < 400; i++)
  starPos.push((Math.random() - 0.5) * 160, 18 + Math.random() * 45, (Math.random() - 0.5) * 160);
starGeo.setAttribute('position', new THREE.Float32BufferAttribute(starPos, 3));
const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({ size: 1.3, transparent: true, opacity: 0, depthWrite: false }));
scene.add(stars);
const moon = new THREE.Mesh(new THREE.SphereGeometry(3, 20, 20), new THREE.MeshBasicMaterial({ color: 0xf5f0e0 }));
moon.position.set(45, 40, -45); moon.visible = false; scene.add(moon);

document.getElementById('stats').textContent =
  `${(worldMap.size + shipMap.size + windowMap.size + waterData.length).toLocaleString()} voxels`;

/* ---------- UI ---------- */
let isNight = false;
function setNight(night) {
  isNight = night;
  sun.intensity = night ? 0.35 : 2.2; sun.color.set(night ? 0x8fb0ff : 0xffe3b0);
  hemi.intensity = night ? 0.25 : 0.9;
  scene.background.set(night ? 0x0d1a33 : 0x87c5e8);
  scene.fog.color.set(night ? 0x0d1a33 : 0x87c5e8);
  stars.material.opacity = night ? 1 : 0; stars.visible = night;
  moon.visible = night;
  windowVoxels.forEach((v, i) => windowMesh.setColorAt(i, new THREE.Color(night ? 0xffd76a : 0x243a5a)));
  if (windowMesh.instanceColor) windowMesh.instanceColor.needsUpdate = true;
  document.getElementById('dayNightBtn').textContent = night ? 'Day' : 'Night';
}
document.getElementById('dayNightBtn').addEventListener('click', () => setNight(!isNight));
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(30, 18, 32); controls.target.set(0, 5, 2);
});
document.getElementById('rotateBtn').addEventListener('click', (e) => {
  controls.autoRotate = !controls.autoRotate;
  e.target.textContent = `Auto-rotate: ${controls.autoRotate ? 'on' : 'off'}`;
});

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ---------- animation ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  updateWater(t);
  shipGroup.position.y = -0.7 + Math.sin(t * 0.9) * 0.18;
  shipGroup.rotation.z = Math.sin(t * 0.6) * 0.018;
  shipGroup.rotation.x = Math.cos(t * 0.8) * 0.012;
  buoyGroups.forEach((g, i) => {
    g.position.y = -0.6 + Math.sin(t * 1.2 + i * 1.7) * 0.18;
    g.rotation.z = Math.sin(t + i) * 0.08;
  });
  cloudGroup.position.x = Math.sin(t * 0.07) * 6;
  cloudGroup.position.y = Math.sin(t * 0.12) * 0.6;
  lighthouseLight.intensity = isNight ? 12 + Math.sin(t * 5) * 6 : 0;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```