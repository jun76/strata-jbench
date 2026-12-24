```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>A Sailing Ship Calling at a Harbor — Voxel Diorama</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 100%; height: 100%; overflow: hidden; font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: #8ecfee; }
  #app { position: fixed; inset: 0; }
  #app canvas { display: block; }

  .panel {
    position: absolute; top: 20px; left: 20px; z-index: 10; pointer-events: none;
    max-width: 380px; padding: 22px 24px; border-radius: 20px;
    background: rgba(255,255,255,.84); backdrop-filter: blur(14px);
    border: 1px solid rgba(255,255,255,.65); box-shadow: 0 18px 45px rgba(10,45,75,.22);
  }
  .eyebrow { font-size: 11px; letter-spacing: .22em; font-weight: 800; color: #2563eb; margin-bottom: 8px; }
  h1 { font-size: clamp(28px, 4vw, 42px); line-height: 1.02; letter-spacing: -.03em; color: #12314f; }
  .panel p { margin-top: 10px; font-size: 14px; line-height: 1.55; color: #4b657d; }
  .badges { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 14px; }
  .badges span { font-size: 12px; font-weight: 700; color: #27455e; background: #e8f1f9; border: 1px solid #d3e5f3; padding: 6px 9px; border-radius: 999px; }
  .badges span:last-child { background: #fff7d6; border-color: #f3df9a; }

  .stats {
    position: absolute; top: 20px; right: 20px; z-index: 10; pointer-events: none;
    background: rgba(10,35,58,.62); color: #fff; backdrop-filter: blur(10px);
    padding: 10px 13px; border-radius: 999px; font-size: 13px; font-weight: 700; border: 1px solid rgba(255,255,255,.22);
  }

  .controls {
    position: absolute; left: 50%; bottom: 22px; transform: translateX(-50%); z-index: 10;
    display: flex; flex-wrap: wrap; justify-content: center; gap: 5px;
    padding: 6px; border-radius: 999px; background: rgba(255,255,255,.88); backdrop-filter: blur(14px);
    border: 1px solid rgba(255,255,255,.65); box-shadow: 0 14px 35px rgba(10,45,75,.22);
  }
  .controls button {
    border: 0; background: transparent; color: #27455e; cursor: pointer;
    font: inherit; font-size: 13px; font-weight: 750; padding: 9px 14px; border-radius: 999px; white-space: nowrap;
  }
  .controls button:hover { background: #e6f0f8; }
  .controls button.active { background: #2563eb; color: #fff; }
  .controls .divider { width: 1px; background: #d3e5f3; margin: 4px 2px; }

  .hint {
    position: absolute; right: 20px; bottom: 24px; z-index: 9; pointer-events: none;
    background: rgba(10,30,50,.55); color: #fff; padding: 9px 13px; border-radius: 999px;
    font-size: 13px; font-weight: 600; backdrop-filter: blur(8px);
  }
  @media (max-width: 760px) {
    .hint, .stats { display: none; }
    .panel { max-width: calc(100vw - 40px); padding: 18px; }
    .controls { bottom: 14px; width: calc(100% - 24px); border-radius: 20px; }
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
  <div class="eyebrow">VOXEL DIORAMA</div>
  <h1>⚓ A Sailing Ship<br>Calling at a Harbor</h1>
  <p>A three-masted ship under full sail, a wooden pier, a striped lighthouse and a seaside town — built entirely from voxels.</p>
  <div class="badges">
    <span>🛳️ Ship</span><span>🏮 Lighthouse</span><span>⚓ Pier</span><span>🏘️ Town</span>
    <span><b id="voxelCount">…</b> voxels</span>
  </div>
</div>

<div class="stats">☀️ Day &nbsp;•&nbsp; 🌊 Animated water &nbsp;•&nbsp; 🐦 Seagulls</div>

<div class="controls">
  <button class="active" data-view="overview">🌊 Overview</button>
  <button data-view="ship">🛳️ Ship</button>
  <button data-view="harbor">⚓ Harbor</button>
  <button data-view="lighthouse">🏮 Lighthouse</button>
  <div class="divider"></div>
  <button id="autoBtn">⏸ Auto-Rotate</button>
</div>

<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene / Camera ---------- */
const container = document.getElementById('app');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecfee);
scene.fog = new THREE.Fog(0x8ecfee, 65, 140);

const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 300);
camera.position.set(26, 16, 32);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, -3);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 9;
controls.maxDistance = 75;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.55;

/* ---------- Lights ---------- */
scene.add(new THREE.HemisphereLight(0xbfe8ff, 0x3a6a4a, 0.95));
const sun = new THREE.DirectionalLight(0xfff2cc, 1.9);
sun.position.set(25, 38, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -42; sun.shadow.camera.right = 42;
sun.shadow.camera.top = 42; sun.shadow.camera.bottom = -42;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 110;
sun.shadow.bias = -0.0005;
scene.add(sun);

/* ---------- Voxel helpers ---------- */
class VoxelBuilder {
  constructor() { this.map = new Map(); }
  add(x, y, z, color) {
    this.map.set(`${x}|${y}|${z}`, { x, y, z, color: new THREE.Color(color) });
    return this;
  }
  box(x0, y0, z0, x1, y1, z1, color) {
    for (let x = x0; x <= x1; x++)
      for (let y = y0; y <= y1; y++)
        for (let z = z0; z <= z1; z++) this.add(x, y, z, color);
    return this;
  }
  build() {
    const items = [...this.map.values()];
    const mesh = new THREE.InstancedMesh(
      new THREE.BoxGeometry(1, 1, 1),
      new THREE.MeshLambertMaterial({ color: 0xffffff }),
      items.length
    );
    const dummy = new THREE.Object3D();
    items.forEach((v, i) => {
      dummy.position.set(v.x, v.y, v.z);
      dummy.rotation.set(0, 0, 0); dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      mesh.setColorAt(i, v.color);
    });
    mesh.castShadow = true; mesh.receiveShadow = true;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    return { mesh, count: items.length };
  }
}

function hash2(x, z) {
  let h = (x * 374761393 + z * 668265263) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967295;
}

function barrel(b, x, y, z) { b.add(x, y, z, 0x8a5a2b); b.add(x, y + 1, z, 0x7a4d24); }
function crate(b, x, y, z) { b.add(x, y, z, 0xb57f3e); }

function makeHouse(b, cx, cz, w, d, h, wall, roof) {
  const x0 = cx - Math.floor(w / 2), z0 = cz - Math.floor(d / 2);
  for (let x = x0; x < x0 + w; x++)
    for (let z = z0; z < z0 + d; z++)
      for (let y = 2; y < 2 + h; y++) b.add(x, y, z, wall);
  const frontZ = cz + Math.floor(d / 2);
  [-Math.floor(w / 2) + 1, Math.floor(w / 2) - 1].forEach(off => {
    b.add(cx + off, 3, frontZ, 0xffd94a);
    if (h >= 5) b.add(cx + off, 2 + h - 2, frontZ, 0xffd94a);
  });
  b.add(cx, 2, frontZ, 0x5a3a1e); b.add(cx, 3, frontZ, 0x5a3a1e);
  let rw = w, rd = d, ry = 2 + h;
  while (rw >= 1 && rd >= 1) {
    const rx = cx - Math.floor(rw / 2), rz = cz - Math.floor(rd / 2);
    for (let x = rx; x < rx + rw; x++)
      for (let z = rz; z < rz + rd; z++) b.add(x, ry, z, roof);
    rw -= 2; rd -= 2; ry++;
  }
}

function tree(b, cx, cz) {
  b.add(cx, 2, cz, 0x6b4423); b.add(cx, 3, cz, 0x6b4423);
  b.box(cx - 1, 4, cz - 1, cx + 1, 4, cz + 1, 0x4da04a);
  b.box(cx - 1, 5, cz - 1, cx + 1, 5, cz + 1, 0x3d8a3a);
  b.add(cx, 6, cz, 0x55b04f); b.add(cx - 1, 6, cz, 0x3d8a3a);
  b.add(cx + 1, 6, cz, 0x3d8a3a); b.add(cx, 6, cz - 1, 0x3d8a3a); b.add(cx, 6, cz + 1, 0x3d8a3a);
}

function rock(b, x, z) {
  b.add(x, 0, z, 0x8a8f96); b.add(x + 1, 0, z, 0x7a7f86); b.add(x, 1, z, 0x9aa0a8);
}

/* ---------- Static harbor ---------- */
const staticBuilder = new VoxelBuilder();

// Water
for (let x = -35; x <= 35; x++) for (let z = -19; z <= 25; z++) {
  const r = hash2(x, z);
  let c = r < .12 ? 0x4aa6e0 : r < .38 ? 0x2f86c8 : r < .68 ? 0x267ab9 : r < .92 ? 0x1e6cad : 0x3d97d8;
  if (r > .985) c = 0xcfeeff;
  if (z === -19) c = 0xdcc078;
  staticBuilder.add(x, -1, z, c);
}

// Land behind the harbor
for (let x = -35; x <= 35; x++) for (let z = -29; z <= -20; z++) {
  staticBuilder.add(x, 0, z, hash2(x * 3, z) > .5 ? 0x8a6742 : 0x7a5a36);
  let grass = hash2(x, z * 7) > .85 ? 0x6bb85a : hash2(x, z * 7) > .4 ? 0x55a04a : 0x4a9443;
  if (z === -20) grass = 0xe2c98a;
  if (x >= -2 && x <= 2 && z <= -21) grass = 0xc2a678;
  staticBuilder.add(x, 1, z, grass);
}

// Town
[
  { cx: -28, cz: -24, w: 6, d: 5, h: 4, wall: 0xf2e3c6, roof: 0xb84a3a },
  { cx: -21, cz: -24, w: 5, d: 5, h: 5, wall: 0xa8c8e8, roof: 0x7a4a2e },
  { cx: -14, cz: -24, w: 6, d: 5, h: 4, wall: 0xf6cfa0, roof: 0x8a3f3a },
  { cx: -7,  cz: -24, w: 5, d: 5, h: 6, wall: 0xe8e8e8, roof: 0x4a6a8a },
  { cx: 0,   cz: -24, w: 7, d: 5, h: 5, wall: 0xf2d0a8, roof: 0xb84a3a },
  { cx: 7,   cz: -24, w: 5, d: 5, h: 4, wall: 0xbfe0c8, roof: 0x7a4a2e },
  { cx: 13,  cz: -24, w: 6, d: 5, h: 5, wall: 0xf8f0d0, roof: 0x8a4a5a },
  { cx: 27,  cz: -24, w: 6, d: 5, h: 4, wall: 0xf2c9a8, roof: 0xa03a2e }
].forEach(h => makeHouse(staticBuilder, h.cx, h.cz, h.w, h.d, h.h, h.wall, h.roof));

// Church tower
for (let y = 2; y <= 10; y++) for (let x = 20; x <= 22; x++) for (let z = -25; z <= -22; z++)
  staticBuilder.add(x, y, z, 0xe8e8e8);
[4, 6, 8].forEach(y => staticBuilder.add(21, y, -22, 0xffd94a));
staticBuilder.add(21, 2, -22, 0x5a3a1e); staticBuilder.add(21, 3, -22, 0x5a3a1e);
staticBuilder.box(20, 11, -25, 22, 11, -22, 0x4a6a8a);
staticBuilder.box(20, 12, -24, 22, 12, -23, 0x4a6a8a);
staticBuilder.box(21, 13, -24, 21, 13, -23, 0x4a6a8a);
staticBuilder.add(21, 14, -23, 0xf2c14e); staticBuilder.add(21, 15, -23, 0xf2c14e);

[-32, -26, -18, -11, -3, 5, 11, 19, 26, 32].forEach(x => tree(staticBuilder, x, -28));

// Pier
for (let x = -18; x <= 18; x++) for (let z = -21; z <= -10; z++) {
  let c = ((x + z) % 2 === 0) ? 0x9a7343 : 0x8a6238;
  if (z === -10 || z === -21 || x === -18 || x === 18) c = 0x6e4e28;
  staticBuilder.add(x, 1, z, c);
}
[-18, -14, -10, -6, -2, 2, 6, 10, 14, 18].forEach(sx =>
  [-20, -15, -10].forEach(sz => { staticBuilder.add(sx, 0, sz, 0x5a3d22); staticBuilder.add(sx, -1, sz, 0x5a3d22); })
);
for (let x = -18; x <= 18; x += 3) staticBuilder.add(x, 2, -10, 0x3d2812);
[[-14, -11], [-4, -11], [6, -11]].forEach(([x, z]) => staticBuilder.add(x, 2, z, 0x2e2e33));

// Pier props
barrel(staticBuilder, -15, 2, -13); barrel(staticBuilder, -14, 2, -13); crate(staticBuilder, -14, 4, -13);
crate(staticBuilder, 8, 2, -12); crate(staticBuilder, 8, 2, -13); barrel(staticBuilder, 11, 2, -12);
crate(staticBuilder, -4, 2, -11); barrel(staticBuilder, 3, 2, -13);
[-14, -6, 2, 10].forEach(lx => {
  staticBuilder.add(lx, 2, -11, 0x3a3a3a); staticBuilder.add(lx, 3, -11, 0x3a3a3a);
  staticBuilder.add(lx, 4, -11, 0x3a3a3a); staticBuilder.add(lx, 5, -11, 0xffe27a); staticBuilder.add(lx, 6, -11, 0x3a3a3a);
});

// Crane
for (let y = 2; y <= 7; y++) staticBuilder.add(-12, y, -14, 0x6e4e28);
for (let z = -14; z <= -8; z++) staticBuilder.add(-12, 7, z, 0x7a5a33);
staticBuilder.add(-12, 6, -12, 0x6e4e28); staticBuilder.add(-12, 5, -11, 0x6e4e28);
[4, 5, 6].forEach(y => staticBuilder.add(-12, y, -9, 0xc9c9c9));
crate(staticBuilder, -12, 3, -9); crate(staticBuilder, -12, 2, -9);

// Lighthouse (east end of pier)
const lhX = 16, lhZ = -19;
for (let y = 2; y <= 9; y++) {
  const half = y < 5 ? 2 : 1;
  const col = ((y - 2) % 2 === 0) ? 0xc33a3a : 0xf2efe8;
  for (let dx = -half; dx <= half; dx++) for (let dz = -half; dz <= half; dz++)
    staticBuilder.add(lhX + dx, y, lhZ + dz, col);
}
staticBuilder.add(lhX, 2, lhZ + 2, 0x4a2c14);
staticBuilder.add(lhX, 6, lhZ + 1, 0xffe27a);
for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++)
  staticBuilder.add(lhX + dx, 10, lhZ + dz, (dx === 0 && dz === 0) ? 0xffe27a : 0x3a3f4a);
staticBuilder.box(lhX - 1, 11, lhZ - 1, lhX + 1, 11, lhZ + 1, 0x374151);
staticBuilder.add(lhX, 12, lhZ, 0x374151);
staticBuilder.add(lhX, 13, lhZ, 0xf2c14e);

// Rocks + rowboat
rock(staticBuilder, -20, -18); rock(staticBuilder, -18, -19); rock(staticBuilder, 19, -18); rock(staticBuilder, -26, -18);
for (let x = -11; x <= -7; x++) {
  staticBuilder.add(x, 0, -6, 0x7a4a22);
  staticBuilder.add(x, 1, -6, (x === -11 || x === -7) ? 0x8b5a2e : 0xc9a06a);
}
[-10, -9, -8].forEach(x => { staticBuilder.add(x, 0, -7, 0x7a4a22); staticBuilder.add(x, 0, -5, 0x7a4a22); });

/* ---------- Sailing ship ---------- */
const shipBuilder = new VoxelBuilder();
const profile = [
  { x: -9, half: 3 }, { x: -8, half: 4 }, { x: -7, half: 4 }, { x: -6, half: 4 },
  { x: -5, half: 4 }, { x: -4, half: 4 }, { x: -3, half: 4 }, { x: -2, half: 4 },
  { x: -1, half: 4 }, { x: 0, half: 4 },  { x: 1, half: 4 },  { x: 2, half: 4 },
  { x: 3, half: 4 },  { x: 4, half: 4 },  { x: 5, half: 3 },  { x: 6, half: 3 },
  { x: 7, half: 2 },  { x: 8, half: 1 },  { x: 9, half: 0 }
];
profile.forEach(({ x, half }) => {
  for (let z = -half; z <= half; z++) {
    shipBuilder.add(x, 0, z, 0x4a2c14);
    shipBuilder.add(x, 1, z, Math.abs(z) === half ? 0xe8e3d8 : 0x7c4b26);
    shipBuilder.add(x, 2, z, (Math.abs(z) === half || x === -9)
      ? 0x8b5a2e : ((x + z) % 2 === 0 ? 0xc9a06a : 0xbb925a));
  }
});
for (let x = -8; x <= 8; x++) shipBuilder.add(x, -1, 0, 0x3a2410); // keel
for (let x = -7; x <= 7; x += 2) {
  const half = x <= 4 ? 4 : 3;
  shipBuilder.add(x, 3, half, 0x3d2812); shipBuilder.add(x, 3, -half, 0x3d2812);
}
shipBuilder.add(10, 2, 0, 0xf2c14e); // figurehead

// Stern castle
for (let x = -9; x <= -7; x++) for (let y = 3; y <= 4; y++) for (let z = -3; z <= 3; z++)
  if (Math.abs(z) === 3 || x === -9 || x === -7) shipBuilder.add(x, y, z, y === 3 ? 0x7a3a2a : 0x8a4a34);
[-2, 0, 2].forEach(z => shipBuilder.add(-9, 4, z, 0xffe27a));
shipBuilder.box(-9, 5, -3, -7, 5, 3, 0x3f4652);
shipBuilder.add(-8, 6, 0, 0xffe27a); shipBuilder.add(-8, 7, 0, 0x3a3f4a);

function mast(x, top) { for (let y = 3; y <= top; y++) shipBuilder.add(x, y, 0, 0x5d3f21); }
function yard(x, y, half) { for (let z = -half; z <= half; z++) shipBuilder.add(x, y, z, 0x6b4423); }
function sail(x, y0, y1, half0, half1) {
  for (let y = y0; y <= y1; y++) {
    const t = y1 === y0 ? 0 : (y - y0) / (y1 - y0);
    const half = Math.round(half0 + (half1 - half0) * t);
    for (let z = -half; z <= half; z++) {
      if (z === 0) continue;
      let c = (y % 2 === 0) ? 0xf8f5ec : 0xe9e4d6;
      if (y === y0) c = 0xb03a3a;
      if (Math.abs(z) === half) c = 0xd8d2c2;
      shipBuilder.add(x, y, z, c);
    }
  }
}
mast(0, 16); mast(6, 15); mast(-6, 12);
sail(0, 4, 11, 3, 5);  sail(0, 13, 15, 2, 3);
sail(6, 4, 10, 2, 4);  sail(6, 12, 14, 2, 3);
sail(-6, 4, 8, 2, 3);
yard(0, 12, 5); yard(0, 16, 3); yard(6, 11, 4); yard(6, 15, 3); yard(-6, 9, 3); yard(-6, 12, 2);

// Bowsprit + triangular sails
shipBuilder.add(10, 2, 0, 0x5d3f21); shipBuilder.add(11, 3, 0, 0x5d3f21);
shipBuilder.add(12, 4, 0, 0x5d3f21); shipBuilder.add(12, 5, 0, 0x5d3f21);
for (let y = 4; y <= 13; y++) { // jib
  const right = 6 + Math.round((14 - y) / 11 * 4);
  for (let x = 7; x <= right; x++) shipBuilder.add(x, y, 0, y % 2 ? 0xf8f5ec : 0xe9e4d6);
}
for (let y = 4; y <= 10; y++) { // spanker
  const left = Math.round(-9 + (y - 4) / 7 * 3);
  for (let x = left; x <= -7; x++) shipBuilder.add(x, y, 0, y % 2 ? 0xf8f5ec : 0xe9e4d6);
}

// Deck props
function shipBarrel(x, z) { shipBuilder.add(x, 3, z, 0x8a5a2b); shipBuilder.add(x, 4, z, 0x7a4d24); }
shipBarrel(-3, 2); shipBarrel(-3, -2); shipBarrel(3, 2); shipBarrel(4, -1);
shipBuilder.add(3, 3, -2, 0xb57f3e); shipBuilder.add(-5, 3, 2, 0xb57f3e); shipBuilder.add(-5, 4, 2, 0xb57f3e);
[-4, -2, 0, 2, 4].forEach(x => {
  shipBuilder.add(x, 3, 4, 0x2e2e33); shipBuilder.add(x, 3, 5, 0x1e1e22);
  shipBuilder.add(x, 3, -4, 0x2e2e33); shipBuilder.add(x, 3, -5, 0x1e1e22);
});
shipBuilder.add(2, 3, 0, 0x5d3f21); shipBuilder.add(2, 4, 0, 0xf2c14e);
for (let x = -3; x <= -1; x++) for (let y = 16; y <= 17; y++) shipBuilder.add(x, y, 0, 0xc0392b); // flag
for (let x = -12; x >= -16; x--) shipBuilder.add(x, 0, (x % 3 === 0 ? 1 : 0), 0xd9f2ff); // foam

const shipBuilt = shipBuilder.build();
const shipGroup = new THREE.Group();
shipGroup.add(shipBuilt.mesh);
shipGroup.position.set(0, 0.25, 5);
shipGroup.rotation.y = -0.4;
scene.add(shipGroup);

// Rigging
const rigPts = [];
function rig(x1, y1, z1, x2, y2, z2) { rigPts.push(x1, y1, z1, x2, y2, z2); }
rig(0, 16, 0, 12, 4, 0); rig(0, 16, 0, -9, 5, 0); rig(6, 15, 0, 12, 4, 0);
rig(6, 15, 0, -9, 5, 0); rig(6, 15, 0, 0, 3, 0); rig(-6, 12, 0, -9, 5, 0);
rig(-6, 12, 0, 0, 3, 0); rig(0, 16, 0, 6, 3, 0); rig(0, 12, 0, 0, 3, 4); rig(0, 12, 0, 0, 3, -4);
const rigGeom = new THREE.BufferGeometry();
rigGeom.setAttribute('position', new THREE.Float32BufferAttribute(rigPts, 3));
shipGroup.add(new THREE.LineSegments(rigGeom, new THREE.LineBasicMaterial({ color: 0x222222, transparent: true, opacity: 0.65 })));

const staticBuilt = staticBuilder.build();
scene.add(staticBuilt.mesh);
document.getElementById('voxelCount').textContent = (staticBuilt.count + shipBuilt.count).toLocaleString();

/* ---------- Animated extras ---------- */
const waves = [];
const waveGeo = new THREE.BoxGeometry(1, 0.35, 1);
const waveMat = new THREE.MeshLambertMaterial({ color: 0x9fd8ff });
for (let i = 0; i < 90; i++) {
  let x = -32 + Math.random() * 64, z = -18 + Math.random() * 41;
  if (z < -9 && x > -19 && x < 19) z += 12;
  const m = new THREE.Mesh(waveGeo, waveMat);
  m.position.set(x, -0.35, z); m.receiveShadow = true; scene.add(m);
  waves.push({ mesh: m, phase: Math.random() * Math.PI * 2 });
}

const buoys = [];
function makeBuoy(x, z, top) {
  const g = new THREE.Group();
  const bottom = new THREE.Mesh(new THREE.BoxGeometry(1, .5, 1), new THREE.MeshLambertMaterial({ color: 0xf2efe8 }));
  bottom.position.y = .2;
  const upper = new THREE.Mesh(new THREE.BoxGeometry(1, .5, 1), new THREE.MeshLambertMaterial({ color: top }));
  upper.position.y = .65;
  const tip = new THREE.Mesh(new THREE.BoxGeometry(.4, .4, .4), new THREE.MeshLambertMaterial({ color: top }));
  tip.position.y = 1.05;
  g.add(bottom, upper, tip); g.position.set(x, 0, z); g.traverse(o => { o.castShadow = true; });
  scene.add(g); buoys.push({ group: g, phase: Math.random() * Math.PI * 2 });
}
makeBuoy(-15, 10, 0xc33a3a); makeBuoy(15, 12, 0xc33a3a); makeBuoy(-5, 18, 0x2f6fb0); makeBuoy(21, 4, 0xc33a3a);

const clouds = [];
const cloudGeo = new THREE.BoxGeometry(1, 1, 1);
const cloudMat = new THREE.MeshLambertMaterial({ color: 0xffffff });
function makeCloud(x, y, z) {
  const g = new THREE.Group();
  [[0, 0, 0, 4, 1, 3], [-3, 0, 0, 3, 1, 2], [3, 0, 0, 3, 1, 2], [0, 1, 0, 3, 1, 2], [-1, 1, 0, 2, 1, 2]]
    .forEach(([px, py, pz, w, h, d]) => {
      const m = new THREE.Mesh(cloudGeo, cloudMat);
      m.position.set(px, py, pz); m.scale.set(w, h, d); g.add(m);
    });
  g.position.set(x, y, z); scene.add(g);
  clouds.push({ group: g, speed: .4 + Math.random() * .6 });
}
makeCloud(-25, 21, -15); makeCloud(-8, 23, 4); makeCloud(10, 20, -20); makeCloud(26, 22, 6); makeCloud(-32, 20, 12); makeCloud(2, 24, -8);

const gulls = [];
function makeGull() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(.9, .25, .3), new THREE.MeshLambertMaterial({ color: 0xffffff }));
  const wlGeo = new THREE.BoxGeometry(1.4, .12, .4); wlGeo.translate(-.7, 0, 0);
  const wrGeo = new THREE.BoxGeometry(1.4, .12, .4); wrGeo.translate(.7, 0, 0);
  const wingL = new THREE.Mesh(wlGeo, new THREE.MeshLambertMaterial({ color: 0xffffff }));
  const wingR = new THREE.Mesh(wrGeo, new THREE.MeshLambertMaterial({ color: 0xffffff }));
  g.add(body, wingL, wingR); scene.add(g);
  gulls.push({ group: g, wingL, wingR, radius: 8 + Math.random() * 7, height: 12 + Math.random() * 4, speed: .18 + Math.random() * .12, phase: Math.random() * Math.PI * 2, centerZ: Math.random() * 6 - 3 });
}
for (let i = 0; i < 5; i++) makeGull();

// Voxel sun
const sunGroup = new THREE.Group(); sunGroup.position.set(-33, 25, -32);
const sunCore = new THREE.Mesh(new THREE.BoxGeometry(3, 3, 3), new THREE.MeshBasicMaterial({ color: 0xffd94a }));
sunGroup.add(sunCore);
[[0, 2.6, 0, .6, 1.8, .6], [0, -2.6, 0, .6, 1.8, .6], [2.6, 0, 0, 1.8, .6, .6], [-2.6, 0, 0, 1.8, .6, .6]]
  .forEach(([x, y, z, w, h, d]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: 0xffd94a })); m.position.set(x, y, z); sunGroup.add(m); });
scene.add(sunGroup);

// Lighthouse beam
const beamGroup = new THREE.Group(); beamGroup.position.set(16, 10, -19);
const beam = new THREE.Mesh(
  new THREE.ConeGeometry(3, 13, 20, 1, true),
  new THREE.MeshBasicMaterial({ color: 0xffef9a, transparent: true, opacity: 0.13, side: THREE.DoubleSide, depthWrite: false })
);
beam.rotation.z = Math.PI / 2; beam.position.x = 6.5; beamGroup.add(beam); scene.add(beamGroup);

/* ---------- Camera flights & UI ---------- */
let flying = false;
const desiredPos = new THREE.Vector3(), desiredTarget = new THREE.Vector3();
const autoBtn = document.getElementById('autoBtn');
function updateAutoButton() {
  autoBtn.classList.toggle('active', controls.autoRotate);
  autoBtn.textContent = controls.autoRotate ? '⏸ Auto-Rotate' : '▶ Auto-Rotate';
}
function flyTo(pos, target) {
  desiredPos.set(...pos); desiredTarget.set(...target);
  flying = true; controls.autoRotate = false; updateAutoButton();
}
controls.addEventListener('start', () => { flying = false; if (controls.autoRotate) { controls.autoRotate = false; updateAutoButton(); } });
document.querySelectorAll('[data-view]').forEach(btn => btn.addEventListener('click', () => {
  document.querySelectorAll('[data-view]').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  const v = btn.dataset.view;
  if (v === 'overview') flyTo([26, 16, 32], [0, 4, -3]);
  if (v === 'ship') flyTo([13, 8, 18], [0, 6, 5]);
  if (v === 'harbor') flyTo([-2, 12, 16], [-2, 4, -18]);
  if (v === 'lighthouse') flyTo([27, 9, -7], [16, 7, -19]);
}));
autoBtn.addEventListener('click', () => { controls.autoRotate = !controls.autoRotate; updateAutoButton(); });
updateAutoButton();

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ---------- Animation ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), .05);
  const t = clock.elapsedTime;

  if (flying) {
    camera.position.lerp(desiredPos, .08);
    controls.target.lerp(desiredTarget, .1);
    if (camera.position.distanceTo(desiredPos) < .15) flying = false;
  }

  shipGroup.position.y = .25 + Math.sin(t * .9) * .18;
  shipGroup.rotation.y = -.4 + Math.sin(t * .3) * .02;
  shipGroup.rotation.z = Math.sin(t * .7) * .015;
  shipGroup.rotation.x = Math.cos(t * .8) * .012;

  waves.forEach(w => {
    w.mesh.position.y = -.35 + Math.sin(t * 1.6 + w.phase) * .16;
    w.mesh.rotation.z = Math.sin(t * 1.6 + w.phase) * .08;
  });
  buoys.forEach(b => {
    b.group.position.y = Math.sin(t * 1.4 + b.phase) * .18;
    b.group.rotation.z = Math.sin(t * 1.1 + b.phase) * .08;
  });
  clouds.forEach(c => { c.group.position.x += c.speed * dt; if (c.group.position.x > 48) c.group.position.x = -48; });
  gulls.forEach(g => {
    const a = t * g.speed + g.phase;
    g.group.position.set(Math.cos(a) * g.radius, g.height + Math.sin(t * 1.2 + g.phase) * .5, Math.sin(a) * g.radius + g.centerZ);
    g.group.rotation.y = -a;
    const flap = Math.sin(t * 9 + g.phase) * .55;
    g.wingL.rotation.z = flap; g.wingR.rotation.z = -flap;
  });
  beamGroup.rotation.y += dt * .7;

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```