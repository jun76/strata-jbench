Paste this into a single HTML file and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Harbor Call — Voxel Sailing Ship</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; overflow: hidden; font-family: "Segoe UI", system-ui, Arial, sans-serif; background: #87c5e8; }
  canvas { position: fixed; inset: 0; display: block; }
  .panel {
    position: fixed; z-index: 10; pointer-events: none;
    background: rgba(10, 24, 38, 0.55);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.22);
    border-radius: 16px;
    color: #fff;
    box-shadow: 0 12px 32px rgba(0,0,0,0.25);
  }
  #titlePanel { top: 18px; left: 18px; padding: 16px 18px; max-width: 360px; }
  #titlePanel .eyebrow { font-size: 11px; letter-spacing: 0.22em; text-transform: uppercase; color: #ffd97a; font-weight: 700; }
  #titlePanel h1 { margin: 6px 0 4px; font-size: 30px; line-height: 1.05; letter-spacing: 0.02em; }
  #titlePanel p { margin: 0; font-size: 13px; line-height: 1.45; color: rgba(255,255,255,0.88); }
  .chip { display: inline-block; margin-top: 10px; padding: 5px 9px; border-radius: 999px; background: rgba(255,255,255,0.14); font-size: 11px; font-weight: 700; letter-spacing: 0.08em; }
  #toolbar { top: 18px; right: 18px; padding: 10px; display: flex; gap: 8px; pointer-events: auto; }
  button {
    appearance: none; border: 1px solid rgba(255,255,255,0.25); color: #fff;
    background: rgba(255,255,255,0.12); border-radius: 999px;
    padding: 9px 13px; font-size: 13px; font-weight: 700; cursor: pointer;
  }
  button:hover { background: rgba(255,255,255,0.24); }
  button.active { background: #ffd97a; color: #243042; border-color: #ffd97a; }
  #hint { left: 50%; bottom: 18px; transform: translateX(-50%); padding: 10px 16px; font-size: 13px; white-space: nowrap; }
  #hint b { color: #ffd97a; }
  #credit { right: 18px; bottom: 18px; padding: 9px 12px; font-size: 12px; color: rgba(255,255,255,0.85); }
  @media (max-width: 720px) {
    #titlePanel h1 { font-size: 24px; }
    #credit { display: none; }
    #hint { font-size: 11px; padding: 8px 10px; }
  }
</style>
</head>
<body>

<div class="panel" id="titlePanel">
  <div class="eyebrow">Voxel Diorama</div>
  <h1>Harbor Call</h1>
  <p>A sailing ship moored at a wooden pier — lighthouse, cottages, trees, waves and drifting clouds.</p>
  <span class="chip">LIVE 3D • DRAG TO EXPLORE</span>
</div>

<div class="panel" id="toolbar">
  <button id="dayNightBtn" type="button">🌙 Night</button>
  <button id="rotateBtn" type="button">⟳ Auto-orbit</button>
  <button id="resetBtn" type="button">⌖ Reset view</button>
</div>

<div class="panel" id="hint"><b>Drag</b> orbit &nbsp;•&nbsp; <b>Scroll</b> zoom &nbsp;•&nbsp; <b>Right-drag</b> pan</div>
<div class="panel" id="credit">Procedural voxels • Three.js</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene / Camera ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c5e8);
scene.fog = new THREE.Fog(0x87c5e8, 75, 165);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(28, 18, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 12;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotateSpeed = 1.1;

/* ---------- Lights ---------- */
const sun = new THREE.DirectionalLight(0xfff2cc, 1.35);
sun.position.set(30, 42, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -60; sun.shadow.camera.right = 60;
sun.shadow.camera.top = 60; sun.shadow.camera.bottom = -60;
sun.shadow.camera.far = 140; sun.shadow.bias = -0.0005;
scene.add(sun);

const hemi = new THREE.HemisphereLight(0xbfe3ff, 0x6a5a3a, 0.9);
scene.add(hemi);

const lanternLights = [];
[[-10, 3.6, 4], [6, 3.6, 4], [-15, 10.6, 20]].forEach(p => {
  const l = new THREE.PointLight(0xffc766, 0, 14, 1.8);
  l.position.set(...p); scene.add(l); lanternLights.push(l);
});

/* ---------- Voxel helpers ---------- */
const staticVoxels = [], shipVoxels = [], waterData = [];

function pick(arr, x, y = 0, z = 0) {
  return arr[Math.abs(x * 7 + y * 11 + z * 13) % arr.length];
}
function addVoxel(arr, x, y, z, color) { arr.push({ x, y, z, color }); }
function addBox(arr, x0, y0, z0, x1, y1, z1, color) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      for (let z = z0; z <= z1; z++) addVoxel(arr, x, y, z, color);
}

function buildInstanced(voxels) {
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ roughness: 0.95, metalness: 0 }),
    voxels.length
  );
  const dummy = new THREE.Object3D(), col = new THREE.Color();
  voxels.forEach((v, i) => {
    dummy.position.set(v.x, v.y, v.z); dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    col.setHex(v.color); mesh.setColorAt(i, col);
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}

/* ---------- Deep water ---------- */
for (let x = -42; x <= 44; x++)
  for (let z = -30; z <= 30; z++)
    addVoxel(staticVoxels, x, -2, z, 0x1d5b8a);

/* ---------- Land ---------- */
const grass = [0x5aa84a, 0x64b957, 0x4da047, 0x71c25e];
for (let x = -48; x <= -12; x++) {
  for (let z = -24; z <= 24; z++) {
    let color;
    if (x >= -15) color = 0xe6cf96;
    else if ((x >= -30 && x <= -14 && z >= -1 && z <= 1) || (x >= -24 && x <= -23 && z >= -12 && z <= 12))
      color = pick([0x9a9a92, 0x8f8f85, 0xa3a398], x, 0, z);
    else color = pick(grass, x, 0, z);
    addVoxel(staticVoxels, x, 0, z, color);
    if (x === -48 || x === -12 || z === -24 || z === 24)
      addVoxel(staticVoxels, x, -1, z, 0x6e4f33);
  }
}

function addHill(cx, cz, radius, maxH) {
  for (let dx = -radius; dx <= radius; dx++) for (let dz = -radius; dz <= radius; dz++) {
    const dist = Math.hypot(dx, dz); if (dist > radius) continue;
    const h = Math.round(maxH * (1 - dist / (radius + 1))); if (h <= 0) continue;
    const x = cx + dx, z = cz + dz;
    if (x < -48 || x > -12 || z < -24 || z > 24) continue;
    for (let y = 1; y <= h; y++)
      addVoxel(staticVoxels, x, y, z, dist > radius * 0.7 ? 0x8d8d84 : pick(grass, x, y, z));
  }
}
addHill(-42, -18, 8, 4);
addHill(-40, 18, 7, 3);
addHill(-24, -20, 6, 2);

/* ---------- Houses ---------- */
function makeHouse(cx, cz, w, d, h, wall, roof) {
  const x0 = cx - Math.floor(w / 2), x1 = x0 + w - 1;
  const z0 = cz - Math.floor(d / 2), z1 = z0 + d - 1;
  for (let y = 1; y <= h; y++) {
    for (let x = x0; x <= x1; x++) {
      for (const z of [z0, z1]) {
        let col = pick([wall, wall, 0xd8cfc0], x, y, z);
        if (z === z1 && x === cx && y <= 2) col = 0x6b4426;
        else if (y === 2 && ((x - x0) % 2 === 1)) col = 0xffd95e;
        addVoxel(staticVoxels, x, y, z, col);
      }
    }
    for (let z = z0 + 1; z <= z1 - 1; z++) {
      for (const x of [x0, x1]) {
        let col = pick([wall, wall, 0xd8cfc0], x, y, z);
        if (y === 2 && ((z - z0) % 2 === 1)) col = 0xffd95e;
        addVoxel(staticVoxels, x, y, z, col);
      }
    }
  }
  let inset = 0;
  while (x1 - inset >= x0 + inset && z1 - inset >= z0 + inset) {
    const y = h + 1 + inset;
    for (let x = x0 + inset; x <= x1 - inset; x++)
      for (let z = z0 + inset; z <= z1 - inset; z++)
        addVoxel(staticVoxels, x, y, z, inset % 2 ? 0x8e3b28 : roof);
    inset++;
  }
  addBox(staticVoxels, cx + 1, h + 1, cz - 1, cx + 1, h + 2, cz - 1, 0x8a8a8a);
}
makeHouse(-33, -10, 6, 5, 3, 0xf2e6c8, 0xb23a2a);
makeHouse(-27,  6, 6, 5, 3, 0xf7f3e8, 0x3e7cb8);
makeHouse(-38,  8, 5, 5, 3, 0xe8d9b0, 0x7a4a2b);
makeHouse(-22, -10, 5, 4, 3, 0xf2e6c8, 0xb23a2a);
makeHouse(-30, 16, 6, 5, 3, 0xf7f3e8, 0x3e7cb8);
makeHouse(-24,  0, 7, 6, 4, 0xeedbb0, 0x4a6aa8);

/* ---------- Trees, crates, barrels ---------- */
function makeTree(x, z) {
  addBox(staticVoxels, x, 1, z, x, 3, z, 0x6b4426);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) for (let y = 4; y <= 6; y++) {
    if (y === 6 && Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;
    if ((dx * 3 + dz * 5 + y * 2) % 4 === 0 && y === 4) continue;
    addVoxel(staticVoxels, x + dx, y, z + dz, pick([0x3f8a3a, 0x4da047, 0x5aa84a], x + dx, y, z + dz));
  }
  addVoxel(staticVoxels, x, 7, z, 0x3f8a3a);
}
[[-20,-15],[-35,2],[-18,12],[-40,-5],[-20,18],[-14,-14]].forEach(([x,z]) => makeTree(x,z));

function makeCrate(x, z, baseY) {
  for (let dx = 0; dx <= 1; dx++) for (let dz = 0; dz <= 1; dz++)
    for (let dy = 0; dy <= 1; dy++)
      addVoxel(staticVoxels, x + dx, baseY + dy, z + dz, dy ? 0xa87c4a : 0xc99a5e);
}
function makeBarrel(x, z, baseY) {
  addVoxel(staticVoxels, x, baseY, z, 0x8a5a32);
  addVoxel(staticVoxels, x, baseY + 1, z, 0x6b4426);
}
makeCrate(-7, 4, 1); makeCrate(2, 4, 1); makeCrate(4, 4, 1);
makeBarrel(-4, 4, 1); makeBarrel(7, 4, 1); makeBarrel(-9, 4, 1);

/* ---------- Lighthouse ---------- */
addBox(staticVoxels, -18, 1, 18, -12, 1, 22, 0x8d8d84);
for (let y = 2; y <= 8; y++) {
  const rect = y <= 5 ? [[-16,-14],[19,21]] : [[-15,-14],[19,20]];
  for (let x = rect[0][0]; x <= rect[0][1]; x++)
    for (let z = rect[1][0]; z <= rect[1][1]; z++)
      addVoxel(staticVoxels, x, y, z, y % 2 ? 0xd93a2b : 0xf5f2e8);
}
addBox(staticVoxels, -15, 9, 19, -14, 9, 20, 0x2b2b2b);
addVoxel(staticVoxels, -15, 10, 20, 0xffd95e);
addVoxel(staticVoxels, -14, 10, 20, 0xffd95e);
addVoxel(staticVoxels, -15, 11, 20, 0x2b2b2b);

/* ---------- Pier ---------- */
for (let x = -12; x <= 8; x++) for (let z = 3; z <= 5; z++)
  addVoxel(staticVoxels, x, 0, z, (x + z) % 2 ? 0x96643a : 0x8a5a32);
for (let x = -12; x <= 8; x += 4) for (const z of [3, 5])
  addVoxel(staticVoxels, x, -1, z, 0x5d3c22);
for (const [lx] of [[-10], [6]]) {
  addBox(staticVoxels, lx, 1, 4, lx, 2, 4, 0x2b2b2b);
  addVoxel(staticVoxels, lx, 3, 4, 0xffd95e);
  addVoxel(staticVoxels, lx, 4, 4, 0x2b2b2b);
}
for (const [x,z] of [[-12,3],[-12,5],[8,3],[8,5]]) addVoxel(staticVoxels, x, 1, z, 0x2b2b2b);

/* ---------- Islands, rocks, buoys, dinghy ---------- */
for (let x = 28; x <= 38; x++) for (let z = -14; z <= -6; z++)
  addVoxel(staticVoxels, x, 0, z, pick([0xe6cf96, 0x8d8d84], x, 0, z));
for (let x = 30; x <= 36; x++) for (let z = -12; z <= -8; z++)
  addVoxel(staticVoxels, x, 1, z, 0x5aa84a);
addBox(staticVoxels, 33, 2, -10, 33, 2, -10, 0x5aa84a);
makeTree(33, -10);
for (let x = 18; x <= 28; x++) for (let z = 18; z <= 24; z++)
  addVoxel(staticVoxels, x, 0, z, 0xe6cf96);
addBox(staticVoxels, 21, 1, 20, 25, 1, 22, 0x8d8d84);

[[15,12],[-5,-14],[22,-18]].forEach(([x,z]) => addVoxel(staticVoxels, x, 0, z, 0x8d8d84));
[[10,-12],[-2,-18]].forEach(([x,z]) => {
  addVoxel(staticVoxels, x, 0, z, 0xd93a2b);
  addVoxel(staticVoxels, x, 1, z, 0xf5f2e8);
});
addBox(staticVoxels, 12, 0, -10, 15, 0, -10, 0x7b4b2c);
addVoxel(staticVoxels, 13, 1, -10, 0xf3ead3);

/* ---------- Ship ---------- */
const halfProfile = { '-9':1, '-8':1, '-7':1, '-6':2, '-5':2, '-4':2, '-3':2, '-2':2, '-1':2, 0:2, 1:2, 2:2, 3:2, 4:2, 5:2, 6:2, 7:2, 8:1, 9:1 };
for (let x = -9; x <= 9; x++) {
  const half = halfProfile[x];
  for (let y = 0; y <= 1; y++) for (let z = -half; z <= half; z++) {
    let col = y === 0 ? 0x3a2a1d : (Math.abs(z) === half ? 0x8e3b28 : 0x7b4b2c);
    addVoxel(shipVoxels, x, y, z, col);
  }
  for (let z = -half; z <= half; z++) addVoxel(shipVoxels, x, 2, z, 0xc9a86a);
  if (x >= -8 && x <= 8) { addVoxel(shipVoxels, x, 3, -half, 0x5d3c22); addVoxel(shipVoxels, x, 3, half, 0x5d3c22); }
}
addBox(shipVoxels, -9, 3, -1, -6, 3, 1, 0x5d3c22);
addBox(shipVoxels, -9, 4, -1, -9, 4, 1, 0x5d3c22);
addBox(shipVoxels, -9, 4, 1, -6, 4, 1, 0x5d3c22);
addBox(shipVoxels, -9, 4, -1, -6, 4, -1, 0x5d3c22);
addBox(shipVoxels, 7, 3, -1, 7, 3, 1, 0x5d3c22);
addBox(shipVoxels, 8, 3, 0, 9, 3, 0, 0x5d3c22);
for (const x of [-3, 0, 3]) addVoxel(shipVoxels, x, 3, 1, 0x2b2b2b);
addBox(shipVoxels, 4, 3, -1, 5, 3, 0, 0xc99a5e);
addVoxel(shipVoxels, 9, 2, 2, 0x2b2b2b);

const masts = [{ x: 6, top: 11 }, { x: 1, top: 13 }, { x: -6, top: 9 }];
masts.forEach(({ x, top }) => {
  addBox(shipVoxels, x, 3, 0, x, top, 0, 0x6b4426);
  addVoxel(shipVoxels, x, top + 1, 0, 0x2b2b2b);
});
[[10,3,9],[7,4,8],[12,-3,5],[8,-2,4],[8,-9,-3],[6,-8,-4]].forEach(([y,x0,x1]) =>
  addBox(shipVoxels, x0, y, 0, x1, y, 0, 0x5d3c22));

function makeSail(cx, topY, bottomY, topHalf, bottomHalf) {
  for (let y = bottomY; y < topY; y++) {
    const t = (y - bottomY + 1) / (topY - bottomY);
    const half = Math.max(0, Math.round(bottomHalf + (topHalf - bottomHalf) * t));
    for (let dx = -half; dx <= half; dx++)
      addVoxel(shipVoxels, cx + dx, y, 0, (dx % 2 === 0 && y % 2 === 0) ? 0xe6d3ae : 0xf3ead3);
  }
}
makeSail(6, 10, 6, 3, 2);  makeSail(6, 7, 3, 2, 1);
makeSail(1, 12, 8, 4, 3);  makeSail(1, 8, 3, 3, 2);
makeSail(-6, 8, 5, 3, 2);  makeSail(-6, 6, 3, 2, 1);

/* ---------- Build meshes ---------- */
scene.add(buildInstanced(staticVoxels));

const shipGroup = new THREE.Group();
shipGroup.add(buildInstanced(shipVoxels));
scene.add(shipGroup);

const rigPairs = [
  [6,11,0, 9,3,0], [6,11,0, -9,4,0], [1,13,0, 9,3,0], [1,13,0, -9,4,0],
  [1,13,0, 1,3,2], [1,13,0, 1,3,-2], [-6,9,0, 9,3,0], [-6,9,0, -9,4,0],
  [3,10,0, 3,3,2], [9,10,0, 9,3,-2], [-3,12,0, -3,3,-2], [5,12,0, 5,3,2]
];
const rigPos = new Float32Array(rigPairs.flat());
const rig = new THREE.LineSegments(
  new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(rigPos, 3)),
  new THREE.LineBasicMaterial({ color: 0x1c1c1c })
);
shipGroup.add(rig);

const flags = [];
masts.forEach(({ x, top }, i) => {
  const g = new THREE.Group(); g.position.set(x, top + 1, 0);
  const mat = new THREE.MeshStandardMaterial({ color: i === 1 ? 0xd93a2b : 0x2b6fd9, roughness: 0.8 });
  const a = new THREE.Mesh(new THREE.BoxGeometry(1, 0.7, 0.15), mat); a.position.set(0.5, 0, 0);
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.7, 0.15), mat); b.position.set(1.45, 0, 0);
  g.add(a, b); shipGroup.add(g); flags.push({ group: g, phase: i * 1.3 });
});

/* ---------- Animated water ---------- */
const isLand = (x, z) => x >= -48 && x <= -12 && z >= -24 && z <= 24;
const isPier = (x, z) => x >= -12 && x <= 8 && z >= 3 && z <= 5;
const isEast = (x, z) => x >= 28 && x <= 38 && z >= -14 && z <= -6;
const isNorth = (x, z) => x >= 18 && x <= 28 && z >= 18 && z <= 24;
for (let x = -42; x <= 44; x++) for (let z = -30; z <= 30; z++) {
  if (isLand(x, z) || isPier(x, z) || isEast(x, z) || isNorth(x, z)) continue;
  waterData.push({ x, z, color: pick([0x2e7fc2, 0x358fd0, 0x2b6cb0, 0x3aa0d8], x, 0, z) });
}
const waterMesh = new THREE.InstancedMesh(
  new THREE.BoxGeometry(1, 1, 1),
  new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0 }),
  waterData.length
);
{
  const dummy = new THREE.Object3D(), col = new THREE.Color();
  waterData.forEach((w, i) => {
    dummy.position.set(w.x, -1, w.z); dummy.updateMatrix();
    waterMesh.setMatrixAt(i, dummy.matrix);
    col.setHex(w.color); waterMesh.setColorAt(i, col);
  });
  waterMesh.instanceMatrix.needsUpdate = true;
  if (waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate = true;
  waterMesh.receiveShadow = true;
}
scene.add(waterMesh);

/* ---------- Clouds ---------- */
const cloudVoxels = [];
[[-30,20,-12,6],[-8,22,-18,7],[14,21,12,6],[30,20,-10,5],[-18,23,14,5],[24,22,20,5]].forEach(([cx, cy, cz, w]) => {
  for (let dx = 0; dx < w; dx++) for (let dz = 0; dz <= 2; dz++) for (let dy = 0; dy <= 1; dy++) {
    if ((dx * 3 + dz * 5 + dy * 2) % 3 === 0) continue;
    cloudVoxels.push({ x: cx + dx, y: cy + dy, z: cz + dz, color: pick([0xffffff, 0xeef6ff, 0xddeeff], cx + dx, cy + dy, cz + dz) });
  }
});
const clouds = buildInstanced(cloudVoxels);
clouds.castShadow = false; clouds.receiveShadow = false;
scene.add(clouds);

/* ---------- Lighthouse beam, stars, birds ---------- */
const beamMat = new THREE.MeshBasicMaterial({ color: 0xffee99, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false });
const beamPivot = new THREE.Group(); beamPivot.position.set(-15, 10.2, 20);
const cone = new THREE.Mesh(new THREE.ConeGeometry(1.3, 9, 20, 1, true), beamMat);
cone.rotation.z = Math.PI / 2; cone.position.x = 4.5;
beamPivot.add(cone); scene.add(beamPivot);

const starGeo = new THREE.BufferGeometry();
{
  const pts = [];
  for (let i = 0; i < 450; i++) {
    const a = Math.random() * Math.PI * 2, r = 85 + Math.random() * 10, y = 18 + Math.random() * 55;
    pts.push(Math.cos(a) * r, y, Math.sin(a) * r);
  }
  starGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts), 3));
}
const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 1.4, sizeAttenuation: false }));
stars.visible = false; scene.add(stars);

function makeBird() {
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0x222222, roughness: 0.9 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.25, 0.35), mat);
  const lw = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.12, 0.55), mat); lw.position.set(-0.75, 0, 0);
  const rw = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.12, 0.55), mat); rw.position.set(0.75, 0, 0);
  g.add(body, lw, rw); scene.add(g);
  return { group: g, lw, rw };
}
const birds = [makeBird(), makeBird(), makeBird()];

/* ---------- UI ---------- */
let isNight = false;
const dayNightBtn = document.getElementById('dayNightBtn');
const rotateBtn = document.getElementById('rotateBtn');
const resetBtn = document.getElementById('resetBtn');

function setNight(n) {
  isNight = n;
  const bg = new THREE.Color(n ? 0x0d1830 : 0x87c5e8);
  scene.background.copy(bg); scene.fog.color.copy(bg);
  sun.intensity = n ? 0.25 : 1.35; sun.color.setHex(n ? 0x8fb6ff : 0xfff2cc);
  hemi.intensity = n ? 0.25 : 0.9;
  lanternLights.forEach(l => l.intensity = n ? 12 : 0);
  beamMat.opacity = n ? 0.45 : 0.18;
  stars.visible = n;
  dayNightBtn.textContent = n ? '☀️ Day' : '🌙 Night';
  dayNightBtn.classList.toggle('active', n);
}
dayNightBtn.addEventListener('click', () => setNight(!isNight));
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.classList.toggle('active', controls.autoRotate);
});
function resetView() {
  camera.position.set(28, 18, 34); controls.target.set(0, 2, 0); controls.update();
}
resetBtn.addEventListener('click', resetView);
window.addEventListener('keydown', e => {
  if (e.key.toLowerCase() === 'n') setNight(!isNight);
  if (e.key.toLowerCase() === 'r') resetView();
});

/* ---------- Animation ---------- */
const clock = new THREE.Clock();
const dummy = new THREE.Object3D();

function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  shipGroup.position.y = Math.sin(t * 0.8) * 0.15;
  shipGroup.rotation.z = Math.sin(t * 0.8) * 0.02;
  shipGroup.rotation.x = Math.cos(t * 0.6) * 0.02;

  waterData.forEach((w, i) => {
    dummy.position.set(w.x, -1 + Math.sin(w.x * 0.35 + t * 1.4) * 0.10 + Math.cos(w.z * 0.4 + t * 1.1) * 0.08, w.z);
    dummy.updateMatrix(); waterMesh.setMatrixAt(i, dummy.matrix);
  });
  waterMesh.instanceMatrix.needsUpdate = true;

  flags.forEach(({ group, phase }) => {
    group.rotation.y = Math.sin(t * 3 + phase) * 0.35;
    group.rotation.z = Math.sin(t * 2.5 + phase) * 0.08;
  });

  clouds.position.x = Math.sin(t * 0.1) * 12;
  beamPivot.rotation.y = t * 0.5;
  if (isNight) lanternLights.forEach((l, i) => l.intensity = 12 + Math.sin(t * 10 + i) * 1.5);

  birds.forEach((bird, i) => {
    bird.group.position.set(Math.cos(t * 0.25 + i * 2.1) * 24, 13 + Math.sin(t * 0.7 + i) * 1.2, Math.sin(t * 0.25 + i * 2.1) * 18);
    bird.group.rotation.y = -t * 0.25 - i * 2.1 + Math.PI / 2;
    const flap = Math.sin(t * 9 + i * 1.7) * 0.45;
    bird.lw.rotation.z = flap; bird.rw.rotation.z = -flap;
  });

  controls.update();
  renderer.render(scene, camera);
}
animate();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
</script>
</body>
</html>
```