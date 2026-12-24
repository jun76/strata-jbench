```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  body { margin:0; overflow:hidden; font-family: system-ui, sans-serif; background:#9fd3ee; }
  canvas { display:block; }
  .panel {
    position:absolute; top:16px; left:16px; z-index:10;
    background:rgba(255,255,255,.85); border-radius:12px; padding:14px 16px;
    backdrop-filter: blur(6px); box-shadow:0 6px 20px rgba(0,0,0,.18); max-width:360px;
  }
  .panel h1 { margin:0 0 4px; font-size:22px; }
  .panel p { margin:0; color:#334455; font-size:14px; line-height:1.45; }
  .panel button {
    margin:10px 6px 0 0; padding:8px 12px; border:0; border-radius:8px;
    background:#146a9e; color:#fff; cursor:pointer; font-size:14px;
  }
  .panel button:hover { background:#0f5580; }
  .hint { position:absolute; bottom:14px; left:16px; z-index:10; color:#fff;
          text-shadow:0 1px 4px rgba(0,0,0,.6); font-size:14px; }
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
  <h1>⚓ A Sailing Ship at the Harbor</h1>
  <p>Voxel art rendered live in Three.js. The ship is moored beside the pier, with a lighthouse, quay, houses and cranes on the shore.</p>
  <button id="resetBtn">Reset View</button>
  <button id="rotateBtn">Pause Rotation</button>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / scene / camera ----------
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd3ee);
scene.fog = new THREE.Fog(0x9fd3ee, 70, 140);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth/window.innerHeight, 0.1, 200);
camera.position.set(28, 20, 28);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 12;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;

// ---------- Lights ----------
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x4a7a3f, 0.9));
const sun = new THREE.DirectionalLight(0xfff2d0, 1.35);
sun.position.set(25, 35, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
sun.shadow.camera.near = 5; sun.shadow.camera.far = 100;
sun.shadow.bias = -0.0005;
scene.add(sun);

const lighthouseLight = new THREE.PointLight(0xffd95a, 18, 14);
lighthouseLight.position.set(-20, 11, 12);
scene.add(lighthouseLight);

// ---------- Voxel helpers ----------
const geo = new THREE.BoxGeometry(1, 1, 1);
const matCache = new Map();
function mat(color) {
  if (!matCache.has(color)) matCache.set(color, new THREE.MeshLambertMaterial({ color }));
  return matCache.get(color);
}
function vox(parent, x, y, z, color, shadow = true) {
  const m = new THREE.Mesh(geo, mat(color));
  m.position.set(x, y, z);
  m.castShadow = shadow;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}
function fill(parent, x1, y1, z1, x2, y2, z2, color) {
  for (let y = y1; y <= y2; y++)
    for (let x = x1; x <= x2; x++)
      for (let z = z1; z <= z2; z++)
        vox(parent, x, y, z, color);
}

// ---------- Water, quay, land, pier ----------
const SX = 14, SZ = -4; // ship centre

for (let x = -32; x <= 32; x++) {
  for (let z = -20; z <= 8; z++) {
    vox(scene, x, 0, z, ((x + z) % 2 === 0) ? '#2f8fc0' : '#2a7ab3', false);
  }
}
// foam / wave crests
for (let x = -32; x <= 32; x++) {
  for (let z = -20; z <= 8; z++) {
    if ((x * 13 + z * 7) % 11 === 0 &&
        !(-2 <= x && x <= 2 && -12 <= z && z <= 6) &&
        !(SX - 9 <= x && x <= SX + 9 && SZ - 3 <= z && z <= SZ + 3)) {
      vox(scene, x, 1, z, '#8fd3ec', false);
    }
  }
}

// land (grass / sand)
for (let x = -30; x <= 30; x++) {
  for (let z = 10; z <= 22; z++) {
    const c = z === 10 ? '#d9c19a'
      : ((x + z) % 2 === 0 ? '#5da04a' : '#6aa84e');
    vox(scene, x, 1, z, c, false);
  }
}
// quay stone
for (let x = -30; x <= 30; x++) {
  for (let z = 7; z <= 9; z++) {
    vox(scene, x, 1, z, ((x + z) % 2 === 0) ? '#8c8c95' : '#7a7a84', false);
  }
}
// pier into the water
for (let x = -2; x <= 2; x++) {
  for (let z = -12; z <= 6; z++) {
    vox(scene, x, 1, z, ((x + z) % 2 === 0) ? '#8c8c95' : '#7a7a84');
    if ((x === -2 || x === 2) && z % 4 === 0) vox(scene, x, 0, z, '#5a5a64');
  }
}
// path along the shore
for (let x = -28; x <= 28; x++) vox(scene, x, 2, 11, '#c2b39a', false);
// bollards
for (let x = -24; x <= 24; x += 8) vox(scene, x, 2, 8, '#3c3c3c');

// ---------- Houses ----------
function house(x, z, w, d, h, wall, roofCol) {
  fill(scene, x, 2, z, x + w - 1, 2 + h - 1, z + d - 1, wall);
  const cx = x + Math.floor(w / 2);
  vox(scene, cx, 2, z - 1, '#7a4a20');
  vox(scene, cx, 3, z - 1, '#7a4a20');
  vox(scene, x + 1, 2 + h - 1, z - 1, '#ffd95a');
  if (w >= 5) vox(scene, x + w - 2, 2 + h - 1, z - 1, '#ffd95a');
  let level = 0;
  while (w - 2 * level >= 1 && d - 2 * level >= 1) {
    fill(scene, x + level, 2 + h + level, z + level,
         x + w - 1 - level, 2 + h + level, z + d - 1 - level, roofCol);
    if (w - 2 * level <= 2 || d - 2 * level <= 2) break;
    level++;
  }
  vox(scene, x + 2, 2 + h + 2, z + 1, '#777777');
  vox(scene, x + 2, 2 + h + 3, z + 1, '#777777');
}
house(-26, 17, 6, 5, 4, '#f2ead9', '#b33a2e');
house(-16, 18, 5, 4, 3, '#cfa17a', '#3a5a8a');
house(-6, 17, 6, 5, 4, '#e8dcc8', '#6b3f1e');
house(3, 18, 5, 4, 3, '#f2ead9', '#b33a2e');
house(13, 17, 6, 5, 4, '#d9c1a0', '#4a6a35');
house(23, 18, 5, 4, 3, '#f2ead9', '#8a4f25');

// ---------- Lighthouse ----------
function lighthouse(x, z) {
  fill(scene, x - 2, 2, z - 2, x + 2, 2, z + 2, '#8a8a92');
  for (let y = 2; y <= 9; y++) {
    fill(scene, x - 1, y, z - 1, x + 1, y, z + 1, y % 2 === 0 ? '#f2f2f2' : '#c0392b');
  }
  fill(scene, x - 1, 10, z - 1, x + 1, 10, z + 1, '#ffd95a');
  fill(scene, x - 1, 11, z - 1, x + 1, 11, z + 1, '#ffe9a0');
  fill(scene, x - 1, 12, z - 1, x + 1, 12, z + 1, '#2c2c2c');
  vox(scene, x, 13, z, '#2c2c2c');
}
lighthouse(-20, 12);

// ---------- Trees, lamps, crane, cargo ----------
function tree(x, z) {
  vox(scene, x, 2, z, '#6b4520'); vox(scene, x, 3, z, '#6b4520');
  for (let dy = 4; dy <= 6; dy++) {
    const r = dy === 6 ? 1 : 2;
    for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) {
      if (dx * dx + dz * dz <= r * r + 1)
        vox(scene, x + dx, dy, z + dz, ((dx + dz) % 2 === 0) ? '#3e8e3a' : '#55a84a');
    }
  }
}
tree(-27, 20); tree(-12, 21); tree(8, 21); tree(20, 21); tree(28, 20);

function lampPost(x, z) {
  fill(scene, x, 2, z, x, 4, z, '#3a3a3a');
  vox(scene, x, 5, z, '#ffd95a');
}
lampPost(-18, 9); lampPost(-6, 9); lampPost(6, 9); lampPost(18, 9); lampPost(0, -12);

function stackCrate(x, z, levels) {
  for (let i = 0; i < levels; i++) vox(scene, x, 2 + i, z, i % 2 ? '#c9a06a' : '#a67c3a');
}
stackCrate(-14, 9, 2); stackCrate(10, 9, 2); stackCrate(20, 9, 1);
stackCrate(-1, -10, 2); stackCrate(1, -10, 1);
vox(scene, -2, 2, -6, '#8b5a2b'); vox(scene, -2, 2, -5, '#8b5a2b');
vox(scene, 2, 2, -8, '#8b5a2b'); vox(scene, -14, 2, 9, '#8b5a2b');

// wooden crane
fill(scene, -12, 2, 8, -12, 7, 8, '#5a3a1e');
fill(scene, -8, 2, 8, -8, 7, 8, '#5a3a1e');
fill(scene, -12, 8, 8, -8, 8, 8, '#5a3a1e');
vox(scene, -8, 7, 6, '#5a3a1e'); vox(scene, -8, 6, 4, '#5a3a1e');
vox(scene, -8, 5, 2, '#5a3a1e'); vox(scene, -8, 4, 1, '#3a3a3a');
vox(scene, -8, 3, 1, '#3a3a3a'); vox(scene, -8, 2, 1, '#c9a06a');
vox(scene, -8, 1, 1, '#a67c3a');

// small dinghy
fill(scene, -14, 1, -9, -10, 1, -8, '#6b3f1e');
fill(scene, -12, 2, -9, -12, 4, -9, '#5a3a1e');
fill(scene, -13, 3, -9, -12, 3, -9, '#f5eeda');

// seagulls
function seagull(x, y, z) {
  vox(scene, x - 1, y, z, '#ffffff', false);
  vox(scene, x, y, z, '#ffffff', false);
  vox(scene, x + 1, y, z, '#ffffff', false);
  vox(scene, x, y + 1, z, '#ffffff', false);
}
seagull(-10, 13, -6); seagull(5, 14, -10); seagull(18, 12, -8); seagull(-18, 15, -12);

// ---------- The sailing ship ----------
const ship = new THREE.Group();
ship.position.set(SX, 0, SZ);
scene.add(ship);
function sv(lx, y, lz, color) { return vox(ship, lx, y, lz, color); }
function sfill(lx1, y1, lz1, lx2, y2, lz2, color) { fill(ship, lx1, y1, lz1, lx2, y2, lz2, color); }

function hullW(i) {
  if (i <= -8) return 1;
  if (i === -7) return 2;
  if (i <= 6) return 3;
  if (i === 7) return 2;
  return 1;
}
for (let i = -9; i <= 9; i++) {
  const w = hullW(i);
  for (let d = -w; d <= w; d++) {
    sv(i, 1, d, '#5a3520');
    sv(i, 2, d, '#8a4f25');
  }
}
for (let i = -9; i <= 9; i++) {
  const w = hullW(i);
  for (let d = -w; d <= w; d++) {
    sv(i, 3, d, ((i + d) % 2 === 0) ? '#d1a86c' : '#c19a60');
    if (d === -w || d === w) sv(i, 4, d, '#6b3f1e'); // bulwark
  }
}
// masts & spars
fill(ship, -4, 4, 0, -4, 14, 0, '#5a3a1e');
fill(ship, 3, 4, 0, 3, 14, 0, '#5a3a1e');
sfill(-8, 6, 0, -4, 6, 0, '#5a3a1e');
sfill(-4, 12, 0, 3, 12, 0, '#5a3a1e');

function sailRect(lx1, y1, lx2, y2) {
  for (let x = lx1; x <= lx2; x++) for (let y = y1; y <= y2; y++) {
    const edge = x === lx1 || x === lx2 || y === y1 || y === y2;
    sv(x, y, 0, edge ? '#c98a3a' : ((x + y) % 2 === 0 ? '#f5eeda' : '#e8d5b3'));
  }
}
sailRect(-8, 6, -4, 11);   // fore sail
sailRect(-4, 7, 3, 12);    // main sail
sfill(-5, 13, 0, -3, 13, 0, '#f5eeda');
sfill(2, 13, 0, 4, 13, 0, '#f5eeda');
// flag
sv(-3, 14, 0, '#c0392b'); sv(-2, 14, 0, '#c0392b');
// rigging (offset to z = 1 so it sits beside the sails)
function rig(lx1, y1, lx2, y2) {
  for (let s = 0; s <= 6; s++) {
    sv(Math.round(lx1 + (lx2 - lx1) * s / 6), Math.round(y1 + (y2 - y1) * s / 6), 1, '#2c2c2c');
  }
}
rig(-4, 14, -9, 4); rig(3, 14, 9, 4); rig(-4, 14, 3, 14);

// cabin, wheel, cargo, anchor
sfill(5, 4, -2, 8, 5, 2, '#e8dcc8');
sfill(5, 6, -2, 8, 6, 2, '#6b3f1e');
sv(4, 4, -1, '#ffd95a'); sv(4, 4, 1, '#ffd95a'); sv(4, 5, 0, '#ffd95a');
sv(8, 7, 2, '#ffd95a');
sv(4, 4, 0, '#2c2c2c'); sv(4, 5, 0, '#2c2c2c');
sv(4, 4, -1, '#2c2c2c'); sv(4, 4, 1, '#2c2c2c');
sv(-2, 4, -2, '#8b5a2b'); sv(-2, 5, -2, '#8b5a2b');
sv(-2, 4, 2, '#8b5a2b'); sv(0, 4, -2, '#8b5a2b');
sv(0, 4, 1, '#c9a06a'); sv(0, 5, 1, '#c9a06a'); sv(1, 4, -1, '#a67c3a');
sv(-10, 2, 0, '#2c2c2c'); sv(-10, 3, 0, '#2c2c2c');
sv(-10, 3, -1, '#2c2c2c'); sv(-10, 3, 1, '#2c2c2c');
sv(-9, 5, 0, '#c0392b'); sv(-8, 5, 0, '#c0392b');
// rope from ship to pier
fill(scene, 3, 2, SZ, 5, 2, SZ, '#3a3a3a');

// ---------- Sky: sun & clouds ----------
fill(scene, -28, 22, -18, -26, 22, -16, '#ffd23e');
fill(scene, -27, 23, -17, -27, 23, -17, '#ffe9a0');

const clouds = new THREE.Group();
scene.add(clouds);
function cloud(x, y, z, w, d) {
  fill(clouds, x, y, z, x + w - 1, y, z + d - 1, '#ffffff', false);
  vox(clouds, x + 1, y + 1, z, '#ffffff', false);
  vox(clouds, x + w - 2, y + 1, z + d - 1, '#ffffff', false);
}
cloud(-24, 19, -14, 6, 3); cloud(-8, 20, -18, 5, 2);
cloud(6, 19, -12, 7, 3); cloud(18, 20, -16, 5, 2);
cloud(-20, 19, 8, 6, 3); cloud(10, 20, 10, 6, 2);

// ---------- UI & animation ----------
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(28, 20, 28);
  controls.target.set(0, 3, -2);
});
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = controls.autoRotate ? 'Pause Rotation' : 'Resume Rotation';
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  ship.position.y = Math.sin(t * 1.1) * 0.07;
  ship.rotation.z = Math.sin(t * 0.9) * 0.01;
  ship.rotation.x = Math.cos(t * 1.3) * 0.01;
  clouds.position.x = Math.sin(t * 0.15) * 1.5;
  clouds.position.z = Math.cos(t * 0.12) * 1.0;
  lighthouseLight.intensity = 18 + Math.sin(t * 3) * 5;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```