Paste the following into a single HTML file and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Voxel Harbor — A Sailing Ship</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; overflow: hidden; background: #8fd0ee;
    font-family: system-ui, -apple-system, Segoe UI, Arial, sans-serif; }
  canvas { display: block; }
  .panel {
    position: fixed; top: 18px; left: 18px; z-index: 10;
    background: rgba(12, 32, 48, .72); color: #fff;
    backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,.18);
    border-radius: 16px; padding: 16px 18px; max-width: 340px;
    box-shadow: 0 12px 34px rgba(0,0,0,.28);
  }
  .panel h1 { margin: 0 0 4px; font-size: 24px; letter-spacing: .3px; }
  .panel p { margin: 0 0 12px; font-size: 14px; line-height: 1.45; color: #d9eef7; }
  .views { display: flex; flex-wrap: wrap; gap: 7px; margin-bottom: 10px; }
  button {
    appearance: none; border: 1px solid rgba(255,255,255,.25); background: rgba(255,255,255,.12);
    color: #fff; padding: 7px 11px; border-radius: 999px; cursor: pointer; font-size: 13px;
  }
  button:hover { background: rgba(255,255,255,.28); }
  button.active { background: #ffcf5e; color: #20303a; border-color: #ffcf5e; font-weight: 700; }
  #rotateBtn.active { background: #7dd5ff; color: #0c2436; border-color: #7dd5ff; }
  #count { margin-top: 10px; font-size: 12px; color: #aee0f5; }
  .hint {
    position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%); z-index: 10;
    background: rgba(12,32,48,.65); color: #eaf7ff; padding: 9px 14px; border-radius: 999px;
    font-size: 13px; backdrop-filter: blur(8px); white-space: nowrap;
  }
  @media (max-width: 640px) { .panel { max-width: calc(100vw - 36px); } .hint { font-size: 12px; } }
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
  <h1>⚓ Voxel Harbor</h1>
  <p>A sailing ship calling at the harbor — with a pier, town, lighthouse island, and foam around the hull.</p>
  <div class="views">
    <button data-view="overview" class="active">Overview</button>
    <button data-view="ship">Ship</button>
    <button data-view="town">Town</button>
    <button data-view="lighthouse">Lighthouse</button>
    <button data-view="top">Top</button>
  </div>
  <button id="rotateBtn">⟳ Auto-rotate</button>
  <div id="count"></div>
</div>
<div class="hint">Drag — orbit &nbsp;·&nbsp; Scroll — zoom &nbsp;·&nbsp; Right-drag — pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- renderer / scene ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fd0ee);
scene.fog = new THREE.Fog(0x8fd0ee, 85, 190);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 300);
camera.position.set(34, 24, 40);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 8;
controls.maxDistance = 95;
controls.maxPolarAngle = 1.48;
controls.autoRotateSpeed = 1.1;

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x5a7350, 1.0));
const sun = new THREE.DirectionalLight(0xfff1c8, 2.6);
sun.position.set(34, 48, 24);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -58; sun.shadow.camera.right = 58;
sun.shadow.camera.top = 58; sun.shadow.camera.bottom = -58;
sun.shadow.camera.near = 10; sun.shadow.camera.far = 140;
sun.shadow.bias = -0.0005;
scene.add(sun);

const beacon = new THREE.PointLight(0xffd86a, 18, 28, 1.8);
beacon.position.set(32, 13, -24);
scene.add(beacon);

/* ---------- voxel helpers ---------- */
function hash01(x, y, z) {
  let h = Math.imul(x + 1000, 374761393) ^ Math.imul(y + 1000, 668265263) ^ Math.imul(z + 1000, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
function pick(arr, x, y, z) { return arr[Math.floor(hash01(x, y, z) * arr.length)]; }

class Voxels {
  constructor() { this.map = new Map(); }
  set(x, y, z, c) { this.map.set(`${x},${y},${z}`, { x, y, z, color: c }); }
  box(x0, y0, z0, x1, y1, z1, c) {
    for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) for (let z = z0; z <= z1; z++) this.set(x, y, z, c);
  }
  line(x0, y0, z0, x1, y1, z1, c) {
    const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0), 1);
    for (let i = 0; i <= steps; i++) {
      this.set(Math.round(x0 + (x1 - x0) * i / steps),
               Math.round(y0 + (y1 - y0) * i / steps),
               Math.round(z0 + (z1 - z0) * i / steps), c);
    }
  }
  build() {
    const entries = [...this.map.values()];
    const mesh = new THREE.InstancedMesh(
      new THREE.BoxGeometry(0.96, 0.96, 0.96),
      new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0 }),
      entries.length
    );
    const dummy = new THREE.Object3D(), col = new THREE.Color();
    entries.forEach((e, i) => {
      dummy.position.set(e.x, e.y, e.z); dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      mesh.setColorAt(i, col.set(e.color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = true; mesh.receiveShadow = true;
    return mesh;
  }
}

const S = new Voxels();   // static world
const SH = new Voxels();  // ship (animated separately)

/* ---------- small builders ---------- */
function lamp(b, x, z) {
  b.set(x, 2, z, '#3a2a1a'); b.set(x, 3, z, '#3a2a1a');
  b.set(x, 4, z, '#ffdf6a'); b.set(x, 5, z, '#3a2a1a');
}
function house(b, x0, z0, w, d, h, wall, roof) {
  for (let y = 2; y <= 1 + h; y++) {
    for (let x = x0; x < x0 + w; x++) for (let z = z0; z < z0 + d; z++) {
      if (x === x0 || x === x0 + w - 1 || z === z0 || z === z0 + d - 1) b.set(x, y, z, wall);
    }
  }
  const dx = x0 + Math.floor(w / 2), zf = z0 + d - 1;
  b.set(dx, 2, zf, '#6b3f1e'); b.set(dx, 3, zf, '#6b3f1e');
  if (h >= 3) {
    b.set(x0 + 1, 3, zf, '#ffd76a'); b.set(x0 + w - 2, 3, zf, '#ffd76a');
    b.set(x0 + 1, 3, z0, '#ffd76a'); b.set(x0 + w - 2, 3, z0, '#ffd76a');
    b.set(x0, 3, z0 + 1, '#ffd76a'); b.set(x0 + w - 1, 3, z0 + 1, '#ffd76a');
  }
  for (let level = 0; ; level++) {
    if (w - 2 * level < 1 || d - 2 * level < 1) break;
    const y = 2 + h + level;
    for (let x = x0 + level; x < x0 + w - level; x++)
      for (let z = z0 + level; z < z0 + d - level; z++)
        b.set(x, y, z, level % 2 ? roof : pick([roof, '#000000'], x, y, z) === '#000000' ? roof : roof);
  }
  b.box(x0 + 1, 2 + h + 1, z0 + 1, x0 + 1, 2 + h + 3, z0 + 1, '#8d8378');
  b.set(x0 + 1, 2 + h + 4, z0 + 1, '#4a443e');
}
function tree(b, x, z, scale = 1) {
  const top = 4 + scale;
  for (let y = 2; y <= top; y++) b.set(x, y, z, pick(['#6b4523', '#5a3a1c'], x, y, z));
  const cy = top + 1, r = 2 + scale;
  for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) for (let dy = -1; dy <= 2; dy++) {
    if (dx * dx + dz * dz + (dy - 1) * (dy - 1) <= r * r + 1 && hash01(x + dx, cy + dy, z + dz) > 0.12)
      b.set(x + dx, cy + dy, z + dz, pick(['#4f9a44', '#5ea34c', '#68b457', '#3f8438'], x + dx, cy + dy, z + dz));
  }
}
function cloud(b, cx, cy, cz, rx, ry, rz) {
  for (let dx = -rx; dx <= rx; dx++) for (let dy = -ry; dy <= ry; dy++) for (let dz = -rz; dz <= rz; dz++) {
    if ((dx * dx) / (rx * rx) + (dy * dy) / (ry * ry) + (dz * dz) / (rz * rz) <= 1 && hash01(cx + dx, cy + dy, cz + dz) > 0.18)
      b.set(cx + dx, cy + dy, cz + dz, hash01(cx + dx, cy + dy, cz + dz) > 0.8 ? '#dbe6ee' : '#f5f8fa');
  }
}

/* ---------- sea & land ---------- */
for (let x = -45; x <= 45; x++) for (let z = -32; z <= 38; z++) {
  let c = pick(['#1d7ac2', '#2089d4', '#2b9edf', '#1770ad'], x, 0, z);
  if (hash01(x, 7, z) > 0.92) c = '#8fd8f2';
  S.set(x, 0, z, c);
}
for (let x = -45; x <= -12; x++) for (let z = -32; z <= 38; z++) {
  const beach = x > -16;
  const ground = beach ? pick(['#e3c17d', '#d3ac68'], x, 1, z)
                       : pick(['#5ea34c', '#68b457', '#4f8f42', '#7abf62'], x, 1, z);
  S.set(x, 0, z, ground); S.set(x, 1, z, ground);
  if (x < -16 && hash01(x, 99, z) > 0.985) S.set(x, 2, z, pick(['#ff7ba9', '#ffffff', '#ffd86a'], x, 2, z));
}
// lighthouse island
for (let dx = -8; dx <= 8; dx++) for (let dz = -6; dz <= 6; dz++) {
  if ((dx * dx) / 64 + (dz * dz) / 36 < 1) {
    const x = 32 + dx, z = -24 + dz;
    const edge = (dx * dx) / 64 + (dz * dz) / 36 > 0.78;
    const g = edge ? pick(['#e3c17d', '#d3ac68'], x, 1, z) : pick(['#5ea34c', '#68b457', '#4f8f42'], x, 1, z);
    S.set(x, 0, z, g); S.set(x, 1, z, g);
  }
}
// shore rocks (gap for the pier)
for (let z = -32; z <= 38; z++) {
  if (z < 6 || z > 9) {
    S.set(-12, 1, z, pick(['#7d8287', '#8d8d8d', '#6e6e6e'], -12, 1, z));
    if (hash01(-11, 1, z) > 0.45) S.set(-11, 1, z, '#7d8287');
    if (hash01(-11, 2, z) > 0.82) S.set(-11, 2, z, '#8d8d8d');
  }
}

/* ---------- pier ---------- */
for (let x = -12; x <= 14; x++) for (let z = 6; z <= 9; z++)
  S.set(x, 1, z, (z === 6 || z === 9) ? '#7a4a26' : ((x + z) % 2 ? '#9a6530' : '#8a5a2e'));
for (let x = -12; x <= 14; x += 4) for (const z of [6, 9]) S.set(x, 0, z, '#4a2d17');
for (let x = 12; x <= 16; x++) for (let z = 4; z <= 11; z++)
  S.set(x, 1, z, (x === 12 || x === 16 || z === 4 || z === 11) ? '#7a4a26' : '#9a6530');
lamp(S, 14, 4); lamp(S, 14, 11); lamp(S, -11, 6); lamp(S, -11, 9);
S.set(13, 2, 5, '#b07e42'); S.set(13, 3, 5, '#a06a36'); S.set(14, 2, 6, '#b07e42');
S.set(15, 2, 10, '#b07e42'); S.set(16, 2, 5, '#8a5a2a'); S.set(12, 2, 10, '#8a5a2a'); S.set(15, 2, 4, '#8a5a2a');
S.line(14, 2, 7, 9, 4, 1, '#332416'); // mooring rope to the ship

/* ---------- town ---------- */
house(S, -38, -22, 7, 6, 4, '#f2ead8', '#b84a32');
house(S, -36, -8, 6, 5, 3, '#e8d5a8', '#8a5028');
house(S, -29, 12, 7, 6, 4, '#f2ead8', '#3a8a8a');
house(S, -38, 14, 8, 7, 5, '#e0c490', '#8a3a2e');
house(S, -24, -12, 6, 5, 3, '#f2d27a', '#c97a32');
house(S, -20, 5, 6, 6, 4, '#9a8a78', '#5a4a3a'); // warehouse
S.set(-15, 2, 8, '#4a2d17'); S.set(-15, 3, 8, '#4a2d17'); // warehouse doors

// market stall
for (const [x, z] of [[-14, 5], [-14, 9], [-11, 5], [-11, 9]]) { S.set(x, 2, z, '#3a2a1a'); S.set(x, 3, z, '#3a2a1a'); }
for (let x = -14; x <= -11; x++) for (let z = 5; z <= 9; z++)
  S.set(x, 4, z, (x + z) % 2 ? '#c84a32' : '#f2ead8');
S.set(-13, 2, 6, '#b07e42'); S.set(-13, 2, 8, '#b07e42'); S.set(-12, 2, 7, '#8a5a2a');

// cobble path + trees + extras
for (let x = -20; x <= -12; x++) for (const z of [7, 8]) S.set(x, 2, z, '#b8a684');
tree(S, -36, -14); tree(S, -32, 6); tree(S, -20, 16, 2); tree(S, -16, -20);
tree(S, -28, 27); tree(S, -38, 26); tree(S, -14, 24); tree(S, -22, -26);
S.set(-30, 2, -4, '#8a5a2a'); S.set(-18, 2, 19, '#b07e42');

// rowboat
for (let x = 3; x <= 5; x++) for (let z = 11; z <= 13; z++) S.set(x, 1, z, '#8a5028');
S.set(2, 1, 12, '#6b3a1e'); S.set(6, 1, 12, '#6b3a1e'); S.set(4, 2, 12, '#c99a5b');

// buoys
for (const [x, z] of [[26, 12], [-4, 20], [20, -14]]) { S.set(x, 1, z, '#c83a32'); S.set(x, 2, z, '#f2ead8'); }

/* ---------- lighthouse ---------- */
house(S, 28, -27, 4, 3, 2, '#f2ead8', '#b84a32');
tree(S, 36, -22); tree(S, 28, -20);
for (let y = 2; y <= 10; y++) {
  const band = Math.floor((y - 2) / 2) % 2 === 0 ? '#f2ead8' : '#c83a32';
  S.box(31, y, -25, 33, y, -23, band);
}
S.set(32, 2, -23, '#6b3f1e'); S.set(32, 7, -23, '#ffd76a');
S.box(31, 11, -25, 33, 11, -23, '#2b2b2b');
S.box(31, 12, -25, 33, 12, -23, '#2b2b2b');
S.set(32, 12, -24, '#ffdf6a');
S.box(31, 13, -25, 33, 13, -23, '#c83a32');
S.set(32, 14, -24, '#c83a32');

/* ---------- clouds & birds ---------- */
cloud(S, -22, 26, -12, 4, 1, 2); cloud(S, 8, 28, 18, 5, 1, 3);
cloud(S, 28, 26, -6, 4, 1, 2); cloud(S, -8, 27, 28, 3, 1, 2); cloud(S, 18, 25, 28, 4, 1, 2);
for (const [x, y, z] of [[4, 18, 10], [8, 19, 12]]) {
  S.set(x, y, z, '#222'); S.set(x + 1, y + 1, z, '#222'); S.set(x + 2, y, z, '#222');
  S.set(x, y, z + 1, '#222'); S.set(x + 2, y, z + 1, '#222');
}

// foam around the ship (global x 1..25, z -6..2)
for (let x = 1; x <= 25; x++) for (let z = -6; z <= 2; z++) {
  if ((x === 1 || x === 25 || z === -6 || z === 2) && hash01(x, 1, z) > 0.32) S.set(x, 1, z, '#eaf7ff');
}

/* ---------- ship (local coords, group at 13,0,-2) ---------- */
const widths = { '-11': 1, '-10': 2, '-9': 2, '-8': 3, '-7': 3, '-6': 3, '-5': 3, '-4': 3, '-3': 3, '-2': 3,
  '-1': 3, '0': 3, '1': 3, '2': 3, '3': 3, '4': 3, '5': 3, '6': 3, '7': 3, '8': 3, '9': 2, '10': 2, '11': 1, '12': 1 };
for (let x = -11; x <= 12; x++) {
  const w = widths[x];
  for (let z = -w; z <= w; z++) {
    SH.set(x, 1, z, pick(['#4a2a15', '#5d3318'], x, 1, z));
    SH.set(x, 3, z, pick(['#c99a5b', '#d9ad68'], x, 3, z));
    if (z === -w || z === w) {
      SH.set(x, 2, z, x % 2 ? '#8a5028' : '#7a4522');
      SH.set(x, 4, z, '#efe6d0'); // rail
    }
  }
}
SH.set(12, 4, 0, '#d9a832'); SH.set(12, 5, 0, '#d9a832'); SH.set(12, 6, 0, '#d9a832'); // prow

function sailRect(x, y0, y1, half0, half1) {
  for (let y = y0; y <= y1; y++) {
    const half = Math.round(half0 + (half1 - half0) * (y - y0) / Math.max(y1 - y0, 1));
    for (let z = -half; z <= half; z++) {
      let c = y % 3 === 0 ? '#d8c6a0' : '#f2ead8';
      if (z === -half || z === half) c = '#c8b98e';
      SH.set(x, y, z, c);
    }
  }
}
sailRect(2, 13, 17, 4, 6); sailRect(2, 9, 12, 3, 4); sailRect(2, 5, 8, 2, 3);      // main
sailRect(8, 11, 14, 4, 5); sailRect(8, 7, 10, 3, 4);                            // fore
sailRect(-8, 9, 11, 2, 3); sailRect(-8, 6, 8, 1, 2);                            // mizzen
// triangular jib & spanker
for (let y = 6; y <= 15; y++) for (let x = 8; x <= Math.round(8 + (15 - y) / 9 * 3); x++) SH.set(x, y, 0, '#f2ead8');
for (let y = 6; y <= 11; y++) for (let x = Math.round(-8 - (11 - y) / 5 * 3); x <= -8; x++) SH.set(x, y, 0, '#f2ead8');

function mast(x, top) { for (let y = 4; y <= top; y++) SH.set(x, y, 0, '#6d4322'); SH.set(x, top + 1, 0, '#d9a832'); }
function yard(x, y, half) { for (let z = -half; z <= half; z++) SH.set(x, y, z, '#4d2f16'); }
mast(2, 18); mast(8, 15); mast(-8, 12);
yard(2, 17, 6); yard(2, 12, 5); yard(2, 8, 4);
yard(8, 14, 5); yard(8, 10, 4); yard(8, 7, 3);
yard(-8, 11, 3); yard(-8, 8, 2);

// rigging
SH.line(2, 18, 0, 8, 15, 0, '#2a1c10'); SH.line(2, 18, 0, -8, 12, 0, '#2a1c10');
SH.line(8, 15, 0, 11, 6, 0, '#2a1c10'); SH.line(2, 17, 0, 2, 4, -3, '#2a1c10');
SH.line(2, 17, 0, 2, 4, 3, '#2a1c10'); SH.line(8, 14, 0, 8, 4, -3, '#2a1c10');
SH.line(8, 14, 0, 8, 4, 3, '#2a1c10'); SH.line(-8, 11, 0, -8, 4, -2, '#2a1c10');
SH.line(-8, 11, 0, -8, 4, 2, '#2a1c10');

// deck details
for (const x of [-6, -3, 0, 3, 6]) for (const z of [-2, 2]) SH.set(x, 4, z, '#1e1e1e'); // cannons
SH.set(-5, 4, -1, '#8a5a2a'); SH.set(5, 4, 1, '#8a5a2a');
SH.set(-3, 4, -2, '#b07e42'); SH.set(3, 4, -1, '#b07e42');
// raised stern cabin
for (let x = -11; x <= -7; x++) for (let z = -widths[x]; z <= widths[x]; z++) SH.set(x, 4, z, '#c99a5b');
SH.box(-10, 5, -1, -8, 5, 1, '#f2ead8');
SH.box(-10, 6, -1, -8, 6, 1, '#3f3a35');
SH.set(-9, 5, -1, '#ffd76a'); SH.set(-9, 5, 1, '#ffd76a'); SH.set(-11, 5, 0, '#ffdf6a');
// flags
SH.set(3, 18, 0, '#c83a32'); SH.set(4, 18, 0, '#c83a32'); SH.set(5, 18, 0, '#f2ead8');
SH.set(9, 15, 0, '#c83a32'); SH.set(10, 15, 0, '#f2ead8');

/* ---------- build meshes ---------- */
const worldMesh = S.build();
scene.add(worldMesh);

const shipGroup = new THREE.Group();
shipGroup.position.set(13, 0, -2);
const shipMesh = SH.build();
shipGroup.add(shipMesh);
scene.add(shipGroup);

document.getElementById('count').textContent =
  `${worldMesh.count + shipMesh.count.toLocaleString()} voxels · drag to look around`;

/* ---------- camera fly-to ---------- */
const views = {
  overview:   { pos: [34, 24, 40],  tgt: [0, 3, -2] },
  ship:       { pos: [32, 11, 18],  tgt: [13, 6, -2] },
  town:       { pos: [-4, 16, 32],  tgt: [-28, 4, 0] },
  lighthouse: { pos: [20, 12, 6],   tgt: [32, 8, -24] },
  top:        { pos: [0.5, 55, 3],  tgt: [0, 0, -2] }
};
let fly = null;
function flyTo(name) {
  const v = views[name]; if (!v) return;
  fly = { t: 0, dur: 1.15,
    startPos: camera.position.clone(), startTgt: controls.target.clone(),
    endPos: new THREE.Vector3(...v.pos), endTgt: new THREE.Vector3(...v.tgt) };
  document.querySelectorAll('[data-view]').forEach(b => b.classList.toggle('active', b.dataset.view === name));
}
document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => flyTo(b.dataset.view)));
addEventListener('keydown', e => {
  const names = Object.keys(views);
  if (e.key >= '1' && e.key <= '5') flyTo(names[+e.key - 1]);
});
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.classList.toggle('active', controls.autoRotate);
});

/* ---------- animate ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;

  if (fly) {
    fly.t += dt / fly.dur;
    const k = Math.min(fly.t, 1), e = k * k * (3 - 2 * k);
    camera.position.lerpVectors(fly.startPos, fly.endPos, e);
    controls.target.lerpVectors(fly.startTgt, fly.endTgt, e);
    if (k >= 1) fly = null;
  }

  shipGroup.position.y = Math.sin(t * 1.15) * 0.18;
  shipGroup.rotation.z = Math.sin(t * 1.15) * 0.012;
  shipGroup.rotation.x = Math.cos(t * 0.9) * 0.008;
  beacon.intensity = 12 + Math.sin(t * 2.2) * 9;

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