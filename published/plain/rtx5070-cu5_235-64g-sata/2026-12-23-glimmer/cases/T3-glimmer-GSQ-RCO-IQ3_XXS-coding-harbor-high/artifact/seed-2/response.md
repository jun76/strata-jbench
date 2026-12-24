```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { overflow: hidden; font-family: Arial, Helvetica, sans-serif; background: #8fd3ea; }
  canvas { display: block; }
  #ui {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,.92); border: 1px solid #d8d8d8;
    border-radius: 12px; padding: 14px 16px; max-width: 320px;
    box-shadow: 0 6px 20px rgba(0,0,0,.15);
  }
  #ui h1 { font-size: 20px; margin-bottom: 6px; color: #17324f; }
  #ui p { font-size: 13px; line-height: 1.45; color: #44566a; }
  .buttons { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
  button {
    border: 0; border-radius: 8px; padding: 8px 10px; cursor: pointer;
    background: #2e6fa3; color: white; font-weight: 600; font-size: 13px;
  }
  button:hover { background: #25567f; }
  button.secondary { background: #7a3a2e; }
  #hint {
    position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%);
    z-index: 10; background: rgba(0,0,0,.55); color: white;
    padding: 8px 14px; border-radius: 999px; font-size: 13px; white-space: nowrap;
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
  <h1>🚢 Voxel Harbor</h1>
  <p>A sailing ship calling at a harbor — built entirely from voxels. Drag to orbit, scroll to zoom, and right-drag to pan.</p>
  <div class="buttons">
    <button id="btnOverview">Harbor Overview</button>
    <button id="btnShip">Ship Close-Up</button>
    <button id="btnTop">Top Down</button>
    <button id="btnLight">Lighthouse</button>
    <button id="btnRotate" class="secondary">Stop Rotation</button>
  </div>
</div>
<div id="hint">Drag: orbit &nbsp;•&nbsp; Scroll: zoom &nbsp;•&nbsp; Right-drag: pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fd3ea);
scene.fog = new THREE.Fog(0x8fd3ea, 70, 130);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(30, 20, 30);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 6, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 85;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.addEventListener('start', () => {
  controls.autoRotate = false;
  document.getElementById('btnRotate').textContent = 'Start Rotation';
});

/* ---------- Lights ---------- */
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x5a6a45, 0.9));

const sun = new THREE.DirectionalLight(0xfff2d0, 1.5);
sun.position.set(25, 35, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
sun.shadow.camera.far = 100;
scene.add(sun);

/* Water base plane underneath the voxels */
const waterPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(160, 160),
  new THREE.MeshStandardMaterial({ color: 0x1d5f8a, roughness: 1 })
);
waterPlane.rotation.x = -Math.PI / 2;
waterPlane.position.y = -1.2;
waterPlane.receiveShadow = true;
scene.add(waterPlane);

/* ---------- Voxel system ---------- */
const voxelMap = new Map();

function vox(x, y, z, color) {
  voxelMap.set(`${x}|${y}|${z}`, { x, y, z, color });
}
function box(x0, y0, z0, w, h, d, color) {
  for (let x = x0; x < x0 + w; x++)
    for (let y = y0; y < y0 + h; y++)
      for (let z = z0; z < z0 + d; z++) vox(x, y, z, color);
}
function line(x1, y1, z1, x2, y2, z2, color) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
  if (steps === 0) return;
  for (let i = 0; i <= steps; i++) {
    vox(
      Math.round(x1 + (x2 - x1) * i / steps),
      Math.round(y1 + (y2 - y1) * i / steps),
      Math.round(z1 + (z2 - z1) * i / steps),
      color
    );
  }
}

const C = {
  darkHull: '#263244', redStripe: '#b03030', white: '#eef1f2',
  deck: '#c69a55', darkWood: '#4a331f', wood: '#8a5a2b', woodDark: '#6b4526',
  sail: '#fffdf0', sailShade: '#f3ecd9', sailSeam: '#dccfb2',
  gold: '#d9a441', yellow: '#ffd94a', water: '#2e7fb8', waterLight: '#5bb8e0',
  grass: '#5a8a3c', grassLight: '#6fa04a', sand: '#d9c07a', brick: '#b45a3d',
  crate: '#b07a3a', green: '#3f7a2e', leaf: '#4a8a34'
};

/* ---------- Water ---------- */
for (let x = -30; x <= 30; x++) {
  for (let z = -18; z <= 18; z++) {
    if (z >= 9 && z <= 12 && x >= -22 && x <= 26) continue; // dock
    vox(x, 0, z, C.water);
    if ((x * 7 + z * 13) % 9 === 0) vox(x, 1, z, C.waterLight);
  }
}

/* ---------- Land & dock ---------- */
for (let x = -28; x <= 28; x++) {
  for (let z = 13; z <= 24; z++) {
    vox(x, 0, z, '#3d5a2a');
    vox(x, 1, z, z === 13 ? C.sand : ((x + z) % 2 ? C.grass : C.grassLight));
  }
  vox(x, 1, 25, C.grass);
}
for (let x = -22; x <= 26; x++) {
  for (let z = 9; z <= 12; z++) {
    vox(x, 0, z, C.woodDark);
    vox(x, 1, z, x % 2 ? C.wood : '#79502a');
    if (z === 9 || z === 12) vox(x, 2, z, '#5a3a22'); // dock edge posts
  }
}
/* Distant hills */
for (let x = -30; x <= 30; x += 2) {
  const h = 3 + Math.floor(Math.abs(Math.sin(x * 0.35)) * 3);
  box(x, 2, 26, 2, h, 2, '#4a6a3a');
  box(x, 2 + h, 26, 2, 1, 2, '#5f7f45');
}

/* ---------- Houses ---------- */
function makeHouse(cx, cz, w, d, h, wall, roof) {
  const x0 = cx - Math.floor(w / 2), z0 = cz - Math.floor(d / 2);
  for (let x = x0; x < x0 + w; x++)
    for (let z = z0; z < z0 + d; z++)
      for (let y = 2; y < 2 + h; y++) vox(x, y, z, wall);
  for (let x = x0 + 1; x < x0 + w - 1; x += 2) vox(x, 3, z0, C.yellow);
  vox(cx, 2, z0, '#5a3a22'); // door
  box(x0, 2 + h, z0, w, 1, d, roof);
  if (w > 4) box(x0 + 1, 3 + h, z0 + 1, w - 2, 1, d - 2, roof);
  if (w > 6) box(x0 + 2, 4 + h, z0 + 2, w - 4, 1, d - 4, roof);
}
makeHouse(-20, 18, 7, 5, 4, '#e8dcc0', '#9a3a2e');
makeHouse(-10, 19, 6, 5, 3, '#d9a05a', '#7a3a2e');
makeHouse(2, 18, 8, 6, 5, '#f0e6d0', '#7a4a2e');
makeHouse(13, 19, 6, 5, 4, '#cfa07a', '#8a2f2f');
makeHouse(24, 19, 6, 5, 3, '#e6d3b3', '#9a3a2e');

/* ---------- Trees, crates, barrels, lamps, people ---------- */
function tree(x, z) {
  box(x, 2, z, 1, 3, 1, '#5a3a22');
  box(x - 1, 5, z - 1, 3, 2, 3, C.green);
  vox(x, 8, z, C.leaf);
}
tree(-26, 16); tree(-4, 22); tree(8, 23); tree(18, 16); tree(-15, 22); tree(27, 16);

function crate(x, z) { box(x, 2, z, 2, 2, 2, C.crate); }
crate(-18, 10); crate(5, 11); crate(12, 10); crate(-2, 11);
box(5, 4, 11, 2, 1, 2, '#9a6a35'); // stacked crate

function barrel(x, z) {
  box(x, 2, z, 2, 2, 2, '#7a4a22');
  vox(x, 4, z, '#5a3a22');
}
barrel(-5, 10); barrel(15, 11); barrel(20, 10); barrel(-13, 11);

function lamp(x, z) {
  box(x, 2, z, 1, 3, 1, '#333333');
  vox(x, 5, z, C.yellow);
}
lamp(-15, 11); lamp(0, 11); lamp(15, 11);

function person(x, z, color) {
  vox(x, 2, z, color);
  vox(x, 3, z, '#f0c090');
}
person(-10, 10, '#2e6fa3'); person(10, 10, '#a02a2a'); person(-20, 10, '#3f7a2e'); person(8, 10, '#e8dcc0');

/* ---------- Lighthouse ---------- */
for (let y = 2; y <= 9; y++) {
  const col = (y === 4 || y === 7 || y === 9) ? '#c03030' : '#f2f2f2';
  box(24, y, 9, 3, 1, 3, col);
}
box(24, 10, 9, 3, 1, 3, C.yellow);
box(24, 11, 9, 3, 1, 3, '#8a2f2f');
vox(25, 12, 10, '#8a2f2f');
vox(24, 5, 11, C.yellow); vox(26, 5, 11, C.yellow);

/* ---------- Small boat ---------- */
box(-20, 1, -11, 5, 1, 3, '#4a331f');
box(-20, 2, -11, 5, 1, 1, '#5a3a22');
box(-20, 2, -9, 5, 1, 1, '#5a3a22');
box(-18, 3, -10, 1, 3, 1, '#5a3a22');
box(-19, 4, -10, 2, 2, 1, C.sail);

/* ---------- Ship hull ---------- */
const hullWidths = {12:1,11:2,10:3,9:4,8:5,7:6,6:6,5:6,4:6,3:6,2:6,1:6,0:6,-1:6,-2:6,-3:6,-4:6,-5:6,-6:6,-7:5,-8:5,-9:4,-10:3,-11:2,-12:1};
for (let x = -12; x <= 12; x++) {
  const w = hullWidths[x];
  for (let z = -w; z <= w; z++) {
    vox(x, 1, z, C.darkHull);
    vox(x, 2, z, C.redStripe);
    vox(x, 3, z, C.white);
    vox(x, 4, z, C.white);
    vox(x, 5, z, C.deck);
    if (z === -w || z === w) vox(x, 6, z, '#4a331f');
  }
}
/* Bow & stern */
vox(13, 2, 0, C.gold); vox(13, 3, 0, C.gold); vox(13, 4, 0, C.gold); vox(14, 3, 0, C.gold); vox(13, 5, 0, C.darkWood);
vox(-13, 5, 0, C.darkWood); vox(-13, 6, 0, C.darkWood); vox(-13, 7, 0, C.gold);

/* Stern cabin */
box(-11, 6, -2, 5, 3, 5, '#f0e6d0');
vox(-7, 7, -1, C.yellow); vox(-7, 7, 0, C.yellow); vox(-7, 7, 1, C.yellow);
vox(-9, 7, -2, C.yellow); vox(-9, 7, 2, C.yellow); vox(-10, 7, -2, C.yellow); vox(-10, 7, 2, C.yellow);
box(-11, 9, -2, 5, 1, 5, '#8a2f2f');
box(-10, 10, -1, 3, 1, 3, '#8a2f2f');

/* Deck cargo & cannons */
box(3, 6, -2, 2, 1, 2, C.crate);
vox(-3, 6, 2, '#4a331f'); vox(-3, 7, 2, '#4a331f');
for (const x of [-5, -3, 3, 5]) { vox(x, 6, 4, '#222222'); vox(x, 6, -4, '#222222'); }

/* ---------- Masts, yards & sails ---------- */
function mast(x, top) {
  for (let y = 6; y <= top; y++) vox(x, y, 0, C.darkWood);
  vox(x, top + 1, 0, C.gold);
  vox(x + 1, top + 1, 0, '#c03030');
  vox(x + 2, top + 1, 0, '#c03030');
}
function yard(x0, x1, y) {
  for (let x = x0; x <= x1; x++) vox(x, y, 0, '#5a3a22');
}
function sailRect(x0, x1, y0, y1, z) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      vox(x, y, z, x % 3 === 0 ? C.sailSeam : (y % 2 ? C.sail : C.sailShade));
}
function tri(verticalX, bottomX, yBottom, yTop, z) {
  for (let y = yBottom; y <= yTop; y++) {
    const t = yTop === yBottom ? 0 : (y - yBottom) / (yTop - yBottom);
    const bound = Math.round(bottomX + t * (verticalX - bottomX));
    for (let x = Math.min(verticalX, bound); x <= Math.max(verticalX, bound); x++)
      vox(x, y, z, y % 2 ? C.sail : C.sailShade);
  }
}
mast(8, 14); mast(0, 16); mast(-8, 12);

yard(-4, 4, 16);  sailRect(-3, 3, 10, 15, 1);
yard(4, 12, 14);   sailRect(5, 11, 9, 13, 1);
yard(-12, -4, 12); sailRect(-11, -5, 8, 11, 1);
yard(-3, 3, 9);    sailRect(-3, 3, 6, 8, 1);
yard(4, 12, 8);    sailRect(5, 11, 6, 7, 1);

tri(8, 0, 9, 14, 1);   // jib
tri(-8, 0, 8, 12, 1);  // spanker
tri(8, 12, 5, 13, 1);  // bow sail

/* Rigging */
line(8, 15, 0, 12, 5, 0, '#333333');
line(8, 15, 0, 0, 17, 0, '#333333');
line(0, 17, 0, 12, 5, 0, '#333333');
line(0, 17, 0, -12, 6, 0, '#333333');
line(-8, 13, 0, 0, 17, 0, '#333333');
line(-8, 13, 0, -12, 6, 0, '#333333');
line(8, 15, 0, 8, 6, 5, '#333333');
line(8, 15, 0, 8, 6, -5, '#333333');
line(0, 17, 0, 0, 6, 5, '#333333');
line(0, 17, 0, 0, 6, -5, '#333333');
line(5, 2, 4, 5, 1, 9, '#333333'); // mooring rope

/* ---------- Clouds & birds ---------- */
function cloud(cx, cy, cz) {
  for (let dx = -3; dx <= 3; dx++)
    for (let dz = -2; dz <= 2; dz++)
      for (let dy = -1; dy <= 1; dy++)
        if (dx * dx / 9 + dz * dz / 4 + dy * dy <= 1.1)
          vox(cx + dx, cy + dy, cz + dz, dy === -1 ? '#e8eef2' : '#ffffff');
}
cloud(-18, 23, -8); cloud(10, 24, -12); cloud(20, 22, 6); cloud(-5, 25, 12); cloud(28, 23, -5);
[[ -12, 18, -6], [0, 19, -4], [12, 18, -8]].forEach(([x, y, z]) => {
  vox(x, y, z, '#222222'); vox(x + 1, y, z, '#222222'); vox(x, y + 1, z + 1, '#222222');
});

/* ---------- Build InstancedMeshes by color ---------- */
const groups = new Map();
for (const v of voxelMap.values()) {
  if (!groups.has(v.color)) groups.set(v.color, []);
  groups.get(v.color).push(v);
}
const geometry = new THREE.BoxGeometry(1, 1, 1);
for (const [color, list] of groups) {
  const mesh = new THREE.InstancedMesh(
    geometry,
    new THREE.MeshStandardMaterial({ color, roughness: 0.9, metalness: 0.05 }),
    list.length
  );
  const m = new THREE.Matrix4();
  list.forEach((v, i) => {
    m.setPosition(v.x, v.y, v.z);
    mesh.setMatrixAt(i, m);
  });
  mesh.instanceMatrix.needsUpdate = true;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);
}

/* ---------- View buttons ---------- */
function setView(pos, target) {
  camera.position.set(...pos);
  controls.target.set(...target);
  controls.autoRotate = false;
  document.getElementById('btnRotate').textContent = 'Start Rotation';
  controls.update();
}
document.getElementById('btnOverview').onclick = () => setView([30, 20, 30], [0, 6, 0]);
document.getElementById('btnShip').onclick = () => setView([18, 10, 14], [0, 7, 0]);
document.getElementById('btnTop').onclick = () => setView([0, 42, 0.1], [0, 0, 0]);
document.getElementById('btnLight').onclick = () => setView([32, 12, 20], [25, 6, 10]);
document.getElementById('btnRotate').onclick = () => {
  controls.autoRotate = !controls.autoRotate;
  document.getElementById('btnRotate').textContent = controls.autoRotate ? 'Stop Rotation' : 'Start Rotation';
};

/* ---------- Render loop ---------- */
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```