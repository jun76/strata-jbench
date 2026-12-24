```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>A Sailing Ship Calling at a Harbor — Voxel Scene</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; overflow: hidden; font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: #87c9e8; }
  #scene-container { position: fixed; inset: 0; }
  canvas { display: block; }

  .card {
    position: fixed; z-index: 10;
    background: rgba(10, 28, 44, 0.62);
    color: #fff;
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 16px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.25);
  }
  .title-card { top: 18px; left: 18px; padding: 16px 18px; max-width: 360px; pointer-events: none; }
  .title-card h1 { margin: 0 0 6px; font-size: 22px; line-height: 1.15; letter-spacing: -0.02em; }
  .title-card p { margin: 0; font-size: 13.5px; line-height: 1.5; color: #d8ecff; }
  .badge {
    display: inline-block; margin-bottom: 10px; padding: 4px 8px;
    border-radius: 999px; background: #ffcf5c; color: #3a2700;
    font-size: 11px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase;
  }
  .meta { margin-top: 10px; font-size: 12px; color: #aedcff; }

  .hint {
    left: 18px; bottom: 18px; padding: 10px 14px;
    font-size: 13px; color: #eaf6ff; pointer-events: none;
  }
  .hint b { color: #ffcf5c; }

  .controls {
    right: 18px; bottom: 18px; padding: 10px;
    display: flex; gap: 8px; align-items: center;
  }
  button {
    appearance: none; border: 1px solid rgba(255,255,255,0.25);
    background: rgba(255,255,255,0.12); color: white;
    padding: 9px 12px; border-radius: 10px; cursor: pointer;
    font: 600 13px/1 inherit; transition: all .15s ease;
  }
  button:hover { background: #ffcf5c; color: #2b1c00; border-color: #ffcf5c; transform: translateY(-1px); }
  button.active { background: #ffcf5c; color: #2b1c00; border-color: #ffcf5c; }

  @media (max-width: 640px) {
    .title-card { max-width: calc(100vw - 36px); }
    .hint { display: none; }
  }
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

<div id="scene-container"></div>

<div class="card title-card">
  <span class="badge">Voxel Harbor</span>
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>A tall ship moored off the quay, sails full, with a striped lighthouse, timber pier, cottages, crates, rowboat and gulls — built entirely from voxels.</p>
  <div class="meta">Voxels: <b id="voxelCount">—</b> &nbsp;•&nbsp; Golden-hour light</div>
</div>

<div class="card hint"><b>Drag</b> to orbit &nbsp;•&nbsp; <b>Scroll</b> to zoom &nbsp;•&nbsp; <b>Right-drag</b> to pan</div>

<div class="card controls">
  <button id="focusShip">Focus Ship</button>
  <button id="rotateToggle" class="active">Auto-Rotate: On</button>
  <button id="resetView">Reset View</button>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene ---------- */
const container = document.getElementById('scene-container');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c9e8);
scene.fog = new THREE.Fog(0xa8d8f0, 62, 115);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 300);
camera.position.set(24, 18, 30);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 3);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 85;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.7;

scene.add(new THREE.HemisphereLight(0xbfe8ff, 0x8a6a4a, 1.0));
const sun = new THREE.DirectionalLight(0xffd9a8, 2.4);
sun.position.set(22, 32, 14);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -42; sun.shadow.camera.right = 42;
sun.shadow.camera.top = 42; sun.shadow.camera.bottom = -42;
sun.shadow.camera.far = 90;
sun.shadow.bias = -0.0005;
scene.add(sun);

/* ---------- Deterministic random + voxel helpers ---------- */
let _seed = 123456789;
function rand() { _seed = (_seed * 1664525 + 1013904223) >>> 0; return _seed / 4294967296; }
function pick(arr) { return arr[Math.floor(rand() * arr.length)]; }

function setVoxel(map, x, y, z, color) {
  map.set(`${x},${y},${z}`, { x, y, z, color });
}
function fillBox(map, x1, y1, z1, x2, y2, z2, color) {
  const xa = Math.min(x1, x2), xb = Math.max(x1, x2);
  const ya = Math.min(y1, y2), yb = Math.max(y1, y2);
  const za = Math.min(z1, z2), zb = Math.max(z1, z2);
  for (let x = xa; x <= xb; x++) for (let y = ya; y <= yb; y++) for (let z = za; z <= zb; z++)
    setVoxel(map, x, y, z, color);
}
function lineVoxels(map, x1, y1, z1, x2, y2, z2, color = 0x22201e) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
  if (!steps) return;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    setVoxel(map, Math.round(x1 + (x2 - x1) * t), Math.round(y1 + (y2 - y1) * t), Math.round(z1 + (z2 - z1) * t), color);
  }
}
function buildInstanced(map) {
  const geometry = new THREE.BoxGeometry(1, 1, 1);
  const material = new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0.02 });
  const mesh = new THREE.InstancedMesh(geometry, material, map.size);
  const dummy = new THREE.Object3D();
  const color = new THREE.Color();
  let i = 0;
  for (const v of map.values()) {
    dummy.position.set(v.x, v.y, v.z);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(1, 1, 1);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, color.set(v.color));
    i++;
  }
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

/* ---------- Small builders ---------- */
function addPerson(map, x, y, z, shirt, pants, skin = 0xe8b88a, hat = null) {
  setVoxel(map, x, y, z, pants);
  setVoxel(map, x, y + 1, z, pants);
  setVoxel(map, x, y + 2, z, shirt);
  setVoxel(map, x, y + 2, z - 1, shirt);
  setVoxel(map, x, y + 2, z + 1, shirt);
  setVoxel(map, x, y + 3, z, skin);
  if (hat) setVoxel(map, x, y + 4, z, hat);
}
function addBarrel(map, x, y, z) {
  setVoxel(map, x, y, z, 0x8a5a2e);
  setVoxel(map, x, y + 1, z, 0x7a4f28);
}
function addLamp(map, x, z, baseY = 1) {
  setVoxel(map, x, baseY + 1, z, 0x3a3a3a);
  setVoxel(map, x, baseY + 2, z, 0x3a3a3a);
  setVoxel(map, x, baseY + 3, z, 0x3a3a3a);
  setVoxel(map, x, baseY + 4, z, 0xffd24a);
  setVoxel(map, x, baseY + 5, z, 0x3a3a3a);
}
function addTree(map, x, z, baseY = 0) {
  setVoxel(map, x, baseY + 1, z, 0x6b4423);
  setVoxel(map, x, baseY + 2, z, 0x6b4423);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) for (let dy = 3; dy <= 4; dy++) {
    if (dy === 4 && Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;
    setVoxel(map, x + dx, baseY + dy, z + dz, pick([0x4f9640, 0x5da24a, 0x6cb85a]));
  }
  setVoxel(map, x, baseY + 5, z, 0x6cb85a);
}
function buildHouse(map, cx, cz, w, d, h, wall, roof) {
  const x1 = cx - Math.floor(w / 2), x2 = x1 + w - 1;
  const z1 = cz - Math.floor(d / 2), z2 = z1 + d - 1;
  for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) for (let y = 1; y <= h; y++)
    setVoxel(map, x, y, z, wall);
  const dx = Math.floor((x1 + x2) / 2);
  setVoxel(map, dx, 1, z2, 0x5a3a22);
  setVoxel(map, dx, 2, z2, 0x6b4423);
  for (let wx = x1 + 1; wx <= x2 - 1; wx += 2) if (wx !== dx && h >= 3) setVoxel(map, wx, 3, z2, 0xffd24a);
  if (h >= 3) setVoxel(map, x2, 3, Math.floor((z1 + z2) / 2), 0xffd24a);
  let rx1 = x1, rx2 = x2, rz1 = z1, rz2 = z2, ry = h + 1;
  while (rx1 <= rx2 && rz1 <= rz2) {
    for (let x = rx1; x <= rx2; x++) for (let z = rz1; z <= rz2; z++) setVoxel(map, x, ry, z, roof);
    rx1++; rx2--; rz1++; rz2--; ry++;
  }
  setVoxel(map, x1 + 1, h + 1, z1 + 1, 0x8a4a3a);
  setVoxel(map, x1 + 1, h + 2, z1 + 1, 0x8a4a3a);
  setVoxel(map, x1 + 1, h + 3, z1 + 1, 0x6a3a2e);
}
function addSail(map, x1, x2, y1, y2) {
  for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) {
    let c = 0xf7f1dd;
    if (y % 2 === 0) c = 0xefe6c8;
    if (x % 3 === 0) c = 0xd9cfb0;
    if (y === y1) c = 0x8a7a5a;
    if (y === y2) c = 0xb8aa84;
    setVoxel(map, x, y, 0, c);
  }
  for (let x = x1 - 1; x <= x2 + 1; x++) {
    setVoxel(map, x, y2 + 1, 0, 0x6b4423);
    setVoxel(map, x, y1 - 1, 0, 0x6b4423);
  }
}
function addMast(map, x, topY, nestY) {
  for (let y = 4; y <= topY; y++) setVoxel(map, x, y, 0, y % 3 === 0 ? 0x5a3a22 : 0x6b4423);
  fillBox(map, x - 1, nestY, -1, x + 1, nestY, 1, 0x5a3a22);
  setVoxel(map, x, topY + 1, 0, 0x4a2f18);
}

/* ---------- World: sea, land, quay, town ---------- */
const world = new Map();
const waterColors = [0x1e6f9e, 0x2a90c2, 0x3aa8d8, 0x5bb8e6, 0x17749e];
const grassColors = [0x5da24a, 0x4f9640, 0x6cb85a];
const sandColors  = [0xe8d9a0, 0xd9c07a, 0xe6cf8a];
const stoneColors  = [0x8a8a8a, 0x7a7a7a, 0x999999, 0x8f8f8f];
const woodColors   = [0x8b5e34, 0x9c6b3f, 0x7a4f28];

for (let x = -30; x <= 30; x++) for (let z = 2; z <= 24; z++) {
  setVoxel(world, x, 0, z, pick(waterColors));
  if (rand() < 0.05) setVoxel(world, x, 1, z, 0xbfeaff);
  else if (rand() < 0.03) setVoxel(world, x, 1, z, 0xffffff);
}
for (let x = -30; x <= 30; x++) for (let z = -20; z <= 2; z++) {
  setVoxel(world, x, 0, z, z >= 0 ? pick(sandColors) : (rand() < 0.14 ? 0xa88a5a : pick(grassColors)));
  if (z < -2 && rand() < 0.008) setVoxel(world, x, 1, z, pick([0xff6b9d, 0xffd24a, 0xffffff, 0xc94f6a]));
}
// Quay
for (let x = -18; x <= 18; x++) for (let z = -2; z <= 2; z++) setVoxel(world, x, 1, z, pick(stoneColors));
for (let x = -16; x <= 16; x += 4) { setVoxel(world, x, 2, 2, 0x3a3a3a); setVoxel(world, x, 2, -2, 0x3a3a3a); }
// Pier
for (let x = 10; x <= 12; x++) for (let z = 2; z <= 14; z++) setVoxel(world, x, 1, z, pick(woodColors));
for (const px of [10, 12]) for (const pz of [3, 7, 11, 14]) setVoxel(world, px, 0, pz, 0x4a2f18);
for (let z = 3; z <= 13; z += 2) { setVoxel(world, 10, 2, z, 0x4a2f18); setVoxel(world, 12, 2, z, 0x4a2f18); }
// Town
buildHouse(world, -22, -12, 6, 5, 4, 0xf2ead8, 0xa13d2e);
buildHouse(world, -16, -13, 5, 4, 3, 0xd9c9a8, 0x5a4a6a);
buildHouse(world, -10, -11, 6, 5, 5, 0xe8ddd0, 0xc25a3a);
buildHouse(world,  -3, -13, 5, 4, 3, 0xc9d8c9, 0x8a5a3a);
buildHouse(world,   3, -12, 7, 5, 4, 0xf0e6d0, 0xa13d2e);
buildHouse(world,  10, -13, 5, 5, 4, 0xe3cfae, 0x6a4a7a);
buildHouse(world,  16, -11, 6, 4, 3, 0xf2ede3, 0xa13d2e);
buildHouse(world,  22, -12, 5, 5, 4, 0xd8c2b0, 0x5e6a3a);
buildHouse(world,  26, -10, 4, 4, 3, 0xe8dcc8, 0x8a4a3a);
buildHouse(world,  13,  -6, 10, 6, 4, 0x9c6b3f, 0x4a5568); // warehouse
buildHouse(world, -20, -17, 5, 4, 3, 0xe8ddd0, 0x8a5a3a);
buildHouse(world,   8, -17, 6, 4, 4, 0xf2ead8, 0xa13d2e);
// Hills behind the town
[[-12, -19, 4], [14, -19, 5]].forEach(([cx, cz, mh]) => {
  for (let dx = -8; dx <= 8; dx++) for (let dz = -3; dz <= 3; dz++) {
    const h = Math.max(0, mh - Math.round(Math.abs(dx) / 3) - Math.abs(dz));
    for (let y = 1; y <= h; y++) setVoxel(world, cx + dx, y, cz + dz, pick([0x4f9640, 0x5da24a, 0x6b8a4a]));
  }
});
// Lighthouse
const lx = -24, lz = -8;
fillBox(world, lx - 2, 1, lz - 2, lx + 2, 2, lz + 2, 0x8a8a8a);
for (let y = 3; y <= 12; y++) {
  const c = Math.floor((y - 3) / 2) % 2 === 0 ? 0xf4f0e6 : 0xc93b2e;
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) setVoxel(world, lx + dx, y, lz + dz, c);
}
fillBox(world, lx - 2, 13, lz - 2, lx + 2, 13, lz + 2, 0x222222);
fillBox(world, lx - 1, 14, lz - 1, lx + 1, 14, lz + 1, 0xffdf6b);
fillBox(world, lx - 1, 15, lz - 1, lx + 1, 15, lz + 1, 0x2a2a3a);
setVoxel(world, lx, 16, lz, 0x2a2a3a);
// Trees, lamps, props, people
[[-20, -4], [-14, -6], [-5, -4], [6, -4], [20, -4], [-28, -3], [27, -4], [-1, -16], [12, -17]].forEach(([x, z]) => addTree(world, x, z));
addLamp(world, -14, 0, 1); addLamp(world, 14, -1, 1); addLamp(world, -8, -1, 1); addLamp(world, 11, 13, 1);
fillBox(world, -12, 2, -1, -11, 2, 0, 0xa87c46);
fillBox(world, -12, 3, -1, -11, 3, 0, 0xb89355);
addBarrel(world, -13, 2, -1); addBarrel(world, -13, 2, 1);
fillBox(world, 10, 2, 4, 11, 2, 5, 0xa87c46);
addBarrel(world, 11, 2, 7);
addPerson(world, -4, 2, 0, 0x2e7d7a, 0x3a3a4a);
addPerson(world, 6, 2, 1, 0xc94f3d, 0x4a3a2a, 0xe8b88a, 0x222222);
addPerson(world, 11, 2, 5, 0xe8b93a, 0x3a3a4a);
// Rocks, buoys, small dinghy
for (let i = 0; i < 28; i++) {
  const x = Math.round(-28 + rand() * 9), z = Math.round(6 + rand() * 12);
  setVoxel(world, x, 0, z, 0x7a7a7a);
  if (rand() < 0.5) setVoxel(world, x, 1, z, 0x8a8a8a);
}
function addBuoy(x, z) { setVoxel(world, x, 0, z, 0xf2f2f2); setVoxel(world, x, 1, z, 0xc93b2e); }
addBuoy(-14, 8); addBuoy(3, 20); addBuoy(18, 7);
for (let x = 19; x <= 22; x++) { setVoxel(world, x, 1, 18, 0x6e4426); setVoxel(world, x, 1, 20, 0x6e4426); }
setVoxel(world, 19, 1, 19, 0x6e4426); setVoxel(world, 22, 1, 19, 0x6e4426); setVoxel(world, 20, 1, 19, 0xa87c46);

/* ---------- Ship ---------- */
const shipMap = new Map();
const halfMap = { '-10':1, '-9':2, '-8':2, '-7':2, '-6':3, '-5':3, '-4':3, '-3':3, '-2':3, '-1':3, '0':3, '1':3, '2':3, '3':3, '4':3, '5':3, '6':3, '7':3, '8':2, '9':2, '10':1 };
for (let x = -10; x <= 10; x++) {
  const half = halfMap[x];
  for (let z = -half + 1; z <= half - 1; z++) setVoxel(shipMap, x, 0, z, 0x3d2113);
  for (let y = 1; y <= 3; y++) {
    const c = y === 1 ? 0x432512 : (y === 2 ? (rand() < 0.3 ? 0x6b3f24 : 0x5d351f) : 0xe8ddc0);
    setVoxel(shipMap, x, y, -half, c);
    setVoxel(shipMap, x, y, half, c);
    if (x === -10 || x === 10) for (let z = -half + 1; z <= half - 1; z++) setVoxel(shipMap, x, y, z, c);
  }
  for (let z = -half + 1; z <= half - 1; z++) setVoxel(shipMap, x, 3, z, 0x9c6b3f);
  setVoxel(shipMap, x, 1, -half, 0x8a3226); setVoxel(shipMap, x, 1, half, 0x8a3226); // red waterline band
  setVoxel(shipMap, x, 4, -half, 0x4a2f18); setVoxel(shipMap, x, 4, half, 0x4a2f18); // rail
}
// Stern castle
fillBox(shipMap, -10, 4, -2, -7, 5, 2, 0x6e4226);
fillBox(shipMap, -10, 6, -2, -7, 6, 2, 0x7a4a2a);
for (let z = -1; z <= 1; z++) setVoxel(shipMap, -10, 5, z, 0xffd24a);
setVoxel(shipMap, -9, 7, 0, 0xffd24a);
// Sails (before masts, so masts draw over them)
addSail(shipMap, -4, 0, 7, 13);
addSail(shipMap, 3, 6, 6, 11);
addSail(shipMap, -8, -5, 6, 10);
addSail(shipMap, -3, 0, 15, 17);
addSail(shipMap, 4, 6, 12, 14);
addSail(shipMap, -7, -5, 11, 13);
for (let x = 8; x <= 12; x++) { const topY = 12 - (x - 8); for (let y = 7; y <= topY; y++) setVoxel(shipMap, x, y, 0, y === 7 ? 0x8a7a5a : 0xf7f1dd); } // jib
// Bowsprit + figurehead
for (let i = 0; i <= 4; i++) setVoxel(shipMap, 10 + i, 4 + i, 0, 0x6b4423);
setVoxel(shipMap, 11, 3, 0, 0xc93b2e);
setVoxel(shipMap, 11, 4, 0, 0xf4f0e6);
// Masts + rigging
addMast(shipMap, 1, 16, 13);
addMast(shipMap, 7, 13, 11);
addMast(shipMap, -6, 12, 10);
lineVoxels(shipMap, 1, 16, 0, 10, 4, 0); lineVoxels(shipMap, 1, 16, 0, -10, 4, 0);
lineVoxels(shipMap, 1, 16, 0, 1, 4, 3); lineVoxels(shipMap, 1, 16, 0, 1, 4, -3);
lineVoxels(shipMap, 7, 13, 0, 10, 4, 0); lineVoxels(shipMap, 7, 13, 0, 7, 4, 3); lineVoxels(shipMap, 7, 13, 0, 7, 4, -3);
lineVoxels(shipMap, -6, 12, 0, -10, 4, 0); lineVoxels(shipMap, -6, 12, 0, -6, 4, 3); lineVoxels(shipMap, -6, 12, 0, -6, 4, -3);
// Deck cargo, cannons, crew, flags
addBarrel(shipMap, 0, 4, 2); addBarrel(shipMap, 0, 4, -2); addBarrel(shipMap, 4, 4, 1);
fillBox(shipMap, 4, 4, -2, 5, 4, -1, 0xa87c46);
fillBox(shipMap, -2, 4, 1, -1, 4, 2, 0x8a6238);
[[-3, 2], [-3, -2], [3, 2], [3, -2]].forEach(([x, z]) => { setVoxel(shipMap, x, 4, z, 0x222222); setVoxel(shipMap, x, 4, z + Math.sign(z), 0x222222); });
addPerson(shipMap, -2, 4, -2, 0x2e7d7a, 0x3a3a4a);
addPerson(shipMap, 5, 4, 1, 0xc94f3d, 0x4a3a2a, 0xe8b88a, 0x222222);
addPerson(shipMap, -8, 7, 0, 0x2a3a6a, 0x222222, 0xe8b88a, 0x111111);
for (let dx = 1; dx <= 3; dx++) for (let dy = 0; dy <= 1; dy++) setVoxel(shipMap, 2 + dx, 17 + dy, 0, dy === 0 ? 0xc93b2e : 0xf4f0e6);
for (let dx = 1; dx <= 2; dx++) setVoxel(shipMap, 8 + dx, 14, 0, 0x2e6aa8);

/* ---------- Rowboat ---------- */
const rowMap = new Map();
for (let x = -2; x <= 2; x++) {
  setVoxel(rowMap, x, 0, 0, 0x5a3a22);
  setVoxel(rowMap, x, 1, -1, 0x6e4426);
  setVoxel(rowMap, x, 1, 1, 0x6e4426);
}
setVoxel(rowMap, -2, 1, 0, 0x6e4426); setVoxel(rowMap, 2, 1, 0, 0x6e4426);
setVoxel(rowMap, 0, 1, 0, 0xa87c46);
addPerson(rowMap, -1, 2, 0, 0x2e7d7a, 0x3a3a4a);
lineVoxels(rowMap, 0, 2, 1, 1, 3, 3);
lineVoxels(rowMap, 0, 2, -1, 1, 3, -3);

/* ---------- Assemble meshes ---------- */
scene.add(buildInstanced(world));
const shipGroup = new THREE.Group();
shipGroup.add(buildInstanced(shipMap));
shipGroup.position.set(-5, 0.5, 13);
shipGroup.rotation.y = -0.38;
scene.add(shipGroup);

const rowGroup = new THREE.Group();
rowGroup.add(buildInstanced(rowMap));
rowGroup.position.set(10, 0.45, 11);
scene.add(rowGroup);

document.getElementById('voxelCount').textContent = (world.size + shipMap.size + rowMap.size).toLocaleString();

/* ---------- Animated extras: clouds, gulls, lighthouse beam, foam ---------- */
const clouds = [];
function makeCloud(x, y, z) {
  const group = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1 });
  [[0,0,0,4,1.2,2.6],[-2.6,0,0.3,3,1.1,2.2],[2.6,0,-0.2,3,1.1,2.2],[1.2,0.7,0,2.6,1,2],[-1,0.6,0,2.4,1,2]].forEach(p => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(p[3], p[4], p[5]), mat);
    m.position.set(p[0], p[1], p[2]); group.add(m);
  });
  group.position.set(x, y, z); scene.add(group); clouds.push(group);
}
makeCloud(-18, 22, -8); makeCloud(-4, 25, -14); makeCloud(12, 23, -6); makeCloud(24, 26, 6); makeCloud(-28, 24, 10);

const gulls = [];
function makeGull(offset, radius, height) {
  const group = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8 });
  group.add(new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.22, 0.7), mat));
  const wingL = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.08, 0.38), mat); wingL.position.set(-0.75, 0.05, 0); group.add(wingL);
  const wingR = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.08, 0.38), mat); wingR.position.set(0.75, 0.05, 0); group.add(wingR);
  scene.add(group); gulls.push({ group, wingL, wingR, offset, radius, height });
}
makeGull(0, 14, 18); makeGull(2.1, 17, 20); makeGull(4.2, 11, 16); makeGull(1.2, 19, 21);

const beamGroup = new THREE.Group();
beamGroup.position.set(lx, 14, lz);
const beamGeo = new THREE.ConeGeometry(2.1, 11, 20, 1, true);
const beamMat = new THREE.MeshBasicMaterial({ color: 0xffe9a0, transparent: true, opacity: 0.30, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending });
const beam1 = new THREE.Mesh(beamGeo, beamMat); beam1.rotation.z = -Math.PI / 2; beam1.position.x = -5.5;
const beam2 = new THREE.Mesh(beamGeo, beamMat); beam2.rotation.z = Math.PI / 2; beam2.position.x = 5.5;
beamGroup.add(beam1, beam2); scene.add(beamGroup);

const foam = [];
for (let i = 0; i < 18; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.22, 0.8), new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 0.85 }));
  m.position.set(-25 + rand() * 50, 1.08, 4 + rand() * 18);
  m.userData.phase = rand() * Math.PI * 2;
  scene.add(m); foam.push(m);
}

/* ---------- UI ---------- */
const HOME_POS = new THREE.Vector3(24, 18, 30);
function resetView() { camera.position.copy(HOME_POS); controls.target.set(0, 4, 3); }
document.getElementById('resetView').addEventListener('click', resetView);
document.getElementById('focusShip').addEventListener('click', () => { camera.position.set(2, 9, 25); controls.target.set(-5, 5, 13); });
const rotateBtn = document.getElementById('rotateToggle');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = `Auto-Rotate: ${controls.autoRotate ? 'On' : 'Off'}`;
  rotateBtn.classList.toggle('active', controls.autoRotate);
});

/* ---------- Animate ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const dt = clock.getDelta(), t = clock.elapsedTime;

  shipGroup.position.y = 0.5 + Math.sin(t * 0.9) * 0.16;
  shipGroup.rotation.z = Math.sin(t * 0.75) * 0.02;
  shipGroup.rotation.x = Math.cos(t * 0.85) * 0.015;

  clouds.forEach((c, i) => { c.position.x += dt * (0.4 + i * 0.08); if (c.position.x > 38) c.position.x = -38; });

  gulls.forEach(g => {
    const a = t * 0.45 + g.offset;
    g.group.position.set(Math.cos(a) * g.radius, g.height + Math.sin(t * 1.2 + g.offset * 3) * 0.6, Math.sin(a) * g.radius + 2);
    g.group.rotation.y = -a + Math.PI / 2;
    const flap = Math.sin(t * 7 + g.offset * 4) * 0.45;
    g.wingL.rotation.z = 0.25 + flap;
    g.wingR.rotation.z = -0.25 - flap;
  });

  beamGroup.rotation.y = t * 0.5;

  foam.forEach(f => {
    f.position.y = 1.08 + Math.sin(t * 2 + f.userData.phase) * 0.07;
    const s = 0.85 + 0.15 * Math.sin(t * 2.2 + f.userData.phase);
    f.scale.set(s, 1, s);
  });

  const phase = (Math.sin(t * 0.22) + 1) / 2;
  rowGroup.position.set(
    THREE.MathUtils.lerp(10, -1, phase),
    0.45 + Math.sin(t * 1.4) * 0.08,
    THREE.MathUtils.lerp(11, 13.2, phase)
  );
  rowGroup.rotation.y = THREE.MathUtils.lerp(-0.25, 0.4, phase);

  controls.update();
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```