Paste this into a single `.html` file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Scene</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background: #8ecfe8; font-family: Arial, Helvetica, sans-serif; }
  #app { position: absolute; inset: 0; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 18px; left: 18px; z-index: 10;
    background: rgba(255,255,255,0.82); backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.7); border-radius: 14px;
    padding: 16px 18px; max-width: 360px; box-shadow: 0 10px 30px rgba(0,0,0,0.15);
  }
  .panel h1 { margin: 0 0 6px; font-size: 22px; line-height: 1.15; color: #17364d; }
  .panel p { margin: 0; color: #4a6575; font-size: 13px; line-height: 1.5; }
  .panel .meta { margin-top: 10px; display: flex; gap: 8px; flex-wrap: wrap; }
  .chip { background: #e6f3fb; border: 1px solid #c8e3f2; color: #23506a; border-radius: 999px; padding: 5px 10px; font-size: 12px; }
  #reset {
    position: absolute; top: 18px; right: 18px; z-index: 10;
    border: 0; border-radius: 999px; padding: 10px 16px; cursor: pointer;
    background: #1d5f8a; color: white; font-weight: 700; font-size: 13px;
    box-shadow: 0 8px 22px rgba(0,0,0,0.2);
  }
  #reset:hover { background: #2a6fae; }
  .hint {
    position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%); z-index: 10;
    background: rgba(20,45,65,0.78); color: white; padding: 9px 16px; border-radius: 999px;
    font-size: 13px; white-space: nowrap; box-shadow: 0 8px 22px rgba(0,0,0,0.2);
  }
  @media (max-width: 600px) {
    .panel { max-width: calc(100vw - 36px); padding: 12px 14px; }
    .panel h1 { font-size: 19px; }
    #reset { top: auto; bottom: 58px; right: 14px; }
    .hint { font-size: 12px; }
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
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>A hand-built voxel harbour: a three-masted sailing ship bobbing beside a quay, with houses, a warehouse, lighthouse, crane, market stall and trees.</p>
  <div class="meta">
    <span class="chip">Voxels: <strong id="count">—</strong></span>
    <span class="chip">Drag to orbit</span>
    <span class="chip">Scroll to zoom</span>
  </div>
</div>

<button id="reset">Reset view</button>
<div class="hint">Mouse: drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / Scene ----------
const container = document.getElementById('app');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecfe8);
scene.fog = new THREE.Fog(0x8ecfe8, 65, 115);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(20, 15, 20);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 60;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.55;
controls.addEventListener('start', () => { controls.autoRotate = false; });

// ---------- Lights ----------
scene.add(new THREE.HemisphereLight(0xbfe8ff, 0x7a6a4a, 0.95));

const sun = new THREE.DirectionalLight(0xfff2d0, 1.35);
sun.position.set(22, 32, 14);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -32; sun.shadow.camera.right = 32;
sun.shadow.camera.top = 32; sun.shadow.camera.bottom = -32;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 90;
sun.shadow.bias = -0.0005;
scene.add(sun);

// ---------- Voxel helpers ----------
function add(list, x, y, z, c) { list.push({ x, y, z, c }); }

function makeVoxelGroup(voxels) {
  const seen = new Set();
  const unique = voxels.filter(v => {
    const k = `${v.x},${v.y},${v.z}`;
    if (seen.has(k)) return false;
    seen.add(k); return true;
  });

  const byColor = new Map();
  for (const v of unique) {
    if (!byColor.has(v.c)) byColor.set(v.c, []);
    byColor.get(v.c).push(v);
  }

  const group = new THREE.Group();
  const geo = new THREE.BoxGeometry(1, 1, 1);

  for (const [color, items] of byColor.entries()) {
    const mat = new THREE.MeshStandardMaterial({
      color, roughness: 0.85, metalness: 0.05
    });
    const inst = new THREE.InstancedMesh(geo, mat, items.length);
    items.forEach((v, i) => {
      const m = new THREE.Matrix4().makeTranslation(v.x, v.y, v.z);
      inst.setMatrixAt(i, m);
    });
    inst.instanceMatrix.needsUpdate = true;
    inst.castShadow = true;
    inst.receiveShadow = true;
    group.add(inst);
  }
  return group;
}

function hashPick(x, z, values) {
  return values[Math.abs((x * 37 + z * 17) % values.length)];
}

// ---------- WATER ----------
const water = [];
const blues = ['#2e7fbf', '#357fb8', '#2b6fae', '#3a8ec6'];
for (let x = -24; x <= 24; x++) {
  for (let z = -11; z <= 24; z++) {
    add(water, x, -1, z, '#245a8a');
    add(water, x, 0, z, hashPick(x, z, blues));
    if (Math.abs((x * 31 + z * 17) % 17) === 0) add(water, x, 1, z, '#eaf7ff');
  }
}
// Foam around the ship
for (let x = -10; x <= 10; x += 2) {
  add(water, x, 1, -3, '#eaf7ff');
  add(water, x + 1, 1, 3, '#eaf7ff');
}
// Buoys
add(water, 12, 1, 5, '#c93a3a'); add(water, 12, 2, 5, '#f5f0e6');
add(water, -13, 1, 6, '#c93a3a'); add(water, -13, 2, 6, '#f5f0e6');

// ---------- LAND / HARBOR ----------
const land = [];
for (let x = -22; x <= 22; x++) {
  for (let z = -28; z <= -12; z++) {
    add(land, x, 0, z, '#7a5a35');
    if (z === -12) add(land, x, 1, z, '#e0cfa0');
    else add(land, x, 1, z, hashPick(x, z, ['#58a845', '#4e9e42', '#6ab554', '#549a44']));
  }
}
// Hills behind the town
for (let x = -22; x <= 22; x++) {
  add(land, x, 1, -29, '#6a9a4e');
  if (x % 3 !== 0) add(land, x, 2, -29, '#5f8a4a');
  add(land, x, 1, -30, '#5f8a4a');
  if (x % 5 === 0) add(land, x, 2, -30, '#6a8a5a');
  if (x % 7 === 0) add(land, x, 3, -30, '#7a9a60');
}

// Main dock + east pier
for (let x = -5; x <= 5; x++) {
  for (let z = -11; z <= -7; z++) {
    add(land, x, 0, z, '#5d3a1e');
    add(land, x, 1, z, (x + z) % 2 === 0 ? '#9c6b3a' : '#8a5f33');
  }
}
for (let x = 10; x <= 14; x++) {
  for (let z = -11; z <= -8; z++) {
    add(land, x, 0, z, '#5d3a1e');
    add(land, x, 1, z, (x + z) % 2 === 0 ? '#9c6b3a' : '#8a5f33');
  }
}
// Dock posts / bollards
[[-5,-7],[5,-7],[-5,-11],[5,-11],[10,-11],[14,-11],[10,-8],[14,-8]].forEach(([x,z]) => {
  add(land, x, 2, z, '#5d3a1e');
});
add(land, -4, 2, -8, '#2b2b2e'); add(land, 4, 2, -8, '#2b2b2e');
add(land, 12, 2, -9, '#2b2b2e');

// Fence along the shore (gaps at the piers)
for (let x = -20; x <= 20; x += 2) {
  if (x >= -5 && x <= 5) continue;
  if (x >= 10 && x <= 14) continue;
  add(land, x, 2, -12, '#e8e0d0');
}

// ---------- Houses ----------
function addHouse(list, x0, z0, w, d, wall, roof) {
  const frontZ = z0 + d - 1;
  const midX = x0 + Math.floor(w / 2);
  for (let x = x0; x < x0 + w; x++) {
    for (let z = z0; z < z0 + d; z++) {
      const perim = (x === x0 || x === x0 + w - 1 || z === z0 || z === frontZ);
      if (!perim) continue;
      // y = 2
      if (x === midX && z === frontZ) add(list, x, 2, z, '#6b4226');
      else add(list, x, 2, z, wall);
      // y = 3
      if (z === frontZ && (x === x0 + 1 || x === x0 + w - 2)) add(list, x, 3, z, '#2f6fae');
      else add(list, x, 3, z, wall);
    }
  }
  for (let x = x0; x < x0 + w; x++)
    for (let z = z0; z < z0 + d; z++) add(list, x, 4, z, roof);
  for (let x = x0; x < x0 + w; x++) {
    add(list, x, 5, z0 + 1, roof);
    add(list, x, 5, z0 + 2, roof);
  }
  add(list, x0 + 1, 5, z0, '#8a8f96');
  add(list, x0 + 1, 6, z0, '#8a8f96');
}

function addWarehouse(list, x0, z0, w, d, wall, roof) {
  const frontZ = z0 + d - 1;
  const midX = x0 + Math.floor(w / 2);
  for (let x = x0; x < x0 + w; x++) {
    for (let z = z0; z < z0 + d; z++) {
      const perim = (x === x0 || x === x0 + w - 1 || z === z0 || z === frontZ);
      if (!perim) continue;
      const door = (x === midX || x === midX + 1) && z === frontZ;
      if (door) { add(list, x, 2, z, '#5d3a1e'); add(list, x, 3, z, '#5d3a1e'); }
      else {
        add(list, x, 2, z, wall);
        if (z === frontZ && (x === x0 + 1 || x === x0 + w - 2)) add(list, x, 3, z, '#2f6fae');
        else add(list, x, 3, z, wall);
      }
      add(list, x, 4, z, wall);
    }
  }
  for (let x = x0; x < x0 + w; x++)
    for (let z = z0; z < z0 + d; z++) add(list, x, 5, z, roof);
  for (let x = x0; x < x0 + w; x++) {
    add(list, x, 6, z0 + 1, roof);
    add(list, x, 6, z0 + 2, roof);
  }
  add(list, x0 + 2, 5, z0, '#8a8f96'); add(list, x0 + 2, 6, z0, '#8a8f96');
}

addHouse(land, -19, -26, 4, 4, '#f2e2c8', '#a63c30');
addHouse(land, -8, -26, 4, 4, '#bcd8e8', '#7a4a26');
addHouse(land, 2, -21, 4, 4, '#f2d86a', '#c93a3a');
addHouse(land, 11, -26, 4, 4, '#f0c9a8', '#3a6a8a');
addHouse(land, 18, -26, 4, 4, '#e8e8e0', '#6a8a4a');
addWarehouse(land, -16, -21, 7, 4, '#c19a5a', '#8a3a2c');

// ---------- Lighthouse ----------
for (let x = 15; x <= 19; x++)
  for (let z = -16; z <= -12; z++) add(land, x, 2, z, hashPick(x, z, ['#8a8f96', '#767d85']));
for (let y = 3; y <= 7; y++) {
  if (y === 4) add(land, 17, y, -14, '#2f6fae');
  else if (y === 5) add(land, 17, y, -14, '#c93a3a');
  else add(land, 17, y, -14, '#f5f0e6');
}
add(land, 17, 8, -14, '#a63c30');
add(land, 17, 8, -13, '#2b2b2e'); add(land, 17, 8, -15, '#2b2b2e');
add(land, 17, 9, -14, '#e8c85a');
add(land, 17, 10, -14, '#5d3a1e');
add(land, 17, 10, -13, '#c93a3a'); add(land, 17, 10, -12, '#c93a3a');

// ---------- Trees ----------
function tree(x, z) {
  add(land, x, 2, z, '#6b4423'); add(land, x, 3, z, '#6b4423');
  for (let dx = -1; dx <= 1; dx++)
    for (let dz = -1; dz <= 1; dz++)
      add(land, x + dx, 4, z + dz, hashPick(x + dx, z + dz, ['#3f8a3a', '#4f9a44', '#5aa845']));
  for (let dx = -1; dx <= 1; dx++)
    for (let dz = -1; dz <= 1; dz++) {
      if (Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;
      add(land, x + dx, 5, z + dz, '#3f8a3a');
    }
  add(land, x, 6, z, '#2f7a35');
}
tree(-20, -19); tree(-2, -19); tree(7, -19); tree(13, -20); tree(20, -20); tree(-13, -15); tree(0, -24);

// ---------- Crane ----------
add(land, 7, 2, -10, '#6b4423'); add(land, 8, 2, -10, '#6b4423');
for (let i = 0; i <= 3; i++) add(land, 7 + i, 3 + i, -10, '#6b4423');
add(land, 10, 5, -10, '#2b2b2e'); add(land, 10, 4, -10, '#2b2b2e'); add(land, 10, 3, -10, '#2b2b2e');
add(land, 10, 2, -10, '#b58a4e');

// ---------- Market stall ----------
add(land, -3, 2, -9, '#6b4423'); add(land, -3, 3, -9, '#6b4423');
add(land, -1, 2, -9, '#6b4423'); add(land, -1, 3, -9, '#6b4423');
for (let x = -3; x <= -1; x++)
  for (let z = -9; z <= -8; z++) add(land, x, 4, z, x % 2 === 0 ? '#c93a3a' : '#f5f0e6');
add(land, -2, 2, -9, '#9c6b3a');
add(land, -2, 3, -9, '#e67a28');
add(land, -2, 3, -8, '#5aa845');

// ---------- Dock cargo ----------
add(land, -4, 2, -10, '#7a4a26'); add(land, -3, 2, -10, '#b58a4e'); add(land, -3, 3, -10, '#a67c3f');
add(land, 3, 2, -10, '#8a5a30'); add(land, 3, 2, -9, '#b58a4e'); add(land, 4, 2, -9, '#7a4a26');
add(land, 12, 2, -10, '#b58a4e'); add(land, 13, 2, -10, '#7a4a26'); add(land, 13, 3, -10, '#a67c3f');

// ---------- Small boat ----------
for (let x = 8; x <= 10; x++) { add(land, x, 1, -4, '#8a3a2c'); add(land, x, 1, -3, '#8a3a2c'); }
add(land, 11, 1, -3, '#8a3a2c');
add(land, 9, 2, -4, '#f5f0e6');
add(land, 9, 3, -4, '#6b4423'); add(land, 9, 4, -4, '#6b4423');
add(land, 9, 3, -3, '#fbfbf5');

// ---------- THE SHIP ----------
const ship = [];
const hullRed = '#8a3a2c', hullDark = '#6b2f24', deckWood = '#cfa873', trimWhite = '#f2ece0';
const mastWood = '#6b4423', sailWhite = '#fbfbf5', sailShade = '#dfe8e0';

// Hull
for (let x = -8; x <= 6; x++) {
  for (let z = -2; z <= 2; z++) {
    add(ship, x, 1, z, hullRed);
    if (Math.abs(z) === 2 || x === -8) {
      add(ship, x, 2, z, (Math.abs(z) === 2 && x % 2 === 0) ? '#f5f0e6' : hullRed);
    }
    if (Math.abs(z) === 2) add(ship, x, 3, z, trimWhite);
    else add(ship, x, 3, z, deckWood);
  }
}
// Bow
for (let z = -1; z <= 1; z++) {
  add(ship, 7, 1, z, hullRed); add(ship, 7, 2, z, hullRed);
  add(ship, 7, 3, z, Math.abs(z) === 1 ? trimWhite : deckWood);
}
add(ship, 8, 1, 0, hullRed); add(ship, 8, 2, 0, hullRed); add(ship, 8, 3, 0, deckWood);
add(ship, 9, 1, 0, hullRed); add(ship, 9, 2, 0, hullDark);
// Stern
for (let z = -1; z <= 1; z++) {
  add(ship, -9, 1, z, hullRed); add(ship, -9, 2, z, hullRed);
  add(ship, -9, 3, z, Math.abs(z) === 1 ? trimWhite : deckWood);
}

// Stern cabin
for (let x = -8; x <= -6; x++) {
  for (let z = -1; z <= 1; z++) {
    if (x === -7 && Math.abs(z) === 1) add(ship, x, 4, z, '#2f6fae');
    else add(ship, x, 4, z, '#f5f0e6');
    if (Math.abs(z) === 1 || x === -8 || x === -6) add(ship, x, 5, z, '#f5f0e6');
  }
  for (let z = -1; z <= 1; z++) add(ship, x, 6, z, '#a63c30');
}
add(ship, -8, 7, 0, '#8a8f96');
// Forecastle cabin
for (let z = -1; z <= 1; z++) { add(ship, 6, 4, z, '#f5f0e6'); add(ship, 6, 5, z, '#7a4a26'); }

// Masts, yards, flags
const masts = [{ x: 0, top: 15 }, { x: 5, top: 13 }, { x: -5, top: 12 }];
for (const m of masts) {
  for (let y = 4; y <= m.top; y++) add(ship, m.x, y, 0, mastWood);
  add(ship, m.x, m.top + 1, 0, mastWood);
  add(ship, m.x, m.top + 1, 1, '#c93a3a');
  add(ship, m.x, m.top + 1, 2, '#c93a3a');
}
function yard(x, y, half) {
  for (let z = -half; z <= half; z++) if (z !== 0) add(ship, x, y, z, mastWood);
}
yard(0, 12, 3); yard(0, 6, 3);
yard(5, 10, 2); yard(5, 5, 2);
yard(-5, 10, 2); yard(-5, 5, 2);

// Sails (offset 1 in x from their masts)
for (let y = 7; y <= 11; y++)
  for (let z = -3; z <= 3; z++) add(ship, 1, y, z, ((z + y) % 3 === 0) ? sailShade : sailWhite);
for (let y = 6; y <= 9; y++)
  for (let z = -2; z <= 2; z++) add(ship, 6, y, z, ((z + y) % 3 === 0) ? sailShade : sailWhite);
for (let y = 6; y <= 9; y++)
  for (let z = -2; z <= 2; z++) add(ship, -4, y, z, ((z + y) % 3 === 0) ? sailShade : sailWhite);

// Triangular jib sail (fore mast -> bow)
for (let x = 7; x <= 9; x++) {
  const topY = 12 - (x - 5) * 2;
  for (let y = 4; y <= topY; y++) add(ship, x, y, 1, sailWhite);
}
// Spanker (mizzen -> stern)
for (let x = -6; x <= -8; x++) {
  const topY = 11 + (x + 5) * 2;
  for (let y = 5; y <= topY; y++) add(ship, x, y, -1, sailWhite);
}

// Deck details
add(ship, -3, 4, 1, '#7a4a26'); add(ship, -3, 4, -1, '#8a5a30');
add(ship, -2, 4, -1, '#b58a4e'); add(ship, -2, 5, -1, '#a67c3f');
add(ship, 2, 4, 1, '#b58a4e');
[-4, -2, 2, 4].forEach(x => add(ship, x, 4, 2, '#26262a'));
add(ship, -9, 4, 0, '#e8c85a'); add(ship, -9, 5, 0, '#c93a3a');

// ---------- CLOUDS & BIRDS ----------
const clouds = [];
function cloud(cx, cy, cz) {
  for (let dx = -2; dx <= 2; dx++)
    for (let dz = -1; dz <= 1; dz++) add(clouds, cx + dx, cy, cz + dz, '#e8f4f8');
  for (let dx = -1; dx <= 1; dx++)
    for (let dz = -1; dz <= 1; dz++) add(clouds, cx + dx, cy + 1, cz + dz, '#ffffff');
}
cloud(-14, 18, -8); cloud(10, 19, -12); cloud(18, 18, 6); cloud(-6, 20, 12); cloud(0, 19, 20);
add(clouds, -8, 16, -2, '#2b2b2e'); add(clouds, -7, 17, -2, '#2b2b2e'); add(clouds, -6, 16, -2, '#2b2b2e');
add(clouds, 6, 17, 4, '#2b2b2e'); add(clouds, 7, 18, 4, '#2b2b2e'); add(clouds, 8, 17, 4, '#2b2b2e');

// ---------- Build groups ----------
const waterGroup = makeVoxelGroup(water);
const landGroup = makeVoxelGroup(land);
const shipGroup = makeVoxelGroup(ship);
const cloudGroup = makeVoxelGroup(clouds);
scene.add(waterGroup, landGroup, shipGroup, cloudGroup);

document.getElementById('count').textContent =
  (water.length + land.length + ship.length + clouds.length).toLocaleString();

// Rigging lines for the ship
const rigPts = [
  [0,15,0, 9,3,0], [0,15,0, -9,4,0], [5,13,0, 9,3,0],
  [5,13,0, 0,15,0], [-5,12,0, -9,4,0], [-5,12,0, 0,15,0],
  [5,13,0, -5,12,0], [0,15,0, 5,13,0], [0,15,0, -5,12,0]
];
const rigGeo = new THREE.BufferGeometry();
const rigArr = [];
for (let i = 0; i < rigPts.length; i += 6) rigArr.push(...rigPts.slice(i, i + 6));
rigGeo.setAttribute('position', new THREE.Float32BufferAttribute(rigArr, 3));
shipGroup.add(new THREE.LineSegments(rigGeo, new THREE.LineBasicMaterial({ color: 0x3a3a3a, transparent: true, opacity: 0.85 })));

// Lighthouse light glow
const glow = new THREE.Mesh(
  new THREE.SphereGeometry(0.38, 16, 16),
  new THREE.MeshBasicMaterial({ color: 0xffdf6a, transparent: true, opacity: 0.9 })
);
glow.position.set(17, 9.5, -14);
scene.add(glow);

// ---------- Interaction ----------
document.getElementById('reset').addEventListener('click', () => {
  camera.position.set(20, 15, 20);
  controls.target.set(0, 4, -2);
  controls.autoRotate = true;
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  shipGroup.position.y = Math.sin(t * 0.9) * 0.08;
  shipGroup.rotation.x = Math.sin(t * 0.7) * 0.012;
  shipGroup.rotation.z = Math.sin(t * 0.9 + 0.5) * 0.01;

  cloudGroup.position.x = Math.sin(t * 0.15) * 1.2;
  cloudGroup.position.y = Math.sin(t * 0.3) * 0.2;

  const pulse = 1 + Math.sin(t * 3) * 0.18;
  glow.scale.set(pulse, pulse, pulse);
  glow.material.opacity = 0.75 + Math.sin(t * 3) * 0.2;

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

