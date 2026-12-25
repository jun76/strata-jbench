Here's a complete single-file voxel harbor scene — paste it into an HTML file and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>A Sailing Ship Calling at the Harbor — Voxel Scene</title>
<style>
  * { box-sizing: border-box; }
  html, body { height: 100%; }
  body {
    margin: 0;
    overflow: hidden;
    font-family: ui-sans-system, "Segoe UI", system-ui, -apple-system, sans-serif;
    background: #87ceeb;
    color: #fff;
  }
  #scene { position: fixed; inset: 0; }
  .vignette {
    position: fixed; inset: 0; pointer-events: none; z-index: 5;
    background: radial-gradient(ellipse at center, transparent 55%, rgba(0,20,35,.28) 100%);
  }
  .panel {
    position: fixed; top: 20px; left: 20px; z-index: 10; max-width: 360px;
    padding: 20px 22px; border-radius: 18px; pointer-events: none;
    background: linear-gradient(135deg, rgba(8,32,44,.72), rgba(8,32,44,.48));
    border: 1px solid rgba(255,255,255,.18);
    box-shadow: 0 18px 50px rgba(0,0,0,.28);
    backdrop-filter: blur(14px) saturate(1.2);
    -webkit-backdrop-filter: blur(14px) saturate(1.2);
  }
  .badge { font-size: 11px; letter-spacing: .18em; font-weight: 800; color: #ffd76a; margin-bottom: 8px; }
  h1 { margin: 0; font-size: 30px; line-height: 1.05; letter-spacing: -.03em; }
  .panel p { margin: 10px 0 0; color: rgba(255,255,255,.82); line-height: 1.5; font-size: 14px; }
  .stats { margin-top: 14px; font-size: 12px; display: flex; gap: 8px; flex-wrap: wrap; }
  .stats span {
    background: rgba(255,255,255,.12); padding: 6px 9px; border-radius: 999px;
    border: 1px solid rgba(255,255,255,.12);
  }
  .controls-bar {
    position: fixed; left: 50%; bottom: 20px; transform: translateX(-50%); z-index: 10;
    display: flex; gap: 8px; padding: 8px; border-radius: 999px;
    background: rgba(8,32,44,.62); border: 1px solid rgba(255,255,255,.18);
    backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
    box-shadow: 0 16px 40px rgba(0,0,0,.28);
  }
  button {
    appearance: none; border: 1px solid rgba(255,255,255,.16);
    background: rgba(255,255,255,.10); color: #fff; padding: 10px 14px;
    border-radius: 999px; font: 600 13px/1 inherit; cursor: pointer; white-space: nowrap;
    transition: background .15s, transform .15s;
  }
  button:hover { background: rgba(255,255,255,.22); transform: translateY(-1px); }
  button.active { background: #ffd76a; color: #14242e; border-color: transparent; }
  .hint {
    position: fixed; left: 20px; bottom: 22px; z-index: 9; font-size: 12px;
    color: rgba(255,255,255,.88); text-shadow: 0 1px 8px rgba(0,0,0,.55); pointer-events: none;
  }
  @media (max-width: 720px) {
    .panel { max-width: calc(100vw - 32px); padding: 16px; }
    h1 { font-size: 23px; }
    .hint { display: none; }
    .controls-bar { width: calc(100vw - 24px); flex-wrap: wrap; justify-content: center; border-radius: 20px; bottom: 12px; }
    button { flex: 1 1 auto; padding: 9px 10px; font-size: 12px; }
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
<div id="scene"></div>
<div class="vignette"></div>

<header class="panel">
  <div class="badge">● VOXEL HARBOR — THREE.JS</div>
  <h1>⚓ A Sailing Ship<br/>Calling at the Harbor</h1>
  <p>A voxel sailing ship moored beside a working harbor — warehouses, a lighthouse, market stalls, drifting clouds and animated waves. Orbit around it.</p>
  <div class="stats">
    <span id="voxel-count">Building…</span>
    <span>3 masts</span>
    <span>Drag · Zoom · Pan</span>
  </div>
</header>

<nav class="controls-bar" aria-label="Scene controls">
  <button id="rotateBtn" class="active" aria-label="Toggle auto rotate">⟳ Auto-rotate</button>
  <button id="motionBtn" aria-label="Pause motion">⏸ Pause motion</button>
  <button id="dayBtn" aria-label="Toggle day and dusk">🌙 Dusk</button>
  <button id="resetBtn" aria-label="Reset view">⌂ Reset view</button>
</nav>

<div class="hint">🖱 Left-drag orbit &nbsp;•&nbsp; Scroll zoom &nbsp;•&nbsp; Right-drag pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene / Camera ---------- */
const container = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x87ceeb, 65, 150);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(30, 21, 30);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.7;

/* ---------- Lights ---------- */
const hemi = new THREE.HemisphereLight(0xbfeaff, 0x5a4632, 0.95);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2cc, 2.1);
sun.position.set(35, 42, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55; sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55; sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 130;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
scene.add(sun);

const lampLight = new THREE.PointLight(0xffd76a, 0, 22, 1.8);
lampLight.position.set(24, 14.5, -18);
scene.add(lampLight);

/* ---------- Helpers ---------- */
function hash2(x, z) { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); }
function mulberry32(a) {
  return function() {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
const rand = mulberry32(20240607);

const voxels = new Map();
const windowKeys = new Set();
function setV(x, y, z, c) { voxels.set(`${x},${y},${z}`, [x, y, z, c]); }
function setWin(x, y, z, c = 0xffd76a) { windowKeys.add(`${x},${y},${z}`); setV(x, y, z, c); }
function boxV(x1, y1, z1, x2, y2, z2, c) {
  for (let x = Math.min(x1, x2); x <= Math.max(x1, x2); x++)
    for (let y = Math.min(y1, y2); y <= Math.max(y1, y2); y++)
      for (let z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) setV(x, y, z, c);
}
function lineV(x1, y1, z1, x2, y2, z2, c) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1), 1);
  for (let i = 0; i <= steps; i++)
    setV(Math.round(x1 + (x2 - x1) * i / steps), Math.round(y1 + (y2 - y1) * i / steps), Math.round(z1 + (z2 - z1) * i / steps), c);
}

const shipVoxels = new Map();
function setS(x, y, z, c) { shipVoxels.set(`${x},${y},${z}`, [x, y, z, c]); }
function boxS(x1, y1, z1, x2, y2, z2, c) {
  for (let x = Math.min(x1, x2); x <= Math.max(x1, x2); x++)
    for (let y = Math.min(y1, y2); y <= Math.max(y1, y2); y++)
      for (let z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) setS(x, y, z, c);
}
function lineS(x1, y1, z1, x2, y2, z2, c) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1), 1);
  for (let i = 0; i <= steps; i++)
    setS(Math.round(x1 + (x2 - x1) * i / steps), Math.round(y1 + (y2 - y1) * i / steps), Math.round(z1 + (z2 - z1) * i / steps), c);
}

/* ---------- Water & Land ---------- */
const waterPalette = [0x1f8aa8, 0x249db8, 0x2db3c9, 0x1d86a3];
for (let x = -40; x <= 32; x++)
  for (let z = -30; z <= 30; z++)
    setV(x, 0, z, waterPalette[Math.floor(hash2(x, z) * waterPalette.length)]);

function landColor(x, z) {
  const h = hash2(x * 3, z * 7);
  if (x <= -4) return h < 0.5 ? 0xe8d9a0 : 0xdfc98a;
  if (x <= 2 && z >= -9 && z <= 9) return [0x9aa3a8, 0x8f989e, 0xa6adb2][Math.floor(h * 3)];
  if (z === 3 || z === 4) return 0xc2a06a;
  return [0x5fae4d, 0x54a344, 0x6bb856][Math.floor(h * 3)];
}
for (let x = -6; x <= 32; x++)
  for (let z = -26; z <= 26; z++)
    setV(x, 1, z, landColor(x, z));

function hillHeight(x, z) {
  const dx = Math.abs(x - 24), dz = Math.abs(z + 18);
  if (dx <= 4 && dz <= 4) return 4;
  if (dx <= 7 && dz <= 7) return 3;
  if (dx <= 10 && dz <= 10) return 2;
  return 1;
}
for (let x = 14; x <= 32; x++)
  for (let z = -26; z <= -10; z++) {
    const h = hillHeight(x, z);
    for (let y = 2; y <= h; y++) setV(x, y, z, hash2(x + y, z) < 0.5 ? 0x54a344 : 0x5fae4d);
  }

/* ---------- Piers ---------- */
for (let x = -22; x <= -6; x++)
  for (let z = -1; z <= 1; z++) setV(x, 1, z, x % 2 === 0 ? 0x9c6b38 : 0xb07d42);
[-20, -16, -12, -8].forEach(x => { [-1, 1].forEach(z => { setV(x, 0, z, 0x5d3a1a); setV(x, 2, z, 0x5d3a1a); }); });
for (let x = -22; x <= -6; x++) { setV(x, 2, -1, 0x6e4a22); setV(x, 2, 1, 0x6e4a22); }

for (let x = -14; x <= -6; x++)
  for (let z = 11; z <= 13; z++) setV(x, 1, z, (x + z) % 2 ? 0xa9743c : 0x8f6030);
[-13, -9].forEach(x => { [11, 13].forEach(z => { setV(x, 0, z, 0x5d3a1a); setV(x, 2, z, 0x5d3a1a); }); });

for (let z = -9; z <= 9; z++) if (z < -1 || z > 1) setV(-6, 2, z, 0x7e8890);

/* ---------- Buildings ---------- */
function buildHouse(x, z, w, d, h, wall, roof) {
  boxV(x, 2, z, x + w - 1, 1 + h, z + d - 1, wall);
  const doorX = x + Math.floor(w / 2);
  setV(doorX, 2, z + d - 1, 0x4a2f18);
  if (h > 2) setV(doorX, 3, z + d - 1, 0x4a2f18);
  for (let wx = x + 1; wx < x + w - 1; wx += 2) if (wx !== doorX) setWin(wx, 3, z + d - 1);
  for (let wz = z + 1; wz < z + d - 1; wz += 2) setWin(x, 3, wz);
  let rx1 = x - 1, rx2 = x + w, rz1 = z - 1, rz2 = z + d, ry = 2 + h;
  while (rx1 <= rx2 && rz1 <= rz2) {
    boxV(rx1, ry, rz1, rx2, ry, rz2, roof);
    rx1++; rx2--; rz1++; rz2--; ry++;
  }
}
buildHouse(6, 12, 6, 5, 3, 0xe9dcc0, 0xa85838);
buildHouse(15, 13, 5, 5, 3, 0xdcc7a0, 0x8a4a38);
buildHouse(24, 10, 6, 5, 3, 0xeee2c6, 0xb05f3c);
buildHouse(2, 18, 7, 5, 3, 0xd8b98a, 0x7d4a32);
buildHouse(15, -5, 5, 4, 2, 0xf0e2b0, 0x9c5b3d);
buildHouse(7, -12, 9, 7, 4, 0xc9ab7d, 0x6e5a45);
boxV(11, 2, -6, 13, 4, -6, 0x4a2f18); // warehouse big door

function tree(x, z) {
  for (let y = 2; y <= 4; y++) setV(x, y, z, 0x6b4423);
  const greens = [0x3f8f3a, 0x4da844, 0x5cba4e];
  for (let dy = 0; dy <= 2; dy++) {
    const y = 5 + dy, r = dy === 2 ? 1 : 2;
    for (let dx = -2; dx <= 2; dx++)
      for (let dz = -2; dz <= 2; dz++)
        if (dx * dx + dz * dz <= r * r + (dy === 2 ? 0 : 0.5))
          setV(x + dx, y, z + dz, greens[Math.floor(hash2(x + dx, z + dz) * 3)]);
  }
}
[[-2, -14], [3, -8], [12, 6], [20, 2], [28, 16], [10, 20], [28, -4], [5, -18], [-2, 14]].forEach(([x, z]) => tree(x, z));

function crateStack(x, z, n = 2) { for (let i = 0; i < n; i++) setV(x, 2 + i, z, i % 2 ? 0xa8763e : 0xb98a4a); }
function barrel(x, z) { setV(x, 2, z, 0x9c5b33); setV(x, 3, z, 0x8a4f2a); }
crateStack(-4, 5, 3); crateStack(-4, 6, 2); crateStack(4, -14, 2); crateStack(5, -14, 3);
barrel(-3, 4); barrel(-3, 5); barrel(14, -14); barrel(15, -14); barrel(20, 12);

function stall(x, z) {
  boxV(x, 2, z, x + 2, 2, z + 2, 0xa9743c);
  [[x, z], [x + 2, z], [x, z + 2], [x + 2, z + 2]].forEach(([px, pz]) => { setV(px, 3, pz, 0x5d3a1a); setV(px, 4, pz, 0x5d3a1a); });
  setV(x + 1, 3, z + 1, 0xd94a3a); setV(x, 3, z + 1, 0x4da844);
  setV(x + 2, 3, z + 1, 0xf2c531); setV(x + 1, 3, z, 0x7ac74f); setV(x + 1, 3, z + 2, 0xd94a3a);
  for (let dx = 0; dx <= 2; dx++) for (let dz = 0; dz <= 2; dz++) setV(x + dx, 5, z + dz, dx % 2 ? 0x9c4a3a : 0xf0e2c0);
}
stall(4, 8); stall(20, 6);

function lantern(x, z) { setV(x, 2, z, 0x2f2f35); setV(x, 3, z, 0x2f2f35); setWin(x, 4, z); }
lantern(-4, -5); lantern(4, -5); lantern(12, -5); lantern(20, -5); lantern(-4, 8); lantern(12, 8);

function flagPole(x, z, c) {
  for (let y = 2; y <= 6; y++) setV(x, y, z, 0x5d3a1a);
  setV(x - 1, 6, z, c); setV(x - 2, 6, z, c); setV(x - 1, 5, z, c);
}
flagPole(0, -4, 0xc94a3a); flagPole(8, 1, 0x3a7ac9); flagPole(26, 2, 0xc94a3a);

function cart(x, z) {
  boxV(x, 2, z, x + 2, 2, z + 1, 0x9c6b38);
  setV(x + 1, 2, z - 1, 0x3a2a1a); setV(x + 1, 2, z + 2, 0x3a2a1a); setV(x + 1, 3, z, 0xb98a4a);
}
cart(10, 6); cart(-2, 14);

for (let x = -4; x <= 28; x += 3) setV(x, 2, -10, 0x6e4a22);
lineV(-4, 2, -10, 28, 2, -10, 0x6e4a22);

/* Lighthouse on the hill */
(function lighthouse() {
  for (let y = 5; y <= 12; y++) {
    const c = (y <= 6 || (y >= 9 && y <= 10)) ? 0xf2f2f2 : 0xc94a3a;
    boxV(22, y, -20, 26, y, -16, c);
  }
  boxV(21, 13, -21, 27, 13, -15, 0x3a3a42);
  boxV(23, 14, -19, 25, 14, -17, 0xffd76a);
  boxV(22, 15, -20, 26, 15, -16, 0xb03a2a);
  boxV(23, 16, -19, 25, 16, -17, 0x8a2f24);
  setV(24, 17, -18, 0x8a2f24);
  setV(24, 5, -16, 0x3a2a1a); setV(24, 6, -16, 0x3a2a1a);
  setWin(24, 9, -16);
})();

function island(cx, cz) {
  boxV(cx - 2, 1, cz - 2, cx + 2, 1, cz + 2, 0xe6d28a);
  boxV(cx - 1, 1, cz - 1, cx + 1, 1, cz + 1, 0x5fae4d);
  tree(cx, cz);
}
island(-34, -20); island(-36, 18);

/* Distant ship + rowboat */
boxV(-38, 1, -13, -34, 1, -11, 0x6b3a1f);
boxV(-37, 2, -13, -35, 2, -11, 0x8a4a26);
for (let y = 2; y <= 5; y++) setV(-36, y, -12, 0x5d3a1a);
boxV(-36, 3, -12, -36, 4, -11, 0xf7ecd0);
boxV(-13, 1, -10, -11, 1, -8, 0x8a4a26);
setV(-12, 1, -9, 0xc9a67a); setV(-12, 2, -9, 0x5d3a1a);

/* ---------- The Sailing Ship ---------- */
(function buildShip() {
  for (let x = -9; x <= 9; x++) {
    let half = 3;
    if (x > 5) half = Math.max(1, Math.round(3 - (x - 5) * 0.6));
    if (x < -7) half = Math.max(1, Math.round(3 - (-x - 7) * 0.5));
    const bottomHalf = Math.max(1, half - 1);
    for (let z = -bottomHalf; z <= bottomHalf; z++) setS(x, 0, z, 0x4a2a16);
    for (let z = -half; z <= half; z++) {
      setS(x, 1, z, Math.abs(z) === half ? 0x1f1f24 : 0x6b3a1f);
      setS(x, 2, z, Math.abs(z) === half ? 0x1f1f24 : 0xd9b07a);
    }
  }
  setS(10, 1, 0, 0xf2c531); setS(10, 2, 0, 0xf2c531); setS(10, 3, 0, 0xf2f2f2); setS(11, 3, 0, 0x8a6a2a);
  boxS(-9, 3, -1, -7, 3, 1, 0x8a4a2a);
  boxS(-9, 4, -1, -7, 4, 1, 0x6b3a1f);
  setS(-9, 3, -1, 0xffd76a); setS(-9, 3, 0, 0xffd76a); setS(-9, 3, 1, 0xffd76a);
  boxS(2, 3, -1, 4, 3, 1, 0xe0c99a);
  boxS(2, 4, -1, 4, 4, 1, 0x8a5a33);
  setS(3, 3, 1, 0xffd76a); setS(3, 3, -1, 0xffd76a);
  [-5, -3, -1, 1, 3, 5].forEach(x => { setS(x, 3, -3, 0x222222); setS(x, 3, 3, 0x222222); });
  boxS(-2, 4, -1, 0, 4, 1, 0xf2f2f2);

  function addSail(mastX, yardY, half) {
    for (let y = yardY - 3; y <= yardY - 1; y++) {
      const w = Math.max(1, half - 1);
      for (let z = -w; z <= w; z++) {
        if (y === yardY - 3 && Math.abs(z) === w) continue;
        setS(mastX, y, z, (y + z) % 2 === 0 ? 0xf7ecd0 : 0xead9b0);
      }
    }
  }
  function addMast(mastX, top, yards, flagColor) {
    yards.forEach(({ y, half }) => addSail(mastX, y, half));
    yards.forEach(({ y, half }) => { for (let z = -half; z <= half; z++) setS(mastX, y, z, 0x4a2f16); });
    for (let y = 3; y <= top; y++) setS(mastX, y, 0, 0x5d3a1a);
    setS(mastX - 1, top + 1, 0, flagColor); setS(mastX - 2, top + 1, 0, flagColor); setS(mastX - 1, top, 0, flagColor);
  }
  addSail(0, 7, 3);
  addMast(6, 13, [{ y: 10, half: 3 }, { y: 12, half: 2 }], 0x3a7ac9);
  addMast(0, 15, [{ y: 8, half: 3 }, { y: 11, half: 3 }, { y: 13, half: 2 }], 0xc94a3a);
  addMast(-6, 11, [{ y: 7, half: 2 }, { y: 9, half: 2 }], 0x3fae4d);

  lineS(8, 3, 0, 12, 5, 0, 0x5d3a1a);
  lineS(6, 13, 0, 12, 5, 0, 0x2b2118);
  lineS(0, 15, 0, 12, 5, 0, 0x2b2118);
  lineS(0, 15, 0, -9, 4, 0, 0x2b2118);
  lineS(-6, 11, 0, -9, 4, 0, 0x2b2118);
  lineS(6, 13, 0, 0, 15, 0, 0x2b2118);
  lineS(0, 15, 0, -6, 11, 0, 0x2b2118);
  lineS(0, 14, 0, 0, 3, -3, 0x2b2118);
  lineS(0, 14, 0, 0, 3, 3, 0x2b2118);
  lineS(6, 12, 0, 6, 3, -3, 0x2b2118);
  lineS(6, 12, 0, 6, 3, 3, 0x2b2118);
})();

/* ---------- Instancing ---------- */
function buildInstanced(map) {
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ roughness: 0.95, metalness: 0.0 }),
    map.size
  );
  const dummy = new THREE.Object3D();
  const col = new THREE.Color();
  const keyToIndex = new Map();
  let i = 0;
  for (const [k, v] of map) {
    dummy.position.set(v[0], v[1], v[2]);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(1, 1, 1);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, col.setHex(v[3]));
    keyToIndex.set(k, i);
    i++;
  }
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return { mesh, keyToIndex };
}

const { mesh: staticMesh, keyToIndex } = buildInstanced(voxels);
scene.add(staticMesh);

const { mesh: shipMesh } = buildInstanced(shipVoxels);
const shipGroup = new THREE.Group();
shipGroup.add(shipMesh);
shipGroup.position.set(-19, 0.3, 6);
scene.add(shipGroup);

const windowIndices = [...windowKeys].map(k => keyToIndex.get(k)).filter(v => v !== undefined);
document.getElementById('voxel-count').textContent =
  `${(voxels.size + shipVoxels.size).toLocaleString()} voxels`;

/* ---------- Sun, lighthouse beam, clouds, gulls, waves ---------- */
const sunMesh = new THREE.Mesh(
  new THREE.SphereGeometry(3, 16, 16),
  new THREE.MeshBasicMaterial({ color: 0xffdf8a, fog: false })
);
sunMesh.position.set(55, 42, -55);
scene.add(sunMesh);

const beamGroup = new THREE.Group();
beamGroup.position.set(24, 14.5, -18);
const beamGeo = new THREE.ConeGeometry(2.4, 13, 20, 1, true);
const beamMat = new THREE.MeshBasicMaterial({ color: 0xffe9a0, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide });
const cone1 = new THREE.Mesh(beamGeo, beamMat); cone1.rotation.z = -Math.PI / 2; cone1.position.x = 6.5; beamGroup.add(cone1);
const cone2 = new THREE.Mesh(beamGeo, beamMat); cone2.rotation.z = Math.PI / 2; cone2.position.x = -6.5; beamGroup.add(cone2);
beamGroup.visible = false;
scene.add(beamGroup);

const clouds = [];
function makeCloud(x, y, z, s = 1) {
  const shape = [[0,0,0],[1,0,0],[2,0,0],[-1,0,0],[-2,0,0],[0,0,1],[1,0,1],[0,0,-1],[-1,0,-1],[0,1,0],[1,1,0],[-1,1,0],[2,1,0],[0,1,1]];
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1.2, 0.9, 1.2),
    new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1 }),
    shape.length
  );
  const d = new THREE.Object3D(), col = new THREE.Color();
  shape.forEach((p, i) => {
    d.position.set(p[0] * s, p[1] * s, p[2] * s);
    d.updateMatrix();
    mesh.setMatrixAt(i, d.matrix);
    mesh.setColorAt(i, col.setHex(i % 3 === 0 ? 0xf2f7fb : 0xffffff));
  });
  const group = new THREE.Group();
  group.position.set(x, y, z);
  group.add(mesh);
  scene.add(group);
  clouds.push({ group, speed: 0.4 + Math.random() * 0.5 });
}
makeCloud(-20, 20, -10, 1.2); makeCloud(10, 24, 5, 1); makeCloud(25, 22, -15, 1.3);
makeCloud(-30, 18, 15, 0.9); makeCloud(5, 26, 20, 1.1); makeCloud(-10, 22, -25, 1);

const gulls = [];
function makeGull(radius, height, speed, phase) {
  const group = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.22, 0.22), mat); body.castShadow = true; group.add(body);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.2, 0.2), mat); head.position.set(0.55, 0.1, 0); group.add(head);
  const beak = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.08, 0.08), new THREE.MeshStandardMaterial({ color: 0xf2a93b }));
  beak.position.set(0.78, 0.08, 0); group.add(beak);
  function makeWing(side) {
    const pivot = new THREE.Group(); pivot.position.set(0, 0.08, side * 0.08);
    const wing = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.06, 1.25), mat);
    wing.position.z = side * 0.62; pivot.add(wing); group.add(pivot); return pivot;
  }
  const wingL = makeWing(1), wingR = makeWing(-1);
  scene.add(group);
  gulls.push({ group, wingL, wingR, radius, height, speed, phase });
}
makeGull(14, 13, 0.18, 0); makeGull(18, 15, 0.13, 2); makeGull(11, 11, 0.22, 4);

const WAVE_COUNT = 800;
const waveData = [];
function inPier(x, z) {
  return (x >= -22 && x <= -6 && z >= -1 && z <= 1) || (x >= -14 && x <= -6 && z >= 11 && z <= 13);
}
while (waveData.length < WAVE_COUNT) {
  const x = -39 + rand() * 32, z = -29 + rand() * 58;
  if (inPier(x, z)) continue;
  waveData.push({ x, z, phase: rand() * Math.PI * 2, foam: rand() < 0.22 });
}
const waveMesh = new THREE.InstancedMesh(
  new THREE.BoxGeometry(1, 0.6, 1),
  new THREE.MeshStandardMaterial({ roughness: 0.4, metalness: 0.1 }),
  WAVE_COUNT
);
{
  const d = new THREE.Object3D(), col = new THREE.Color();
  waveData.forEach((w, i) => {
    d.position.set(w.x, 1, w.z); d.updateMatrix();
    waveMesh.setMatrixAt(i, d.matrix);
    waveMesh.setColorAt(i, col.setHex(w.foam ? 0xffffff : (rand() < 0.5 ? 0x8ad8e8 : 0x5ec2d6)));
  });
  waveMesh.instanceMatrix.needsUpdate = true;
  if (waveMesh.instanceColor) waveMesh.instanceColor.needsUpdate = true;
}
waveMesh.receiveShadow = true;
waveMesh.frustumCulled = false;
scene.add(waveMesh);

/* ---------- Day / Dusk ---------- */
let autoRotate = true, paused = false, isDusk = false;

function applyLighting() {
  scene.background.set(isDusk ? 0x35406b : 0x87ceeb);
  scene.fog.color.set(isDusk ? 0x35406b : 0x87ceeb);
  scene.fog.near = isDusk ? 50 : 65;
  scene.fog.far = isDusk ? 130 : 150;
  sun.color.set(isDusk ? 0xffa05a : 0xfff2cc);
  sun.intensity = isDusk ? 1.1 : 2.1;
  sun.position.set(isDusk ? -32 : 35, isDusk ? 16 : 42, 25);
  hemi.intensity = isDusk ? 0.35 : 0.95;
  hemi.color.set(isDusk ? 0x8aa0d0 : 0xbfeaff);
  hemi.groundColor.set(isDusk ? 0x2a2438 : 0x5a4632);
  lampLight.intensity = isDusk ? 25 : 0;
  beamGroup.visible = isDusk;
  sunMesh.visible = !isDusk;
  const c = new THREE.Color(isDusk ? 0xffd94d : 0x9db8c8);
  windowIndices.forEach(idx => staticMesh.setColorAt(idx, c));
  if (staticMesh.instanceColor) staticMesh.instanceColor.needsUpdate = true;
}
applyLighting();

/* ---------- UI ---------- */
const rotateBtn = document.getElementById('rotateBtn');
const motionBtn = document.getElementById('motionBtn');
const dayBtn = document.getElementById('dayBtn');
const resetBtn = document.getElementById('resetBtn');

function updateRotateBtn() { rotateBtn.classList.toggle('active', autoRotate); }
rotateBtn.addEventListener('click', () => {
  autoRotate = !autoRotate;
  controls.autoRotate = autoRotate;
  updateRotateBtn();
});
controls.addEventListener('start', () => {
  if (autoRotate) { autoRotate = false; controls.autoRotate = false; updateRotateBtn(); }
});
motionBtn.addEventListener('click', () => {
  paused = !paused;
  motionBtn.textContent = paused ? '▶ Resume motion' : '⏸ Pause motion';
  motionBtn.classList.toggle('active', paused);
});
dayBtn.addEventListener('click', () => {
  isDusk = !isDusk;
  applyLighting();
  dayBtn.textContent = isDusk ? '☀️ Switch to Day' : '🌙 Switch to Dusk';
});
resetBtn.addEventListener('click', () => {
  camera.position.set(30, 21, 30);
  controls.target.set(0, 4, 0);
  controls.update();
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ---------- Animation ---------- */
const clock = new THREE.Clock();
const dummy = new THREE.Object3D();

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const elapsed = clock.elapsedTime;

  if (!paused) {
    shipGroup.position.y = 0.3 + Math.sin(elapsed * 1.1) * 0.18;
    shipGroup.rotation.z = Math.sin(elapsed * 0.9) * 0.015;
    shipGroup.rotation.x = Math.sin(elapsed * 0.7 + 1) * 0.012;

    waveData.forEach((w, i) => {
      dummy.position.set(w.x, 1 + Math.sin(elapsed * 1.6 + w.phase) * 0.22, w.z);
      dummy.rotation.set(0, 0, 0); dummy.scale.set(1, 1, 1); dummy.updateMatrix();
      waveMesh.setMatrixAt(i, dummy.matrix);
    });
    waveMesh.instanceMatrix.needsUpdate = true;

    clouds.forEach(c => {
      c.group.position.x += c.speed * dt;
      if (c.group.position.x > 48) c.group.position.x = -48;
    });

    gulls.forEach(g => {
      const angle = elapsed * g.speed + g.phase;
      const px = -14 + Math.cos(angle) * g.radius;
      const pz = 2 + Math.sin(angle) * g.radius * 0.75;
      const py = g.height + Math.sin(elapsed * 1.4 + g.phase) * 0.7;
      g.group.position.set(px, py, pz);
      const na = angle + 0.08;
      g.group.lookAt(-14 + Math.cos(na) * g.radius, py, 2 + Math.sin(na) * g.radius * 0.75);
      const flap = Math.sin(elapsed * 9 + g.phase) * 0.65;
      g.wingL.rotation.x = flap;
      g.wingR.rotation.x = -flap;
    });

    if (beamGroup.visible) beamGroup.rotation.y += dt * 0.55;
  }

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```