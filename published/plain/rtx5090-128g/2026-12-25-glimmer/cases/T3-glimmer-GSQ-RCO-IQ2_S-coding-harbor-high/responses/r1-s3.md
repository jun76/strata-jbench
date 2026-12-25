```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voxel Harbor — A Sailing Ship Calling</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #87c9e8; font-family: system-ui, sans-serif; }
  canvas { display: block; }
  #ui {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,.88); border: 1px solid rgba(0,0,0,.08);
    border-radius: 12px; padding: 12px 16px; max-width: 360px;
    pointer-events: none; box-shadow: 0 6px 20px rgba(0,0,0,.12);
  }
  #ui h1 { margin: 0; font-size: 22px; letter-spacing: .3px; }
  #ui p { margin: 6px 0 0; color: #43566b; font-size: 13px; line-height: 1.45; }
  #hint {
    position: absolute; left: 16px; bottom: 16px; z-index: 10;
    color: #fff; font-size: 13px; text-shadow: 0 1px 6px rgba(0,0,0,.6);
  }
  #actions { position: absolute; right: 16px; bottom: 16px; z-index: 11; display: flex; gap: 8px; }
  #actions button {
    padding: 9px 14px; border-radius: 999px; border: 1px solid rgba(0,0,0,.15);
    background: rgba(255,255,255,.92); cursor: pointer; font-size: 13px;
  }
  #actions button:hover { background: #fff; }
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
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>Voxel diorama: a moored sailing ship beside the pier, lighthouse, houses, trees, boats and drifting clouds.</p>
</div>
<div id="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>
<div id="actions">
  <button id="resetBtn">Reset view</button>
  <button id="spinBtn">Auto-rotate</button>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- renderer / scene / camera ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color('#87c9e8');
scene.fog = new THREE.Fog(0x87c9e8, 65, 135);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(20, 16, 26);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 85;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotateSpeed = 1.1;

const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(30, 42, 24);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 120;
sun.shadow.bias = -0.0005;
scene.add(sun);

scene.add(new THREE.HemisphereLight(0xffffff, 0x5a7a8a, 0.85));
const lampLight = new THREE.PointLight(0xffd23f, 18, 24);
lampLight.position.set(-20, 12, -15);
scene.add(lampLight);

// ---------- voxel builder (one InstancedMesh per builder) ----------
class VoxelBuilder {
  constructor() { this.voxels = []; }
  add(x, y, z, color) { this.voxels.push({ x, y, z, color }); }
  fill(x0, x1, y0, y1, z0, z1, color) {
    for (let x = x0; x <= x1; x++)
      for (let y = y0; y <= y1; y++)
        for (let z = z0; z <= z1; z++) this.add(x, y, z, color);
  }
  build() {
    const mesh = new THREE.InstancedMesh(
      new THREE.BoxGeometry(0.98, 0.98, 0.98),
      new THREE.MeshStandardMaterial({ roughness: 0.95, metalness: 0 }),
      this.voxels.length
    );
    const dummy = new THREE.Object3D();
    this.voxels.forEach((v, i) => {
      dummy.position.set(v.x, v.y, v.z);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      mesh.setColorAt(i, new THREE.Color(v.color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }
}

const C = {
  water: '#2a9bd8', water2: '#2381c2', waterLight: '#5fc3e6',
  sand: '#e8d5a1', grass: '#5fae4f', grass2: '#4c9a41',
  stone: '#9aa3ad', stoneDark: '#7d858f', wood: '#8a5a33', woodDark: '#6b4426',
  deck: '#b88955', crate: '#c99a55', barrel: '#8b5a2b',
  sail: '#f5f0e6', sailShade: '#e8dfc9', white: '#f8f8f2',
  red: '#d93a35', hull: '#c14434', hullDark: '#8f352c',
  yellow: '#ffd23f', black: '#222222', skin: '#f1c27d', blue: '#2c6fb1',
  green: '#3f9a45', greenDark: '#2f7a2e', trunk: '#6d4c2f', roofRed: '#c0392b'
};

// ---------- static world: sea, shore, pier, town, lighthouse ----------
const world = new VoxelBuilder();

// Water (y = 0), shore at z = -10
for (let x = -35; x <= 35; x++) {
  for (let z = -10; z <= 30; z++) {
    if (x >= -3 && x <= 3 && z <= 15) continue; // pier
    let col = ((x + z) % 2 === 0) ? C.water : C.water2;
    if ((x * 7 + z * 13) % 17 === 0) col = C.waterLight;
    world.add(x, 0, z, col);
  }
}
// Grass land (y = 1)
for (let x = -35; x <= 35; x++) {
  for (let z = -30; z <= -11; z++) {
    world.add(x, 1, z, ((x + z) % 2 === 0) ? C.grass : C.grass2);
  }
}
// Sand shore + rocks
for (let x = -35; x <= 35; x++) world.add(x, 1, -10, C.sand);
for (let x = -30; x <= 30; x += 5) world.add(x, 2, -11, C.stoneDark);
// Path from town to pier
for (let z = -22; z <= -12; z++) for (let x = -3; x <= 3; x++) world.add(x, 2, z, '#c9a86a');

// Small islands
function island(cx, cz) {
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) {
    const edge = Math.abs(dx) === 2 || Math.abs(dz) === 2;
    world.add(cx + dx, 1, cz + dz, edge ? C.sand : C.grass);
  }
  world.add(cx, 2, cz, C.green);
}
island(-28, 18); island(27, 24);

// Pier / quay (y = 1), extending south into the water
for (let x = -3; x <= 3; x++) {
  for (let z = -11; z <= 15; z++) {
    world.add(x, 1, z, (x === -3 || x === 3 || z === 15) ? C.stoneDark : C.stone);
  }
}
// Bollards, lanterns, crates, barrels, crane
for (const z of [-9, -5, -1, 3, 7, 11]) { world.add(-3, 2, z, C.black); world.add(3, 2, z, C.black); }
world.fill(-3, -3, 2, 3, -8, -8, C.woodDark); world.add(-3, 4, -8, C.yellow);
world.fill(3, 3, 2, 3, 11, 11, C.woodDark);   world.add(3, 4, 11, C.yellow);
world.fill(-2, -2, 2, 3, 2, 2, C.crate);   // crates
world.fill(-1, -1, 2, 4, 3, 3, C.crate);
world.fill(-2, -1, 2, 2, 4, 5, C.crate);
world.add(2, 2, 4, C.barrel); world.add(2, 2, 6, C.barrel); world.add(2, 2, 8, C.barrel);
world.fill(-3, -3, 2, 7, -5, -5, C.woodDark); // crane post
world.fill(-3, 1, 7, 7, -5, -5, C.woodDark);  // crane arm
world.add(1, 6, -5, C.yellow);                // hanging hook
// People on the pier
world.add(-1, 2, 0, C.red);  world.add(-1, 3, 0, C.skin);
world.add(1, 2, 9, C.blue);  world.add(1, 3, 9, C.skin);

// Houses
function house(cx, cz, wall, roof) {
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) for (let y = 2; y <= 3; y++) {
    let col = wall;
    if (dz === 2 && y === 2 && dx === 0) col = C.wood;           // door
    else if (dz === 2 && y === 3 && (dx === -1 || dx === 1)) col = C.yellow; // windows
    else if (dz === -2 && y === 3 && dx === 0) col = C.yellow;
    world.add(cx + dx, y, cz + dz, col);
  }
  world.fill(cx - 2, cx + 2, 4, 4, cz - 2, cz + 2, roof);
  world.fill(cx - 1, cx + 1, 5, 5, cz - 1, cz + 1, roof);
  world.add(cx, 6, cz, roof);
  world.add(cx + 1, 4, cz - 1, C.black); world.add(cx + 1, 5, cz - 1, C.black); // chimney
}
house(-10, -22, C.white, C.roofRed);
house(4, -21, '#f2e6c8', C.red);
house(16, -23, C.white, C.blue);

// Warehouse near the pier
for (let x = -14; x <= -8; x++) for (let z = -15; z <= -12; z++) for (let y = 2; y <= 3; y++) {
  let col = '#d8d8c9';
  if (z === -12 && y === 2 && x === -11) col = C.wood;
  if (z === -12 && y === 3 && (x === -13 || x === -9)) col = C.yellow;
  world.add(x, y, z, col);
}
world.fill(-14, -8, 4, 4, -15, -12, C.stoneDark);
world.fill(-13, -13, 2, 2, -10, -10, C.crate); // crates outside

// Lighthouse (x=-20, z=-15)
world.fill(-21, -19, 2, 2, -16, -14, C.stoneDark); // rocky base
for (let y = 3; y <= 8; y++) {
  const col = (y === 3 || y === 4 || y === 7 || y === 8) ? C.white : C.red;
  world.fill(-21, -19, y, y, -16, -14, col);
}
world.fill(-21, -20, 9, 10, -16, -15, C.red);      // tapered top
world.fill(-21, -19, 11, 11, -16, -14, C.black);   // gallery
world.fill(-21, -20, 12, 12, -16, -15, C.yellow);  // lamp room
world.fill(-21, -20, 13, 13, -16, -15, C.red);     // roof
world.add(-20, 14, -15, C.red);

// Trees
function tree(x, z) {
  world.fill(x, x, 2, 4, z, z, C.trunk);
  world.fill(x - 1, x + 1, 5, 6, z - 1, z + 1, C.greenDark);
  world.fill(x - 1, x + 1, 7, 7, z - 1, z + 1, C.green);
  world.add(x - 1, 5, z - 1, C.red); world.add(x + 1, 6, z + 1, C.red);
}
tree(-16, -18); tree(-5, -26); tree(20, -18); tree(26, -24);
tree(8, -27); tree(-24, -22); tree(28, -14); tree(-13, -14);

// Small rowing boat
world.fill(-16, -12, 1, 1, 8, 8, C.woodDark);
world.fill(-15, -13, 2, 2, 8, 8, C.wood);
world.fill(-14, -14, 3, 5, 8, 8, C.woodDark);
world.fill(-15, -13, 4, 4, 8, 8, C.white);
world.fill(-15, -14, 5, 5, 8, 8, C.white);

// Buoys
world.add(-6, 1, 20, C.red); world.add(18, 1, 22, C.white);
world.add(24, 1, 6, C.red); world.add(-24, 1, 12, C.white);

// Sun in the sky
world.fill(27, 29, 25, 25, -29, -27, C.yellow);

// ---------- the sailing ship (local coords, group at (9, 0, 2)) ----------
const ship = new VoxelBuilder();
const widths = [2, 3, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 4, 3, 2]; // z = -10..10
for (let idx = 0; idx < widths.length; idx++) {
  const z = idx - 10, w = widths[idx];
  const start = -Math.floor(w / 2), end = start + w - 1;
  for (let x = start; x <= end; x++) {
    ship.add(x, 1, z, C.hullDark);
    ship.add(x, 2, z, C.hull);
    ship.add(x, 3, z, C.deck);
    if (x === start || x === end || z === -10 || z === 10) ship.add(x, 4, z, C.woodDark); // rail
  }
}
// Stern cabin & fore cabin
for (let x = -1; x <= 1; x++) for (let z = -9; z <= -6; z++) for (let y = 4; y <= 5; y++) {
  ship.add(x, y, z, (z === -6 && y === 4) ? C.yellow : C.white);
}
ship.fill(-1, 1, 6, 6, -9, -6, C.wood);
for (let x = -1; x <= 1; x++) for (let z = 4; z <= 6; z++) {
  ship.add(x, 4, z, (z === 6) ? C.yellow : C.white);
}
ship.fill(-1, 1, 5, 5, 4, 6, C.wood);
// Masts & cross-trees
ship.fill(0, 0, 4, 12, 7, 7, C.woodDark);
ship.fill(0, 0, 4, 15, -2, -2, C.woodDark);
ship.fill(-1, 1, 12, 12, 7, 7, C.woodDark);
ship.fill(-1, 1, 14, 14, -2, -2, C.woodDark);
// Main sail (centre z=-2) & fore sail (centre z=7), skipping the mast voxel
for (let y = 7; y <= 14; y++) {
  const w = 6 - Math.floor((14 - y) * 0.5), start = -2 - Math.floor(w / 2);
  for (let z = start; z < start + w; z++) if (z !== -2) ship.add(0, y, z, y % 2 ? C.sail : C.sailShade);
}
for (let y = 7; y <= 12; y++) {
  const w = 6 - Math.floor((12 - y) * 0.5), start = 7 - Math.floor(w / 2);
  for (let z = start; z < start + w; z++) if (z !== 7) ship.add(0, y, z, y % 2 ? C.sail : C.sailShade);
}
// Red flag on the main mast
ship.add(0, 16, -2, C.woodDark);
for (let z = -1; z <= 1; z++) { ship.add(0, 15, z, C.red); ship.add(0, 16, z, C.red); }
// Cargo, lanterns, crew
ship.add(0, 4, 9, C.barrel); ship.add(-1, 4, 8, C.barrel); ship.add(1, 4, 6, C.crate);
ship.add(-1, 5, 10, C.yellow); ship.add(1, 5, -10, C.yellow);
ship.add(-1, 4, 2, C.red);  ship.add(-1, 5, 2, C.skin);
ship.add(1, 4, -4, C.blue); ship.add(1, 5, -4, C.skin);

const shipGroup = new THREE.Group();
shipGroup.position.set(9, 0, 2);
shipGroup.add(ship.build());
// Rigging (thin lines between mast tops and bow / stern)
function rigLine(a, b) {
  const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...a), new THREE.Vector3(...b)]);
  return new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0x333333 }));
}
shipGroup.add(rigLine([0, 15, -2], [0, 4, 10]));
shipGroup.add(rigLine([0, 15, -2], [0, 4, -10]));
shipGroup.add(rigLine([0, 15, -2], [0, 12, 7]));
shipGroup.add(rigLine([0, 12, 7], [0, 4, -10]));
scene.add(shipGroup);

// ---------- clouds ----------
const clouds = new VoxelBuilder();
function cloud(cx, cy, cz) {
  clouds.fill(cx - 2, cx + 2, cy, cy, cz - 1, cz + 1, C.white);
  clouds.fill(cx - 1, cx + 1, cy + 1, cy + 1, cz - 1, cz + 1, C.white);
  clouds.add(cx - 2, cy + 1, cz, C.white); clouds.add(cx + 2, cy + 1, cz, C.white);
}
cloud(-22, 20, -14); cloud(-6, 21, -6); cloud(10, 20, 4);
cloud(22, 21, -10); cloud(2, 22, 16);
const cloudsGroup = new THREE.Group();
cloudsGroup.add(clouds.build());
scene.add(cloudsGroup);

scene.add(world.build());

// Lighthouse beam (rotating light)
const beamGroup = new THREE.Group();
beamGroup.position.set(-20, 12, -15);
const beam = new THREE.Mesh(
  new THREE.BoxGeometry(12, 0.35, 0.35),
  new THREE.MeshBasicMaterial({ color: 0xffd23f, transparent: true, opacity: 0.35, depthWrite: false })
);
beam.position.set(6, 0, 0);
beamGroup.add(beam);
scene.add(beamGroup);

// Seagulls
const birds = [];
for (let i = 0; i < 3; i++) {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.4, 0.8), new THREE.MeshBasicMaterial({ color: 0xffffff })));
  const wingGeo = new THREE.BoxGeometry(1.3, 0.12, 0.5);
  const w1 = new THREE.Mesh(wingGeo, new THREE.MeshBasicMaterial({ color: 0x444444 })); w1.position.set(-1, 0.2, 0);
  const w2 = new THREE.Mesh(wingGeo, new THREE.MeshBasicMaterial({ color: 0x444444 })); w2.position.set(1, 0.2, 0);
  g.add(w1, w2);
  scene.add(g); birds.push(g);
}

// ---------- UI ----------
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(20, 16, 26);
  controls.target.set(0, 4, 2);
});
const spinBtn = document.getElementById('spinBtn');
spinBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  spinBtn.textContent = controls.autoRotate ? 'Stop rotation' : 'Auto-rotate';
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- animation ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 1.1) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 1.1) * 0.015;
  shipGroup.rotation.x = Math.sin(t * 0.9) * 0.01;
  cloudsGroup.position.x = Math.sin(t * 0.05) * 2;
  beamGroup.rotation.y = t * 0.5;
  birds.forEach((b, i) => {
    const a = t * 0.35 + i * 2.1;
    b.position.set(Math.cos(a) * 16, 15 + Math.sin(t * 0.8 + i) * 0.5, -8 + Math.sin(a) * 14);
    b.rotation.y = -a;
  });
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```