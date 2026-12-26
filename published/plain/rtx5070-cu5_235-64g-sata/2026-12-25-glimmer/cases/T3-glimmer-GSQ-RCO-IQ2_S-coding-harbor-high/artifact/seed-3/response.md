Here is a complete, single-file voxel scene — paste it into an HTML file and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Harbor Arrival — Voxel Sailing Ship</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; overflow: hidden; background: #8ec9e8; font-family: system-ui, -apple-system, Segoe UI, sans-serif; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 16px; left: 16px; z-index: 10; max-width: 340px;
    background: rgba(255,255,255,.88); backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,.6); border-radius: 14px;
    padding: 16px; box-shadow: 0 8px 28px rgba(0,0,0,.18);
  }
  .panel h1 { margin: 0 0 6px; font-size: 22px; letter-spacing: .3px; color: #173a55; }
  .panel p { margin: 0 0 14px; font-size: 14px; line-height: 1.45; color: #33475a; }
  .panel button {
    cursor: pointer; border: 0; border-radius: 999px; padding: 8px 14px;
    background: #173a55; color: white; font-size: 13px; margin-right: 8px;
  }
  .panel button:hover { background: #255a80; }
  .hint {
    position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%); z-index: 10;
    padding: 8px 16px; border-radius: 999px; background: rgba(255,255,255,.85);
    border: 1px solid rgba(255,255,255,.6); font-size: 13px; color: #33475a;
    box-shadow: 0 4px 16px rgba(0,0,0,.12); white-space: nowrap;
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
  <h1>Harbor Arrival</h1>
  <p>A voxel sailing ship calling at a harbor — with piers, a lighthouse, a little town, and a rowboat. Drag with the mouse to explore it.</p>
  <button id="resetBtn">Reset View</button>
  <button id="rotateBtn">Pause Auto-Rotate</button>
</div>
<div class="hint">Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ec9e8);
scene.fog = new THREE.Fog(0x8ec9e8, 45, 95);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(18, 14, 18);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8;
controls.maxDistance = 60;
controls.minPolarAngle = 0.15;
controls.maxPolarAngle = 1.45;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.8;

scene.add(new THREE.HemisphereLight(0xffffff, 0x3a6a8a, 0.95));
const sunLight = new THREE.DirectionalLight(0xffffff, 1.25);
sunLight.position.set(20, 30, 10);
scene.add(sunLight);
const lighthouseLight = new THREE.PointLight(0xffd94a, 10, 16, 2);
lighthouseLight.position.set(17.5, 10.5, 12.5);
scene.add(lighthouseLight);

// ---------- Voxel helpers ----------
const voxelGeo = new THREE.BoxGeometry(1, 1, 1);
const matCache = new Map();
function getMat(color) {
  if (!matCache.has(color)) matCache.set(color, new THREE.MeshLambertMaterial({ color }));
  return matCache.get(color);
}
function vox(parent, x, y, z, color) {
  const m = new THREE.Mesh(voxelGeo, getMat(color));
  m.position.set(x, y, z);
  parent.add(m);
  return m;
}

let seed = 1234567;
function rnd() { seed = (seed * 48271) % 2147483647; return seed / 2147483647; }
function pickColor(arr) { return arr[Math.floor(rnd() * arr.length)]; }

const staticVoxels = [];
function staticVox(x, y, z, color) { staticVoxels.push({ x, y, z, c: color }); }

// ---------- Static world: water, land, town, piers ----------
function staticTree(x, z) {
  staticVox(x, 2, z, 0x6b4530);
  staticVox(x, 3, z, 0x6b4530);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
    staticVox(x + dx, 4, z + dz, pickColor([0x3d8a3a, 0x4fa84f]));
    if (dx === 0 || dz === 0) staticVox(x + dx, 5, z + dz, pickColor([0x3d8a3a, 0x4fa84f]));
  }
  staticVox(x, 6, z, 0x3d8a3a);
}

function staticHouse(x, z, w, d, h, wall, roof) {
  for (let y = 2; y < 2 + h; y++)
    for (let xx = x; xx < x + w; xx++)
      for (let zz = z; zz < z + d; zz++)
        staticVox(xx, y, zz, wall);
  if (w >= 3) {
    staticVox(x + 1, 2 + h - 2, z - 1, 0x243040);
    staticVox(x + w - 2, 2 + h - 2, z - 1, 0x243040);
  }
  staticVox(x + Math.floor(w / 2), 2, z - 1, 0x5a3a26); // door
  let rx = x, rz = z, rw = w, rd = d, ry = 2 + h;
  while (rw >= 1 && rd >= 1) {
    for (let xx = rx; xx < rx + rw; xx++)
      for (let zz = rz; zz < rz + rd; zz++)
        staticVox(xx, ry, zz, roof);
    rx++; rz++; rw -= 2; rd -= 2; ry++;
  }
}

function staticPier(cx) {
  for (let z = 8; z >= -2; z--) {
    for (let x = cx - 1; x <= cx + 1; x++)
      staticVox(x, 1, z, z % 2 === 0 ? 0x8a5f3c : 0x9c6f45);
    if (z % 2 === 0) {
      staticVox(cx - 1, 0, z, 0x4a3426);
      staticVox(cx + 1, 0, z, 0x4a3426);
    }
  }
  for (let x = cx - 1; x <= cx + 1; x++) staticVox(x, 2, -2, 0x4a3426);
  staticVox(cx - 1, 2, 4, 0x4a3426);
  staticVox(cx - 1, 3, 4, 0x4a3426);
  staticVox(cx - 1, 4, 4, 0xffd94a); // lamp
  staticVox(cx - 1, 2, 2, 0x9c6b3f);
  staticVox(cx - 1, 3, 2, 0x9c6b3f);
  staticVox(cx + 1, 2, -1, 0x8a5a2e);
  staticVox(cx + 1, 2, 1, 0x8a5a2e);
}

function staticMountain(x, z) {
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) staticVox(x + dx, 2, z + dz, 0x7a7a8a);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) staticVox(x + dx, 3, z + dz, 0x8a8a9a);
  staticVox(x, 4, z, 0x9aa3ad);
}

// Water
for (let x = -28; x <= 28; x++) {
  for (let z = -24; z <= 8; z++) {
    if (x >= 14 && x <= 18 && z >= -16 && z <= -12) continue; // island
    staticVox(x, 0, z, pickColor([0x1a6aa8, 0x1a6aa8, 0x2e8fc6]));
    staticVox(x, -1, z, 0x0e4a78);
    if (rnd() < 0.06) staticVox(x, 1, z, pickColor([0x9ed6e8, 0xdff2f5]));
  }
}

// Land (north shore)
for (let x = -28; x <= 28; x++) {
  for (let z = 9; z <= 24; z++) {
    staticVox(x, 0, z, pickColor([0x8a6a4a, 0x7a5f3f, 0x9a7a52]));
    staticVox(x, 1, z, z <= 10 ? 0xe8c07a : pickColor([0x4a9e4f, 0x57b35a, 0x3d8a3a]));
    if (x <= -24 || x >= 24 || z >= 22) staticVox(x, 2, z, pickColor([0x7a7a8a, 0x4a9e4f]));
    if (x <= -26 || x >= 26 || z >= 23) staticVox(x, 3, z, 0x7a7a8a);
  }
}

// Small island
for (let x = 14; x <= 18; x++) {
  for (let z = -16; z <= -12; z++) {
    staticVox(x, 0, z, 0x8a6a4a);
    const edge = x === 14 || x === 18 || z === -16 || z === -12;
    staticVox(x, 1, z, edge ? 0xe8c07a : 0x4a9e4f);
  }
}
staticVox(15, 2, -14, 0x7a7a8a);
staticVox(17, 2, -13, 0x7a7a8a);

staticPier(-7);
staticPier(5);

staticHouse(-16, 12, 4, 3, 3, 0xf2e6d6, 0xc0392b);
staticHouse(-11, 13, 5, 4, 3, 0xe8dcc8, 0x8a4a3a);
staticHouse(6, 13, 6, 4, 3, 0xa67a4f, 0x6b4530);
staticHouse(11, 16, 4, 3, 2, 0xf6f1e8, 0xc84a3f);
staticHouse(-22, 13, 3, 3, 2, 0xf2e6d6, 0xc0392b);

// Lighthouse
for (let dx = 0; dx <= 1; dx++) for (let dz = 0; dz <= 1; dz++) staticVox(17 + dx, 2, 12 + dz, 0x9aa3ad);
for (let y = 3; y <= 9; y++)
  for (let dx = 0; dx <= 1; dx++) for (let dz = 0; dz <= 1; dz++)
    staticVox(17 + dx, y, 12 + dz, y % 2 === 0 ? 0xf5f1e6 : 0xc0392b);
for (let dx = 0; dx <= 1; dx++) for (let dz = 0; dz <= 1; dz++) staticVox(17 + dx, 10, 12 + dz, 0xffd94a);
for (let dx = 0; dx <= 1; dx++) for (let dz = 0; dz <= 1; dz++) staticVox(17 + dx, 11, 12 + dz, 0xc0392b);
staticVox(17, 12, 12, 0xc0392b);

staticTree(-20, 15); staticTree(-17, 19); staticTree(-11, 20);
staticTree(19, 18); staticTree(22, 15); staticTree(-23, 12);
staticTree(3, 21); staticTree(20, 21); staticTree(16, -14);
staticMountain(-20, 26); staticMountain(20, 26); staticMountain(0, 28);

// Voxel sun
for (let x = -21; x <= -19; x++) for (let z = -19; z <= -17; z++) staticVox(x, 17, z, 0xffd23f);
staticVox(-20, 17, -18, 0xff9f2f);

// Foam around the ship
for (let x = -8; x <= 8; x++) {
  for (let z = -3; z <= 3; z++) {
    if ((x >= -8 && x <= -6) || (x >= 4 && x <= 6)) continue; // piers
    if (Math.abs(z) >= 2 || Math.abs(x) >= 7) {
      if (rnd() < 0.6) staticVox(x, 1, z, pickColor([0xdff2f5, 0x9ed6e8]));
    }
  }
}

// Build all static voxels as one InstancedMesh (fast)
const staticInst = new THREE.InstancedMesh(
  voxelGeo, new THREE.MeshLambertMaterial({ color: 0xffffff }), staticVoxels.length
);
const dummy = new THREE.Object3D();
staticVoxels.forEach((v, i) => {
  dummy.position.set(v.x, v.y, v.z);
  dummy.rotation.set(0, 0, 0);
  dummy.scale.set(1, 1, 1);
  dummy.updateMatrix();
  staticInst.setMatrixAt(i, dummy.matrix);
  staticInst.setColorAt(i, new THREE.Color(v.c));
});
staticInst.instanceMatrix.needsUpdate = true;
if (staticInst.instanceColor) staticInst.instanceColor.needsUpdate = true;
scene.add(staticInst);

// Under-ocean plane
const under = new THREE.Mesh(
  new THREE.PlaneGeometry(200, 200),
  new THREE.MeshLambertMaterial({ color: 0x1a4f7a })
);
under.rotation.x = -Math.PI / 2;
under.position.y = -1.2;
scene.add(under);

// ---------- Sailing ship ----------
const ship = new THREE.Group();
ship.position.set(0, 0, 0);
ship.rotation.y = -0.18;
scene.add(ship);

// Hull (stepped voxel hull)
for (let x = -7; x <= 7; x++) {
  const ax = Math.abs(x);
  if (ax === 7) vox(ship, x, 1, 0, 0x8a2a2a);
  else for (let z = -1; z <= 1; z++) vox(ship, x, 1, z, 0x8a2a2a);

  if (ax === 7) vox(ship, x, 2, 0, 0x8a2a2a);
  else if (ax === 6) for (let z = -1; z <= 1; z++) vox(ship, x, 2, z, 0x8a2a2a);
  else for (let z = -2; z <= 2; z++) vox(ship, x, 2, z, 0x8a2a2a);

  if (ax === 7) vox(ship, x, 3, 0, 0xb33a34);
  else if (ax === 6) for (let z = -1; z <= 1; z++) vox(ship, x, 3, z, 0xb33a34);
  else for (let z = -2; z <= 2; z++) vox(ship, x, 3, z, 0xb33a34);

  if (ax === 7) vox(ship, x, 4, 0, 0xc99a5f);
  else if (ax === 6) for (let z = -1; z <= 1; z++) vox(ship, x, 4, z, 0xc99a5f);
  else for (let z = -2; z <= 2; z++) vox(ship, x, 4, z, 0xc99a5f);
}
// Bulwarks
for (let x = -6; x <= 6; x++) {
  vox(ship, x, 5, -2, 0x6b4530);
  vox(ship, x, 5, 2, 0x6b4530);
}
for (let z = -1; z <= 1; z++) {
  vox(ship, -7, 5, z, 0x6b4530);
  vox(ship, 7, 5, z, 0x6b4530);
}
// Stern cabin
for (let x = -5; x <= -3; x++)
  for (let y = 5; y <= 6; y++)
    for (let z = -1; z <= 1; z++)
      vox(ship, x, y, z, 0x8a5a38);
vox(ship, -4, 5, -2, 0x243040);
vox(ship, -4, 5, 2, 0x243040);
for (let x = -5; x <= -3; x++) for (let z = -1; z <= 1; z++) vox(ship, x, 7, z, 0x5a3a26);
vox(ship, -4, 8, 0, 0x5a3a26);
// Bowsprit + figurehead
vox(ship, 8, 5, 0, 0x5a3a26);
vox(ship, 9, 6, 0, 0x5a3a26);
vox(ship, 10, 6, 0, 0x5a3a26);
vox(ship, 7, 6, 0, 0xe2a937);
vox(ship, 6, 4, 2, 0x3a3a3a); // anchor
// Masts
for (let y = 5; y <= 11; y++) vox(ship, -1, y, 0, 0x5a3a26);
for (let y = 5; y <= 10; y++) vox(ship, 4, y, 0, 0x5a3a26);
for (let y = 5; y <= 8; y++) vox(ship, -6, y, 0, 0x5a3a26);
vox(ship, -1, 12, 0, 0xe2a937);
vox(ship, 4, 11, 0, 0xe2a937);
vox(ship, -6, 9, 0, 0xe2a937);
// Crow's nest
vox(ship, -1, 9, 1, 0x6b4530);
vox(ship, -1, 9, -1, 0x6b4530);
// Sails (skip the mast columns)
function sailRows(rows, skipX) {
  for (const [y, x1, x2] of rows)
    for (let x = x1; x <= x2; x++)
      if (x !== skipX) vox(ship, x, y, 0, x % 2 === 0 ? 0xe6d9c3 : 0xf5efe0);
}
sailRows([[6,-4,3],[7,-4,3],[8,-3,2],[9,-3,2],[10,-2,1]], -1); // main
sailRows([[6,2,5],[7,2,5],[8,3,4]], 4);                          // fore
sailRows([[6,-6,-3],[7,-5,-4]], -6);                             // mizzen
sailRows([[6,5,8],[7,5,7],[8,5,6]], 99);                         // jib
// Ropes
function ropeLine(x1, y1, x2, y2) {
  const steps = Math.max(4, Math.ceil(Math.hypot(x2 - x1, y2 - y1)));
  for (let i = 0; i <= steps; i++)
    vox(ship, Math.round(x1 + (x2 - x1) * i / steps),
              Math.round(y1 + (y2 - y1) * i / steps), 1, 0x3a3a3a);
}
ropeLine(-1, 12, 7, 5);
ropeLine(-1, 12, -7, 5);
ropeLine(4, 11, 9, 6);
// Flags
for (let x = 0; x <= 2; x++) vox(ship, x, 11, 0, 0xd43d2f);
for (let x = 5; x <= 6; x++) vox(ship, x, 10, 0, 0xd43d2f);
for (let x = -5; x <= -4; x++) vox(ship, x, 8, 0, 0xd43d2f);
// Deck cargo
vox(ship, 2, 5, -1, 0x7a4f2a);
vox(ship, 3, 5, -1, 0x7a4f2a);
vox(ship, 2, 5, 1, 0x7a4f2a);
vox(ship, -2, 5, -1, 0x9c6b3f);
vox(ship, -2, 5, 1, 0x9c6b3f);
vox(ship, -2, 6, -1, 0x9c6b3f);
vox(ship, -6, 5, 0, 0x3a3a3a);

// ---------- Small rowboat ----------
const boat = new THREE.Group();
boat.position.set(-12, 0, -6);
boat.rotation.y = 0.45;
scene.add(boat);
for (let x = -2; x <= 2; x++) vox(boat, x, 1, 0, 0x8a2a2a);
for (let x = -1; x <= 1; x++) { vox(boat, x, 1, -1, 0xb33a34); vox(boat, x, 1, 1, 0xb33a34); }
for (let x = -2; x <= 2; x++) vox(boat, x, 2, 0, 0xc99a5f);
vox(boat, 0, 3, 0, 0x5a3a26);
vox(boat, 0, 4, 0, 0x5a3a26);
vox(boat, 0, 5, 0, 0xe2a937);
vox(boat, 1, 3, 0, 0xf5efe0);
vox(boat, 1, 4, 0, 0xf5efe0);
vox(boat, -1, 3, 0, 0xf0c8a0); // rower

// ---------- Clouds & birds ----------
const clouds = [];
function makeCloud(x, y, z, w) {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  for (let dx = 0; dx < w; dx++) {
    for (let dz = 0; dz < 2; dz++)
      if (rnd() < 0.85) vox(g, dx, 0, dz, rnd() < 0.5 ? 0xffffff : 0xe8e8e8);
    if (rnd() < 0.5) vox(g, dx, 1, 0, 0xffffff);
  }
  scene.add(g);
  clouds.push(g);
}
makeCloud(-14, 15, -10, 7);
makeCloud(8, 16, -12, 8);
makeCloud(-4, 15, 10, 6);
makeCloud(16, 17, 6, 7);
makeCloud(-18, 17, 4, 6);

const birds = [];
function makeBird(x, y, z) {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  vox(g, 0, 0, 0, 0x2a2a2a);
  vox(g, 1, 0, 1, 0x2a2a2a);
  vox(g, 1, 0, -1, 0x2a2a2a);
  vox(g, 2, 0, 0, 0x2a2a2a);
  scene.add(g);
  g.userData.baseY = y;
  birds.push(g);
}
makeBird(-6, 12, -8);
makeBird(5, 13, -6);
makeBird(9, 12, 6);
makeBird(-10, 12, 8);

// ---------- UI ----------
const rotateBtn = document.getElementById('rotateBtn');
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(18, 14, 18);
  controls.target.set(0, 3, 0);
});
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = controls.autoRotate ? 'Pause Auto-Rotate' : 'Auto-Rotate';
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate() {
  const t = clock.getElapsedTime();

  ship.position.y = Math.sin(t * 1.1) * 0.08;
  ship.rotation.z = Math.sin(t * 0.9) * 0.012;
  ship.rotation.x = Math.cos(t * 1.3) * 0.012;

  for (const c of clouds) {
    c.position.x += 0.01;
    if (c.position.x > 30) c.position.x = -30;
  }
  birds.forEach((b, i) => {
    b.position.y = b.userData.baseY + Math.sin(t * 3 + i) * 0.1;
    b.rotation.z = Math.sin(t * 3 + i) * 0.1;
  });

  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}
animate();
</script>
</body>
</html>
```