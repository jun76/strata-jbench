Paste this into a single `.html` file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #8ec9e8; font-family: system-ui, -apple-system, sans-serif; }
  canvas { display: block; }
  #ui {
    position: fixed; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,.88); border: 1px solid rgba(0,0,0,.08);
    border-radius: 12px; padding: 14px 16px; max-width: 340px;
    box-shadow: 0 8px 30px rgba(0,0,0,.18); pointer-events: none;
  }
  #ui h1 { margin: 0 0 4px; font-size: 22px; letter-spacing: .2px; color: #17324a; }
  #ui p { margin: 0 0 10px; color: #46617a; font-size: 13px; line-height: 1.45; }
  #ui .row { display: flex; gap: 8px; pointer-events: auto; }
  button {
    border: 0; border-radius: 8px; padding: 8px 12px; cursor: pointer;
    background: #1d7eb0; color: white; font-weight: 600; font-size: 13px;
  }
  button:hover { background: #176b9a; }
  #hint {
    position: fixed; bottom: 14px; left: 50%; transform: translateX(-50%);
    z-index: 10; background: rgba(15,35,50,.72); color: #eaf6ff;
    padding: 8px 14px; border-radius: 999px; font-size: 13px; pointer-events: none;
    white-space: nowrap;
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
<div id="ui">
  <h1>A sailing ship calling at a harbor</h1>
  <p>Voxel tall ship moored beside the pier, with a harbor town and lighthouse beyond. The ship gently bobs on the water.</p>
  <div class="row">
    <button id="resetBtn" type="button">Reset view</button>
    <button id="rotateBtn" type="button">Auto-rotate: off</button>
  </div>
</div>
<div id="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ec9e8);
scene.fog = new THREE.Fog(0x8ec9e8, 85, 190);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(34, 23, 41);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 5, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 12;
controls.maxDistance = 120;
controls.maxPolarAngle = 1.52;
controls.minPolarAngle = 0.15;
controls.autoRotateSpeed = 1.2;

const hemi = new THREE.HemisphereLight(0xbfe3ff, 0x3a6b4a, 1.05);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2cc, 2.4);
sun.position.set(30, 42, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55;
sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55;
sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 130;
sun.shadow.bias = -0.0005;
scene.add(sun);

/* ---------- voxel storage ---------- */
let seed = 1234567;
function rnd() {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
}
const staticVoxels = new Map();
const shipVoxels = new Map();
const key = (x, y, z) => x + ',' + y + ',' + z;
function put(map, x, y, z, color) { map.set(key(x, y, z), color); }
function putS(x, y, z, c) { put(staticVoxels, x, y, z, c); }
function putShip(x, y, z, c) { put(shipVoxels, x, y, z, c); }
function box(map, x0, y0, z0, x1, y1, z1, color) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      for (let z = z0; z <= z1; z++) put(map, x, y, z, color);
}

/* ---------- water ---------- */
const waterColors = ['#176b9a', '#1d7eb0', '#1f8bbd', '#15809e', '#228dbd'];
for (let x = -42; x <= 42; x++) {
  for (let z = -32; z <= 32; z++) {
    if (z <= -19) continue;                                  // north land
    if (x <= -34 && z >= -14 && z <= 14) continue;           // west shore
    if (x >= 8 && x <= 11 && z >= -19 && z <= 14) continue;  // pier
    putS(x, 0, z, waterColors[Math.floor(rnd() * waterColors.length)]);
    if (rnd() < 0.055 && !(x >= -6 && x <= 6 && z >= -14 && z <= 14)) {
      putS(x, 1, z, '#7fd3e8');
    }
  }
}

/* ---------- land ---------- */
for (let x = -40; x <= 40; x++) {
  for (let z = -32; z <= -19; z++) {
    putS(x, 1, z, z === -19 ? '#dcc78a' : ['#4e9a4a', '#5da852', '#458f44'][Math.floor(rnd() * 3)]);
    if (z <= -31) putS(x, 2, z, '#4e9a4a');
  }
}
for (let x = -42; x <= -34; x++) {
  for (let z = -14; z <= 14; z++) {
    putS(x, 1, z, x <= -38 ? '#7a8a5a' : '#c9b57a');
    if (x <= -39 && rnd() < 0.45) putS(x, 2, z, '#6a7d4d');
  }
}

function house(x, z, w, d, wall, roof) {
  box(staticVoxels, x, 2, z, x + w - 1, 3, z + d - 1, wall);
  const cx = x + Math.floor(w / 2);
  putS(cx, 2, z + d - 1, '#6b4426');                 // door
  putS(x + 1, 3, z + d - 1, '#ffd75e');              // windows
  putS(x + w - 2, 3, z + d - 1, '#ffd75e');
  box(staticVoxels, x, 4, z, x + w - 1, 4, z + d - 1, roof);
  if (w > 2 && d > 2) box(staticVoxels, x + 1, 5, z + 1, x + w - 2, 5, z + d - 2, roof);
  if (w > 3) box(staticVoxels, x + 1, 6, z + Math.floor(d / 2), x + w - 2, 6, z + Math.floor(d / 2), roof);
  putS(x + w - 1, 5, z, '#8a4a3a');                 // chimney
  putS(x + w - 1, 6, z, '#8a4a3a');
}
house(-16, -25, 5, 4, '#f2e6c8', '#a13d2e');
house(-8,  -25, 4, 4, '#e8dcc0', '#7a4a2a');
house( 0,  -25, 5, 4, '#bcd6e8', '#5a7d9a');
house( 8,  -25, 4, 4, '#f7f1dc', '#b54d35');
house(16,  -25, 5, 4, '#e8dcc0', '#8a3d2f');
house(24,  -25, 4, 4, '#f2e6c8', '#a13d2e');
house(-12, -30, 4, 3, '#e8dcc0', '#6a4a2a');
house(  4, -30, 4, 3, '#f2e6c8', '#a13d2e');
house( 20, -30, 4, 3, '#bcd6e8', '#5a7d9a');

/* lighthouse */
for (let x = -29; x <= -25; x++)
  for (let z = -24; z <= -20; z++)
    if (!(x >= -28 && x <= -26 && z >= -23 && z <= -21)) putS(x, 2, z, '#8a8f8f');
for (let y = 2; y <= 9; y++) {
  const c = y % 2 === 0 ? '#f7f1dc' : '#c23b2e';
  box(staticVoxels, -28, y, -23, -26, y, -21, c);
}
box(staticVoxels, -28, 10, -23, -26, 10, -21, '#ffd75e');
box(staticVoxels, -28, 11, -23, -26, 11, -21, '#8a2f22');
putS(-27, 12, -22, '#6a2318');
const beacon = new THREE.PointLight(0xffd75e, 40, 35, 1.8);
beacon.position.set(-27, 11, -22);
scene.add(beacon);

function tree(x, z) {
  putS(x, 2, z, '#6b4426'); putS(x, 3, z, '#6b4426');
  for (let dx = -1; dx <= 1; dx++)
    for (let dz = -1; dz <= 1; dz++)
      if (rnd() > 0.18) putS(x + dx, 4, z + dz, '#3f8a3a');
  putS(x, 5, z, '#4da44a'); putS(x - 1, 5, z, '#3f8a3a');
  putS(x + 1, 5, z, '#3f8a3a'); putS(x, 5, z - 1, '#3f8a3a'); putS(x, 5, z + 1, '#3f8a3a');
}
tree(-20, -21); tree(-2, -21); tree(14, -21); tree(28, -21);
tree(32, -27); tree(-34, -26); tree(36, -28); tree(-38, 2); tree(-36, 10);

/* ---------- pier / dock ---------- */
for (let x = 8; x <= 11; x++)
  for (let z = -18; z <= 14; z++)
    putS(x, 2, z, (x + z) % 2 === 0 ? '#9a6a3f' : '#8a5c34');
for (const z of [-18, -14, -10, -6, -2, 2, 6, 10, 14]) {
  putS(8, 0, z, '#4a2e18'); putS(8, 1, z, '#4a2e18');
  putS(11, 0, z, '#4a2e18'); putS(11, 1, z, '#4a2e18');
}
for (let z = -16; z <= 14; z += 4) {
  putS(8, 3, z, '#2e2016'); putS(11, 3, z, '#2e2016');
}
for (const z of [-8, 8]) { putS(9, 3, z, '#4a2e18'); putS(9, 4, z, '#ffd75e'); }
putS(9, 3, -12, '#b78f4d'); putS(10, 3, -12, '#a67c3a');
putS(9, 3, 0, '#7a4d26'); putS(10, 3, 4, '#b78f4d'); putS(9, 3, 10, '#a67c3a');
for (const [x, z] of [[9, -7], [11, -7], [9, -5], [11, -5]]) putS(x, 3, z, '#2e2016');
for (let x = 9; x <= 11; x++) for (let z = -7; z <= -5; z++) putS(x, 4, z, x % 2 ? '#c23b2e' : '#f2e6c8');
putS(9, 3, -6, '#b78f4d'); putS(10, 3, -6, '#7a4d26');
putS(5, 4, 2, '#8a5c34'); putS(6, 3, 2, '#8a5c34'); putS(7, 3, 2, '#8a5c34'); // gangplanks
putS(5, 4, -4, '#8a5c34'); putS(6, 3, -4, '#8a5c34'); putS(7, 3, -4, '#8a5c34');

function rowboat(x, z0) {
  for (let dz = 0; dz < 4; dz++) { putS(x, 1, z0 + dz, '#7a4d26'); putS(x, 2, z0 + dz, '#5a3820'); }
  putS(x, 3, z0 + 1, '#4a2e18'); putS(x, 4, z0 + 1, '#4a2e18');
}
rowboat(5, 9); rowboat(-6, -6); rowboat(-18, -13);
putS(-18, 3, -13, '#f6eeda'); putS(-18, 4, -13, '#f6eeda');

/* ---------- clouds ---------- */
function cloud(cx, cz, y) {
  for (let dx = -3; dx <= 2; dx++)
    for (let dz = -1; dz <= 1; dz++)
      if (rnd() < 0.85) putS(cx + dx, y, cz + dz, rnd() < 0.5 ? '#ffffff' : '#eef4f7');
  putS(cx - 1, y + 1, cz, '#ffffff'); putS(cx + 1, y + 1, cz, '#ffffff'); putS(cx, y + 1, cz + 1, '#ffffff');
}
cloud(-20, -10, 27); cloud(15, -15, 28); cloud(30, 10, 26);
cloud(-10, 18, 27); cloud(0, -25, 29); cloud(-35, 5, 26);

/* ---------- ship ---------- */
function hullHalfWidth(z) {
  if (z < 0) return Math.max(0, Math.round(4 * (1 - Math.pow(-z / 13, 2.2) * 0.95)));
  return Math.max(1, Math.round(4 * (1 - Math.pow(z / 13, 2) * 0.55)));
}
for (let z = -13; z <= 13; z++) {
  const hw = hullHalfWidth(z);
  for (let x = -hw; x <= hw; x++) {
    putShip(x, 1, z, '#8a3520');                                   // below waterline
    putShip(x, 2, z, '#4b2c1a');                                   // hull
    if (Math.abs(x) === hw) {
      putShip(x, 3, z, (z >= -6 && z <= 6) ? '#c9973f' : '#2e2016'); // gold band amidships
    }
  }
  if (hw >= 2) {
    for (let x = -(hw - 1); x <= hw - 1; x++)
      putShip(x, 4, z, x % 2 === 0 ? '#9d6f40' : '#8c5f36');      // deck planks
  }
  if (hw >= 1) { putShip(-hw, 4, z, '#6b4426'); putShip(hw, 4, z, '#6b4426'); }
  if (hw >= 3 && z % 2 === 0 && z > -12 && z < 12) {
    putShip(-hw, 5, z, '#3a2415'); putShip(hw, 5, z, '#3a2415');
  }
}
putShip(0, 5, -13, '#d9a441'); putShip(0, 6, -13, '#d9a441');      // golden figurehead

// stern & forecastle cabins
box(shipVoxels, -2, 5, 8, 2, 6, 12, '#f2e6c8');
box(shipVoxels, -2, 7, 8, 2, 7, 12, '#7a2f24');
box(shipVoxels, -1, 8, 9, 1, 8, 11, '#5e241a');
for (let x = -2; x <= 2; x++) putShip(x, 5, 8, '#ffe082');
putShip(0, 5, 8, '#5a3820');
box(shipVoxels, -1, 5, -11, 1, 6, -9, '#e8dcc0');
box(shipVoxels, -1, 7, -11, 1, 7, -9, '#6a3a28');
for (let x = -1; x <= 1; x++) putShip(x, 5, -9, '#ffd75e');

// masts, yards and square sails
const masts = [
  { z: -8, top: 20, yards: [{ y: 18, len: 8 }, { y: 13, len: 10 }, { y: 8, len: 12 }] },
  { z:  0, top: 22, yards: [{ y: 19, len: 9 }, { y: 14, len: 11 }, { y: 9, len: 13 }] },
  { z:  8, top: 18, yards: [{ y: 16, len: 6 }, { y: 12, len: 8 }, { y: 8, len: 9 }] }
];
for (const m of masts) {
  for (let y = 5; y <= m.top; y++) putShip(0, y, m.z, '#4a2e18');
  putShip(0, m.top, m.z, '#2e1d10');
  for (const yard of m.yards) {
    const half = Math.floor(yard.len / 2);
    for (let x = -half; x <= half; x++) putShip(x, yard.y, m.z, '#5c3d22');
    const sailHalf = half - 1;
    for (let dy = 1; dy <= 4; dy++) {
      const y = yard.y - dy;
      for (let x = -sailHalf; x <= sailHalf; x++) {
        putShip(x, y, m.z, Math.abs(x) === sailHalf ? '#cbbf9e' : (dy === 2 ? '#efe6cf' : '#f6eeda'));
      }
    }
  }
}
putShip(1, 22, 0, '#d64541'); putShip(2, 22, 0, '#d64541'); putShip(3, 22, 0, '#d64541');
putShip(1, 20, -8, '#3a6bb8'); putShip(2, 20, -8, '#3a6bb8');
putShip(1, 18, 8, '#3f8a3a');  putShip(2, 18, 8, '#3f8a3a');

function diagonalSail(z0, y0, z1, y1) {
  for (let i = 0; i <= 12; i++) {
    const t = i / 12;
    const z = Math.round(z0 + (z1 - z0) * t);
    const y = Math.round(y0 + (y1 - y0) * t);
    putShip(0, y, z, '#f6eeda');
    if (i < 7) putShip(1, y, z, '#efe6cf');
  }
}
diagonalSail(-13, 6, -8, 19);   // jib
diagonalSail( 13, 6,  8, 17);   // spanker

// deck cargo, crew, lanterns, anchor
putShip(2, 5, -5, '#7a4d26'); putShip(-2, 5, -5, '#7a4d26');
putShip(2, 5,  5, '#7a4d26'); putShip(-2, 5,  5, '#7a4d26');
putShip(3, 5, -3, '#b78f4d'); putShip(-3, 5, 3, '#a67c3a');
putShip(2, 5, -2, '#222222');  putShip(-2, 5, 2, '#222222');
putShip(1, 5, 1, '#c23b2e'); putShip(1, 6, 1, '#e8b58a');
putShip(-1, 5, -4, '#3a6bb8'); putShip(-1, 6, -4, '#e8b58a');
putShip(1, 5, 6, '#f2e6c8'); putShip(1, 6, 6, '#e8b58a');
putShip(1, 5, -10, '#ffd75e'); putShip(-1, 5, 12, '#ffd75e');
putShip(5, 3, -3, '#222222'); putShip(5, 2, -3, '#222222'); putShip(6, 3, -3, '#222222');

// foam around the hull
for (let z = -13; z <= 13; z++) {
  const hw = hullHalfWidth(z);
  if (rnd() < 0.85) putS(-hw - 1, 1, z, '#eef7f3');
  if (rnd() < 0.85) putS( hw + 1, 1, z, '#eef7f3');
}
putS(0, 1, -14, '#eef7f3'); putS(0, 1, 14, '#eef7f3');
for (let z = 14; z <= 20; z++) for (let x = -2; x <= 2; x++) if (rnd() < 0.4) putS(x, 1, z, '#cfeeea');

/* ---------- instanced voxel meshes ---------- */
function buildInstanced(map) {
  const geometry = new THREE.BoxGeometry(0.92, 0.92, 0.92);
  const material = new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0 });
  const mesh = new THREE.InstancedMesh(geometry, material, map.size);
  const dummy = new THREE.Object3D();
  const color = new THREE.Color();
  let i = 0;
  for (const [k, hex] of map.entries()) {
    const [x, y, z] = k.split(',').map(Number);
    dummy.position.set(x, y, z);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    color.set(hex);
    mesh.setColorAt(i, color);
    i++;
  }
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function makeLineSegments(pairs, color = 0x1f1a14) {
  const points = [];
  for (const [[x1, y1, z1], [x2, y2, z2]] of pairs)
    points.push(new THREE.Vector3(x1, y1, z1), new THREE.Vector3(x2, y2, z2));
  return new THREE.LineSegments(
    new THREE.BufferGeometry().setFromPoints(points),
    new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.9 })
  );
}

const staticGroup = new THREE.Group();
staticGroup.add(buildInstanced(staticVoxels));
staticGroup.add(makeLineSegments([
  [[4, 4, 2], [6, 2.5, 2]], [[6, 2.5, 2], [8, 3, 2]],
  [[4, 4, -4], [6, 2.5, -4]], [[6, 2.5, -4], [8, 3, -4]]
]));
scene.add(staticGroup);

const shipGroup = new THREE.Group();
shipGroup.add(buildInstanced(shipVoxels));
shipGroup.add(makeLineSegments([
  [[0, 22, 0], [0, 6, -12]], [[0, 22, 0], [0, 6, 13]],
  [[0, 20, -8], [0, 6, -12]], [[0, 18, 8], [0, 6, 13]],
  [[0, 20, -8], [0, 22, 0]], [[0, 18, 8], [0, 22, 0]],
  [[-5, 14, 0], [-4, 4, 2]], [[5, 14, 0], [4, 4, 2]],
  [[-5, 14, 0], [-4, 4, -2]], [[5, 14, 0], [4, 4, -2]],
  [[-5, 13, -8], [-3, 4, -6]], [[5, 13, -8], [3, 4, -6]],
  [[-4, 12, 8], [-3, 4, 10]], [[4, 12, 8], [3, 4, 10]]
]));
scene.add(shipGroup);

/* ---------- UI ---------- */
const homePos = camera.position.clone();
const homeTarget = controls.target.clone();
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.copy(homePos);
  controls.target.copy(homeTarget);
});
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = 'Auto-rotate: ' + (controls.autoRotate ? 'on' : 'off');
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ---------- animation ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 0.9) * 0.06;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.012;
  shipGroup.rotation.x = Math.cos(t * 0.7) * 0.01;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

