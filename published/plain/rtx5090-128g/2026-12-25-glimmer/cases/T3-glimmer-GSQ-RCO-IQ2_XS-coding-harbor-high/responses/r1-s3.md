Paste this entire file into a single HTML file and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — A Sailing Ship Calling</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #8fc9e8; font-family: system-ui, sans-serif; }
  #app { position: fixed; inset: 0; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 18px; left: 18px; max-width: 340px;
    padding: 16px 18px; border-radius: 14px; color: #fff;
    background: rgba(10, 30, 50, .55); backdrop-filter: blur(8px);
    box-shadow: 0 8px 24px rgba(0,0,0,.25); pointer-events: none;
  }
  .panel h1 { margin: 0 0 6px; font-size: 28px; letter-spacing: .02em; }
  .panel p { margin: 0; font-size: 14px; line-height: 1.45; opacity: .92; }
  .hint { margin-top: 10px; font-size: 12px; opacity: .85; }
  .stats { margin-top: 8px; font-size: 12px; opacity: .85; }
  .controls {
    position: absolute; left: 50%; bottom: 18px; transform: translateX(-50%);
    display: flex; gap: 14px; padding: 12px 14px; border-radius: 14px;
    background: rgba(10, 30, 50, .55); backdrop-filter: blur(8px);
    box-shadow: 0 8px 24px rgba(0,0,0,.25); align-items: center; flex-wrap: wrap; justify-content: center;
  }
  .group { display: flex; gap: 8px; align-items: center; }
  .group span { color: #fff; font-size: 13px; font-weight: 600; }
  button {
    border: 0; border-radius: 9px; padding: 7px 12px; cursor: pointer;
    background: rgba(255,255,255,.14); color: #fff; font-size: 13px;
  }
  button:hover { background: rgba(255,255,255,.28); }
  button.active { background: #e9a83d; color: #1a1a1a; font-weight: 700; }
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
  <h1>Voxel Harbor</h1>
  <p>A sailing ship calling at the harbor — built entirely from voxel cubes.</p>
  <div class="hint">Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag to pan</div>
  <div class="stats" id="stats">Building scene…</div>
</div>

<div class="controls">
  <div class="group">
    <span>Light</span>
    <button data-mode="day" class="active">Day</button>
    <button data-mode="sunset">Sunset</button>
    <button data-mode="night">Night</button>
  </div>
  <div class="group">
    <span>Views</span>
    <button data-view="harbor">Harbor</button>
    <button data-view="ship">Ship Close</button>
    <button data-view="lighthouse">Lighthouse</button>
    <button data-view="top">Top</button>
    <button id="pauseBtn">Pause Motion</button>
  </div>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fc9e8);
scene.fog = new THREE.Fog(0x8fc9e8, 70, 130);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById('app').appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(48, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(18, 14, 26);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

// Lights
const hemi = new THREE.HemisphereLight(0xcfe8ff, 0x6b8a7a, 0.9);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2d8, 1.6);
sun.position.set(20, 30, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -35; sun.shadow.camera.right = 35;
sun.shadow.camera.top = 35; sun.shadow.camera.bottom = -35;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 120;
scene.add(sun);

const beacon = new THREE.PointLight(0xffd93d, 1.5, 28);
beacon.position.set(-21, 9, -17);
scene.add(beacon);

// Voxel helpers
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
const matCache = {};
let voxelCount = 0;

function mat(color) {
  if (!matCache[color]) {
    matCache[color] = new THREE.MeshStandardMaterial({ color, roughness: 0.9, metalness: 0 });
  }
  return matCache[color];
}
function pseudo(x, z) { return Math.abs((x * 31 + z * 17) % 7); }
function voxel(parent, x, y, z, color) {
  voxelCount++;
  const m = new THREE.Mesh(boxGeo, mat(color));
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}
function box(parent, x0, y0, z0, dx, dy, dz, color) {
  for (let x = x0; x < x0 + dx; x++)
    for (let y = y0; y < y0 + dy; y++)
      for (let z = z0; z < z0 + dz; z++)
        voxel(parent, x, y, z, color);
}

// ---------- Ship ----------
function rope(parent, x1, y1, z1, x2, y2, z2) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
  for (let i = 0; i <= steps; i++) {
    const t = steps === 0 ? 0 : i / steps;
    voxel(parent,
      Math.round(x1 + (x2 - x1) * t),
      Math.round(y1 + (y2 - y1) * t),
      Math.round(z1 + (z2 - z1) * t),
      '#2e2a24');
  }
}
function person(parent, x, z) {
  voxel(parent, x, 4, z, '#3a6a9a');
  voxel(parent, x, 5, z, '#e8c2a0');
  voxel(parent, x, 6, z, '#d33a2a');
}

const shipGroup = new THREE.Group();
scene.add(shipGroup);

function halfWidth(x) {
  if (x <= -6) return 1;
  if (x === -5) return 2;
  if (x >= -4 && x <= 4) return 3;
  if (x === 5) return 2;
  if (x === 6) return 1;
  return 0;
}
for (let x = -7; x <= 7; x++) {
  const h = halfWidth(x);
  for (let z = -h; z <= h; z++) {
    const edge = Math.abs(z) === h;
    voxel(shipGroup, x, 1, z, edge ? '#4a2a18' : '#5d331d');
    voxel(shipGroup, x, 2, z, edge ? '#d4a93c' : '#7a3f22');
    voxel(shipGroup, x, 3, z, '#c9a06b');
    if (edge || x === -7) voxel(shipGroup, x, 4, z, '#8a4a28');
  }
}

// Cabins
box(shipGroup, -5, 4, -2, 3, 3, 5, '#e8dcc8');       // stern cabin
box(shipGroup, -5, 7, -2, 3, 1, 5, '#a03a2a');       // stern roof
box(shipGroup, 1, 4, -1, 2, 2, 3, '#f0e8d0');       // forward cabin
box(shipGroup, 1, 6, -1, 2, 1, 3, '#4a7a4a');       // forward roof
voxel(shipGroup, -4, 5, -3, '#1f2a38');
voxel(shipGroup, -4, 5, 3, '#1f2a38');

// Masts and yards
box(shipGroup, 0, 4, 0, 1, 10, 1, '#5a3d22');       // main mast, y 4..13
box(shipGroup, 4, 4, 0, 1, 8, 1, '#5a3d22');       // front mast, y 4..11
box(shipGroup, -3, 13, 0, 7, 1, 1, '#5a3d22');     // main yard
box(shipGroup, 2, 11, 0, 5, 1, 1, '#5a3d22');      // front yard
box(shipGroup, 0, 14, 0, 1, 2, 1, '#5a3d22');      // pole tip
box(shipGroup, 1, 14, 0, 3, 1, 1, '#d33a2a');      // flag

// Main sail
for (let x = -3; x <= 3; x++) {
  for (let y = 7; y <= 12; y++) {
    if (y === 12 && Math.abs(x) > 1) continue;
    if (y >= 11 && Math.abs(x) === 3) continue;
    voxel(shipGroup, x, y, 0, y % 3 === 0 ? '#e2d6b0' : ((x + y) % 2 === 0 ? '#f6f0d9' : '#e9dfc2'));
  }
}
// Front sail
for (let x = 2; x <= 6; x++) {
  for (let y = 6; y <= 10; y++) {
    if (y === 10 && Math.abs(x - 4) > 1) continue;
    voxel(shipGroup, x, y, 0, y % 3 === 0 ? '#e2d6b0' : ((x + y) % 2 === 0 ? '#f6f0d9' : '#e9dfc2'));
  }
}

// Rigging
rope(shipGroup, 0, 12, 1, 7, 4, 1);
rope(shipGroup, 0, 12, -1, -7, 4, -1);

// Cargo and crew
box(shipGroup, -2, 4, -2, 2, 1, 2, '#b0834a');
voxel(shipGroup, -2, 4, 2, '#6b4a2a'); voxel(shipGroup, -2, 5, 2, '#8a5a2e');
voxel(shipGroup,  2, 4, 2, '#6b4a2a'); voxel(shipGroup,  2, 5, 2, '#8a5a2e');
person(shipGroup, -1, 2);
person(shipGroup, 5, -1);
person(shipGroup, -6, 0);

// ---------- Water ----------
for (let x = -22; x <= 22; x++) {
  for (let z = -10; z <= 18; z++) {
    let c = '#2d7ea8';
    if ((x + z) % 5 === 0) c = '#4a9ec2';
    else if ((x * 3 + z) % 7 === 0) c = '#1e5a7a';
    if ((x * 13 + z * 7) % 17 === 0) c = '#d9f2f2';
    voxel(scene, x, 0, z, c);
  }
}
// Rocks on the southern shore
for (let x = -20; x <= 20; x += 3) voxel(scene, x, 1, 18, '#7a7a7a');

// ---------- Quay ----------
for (let x = -22; x <= 22; x++) {
  for (let z = -18; z <= -11; z++) {
    voxel(scene, x, 1, z, (x + z) % 4 === 0 ? '#9aa0a6' : '#8b8f93');
  }
}
// Wooden dock alongside the ship
for (let x = -7; x <= 7; x++) {
  for (let z = -10; z <= -4; z++) {
    voxel(scene, x, 1, z, x % 2 === 0 ? '#7a5a35' : '#8a6a42');
  }
}
[-6, -2, 2, 6].forEach(x => voxel(scene, x, 2, -4, '#5a3d22'));

// ---------- Buildings ----------
function house(x0, z0, w, d, h, wall, roof) {
  box(scene, x0, 2, z0, w, h, d, wall);
  let ox = x0, oz = z0, ww = w, dd = d, yy = 2 + h;
  while (ww > 2 && dd > 2) {
    box(scene, ox, yy, oz, ww, 1, dd, roof);
    ox++; oz++; ww -= 2; dd -= 2; yy++;
  }
  if (ww >= 1 && dd >= 1) box(scene, ox, yy, oz, ww, 1, dd, roof);
  for (let wx = x0 + 1; wx < x0 + w - 1; wx += 2) voxel(scene, wx, 3, z0 + d, '#1f2a38');
  voxel(scene, x0 + Math.floor(w / 2), 2, z0 + d, '#5a3d22');
}
house(-19, -18, 5, 4, 3, '#e8dcc8', '#8a4a28');
house(-11, -18, 5, 4, 4, '#b35a3a', '#6b3d2e');
house(-4,  -18, 5, 4, 3, '#f0e6c0', '#4a7a4a');
house( 4,  -18, 5, 4, 3, '#7a9ec2', '#d4a93c');
house(12,  -18, 6, 4, 4, '#e8e8e8', '#a03a2a');

// Lighthouse
for (let y = 2; y <= 8; y++) {
  box(scene, -21, y, -17, 3, 1, 3, (y === 4 || y === 7) ? '#c0392b' : '#f0f0f0');
}
box(scene, -21, 9, -17, 3, 1, 3, '#ffd93d');
voxel(scene, -21, 10, -17, '#c0392b');

// Harbor crane
box(scene, 10, 2, -13, 2, 6, 2, '#4a4a52');
box(scene, 10, 8, -13, 2, 1, 5, '#4a4a52');
voxel(scene, 11, 7, -9, '#ffd93d');
box(scene, 10, 6, -9, 2, 1, 2, '#b0834a');

// Trees
function tree(x, z) {
  box(scene, x, 2, z, 1, 2, 1, '#5a3d22');
  for (let dx = -1; dx <= 1; dx++)
    for (let dz = -1; dz <= 1; dz++)
      if (!(Math.abs(dx) === 1 && Math.abs(dz) === 1 && pseudo(x + dx, z + dz) % 2 === 0))
        voxel(scene, x + dx, 4, z + dz, '#4a8a3a');
  for (let dx = -1; dx <= 1; dx++) voxel(scene, x + dx, 5, z, '#5a9a44');
  voxel(scene, x, 6, z, '#6aae52');
}
tree(-14, -13); tree(-8, -13); tree(18, -13); tree(20, -13);

// Lamp posts
function lamp(x, z) {
  box(scene, x, 2, z, 1, 3, 1, '#3a3a42');
  voxel(scene, x, 5, z, '#ffd93d');
}
lamp(-6, -12); lamp(8, -12); lamp(16, -12);

// Quay crates and barrels
box(scene, -15, 2, -12, 2, 1, 2, '#b0834a');
box(scene, 15, 2, -12, 2, 1, 2, '#b0834a');
voxel(scene, -13, 2, -12, '#6b4a2a'); voxel(scene, -13, 3, -12, '#8a5a2e');
voxel(scene,  19, 2, -12, '#6b4a2a'); voxel(scene,  19, 3, -12, '#8a5a2e');

// Small boat
box(scene, 13, 1, 7, 4, 1, 3, '#7a3f22');
box(scene, 13, 2, 7, 4, 1, 3, '#c9a06b');
box(scene, 14, 3, 8, 1, 4, 1, '#5a3d22');
voxel(scene, 13, 4, 8, '#f6f0d9');
voxel(scene, 13, 5, 8, '#e9dfc2');

// ---------- Clouds ----------
const cloudGroup = new THREE.Group();
scene.add(cloudGroup);
function cloud(cx, cy, cz) {
  for (let dx = -2; dx <= 2; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (Math.abs(dx) === 2 && dz !== 0) continue;
      voxel(cloudGroup, cx + dx, cy + (dx === 0 && dz === 0 ? 1 : 0), cz + dz,
        pseudo(cx + dx, cz + dz) % 2 === 0 ? '#ffffff' : '#e8f0f8');
    }
  }
}
cloud(-15, 18, -8); cloud(8, 19, 4); cloud(17, 18, -6); cloud(-6, 20, 10); cloud(0, 19, 14);

document.getElementById('stats').textContent = `${voxelCount.toLocaleString()} voxels rendered`;

// ---------- Modes and views ----------
function setMode(mode) {
  if (mode === 'day') {
    scene.background.set(0x8fc9e8); scene.fog.color.set(0x8fc9e8);
    hemi.color.set(0xcfe8ff); hemi.groundColor.set(0x6b8a7a); hemi.intensity = 0.9;
    sun.color.set(0xfff2d8); sun.intensity = 1.6; sun.position.set(20, 30, 15); beacon.intensity = 1.5;
  } else if (mode === 'sunset') {
    scene.background.set(0xf7a76b); scene.fog.color.set(0xe9a67a);
    hemi.color.set(0xffc9a0); hemi.groundColor.set(0x6b4a3a); hemi.intensity = 0.85;
    sun.color.set(0xff9a4a); sun.intensity = 1.4; sun.position.set(-20, 15, 10); beacon.intensity = 1.5;
  } else {
    scene.background.set(0x0e1a33); scene.fog.color.set(0x0e1a33);
    hemi.color.set(0x334a6b); hemi.groundColor.set(0x101820); hemi.intensity = 0.35;
    sun.color.set(0x9fb6ff); sun.intensity = 0.6; sun.position.set(10, 25, -10); beacon.intensity = 5;
  }
}
function setView(name) {
  const views = {
    harbor:    [[18, 14, 26], [0, 3, -2]],
    ship:      [[8, 7, 10], [0, 4, 0]],
    lighthouse: [[-12, 9, 10], [-21, 5, -17]],
    top:       [[0, 34, 0.1], [0, 0, -2]]
  };
  camera.position.set(...views[name][0]);
  controls.target.set(...views[name][1]);
  controls.update();
}

document.querySelectorAll('[data-mode]').forEach(btn => {
  btn.addEventListener('click', () => {
    setMode(btn.dataset.mode);
    document.querySelectorAll('[data-mode]').forEach(b => b.classList.toggle('active', b === btn));
  });
});
document.querySelectorAll('[data-view]').forEach(btn => btn.addEventListener('click', () => setView(btn.dataset.view)));

let paused = false;
document.getElementById('pauseBtn').addEventListener('click', e => {
  paused = !paused;
  e.target.textContent = paused ? 'Resume Motion' : 'Pause Motion';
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
  if (!paused) {
    shipGroup.position.y = Math.sin(t * 1.2) * 0.12;
    shipGroup.rotation.z = Math.sin(t * 0.9) * 0.015;
    shipGroup.rotation.x = Math.cos(t * 0.8) * 0.012;
    cloudGroup.position.x = Math.sin(t * 0.15) * 1.2;
  }
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```