Here is a complete single-file HTML scene — open it in Chrome and drag to orbit, scroll to zoom:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; overflow: hidden; background: #9fd8f2;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif; }
  #scene { position: fixed; inset: 0; }
  canvas { display: block; }

  .panel {
    position: fixed; top: 18px; left: 18px; z-index: 10;
    color: #fff; background: rgba(10, 22, 38, 0.58);
    border: 1px solid rgba(255,255,255,0.25); border-radius: 14px;
    padding: 14px 18px; backdrop-filter: blur(8px);
    box-shadow: 0 8px 30px rgba(0,0,0,0.25); pointer-events: none;
  }
  .panel h1 { margin: 0; font-size: 22px; letter-spacing: 0.5px; }
  .panel p { margin: 6px 0 0; font-size: 13px; opacity: 0.9; }

  .badge {
    position: fixed; top: 18px; right: 18px; z-index: 10;
    color: #12304f; background: rgba(255,255,255,0.82);
    border: 1px solid rgba(255,255,255,0.6); border-radius: 999px;
    padding: 8px 12px; font-size: 13px; font-weight: 600;
    backdrop-filter: blur(8px); pointer-events: none;
  }

  .toolbar {
    position: fixed; left: 50%; bottom: 18px; transform: translateX(-50%);
    display: flex; gap: 10px; z-index: 10;
  }
  .toolbar button {
    border: 1px solid rgba(255,255,255,0.35); border-radius: 999px;
    background: rgba(10,22,38,0.62); color: #fff; cursor: pointer;
    padding: 10px 16px; font-size: 14px; font-weight: 600;
    backdrop-filter: blur(8px); transition: 0.15s;
  }
  .toolbar button:hover { background: rgba(20,42,66,0.85); }
  .toolbar button.active { background: #ffb703; color: #17233a; border-color: #ffd166; }

  .hint {
    position: fixed; right: 18px; bottom: 18px; z-index: 10;
    color: #fff; background: rgba(10,22,38,0.45); border-radius: 12px;
    padding: 10px 12px; font-size: 12px; line-height: 1.5;
    backdrop-filter: blur(8px); pointer-events: none;
  }
  @media (max-width: 700px) { .hint { display: none; } .badge { display: none; } }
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
<div id="scene"></div>

<div class="panel">
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>Voxel diorama — three-masted ship, quay, lighthouse &amp; harbour town</p>
</div>
<div class="badge">⬢ Voxel harbour</div>

<div class="toolbar">
  <button id="resetBtn" type="button">Reset view</button>
  <button id="rotateBtn" type="button">Auto-rotate</button>
  <button id="topBtn" type="button">Top view</button>
</div>

<div class="hint">Drag: orbit &nbsp;•&nbsp; Scroll: zoom &nbsp;•&nbsp; Right-drag: pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- renderer / scene ---------- */
const container = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xaee2ff);
scene.fog = new THREE.Fog(0x9fd8f2, 65, 130);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 220);
camera.position.set(30, 18, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 14;
controls.maxDistance = 85;
controls.maxPolarAngle = 1.45;
controls.autoRotateSpeed = 1.2;

const hemi = new THREE.HemisphereLight(0xbfe3ff, 0x8a6a4a, 0.9);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2cc, 2.2);
sun.position.set(28, 38, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 110;
sun.shadow.bias = -0.0005;
scene.add(sun); scene.add(sun.target);

/* ---------- voxel helpers ---------- */
const key = (x, y, z) => `${x},${y},${z}`;
function setVox(map, x, y, z, color) {
  map.set(key(x, y, z), { x, y, z, color: new THREE.Color(color) });
}
function box(map, x0, y0, z0, x1, y1, z1, color) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      for (let z = z0; z <= z1; z++) setVox(map, x, y, z, color);
}
function lineVox(map, x0, y0, z0, x1, y1, z1, color) {
  const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0), 1);
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    setVox(map, Math.round(x0 + (x1 - x0) * t), Math.round(y0 + (y1 - y0) * t), Math.round(z0 + (z1 - z0) * t), color);
  }
}
function buildInstanced(map) {
  const arr = [...map.values()];
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0.05 }), arr.length);
  const dummy = new THREE.Object3D();
  arr.forEach((v, i) => {
    dummy.position.set(v.x, v.y, v.z);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, v.color);
  });
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}

const world = new Map();
const shipVox = new Map();
const cloudVox = new Map();

function makePerson(map, x, y, z, shirt) {
  setVox(map, x, y, z, shirt);
  setVox(map, x, y + 1, z, 0xF1C27D);
  setVox(map, x, y + 2, z, 0x222831);
}

/* ---------- water, land, quay ---------- */
for (let x = -34; x <= 34; x++) {
  for (let z = -5; z <= 24; z++) {
    let c = ((x + z) % 2 === 0) ? 0x2b7bbb : 0x1d6fa8;
    if ((x * 7 + z * 13) % 23 === 0) c = 0x3a9bd4;
    setVox(world, x, 0, z, c);
  }
}
for (let x = -34; x <= 34; x++) {
  for (let z = -20; z <= -7; z++) {
    let c = z >= -9 ? 0xE9C46A : (((x + z) % 2 === 0) ? 0x5da244 : 0x69b34c);
    setVox(world, x, 0, z, c);
  }
  if (x % 4 === 0) setVox(world, x, 1, -20, 0x69b34c);
}
// quay
for (let x = -34; x <= 34; x++) {
  setVox(world, x, 0, -7, 0x8d99a6); setVox(world, x, 0, -6, 0x8d99a6);
  setVox(world, x, 1, -7, (x % 2 ? 0x9aa3ad : 0x7d8894));
  setVox(world, x, 1, -6, (x % 2 ? 0x7d8894 : 0x9aa3ad));
}
// west + east docks
function makeDock(x0, x1, z0, z1) {
  for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) {
    setVox(world, x, 0, z, 0x8d99a6);
    setVox(world, x, 1, z, ((x + z) % 2 ? 0x9aa3ad : 0x7d8894));
  }
  for (const px of [x0, x1]) for (const pz of [z0, z1]) {
    setVox(world, px, 2, pz, 0x5B3A29); setVox(world, px, 3, pz, 0x5B3A29);
  }
}
makeDock(-16, -11, -6, 7);
makeDock(19, 23, -6, 5);

// wave crests
for (let x = -34; x <= 34; x++) for (let z = -5; z <= 24; z++) {
  if ((x >= -16 && x <= -11 && z <= 7) || (x >= 19 && x <= 23 && z <= 5)) continue;
  if ((x * 17 + z * 29) % 41 === 0) setVox(world, x, 1, z, 0xD6F0FF);
}
// foam around the ship (ship at x 0, z 3)
for (let x = -12; x <= 12; x++) for (let z = -2; z <= 8; z++) {
  const hw = Math.abs(x) >= 9 ? 0 : Math.abs(x) === 8 ? 1 : Math.abs(x) === 7 ? 2 : 3;
  if (Math.abs(z - 3) > hw + 1 && (x * 7 + z * 11) % 5 === 0) setVox(world, x, 1, z, 0xEAF6FF);
}
// rocks, buoys
for (const [rx, rz] of [[-10, -5], [12, -5], [-24, -5], [30, -5]]) setVox(world, rx, 1, rz, 0x8d99a6);
setVox(world, 14, 1, 10, 0xE63946); setVox(world, 14, 2, 10, 0xF8F9FA);
setVox(world, -18, 1, 12, 0xF8F9FA); setVox(world, -18, 2, 12, 0xE63946);

// voxel sun
box(world, -26, 19, -19, -24, 21, -18, 0xFFD93D);

/* ---------- town ---------- */
function makeHouse(cx, cz, w, d, h, wall, roof) {
  const x0 = cx - Math.floor(w / 2), x1 = x0 + w - 1;
  const z0 = cz - Math.floor(d / 2), z1 = z0 + d - 1;
  box(world, x0, 1, z0, x1, h, z1, wall);
  const wins = [...new Set([x0 + 1, x0 + Math.floor(w / 2), x1 - 1])];
  for (const wx of wins) setVox(world, wx, 2, z1, 0xFFD93D);
  const doorX = x0 + Math.floor(w / 2);
  setVox(world, doorX, 1, z1, 0x8B4513); setVox(world, doorX, 2, z1, 0x6B3410);
  let rx0 = x0, rx1 = x1, rz0 = z0, rz1 = z1, ry = h + 1;
  while (rx0 <= rx1 && rz0 <= rz1) {
    box(world, rx0, ry, rz0, rx1, ry, rz1, roof);
    rx0++; rx1--; rz0++; rz1--; ry++;
  }
  setVox(world, x0 + 1, h + 1, z0 + 1, 0x8d99a6);
  setVox(world, x0 + 1, h + 2, z0 + 1, 0x8d99a6);
}
makeHouse(-22, -14, 6, 4, 3, 0xF5E6C8, 0xC1443C);
makeHouse(-14, -15, 5, 4, 3, 0xF1C27D, 0x355E7D);
makeHouse(-5, -14, 6, 4, 4, 0xEAD9B0, 0x7B2D26);
makeHouse(5, -15, 5, 4, 3, 0xF5E6C8, 0x2E8B57);
makeHouse(13, -14, 6, 4, 3, 0xF1C27D, 0xC1443C);
makeHouse(30, -14, 5, 4, 3, 0xF5E6C8, 0x355E7D);

function makeTower(x, z) {
  box(world, x - 1, 1, z - 1, x + 1, 5, z + 1, 0xF8F9FA);
  setVox(world, x, 3, z + 1, 0xFFD93D);
  setVox(world, x, 1, z + 1, 0x8B4513);
  box(world, x - 1, 6, z - 1, x + 1, 6, z + 1, 0x355E7D);
  setVox(world, x - 1, 7, z, 0x355E7D); setVox(world, x, 7, z - 1, 0x355E7D);
  setVox(world, x, 7, z, 0x355E7D); setVox(world, x, 7, z + 1, 0x355E7D); setVox(world, x + 1, 7, z, 0x355E7D);
  setVox(world, x, 8, z, 0x355E7D);
}
makeTower(26, -18);

function makeLighthouse(x, z) {
  for (let y = 1; y <= 7; y++) box(world, x - 1, y, z - 1, x + 1, y, z + 1, (y % 4 < 2) ? 0xE63946 : 0xF8F9FA);
  box(world, x - 1, 8, z - 1, x + 1, 8, z + 1, 0x333333);
  setVox(world, x, 9, z, 0xFFD93D); setVox(world, x - 1, 9, z, 0xFFD93D);
  setVox(world, x + 1, 9, z, 0xFFD93D); setVox(world, x, 9, z - 1, 0xFFD93D); setVox(world, x, 9, z + 1, 0xFFD93D);
  box(world, x - 1, 10, z - 1, x + 1, 10, z + 1, 0x222831);
  setVox(world, x - 1, 11, z, 0x222831); setVox(world, x, 11, z - 1, 0x222831);
  setVox(world, x, 11, z, 0x222831); setVox(world, x, 11, z + 1, 0x222831); setVox(world, x + 1, 11, z, 0x222831);
  setVox(world, x, 12, z, 0x222831);
  setVox(world, x, 1, z + 1, 0x8B4513);
}
makeLighthouse(-29, -14);

function makeTree(x, z) {
  setVox(world, x, 1, z, 0x8B4513); setVox(world, x, 2, z, 0x8B4513);
  box(world, x - 1, 3, z - 1, x + 1, 3, z + 1, 0x2E8B57);
  box(world, x - 1, 4, z - 1, x + 1, 4, z + 1, 0x3CB371);
  setVox(world, x - 1, 5, z, 0x2E8B57); setVox(world, x, 5, z - 1, 0x2E8B57);
  setVox(world, x, 5, z, 0x3CB371); setVox(world, x, 5, z + 1, 0x2E8B57); setVox(world, x + 1, 5, z, 0x2E8B57);
  setVox(world, x, 6, z, 0x2E8B57);
}
for (const [tx, tz] of [[-27, -10], [-18, -10], [-10, -10], [-1, -10], [8, -10], [17, -10], [25, -10], [-12, -19], [12, -19]]) makeTree(tx, tz);

// market stalls on the quay
function makeStall(cx, cz) {
  for (const dx of [-2, 2]) for (const dz of [-1, 0]) {
    setVox(world, cx + dx, 2, cz + dz, 0x8B4513); setVox(world, cx + dx, 3, cz + dz, 0x8B4513);
  }
  box(world, cx - 2, 2, cz - 1, cx + 2, 2, cz, 0xC8A165);
  for (let x = cx - 2; x <= cx + 2; x++) for (let z = cz - 1; z <= cz; z++)
    setVox(world, x, 4, z, ((x + cz) % 2 === 0) ? 0xE63946 : 0xF8F9FA);
  setVox(world, cx - 1, 3, cz, 0xFF8C42); setVox(world, cx, 3, cz, 0xFFD93D); setVox(world, cx + 1, 3, cz, 0xFF8C42);
}
makeStall(-8, -6); makeStall(2, -6); makeStall(10, -6);

// lamps, flag, cargo
for (const lx of [-28, -21, -14, 21, 28]) {
  setVox(world, lx, 2, -6, 0x222831); setVox(world, lx, 3, -6, 0x222831); setVox(world, lx, 4, -6, 0xFFD93D);
}
setVox(world, 0, 2, -6, 0x222831); setVox(world, 0, 3, -6, 0x222831); setVox(world, 0, 4, -6, 0x222831); setVox(world, 0, 5, -6, 0x222831);
setVox(world, 1, 5, -6, 0xE63946); setVox(world, 2, 5, -6, 0xE63946);

function makeBarrel(x, z) { setVox(world, x, 2, z, 0xA67C52); setVox(world, x, 3, z, 0x8B4513); }
function makeCrate(x, z) { setVox(world, x, 2, z, 0xD9A441); }
makeBarrel(-15, 2); makeBarrel(-12, 5); makeCrate(-14, 6); makeCrate(-13, 0);
makeBarrel(20, 3); makeBarrel(22, 4); makeCrate(21, 1); makeCrate(20, 0);
makePerson(world, -14, 2, 4, 0xE63946);
makePerson(world, 21, 2, 3, 0x3A86FF);
makePerson(world, -4, 2, -6, 0x2E8B57);

// small south-east island with palm
for (let x = 26; x <= 30; x++) for (let z = 19; z <= 22; z++) setVox(world, x, 0, z, 0xE9C46A);
setVox(world, 28, 1, 21, 0x8B4513); setVox(world, 28, 2, 21, 0x8B4513); setVox(world, 28, 3, 21, 0x8B4513);
setVox(world, 27, 4, 21, 0x2E8B57); setVox(world, 28, 4, 20, 0x2E8B57); setVox(world, 28, 4, 21, 0x3CB371);
setVox(world, 28, 4, 22, 0x2E8B57); setVox(world, 29, 4, 21, 0x2E8B57); setVox(world, 28, 5, 21, 0x2E8B57);

/* ---------- the ship ---------- */
for (let x = -9; x <= 9; x++) {
  const hw = Math.abs(x) >= 9 ? 0 : Math.abs(x) === 8 ? 1 : Math.abs(x) === 7 ? 2 : 3;
  for (let z = -hw; z <= hw; z++) {
    setVox(shipVox, x, 0, z, 0x8B2E1F);
    setVox(shipVox, x, 1, z, 0x2B2B2B);
    setVox(shipVox, x, 2, z, 0x3D2B1F);
  }
  if (Math.abs(x) <= 6 && x % 2 === 0) {
    setVox(shipVox, x, 2, 3, 0xFFD93D); setVox(shipVox, x, 2, -3, 0xFFD93D);
  }
}
// deck
for (let x = -8; x <= 8; x++) {
  const hw = Math.abs(x) >= 8 ? 1 : Math.abs(x) === 7 ? 2 : 3;
  for (let z = -hw; z <= hw; z++) setVox(shipVox, x, 3, z, ((x + z) % 2 === 0) ? 0xC8A165 : 0xB8915A);
  if (Math.abs(x) <= 7) { setVox(shipVox, x, 4, hw, 0x3D2B1F); setVox(shipVox, x, 4, -hw, 0x3D2B1F); }
}
box(shipVox, -7, 4, -2, -6, 4, 2, 0xC8A165); // stern castle
box(shipVox, 7, 4, -1, 8, 4, 1, 0xC8A165);   // bow deck

function makeSail(cx, y0, y1, hw) {
  for (let x = cx - hw; x <= cx + hw; x++) for (let y = y0; y <= y1; y++) {
    if ((x === cx - hw || x === cx + hw) && (y === y0 || y === y1)) continue;
    setVox(shipVox, x, y, 0, ((x + y) % 2 === 0) ? 0xF8F9FA : 0xE9ECEF);
  }
}
makeSail(6, 5, 9, 2);   // fore
makeSail(0, 7, 11, 3);  // main
makeSail(-6, 5, 9, 2);  // aft
// jib (triangle to the bowsprit)
for (let x = 7; x <= 12; x++) {
  const yTop = Math.round(9 - (x - 6) * (4 / 7));
  for (let y = 5; y <= yTop; y++) setVox(shipVox, x, y, 0, 0xF8F9FA);
}
// masts + yards (drawn after sails so mast stays visible)
function mast(x, h) { for (let y = 4; y <= h; y++) setVox(shipVox, x, y, 0, 0x6B3410); }
mast(6, 11); mast(0, 13); mast(-6, 11);
box(shipVox, 6, 10, -2, 6, 10, 2, 0x6B3410);
box(shipVox, 0, 12, -3, 0, 12, 3, 0x6B3410);
box(shipVox, -6, 10, -2, -6, 10, 2, 0x6B3410);
// flags
setVox(shipVox, 6, 12, 0, 0x3A86FF); setVox(shipVox, 7, 12, 0, 0x3A86FF);
setVox(shipVox, 0, 14, 0, 0xE63946); setVox(shipVox, 1, 14, 0, 0xE63946);
setVox(shipVox, -6, 12, 0, 0xFFD93D); setVox(shipVox, -5, 12, 0, 0xFFD93D);
// bowsprit + rigging
lineVox(shipVox, 9, 3, 0, 13, 5, 0, 0x6B3410);
lineVox(shipVox, 13, 5, 0, 6, 11, 0, 0x222831);
lineVox(shipVox, 6, 11, 0, 0, 13, 0, 0x222831);
lineVox(shipVox, 0, 13, 0, -6, 11, 0, 0x222831);
lineVox(shipVox, -6, 11, 0, -9, 4, 0, 0x222831);
// deck fittings
for (const cx of [-4, -2, 2, 4]) { setVox(shipVox, cx, 4, 2, 0x111111); setVox(shipVox, cx, 4, -2, 0x111111); }
setVox(shipVox, -4, 4, -1, 0xA67C52); setVox(shipVox, 4, 4, 1, 0xA67C52);
setVox(shipVox, -4, 4, 1, 0xD9A441); setVox(shipVox, 4, 4, -1, 0xD9A441);
setVox(shipVox, 8, 1, 3, 0x111111); setVox(shipVox, 8, 2, 3, 0x111111); setVox(shipVox, 8, 2, 4, 0x111111);
setVox(shipVox, -7, 5, 0, 0xFFD93D); // stern lantern
makePerson(shipVox, 2, 4, 1, 0xE63946);
makePerson(shipVox, -3, 4, -1, 0x3A86FF);
makePerson(shipVox, 5, 4, 0, 0x2E8B57);

/* ---------- clouds ---------- */
function makeCloud(cx, cy, cz) {
  box(cloudVox, cx - 2, cy, cz - 1, cx + 2, cy, cz + 1, 0xFFFFFF);
  setVox(cloudVox, cx - 1, cy + 1, cz, 0xFFFFFF);
  setVox(cloudVox, cx + 1, cy + 1, cz, 0xF1F5F9);
  setVox(cloudVox, cx, cy + 1, cz - 1, 0xFFFFFF);
  setVox(cloudVox, cx, cy + 1, cz + 1, 0xF1F5F9);
}
makeCloud(-20, 18, -10); makeCloud(-5, 20, 5); makeCloud(12, 19, -12);
makeCloud(22, 18, 10); makeCloud(0, 22, -18); makeCloud(-28, 19, 12);

/* ---------- assemble ---------- */
scene.add(buildInstanced(world));

const shipGroup = new THREE.Group();
shipGroup.position.set(0, 1, 3);
shipGroup.add(buildInstanced(shipVox));
scene.add(shipGroup);

const cloudsMesh = buildInstanced(cloudVox);
cloudsMesh.castShadow = false; cloudsMesh.receiveShadow = false;
scene.add(cloudsMesh);

// seagulls
const gulls = [];
function makeGull() {
  const g = new THREE.Group();
  const white = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x222831, roughness: 0.6 });
  g.add(new THREE.Mesh(new THREE.BoxGeometry(1, 0.35, 0.35), white));
  const wl = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.15, 0.35), dark); wl.position.x = -0.85; g.add(wl);
  const wr = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.15, 0.35), dark); wr.position.x = 0.85; g.add(wr);
  scene.add(g); return g;
}
for (const p of [
  { c: [10, 12, -2], r: 9, s: 0.45, ph: 0 },
  { c: [-12, 13, 6], r: 11, s: -0.35, ph: 2.1 },
  { c: [4, 11, 12], r: 7, s: 0.55, ph: 4.0 },
]) { gulls.push({ mesh: makeGull(), ...p }); }

/* ---------- UI ---------- */
const resetView = () => { camera.position.set(30, 18, 34); controls.target.set(0, 3, 2); controls.update(); };
document.getElementById('resetBtn').addEventListener('click', resetView);
document.getElementById('topBtn').addEventListener('click', () => {
  camera.position.set(0, 42, 5); controls.target.set(0, 2, 2); controls.update();
});
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.classList.toggle('active', controls.autoRotate);
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ---------- animate ---------- */
const clock = new THREE.Clock();
let t = 0;
function animate() {
  requestAnimationFrame(animate);
  t += clock.getDelta();

  shipGroup.position.y = 1 + Math.sin(t * 1.2) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.015;
  shipGroup.rotation.x = Math.cos(t * 0.8) * 0.012;

  cloudsMesh.position.x = Math.sin(t * 0.06) * 3;
  cloudsMesh.position.y = Math.sin(t * 0.1) * 0.3;

  for (const g of gulls) {
    const a = t * g.s + g.ph;
    g.mesh.position.set(g.c[0] + Math.cos(a) * g.r, g.c[1] + Math.sin(t * 0.8 + g.ph) * 0.6, g.c[2] + Math.sin(a) * g.r);
    g.mesh.rotation.y = -a;
  }

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```