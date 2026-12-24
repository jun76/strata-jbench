Paste the following into a single HTML file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; overflow: hidden; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: #9fd6ef; }
  canvas { display: block; }
  .hud {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,.82); border: 1px solid rgba(255,255,255,.6);
    backdrop-filter: blur(8px); border-radius: 14px; padding: 14px 16px;
    color: #17364a; max-width: 340px; pointer-events: none;
  }
  .hud h1 { margin: 0; font-size: 24px; letter-spacing: .3px; }
  .hud p { margin: 6px 0 0; font-size: 13px; line-height: 1.5; color: #3a5a6d; }
  .panel {
    position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%); z-index: 10;
    display: flex; gap: 8px; background: rgba(255,255,255,.85);
    border: 1px solid rgba(255,255,255,.6); border-radius: 999px; padding: 8px;
    backdrop-filter: blur(8px);
  }
  .panel button {
    border: 0; border-radius: 999px; padding: 8px 14px; cursor: pointer;
    background: #17364a; color: white; font-weight: 600; font-size: 13px;
  }
  .panel button:hover { background: #245b7a; }
  .panel button.active { background: #c9382e; }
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

<div class="hud">
  <h1>⚓ The Harbor Arrival</h1>
  <p>A voxel sailing ship anchored at a stone quay, with houses, a lighthouse, trees, piers, buoys and drifting clouds.<br>
  <b>Drag</b> to orbit · <b>Scroll</b> to zoom · <b>Right-drag</b> to pan.<br>
  <span id="voxelCount"></span></p>
</div>

<div class="panel">
  <button data-view="reset">Reset</button>
  <button data-view="ship">Ship</button>
  <button data-view="harbor">Harbor</button>
  <button data-view="lighthouse">Lighthouse</button>
  <button data-view="top">Top</button>
  <button id="toggleRotate">Auto-rotate</button>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const PAL = {
  waterDeep: 0x2a7ea3, waterLight: 0x55b6d8, foam: 0xf4fbfb,
  sand: 0xeed29b, stone: 0x8c8c8c, stoneDark: 0x6e6e6e, stoneLight: 0xa3a3a3,
  grass: 0x4fa24a, grassDark: 0x3d843c, leaf: 0x2f7f35, leafLight: 0x5fb74e,
  trunk: 0x5a3a24, woodDark: 0x6a452c, wood: 0x8f653f, woodLight: 0xc19a6b,
  deck: 0xd1ac78, hull: 0x232323, mast: 0x3a2a1c,
  sail: 0xf6f1e6, sailShade: 0xd8cdbd, red: 0xc9382e, brick: 0xb04938,
  cream: 0xf1e6c8, white: 0xf2f2f2, roof: 0xa94a38, roofBrown: 0x7a4a33,
  window: 0x234a6b, gold: 0xe0a93f, black: 0x1f1f1f, blueFlag: 0x2e6db0, yellow: 0xf2c94d
};

const hash = (x, z) => {
  const n = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453;
  return n - Math.floor(n);
};
const add = (arr, x, y, z, c) => arr.push([x, y, z, c]);

function makeVoxelGroup(voxels) {
  const byKey = new Map();
  for (const [x, y, z, c] of voxels) byKey.set(`${x},${y},${z}`, c); // last wins, no duplicate cubes
  const byColor = new Map();
  for (const [key, c] of byKey) {
    const [x, y, z] = key.split(',').map(Number);
    if (!byColor.has(c)) byColor.set(c, []);
    byColor.get(c).push([x, y, z]);
  }
  const group = new THREE.Group();
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const dummy = new THREE.Object3D();
  for (const [color, positions] of byColor) {
    const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.85, metalness: 0.02 });
    const mesh = new THREE.InstancedMesh(geo, mat, positions.length);
    positions.forEach((p, i) => {
      dummy.position.set(p[0], p[1], p[2]);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  }
  return group;
}

function makeTree(arr, x, z) {
  for (let y = 1; y <= 3; y++) add(arr, x, y, z, PAL.trunk);
  for (let y = 4; y <= 6; y++) {
    const r = y === 6 ? 1 : 2;
    for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) {
      if (dx * dx + dz * dz <= r * r)
        add(arr, x + dx, y, z + dz, hash(x + dx, z + dz + y) < 0.45 ? PAL.leafLight : PAL.leaf);
    }
  }
}

function makeHouse(arr, x0, z0, w, d, wall, roofColor, h) {
  for (let x = x0; x < x0 + w; x++) for (let z = z0; z < z0 + d; z++) for (let y = 1; y <= h; y++) {
    let c = wall;
    if (z === z0 && y === 2 && ((x - x0) % 2 === 1)) c = PAL.window;
    if (z === z0 && y === 1 && x === x0 + Math.floor(w / 2)) c = PAL.woodDark;
    add(arr, x, y, z, c);
  }
  let layer = 0;
  while (x0 + layer <= x0 + w - 1 - layer && z0 + layer <= z0 + d - 1 - layer) {
    for (let x = x0 + layer; x <= x0 + w - 1 - layer; x++)
      for (let z = z0 + layer; z <= z0 + d - 1 - layer; z++)
        add(arr, x, h + 1 + layer, z, roofColor);
    layer++;
  }
  add(arr, x0 + w - 1, h + 3, z0 + d - 1, PAL.stoneDark);
  add(arr, x0 + w - 1, h + 4, z0 + d - 1, PAL.stoneDark);
}

function makeIsland(arr, cx, cz, r) {
  for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) {
    const d2 = dx * dx + dz * dz;
    if (d2 <= r * r) add(arr, cx + dx, 0, cz + dz, hash(cx + dx, cz + dz) < 0.3 ? PAL.grassDark : PAL.grass);
    if (r >= 3 && d2 <= (r - 2) * (r - 2)) add(arr, cx + dx, 1, cz + dz, PAL.grassDark);
    if (d2 <= 1) add(arr, cx + dx, 2, cz + dz, PAL.leaf);
  }
}

function addDiagonal(arr, x0, y0, z0, x1, y1, z1, c) {
  const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0));
  for (let i = 0; i <= steps; i++) {
    const t = steps === 0 ? 0 : i / steps;
    add(arr, Math.round(x0 + (x1 - x0) * t), Math.round(y0 + (y1 - y0) * t), Math.round(z0 + (z1 - z0) * t), c);
  }
}

// ---------- TERRAIN / HARBOR ----------
const terrain = [];

// Water + foam around ship
for (let x = -32; x <= 32; x++) for (let z = -24; z <= 7; z++) {
  const isFoam = ((z === -3 || z === 3) && x >= -10 && x <= 10) ||
                 ((x === -10 || x === 10) && z >= -3 && z <= 3) ||
                 (x >= -13 && x <= -11 && z >= -1 && z <= 1);
  add(terrain, x, -1, z, isFoam ? PAL.foam : (hash(x, z) < 0.12 ? PAL.waterLight : PAL.waterDeep));
}

// Land, beach and quay wall
for (let x = -32; x <= 32; x++) for (let z = 8; z <= 25; z++) {
  if (z === 8 && x >= -24 && x <= 24) {
    add(terrain, x, -1, 8, PAL.stoneDark);
    add(terrain, x, 0, 8, hash(x, 8) < 0.5 ? PAL.stone : PAL.stoneLight);
  } else if (z === 9 && x >= -22 && x <= 22) {
    // dock platform handled below
  } else {
    let c = hash(x, z) < 0.25 ? PAL.grassDark : PAL.grass;
    if (z === 8) c = PAL.sand;
    if (z >= 10 && z <= 14 && x >= -6 && x <= 6) c = PAL.sand; // path
    add(terrain, x, 0, z, c);
  }
}

// Dock platform (wooden top over quay wall)
for (let x = -22; x <= 22; x++) for (let z = 8; z <= 9; z++) {
  if (z === 9) add(terrain, x, 0, z, PAL.stoneDark);
  add(terrain, x, 1, z, (x + z) % 2 === 0 ? PAL.woodLight : PAL.wood);
}

// Background hills
for (let x = -32; x <= 32; x++) for (let z = 26; z <= 32; z++) {
  add(terrain, x, 1, z, hash(x, z) < 0.5 ? PAL.grassDark : PAL.leaf);
  if (z >= 28) add(terrain, x, 2, z, hash(x + 1, z) < 0.5 ? PAL.grassDark : PAL.leaf);
  if (z >= 30) add(terrain, x, 3, z, PAL.grassDark);
}

makeIsland(terrain, -18, -18, 5);
makeIsland(terrain, 20, -20, 4);
makeIsland(terrain, -28, -12, 3);

// Wooden pier
for (let x = 12; x <= 13; x++) for (let z = 2; z <= 7; z++) {
  add(terrain, x, 0, z, (x + z) % 2 === 0 ? PAL.woodLight : PAL.wood);
  if (z === 2 || z === 7) add(terrain, x, -1, z, PAL.woodDark);
}
add(terrain, 12, 1, 2, PAL.mast); add(terrain, 12, 2, 2, PAL.mast); add(terrain, 12, 3, 2, PAL.yellow);

// Houses
makeHouse(terrain, -20, 14, 8, 5, PAL.brick, 0x5a3a2a, 4); // warehouse
makeHouse(terrain, -12, 15, 6, 5, PAL.cream, PAL.roof, 3);
makeHouse(terrain, -2, 16, 7, 5, PAL.white, PAL.roofBrown, 3);
makeHouse(terrain, 6, 15, 6, 5, PAL.cream, PAL.roof, 3);
makeHouse(terrain, 16, 15, 5, 4, PAL.white, PAL.roofBrown, 3);
makeHouse(terrain, 24, 15, 5, 4, PAL.cream, PAL.roof, 2);

// Lighthouse
for (let y = 1; y <= 9; y++) for (let x = -25; x <= -23; x++) for (let z = 12; z <= 14; z++) {
  let c = (y === 4 || y === 5) ? PAL.red : PAL.white;
  if (y === 1 && x === -24 && z === 12) c = PAL.woodDark;
  add(terrain, x, y, z, c);
}
for (let x = -25; x <= -23; x++) for (let z = 12; z <= 14; z++) {
  add(terrain, x, 10, z, PAL.yellow); add(terrain, x, 11, z, PAL.yellow);
}
for (let x = -25; x <= -23; x++) for (let z = 12; z <= 14; z++) add(terrain, x, 12, z, PAL.red);
add(terrain, -24, 13, 13, PAL.red);

// Trees
[[-16,11],[-6,12],[2,12],[14,11],[20,12],[-28,14],[28,13],[-24,19],[24,19],[-18,18],[10,20]]
  .forEach(([x,z]) => makeTree(terrain, x, z));

// Crates and barrels on the dock
function crateStack(x, z, h) { for (let y = 2; y < 2 + h; y++) add(terrain, x, y, z, y === 2 + h - 1 ? PAL.woodLight : PAL.wood); }
function barrel(x, z) { add(terrain, x, 2, z, PAL.woodDark); add(terrain, x, 3, z, PAL.woodDark); }
crateStack(-10, 8, 2); crateStack(-9, 8, 1); crateStack(-8, 8, 2);
crateStack(5, 8, 1); crateStack(6, 8, 2); crateStack(7, 9, 1);
crateStack(-15, 9, 2); crateStack(18, 8, 1);
barrel(-12, 8); barrel(-11, 9); barrel(3, 9); barrel(10, 9); barrel(18, 9); barrel(-15, 9);

// Quay lamps and flag pole
[-16, -8, 0, 8, 16].forEach(x => {
  add(terrain, x, 2, 8, PAL.mast); add(terrain, x, 3, 8, PAL.mast);
  add(terrain, x, 4, 8, PAL.mast); add(terrain, x, 5, 8, PAL.yellow);
});
add(terrain, -4, 2, 9, PAL.mast); add(terrain, -4, 3, 9, PAL.mast); add(terrain, -4, 4, 9, PAL.mast);
add(terrain, -5, 5, 9, PAL.red); add(terrain, -4, 5, 9, PAL.red);

// ---------- SAILING SHIP ----------
const ship = [];

// Hull, deck and rails
for (let x = -9; x <= 9; x++) {
  const ax = Math.abs(x);
  const half = ax <= 5 ? 2 : ax === 6 ? 1 : 0;
  for (let z = -half; z <= half; z++) {
    add(ship, x, 0, z, PAL.woodDark);
    add(ship, x, 1, z, ax === 9 ? PAL.gold : PAL.hull);
    add(ship, x, 2, z, z === -half || z === half ? PAL.woodDark : PAL.deck);
  }
}
// Stern cabin
for (let x = -6; x <= -3; x++) for (let z = -1; z <= 1; z++) for (let y = 3; y <= 4; y++) {
  let c = PAL.cream;
  if (y === 3 && (z === -1 || z === 1) && (x === -5 || x === -3)) c = PAL.window;
  add(ship, x, y, z, c);
}
for (let x = -6; x <= -3; x++) for (let z = -1; z <= 1; z++) add(ship, x, 5, z, PAL.woodDark);
// Fore deckhouse
for (let x = 2; x <= 4; x++) for (let z = -1; z <= 1; z++) {
  add(ship, x, 3, z, (z !== 0 && x === 3) ? PAL.window : PAL.woodLight);
}
for (let x = 2; x <= 4; x++) for (let z = -1; z <= 1; z++) add(ship, x, 4, z, PAL.woodDark);
// Deck cargo
add(ship, -1, 3, 0, PAL.woodDark); add(ship, 0, 3, -1, PAL.wood); add(ship, 0, 3, 1, PAL.wood);
add(ship, 1, 3, 0, PAL.woodDark); add(ship, -2, 3, 0, PAL.wood);

// Masts and cross-trees
for (let y = 3; y <= 14; y++) { add(ship, 5, y, 0, PAL.mast); add(ship, -4, y, 0, PAL.mast); }
for (let z = -2; z <= 2; z++) if (z !== 0) { add(ship, 5, 10, z, PAL.woodDark); add(ship, -4, 10, z, PAL.woodDark); }
for (let z = -1; z <= 1; z++) if (z !== 0) { add(ship, 5, 6, z, PAL.woodDark); add(ship, -4, 6, z, PAL.woodDark); }

// Sails (voxel sheets in the x-y plane)
for (let x = -8; x <= -5; x++) for (let y = 5; y <= 11; y++) {
  let c = PAL.sail; if (y === 5) c = PAL.red; if (y === 11 || y === 7 || y === 9) c = PAL.sailShade;
  add(ship, x, y, 0, c);
}
for (let x = 6; x <= 9; x++) for (let y = 5; y <= 10; y++) {
  let c = PAL.sail; if (y === 5) c = PAL.red; if (y === 10 || y === 7 || y === 8) c = PAL.sailShade;
  add(ship, x, y, 0, c);
}
[[6,-3,4],[7,-2,3],[8,-1,2],[9,0,1],[10,0,0]].forEach(([y,x0,x1]) => {
  for (let x = x0; x <= x1; x++) add(ship, x, y, 0, y === 6 ? PAL.red : PAL.sail);
});
for (let x = -7; x <= -5; x++) for (let y = 12; y <= 13; y++) add(ship, x, y, 0, y === 13 ? PAL.sailShade : PAL.sail);
for (let x = 6; x <= 8; x++) for (let y = 11; y <= 12; y++) add(ship, x, y, 0, y === 12 ? PAL.sailShade : PAL.sail);
// Flags
add(ship, -6, 14, 0, PAL.red); add(ship, -5, 14, 0, PAL.red);
add(ship, 6, 14, 0, PAL.blueFlag); add(ship, 7, 14, 0, PAL.blueFlag);

// Rigging (diagonal voxel ropes)
addDiagonal(ship, 5, 13, 0, 5, 2, 2, PAL.black);
addDiagonal(ship, 5, 13, 0, 5, 2, -2, PAL.black);
addDiagonal(ship, -4, 13, 0, -4, 2, 2, PAL.black);
addDiagonal(ship, -4, 13, 0, -4, 2, -2, PAL.black);
addDiagonal(ship, 5, 13, 0, 9, 2, 0, PAL.black);
addDiagonal(ship, -4, 13, 0, -9, 2, 0, PAL.black);
addDiagonal(ship, -4, 13, 0, 9, 2, 0, PAL.black);

// ---------- SMALL BOAT ----------
const boatArr = [];
for (let x = -2; x <= 2; x++) {
  const half = Math.abs(x) <= 1 ? 1 : 0;
  for (let z = -half; z <= half; z++) { add(boatArr, x, 0, z, PAL.woodDark); add(boatArr, x, 1, z, PAL.wood); }
}
for (let y = 2; y <= 5; y++) add(boatArr, 0, y, 0, PAL.mast);
for (let x = 1; x <= 2; x++) for (let y = 2; y <= 4; y++) add(boatArr, x, y, 0, y === 2 ? PAL.red : PAL.sail);
add(boatArr, 1, 5, 0, PAL.blueFlag);

// ---------- SCENE ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd6ef);
scene.fog = new THREE.Fog(0x9fd6ef, 55, 95);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(18, 14, 18);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8;
controls.maxDistance = 60;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotateSpeed = 0.8;
controls.update();

scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x6a8a5a, 0.7));
const sun = new THREE.DirectionalLight(0xfff2d0, 1.4);
sun.position.set(22, 32, 12);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -35; sun.shadow.camera.right = 35;
sun.shadow.camera.top = 35; sun.shadow.camera.bottom = -35;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 80;
scene.add(sun);
const fill = new THREE.DirectionalLight(0xbfd9ff, 0.35);
fill.position.set(-20, 15, -10);
scene.add(fill);

scene.add(makeVoxelGroup(terrain));
const shipGroup = makeVoxelGroup(ship);
scene.add(shipGroup);

const boatGroup = makeVoxelGroup(boatArr);
boatGroup.position.set(13, 0, -4);
scene.add(boatGroup);

// Buoys
const buoys = [];
function makeBuoy(color) {
  const a = [];
  add(a, 0, 0, 0, color); add(a, 0, 1, 0, PAL.white); add(a, 0, 2, 0, color);
  return makeVoxelGroup(a);
}
[[-12,-5,PAL.red],[12,5,PAL.red],[8,-7,PAL.leaf],[-8,6,PAL.blueFlag],[16,-3,PAL.red]]
  .forEach(([x,z,c], i) => {
    const g = makeBuoy(c);
    g.position.set(x, -1, z);
    scene.add(g);
    buoys.push({ group: g, baseY: -1, phase: i * 1.3 });
  });

// Clouds
const clouds = [];
function makeCloud() {
  const a = [];
  for (let x = -2; x <= 2; x++) for (let z = -1; z <= 1; z++) add(a, x, 0, z, PAL.white);
  for (let x = -2; x <= 2; x++) for (let z = -1; z <= 1; z++) if (hash(x * 3 + 7, z * 5 + 3) < 0.55) add(a, x, 1, z, PAL.white);
  for (let x = -1; x <= 1; x++) if (hash(x, 9) < 0.6) add(a, x, 2, 0, PAL.white);
  return makeVoxelGroup(a);
}
[[-22,19,-12,0.4],[-10,20,6,0.3],[8,19,-6,0.5],[20,21,10,0.35],[-4,22,-18,0.45]]
  .forEach(([x,y,z,s]) => {
    const g = makeCloud();
    g.position.set(x, y, z);
    scene.add(g);
    clouds.push({ group: g, speed: s });
  });

document.getElementById('voxelCount').textContent = `≈ ${terrain.length + ship.length} voxels · ready to explore`;

const views = {
  reset:     { pos: [18, 14, 18], target: [0, 2, 0] },
  ship:      { pos: [11, 6, 10],  target: [0, 3, 0] },
  harbor:    { pos: [-16, 10, 20], target: [0, 1, 6] },
  lighthouse: { pos: [-16, 8, 18], target: [-24, 5, 13] },
  top:       { pos: [0, 32, 1],  target: [0, 0, 2] }
};
document.querySelectorAll('[data-view]').forEach(btn => {
  btn.addEventListener('click', () => {
    const v = views[btn.dataset.view];
    camera.position.set(...v.pos);
    controls.target.set(...v.target);
    controls.update();
  });
});
document.getElementById('toggleRotate').addEventListener('click', e => {
  controls.autoRotate = !controls.autoRotate;
  e.target.classList.toggle('active', controls.autoRotate);
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
function animate() {
  const delta = clock.getDelta();
  const t = clock.elapsedTime;

  shipGroup.position.y = Math.sin(t * 0.9) * 0.07;
  shipGroup.rotation.z = Math.sin(t * 0.7) * 0.012;
  shipGroup.rotation.x = Math.sin(t * 0.5) * 0.01;

  boatGroup.position.y = Math.sin(t * 1.1) * 0.06;
  boatGroup.rotation.z = Math.sin(t * 0.8) * 0.02;

  buoys.forEach(b => {
    b.group.position.y = b.baseY + Math.sin(t * 1.2 + b.phase) * 0.08;
    b.group.rotation.y = Math.sin(t * 0.7 + b.phase) * 0.1;
  });

  clouds.forEach(c => {
    c.group.position.x += c.speed * delta;
    if (c.group.position.x > 36) c.group.position.x = -36;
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

