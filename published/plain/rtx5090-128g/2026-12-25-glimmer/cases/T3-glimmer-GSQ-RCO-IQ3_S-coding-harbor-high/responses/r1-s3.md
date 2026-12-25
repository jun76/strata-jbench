```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Harbor Call — Voxel Sailing Ship</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #87c7e8; font-family: system-ui, -apple-system, Segoe UI, sans-serif; }
  canvas { display: block; }
  #panel {
    position: fixed; top: 18px; left: 18px; z-index: 10; color: #fff;
    background: rgba(10, 35, 55, .55); border: 1px solid rgba(255,255,255,.25);
    border-radius: 14px; padding: 14px 16px; backdrop-filter: blur(8px);
    pointer-events: none; max-width: 360px;
  }
  #panel h1 { margin: 0 0 4px; font-size: 22px; letter-spacing: .4px; }
  #panel p { margin: 0; font-size: 13px; opacity: .92; line-height: 1.45; }
  #controls { position: fixed; top: 18px; right: 18px; z-index: 11; display: flex; gap: 8px; }
  button {
    pointer-events: auto; cursor: pointer; border: 1px solid rgba(255,255,255,.35);
    background: rgba(10,35,55,.6); color: #fff; border-radius: 999px;
    padding: 9px 14px; font-size: 13px; backdrop-filter: blur(8px);
  }
  button:hover { background: rgba(20,70,110,.75); }
  #hint { position: fixed; left: 18px; bottom: 18px; z-index: 10; color: #fff;
    background: rgba(10,35,55,.5); padding: 9px 12px; border-radius: 999px;
    font-size: 13px; backdrop-filter: blur(8px); pointer-events: none; }
  #stats { position: fixed; right: 18px; bottom: 18px; z-index: 10; color: #fff;
    background: rgba(10,35,55,.5); padding: 9px 12px; border-radius: 999px;
    font-size: 13px; backdrop-filter: blur(8px); pointer-events: none; }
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
<div id="panel">
  <h1>⚓ Harbor Call</h1>
  <p>A voxel sailing ship coming alongside a wooden pier — lighthouse, warehouses, gulls, wakes and full rigging.</p>
</div>
<div id="controls">
  <button id="rotateBtn">⏸ Pause rotation</button>
  <button id="resetBtn">⟲ Reset view</button>
</div>
<div id="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>
<div id="stats">Building voxels…</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / Scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c7e8);
scene.fog = new THREE.Fog(0x87c7e8, 100, 230);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 500);
camera.position.set(55, 30, 50);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(2, 6, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 25;
controls.maxDistance = 150;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.update();

const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x6b4f2e, 0.95);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2cc, 2.2);
sun.position.set(50, 70, 30);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -85; sun.shadow.camera.right = 85;
sun.shadow.camera.top = 85; sun.shadow.camera.bottom = -85;
sun.shadow.camera.near = 10; sun.shadow.camera.far = 190;
sun.shadow.bias = -0.0005;
scene.add(sun);

const lighthouseLight = new THREE.PointLight(0xffd76a, 30, 34, 2);
lighthouseLight.position.set(-44, 15, -28);
scene.add(lighthouseLight);

const dockLight = new THREE.PointLight(0xffd76a, 12, 22, 2);
dockLight.position.set(36, 7, 0);
scene.add(dockLight);

// ---------- Voxel storage ----------
const voxels = new Map();       // static world
const shipVoxels = new Map();   // ship (animated separately)

function setV(x, y, z, c) { voxels.set(`${x},${y},${z}`, [x, y, z, c]); }
function sV(x, y, z, c) { shipVoxels.set(`${x},${y},${z}`, [x, y, z, c]); }

function box(x, y, z, sx, sy, sz, c) {
  for (let dx = 0; dx < sx; dx++) for (let dy = 0; dy < sy; dy++) for (let dz = 0; dz < sz; dz++)
    setV(x + dx, y + dy, z + dz, c);
}
function sBox(x, y, z, sx, sy, sz, c) {
  for (let dx = 0; dx < sx; dx++) for (let dy = 0; dy < sy; dy++) for (let dz = 0; dz < sz; dz++)
    sV(x + dx, y + dy, z + dz, c);
}
function hash2(x, z) { const n = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return n - Math.floor(n); }
function hash3(x, y, z) { const n = Math.sin(x * 91.7 + y * 57.3 + z * 311.7) * 43758.5453; return n - Math.floor(n); }

function lineV(x1, y1, z1, x2, y2, z2, c) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1)) * 2;
  for (let i = 0; i <= steps; i++) {
    const t = steps ? i / steps : 0;
    setV(Math.round(x1 + (x2 - x1) * t), Math.round(y1 + (y2 - y1) * t), Math.round(z1 + (z2 - z1) * t), c);
  }
}
function sLine(x1, y1, z1, x2, y2, z2, c) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1)) * 2;
  for (let i = 0; i <= steps; i++) {
    const t = steps ? i / steps : 0;
    sV(Math.round(x1 + (x2 - x1) * t), Math.round(y1 + (y2 - y1) * t), Math.round(z1 + (z2 - z1) * t), c);
  }
}
function inTri(px, py, ax, ay, bx, by, cx, cy) {
  const d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy);
  if (Math.abs(d) < 1e-6) return false;
  const a = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / d;
  const b = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / d;
  return a >= -0.001 && b >= -0.001 && (1 - a - b) >= -0.001;
}
function fillTri(x1, y1, x2, y2, x3, y3, c) {
  for (let x = Math.min(x1, x2, x3); x <= Math.max(x1, x2, x3); x++)
    for (let y = Math.min(y1, y2, y3); y <= Math.max(y1, y2, y3); y++)
      if (inTri(x, y, x1, y1, x2, y2, x3, y3))
        sV(x, y, 0, hash3(x, y, 0) > 0.88 ? '#efe0b8' : c);
}

// ---------- Building helpers ----------
function house(x, z, w, d, h, wall, roof) {
  box(x, 2, z, w, h, d, wall);
  box(x + w - 1, 2, z + Math.floor(d / 2) - 1, 1, 2, 2, '#5d3a1c');
  for (const wz of [z + 1, z + Math.floor(d / 2), z + d - 2])
    if (wz >= z && wz < z + d) setV(x + w - 1, 4, wz, '#ffd76a');
  for (const wx of [x + 1, x + Math.floor(w / 2), x + w - 2])
    setV(wx, 4, z + d - 1, '#ffd76a');
  for (let level = 0; level < 3; level++) {
    const rw = w - 2 * level, rd = d - 2 * level;
    if (rw <= 0 || rd <= 0) break;
    box(x + level, 2 + h + level, z + level, rw, 1, rd, roof);
  }
  box(x + 1, 2 + h + 2, z + 1, 1, 2, 1, '#8a5a3b');
}
function lighthouse(x, z) {
  box(x - 1, 2, z - 1, 5, 1, 5, '#8a8578');
  for (let i = 0; i < 11; i++) {
    const s = i < 7 ? 3 : 2, off = i < 7 ? -1 : 0;
    box(x + off, 3 + i, z + off, s, 1, s, Math.floor(i / 2) % 2 === 0 ? '#f2efe6' : '#c0392b');
  }
  box(x, 14, z, 2, 2, 2, '#ffdf6b');
  box(x - 1, 16, z - 1, 4, 1, 4, '#2f2a26');
  setV(x, 17, z, '#2f2a26');
}
function tree(x, z) {
  box(x, 2, z, 1, 3, 1, '#6b4426');
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) for (let dy = 5; dy <= 7; dy++) {
    if (dx * dx + dz * dz + (dy - 6) * (dy - 6) > 5) continue;
    if (hash3(x + dx, dy, z + dz) > 0.85) continue;
    setV(x + dx, dy, z + dz, hash3(x + dx, dy, z + dz) > 0.5 ? '#4e9a3f' : '#3f8a3a');
  }
}
function crate(x, y, z) { box(x, y, z, 2, 2, 2, '#a67c42'); box(x, y + 1, z, 2, 1, 2, '#8a5f33'); }
function barrel(x, y, z) { box(x, y, z, 2, 3, 2, '#8a5a2e'); box(x, y + 1, z, 2, 1, 2, '#5d3a1c'); box(x, y + 2, z, 2, 1, 2, '#6b4426'); }
function lantern(x, z) { box(x, 3, z, 1, 3, 1, '#3a2a1a'); setV(x, 6, z, '#ffd76a'); setV(x, 7, z, '#2f2a26'); }
function cloud(cx, cy, cz) {
  box(cx, cy, cz, 8, 1, 4, '#ffffff');
  box(cx + 1, cy + 1, cz + 1, 4, 1, 2, '#ffffff');
  box(cx + 2, cy - 1, cz + 1, 4, 1, 2, '#dfeef5');
  box(cx - 2, cy + 1, cz, 3, 1, 2, '#ffffff');
}
function gull(x, y, z) {
  setV(x, y, z, '#ffffff'); setV(x - 1, y, z, '#ffffff'); setV(x + 1, y, z, '#ffffff');
  setV(x, y + 1, z, '#ffd76a');
}

// ---------- Terrain & water ----------
function coastX(z) { return Math.round(-22 + 3 * Math.sin(z * 0.12) + 2 * Math.sin(z * 0.04 + 1.1)); }
const grass = ['#4e9a3f', '#55a844', '#3f8a3a', '#6ab04c'];
const blues = ['#2477b8', '#1d6fb8', '#2a8fd1', '#1e6aa6'];

for (let x = -55; x <= 55; x++) {
  for (let z = -45; z <= 45; z++) {
    const cx = coastX(z);
    const id = x - 36, iz = z + 30, d2 = id * id + iz * iz;
    const island = d2 <= 49;
    if (x < cx || island) {
      let h = 2;
      if ((x + 44) * (x + 44) + (z + 28) * (z + 28) < 25) h = 3;
      if (island) h = 3;
      if (hash2(x, z) > 0.92) h = 3;
      for (let y = 0; y < h; y++) {
        if (y < h - 1) { setV(x, y, z, '#7c5a35'); }
        else if (island) { setV(x, y, z, hash2(x, z) > 0.5 ? '#9a9384' : '#c9a86a'); }
        else if (x >= cx - 2) { setV(x, y, z, '#d9b877'); }
        else if (z >= -1 && z <= 1 && x < -8) { setV(x, y, z, '#b08a54'); }
        else { setV(x, y, z, grass[Math.floor(hash2(x, z) * grass.length)]); }
      }
    } else {
      setV(x, 0, z, blues[Math.floor(hash2(x, z) * blues.length)]);
      if (x === cx || x === cx + 1 || (d2 > 49 && d2 <= 64)) setV(x, 1, z, '#ffffff');
      else if (hash2(x, z) > 0.94) setV(x, 1, z, hash2(x, z * 1.7) > 0.5 ? '#8fe0ff' : '#ffffff');
    }
  }
}

// ---------- Pier ----------
for (let x = -26; x <= 38; x++)
  for (let z = -4; z <= 4; z++)
    setV(x, 2, z, (z === -4 || z === 4) ? '#6e4a28' : (x % 2 === 0 ? '#a67c42' : '#966f38'));
for (const px of [-24, -19, -14, -9, -4, 1, 6, 11, 16, 21, 26, 31, 36])
  for (const pz of [-4, 4]) { setV(px, 0, pz, '#5d3a1c'); setV(px, 1, pz, '#5d3a1c'); }

lantern(-20, -3); lantern(-20, 3); lantern(36, -3); lantern(36, 3);
crate(-8, 3, -2); crate(-8, 5, -2); barrel(-4, 3, 2);
crate(20, 3, -3); barrel(24, 3, -2); crate(28, 3, 1); barrel(33, 3, 2);
lineV(16, 6, 5, 18, 3, 4, '#222222'); lineV(10, 6, 5, 12, 3, 4, '#222222');

// ---------- Town ----------
house(-42, -14, 12, 9, 6, '#c9a06a', '#5a4632');   // warehouse
house(-36, 8, 8, 6, 5, '#f2efe6', '#c0392b');
house(-44, 18, 7, 6, 5, '#dfeef5', '#3b6ea5');
house(-32, 24, 7, 6, 4, '#f2efe6', '#4e9a3f');
house(-34, -26, 8, 6, 5, '#e8d9b0', '#8a5a3b');
lighthouse(-44, -28);
crate(-29, 2, -11); barrel(-28, 2, -8);
for (const [tx, tz] of [[-28,-18],[-30,6],[-38,2],[-30,18],[-42,12],[-36,26],[-28,-30],[-48,-10],[-46,28]]) tree(tx, tz);

// Small rowboat
box(8, 1, -12, 5, 1, 2, '#8a5a2e'); box(8, 2, -12, 5, 1, 2, '#c9a06a');
setV(10, 3, -11, '#2e6fb8'); setV(10, 4, -11, '#e8b98a');

// Clouds & gulls
cloud(-30, 34, -20); cloud(10, 36, -25); cloud(35, 33, 15);
cloud(-10, 35, 25); cloud(50, 34, -10); cloud(-45, 33, 10);
for (const [gx, gy, gz] of [[18,22,14],[24,24,18],[30,21,6],[12,26,20],[36,25,16]]) gull(gx, gy, gz);

// ---------- Ship ----------
const SHIP_X = 26, SHIP_Z = 9;
function halfWidth(dx) {
  if (dx <= -15) return 1; if (dx <= -13) return 2; if (dx <= -11) return 3;
  if (dx <= 10) return 4; if (dx <= 12) return 3; if (dx <= 14) return 2; return 1;
}
function squareSail(dx, topY, half, height) {
  const bottom = topY - height;
  for (let dz = -half; dz <= half; dz++) {
    const t = Math.abs(dz) / half;
    const rise = Math.round(2 * t * t);
    const sx = dx - Math.round(2.2 * (1 - t * t)); // billow forward
    for (let y = bottom + rise; y <= topY; y++) {
      let c = dz % 4 === 0 ? '#e6d3a6' : '#f6ecd3';
      if (hash3(sx, y, dz) > 0.88) c = '#efe0b8';
      sV(sx, y, dz, c);
    }
  }
}
function sCrate(dx, dz) { sBox(dx, 7, dz, 2, 2, 2, '#a67c42'); sBox(dx, 8, dz, 2, 1, 2, '#8a5f33'); }
function sBarrel(dx, dz) { sBox(dx, 7, dz, 2, 2, 2, '#8a5a2e'); sBox(dx, 8, dz, 2, 1, 2, '#5d3a1c'); }
function sailor(dx, dz, shirt) { sV(dx, 7, dz, '#3a2a1a'); sV(dx, 8, dz, shirt); sV(dx, 9, dz, '#e8b98a'); }

// Hull + deck
for (let dx = -16; dx <= 16; dx++) {
  const hw = halfWidth(dx);
  const cols = { 1: '#8c3b22', 2: '#3a2517', 3: '#5a3820', 4: '#e8e2d0', 5: '#4a2f1e' };
  for (let y = 1; y <= 5; y++) for (let dz = -hw; dz <= hw) sV(dx, y, dz, cols[y]);
  for (let dz = -hw; dz <= hw) sV(dx, 6, dz, (dx + dz) % 3 === 0 ? '#b9925e' : '#c9a06a');
}
// Stern & bow cabins
sBox(8, 7, -3, 8, 2, 7, '#e8e2d0'); sBox(8, 9, -3, 8, 1, 7, '#5a4632');
for (const dx of [9, 11, 13]) { setV(dx, 7, 3, '#ffd76a'); setV(dx, 7, -3, '#ffd76a'); }
sBox(-14, 7, -2, 4, 1, 5, '#c9a06a'); sBox(-14, 8, -2, 4, 1, 5, '#8a5a3b');

// Masts & yards
sBox(-11, 7, 0, 1, 14, 1, '#6b4426');   // fore
sBox(0, 7, 0, 1, 20, 1, '#6b4426');     // main
sBox(11, 7, 0, 1, 13, 1, '#6b4426');    // mizzen
sBox(-11, 19, -6, 1, 1, 13, '#4a2f1e'); sBox(0, 25, -8, 1, 1, 17, '#4a2f1e'); sBox(11, 18, -5, 1, 1, 11, '#4a2f1e');
sBox(-11, 10, -5, 1, 1, 11, '#4a2f1e'); sBox(0, 13, -6, 1, 1, 13, '#4a2f1e'); sBox(11, 9, -4, 1, 1, 9, '#4a2f1e');

// Sails
squareSail(-11, 18, 6, 8);
squareSail(0, 24, 8, 11);
squareSail(11, 17, 5, 8);
sLine(-16, 8, 0, -23, 11, 0, '#6b4426'); // bowsprit
fillTri(-23, 11, -11, 19, -11, 10, '#f6ecd3'); // jib
fillTri(-11, 18, 0, 15, 0, 9, '#efe0b8');      // staysail
fillTri(0, 23, 11, 18, 11, 9, '#f6ecd3');      // spanker

// Rigging
sLine(-11, 20, 0, -23, 11, 0, '#2b2b2b');
sLine(0, 26, 0, -11, 20, 0, '#2b2b2b');
sLine(0, 26, 0, 11, 19, 0, '#2b2b2b');
sLine(0, 26, 0, 16, 9, 0, '#2b2b2b');
sLine(0, 26, 0, -16, 9, 0, '#2b2b2b');
sLine(-11, 20, 0, -16, 9, 0, '#2b2b2b');
sLine(11, 19, 0, 16, 9, 0, '#2b2b2b');
sLine(0, 26, 0, 0, 8, -4, '#2b2b2b'); sLine(0, 26, 0, 0, 8, 4, '#2b2b2b');
sLine(-11, 20, 0, -11, 8, -3, '#2b2b2b'); sLine(-11, 20, 0, -11, 8, 3, '#2b2b2b');
sLine(11, 19, 0, 11, 8, -3, '#2b2b2b'); sLine(11, 19, 0, 11, 8, 3, '#2b2b2b');

// Flag, deck life, anchor
sBox(1, 26, 0, 3, 2, 1, '#d43d2e'); sV(0, 27, 0, '#2b2b2b');
sBarrel(-6, -2); sBarrel(5, 2); sCrate(-3, -3); sCrate(7, -2);
for (const dx of [-8, -4, 4, 8]) sBox(dx, 7, 3, 2, 1, 1, '#1f1f1f');
sBox(3, 7, 2, 4, 1, 2, '#f2efe6'); sBox(3, 8, 2, 4, 1, 2, '#a67c42');
sailor(-5, -1, '#2e6fb8'); sailor(6, -2, '#c0392b'); sailor(-2, 1, '#f2efe6');
sBox(-13, 3, 5, 1, 3, 1, '#1f1f1f'); sBox(-14, 4, 5, 3, 1, 1, '#1f1f1f');

// Foam around hull + wake (static, in world coords)
for (let dx = -16; dx <= 16; dx++) {
  const hw = halfWidth(dx), wx = SHIP_X + dx;
  for (const side of [-1, 1]) {
    const wz = SHIP_Z + side * (hw + 1);
    if (hash2(wx, wz) > 0.25) setV(wx, 1, wz, hash2(wx, wz * 2) > 0.5 ? '#ffffff' : '#bfeaff');
  }
}
for (let t = 1; t <= 14; t++) {
  const wx = SHIP_X + 16 + t;
  for (const side of [-1, 1]) {
    const wz = SHIP_Z + side * Math.round(t * 0.45);
    if (hash2(wx, wz) > 0.3) setV(wx, 1, wz, '#ffffff');
  }
}

// ---------- Build InstancedMeshes ----------
function makeVoxelMesh(map) {
  const entries = [...map.values()];
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(0.94, 0.94, 0.94),
    new THREE.MeshLambertMaterial(),
    entries.length
  );
  const dummy = new THREE.Object3D(), color = new THREE.Color();
  entries.forEach((e, i) => {
    dummy.position.set(e[0], e[1], e[2]); dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, color.set(e[3]));
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}

scene.add(makeVoxelMesh(voxels));
const shipGroup = new THREE.Group();
shipGroup.add(makeVoxelMesh(shipVoxels));
shipGroup.position.set(SHIP_X, 0, SHIP_Z);
scene.add(shipGroup);

document.getElementById('stats').textContent =
  `${(voxels.size + shipVoxels.size).toLocaleString()} voxels · one InstancedMesh each · Three.js`;

// ---------- UI ----------
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = controls.autoRotate ? '⏸ Pause rotation' : '▶ Auto-rotate';
});
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(55, 30, 50);
  controls.target.set(2, 6, 0);
  controls.update();
});

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

// ---------- Animate ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 0.9) * 0.18;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.012;
  shipGroup.rotation.x = Math.cos(t * 0.7) * 0.008;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```