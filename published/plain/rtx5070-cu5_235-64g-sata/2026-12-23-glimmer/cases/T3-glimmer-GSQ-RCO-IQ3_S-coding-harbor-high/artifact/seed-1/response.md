```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sailing Ship at the Harbor — Voxel Art</title>
<style>
  html, body { margin:0; padding:0; overflow:hidden; background:#8ecfe8; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }
  canvas { display:block; }
  .panel {
    position:fixed; top:16px; left:16px; z-index:10; pointer-events:none;
    background:rgba(255,255,255,.88); backdrop-filter:blur(8px);
    border:1px solid rgba(0,0,0,.12); border-radius:14px; padding:12px 16px;
    box-shadow:0 8px 24px rgba(0,0,0,.18);
  }
  .panel h1 { margin:0; font-size:20px; line-height:1.15; }
  .panel p { margin:6px 0 0; font-size:13px; color:#435; }
  .controls {
    position:fixed; bottom:16px; left:50%; transform:translateX(-50%); z-index:10;
    display:flex; gap:10px;
  }
  .controls button {
    cursor:pointer; border:1px solid rgba(0,0,0,.15); border-radius:999px;
    background:rgba(255,255,255,.92); padding:9px 14px; font-size:13px;
    box-shadow:0 6px 18px rgba(0,0,0,.15);
  }
  .controls button:hover { background:#fff; }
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
  <h1>⛵ A sailing ship calling at a harbor</h1>
  <p>Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</p>
</div>
<div class="controls">
  <button id="rotateBtn">⏸ Pause rotation</button>
  <button id="resetBtn">⟲ Reset view</button>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecfe8);
scene.fog = new THREE.Fog(0xaad4e8, 70, 140);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 300);
camera.position.set(30, 22, 32);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 12;
controls.maxDistance = 80;
controls.maxPolarAngle = 1.45;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;

const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x6b7a4a, 0.9);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff3d0, 2.4);
sun.position.set(25, 35, 20);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 100;
sun.shadow.bias = -0.0005;
scene.add(sun);

// ---------- Helpers ----------
function hash(x, y, z) {
  const n = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453;
  return n - Math.floor(n);
}

const C = {
  water: 0x2a8ac6, waterDeep: 0x1f6fae, waterLight: 0x46aed9, foam: 0xf3fbff,
  sand: 0xe6d49a, grass: 0x5da24b, grassDark: 0x468c3e,
  stone: 0x9aa0a8, stoneDark: 0x6f767e, stoneLight: 0xb8bec6,
  wood: 0x8a5a2e, woodDark: 0x5e3a1e, woodLight: 0xb07f42, deck: 0xc19a5b,
  hull: 0x8a4420, hullDark: 0x5e2e14, hullLight: 0xb36a2e,
  black: 0x23232a, white: 0xf4f1e8, sail: 0xfdf6e0, sailShade: 0xdccfa8,
  red: 0xc23b2e, yellow: 0xffd34d, blue: 0x2e6ac2,
  trunk: 0x6b4423, leaf: 0x4da34e, leafDark: 0x357c37,
  cloud: 0xffffff, cloudShade: 0xdfe9ef
};

class Collector {
  constructor() { this.map = new Map(); }
  add(x, y, z, color) { this.map.set(`${x}|${y}|${z}`, { x, y, z, color }); }
  box(x0, y0, z0, x1, y1, z1, color) {
    for (let x = x0; x <= x1; x++)
      for (let y = y0; y <= y1; y++)
        for (let z = z0; z <= z1; z++) this.add(x, y, z, color);
  }
  build() {
    const items = [...this.map.values()];
    const geo = new THREE.BoxGeometry(0.92, 0.92, 0.92);
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0.05 });
    const mesh = new THREE.InstancedMesh(geo, mat, items.length);
    const dummy = new THREE.Object3D();
    const col = new THREE.Color();
    items.forEach((it, i) => {
      dummy.position.set(it.x, it.y, it.z);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      mesh.setColorAt(i, col.setHex(it.color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }
}

const world = new Collector();
const water = new Collector();
const ship = new Collector();
const clouds = new Collector();

// ---------- World builders ----------
function lamp(x, z, baseY) {
  world.add(x, baseY + 1, z, C.black);
  world.add(x, baseY + 2, z, C.black);
  world.add(x, baseY + 3, z, C.black);
  world.add(x, baseY + 4, z, C.yellow);
  world.add(x, baseY + 5, z, C.black);
}
function crate(x, z, baseY) {
  world.box(x, baseY + 1, z, x + 1, baseY + 2, z + 1, C.woodLight);
  world.add(x, baseY + 2, z, C.woodDark);
  world.add(x + 1, baseY + 2, z + 1, C.woodDark);
}
function barrel(x, z, baseY) {
  world.add(x, baseY + 1, z, C.wood);
  world.add(x, baseY + 2, z, C.woodDark);
}
function rock(x, z) {
  world.add(x, 1, z, C.stoneDark);
  world.add(x + 1, 1, z, C.stone);
  world.add(x, 2, z, C.stone);
}
function house(cx, cz, w, d, h, wallCol, roofCol) {
  const x0 = cx - Math.floor(w / 2), x1 = x0 + w - 1;
  const z0 = cz - Math.floor(d / 2), z1 = z0 + d - 1;
  for (let y = 2; y < 2 + h; y++)
    for (let x = x0; x <= x1; x++)
      for (let z = z0; z <= z1; z++) world.add(x, y, z, wallCol);
  world.add(cx, 2, z1, 0x5a3a20);
  world.add(cx, 3, z1, 0x5a3a20);
  if (w >= 4) {
    world.add(x0 + 1, 3, z1, C.yellow); world.add(x1 - 1, 3, z1, C.yellow);
    world.add(x0 + 1, 3, z0, C.yellow); world.add(x1 - 1, 3, z0, C.yellow);
  }
  world.add(x0, 3, cz, C.yellow); world.add(x1, 3, cz, C.yellow);
  for (let level = 0; level < 3; level++) {
    const y = 2 + h + level;
    for (let x = x0 + level; x <= x1 - level; x++)
      for (let z = z0 + level; z <= z1 - level; z++) world.add(x, y, z, roofCol);
  }
  world.add(x0 + 1, 2 + h + 3, z0 + 1, 0x8a8a8a);
  world.add(x0 + 1, 2 + h + 4, z0 + 1, 0x8a8a8a);
}
function tree(cx, cz) {
  world.add(cx, 2, cz, C.trunk); world.add(cx, 3, cz, C.trunk); world.add(cx, 4, cz, C.trunk);
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) {
    if (Math.abs(dx) === 2 && Math.abs(dz) === 2) continue;
    world.add(cx + dx, 6, cz + dz, hash(cx + dx, 6, cz + dz) < 0.3 ? C.leafDark : C.leaf);
  }
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
    world.add(cx + dx, 5, cz + dz, C.leaf);
    world.add(cx + dx, 7, cz + dz, C.leafDark);
  }
  world.add(cx, 8, cz, C.leaf);
}
function hill(cx, cz, maxH, radius) {
  for (let x = cx - radius; x <= cx + radius; x++)
    for (let z = cz - radius; z <= cz + radius; z++) {
      const d = Math.max(Math.abs(x - cx), Math.abs(z - cz));
      const h = maxH - d;
      if (h >= 1) for (let y = 1; y <= h; y++)
        world.add(x, y, z, y === h ? C.grass : (hash(x, y, z) < 0.4 ? C.stone : C.grassDark));
    }
}
function lighthouse(cx, cz) {
  for (let y = 7; y <= 12; y++)
    world.box(cx - 1, y, cz - 1, cx + 1, y, cz + 1, y % 2 === 0 ? C.white : C.red);
  world.add(cx, 7, cz + 1, C.black); world.add(cx, 8, cz + 1, C.black);
  world.box(cx - 1, 13, cz - 1, cx + 1, 13, cz + 1, C.black);
  world.add(cx, 13, cz, C.yellow);
  world.box(cx - 1, 14, cz - 1, cx + 1, 14, cz + 1, C.black);
  world.add(cx, 15, cz, C.red);
}
function cloud(cx, cy, cz) {
  for (let dx = -3; dx <= 3; dx++) for (let dz = -2; dz <= 2; dz++) {
    if (dx * dx / 9 + dz * dz / 4 > 1.2) continue;
    clouds.add(cx + dx, cy, cz + dz, hash(cx + dx, cy, cz + dz) < 0.2 ? C.cloudShade : C.cloud);
    if (hash(cx + dx, cy + 1, cz + dz) < 0.5) clouds.add(cx + dx, cy + 1, cz + dz, C.cloud);
  }
}

// Water
for (let x = -34; x <= 34; x++) for (let z = -4; z <= 23; z++) {
  let col = hash(x, 0, z) < 0.45 ? C.waterLight : C.water;
  if (hash(x, 0, z) < 0.12) col = C.waterDeep;
  if (z === -4 || (x >= -5 && x <= 5 && z >= 0 && z <= 16 && (Math.abs(x) === 5 || z === 0 || z === 16)) || ((x === -14 || x === -8) && z >= -5 && z <= 14)) col = C.foam;
  water.add(x, 0, z, col);
}
// Land
for (let x = -34; x <= 34; x++) for (let z = -28; z <= -6; z++) {
  let col = z >= -8 ? C.sand : (hash(x, 1, z) < 0.15 ? C.grassDark : C.grass);
  world.add(x, 1, z, col);
}
// Quay
for (let x = -24; x <= 24; x++) {
  world.add(x, 0, -5, C.stoneDark);
  world.add(x, 1, -5, C.stoneDark);
  for (let z = -6; z <= -4; z++)
    world.add(x, 2, z, hash(x, 2, z) < 0.3 ? C.stoneDark : C.stone);
}
// Pier
for (let x = -13; x <= -9; x++) for (let z = -6; z <= 14; z++)
  world.add(x, 2, z, (x + z) % 2 === 0 ? C.wood : C.woodLight);
for (let z = -6; z <= 14; z++) {
  world.add(-13, 3, z, C.woodDark); world.add(-9, 3, z, C.woodDark);
}
for (const z of [-6, -2, 2, 6, 10, 14]) {
  world.add(-13, 1, z, C.woodDark); world.add(-9, 1, z, C.woodDark);
}
world.box(-14, 2, 13, -8, 2, 15, C.woodLight);

// Hills, cliffs, lighthouse
hill(-24, -24, 6, 6);
hill(24, -24, 4, 5);
for (let x = -34; x <= 34; x++) {
  const h = 3 + Math.floor(hash(x, 99, 0) * 3);
  for (let y = 2; y <= h; y++) world.add(x, y, -29, hash(x, y, 29) < 0.4 ? C.stoneDark : C.stone);
  for (let y = 2; y <= Math.max(2, h - 1); y++) world.add(x, y, -28, C.stoneDark);
}
lighthouse(-24, -24);

// Harbor town
house(-14, -16, 5, 4, 3, C.white, C.red);
house(-7, -19, 4, 4, 2, 0xead9b8, 0x8a4420);
house(6, -16, 5, 4, 3, 0xdfe9f2, C.red);
house(13, -18, 4, 4, 2, C.white, 0x6b4420);
house(20, -15, 5, 4, 3, 0xf2e6c8, C.red);
house(28, -19, 4, 4, 2, C.white, 0x8a4420);
house(-27, -13, 4, 3, 2, 0xdfe9f2, 0x8a4420);
tree(-18, -11); tree(-10, -11); tree(3, -12); tree(10, -11); tree(18, -12); tree(27, -11); tree(-30, -12);
rock(-18, 2); rock(18, 6); rock(-6, 19); rock(12, 19);

// Props & lamps
crate(-18, -5, 2); crate(6, -5, 2); crate(12, -5, 2); crate(-11, 13, 2);
barrel(-6, -5, 2); barrel(18, -5, 2); barrel(-13, 13, 2);
lamp(-20, -5, 2); lamp(0, -5, 2); lamp(20, -5, 2); lamp(-11, 14, 2);

// Clouds
cloud(-20, 19, -12); cloud(5, 20, -18); cloud(22, 19, -8); cloud(-8, 21, 10); cloud(15, 22, 14);

// ---------- Ship ----------
function halfW(z) {
  const t = (z - 1) / 14;
  if (t <= 0.2) return Math.round(1 + (t / 0.2) * 2);
  if (t <= 0.8) return 3;
  return Math.round(3 - ((t - 0.8) / 0.2) * 1);
}
function squareSail(z, topY, halfW = 2) {
  for (let y = topY - 5; y <= topY - 2; y++) {
    let xMin = -halfW, xMax = halfW;
    if (y === topY - 5) { xMin++; xMax--; }
    for (let x = xMin; x <= xMax; x++)
      ship.add(x, y, z, y === topY - 3 ? C.sailShade : C.sail);
  }
}
function triSail(z0, yBot0, yTop0, z1, yBot1, yTop1) {
  for (let z = z0; z <= z1; z++) {
    const t = z1 === z0 ? 0 : (z - z0) / (z1 - z0);
    const yBot = Math.round(yBot0 + (yBot1 - yBot0) * t);
    const yTop = Math.round(yTop0 + (yTop1 - yTop0) * t);
    for (let y = yBot; y <= yTop; y++) ship.add(0, y, z, C.sail);
  }
}
function mast(z, topY) {
  for (let y = 4; y <= topY; y++) ship.add(0, y, z, C.woodDark);
  for (let x = -3; x <= 3; x++) ship.add(x, topY - 1, z, C.woodDark);
  if (topY === 13) ship.box(-1, 8, z - 1, 1, 8, z + 1, C.woodLight);
  ship.add(0, topY + 1, z, C.woodDark);
}
function shipLine(x1, y1, z1, x2, y2, z2, color) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1)) * 2 + 1;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    ship.add(Math.round(x1 + (x2 - x1) * t), Math.round(y1 + (y2 - y1) * t), Math.round(z1 + (z2 - z1) * t), color);
  }
}

// Hull
for (let z = 1; z <= 15; z++) {
  const hw = halfW(z);
  const top = (z <= 3 || z >= 13) ? 5 : 4;
  for (let x = -hw; x <= hw; x++) {
    for (let y = 1; y < top; y++)
      ship.add(x, y, z, y === 1 ? C.hullDark : y === 2 ? C.hull : C.hullLight);
    ship.add(x, top, z, (x === hw || x === -hw) ? C.hullLight : C.deck);
  }
  ship.add(-hw, top + 1, z, C.woodDark);
  ship.add(hw, top + 1, z, C.woodDark);
}
for (const z of [3, 6, 9, 12]) {
  ship.add(-halfW(z), 2, z, C.yellow);
  ship.add(halfW(z), 2, z, C.yellow);
}
// Sails first, then masts pass through them
squareSail(4, 11, 2); squareSail(9, 13, 2); squareSail(12, 11, 1);
triSail(-3, 6, 6, 4, 4, 11);
triSail(12, 4, 11, 15, 5, 7);
mast(4, 11); mast(9, 13); mast(12, 11);
// Rigging & flags
shipLine(0, 12, 4, 0, 6, -3, C.black);
shipLine(0, 14, 9, 0, 12, 4, C.black);
shipLine(0, 14, 9, 0, 8, 15, C.black);
shipLine(0, 14, 9, -3, 4, 6, C.black);
shipLine(0, 14, 9, 3, 4, 6, C.black);
shipLine(0, 14, 9, -3, 4, 12, C.black);
shipLine(0, 14, 9, 3, 4, 12, C.black);
ship.box(1, 14, 9, 3, 14, 9, C.red);
ship.box(1, 12, 4, 2, 12, 4, C.blue);
// Bowsprit, lanterns, stern cabin
ship.add(0, 5, 0, C.woodDark); ship.add(0, 5, -1, C.woodDark);
ship.add(0, 6, -2, C.woodDark); ship.add(0, 6, -3, C.woodDark);
ship.add(0, 6, 1, C.yellow);
ship.box(-2, 6, 13, 2, 7, 15, C.white);
ship.box(-2, 8, 13, 2, 8, 15, C.red);
ship.add(-1, 6, 15, C.yellow); ship.add(1, 6, 15, C.yellow);
ship.add(-2, 6, 14, C.yellow); ship.add(2, 6, 14, C.yellow);
ship.add(0, 9, 14, C.yellow);
// Deck props
ship.add(-2, 5, 6, C.wood); ship.add(-2, 6, 6, C.woodDark);
ship.box(1, 5, 10, 2, 6, 11, C.woodLight);
ship.add(1, 5, 8, C.black); ship.add(-1, 5, 8, C.black);
ship.add(1, 5, 12, C.black); ship.add(-1, 5, 12, C.black);

// ---------- Build meshes ----------
scene.add(world.build());

const waterItems = [...water.map.values()];
const waterDummy = new THREE.Object3D();
const waterMesh = (() => {
  const geo = new THREE.BoxGeometry(0.92, 0.92, 0.92);
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.6, metalness: 0.1 });
  const mesh = new THREE.InstancedMesh(geo, mat, waterItems.length);
  const col = new THREE.Color();
  waterItems.forEach((it, i) => {
    waterDummy.position.set(it.x, it.y, it.z);
    waterDummy.updateMatrix();
    mesh.setMatrixAt(i, waterDummy.matrix);
    mesh.setColorAt(i, col.setHex(it.color));
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.receiveShadow = true; mesh.castShadow = false;
  return mesh;
})();
scene.add(waterMesh);

const shipGroup = new THREE.Group();
shipGroup.add(ship.build());
scene.add(shipGroup);

const cloudGroup = new THREE.Group();
const cloudMesh = clouds.build(); cloudMesh.castShadow = false;
cloudGroup.add(cloudMesh);
scene.add(cloudGroup);

// Lighthouse glow
const glow = new THREE.Mesh(new THREE.SphereGeometry(0.55, 16, 16), new THREE.MeshBasicMaterial({ color: 0xffd34d }));
glow.position.set(-24, 13, -24); scene.add(glow);
const lighthouseLight = new THREE.PointLight(0xffd34d, 30, 25, 2);
lighthouseLight.position.set(-24, 13, -24); scene.add(lighthouseLight);

// Seagulls
function makeGull() {
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6 });
  g.add(new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.25, 0.25), mat));
  const wingL = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.1, 0.35), mat); wingL.position.set(-0.7, 0, 0);
  const wingR = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.1, 0.35), mat); wingR.position.set(0.7, 0, 0);
  g.add(wingL, wingR);
  g.userData.wings = [wingL, wingR];
  return g;
}
const gulls = [
  { g: makeGull(), cx: 12, cy: 12, cz: 6, r: 6, s: 0.5 },
  { g: makeGull(), cx: -14, cy: 13, cz: 2, r: 8, s: 0.38 },
  { g: makeGull(), cx: 6, cy: 11, cz: -4, r: 5, s: 0.62 },
];
gulls.forEach(({ g }) => scene.add(g));

// ---------- UI ----------
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = controls.autoRotate ? '⏸ Pause rotation' : '▶ Auto-rotate';
});
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(30, 22, 32);
  controls.target.set(0, 3, 2);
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

  for (let i = 0; i < waterItems.length; i++) {
    const it = waterItems[i];
    const wave = Math.sin(t * 1.6 + it.x * 0.45 + it.z * 0.35) * 0.09 + Math.sin(t * 2.3 + it.x * 0.2) * 0.04;
    waterDummy.position.set(it.x, it.y + wave, it.z);
    waterDummy.updateMatrix();
    waterMesh.setMatrixAt(i, waterDummy.matrix);
  }
  waterMesh.instanceMatrix.needsUpdate = true;

  shipGroup.position.y = Math.sin(t * 1.1) * 0.18;
  shipGroup.rotation.z = Math.sin(t * 1.1) * 0.015;
  shipGroup.rotation.x = Math.cos(t * 0.8) * 0.015;

  cloudGroup.position.x = Math.sin(t * 0.07) * 1.5;
  cloudGroup.position.y = Math.sin(t * 0.15) * 0.3;

  lighthouseLight.intensity = 28 + Math.sin(t * 3) * 5;

  gulls.forEach((o, i) => {
    const a = t * o.s + i * 2.1;
    o.g.position.set(o.cx + Math.cos(a) * o.r, o.cy + Math.sin(t * 1.3 + i) * 0.4, o.cz + Math.sin(a) * o.r * 0.7);
    o.g.rotation.y = -a;
    const flap = Math.sin(t * 9 + i * 2) * 0.5;
    o.g.userData.wings[0].rotation.z = flap;
    o.g.userData.wings[1].rotation.z = -flap;
  });

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```