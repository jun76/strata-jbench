```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: #87CEEB; }
  canvas { display: block; }
  .panel {
    position: fixed; top: 18px; left: 18px; z-index: 10; pointer-events: none;
    max-width: 380px; padding: 16px 18px 14px; border-radius: 16px;
    background: rgba(8, 42, 66, 0.62); color: #fff;
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    box-shadow: 0 12px 32px rgba(0,0,0,0.25); border: 1px solid rgba(255,255,255,0.18);
  }
  .panel h1 { margin: 0 0 6px; font-size: 21px; line-height: 1.2; letter-spacing: 0.2px; }
  .panel p { margin: 0; font-size: 13.5px; line-height: 1.45; color: #d8efff; }
  .controls { display: flex; gap: 8px; margin-top: 12px; pointer-events: auto; }
  .controls button {
    border: 1px solid rgba(255,255,255,0.35); background: rgba(255,255,255,0.14); color: #fff;
    padding: 8px 12px; border-radius: 999px; font-size: 13px; font-weight: 600; cursor: pointer;
  }
  .controls button:hover { background: rgba(255,255,255,0.28); }
  .hint {
    position: fixed; left: 18px; bottom: 16px; z-index: 10; pointer-events: none;
    padding: 9px 13px; border-radius: 999px; font-size: 13px; color: #fff;
    background: rgba(8,42,66,0.55); backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.16);
  }
  .badge {
    position: fixed; right: 18px; bottom: 16px; z-index: 10; pointer-events: none;
    padding: 9px 13px; border-radius: 999px; font-size: 13px; color: #123; font-weight: 700;
    background: rgba(255,255,255,0.82); backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.7);
  }
  @media (max-width: 600px) {
    .panel { max-width: calc(100vw - 36px); }
    .badge { display: none; }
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
  <h1>⚓ A Sailing Ship Calling at a Harbor</h1>
  <p>A three-masted voxel ship moored by the quay, with a lighthouse,
     dockside village, market stalls, rowboat and gulls.</p>
  <div class="controls">
    <button id="resetBtn">⟲ Reset view</button>
    <button id="rotateBtn">Auto-rotate: On</button>
  </div>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll / pinch to zoom &nbsp;•&nbsp; Right-drag to pan</div>
<div class="badge" id="voxelCount">Building harbor…</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- helpers ---------- */
function hashRand(x, y, z) {
  const n = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453123;
  return n - Math.floor(n);
}

class VoxelBuilder {
  constructor() { this.map = new Map(); }
  set(x, y, z, color) { this.map.set(`${x}|${y}|${z}`, color); }
  build(castShadow = true) {
    const geo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
    const mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
    const mesh = new THREE.InstancedMesh(geo, mat, this.map.size);
    const dummy = new THREE.Object3D();
    const col = new THREE.Color();
    let i = 0;
    for (const [key, color] of this.map) {
      const [x, y, z] = key.split('|').map(Number);
      dummy.position.set(x, y, z);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      mesh.setColorAt(i, col.setHex(color));
      i++;
    }
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = castShadow;
    mesh.receiveShadow = true;
    return mesh;
  }
}

function boxFill(builder, x1, y1, z1, x2, y2, z2, color) {
  for (let x = x1; x <= x2; x++)
    for (let y = y1; y <= y2; y++)
      for (let z = z1; z <= z2; z++) builder.set(x, y, z, color);
}

/* ---------- scene ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd8f0);
scene.fog = new THREE.Fog(0xaee2ff, 95, 190);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 400);
const HOME_POS = new THREE.Vector3(38, 27, 44);
const HOME_TARGET = new THREE.Vector3(0, 3, 0);
camera.position.copy(HOME_POS);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(HOME_TARGET);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 14;
controls.maxDistance = 130;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.65;

scene.add(new THREE.HemisphereLight(0xbfefff, 0x8a6b4a, 1.15));

const sun = new THREE.DirectionalLight(0xffe8b0, 1.9);
sun.position.set(32, 52, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55; sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55; sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 10; sun.shadow.camera.far = 160;
sun.shadow.bias = -0.0004;
scene.add(sun);

/* ---------- world builder ---------- */
const world = new VoxelBuilder();

/* water */
const WATER = [0x1f7ab8, 0x2a8acd, 0x1b6fa8, 0x3590cc];
for (let x = -42; x <= 42; x++) {
  for (let z = -12; z <= 42; z++) {
    const r = hashRand(x, -1, z);
    world.set(x, -1, z, r < 0.10 ? 0x8fd3ec : WATER[Math.floor(r * 4) % 4]);
  }
}

/* land / town side */
const GRASS = [0x4fae4a, 0x57b84f, 0x48a844, 0x5fc05a];
for (let x = -42; x <= 42; x++) {
  for (let z = -40; z <= -13; z++) {
    let c;
    const dxp = x + 8, dzp = z + 18;
    if (x >= -3 && x <= -1) c = hashRand(x, 0, z) > 0.5 ? 0xdcc08a : 0xd2b48c;           // path
    else if (dxp * dxp + dzp * dzp < 25) c = 0xb9b0a0;                                    // plaza
    else c = GRASS[Math.floor(hashRand(x, 0, z) * 4) % 4];
    world.set(x, 0, z, c);
    if (hashRand(x, 1, z) > 0.968 && !(x >= -3 && x <= -1)) {
      world.set(x, 1, z, hashRand(x, 2, z) > 0.5 ? 0xff6fa5 : 0xffd94d); // flowers
    }
  }
}

/* small eastern island */
for (let dx = -6; dx <= 6; dx++) {
  for (let dz = -5; dz <= 5; dz++) {
    const d2 = dx * dx + dz * dz;
    if (d2 <= 36) {
      world.set(32 + dx, 0, 8 + dz,
        d2 > 28 ? 0xe6c98a : (hashRand(dx, 0, dz) > 0.5 ? 0x57b84f : 0x4fae4a));
    }
  }
}
world.set(28, 1, 6, 0x8d8d8d); world.set(29, 1, 5, 0x9a9a9a);

/* quay wall */
for (let x = -42; x <= 42; x++) {
  if (x >= -11 && x <= -7) continue; // main dock opening
  world.set(x, 0, -13, 0x8d8d8d);
  world.set(x, 1, -13, hashRand(x, 1, -13) > 0.5 ? 0x9a9a9a : 0x848484);
}

/* crates & barrels */
function crateWorld(x, y, z, size = 2) {
  for (let dy = 0; dy < size; dy++)
    for (let dx = 0; dx < size; dx++)
      for (let dz = 0; dz < size; dz++)
        world.set(x + dx, y + dy, z + dz, dy === size - 1 ? 0x9a6b3f : 0xb98a55);
}
function barrelWorld(x, y, z) {
  for (let dy = 0; dy < 2; dy++)
    for (let dx = 0; dx < 2; dx++)
      for (let dz = 0; dz < 2; dz++)
        world.set(x + dx, y + dy, z + dz, dy === 1 ? 0x8a5a2e : 0x6b4423);
}

/* docks */
function buildPier(x1, x2, z1, z2) {
  for (let x = x1; x <= x2; x++)
    for (let z = z1; z <= z2; z++)
      world.set(x, 1, z, [0x8b5a2b, 0x9c6b36, 0x7a4e26][Math.floor(hashRand(x, 1, z) * 3) % 3]);
  for (let z = z1 + 1; z <= z2; z += 4) {
    world.set(x1, 0, z, 0x5d3a1a);
    world.set(x2, 0, z, 0x5d3a1a);
  }
}
buildPier(-10, -8, -13, 8);      // main pier
buildPier(13, 15, -13, -3);      // east pier
crateWorld(-9, 2, -6, 2);
crateWorld(-9, 2, 5, 1);
barrelWorld(-10, 2, 2);
barrelWorld(13, 2, -6);
crateWorld(14, 2, -11, 1);
world.set(-9, 2, 0, 0x333333); world.set(-9, 3, 0, 0x333333); world.set(-9, 4, 0, 0xffd94d); // pier lamp
world.set(-10, 2, 7, 0x222222); world.set(-8, 2, 7, 0x222222); // bollards
world.set(-10, 2, -12, 0x222222); world.set(-8, 2, -12, 0x222222);

function buildPerson(x, y, z, shirt) {
  world.set(x, y, z, 0x334155);
  world.set(x, y + 1, z, shirt);
  world.set(x, y + 2, z, 0xf2c48d);
  world.set(x, y + 3, z, 0xe8b84b);
}
buildPerson(-9, 2, 4, 0xe85d4a);
buildPerson(-9, 2, -2, 0x4a90d9);
buildPerson(14, 2, -4, 0x3e9b4f);
buildPerson(-2, 1, -18, 0x9c5ac8);

/* houses */
function buildHouse(cx, cz, w, d, h, wall, roof) {
  const x0 = cx - Math.floor(w / 2), x1 = cx + Math.floor(w / 2);
  const z0 = cz - Math.floor(d / 2), z1 = cz + Math.floor(d / 2);
  for (let y = 1; y <= h; y++)
    for (let x = x0; x <= x1; x++)
      for (let z = z0; z <= z1; z++) world.set(x, y, z, wall);
  world.set(cx, 1, z1, 0x5d3a1a);
  world.set(cx, 2, z1, 0x6b4423);
  world.set(x0 + 1, 2, z1, 0xffd94d);
  world.set(x1 - 1, 2, z1, 0xffd94d);
  if (h >= 3) { world.set(x0 + 1, 3, z1, 0xbee3ff); world.set(x1 - 1, 3, z1, 0xbee3ff); }
  world.set(x0, 2, cz, 0xffd94d);
  world.set(x1, 2, cz, 0xffd94d);
  for (let layer = 0; layer < 3; layer++) {
    for (let x = x0 + layer; x <= x1 - layer; x++)
      for (let z = z0 + layer; z <= z1 - layer; z++)
        world.set(x, h + 1 + layer, z, roof);
  }
  world.set(x0 + 1, h + 2, z0 + 1, 0x9e4a38);
  world.set(x0 + 1, h + 3, z0 + 1, 0x9e4a38);
  world.set(x0 + 1, h + 4, z0 + 1, 0x7a362a);
}
buildHouse(-28, -28, 6, 5, 3, 0xf3ead8, 0xc94a3a);
buildHouse(-18, -32, 6, 5, 3, 0xdbeaf2, 0x3a6fb0);
buildHouse(-6, -32, 6, 5, 4, 0xfff3d6, 0xd98a2b);
buildHouse(8, -30, 6, 5, 3, 0xe8f3e0, 0x7a8a4a);
buildHouse(20, -28, 6, 5, 3, 0xf3ead8, 0xb03a3a);
buildHouse(30, -34, 6, 5, 3, 0xdbeaf2, 0xc94a3a);
buildHouse(-32, -16, 6, 5, 3, 0xfff3d6, 0x3a6fb0);
buildHouse(26, -18, 6, 5, 4, 0xf3ead8, 0xd98a2b);
buildHouse(14, -35, 6, 5, 3, 0xe8f3e0, 0x9e4a38);

/* market stalls */
function buildStall(x, z, stripe) {
  for (let dx = 0; dx < 4; dx++)
    for (let dz = 0; dz < 3; dz++) world.set(x + dx, 1, z + dz, 0x8b5a2b);
  for (const [px, pz] of [[x, z], [x + 3, z], [x, z + 2], [x + 3, z + 2]]) {
    world.set(px, 2, pz, 0x5d3a1a); world.set(px, 3, pz, 0x5d3a1a);
  }
  for (let dx = -1; dx <= 4; dx++)
    for (let dz = -1; dz <= 3; dz++)
      world.set(x + dx, 4, z + dz, ((dx + dz) % 2 === 0) ? stripe : 0xf5f5f5);
  world.set(x + 1, 2, z + 1, 0xe85d4a);
  world.set(x + 2, 2, z + 1, 0xffd94d);
  world.set(x + 1, 2, z + 2, 0x3e9b4f);
}
buildStall(-4, -17, 0xd64545);
buildStall(4, -19, 0x2a9d8f);

/* trees */
function buildTree(x, z) {
  for (let y = 1; y <= 3; y++) world.set(x, y, z, 0x6b4423);
  for (let dx = -3; dx <= 3; dx++)
    for (let dz = -3; dz <= 3; dz++)
      for (let dy = 4; dy <= 7; dy++) {
        const dist = Math.sqrt(dx * dx + dz * dz + ((dy - 5.3) * 1.2) ** 2);
        if (dist < 3.3 && hashRand(x + dx, dy, z + dz) > 0.12)
          world.set(x + dx, dy, z + dz, hashRand(x - dx, dy, z) > 0.5 ? 0x3e9b4f : 0x4caf50);
      }
  world.set(x, 8, z, 0x3e9b4f);
}
[[-25, -20], [-15, -24], [-2, -35], [12, -36], [24, -35], [35, -20],
 [18, -16], [-38, -14], [30, 5], [34, 12], [31, 3]].forEach(([x, z]) => buildTree(x, z));

/* lighthouse */
(function buildLighthouse(x, z) {
  for (let dx = -3; dx <= 3; dx++)
    for (let dz = -3; dz <= 3; dz++)
      if (dx * dx + dz * dz <= 12) world.set(x + dx, 1, z + dz, 0x8d8d8d);
  const layers = [
    [1, 2, 5, 0xf5f5f0], [3, 4, 5, 0xc94a3a],
    [5, 6, 3, 0xf5f5f0], [7, 8, 3, 0xc94a3a],
    [9, 10, 3, 0xf5f5f0], [11, 11, 3, 0xc94a3a]
  ];
  for (const [y1, y2, size, c] of layers) {
    const h = Math.floor(size / 2);
    for (let y = y1; y <= y2; y++)
      for (let dx = -h; dx <= h; dx++)
        for (let dz = -h; dz <= h; dz++) world.set(x + dx, y, z + dz, c);
  }
  boxFill(world, x - 2, 12, z - 2, x + 2, 12, z + 2, 0x333333); // gallery
  boxFill(world, x - 1, 13, z - 1, x + 1, 13, z + 1, 0xffd94d); // lamp
  boxFill(world, x - 1, 14, z - 1, x + 1, 14, z + 1, 0x9e3a2e); // roof
  world.set(x, 15, z, 0x9e3a2e);
  world.set(x, 2, z + 2, 0x5d3a1a);
  world.set(x, 3, z + 2, 0x6b4423);
}) (-36, -26);

/* rowboat */
(function rowboat() {
  const cx = -4, cz = -4;
  for (let lz = -2; lz <= 2; lz++) {
    const xs = lz === 2 || lz === -2 ? [cx] : [cx - 1, cx, cx + 1];
    for (const x of xs) world.set(x, 0, cz + lz, 0x2a6fb0);
  }
  world.set(cx, 1, cz, 0x8b5a2b);
  world.set(cx, 1, cz - 1, 0x8b5a2b);
})();

/* buoys */
[[ -18, -6, 0xe85d4a], [18, 4, 0x3e9b4f], [-2, 26, 0xe85d4a],
 [14, 24, 0x3e9b4f], [-22, 18, 0xe85d4a], [22, 12, 0xe85d4a]]
  .forEach(([x, z, c]) => world.set(x, 0, z, c));

/* foam around the ship (ship origin below) */
const SHIP_X = 6, SHIP_Z = 14;
for (let dz = -9; dz <= 9; dz++) {
  const hw = dz <= -8 ? 1 : dz === -7 ? 2 : 3;
  if (hashRand(dz, 0, 1) > 0.25) world.set(SHIP_X + hw + 1, 0, SHIP_Z + dz, 0xeaf6ff);
  if (hashRand(dz, 1, 2) > 0.25) world.set(SHIP_X - hw - 1, 0, SHIP_Z + dz, 0xeaf6ff);
}

/* ---------- ship ---------- */
const ship = new VoxelBuilder();
const s = (lx, ly, lz, c) => ship.set(SHIP_X + lx, ly, SHIP_Z + lz, c);
const shipBox = (x1, y1, z1, x2, y2, z2, c) => {
  for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) s(x, y, z, c);
};

/* hull + deck */
for (let dz = -9; dz <= 9; dz++) {
  const hw = dz <= -8 ? 1 : dz === -7 ? 2 : 3;
  for (let x = -(hw - 1); x <= hw - 1; x++) s(x, 0, dz, 0x4a2118); // keel
  for (let x = -hw; x <= hw; x++) {
    s(x, 1, dz, 0x7a2e20);
    s(x, 2, dz, (x === hw || x === -hw) ? 0xd9a441 : 0x8e3826); // gold stripe
    s(x, 3, dz, 0x9c4130);
    s(x, 4, dz, (x === -hw || x === hw) ? 0x5d3a1a : (dz % 2 === 0 ? 0xc9a06a : 0xb98f57));
  }
}
/* bowsprit + stem / stern posts */
s(0, 5, -10, 0x6b4423); s(0, 6, -11, 0x6b4423); s(0, 7, -12, 0x6b4423); s(0, 8, -13, 0x6b4423);
s(0, 5, -9, 0x6b4423); s(0, 6, -9, 0x6b4423); s(0, 5, 9, 0x6b4423); s(0, 6, 9, 0x6b4423);

/* stern castle */
shipBox(-3, 5, 6, 3, 6, 9, 0xefe3c8);
shipBox(-3, 7, 6, 3, 7, 9, 0x5d3a1a);
for (const x of [-2, 0, 2]) { s(x, 6, 6, 0xffd94d); s(x, 6, 9, 0xffd94d); }
s(-3, 6, 7, 0xffd94d); s(3, 6, 7, 0xffd94d);
s(0, 8, 8, 0xffd94d);

/* masts + yards */
function buildMast(dz, topY, yards) {
  for (let y = 5; y <= topY; y++) s(0, y, dz, 0x6b4423);
  for (const [yy, hw] of yards)
    for (let x = -hw; x <= hw; x++) s(x, yy, dz, 0x4e2f15);
}
buildMast(-6, 18, [[9, 4], [14, 4]]);   // fore
buildMast(-1, 21, [[10, 5], [16, 5]]); // main
buildMast(6, 14, [[9, 2]]);            // mizzen

/* sails */
function addSail(dz, y1, y2, halfW) {
  for (let y = y1; y <= y2; y++) {
    const w = y === y2 ? Math.max(1, halfW - 1) : halfW;
    for (let x = -w; x <= w; x++)
      s(x, y, dz, ((x + y) % 3 === 0) ? 0xe9dec6 : 0xf7f1de);
  }
  for (let x = -halfW; x <= halfW; x++) s(x, y1, dz, 0xb84a3c); // sail foot
}
addSail(-1, 11, 15, 5); addSail(-1, 17, 20, 4);   // main
addSail(-6, 10, 13, 4); addSail(-6, 15, 17, 3);   // fore
addSail(6, 10, 12, 2);                            // mizzen
for (let i = 0; i <= 5; i++) s(0, 8 + i, -12 + i, 0xf7f1de); // jib

/* flag */
s(0, 22, -1, 0x6b4423);
s(1, 22, -1, 0xd64545); s(2, 22, -1, 0xd64545); s(3, 22, -1, 0xd64545);
s(1, 23, -1, 0xd64545); s(2, 23, -1, 0xf5f5f5);

/* deck detail */
for (const dz of [-3, 0, 3]) { s(4, 4, dz, 0x222222); s(-4, 4, dz, 0x222222); } // cannons
s(2, 5, -4, 0x8a5a2e); s(-2, 5, 2, 0x8a5a2e); s(-2, 5, -5, 0xb98a55); s(2, 5, 4, 0xb98a55);
s(-1, 6, 5, 0x4e2f15); s(0, 6, 5, 0x4e2f15); s(1, 6, 5, 0x4e2f15); s(0, 5, 5, 0x4e2f15); // wheel
s(-4, 2, -2, 0x5a5a5a); s(-4, 3, -2, 0x5a5a5a); // anchor

function shipPerson(lx, baseY, lz, shirt) {
  s(lx, baseY, lz, 0x334155);
  s(lx, baseY + 1, lz, shirt);
  s(lx, baseY + 2, lz, 0xf2c48d);
  s(lx, baseY + 3, lz, 0xe8b84b);
}
shipPerson(1, 5, -2, 0xe85d4a);
shipPerson(-1, 5, 1, 0x4a90d9);
shipPerson(0, 8, 7, 0x3e9b4f); // lookout on stern castle

/* rigging */
const V = (lx, ly, lz) => new THREE.Vector3(SHIP_X + lx, ly, SHIP_Z + lz);
const rigPairs = [
  [V(0, 21, -1), V(0, 8, -13)], [V(0, 21, -1), V(0, 8, 9)],
  [V(0, 21, -1), V(-4, 4, -1)], [V(0, 21, -1), V(4, 4, -1)],
  [V(0, 18, -6), V(0, 21, -1)], [V(0, 18, -6), V(0, 8, -13)],
  [V(0, 14, 6), V(0, 8, 9)], [V(0, 14, 6), V(-3, 4, 6)], [V(0, 14, 6), V(3, 4, 6)]
];
const rigPos = [];
for (const [a, b] of rigPairs) rigPos.push(a.x, a.y, a.z, b.x, b.y, b.z);
const rigGeo = new THREE.BufferGeometry();
rigGeo.setAttribute('position', new THREE.Float32BufferAttribute(rigPos, 3));
const rigging = new THREE.LineSegments(rigGeo, new THREE.LineBasicMaterial({ color: 0x2b2118 }));

/* ---------- clouds ---------- */
const cloudBuilder = new VoxelBuilder();
for (const [cx, cy, cz] of [[-30, 24, -20], [-10, 26, 10], [15, 25, -25], [30, 27, 5], [-20, 23, 20], [5, 27, -35], [-38, 25, 15]]) {
  for (let dx = -4; dx <= 4; dx++)
    for (let dy = -1; dy <= 1; dy++)
      for (let dz = -3; dz <= 3; dz++) {
        const d = (dx / 4.2) ** 2 + (dy / 1.6) ** 2 + (dz / 3.2) ** 2;
        if (d < 1 && hashRand(cx + dx, cy, cz + dz) > 0.12)
          cloudBuilder.set(cx + dx, cy + dy, cz + dz, hashRand(dx, dy, dz) > 0.5 ? 0xffffff : 0xf0f8ff);
      }
}

/* ---------- build meshes ---------- */
const worldMesh = world.build(true);
scene.add(worldMesh);

const shipGroup = new THREE.Group();
shipGroup.add(ship.build(true));
shipGroup.add(rigging);
scene.add(shipGroup);

const cloudGroup = new THREE.Group();
const cloudMesh = cloudBuilder.build(false);
cloudMesh.castShadow = false; cloudMesh.receiveShadow = false;
cloudGroup.add(cloudMesh);
scene.add(cloudGroup);

/* lighthouse beam */
const beamGroup = new THREE.Group();
beamGroup.position.set(-36, 13.5, -26);
const beamGeo = new THREE.CylinderGeometry(0.6, 5.5, 22, 20, 1, true);
beamGeo.translate(0, -11, 0);
const beamMat = new THREE.MeshBasicMaterial({
  color: 0xffee99, transparent: true, opacity: 0.16,
  blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide
});
const beam1 = new THREE.Mesh(beamGeo, beamMat); beam1.rotation.z = Math.PI / 2;
const beam2 = new THREE.Mesh(beamGeo, beamMat); beam2.rotation.z = -Math.PI / 2;
beamGroup.add(beam1, beam2);
scene.add(beamGroup);
const lampLight = new THREE.PointLight(0xffd9a0, 30, 45, 2);
lampLight.position.set(-36, 13.5, -26);
scene.add(lampLight);

/* gulls */
const gullMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
const gulls = [];
for (let i = 0; i < 4; i++) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.25, 0.25), gullMat);
  const wl = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.08, 0.3), gullMat); wl.position.x = -0.6;
  const wr = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.08, 0.3), gullMat); wr.position.x = 0.6;
  g.add(body, wl, wr); scene.add(g);
  gulls.push({ g, wl, wr, r: 16 + i * 5, h: 17 + i * 1.6, speed: 0.25 + i * 0.06, phase: i * 1.7 });
}

/* ---------- UI ---------- */
document.getElementById('voxelCount').textContent =
  `${(world.map.size + ship.map.size + cloudBuilder.map.size).toLocaleString()} voxels`;
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.copy(HOME_POS); controls.target.copy(HOME_TARGET);
});
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = `Auto-rotate: ${controls.autoRotate ? 'On' : 'Off'}`;
});

/* ---------- animate ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  shipGroup.position.y = Math.sin(t * 1.2) * 0.18;           // gentle bobbing
  cloudGroup.position.x = Math.sin(t * 0.07) * 4;             // drifting clouds
  cloudGroup.position.z = Math.cos(t * 0.05) * 2;
  beamGroup.rotation.y = t * 0.45;                            // lighthouse sweep
  lampLight.intensity = 26 + Math.sin(t * 2.2) * 8;

  for (const gull of gulls) {
    const a = t * gull.speed + gull.phase;
    gull.g.position.set(Math.cos(a) * gull.r, gull.h + Math.sin(t * 1.3 + gull.phase) * 1.2, Math.sin(a) * gull.r);
    gull.g.rotation.y = -a;
    const flap = Math.sin(t * 9 + gull.phase) * 0.6;
    gull.wl.rotation.z = flap; gull.wr.rotation.z = -flap;
  }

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