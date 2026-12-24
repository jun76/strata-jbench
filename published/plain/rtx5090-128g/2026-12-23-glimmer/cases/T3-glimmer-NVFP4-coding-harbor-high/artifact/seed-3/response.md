Here's a complete single-file voxel harbor scene — paste it into one HTML file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>A Sailing Ship Calling at a Harbor — Voxel Scene</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; overflow: hidden; height: 100%; }
  body {
    font-family: "Segoe UI", system-ui, -apple-system, Arial, sans-serif;
    background: #8ecfee; color: #1d3557;
  }
  #scene { position: fixed; inset: 0; }
  canvas { display: block; }

  .panel {
    position: fixed; top: 16px; left: 16px; z-index: 10;
    max-width: 360px; padding: 16px 18px;
    background: rgba(255,255,255,.86);
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,.7); border-radius: 16px;
    box-shadow: 0 12px 32px rgba(20,50,80,.22);
  }
  .badge {
    display: inline-block; font-size: 11px; font-weight: 800;
    letter-spacing: .12em; color: #fff; background: #2a7fbf;
    padding: 5px 9px; border-radius: 999px;
  }
  .panel h1 { margin: 10px 0 6px; font-size: 27px; line-height: 1.1; }
  .panel p { margin: 0 0 14px; font-size: 14px; line-height: 1.5; color: #415a77; }
  .actions { display: flex; gap: 8px; flex-wrap: wrap; }
  button {
    border: 0; cursor: pointer; font: inherit; font-size: 13px; font-weight: 700;
    padding: 9px 12px; border-radius: 10px; color: #fff; background: #2a7fbf;
    box-shadow: 0 4px 12px rgba(42,127,191,.32);
  }
  button:hover { filter: brightness(1.07); transform: translateY(-1px); }
  button.secondary { background: #f1f5f9; color: #24425f; box-shadow: 0 4px 12px rgba(30,60,90,.12); }

  .hint {
    position: fixed; left: 50%; bottom: 16px; transform: translateX(-50%);
    z-index: 10; padding: 9px 14px; border-radius: 999px;
    background: rgba(15,35,55,.78); color: #eaf6ff; font-size: 13px; font-weight: 600;
    backdrop-filter: blur(8px); white-space: nowrap;
  }
  @media (max-width: 640px) {
    .panel { max-width: calc(100vw - 32px); padding: 13px 15px; }
    .panel h1 { font-size: 21px; }
    .hint { font-size: 12px; max-width: calc(100vw - 24px); white-space: normal; text-align: center; }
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
<div id="scene"></div>

<div class="panel">
  <span class="badge">VOXEL HARBOR · THREE.JS</span>
  <h1>A Sailing Ship<br>Calling at a Harbor</h1>
  <p>A tiny voxel port — a three-masted ship, lighthouse, dock, market stalls and houses, bobbing on a sunny sea.</p>
  <div class="actions">
    <button id="spinBtn">⏸ Auto-spin: On</button>
    <button id="resetBtn" class="secondary">⟲ Reset view</button>
  </div>
</div>
<div class="hint">Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene / Camera ---------- */
const container = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecfee);
scene.fog = new THREE.Fog(0x8ecfee, 85, 165);

const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(-30, 21, 32);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 12;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.7;

scene.add(new THREE.HemisphereLight(0xffffff, 0x5a7d5a, 0.95));
const sun = new THREE.DirectionalLight(0xffffff, 1.65);
sun.position.set(35, 46, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55; sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55; sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 130;
sun.shadow.bias = -0.0005;
scene.add(sun);

/* ---------- Voxel helpers ---------- */
let seed = 1234567;
function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }

function setV(map, x, y, z, c) { map.set(`${x}|${y}|${z}`, { x, y, z, c }); }
function fillBox(map, x1, y1, z1, x2, y2, z2, c) {
  for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) for (let z = z1; z <= z2; z++) setV(map, x, y, z, c);
}
function voxelsToMesh(map, opts = {}) {
  const voxels = Array.from(map.values());
  const mesh = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshLambertMaterial({ color: 0xffffff }),
    voxels.length
  );
  const dummy = new THREE.Object3D(), col = new THREE.Color();
  voxels.forEach((v, i) => {
    dummy.position.set(v.x, v.y, v.z); dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    col.setHex(v.c); mesh.setColorAt(i, col);
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = opts.shadow !== false;
  mesh.receiveShadow = opts.shadow !== false;
  return mesh;
}

const voxMap = new Map();
const islandDist = (x, z) => { const dx = (x - 13) / 4.5, dz = (z + 17) / 3.8; return dx * dx + dz * dz; };

function addBarrel(x, z, baseY) {
  setV(voxMap, x, baseY, z, 0x9c6644);
  setV(voxMap, x, baseY + 1, z, 0x6e4423);
  setV(voxMap, x, baseY + 2, z, 0x9c6644);
}
function addCrate(x, y, z) { setV(voxMap, x, y, z, 0xc08a4a); }
function addPerson(x, z, shirt, pants, hat) {
  setV(voxMap, x, 2, z, pants); setV(voxMap, x, 3, z, shirt);
  setV(voxMap, x, 4, z, 0xf2c29b); setV(voxMap, x, 5, z, hat);
}
function addLamp(x, z) {
  setV(voxMap, x, 2, z, 0x4e342e); setV(voxMap, x, 3, z, 0x4e342e); setV(voxMap, x, 4, z, 0xffd93d);
}

/* ---------- Base: sea, land, island ---------- */
for (let x = -38; x <= 38; x++) for (let z = -28; z <= 28; z++) {
  setV(voxMap, x, -1, z, (x + z) % 2 ? 0x6e7f8d : 0x7d8fa0);
  const d = islandDist(x, z);
  if (x >= 18) setV(voxMap, x, 1, z, x === 18 ? 0xe6c98a : ((x + z) % 3 === 0 ? 0x55ac43 : 0x63b54b));
  else if (d <= 1) setV(voxMap, x, 1, z, d > 0.72 ? 0xe6c98a : 0x63b54b);
  else {
    const h = ((x + 40) * 31 + (z + 40) * 17) % 4;
    setV(voxMap, x, 0, z, [0x1e7bb0, 0x2a93c6, 0x3598db, 0x2471a3][h]);
  }
}
// Sparkles + island foam
for (let i = 0; i < 95; i++) {
  const x = -36 + Math.floor(rnd() * 52), z = -26 + Math.floor(rnd() * 52);
  if (x < 18 && islandDist(x, z) > 1.15 && !(z >= -2 && z <= 2 && x >= 6)) setV(voxMap, x, 1, z, rnd() < .5 ? 0xffffff : 0x9fd8ef);
}
for (let x = 8; x <= 18; x++) for (let z = -22; z <= -12; z++) {
  const d = islandDist(x, z);
  if (d > 0.95 && d < 1.28) setV(voxMap, x, 1, z, 0xffffff);
}
// Sun
for (let dx = -2; dx <= 2; dx++) for (let dy = -2; dy <= 2; dy++) for (let dz = -2; dz <= 2; dz++)
  if (dx*dx + dy*dy + dz*dz <= 5) setV(voxMap, -30 + dx, 24 + dy, -24 + dz, (dx||dy||dz) ? 0xffd93d : 0xffb300);

/* ---------- Mountains ---------- */
function mountain(cx, cz, baseHalf, height) {
  for (let lv = 0; lv < height; lv++) {
    const half = baseHalf - lv; if (half < 0) break;
    fillBox(voxMap, Math.max(-38, cx-half), 1+lv, Math.max(-28, cz-half),
            Math.min(38, cx+half), 1+lv, Math.min(28, cz+half),
            lv === 0 ? 0x5fa84f : (lv === height-1 ? 0xf5f5f5 : 0x7f8c8d));
  }
}
mountain(-24, -26, 5, 4); mountain(-34, 20, 4, 3); mountain(36, -26, 4, 3); mountain(-12, -27, 3, 2);

/* ---------- Paths ---------- */
for (let x = 20; x <= 34; x++) setV(voxMap, x, 1, 0, 0xb08d57);
for (let z = -20; z <= 19; z++) setV(voxMap, 27, 1, z, 0xb08d57);

/* ---------- Houses ---------- */
function addHouse(cx, cz, w, d, wallH, wallColor, roofColor, opts = {}) {
  const x1 = cx - Math.floor(w/2), x2 = x1 + w - 1;
  const z1 = cz - Math.floor(d/2), z2 = z1 + d - 1;
  const yBase = 2, yTop = yBase + wallH - 1;
  fillBox(voxMap, x1, yBase, z1, x2, yTop, z2, wallColor);
  fillBox(voxMap, x1, yBase, z1, x2, yBase, z2, 0x8d6e63);
  setV(voxMap, cx, yBase, z2, 0x4e342e);
  if (wallH > 1) setV(voxMap, cx, yBase + 1, z2, 0x4e342e);
  const winY = yBase + 1;
  if (w >= 4) {
    setV(voxMap, x1+1, winY, z2, 0xbfe3f2); setV(voxMap, x2-1, winY, z2, 0xbfe3f2);
    setV(voxMap, x1+1, winY, z1, 0xbfe3f2); setV(voxMap, x2-1, winY, z1, 0xbfe3f2);
  } else setV(voxMap, cx, winY, z1, 0xbfe3f2);
  if (wallH >= 4) { setV(voxMap, x1+1, yTop, z2, 0xbfe3f2); setV(voxMap, x2-1, yTop, z2, 0xbfe3f2); }
  setV(voxMap, x2, winY, cz, 0xbfe3f2);
  let rx1 = x1-1, rx2 = x2+1, rz1 = z1-1, rz2 = z2+1, ry = yTop + 1;
  while (rx1 <= rx2 && rz1 <= rz2) { fillBox(voxMap, rx1, ry, rz1, rx2, ry, rz2, roofColor); rx1++; rx2--; rz1++; rz2--; ry++; }
  let chimney = null;
  if (opts.chimney) {
    const chX = x2 - 1, chZ = z1 + 1;
    for (let y = yTop + 1; y <= yTop + 4; y++) setV(voxMap, chX, y, chZ, 0x7d4a3a);
    setV(voxMap, chX, yTop + 5, chZ, 0x4e342e);
    chimney = { x: chX, z: chZ, topY: yTop + 4 };
  }
  return chimney;
}
const chimneyA = addHouse(25, -17, 6, 5, 4, 0xf2e8cf, 0xc0392b, { chimney: true });
addHouse(32, -9, 5, 5, 3, 0x7fb3d5, 0x34495e);
addHouse(23, -8, 5, 4, 3, 0xe5989b, 0xd3542f);
addHouse(31, 3, 6, 5, 4, 0xf7dc6f, 0xc0392b);
addHouse(23, 6, 5, 4, 3, 0xfef9e7, 0x2980b9);
addHouse(32, 14, 5, 5, 4, 0xa9cce3, 0xc0392b);
addHouse(23, 17, 5, 5, 3, 0xf5b7b1, 0x5d6d7e);
addHouse(32, 22, 5, 4, 3, 0xd2b4de, 0xd3542f);

/* ---------- Trees ---------- */
function addTree(x, z) {
  fillBox(voxMap, x, 2, z, x, 4, z, 0x6b4226);
  fillBox(voxMap, x-1, 5, z-1, x+1, 5, z+1, 0x3e9e4f);
  fillBox(voxMap, x-1, 6, z-1, x+1, 6, z+1, 0x4caf50);
  setV(voxMap, x-2, 6, z, 0x3e9e4f); setV(voxMap, x+2, 6, z, 0x3e9e4f);
  setV(voxMap, x, 6, z-2, 0x3e9e4f); setV(voxMap, x, 6, z+2, 0x3e9e4f);
  setV(voxMap, x, 7, z, 0x4caf50); setV(voxMap, x-1, 7, z, 0x4caf50); setV(voxMap, x+1, 7, z, 0x4caf50);
  setV(voxMap, x, 7, z-1, 0x4caf50); setV(voxMap, x, 7, z+1, 0x4caf50); setV(voxMap, x, 8, z, 0x66bb6a);
  setV(voxMap, x+1, 6, z+1, 0xe74c3c); setV(voxMap, x-1, 5, z, 0xe74c3c);
}
[[28,-12],[27,10],[20,12],[35,-18],[35,8],[21,-13]].forEach(([x,z]) => addTree(x, z));

/* ---------- Lighthouse ---------- */
for (let y = 2; y <= 9; y++) fillBox(voxMap, 12, y, -18, 13, y, -17, Math.floor((y-2)/2) % 2 === 0 ? 0xf5f0e6 : 0xc0392b);
fillBox(voxMap, 12, 10, -18, 13, 10, -17, 0xffd93d);
fillBox(voxMap, 12, 11, -18, 13, 11, -17, 0x2c3e50);
setV(voxMap, 12, 12, -18, 0x2c3e50); setV(voxMap, 12, 13, -18, 0xf4d03f);
setV(voxMap, 12, 2, -17, 0x4e342e); setV(voxMap, 12, 3, -17, 0x4e342e);
[[9,-15],[17,-19],[10,-21],[16,-14]].forEach(([x,z]) => setV(voxMap, x, 2, z, 0x8d9ba5));

/* ---------- Dock ---------- */
for (let x = 6; x <= 19; x++) for (let z = -2; z <= 2; z++) setV(voxMap, x, 1, z, x % 2 ? 0x8a5a33 : 0x9c6b3f);
[6,10,14,18].forEach(px => [-3,3].forEach(pz => { setV(voxMap, px, 0, pz, 0x4e342e); setV(voxMap, px, 1, pz, 0x4e342e); }));
[6,18].forEach(px => { for (let y = 2; y <= 4; y++) setV(voxMap, px, y, -3, 0x4e342e); });
[9,17].forEach(lx => { setV(voxMap, lx, 2, -3, 0x4e342e); setV(voxMap, lx, 3, -3, 0xffd93d); setV(voxMap, lx, 4, -3, 0x2c3e50); });
for (let x = 7; x <= 17; x++) setV(voxMap, x, 4, -3, [0xe74c3c, 0xf1c40f, 0x3498db, 0x2ecc71][x % 4]);
[[7,-2],[7,2],[18,-2],[18,2]].forEach(([x,z]) => setV(voxMap, x, 2, z, 0x2c3e50));
addCrate(8, 2, 1); addCrate(8, 3, 1); addCrate(9, 2, 1);
addCrate(16, 2, -1); addCrate(16, 3, -1);
addBarrel(12, -1, 2); addBarrel(13, 0, 2); addBarrel(12, 2, 2);
setV(voxMap, 17, 2, 1, 0x2c3e50); setV(voxMap, 17, 3, 1, 0x2c3e50);
setV(voxMap, 16, 2, 1, 0x2c3e50); setV(voxMap, 18, 2, 1, 0x2c3e50);
addPerson(11, 1, 0xc0392b, 0x2e5a88, 0xf1c40f);
addPerson(15, -1, 0x27ae60, 0x34495e, 0xffffff);
addPerson(21, -1, 0x2980b9, 0x6b4226, 0xe74c3c);

/* ---------- Market stall ---------- */
[[19,-4],[23,-4],[19,-2],[23,-2]].forEach(([x,z]) => { setV(voxMap, x, 2, z, 0x6b4226); setV(voxMap, x, 3, z, 0x6b4226); });
fillBox(voxMap, 20, 2, -3, 22, 2, -3, 0xc08a4a);
setV(voxMap, 20, 3, -3, 0x2ecc71); setV(voxMap, 21, 3, -3, 0xff8c42); setV(voxMap, 22, 3, -3, 0xe74c3c);
for (let x = 19; x <= 23; x++) for (let z = -4; z <= -2; z++) setV(voxMap, x, 4, z, x % 2 ? 0xc0392b : 0xf8f6ee);

/* ---------- Town props ---------- */
addLamp(20, 2); addLamp(29, 8); addLamp(34, -4);
[[20,-22],[34,20],[19,24]].forEach(([x,z]) => setV(voxMap, x, 2, z, 0x8d9ba5));
[[0,-13],[-15,12],[-22,6],[2,14]].forEach(([x,z]) => setV(voxMap, x, 1, z, 0x8d9ba5));
addBarrel(-2, -10, 1); addBarrel(5, -13, 1);

scene.add(voxelsToMesh(voxMap));

/* ---------- The sailing ship ---------- */
const shipVox = new Map();
const setS = (x, y, z, c) => setV(shipVox, x, y, z, c);
const hwAt = x => x >= 9 ? 0 : x === 8 ? 1 : x === 7 ? 2 : x === -9 ? 2 : 3;

for (let x = -9; x <= 9; x++) {
  const hw = hwAt(x), hwB = (x === 9 || x === 8) ? 0 : hw - 1;
  for (let z = -hwB; z <= hwB; z++) setS(x, 0, z, 0x5d2f1e);
  for (let z = -hw; z <= hw; z++) setS(x, 1, z, 0xa03a2a);
  for (let z = -hw; z <= hw; z++) setS(x, 2, z, 0x6e3b26);
  for (let z = -hw; z <= hw; z++) setS(x, 3, z, Math.abs(z) === hw ? 0x5d3a1a : (x % 2 ? 0xbf945c : 0xd2a679));
}
for (let x = -7; x <= 7; x += 2) { setS(x, 2, 3, 0xf4d03f); setS(x, 2, -3, 0xf4d03f); }
// Stern castle + cabin
for (let x = -9; x <= -7; x++) for (let z = -2; z <= 2; z++)
  setS(x, 4, z, (z === 2 || z === -2 || x === -9) ? 0xf2e8cf : 0xd2a679);
setS(-8, 4, 2, 0xbfe3f2); setS(-8, 4, -2, 0xbfe3f2); setS(-9, 4, 1, 0xbfe3f2); setS(-9, 4, -1, 0xbfe3f2);
fillBox(shipVox, 3, 4, -1, 5, 5, 1, 0xf7e8c9);
fillBox(shipVox, 3, 6, -1, 5, 6, 1, 0x9c6b3f);
setS(4, 4, 1, 0xbfe3f2); setS(4, 4, -1, 0xbfe3f2); setS(5, 4, 0, 0xbfe3f2);
setS(8, 4, 0, 0xd2a679); setS(9, 4, 0, 0xd2a679);
setS(2, 4, 1, 0xc08a4a); setS(-3, 4, 1, 0xc08a4a); setS(-3, 4, -1, 0x9c6644); setS(-3, 5, -1, 0x6e4423);
// Masts + sails
function addMast(x, h) { for (let y = 4; y < 4 + h; y++) setS(x, y, 0, 0x5d3a1a); setS(x, 4 + h, 0, 0xf4d03f); }
addMast(0, 15); addMast(6, 13); addMast(-7, 11);
function addSail(mastX, yB, yT, maxHalf, stripe) {
  for (let y = yB; y <= yT; y++) {
    const hw = Math.round(maxHalf * (1 - ((y - yB) / Math.max(1, yT - yB)) * 0.35));
    for (let z = -hw; z <= hw; z++) {
      let c = 0xfbf8ef;
      if (y === yB && stripe) c = 0xd3542f;
      else if (y % 3 === 0) c = 0xe6ddd0;
      else if (Math.abs(z) === hw) c = 0xdfe3dc;
      setS(mastX, y, z, c);
    }
  }
  const topHw = Math.round(maxHalf * 0.65);
  for (let z = -topHw - 1; z <= topHw + 1; z++) setS(mastX, yT + 1, z, 0x5d3a1a);
}
addSail(0, 5, 7, 5, true); addSail(0, 9, 13, 4, true);
addSail(6, 4, 6, 4, true); addSail(6, 8, 12, 3, true);
addSail(-7, 4, 5, 3, true); addSail(-7, 7, 10, 2, true);
// Bowsprit, jib, rigging
setS(10, 4, 0, 0x5d3a1a); setS(11, 5, 0, 0x5d3a1a); setS(12, 5, 0, 0x5d3a1a); setS(13, 6, 0, 0x5d3a1a);
[[7,6],[8,6],[7,7],[8,7],[7,8],[7,9]].forEach(([x,y]) => setS(x, y, 0, 0xfbf8ef));
function rig(x1, y1, x2, y2) {
  const steps = Math.max(Math.abs(x2-x1), Math.abs(y2-y1));
  for (let i = 1; i <= steps; i++) setS(Math.round(x1 + (x2-x1)*i/steps), Math.round(y1 + (y2-y1)*i/steps), 0, 0x2f3640);
}
rig(0, 19, 10, 4); rig(0, 19, -9, 4); rig(6, 17, 10, 4); rig(-7, 15, -9, 4); rig(-7, 15, 0, 19);
setS(-9, 5, 2, 0xffd93d); setS(-9, 5, -2, 0xffd93d);
// Wake foam
for (let x = -13; x <= -10; x++) for (let z = -1; z <= 1; z++) if ((x + z) % 2) setS(x, 0, z, 0xf2f7f7);

const shipGroup = new THREE.Group();
shipGroup.add(voxelsToMesh(shipVox));
const flagVox = new Map();
for (let y = 0; y <= 1; y++) for (let z = 0; z <= 2; z++) setV(flagVox, 0, y, z, y === 1 ? 0xc0392b : 0xf8f6ee);
const flagGroup = new THREE.Group();
flagGroup.add(voxelsToMesh(flagVox));
flagGroup.position.set(0, 18, 0);
shipGroup.add(flagGroup);
shipGroup.position.set(-9, 0, 1);
scene.add(shipGroup);

/* ---------- Rowboat ---------- */
const boatVox = new Map();
for (let x = -2; x <= 2; x++) {
  setV(boatVox, x, 0, 0, 0x4e342e);
  setV(boatVox, x, 1, -1, 0x6e3b26); setV(boatVox, x, 1, 1, 0x6e3b26); setV(boatVox, x, 1, 0, 0x8a5a33);
}
setV(boatVox, -1, 2, 0, 0xc08a4a); setV(boatVox, 1, 2, 0, 0xc08a4a);
setV(boatVox, 3, 1, 0, 0x6e3b26); setV(boatVox, 2, 2, 1, 0x5d3a1a); setV(boatVox, 2, 2, -1, 0x5d3a1a);
const rowboatGroup = new THREE.Group();
rowboatGroup.add(voxelsToMesh(boatVox));
rowboatGroup.position.set(4, 0, -9);
rowboatGroup.rotation.y = 0.45;
scene.add(rowboatGroup);

/* ---------- Clouds, gulls, lighthouse beam, smoke ---------- */
function makeCloudMesh(cx, cy, cz, w) {
  const map = new Map();
  for (let x = 0; x < w; x++) for (let z = 0; z <= 2; z++) setV(map, x, 0, z, 0xeaf2f8);
  for (let x = 1; x < w - 1; x++) for (let z = 0; z <= 2; z++) setV(map, x, 1, z, 0xffffff);
  [1, Math.floor(w/2), w-2].forEach(x => setV(map, x, 2, 1, 0xffffff));
  setV(map, 2, 2, 0, 0xffffff); setV(map, w-3, 2, 2, 0xffffff);
  const m = voxelsToMesh(map, { shadow: false }); m.position.set(cx, cy, cz); return m;
}
const clouds = [];
[[-28,20,-22,8],[-8,21,-16,7],[14,19,14,9],[30,22,-8,6],[-18,20,16,7]].forEach(([cx,cy,cz,w]) => {
  const c = makeCloudMesh(cx, cy, cz, w); clouds.push(c); scene.add(c);
});

function createGull() {
  const g = new THREE.Group();
  const white = new THREE.MeshLambertMaterial({ color: 0xffffff });
  g.add(new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.35, 0.4), white));
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.35, 0.35), white); head.position.set(0.8, 0.15, 0); g.add(head);
  const beak = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.12, 0.12), new THREE.MeshLambertMaterial({ color: 0xff8c42 }));
  beak.position.set(1.1, 0.12, 0); g.add(beak);
  const geo = new THREE.BoxGeometry(1.5, 0.12, 0.55);
  const wl = new THREE.Group(); const wm1 = new THREE.Mesh(geo, white); wm1.position.x = -0.75; wl.add(wm1); g.add(wl);
  const wr = new THREE.Group(); const wm2 = new THREE.Mesh(geo, white); wm2.position.x = 0.75; wr.add(wm2); g.add(wr);
  g.userData = { wl, wr }; return g;
}
const gulls = [];
for (let i = 0; i < 4; i++) {
  const g = createGull(); scene.add(g);
  gulls.push({ mesh: g, radius: 12 + i * 2, height: 13 + i * 1.2, speed: 0.32 + i * 0.04, offset: i * 2.1 });
}

const beamPivot = new THREE.Group();
beamPivot.position.set(12.5, 10.5, -17.5);
const beam = new THREE.Mesh(
  new THREE.ConeGeometry(3.5, 12, 20, 1, true),
  new THREE.MeshBasicMaterial({ color: 0xfff3a0, transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })
);
beam.rotation.z = -Math.PI / 2; beam.position.x = -6;
beamPivot.add(beam); scene.add(beamPivot);

const smokePuffs = [];
if (chimneyA) for (let i = 0; i < 6; i++) {
  const p = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 0.7, depthWrite: false }));
  p.position.set(chimneyA.x, chimneyA.topY + 1, chimneyA.z);
  scene.add(p); smokePuffs.push(p);
}

/* ---------- UI ---------- */
const spinBtn = document.getElementById('spinBtn');
let spinning = true;
function setSpin(on) {
  spinning = on; controls.autoRotate = on;
  spinBtn.textContent = on ? '⏸ Auto-spin: On' : '▶ Auto-spin: Off';
}
spinBtn.addEventListener('click', () => setSpin(!spinning));
controls.addEventListener('start', () => { if (spinning) setSpin(false); });
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(-30, 21, 32); controls.target.set(0, 2, 0); controls.update();
});

/* ---------- Animation ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 1.1) * 0.16;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.022;
  shipGroup.rotation.x = Math.sin(t * 0.7 + 1.3) * 0.016;
  flagGroup.rotation.y = Math.sin(t * 3.2) * 0.35;
  rowboatGroup.position.y = Math.sin(t * 1.4 + 2) * 0.12;
  rowboatGroup.rotation.z = Math.sin(t * 1.2 + 2) * 0.03;
  clouds.forEach((c, i) => { c.position.x += 0.018 + i * 0.003; if (c.position.x > 46) c.position.x = -46; });
  gulls.forEach(g => {
    const a = t * g.speed + g.offset;
    g.mesh.position.set(Math.cos(a) * g.radius, g.height + Math.sin(t * 1.3 + g.offset) * 0.9, Math.sin(a) * g.radius * 0.65 - 2);
    g.mesh.rotation.y = -a;
    const flap = Math.sin(t * 9 + g.offset * 3) * 0.55;
    g.mesh.userData.wl.rotation.z = flap; g.mesh.userData.wr.rotation.z = -flap;
  });
  if (chimneyA) smokePuffs.forEach((p, i) => {
    const phase = (t * 0.28 + i / 6) % 1;
    p.position.set(chimneyA.x + phase * 3.5, chimneyA.topY + 1 + phase * 4.5, chimneyA.z + phase * 0.8);
    const s = 0.7 + phase * 1.4; p.scale.set(s, s, s); p.material.opacity = 0.7 * (1 - phase);
  });
  beamPivot.rotation.y = t * 0.8;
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

