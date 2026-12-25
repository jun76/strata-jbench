Here is a complete single-file voxel harbor scene. Copy everything below into one `.html` file and open it in Chrome — it renders immediately and can be orbited with the mouse.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; overflow: hidden; height: 100%; font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif; background: #87CEEB; }
  #scene-container { position: fixed; inset: 0; }
  canvas { display: block; }
  .panel {
    position: fixed; top: 20px; left: 20px; z-index: 10;
    max-width: 350px; padding: 18px 20px; border-radius: 16px;
    background: rgba(255,255,255,.88); backdrop-filter: blur(10px);
    box-shadow: 0 12px 32px rgba(0,40,80,.22); color: #16324a;
  }
  .panel h1 { margin: 0 0 6px; font-size: 22px; line-height: 1.15; }
  .panel p { margin: 6px 0; font-size: 14px; line-height: 1.45; color: #3c5a70; }
  .hint { font-weight: 600; color: #16324a !important; }
  button {
    margin-top: 10px; border: 0; cursor: pointer; padding: 9px 14px;
    border-radius: 999px; background: #1e6fb8; color: #fff; font-weight: 700;
  }
  button:hover { background: #175a95; }
  .footer-hint {
    position: fixed; left: 50%; bottom: 16px; transform: translateX(-50%); z-index: 10;
    padding: 8px 14px; border-radius: 999px; background: rgba(10,30,50,.68);
    color: #fff; font-size: 13px; white-space: nowrap; backdrop-filter: blur(8px);
  }
  @media (max-width: 600px) { .panel { max-width: calc(100vw - 40px); } }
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
<div id="scene-container"></div>

<div class="panel">
  <h1>⛵ A Sailing Ship Calling at a Harbor</h1>
  <p>A 3D voxel diorama: a three-masted sailing ship bobbing beside a wooden dock, with houses, a lighthouse, market stall, buoys and drifting clouds.</p>
  <p class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</p>
  <button id="reset-view" type="button">↺ Reset view</button>
</div>
<div class="footer-hint">Voxel art • Three.js • Single HTML file</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / Scene / Camera ----------
const container = document.getElementById('scene-container');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87CEEB);
scene.fog = new THREE.Fog(0x87CEEB, 65, 135);

const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 300);
const startPos = new THREE.Vector3(21, 16, 25);
const startTarget = new THREE.Vector3(-5, 4, 2);
camera.position.copy(startPos);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(startTarget);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 65;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.addEventListener('start', () => controls.autoRotate = false);

// ---------- Lights ----------
scene.add(new THREE.HemisphereLight(0xBFE3FF, 0x8A7A5A, 0.95));
const sun = new THREE.DirectionalLight(0xFFF2CC, 2.2);
sun.position.set(25, 32, 18);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38; sun.shadow.camera.right = 38;
sun.shadow.camera.top = 38; sun.shadow.camera.bottom = -38;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 100;
sun.shadow.bias = -0.0005;
scene.add(sun);

// ---------- Voxel helpers ----------
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
const materialCache = new Map();
function getMaterial(color, emissive = false) {
  const key = emissive ? color + '-em' : color;
  if (!materialCache.has(key)) {
    materialCache.set(key, emissive
      ? new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 1.1, roughness: 0.5 })
      : new THREE.MeshStandardMaterial({ color, roughness: 0.9, metalness: 0.04 }));
  }
  return materialCache.get(key);
}
function voxel(parent, x, y, z, color, opts = {}) {
  const m = new THREE.Mesh(boxGeo, getMaterial(color, !!opts.emissive));
  m.position.set(x, y, z);
  m.castShadow = opts.cast !== false;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}
function box(parent, cx, cy, cz, w, h, d, color, opts = {}) {
  const m = new THREE.Mesh(boxGeo, getMaterial(color, !!opts.emissive));
  m.position.set(cx, cy, cz);
  m.scale.set(w, h, d);
  m.castShadow = opts.cast !== false;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}
function fill(parent, x1, y1, z1, x2, y2, z2, color) {
  for (let x = x1; x <= x2; x++)
    for (let y = y1; y <= y2; y++)
      for (let z = z1; z <= z2; z++) voxel(parent, x, y, z, color);
}
// Deterministic pseudo-random so the scene looks the same every load
let seed = 12345;
function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }

// ---------- Water ----------
const waterGroup = new THREE.Group(); scene.add(waterGroup);
const waterVoxels = [];
const waterColors = ['#1E6FB8', '#2A8AC6', '#1A5FA0', '#359AD6', '#2680BE'];
for (let x = -28; x <= 27; x++) {
  for (let z = -28; z <= 6; z++) {
    const m = voxel(waterGroup, x, 0, z, waterColors[Math.floor(rnd() * waterColors.length)], { cast: false });
    m.userData.phase = rnd() * Math.PI * 2;
    waterVoxels.push(m);
  }
}

// ---------- Land ----------
const landGroup = new THREE.Group(); scene.add(landGroup);
box(landGroup, 0, 0, 18.5, 60, 1, 23, '#6FAE4E');          // grass ground, z = 7..30
box(landGroup, 0, 1, 9.5, 60, 1, 3, '#E6C87E');           // sandy beach
for (let i = 0; i < 110; i++) {                            // grass tufts
  voxel(landGroup, Math.floor(rnd() * 58) - 29, 1, 12 + Math.floor(rnd() * 18),
    ['#5F9E45', '#7DBB55', '#69A84F'][Math.floor(rnd() * 3)], { cast: false });
}
box(landGroup, -22, 1, 28, 14, 2, 3, '#5F9E45');           // background hills
box(landGroup, 20, 1, 28, 16, 2, 3, '#5F9E45');
box(landGroup, 2, 1, 13, 6, 1, 2, '#CBB27A');              // path from dock
for (let i = 0; i < 12; i++) {                             // shoreline rocks
  const x = Math.floor(rnd() * 50) - 25;
  voxel(landGroup, x, 0, 7, '#8A9299', { cast: false });
  if (rnd() > 0.6) voxel(landGroup, x, 1, 7, '#7A838A', { cast: false });
}

function makeLamp(parent, x, baseY, z) {
  voxel(parent, x, baseY, z, '#2F3437');
  voxel(parent, x, baseY + 1, z, '#2F3437');
  voxel(parent, x, baseY + 2, z, '#FFD93D', { emissive: true });
}
function makeHouse(x, z, wall, roof) {
  box(landGroup, x, 2, z, 5, 3, 5, wall);
  box(landGroup, x, 4, z, 5, 1, 5, roof);
  box(landGroup, x, 5, z, 3, 1, 3, roof);
  voxel(landGroup, x, 6, z, roof);
  voxel(landGroup, x + 2, 5, z - 1, '#B85A4A');
  voxel(landGroup, x + 2, 6, z - 1, '#B85A4A');
  voxel(landGroup, x - 1, 2, z - 3, '#FFD93D', { emissive: true });
  voxel(landGroup, x + 1, 2, z - 3, '#FFD93D', { emissive: true });
  voxel(landGroup, x - 1, 2, z + 3, '#FFD93D', { emissive: true });
  voxel(landGroup, x + 1, 2, z + 3, '#FFD93D', { emissive: true });
  voxel(landGroup, x, 1, z - 3, '#6B4226');
  voxel(landGroup, x, 2, z - 3, '#6B4226');
}
makeHouse(-19, 19, '#F2E8D5', '#C14B3A');
makeHouse(-11, 21, '#A8C6E8', '#5B7FB8');
makeHouse(6, 19, '#F5D6A0', '#D98A3D');
makeHouse(13, 23, '#E8B4B8', '#7A6BA5');

function makeTree(x, z) {
  voxel(landGroup, x, 1, z, '#6B4226');
  voxel(landGroup, x, 2, z, '#6B4226');
  box(landGroup, x, 3.5, z, 3, 2, 3, '#3E7D32');
  voxel(landGroup, x, 5, z, '#4C9A3F');
}
makeTree(-24, 16); makeTree(-14, 25); makeTree(0, 24);
makeTree(12, 16); makeTree(26, 15); makeTree(-26, 24);

function makeStall(x, z) {
  for (const px of [x - 2, x + 2]) for (let y = 1; y <= 3; y++) voxel(landGroup, px, y, z, '#6B4226');
  box(landGroup, x, 1, z, 5, 1, 2, '#8A623F');
  for (let dx = -2; dx <= 2; dx++) for (let dz = -1; dz <= 1; dz++)
    voxel(landGroup, x + dx, 4, z + dz, dx % 2 === 0 ? '#D23A2E' : '#F5EFE0');
  voxel(landGroup, x - 1, 2, z, '#D23A2E');
  voxel(landGroup, x, 2, z, '#FFD93D');
  voxel(landGroup, x + 1, 2, z, '#4C9A3F');
}
makeStall(-9, 13);

// Lighthouse
const lhX = 22, lhZ = 24;
box(landGroup, lhX, 1, lhZ, 4, 2, 4, '#B8BFC4');
for (let y = 3; y <= 8; y++) box(landGroup, lhX, y, lhZ, 3, 1, 3, y % 2 === 0 ? '#F5F5F5' : '#D23A2E');
box(landGroup, lhX, 9, lhZ, 4, 1, 4, '#3A3F44');
box(landGroup, lhX, 10, lhZ, 2, 1, 2, '#FFD93D', { emissive: true });
box(landGroup, lhX, 11, lhZ, 2, 1, 2, '#D23A2E');
voxel(landGroup, lhX, 12, lhZ, '#D23A2E');
voxel(landGroup, lhX + 1, 12, lhZ, '#D23A2E');
const lighthouseLight = new THREE.PointLight(0xFFD93D, 28, 30, 1.5);
lighthouseLight.position.set(lhX, 10, lhZ);
scene.add(lighthouseLight);
makeLamp(landGroup, -6, 1, 12);
makeLamp(landGroup, 10, 1, 12);

// ---------- Dock / Pier ----------
const dockGroup = new THREE.Group(); scene.add(dockGroup);
box(dockGroup, 0, 2, 6, 9, 1, 14, '#8A623F');
box(dockGroup, -4, 3, 6, 1, 1, 14, '#6B4226');
box(dockGroup, 4, 3, 6, 1, 1, 14, '#6B4226');
for (const px of [-3, 0, 3]) for (const pz of [-1, 4, 9, 12]) {
  voxel(dockGroup, px, 1, pz, '#5C3620');
  voxel(dockGroup, px, 0, pz, '#4A2E1A', { cast: false });
}
for (let x = -3; x <= 3; x++) voxel(dockGroup, x, 1, 13, '#8A623F');
box(dockGroup, -2, 3, 2, 1, 1, 1, '#C9A06A');
box(dockGroup, -2, 4, 2, 1, 1, 1, '#B88F55');
box(dockGroup, -1, 3, 2, 1, 1, 1, '#C9A06A');
voxel(dockGroup, 2, 3, 9, '#A66A3A');
voxel(dockGroup, 3, 3, 9, '#A66A3A');
voxel(dockGroup, 2, 3, 10, '#8A623F');
makeLamp(dockGroup, -4, 3, 0);
makeLamp(dockGroup, 4, 3, 8);

// ---------- Sailing Ship ----------
const ship = new THREE.Group();
ship.position.set(-13, 0, -2);
scene.add(ship);

// Hull
for (let x = -8; x <= 7; x++) {
  voxel(ship, x, 1, 0, '#7E2F27');
  if (x > -8 && x < 7) { voxel(ship, x, 1, -1, '#8C362B'); voxel(ship, x, 1, 1, '#8C362B'); }
}
voxel(ship, 8, 1, 0, '#7E2F27');
for (let x = -8; x <= 7; x++) {
  const half = (x === -8 || x === 7) ? 1 : 2;
  for (let z = -half; z <= half; z++) voxel(ship, x, 2, z, '#5C3620');
}
voxel(ship, 8, 2, 0, '#5C3620'); voxel(ship, -9, 2, 0, '#5C3620');
for (let x = -8; x <= 7; x++) {
  const half = (x === -8 || x === 7) ? 1 : 2;
  for (let z = -half; z <= half; z++) voxel(ship, x, 3, z, Math.abs(z) === 2 ? '#8A5A30' : '#714527');
}
voxel(ship, 8, 3, 0, '#714527'); voxel(ship, -9, 3, 0, '#714527');
for (let x = -7; x <= 6; x++) for (let z = -1; z <= 1; z++)
  voxel(ship, x, 4, z, x % 2 === 0 ? '#C9A06A' : '#B88F55');
for (let x = -8; x <= 7; x++) { voxel(ship, x, 4, -2, '#5C3620'); voxel(ship, x, 4, 2, '#5C3620'); }
voxel(ship, 8, 4, 0, '#5C3620'); voxel(ship, -9, 4, 0, '#5C3620');

// Stern cabin + figurehead
fill(ship, -7, 5, -1, -5, 6, 1, '#8A5A2E');
fill(ship, -7, 7, -1, -5, 7, 1, '#E8D9B0');
voxel(ship, -6, 5, 2, '#FFD93D', { emissive: true });
voxel(ship, -6, 6, 2, '#FFD93D', { emissive: true });
voxel(ship, -6, 5, -2, '#FFD93D', { emissive: true });
voxel(ship, -6, 6, -2, '#FFD93D', { emissive: true });
voxel(ship, -4, 5, 0, '#FFD93D', { emissive: true });
voxel(ship, -4, 6, 0, '#FFD93D', { emissive: true });
voxel(ship, 9, 4, 0, '#F2C14E'); voxel(ship, 9, 5, 0, '#F2C14E');
voxel(ship, 10, 5, 0, '#F2C14E'); voxel(ship, 10, 6, 0, '#F2C14E');

// Masts & flags
for (const mast of [{ x: 5, top: 15 }, { x: -1, top: 18 }, { x: -6, top: 13 }]) {
  const startY = mast.x === -6 ? 8 : 5;
  for (let y = startY; y <= mast.top; y++) voxel(ship, mast.x, y, 0, '#4A2E1A');
  voxel(ship, mast.x, mast.top + 1, 0, '#F2C14E');
  voxel(ship, mast.x + 1, mast.top, 0, '#D23A2E');
  voxel(ship, mast.x + 2, mast.top, 0, '#D23A2E');
}
// Yards
for (let z = -3; z <= 3; z++) voxel(ship, 5, 12, z, '#4A2E1A');
for (let z = -5; z <= 5; z++) voxel(ship, -1, 14, z, '#4A2E1A');
for (let z = -2; z <= 2; z++) voxel(ship, -6, 11, z, '#4A2E1A');

// Sails (voxel planes, mast shows through the centre)
function makeSail(x, y1, y2, zHalf, mainColor, altColor) {
  for (let y = y1; y <= y2; y++) {
    for (let z = -zHalf; z <= zHalf; z++) {
      if (z === 0) continue;
      if (y === y1 && Math.abs(z) === zHalf) continue;
      voxel(ship, x, y, z, y % 2 === 0 ? altColor : mainColor);
    }
  }
}
makeSail(5, 8, 11, 3, '#F7F1DC', '#E8DEC3');
makeSail(5, 13, 14, 2, '#F7F1DC', '#E8DEC3');
makeSail(-1, 9, 13, 5, '#F7F1DC', '#E8DEC3');
makeSail(-1, 15, 17, 3, '#F7F1DC', '#E8DEC3');
makeSail(-6, 7, 10, 2, '#F7F1DC', '#E8DEC3');

// Bowsprit + triangular jib
for (const [x, y] of [[8, 5], [9, 5], [10, 6], [11, 6], [12, 7]]) voxel(ship, x, y, 0, '#4A2E1A');
for (const [y, x1, x2] of [[13, 5, 6], [12, 5, 7], [11, 5, 8], [10, 5, 9], [9, 5, 10]]) {
  for (let x = x1; x <= x2; x++) if (x !== 5) voxel(ship, x, y, 0, '#F7F1DC');
}

// Crew & deck cargo
function person(x, feetY, z, shirt, hat) {
  voxel(ship, x, feetY, z, '#2E3A5B');
  voxel(ship, x, feetY + 1, z, shirt);
  voxel(ship, x, feetY + 2, z, '#F1C27D');
  if (hat) voxel(ship, x, feetY + 3, z, hat);
}
person(0, 5, 1, '#2A7FB8', '#F5EFE0');
person(3, 5, -1, '#D23A2E', '#6B4226');
person(-4, 5, 0, '#E8E8E8', '#1A1A1A');
box(ship, 2, 5, 1, 1, 1, 1, '#C9A06A');
voxel(ship, 4, 5, 0, '#A66A3A'); voxel(ship, 4, 5, -1, '#A66A3A');

// Rigging
const rigPoints = [];
function rig(x1, y1, z1, x2, y2, z2) { rigPoints.push(x1, y1, z1, x2, y2, z2); }
rig(5, 15, 0, 12, 7, 0); rig(5, 15, 0, 8, 5, 0); rig(5, 15, 0, -1, 18, 0); rig(5, 15, 0, -9, 4, 0);
rig(-1, 18, 0, -6, 13, 0); rig(-1, 18, 0, 12, 7, 0); rig(-1, 18, 0, -9, 4, 0);
rig(-6, 13, 0, -9, 4, 0); rig(-6, 13, 0, 5, 15, 0);
rig(5, 14, 0, 5, 4, -2); rig(5, 14, 0, 5, 4, 2);
rig(-1, 17, 0, -1, 4, -2); rig(-1, 17, 0, -1, 4, 2);
rig(-6, 12, 0, -6, 4, -1); rig(-6, 12, 0, -6, 4, 1);
const rigGeo = new THREE.BufferGeometry();
rigGeo.setAttribute('position', new THREE.Float32BufferAttribute(rigPoints, 3));
ship.add(new THREE.LineSegments(rigGeo, new THREE.LineBasicMaterial({ color: 0x222222, transparent: true, opacity: 0.65 })));

// ---------- Bobbing buoys & rowboat ----------
const bobbers = [];
function makeBuoy(x, z) {
  const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
  voxel(g, 0, 0, 0, '#D23A2E');
  voxel(g, 0, 1, 0, '#FFD93D', { emissive: true });
  voxel(g, 0, 2, 0, '#D23A2E');
  g.userData.phase = rnd() * Math.PI * 2; bobbers.push(g);
}
makeBuoy(-6, 4); makeBuoy(7, -5); makeBuoy(-22, -9); makeBuoy(16, -9);

const rowboat = new THREE.Group(); rowboat.position.set(8, 0, 3); scene.add(rowboat);
for (let x = -2; x <= 2; x++) voxel(rowboat, x, 1, 0, '#7A4A26');
for (let x = -1; x <= 1; x++) { voxel(rowboat, x, 2, -1, '#7A4A26'); voxel(rowboat, x, 2, 1, '#7A4A26'); }
voxel(rowboat, 0, 2, 0, '#C9A06A');
voxel(rowboat, 0, 3, 0, '#2A7FB8'); voxel(rowboat, 0, 4, 0, '#F1C27D');
rowboat.userData.phase = 1.2; bobbers.push(rowboat);

// ---------- Clouds, sun, gulls ----------
const clouds = [];
function makeCloud(x, y, z) {
  const g = new THREE.Group(); g.position.set(x, y, z); scene.add(g);
  box(g, 0, 0, 0, 4, 1, 3, '#FFFFFF', { cast: false });
  box(g, -1, 1, 0, 3, 1, 2, '#FFFFFF', { cast: false });
  box(g, 2, 1, -1, 2, 1, 2, '#FFFFFF', { cast: false });
  box(g, 1, -1, 1, 2, 1, 2, '#F0F4F8', { cast: false });
  g.userData.speed = 0.6 + rnd() * 0.7; clouds.push(g);
}
makeCloud(-20, 21, -12); makeCloud(0, 23, -20); makeCloud(18, 20, -6);
makeCloud(-8, 24, 10); makeCloud(24, 22, 12);
box(scene, -26, 22, -26, 3, 3, 3, '#FFD93D', { emissive: true, cast: false });

function makeGull() {
  const g = new THREE.Group(); scene.add(g);
  voxel(g, 0, 0, 0, '#FFFFFF', { cast: false });
  voxel(g, -1, 0, 0, '#FFFFFF', { cast: false });
  voxel(g, 1, 0, 0, '#FFFFFF', { cast: false });
  voxel(g, 0, 0, 1, '#FFD93D', { cast: false });
  return g;
}
const gull1 = makeGull(), gull2 = makeGull();

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;

  for (const m of waterVoxels) m.position.y = Math.sin(t * 1.3 + m.userData.phase) * 0.12;

  ship.position.y = Math.sin(t * 0.9) * 0.22;
  ship.rotation.z = Math.sin(t * 0.7) * 0.025;
  ship.rotation.x = Math.cos(t * 0.6) * 0.015;

  for (const b of bobbers) {
    b.position.y = Math.sin(t * 1.4 + b.userData.phase) * 0.18;
    b.rotation.z = Math.sin(t * 1.1 + b.userData.phase) * 0.06;
  }

  lighthouseLight.intensity = 28 + Math.sin(t * 3) * 16;

  for (const c of clouds) {
    c.position.x += dt * c.userData.speed;
    if (c.position.x > 38) c.position.x = -38;
  }

  const a1 = t * 0.35, a2 = -t * 0.28 + 2;
  gull1.position.set(-13 + Math.cos(a1) * 9, 12 + Math.sin(t * 1.2) * 0.8, -2 + Math.sin(a1) * 6);
  gull1.rotation.y = -a1;
  gull2.position.set(-13 + Math.cos(a2) * 7, 13.5 + Math.cos(t * 1.1) * 0.8, -2 + Math.sin(a2) * 5);
  gull2.rotation.y = -a2;

  controls.update();
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
document.getElementById('reset-view').addEventListener('click', () => {
  camera.position.copy(startPos);
  controls.target.copy(startTarget);
  controls.autoRotate = true;
});
</script>
</body>
</html>
```