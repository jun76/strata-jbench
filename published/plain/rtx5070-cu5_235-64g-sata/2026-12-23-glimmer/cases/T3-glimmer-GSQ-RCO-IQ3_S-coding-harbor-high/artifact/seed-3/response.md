Paste the following into a single HTML file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Harbor Calling — Voxel Sailing Ship</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #8ecfef;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }
  canvas { display: block; }
  .panel {
    position: fixed; top: 18px; left: 18px; z-index: 10;
    background: rgba(12, 28, 44, .72); color: #fff;
    backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,.25);
    border-radius: 14px; padding: 14px 16px; max-width: 340px;
    box-shadow: 0 10px 30px rgba(0,0,0,.25);
  }
  .panel h1 { margin: 0 0 6px; font-size: 22px; letter-spacing: .3px; }
  .panel p { margin: 0; font-size: 13px; line-height: 1.45; color: #d7e9f5; }
  .panel .meta { margin-top: 8px; font-size: 12px; color: #9fd0ff; }
  .toolbar {
    position: fixed; left: 18px; bottom: 18px; z-index: 10;
    display: flex; gap: 8px; flex-wrap: wrap;
  }
  .toolbar button {
    border: 1px solid rgba(255,255,255,.35); border-radius: 999px;
    background: rgba(12, 28, 44, .72); color: #fff; cursor: pointer;
    padding: 9px 13px; font-size: 13px; backdrop-filter: blur(10px);
  }
  .toolbar button:hover { background: rgba(30, 70, 110, .85); }
  .hint {
    position: fixed; right: 18px; bottom: 18px; z-index: 10;
    color: #fff; font-size: 13px; text-align: right;
    background: rgba(12, 28, 44, .55); padding: 8px 12px;
    border-radius: 999px; backdrop-filter: blur(8px);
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
  <h1>⚓ Harbor Calling</h1>
  <p>A voxel sailing ship arriving at a harbor: pier, lighthouse, cottages,
     trees, buoys and drifting clouds. The ship gently bobs on the water.</p>
  <div class="meta" id="voxelCount">Building voxels…</div>
</div>

<div class="toolbar">
  <button id="resetView">⟲ Reset view</button>
  <button id="toggleRotate">⏸ Auto-rotate: On</button>
  <button id="toggleMotion">⏸ Motion: On</button>
</div>
<div class="hint">Drag to orbit · Scroll to zoom · Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- renderer / scene ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecfef);
scene.fog = new THREE.Fog(0x8ecfef, 65, 150);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(30, 22, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 14;
controls.maxDistance = 95;
controls.maxPolarAngle = Math.PI * 0.48;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.55;

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x6a8a5a, 0.9));
const sun = new THREE.DirectionalLight(0xfff1c4, 1.35);
sun.position.set(28, 38, 18);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45;   sun.shadow.camera.bottom = -45;
sun.shadow.camera.far = 120;
scene.add(sun, sun.target);

/* ---------- palette ---------- */
const C = {
  water:'#2277b8', waterLight:'#3fa8dd', foam:'#eaf7ff',
  sand:'#e6cf94', grass:'#54a84a', grassDark:'#3e8b3a',
  stone:'#8b8b93', stoneDark:'#66666f', path:'#9a9a9a',
  plank:'#c9975a', plankDark:'#9d6e3d', woodDark:'#5e3d22', dark:'#2f3438',
  hull:'#7a4a2a', hullLight:'#96623a', hullDark:'#573626',
  hullBottom:'#3d2b1e', deck:'#c9975a',
  mast:'#8a6238', sail:'#f3ead3', sailEdge:'#dccba6', rigging:'#2e3338',
  cabin:'#f0e6d0', roofRed:'#b84a38', red:'#d43a2f', blue:'#3d7ac8', white:'#f2f2f2',
  lamp:'#ffd94d', window:'#9ed8ff', sun:'#ffd94d', sunBright:'#fff3a0',
  leaf:'#43a94c', leafLight:'#62c65e', trunk:'#7a5230',
  barrel:'#a06a35', barrelDark:'#7a4e24', crate:'#c99a5f',
  cloud:'#ffffff', cloudLight:'#e8f3ff'
};

/* ---------- voxel storage ---------- */
class VoxelMap {
  constructor() { this.map = new Map(); }
  set(x, y, z, color) { this.map.set(`${x},${y},${z}`, { x, y, z, color }); }
  box(x0, y0, z0, x1, y1, z1, color) {
    const xa = Math.min(x0, x1), xb = Math.max(x0, x1);
    const ya = Math.min(y0, y1), yb = Math.max(y0, y1);
    const za = Math.min(z0, z1), zb = Math.max(z0, z1);
    for (let x = xa; x <= xb; x++)
      for (let y = ya; y <= yb; y++)
        for (let z = za; z <= zb; z++) this.set(x, y, z, color);
  }
  line(x0, y0, z0, x1, y1, z1, color) {
    const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0), 1);
    for (let i = 0; i <= steps; i++) {
      this.set(
        Math.round(x0 + (x1 - x0) * i / steps),
        Math.round(y0 + (y1 - y0) * i / steps),
        Math.round(z0 + (z1 - z0) * i / steps), color);
    }
  }
}

function buildHouse(m, cx, cz, w, d, wall, roof) {
  const x0 = cx - Math.floor(w / 2), x1 = x0 + w - 1;
  const z0 = cz - Math.floor(d / 2), z1 = z0 + d - 1;
  m.box(x0, 1, z0, x1, 3, z1, wall);
  m.box(x0 - 1, 4, z0 - 1, x1 + 1, 4, z1 + 1, roof);
  m.box(x0, 5, z0, x1, 5, z1, roof);
  if (w > 3 && d > 3) m.box(x0 + 1, 6, z0 + 1, x1 - 1, 6, z1 - 1, roof);
  m.set(cx, 1, z1, C.woodDark); m.set(cx, 2, z1, C.woodDark);
  if (cx - 1 >= x0) m.set(cx - 1, 2, z1, C.window);
  if (cx + 1 <= x1) m.set(cx + 1, 2, z1, C.lamp);
  m.set(x0, 2, cz, C.window); m.set(x1, 2, cz, C.lamp);
  m.set(x1, 5, z0, C.stone); m.set(x1, 6, z0, C.stone); m.set(x1, 7, z0, C.stone);
}
function buildTree(m, cx, cz) {
  m.set(cx, 1, cz, C.trunk); m.set(cx, 2, cz, C.trunk); m.set(cx, 3, cz, C.trunk);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++)
    m.set(cx + dx, 4, cz + dz, ((dx + dz) % 2 === 0) ? C.leaf : C.leafLight);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++)
    if (!(Math.abs(dx) === 1 && Math.abs(dz) === 1)) m.set(cx + dx, 5, cz + dz, C.leaf);
  m.set(cx, 6, cz, C.leafLight); m.set(cx + 1, 6, cz, C.leaf);
  m.set(cx - 1, 6, cz, C.leaf);  m.set(cx, 6, cz + 1, C.leaf); m.set(cx, 6, cz - 1, C.leaf);
}
function buildBuoy(m, x, z) {
  m.set(x, 1, z, C.red); m.set(x, 2, z, C.white); m.set(x, 3, z, C.red);
}
function buildCrate(m, x, y, z) { m.box(x, y, z, x + 1, y, z + 1, C.crate); }
function buildBarrel(m, x, y, z) {
  m.set(x, y, z, C.barrel); m.set(x, y + 1, z, C.barrelDark);
}

/* ---------- world: water, land, pier, village ---------- */
const world = new VoxelMap();

// Water
for (let x = -11; x <= 34; x++) for (let z = -20; z <= 20; z++) {
  world.set(x, 0, z, ((x + z) % 4 === 0) ? C.waterLight : C.water);
  const inShip = x >= 5 && x <= 26 && z >= -5 && z <= 5;
  const inPier = x >= -11 && x <= 6 && z >= -3 && z <= 3;
  if (((x * 37 + z * 53) % 11 === 0) && !inShip && !inPier) world.set(x, 1, z, C.foam);
}

// Land / shore / path
for (let x = -30; x <= -12; x++) for (let z = -17; z <= 17; z++) {
  let col;
  if (z >= -1 && z <= 1 && x >= -27) col = C.path;
  else if (x >= -14) col = ((x + z) % 3 === 0) ? '#d9bd7e' : C.sand;
  else col = ((x * 3 + z) % 4 === 0) ? C.grassDark : C.grass;
  world.set(x, 0, z, col);
}
// Lighthouse hill plateau
for (let x = -24; x <= -18; x++) for (let z = -14; z <= -9; z++)
  world.set(x, 1, z, ((x + z) % 2 === 0) ? C.grassDark : C.grass);

// Voxel sun + birds
world.box(37, 26, -21, 39, 28, -19, C.sun);
world.set(38, 27, -19, C.sunBright);
[[8, 18, -9], [12, 19, -12], [-4, 17, 12]].forEach(([x, y, z]) => {
  world.set(x, y, z, C.dark); world.set(x + 1, y + 1, z, C.dark); world.set(x - 1, y + 1, z, C.dark);
});

// Pier foam, then deck
for (let x = -11; x <= 6; x++) for (let z = -3; z <= 3; z++)
  if (z === -3 || z === 3 || x === -11 || x === 6) world.set(x, 1, z, C.foam);
for (let x = -11; x <= 6; x++) for (let z = -2; z <= 2; z++)
  world.set(x, 1, z, (z === -2 || z === 2) ? C.plankDark : ((x % 2 === 0) ? C.plank : C.plankDark));
for (const x of [-10, -6, -2, 2, 6]) for (const z of [-2, 2]) world.set(x, 0, z, C.woodDark);
for (const [x, z] of [[-9, -2], [-9, 2], [5, -2], [5, 2]]) {
  world.set(x, 2, z, C.woodDark); world.set(x, 3, z, C.lamp); world.set(x, 4, z, C.woodDark);
}
buildCrate(world, -4, 2, -1); buildCrate(world, 2, 2, 0); buildCrate(world, -8, 2, 1);
buildBarrel(world, -5, 2, -2); buildBarrel(world, 4, 2, -1);

// Small rowboat
for (let x = -9; x <= -5; x++) for (const z of [7, 8]) world.set(x, 1, z, C.hullDark);
world.set(-9, 2, 7, C.plank); world.set(-9, 2, 8, C.plank);
world.set(-5, 2, 7, C.plank); world.set(-5, 2, 8, C.plank);
world.set(-7, 2, 7, C.plank); world.set(-7, 2, 8, C.plank);

// Foam ring around the ship's berth (keeps pier deck intact)
for (let x = 6; x <= 26; x++) for (let z = -5; z <= 5; z++) {
  if (x === 6 && z >= -2 && z <= 2) continue;
  if (x === 6 || x === 26 || z === -5 || z === 5) world.set(x, 1, z, C.foam);
}

// Lighthouse
for (let y = 2; y <= 10; y++) {
  const r2 = y <= 4 ? 5 : y <= 7 ? 4 : 2.5;
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) {
    if (dx * dx + dz * dz > r2) continue;
    world.set(-21 + dx, y, -11 + dz, (y === 5 || y === 8) ? C.red : (y === 2 ? C.stone : C.white));
  }
}
world.box(-22, 11, -12, -20, 11, -10, C.dark);
world.set(-21, 11, -11, C.lamp);
world.box(-22, 12, -12, -20, 12, -10, C.red);
world.set(-21, 13, -11, C.red);
world.set(-21, 2, -9, C.woodDark); world.set(-21, 3, -9, C.woodDark);
world.set(-21, 4, -9, C.window);   world.set(-21, 6, -9, C.lamp);

// Houses + trees
buildHouse(world, -21, 6, 6, 5, '#efe3c8', '#b84a38');
buildHouse(world, -15, -6, 5, 4, '#d9e8d0', '#5a7ab8');
buildHouse(world, -27, -3, 4, 4, '#e8d8b0', '#8a5a3a');
[[-13, 12], [-26, 11], [-19, 14], [-28, -12], [-13, -13], [-25, 3], [-14, 10]]
  .forEach(([x, z]) => buildTree(world, x, z));

// Buoys, rocks and a small eastern island
buildBuoy(world, 0, 10); buildBuoy(world, 14, 11);
buildBuoy(world, 26, -9); buildBuoy(world, -4, -11); buildBuoy(world, 8, -12);
world.box(-2, 1, -9, -1, 1, -9, C.stone);
world.set(12, 1, -14, C.stone); world.set(13, 1, -14, C.stoneDark);
world.box(24, 1, 12, 25, 1, 12, C.stone);
for (let x = 29; x <= 33; x++) for (let z = -3; z <= 3; z++) world.set(x, 0, z, C.sand);
for (let x = 30; x <= 32; x++) for (let z = -2; z <= 2; z++) world.set(x, 1, z, C.grass);
for (let y = 2; y <= 4; y++) world.set(31, y, 0, C.trunk);
world.set(31, 5, 0, C.leaf); world.set(30, 5, 0, C.leafLight);
world.set(32, 5, 0, C.leafLight); world.set(31, 5, -1, C.leaf); world.set(31, 5, 1, C.leaf);
world.set(31, 6, 0, C.leafLight);

/* ---------- ship (local coords; group placed at x=16) ---------- */
const ship = new VoxelMap();

for (let x = -9; x <= 9; x++) {
  const hw = x === -9 ? 1 : x === -8 ? 2 : x <= 6 ? 3 : x === 7 ? 2 : x === 8 ? 1 : 0;
  for (let z = -hw; z <= hw; z++) {
    ship.set(x, 1, z, C.hullBottom);
    ship.set(x, 2, z, Math.abs(z) === hw ? ((x % 2 === 0) ? C.hull : C.hullLight) : C.hullDark);
    ship.set(x, 3, z, Math.abs(z) === hw ? C.hullDark : C.deck);
  }
}
// Stern cabin + forecastle
ship.box(-9, 4, -2, -5, 5, 2, C.cabin);
ship.box(-9, 6, -3, -5, 6, 3, C.roofRed);
for (const x of [-8, -6]) { ship.set(x, 4, 2, C.lamp); ship.set(x, 4, -2, C.lamp); ship.set(x, 5, 2, C.window); }
ship.set(-8, 7, 0, C.stone); ship.set(-8, 8, 0, C.stone);
ship.box(5, 4, -1, 8, 5, 1, C.plank);
ship.box(5, 6, -2, 8, 6, 2, C.roofRed);
ship.set(7, 4, 1, C.lamp); ship.set(7, 4, -1, C.lamp);
// Rails, deck cargo, lantern, anchor
for (let x = -7; x <= 7; x += 2) { ship.set(x, 4, 3, C.dark); ship.set(x, 4, -3, C.dark); }
buildBarrel(ship, -2, 4, 2); buildCrate(ship, 1, 4, -2);
ship.set(-1, 4, 3, C.dark); ship.set(-1, 5, 3, C.lamp);
ship.set(8, 3, 3, C.dark); ship.set(8, 2, 4, C.dark);

// Masts, yards and sails
for (let y = 4; y <= 16; y++) ship.set(-4, y, 0, C.mast);
for (let y = 4; y <= 14; y++) ship.set(4, y, 0, C.mast);
ship.box(-4, 13, -5, -4, 13, 5, C.woodDark);
ship.box(-4, 6, -4, -4, 6, 4, C.woodDark);
ship.box(-4, 15, -3, -4, 15, 3, C.woodDark);
ship.box(4, 12, -4, 4, 12, 4, C.woodDark);
ship.box(4, 5, -3, 4, 5, 3, C.woodDark);

function sail(x, y0, y1, half) {
  for (let y = y0; y <= y1; y++) for (let z = -half; z <= half; z++) {
    if (y === y0 && Math.abs(z) === half) continue;
    ship.set(x, y, z, (y % 3 === 0 || Math.abs(z) === half) ? C.sailEdge : C.sail);
  }
}
sail(-4, 7, 12, 4);   // main sail
sail(4, 6, 11, 3);    // fore sail
sail(-4, 14, 14, 2);  // top sail

ship.line(9, 3, 0, 12, 6, 0, C.woodDark); // bowsprit
ship.line(-4, 16, 0, 4, 14, 0, C.rigging);
ship.line(-4, 16, 0, 9, 4, 0, C.rigging);
ship.line(-4, 16, 0, -9, 4, 0, C.rigging);
ship.line(4, 14, 0, 9, 4, 0, C.rigging);
ship.line(4, 14, 0, -9, 4, 0, C.rigging);
ship.line(-4, 13, -5, -4, 4, -3, C.rigging);
ship.line(-4, 13, 5, -4, 4, 3, C.rigging);
ship.line(4, 12, -4, 4, 4, -3, C.rigging);
ship.line(4, 12, 4, 4, 4, 3, C.rigging);
// Flags
ship.set(-4, 16, 1, C.red); ship.set(-4, 16, 2, C.red); ship.set(-4, 17, 1, C.red);
ship.set(4, 14, 1, C.blue); ship.set(4, 14, 2, C.blue);

/* ---------- clouds ---------- */
const clouds = new VoxelMap();
for (const [cx, cy, cz, w, d] of [
  [-20, 23, -10, 5, 3], [5, 24, 8, 6, 4], [20, 23, -6, 5, 3],
  [-5, 25, 14, 4, 3], [28, 24, 10, 5, 3], [-12, 24, -16, 4, 3]
]) {
  clouds.box(cx, cy, cz, cx + w - 1, cy, cz + d - 1, C.cloud);
  for (let x = cx; x <= cx + w - 1; x++) for (let z = cz; z <= cz + d - 1; z++)
    if ((x + z) % 3 === 0) clouds.set(x, cy + 1, z, C.cloudLight);
}

/* ---------- build InstancedMeshes ---------- */
function makeVoxelMesh(map) {
  const entries = Array.from(map.map.values());
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0.0 }),
    entries.length
  );
  const dummy = new THREE.Object3D();
  const color = new THREE.Color();
  entries.forEach((e, i) => {
    dummy.position.set(e.x, e.y, e.z);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(1, 1, 1);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, color.set(e.color));
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

scene.add(makeVoxelMesh(world));

const shipGroup = new THREE.Group();
shipGroup.position.set(16, 0, 0);
shipGroup.add(makeVoxelMesh(ship));
scene.add(shipGroup);

const cloudsMesh = makeVoxelMesh(clouds);
scene.add(cloudsMesh);

document.getElementById('voxelCount').textContent =
  `${(world.map.size + ship.map.size + clouds.map.size).toLocaleString()} voxels · Three.js · drag to explore`;

/* ---------- UI ---------- */
let motion = true;
const resetBtn = document.getElementById('resetView');
const rotateBtn = document.getElementById('toggleRotate');
const motionBtn = document.getElementById('toggleMotion');

resetBtn.addEventListener('click', () => {
  camera.position.set(30, 22, 34);
  controls.target.set(0, 4, 0);
  controls.update();
});
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = `⏸ Auto-rotate: ${controls.autoRotate ? 'On' : 'Off'}`;
});
motionBtn.addEventListener('click', () => {
  motion = !motion;
  motionBtn.textContent = `⏸ Motion: ${motion ? 'On' : 'Off'}`;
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
  if (motion) {
    shipGroup.position.y = Math.sin(t * 0.9) * 0.18;
    shipGroup.rotation.z = Math.sin(t * 0.9) * 0.012;
    shipGroup.rotation.x = Math.sin(t * 0.7 + 1) * 0.01;
    cloudsMesh.position.x = Math.sin(t * 0.1) * 4;
    cloudsMesh.position.y = Math.sin(t * 0.25) * 0.3;
  } else {
    shipGroup.position.y = 0;
    shipGroup.rotation.set(0, 0, 0);
    cloudsMesh.position.set(0, 0, 0);
  }
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

