Here is a complete, self-contained voxel harbor scene. Paste it into one HTML file and open it in Chrome — drag to orbit, scroll to zoom.```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Voxel Harbor — A Sailing Ship Calling at Harbor</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; overflow: hidden; background: #87c5e8;
    font-family: Inter, system-ui, -apple-system, "Segoe UI", sans-serif; color: #fff; }
  canvas { position: fixed; inset: 0; z-index: 0; display: block; }

  .panel {
    position: fixed; z-index: 10; pointer-events: auto;
    background: rgba(9, 24, 38, 0.62);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 14px;
    backdrop-filter: blur(10px);
    box-shadow: 0 10px 30px rgba(0,0,0,0.25);
    padding: 14px 16px;
  }
  #title { top: 18px; left: 18px; max-width: 360px; }
  #title .badge {
    display: inline-block; font-size: 11px; letter-spacing: 0.16em; font-weight: 700;
    background: #ffd76a; color: #10233a; padding: 4px 8px; border-radius: 999px;
  }
  #title h1 { margin: 10px 0 6px; font-size: 28px; line-height: 1.05; }
  #title p { margin: 0; font-size: 13px; line-height: 1.5; color: rgba(255,255,255,0.85); }

  #controls { top: 18px; right: 18px; display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  #controls .label { font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; opacity: 0.8; margin-right: 2px; }
  button {
    appearance: none; border: 1px solid rgba(255,255,255,0.22); background: rgba(255,255,255,0.12);
    color: #fff; padding: 8px 12px; border-radius: 999px; cursor: pointer; font-weight: 600; font-size: 13px;
  }
  button:hover { background: rgba(255,255,255,0.24); }
  button.active { background: #ffd76a; color: #10233a; border-color: #ffd76a; }
  .divider { width: 1px; height: 24px; background: rgba(255,255,255,0.25); }

  #hint { bottom: 18px; left: 18px; font-size: 13px; padding: 10px 14px; }
  #stats { bottom: 18px; right: 18px; font-size: 13px; padding: 10px 14px; text-align: right; }
  #stats strong { color: #ffd76a; }
  @media (max-width: 720px) {
    #title { max-width: 260px; } #title h1 { font-size: 22px; }
    #stats { display: none; }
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

<div id="title" class="panel">
  <span class="badge">VOXEL &bull; THREE.JS</span>
  <h1>&#9875; A Sailing Ship Calling at Harbor</h1>
  <p>An instanced-voxel harbor with a bobbing tall ship, animated water, a lighthouse, cottages, a wooden dock and drifting clouds. Orbit around it with the mouse.</p>
</div>

<div id="controls" class="panel">
  <span class="label">Light</span>
  <button data-mode="day" class="active">Day</button>
  <button data-mode="sunset">Sunset</button>
  <button data-mode="night">Night</button>
  <span class="divider"></span>
  <button id="autoBtn">Auto-rotate</button>
  <button id="resetBtn">Reset view</button>
</div>

<div id="hint" class="panel">&#128099; Drag &mdash; orbit &nbsp;&bull;&nbsp; Scroll &mdash; zoom &nbsp;&bull;&nbsp; Right-drag &mdash; pan</div>
<div id="stats" class="panel"><strong id="voxelCount">—</strong> voxels &bull; live 3D</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / scene / camera ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c5e8);
scene.fog = new THREE.Fog(0x87c5e8, 60, 130);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 300);
camera.position.set(34, 20, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(-2, 4, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 12;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotateSpeed = 1.2;

/* ---------- Lights ---------- */
const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x4a6b3a, 0.9);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2d9, 2.4);
sun.position.set(35, 40, 20);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45;  sun.shadow.camera.bottom = -45;
sun.shadow.camera.near = 1;  sun.shadow.camera.far = 120;
sun.shadow.bias = -0.0005;
scene.add(sun);

/* ---------- Helpers ---------- */
const P = {
  grass: 0x4da34a, grassDark: 0x3d8a3e, sand: 0xe8d29a, stone: 0x8a8a8a,
  wood: 0x8a5a33, woodDark: 0x6b3f22, woodLight: 0xc9a06b, roofRed: 0xb8452f,
  white: 0xf5f2e6, cream: 0xe9dcc0, sail: 0xf7f3e3, sailShade: 0xd8cdb0,
  water: 0x2f7fb8, waterLight: 0x3f9fd0, waterDark: 0x1f6a9a,
  red: 0xd64545, green: 0x4da34a, greenDark: 0x357d35
};
let seed = 12345;
function rnd() { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; }

const staticMap = new Map();
function V(x, y, z, c) { staticMap.set(x + ',' + y + ',' + z, { x, y, z, c }); }
function fill(x0, y0, z0, x1, y1, z1, c) {
  for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) V(x, y, z, c);
}
function layer(x0, z0, x1, z1, y, c) {
  for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) V(x, y, z, c);
}

/* ---------- Trees / islands ---------- */
function tree(x, z, baseY = 2) {
  fill(x, baseY + 1, z, x, baseY + 3, z, P.woodDark);
  layer(x - 1, z - 1, x + 1, z + 1, baseY + 4, P.green);
  layer(x - 1, z - 1, x + 1, z + 1, baseY + 5, P.greenDark);
  V(x, baseY + 6, z, P.green);
  V(x - 1, baseY + 4, z, 0xd64545); V(x + 1, baseY + 5, z, 0xd64545);
}
function island(cx, cz) {
  fill(cx - 2, 1, cz - 2, cx + 2, 1, cz + 2, P.stone);
  layer(cx - 1, cz - 1, cx + 1, cz + 1, 2, P.grass);
  tree(cx, cz, 2);
}
island(-28, -20); island(-28, 20);

/* ---------- Ground / land / water data ---------- */
const waterData = [];
for (let x = -32; x <= 32; x++) for (let z = -32; z <= 32; z++) {
  V(x, 0, z, x < 12 ? 0x175263 : 0x9a8a5f);
  if (x <= 10) waterData.push({ x, z, c: ((x + z) % 2 === 0 ? P.water : P.waterLight) });
  if (x === 11) { V(x, 1, z, P.sand); V(x, 2, z, P.sand); }
  if (x >= 12) {
    V(x, 1, z, x === 12 ? P.sand : (rnd() > 0.85 ? P.grassDark : P.grass));
    const isPath = (z === 3 && x <= 26) || (x === 20 && z >= -12 && z <= 12);
    V(x, 2, z, isPath ? P.stone : (x === 12 ? P.sand : (rnd() > 0.85 ? P.grassDark : P.grass)));
    if (x >= 29) V(x, 3, z, P.grassDark);
    if (x >= 31) V(x, 4, z, P.grassDark);
    if (x === 32) V(x, 5, z, P.grassDark);
  }
}

/* ---------- Dock ---------- */
for (let x = -20; x <= 12; x++) for (let z = 2; z <= 4; z++) V(x, 2, z, (x + z) % 2 ? P.wood : P.woodLight);
for (let x = -20; x <= 12; x += 4) for (const z of [2, 4]) { V(x, 0, z, P.woodDark); V(x, 1, z, P.woodDark); }
for (let x = -20; x <= 12; x++) { V(x, 3, 2, P.woodDark); V(x, 3, 4, P.woodDark); }
function lampPost(x, z) { for (let y = 3; y <= 5; y++) V(x, y, z, P.woodDark); V(x, 6, z, 0xffe27a); }
lampPost(-16, 3); lampPost(-4, 3); lampPost(8, 3);
function crateStatic(x, z) { fill(x, 3, z, x + 1, 4, z + 1, P.wood); V(x, 4, z, P.woodDark); V(x + 1, 4, z + 1, P.woodDark); }
function barrelStatic(x, z) { fill(x, 3, z, x + 1, 4, z + 1, P.wood); V(x, 4, z, P.woodDark); V(x + 1, 4, z + 1, P.woodDark); }
crateStatic(-18, 2); crateStatic(-6, 2); crateStatic(4, 2); crateStatic(10, 2);
barrelStatic(-12, 3); barrelStatic(0, 3);

/* ---------- Buildings ---------- */
function building(x0, z0, x1, z1, wall, roof, topY) {
  fill(x0, 3, z0, x1, topY, z1, wall);
  let rx0 = x0, rz0 = z0, rx1 = x1, rz1 = z1, y = topY + 1;
  while (rx0 <= rx1 && rz0 <= rz1 && y <= topY + 4) { fill(rx0, y, rz0, rx1, y, rz1, roof); rx0++; rz0++; rx1--; rz1--; y++; }
  const dc = Math.round((x0 + x1) / 2);
  V(dc, 3, z1, P.woodDark); V(dc, 4, z1, P.woodDark);
  for (let x = x0 + 1; x < x1; x += 2) if (x !== dc) V(x, 4, z1, 0xffd76a);
  for (let z = z0 + 1; z < z1; z += 2) V(x0, 4, z, 0xffd76a);
}
building(17, -15, 23, -9, 0x9a5540, 0x4e5a6a, 6);   // warehouse
building(14, -6, 17, -2, P.white, P.roofRed, 6);     // inn
building(19, 9, 23, 13, P.white, P.roofRed, 5);      // cottage
building(25, 3, 28, 6, P.cream, 0x6b3f22, 5);       // cottage
building(15, 16, 17, 18, P.cream, 0x4e5a6a, 4);     // hut

/* Market stall */
for (const [x, z] of [[15, 11], [18, 11], [15, 13], [18, 13]]) for (let y = 3; y <= 5; y++) V(x, y, z, P.woodDark);
fill(15, 3, 11, 18, 4, 13, P.wood);
for (let x = 15; x <= 18; x++) for (let z = 11; z <= 13; z++) V(x, 6, z, (x + z) % 2 ? P.roofRed : P.white);
V(16, 5, 12, P.woodLight); V(17, 5, 12, 0xd64545);

/* Lighthouse */
fill(24, 3, -25, 28, 3, -21, P.stone);
for (let y = 4; y <= 11; y++) fill(25, y, -24, 27, y, -22, ((y - 4) % 2 === 0 ? P.white : 0xd64545));
fill(25, 12, -24, 27, 12, -22, P.woodDark);
fill(25, 13, -24, 27, 13, -22, P.woodDark); V(26, 13, -23, 0xffe27a);
fill(25, 14, -24, 27, 14, -22, 0x8c3b28); V(26, 15, -23, 0x2a1a10);

/* Trees, flags, harbour props */
tree(16, -20); tree(23, -19); tree(16, 19); tree(24, 18); tree(15, -12); tree(29, 12, 3); tree(22, 23); tree(27, -12);
function flag(x, z, color) { for (let y = 3; y <= 6; y++) V(x, y, z, P.woodDark); V(x + 1, 6, z, color); V(x + 1, 5, z, color); }
flag(13, 3, P.red); flag(20, 4, 0x3f9fd0); flag(24, 14, P.red);
barrelStatic(14, 8); crateStatic(21, -4);

/* ---------- Ship (separate, animated group) ---------- */
const shipMap = new Map();
function S(x, y, z, c) { shipMap.set(x + ',' + y + ',' + z, { x, y, z, c }); }
function Sfill(x0, y0, z0, x1, y1, z1, c) {
  for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) S(x, y, z, c);
}
Sfill(-6, 0, -1, 6, 0, 1, P.woodDark);
for (let x = -6; x <= 6; x++) for (let z = -2; z <= 2; z++) {
  if ((x === -6 || x === 6) && Math.abs(z) === 2) continue;
  S(x, 1, z, P.woodDark); S(x, 2, z, P.woodDark);
}
for (let x = -5; x <= 5; x++) { S(x, 1, -2, 0x8c3b28); S(x, 1, 2, 0x8c3b28); }
for (let x = -5; x <= 5; x += 2) { S(x, 2, -2, 0xffd76a); S(x, 2, 2, 0xffd76a); }
S(7, 1, 0, P.woodDark); S(7, 2, 0, P.woodDark); S(7, 3, 0, P.woodDark); S(7, 4, 0, P.woodDark);
S(-7, 2, 0, P.woodDark); S(-7, 3, 0, P.woodDark); S(-7, 4, 0, P.woodDark);
Sfill(-6, 3, -2, 6, 3, 2, P.woodLight);
for (let x = -5; x <= 5; x++) { S(x, 4, -2, P.woodDark); S(x, 4, 2, P.woodDark); }
Sfill(-7, 4, -1, -5, 5, 1, P.white);                 // stern cabin
for (let z = -1; z <= 1; z++) S(-7, 5, z, 0xffd76a);
for (const x of [-4, -2, 0, 2, 4]) { S(x, 4, -1, 0x222222); S(x, 4, 1, 0x222222); }
S(-3, 4, 1, P.wood); S(-3, 5, 1, P.woodDark); S(3, 4, -1, P.wood); S(3, 5, -1, P.woodDark);

function mast(x, top) { for (let y = 4; y <= top; y++) S(x, y, 0, P.woodDark); S(x, top + 1, 0, 0x3a2415); }
mast(0, 17); mast(5, 14); mast(-5, 12);

function sail(x0, x1, y0, y1) {
  for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) S(x, y, 0, P.sail);
  for (let x = x0; x <= x1; x++) { S(x, y1, 0, P.sailShade); S(x, y0, 0, P.sailShade); }
  for (let y = y0; y <= y1; y++) { S(x0, y, 0, P.sailShade); S(x1, y, 0, P.sailShade); }
  for (let y = y0 + 2; y < y1; y += 2) for (let x = x0 + 1; x < x1; x++) S(x, y, 0, P.sailShade);
}
sail(-4, -1, 9, 14); sail(2, 4, 8, 12); sail(-7, -5, 7, 10);
for (let x = -4; x <= 1; x++) { S(x, 15, 0, P.woodDark); S(x, 8, 0, P.woodDark); }
for (let x = 1; x <= 5; x++) { S(x, 13, 0, P.woodDark); S(x, 7, 0, P.woodDark); }
for (let x = -8; x <= -4; x++) { S(x, 11, 0, P.woodDark); S(x, 6, 0, P.woodDark); }
for (let y = 5; y <= 12; y++) { const mx = y <= 7 ? 7 : y <= 10 ? 6 : 5; for (let x = 5; x <= mx; x++) S(x, y, 0, P.cream); }
S(0, 18, 0, P.red); S(1, 18, 0, P.red); S(0, 19, 0, P.red);
S(5, 15, 0, P.red); S(6, 15, 0, P.red); S(-5, 13, 0, P.red); S(-4, 13, 0, P.red);
S(-7, 6, 0, 0xffe27a); S(7, 5, 0, 0xffe27a);
for (let x = -6; x <= 6; x++) { if (x % 2 === 0) S(x, 0, -3, P.white); if (x % 2 === 1) S(x, 0, 3, P.white); }
S(-8, 0, -1, P.white); S(-8, 0, 0, P.white); S(-8, 0, 1, P.white); S(-9, 0, 0, P.white);

/* ---------- Instanced voxel meshes ---------- */
function makeVoxelMesh(map) {
  const voxels = [...map.values()];
  const geo = new THREE.BoxGeometry(0.95, 0.95, 0.95);
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0 });
  const mesh = new THREE.InstancedMesh(geo, mat, voxels.length);
  const d = new THREE.Object3D(), col = new THREE.Color();
  voxels.forEach((v, i) => {
    d.position.set(v.x, v.y, v.z); d.updateMatrix();
    mesh.setMatrixAt(i, d.matrix); mesh.setColorAt(i, col.setHex(v.c));
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}
scene.add(makeVoxelMesh(staticMap));

const shipGroup = new THREE.Group();
shipGroup.position.set(-12, 1, -5);
shipGroup.add(makeVoxelMesh(shipMap));
const rigPairs = [
  [[0, 17, 0], [7, 4, 0]], [[0, 17, 0], [-7, 4, 0]], [[5, 14, 0], [7, 4, 0]],
  [[5, 14, 0], [0, 17, 0]], [[-5, 12, 0], [0, 17, 0]], [[-5, 12, 0], [-7, 4, 0]], [[5, 14, 0], [-5, 12, 0]]
];
const rigPos = [];
rigPairs.forEach(([a, b]) => rigPos.push(...a, ...b));
const rig = new THREE.LineSegments(
  new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(rigPos, 3)),
  new THREE.LineBasicMaterial({ color: 0x1c1c1c })
);
shipGroup.add(rig);
scene.add(shipGroup);

/* Mooring lines ship -> dock */
const moor = new THREE.LineSegments(
  new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([
    -14, 3, -3,  -14, 3, 3,   -10, 3, -3,  -10, 3, 3
  ], 3)),
  new THREE.LineBasicMaterial({ color: 0x222222 })
);
scene.add(moor);

/* Animated water */
const waterGeo = new THREE.BoxGeometry(0.95, 0.95, 0.95);
const waterMat = new THREE.MeshStandardMaterial({ roughness: 0.25, metalness: 0.1 });
const waterMesh = new THREE.InstancedMesh(waterGeo, waterMat, waterData.length);
{
  const col = new THREE.Color();
  waterData.forEach((w, i) => waterMesh.setColorAt(i, col.setHex(w.c)));
  if (waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate = true;
}
waterMesh.receiveShadow = true;
scene.add(waterMesh);
const dummy = new THREE.Object3D();

/* ---------- Clouds & birds ---------- */
const cloudMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1 });
const clouds = [];
function makeCloud(cx, cy, cz) {
  const g = new THREE.Group();
  for (let dx = -2; dx <= 2; dx++) for (let dz = -1; dz <= 1; dz++)
    if (rnd() > 0.25) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.95, 0.95), cloudMat); m.position.set(dx, 0, dz); g.add(m); }
  for (let dx = -1; dx <= 1; dx++) if (rnd() > 0.3) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.95, 0.95), cloudMat); m.position.set(dx, 1, 0); g.add(m); }
  g.position.set(cx, cy, cz); scene.add(g); clouds.push(g);
}
makeCloud(-20, 24, -15); makeCloud(0, 26, 10); makeCloud(20, 23, -10);
makeCloud(-10, 25, 20); makeCloud(15, 27, 15); makeCloud(30, 24, -20);

const birds = [];
function makeBird(cx, cz, radius, height, phase) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.3, 0.3), new THREE.MeshStandardMaterial({ color: 0x222222 }));
  const wingGeo = new THREE.BoxGeometry(1.3, 0.12, 0.3);
  const wingMat = new THREE.MeshStandardMaterial({ color: 0x222222 });
  const wl = new THREE.Mesh(wingGeo, wingMat); wl.position.x = -0.8;
  const wr = new THREE.Mesh(wingGeo, wingMat); wr.position.x = 0.8;
  g.add(body, wl, wr); scene.add(g);
  birds.push({ group: g, wingL: wl, wingR: wr, cx, cz, radius, height, phase });
}
makeBird(0, 0, 18, 17, 0); makeBird(0, 0, 22, 19, 2.1); makeBird(0, 0, 15, 16, 4.2);

/* ---------- Point lights ---------- */
const lighthouseLight = new THREE.PointLight(0xffe27a, 0, 32, 1.6); lighthouseLight.position.set(26, 13, -23); scene.add(lighthouseLight);
const windowLight1 = new THREE.PointLight(0xffc27a, 0, 18, 1.6); windowLight1.position.set(20, 5, -8); scene.add(windowLight1);
const windowLight2 = new THREE.PointLight(0xffc27a, 0, 18, 1.6); windowLight2.position.set(21, 5, 13); scene.add(windowLight2);
const shipLight = new THREE.PointLight(0xffe27a, 0, 12, 1.6); shipLight.position.set(-6, 6, 0); shipGroup.add(shipLight);

/* ---------- Day / sunset / night ---------- */
const modes = {
  day:    { bg: 0x87c5e8, sun: 0xfff2d9, sunI: 2.4, sunPos: [35, 40, 20],  hemi: 0.9,  sky: 0xbfd9ff, ground: 0x4a6b3a, exp: 1.05, lamp: 0,   win: 0,   beacon: 0 },
  sunset: { bg: 0xf0a15e, sun: 0xff8a3d, sunI: 1.9, sunPos: [-45, 12, 15], hemi: 0.55, sky: 0xffc79a, ground: 0x6b4a3a, exp: 1.1,  lamp: 1.2, win: 1.2, beacon: 2 },
  night:  { bg: 0x0d1b33, sun: 0x8aa0ff, sunI: 0.45, sunPos: [30, 35, -25], hemi: 0.22, sky: 0x22365e, ground: 0x1a2a1a, exp: 0.95, lamp: 3,   win: 2.5, beacon: 3 }
};
let currentMode = 'day';
function setMode(name) {
  currentMode = name; const m = modes[name];
  scene.background.setHex(m.bg);
  scene.fog = new THREE.Fog(m.bg, 60, 130);
  sun.color.setHex(m.sun); sun.intensity = m.sunI; sun.position.set(...m.sunPos);
  hemi.intensity = m.hemi; hemi.color.setHex(m.sky); hemi.groundColor.setHex(m.ground);
  renderer.toneMappingExposure = m.exp;
  lighthouseLight.intensity = m.beacon; shipLight.intensity = m.lamp;
  windowLight1.intensity = m.win; windowLight2.intensity = m.win;
  document.querySelectorAll('[data-mode]').forEach(b => b.classList.toggle('active', b.dataset.mode === name));
}
document.querySelectorAll('[data-mode]').forEach(b => b.addEventListener('click', () => setMode(b.dataset.mode)));

const autoBtn = document.getElementById('autoBtn');
autoBtn.addEventListener('click', () => { controls.autoRotate = !controls.autoRotate; autoBtn.classList.toggle('active', controls.autoRotate); });
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(34, 20, 34); controls.target.set(-2, 4, 0); controls.update();
});
setMode('day');
document.getElementById('voxelCount').textContent = staticMap.size + shipMap.size + waterData.length;

/* ---------- Animation ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  controls.update();

  shipGroup.position.y = 1 + Math.sin(t * 0.9) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.02;
  shipGroup.rotation.x = Math.cos(t * 0.7) * 0.015;

  waterData.forEach((w, i) => {
    dummy.position.set(w.x, 1 + Math.sin(t * 1.3 + w.x * 0.35 + w.z * 0.28) * 0.12 + Math.sin(t * 0.7 + w.x * 0.1) * 0.05, w.z);
    dummy.updateMatrix(); waterMesh.setMatrixAt(i, dummy.matrix);
  });
  waterMesh.instanceMatrix.needsUpdate = true;

  clouds.forEach(c => { c.position.x += 0.03; if (c.position.x > 38) c.position.x = -38; });

  birds.forEach(b => {
    const a = t * 0.35 + b.phase;
    b.group.position.set(b.cx + Math.cos(a) * b.radius, b.height + Math.sin(t * 1.2 + b.phase) * 0.4, b.cz + Math.sin(a) * b.radius);
    b.group.rotation.y = -a;
    const flap = Math.sin(t * 9 + b.phase) * 0.55;
    b.wingL.rotation.z = flap; b.wingR.rotation.z = -flap;
  });

  if (currentMode !== 'day') lighthouseLight.intensity = modes[currentMode].beacon * (0.75 + 0.25 * Math.sin(t * 3.2));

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

