Paste this into a single HTML file and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #9fd6ee; }
  canvas { display: block; }
  #ui {
    position: fixed; top: 18px; left: 18px; z-index: 10;
    background: rgba(8, 28, 44, .72); color: #fff;
    padding: 14px 16px; border-radius: 12px;
    backdrop-filter: blur(8px);
    font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif;
    box-shadow: 0 8px 24px rgba(0,0,0,.25);
  }
  #ui h1 { margin: 0; font-size: 20px; letter-spacing: .3px; }
  #ui p { margin: 6px 0 0; font-size: 13px; opacity: .9; }
  .controls { display: flex; gap: 8px; margin-top: 12px; }
  button {
    cursor: pointer; border: 0; border-radius: 8px;
    padding: 8px 12px; background: #ffd76a; color: #203040;
    font-weight: 700; font-size: 13px;
  }
  button.active { background: #4aa8dd; color: #fff; }
  #hint {
    position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%);
    z-index: 10; padding: 9px 14px; border-radius: 999px;
    background: rgba(8, 28, 44, .65); color: #fff;
    font-family: system-ui, sans-serif; font-size: 13px;
    backdrop-filter: blur(6px); white-space: nowrap;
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
  <h1>⚓ Harbor Arrival</h1>
  <p>A voxel sailing ship calling at a harbor.<br>
  <span id="voxelCount"></span> voxels</p>
  <div class="controls">
    <button id="resetBtn">Reset View</button>
    <button id="rotateBtn">Auto-Rotate</button>
  </div>
</div>
<div id="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / Scene ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd6ee);
scene.fog = new THREE.Fog(0xaadcf0, 70, 145);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(28, 20, 32);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 12;
controls.maxDistance = 85;
controls.maxPolarAngle = 1.48;
controls.autoRotateSpeed = 1.0;

// ---------- Lights ----------
scene.add(new THREE.HemisphereLight(0xffffff, 0x4a7a5a, 1.05));

const sun = new THREE.DirectionalLight(0xfff2d9, 2.2);
sun.position.set(30, 42, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55;
sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55;
sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 130;
sun.shadow.bias = -0.0005;
scene.add(sun);

const lighthouseLight = new THREE.PointLight(0xffdf8a, 2.5, 28);
lighthouseLight.position.set(20, 11, 12);
scene.add(lighthouseLight);

// ---------- Voxel helpers ----------
const staticVoxels = [], shipVoxels = [], waterVoxels = [], cloudVoxels = [];

function addV(list, x, y, z, color) {
  const key = x + ',' + y + ',' + z;
  if (!list._seen) list._seen = new Set();
  if (list._seen.has(key)) return;
  list._seen.add(key);
  list.push({ x, y, z, c: color });
}

function addBox(list, x0, y0, z0, w, h, d, color) {
  for (let dx = 0; dx < w; dx++)
    for (let dy = 0; dy < h; dy++)
      for (let dz = 0; dz < d; dz++) {
        const x = x0 + dx, y = y0 + dy, z = z0 + dz;
        let c = color;
        if (Array.isArray(color))
          c = color[(((x * 31 + y * 17 + z * 13) % color.length) + color.length) % color.length];
        addV(list, x, y, z, c);
      }
}

function addLine(list, x1, y1, z1, x2, y2, z2, color) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
  if (steps === 0) { addV(list, x1, y1, z1, color); return; }
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    addV(list,
      Math.round(x1 + (x2 - x1) * t),
      Math.round(y1 + (y2 - y1) * t),
      Math.round(z1 + (z2 - z1) * t), color);
  }
}

function addCrate(list, x, y, z, s = 2) {
  addBox(list, x, y, z, s, s - 1, s, '#b07a3a');
  addBox(list, x, y + s - 1, z, s, 1, s, '#8a5a2b');
}
function addBarrel(list, x, y, z) {
  addBox(list, x, y, z, 2, 1, 2, '#8a5a2b');
  addBox(list, x, y + 1, z, 2, 1, 2, '#6b4423');
}
function addSquareSail(list, mastX, yBot, yTop, halfW) {
  for (let y = yBot; y <= yTop; y++) {
    const shrink = (y === yBot || y === yTop) ? 1 : 0;
    for (let z = -halfW + shrink; z <= halfW - shrink; z++) {
      let c = '#f3efe3';
      if (y % 2 === 0) c = '#e9e2cf';
      if ((y - yBot) % 3 === 0) c = '#d8d2b8';
      addV(list, mastX, y, z, c);
    }
  }
}

function makeInstanced(list, castShadow = true) {
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0 });
  const mesh = new THREE.InstancedMesh(geo, mat, list.length);
  const dummy = new THREE.Object3D();
  const col = new THREE.Color();
  list.forEach((v, i) => {
    dummy.position.set(v.x, v.y, v.z);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, col.set(v.c));
  });
  mesh.castShadow = castShadow;
  mesh.receiveShadow = true;
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  return mesh;
}

// ---------- Harbor land ----------
const grass = ['#5da83a', '#63b847', '#4f9c34'];
for (let x = -34; x <= 30; x++) {
  for (let z = -36; z <= -16; z++) {
    addV(staticVoxels, x, 0, z, '#7a6a44');
    const c = z >= -17 ? '#e6cf8e' : grass[(((x * 13 + z * 7) % 3) + 3) % 3];
    addV(staticVoxels, x, 1, z, c);
  }
}

// Quay / pier (north of ship)
const planks = ['#b07a3a', '#a96f33', '#c08a46'];
for (let x = -24; x <= 14; x++) {
  for (let z = -15; z <= -7; z++) {
    addV(staticVoxels, x, 1, z, planks[(((x * 7 + z * 11) % 3) + 3) % 3]);
    if (x % 3 === 0 && z % 2 === 0) addV(staticVoxels, x, 0, z, '#3d2712');
  }
}
for (let x = -24; x <= 14; x += 3) addV(staticVoxels, x, 2, -7, '#4a3016');

function lamp(x, z) {
  addBox(staticVoxels, x, 2, z, 1, 3, 1, '#2b2b2b');
  addV(staticVoxels, x, 5, z, '#ffd76a');
}
lamp(-20, -8); lamp(-8, -8); lamp(4, -8); lamp(12, -8);

addBox(staticVoxels, -22, 2, -8, 1, 5, 1, '#3d2712');
addV(staticVoxels, -22, 6, -7, '#e04030');
addV(staticVoxels, -22, 6, -6, '#e04030');
addV(staticVoxels, -22, 5, -7, '#e04030');

addCrate(staticVoxels, -20, 2, -10);
addCrate(staticVoxels, -6, 2, -9);
addBarrel(staticVoxels, -12, 2, -9);
addBarrel(staticVoxels, 6, 2, -9);
addBarrel(staticVoxels, 10, 2, -12);

// ---------- Houses ----------
function house(x, z, w, h, d, wall, roof) {
  addBox(staticVoxels, x, 2, z, w, h, d, wall);
  for (let s = 0; s < 3; s++) {
    const w2 = w - s * 2, d2 = d - s * 2;
    if (w2 <= 0 || d2 <= 0) break;
    addBox(staticVoxels, x + s, 2 + h + s, z + s, w2, 1, d2, roof);
  }
  addV(staticVoxels, x + 1, 3, z + d - 1, '#ffd76a');
  if (w > 4) addV(staticVoxels, x + w - 2, 3, z + d - 1, '#ffd76a');
  addV(staticVoxels, x + Math.floor(w / 2), 2, z + d - 1, '#6b3f1d');
  addV(staticVoxels, x + Math.floor(w / 2), 3, z + d - 1, '#6b3f1d');
  addBox(staticVoxels, x + 1, 2 + h + 1, z + 1, 1, 2, 1, '#8a8a8a');
}
house(-24, -27, 6, 4, 5, '#e8e0c8', '#a83228');
house(-13, -28, 5, 3, 5, '#d9b380', '#7a4a21');
house(-3, -27, 6, 4, 5, '#eef0f0', '#3f6fa8');
house(7, -28, 5, 3, 5, '#e8e0c8', '#a83228');
house(17, -27, 6, 4, 5, '#d9b380', '#7a4a21');

function tree(x, z) {
  addBox(staticVoxels, x, 2, z, 1, 2, 1, '#6b4423');
  addBox(staticVoxels, x - 1, 4, z - 1, 3, 2, 3, ['#3f8a2f', '#4da83a', '#35802a']);
  addV(staticVoxels, x, 6, z, '#4da83a');
}
tree(-26, -20); tree(-15, -20); tree(5, -20); tree(15, -20); tree(25, -20);

// ---------- Small rowboat ----------
for (let x = 7; x <= 11; x++) {
  const half = (x === 7 || x === 11) ? 1 : 2;
  for (let dz = -half; dz <= half; dz++) addV(staticVoxels, x, 1, -3 + dz, '#6b4423');
}
for (let x = 8; x <= 10; x++) addV(staticVoxels, x, 2, -3, '#c19a5b');
for (let y = 2; y <= 4; y++) addV(staticVoxels, 9, y, -3, '#5d3d20');
addV(staticVoxels, 9, 3, -4, '#f3efe3');
addV(staticVoxels, 9, 4, -4, '#f3efe3');

// ---------- Lighthouse island ----------
const rocks = ['#8a8a8a', '#7a7a7a', '#9a9a9a'];
for (let dx = -4; dx <= 4; dx++) {
  for (let dz = -4; dz <= 4; dz++) {
    const dist = Math.sqrt(dx * dx + dz * dz);
    if (dist > 4.5) continue;
    const height = dist < 2.2 ? 2 : 1;
    for (let y = 0; y <= height; y++) {
      const c = (y === height && dist > 2.5) ? '#e6cf8e'
        : rocks[(((dx * 7 + dz * 13) % 3) + 3) % 3];
      addV(staticVoxels, 20 + dx, y, 12 + dz, c);
    }
  }
}
for (let y = 3; y <= 9; y++)
  addBox(staticVoxels, 19, y, 11, 3, 1, 3, (y % 4 < 2) ? '#f5f5f0' : '#d94f3d');
addBox(staticVoxels, 19, 10, 11, 3, 1, 3, '#2b2b2b');
addBox(staticVoxels, 19, 11, 11, 3, 1, 3, '#ffe27a');
addBox(staticVoxels, 19, 12, 11, 3, 1, 3, '#a83228');
addV(staticVoxels, 20, 13, 12, '#a83228');
addV(staticVoxels, 20, 14, 12, '#2b2b2b');
addV(staticVoxels, 20, 14, 13, '#e04030');

// ---------- The sailing ship ----------
for (let x = -10; x <= 10; x++) {
  let half;
  if (x <= -8) half = 2;
  else if (x <= 7) half = 3;
  else if (x === 8) half = 2;
  else if (x === 9) half = 1;
  else half = 0;

  let top = 3;
  if (x >= 8) top = 4;
  if (x === 10) top = 5;
  if (x <= -9) top = 4;

  for (let z = -half; z <= half; z++) {
    for (let y = 1; y <= top; y++) {
      let c = '#7a4a21';
      if (y === 1) c = '#4a2a12';
      else if (y === top) c = '#9c6b32';
      if ((z === -half || z === half) && y === 2) c = '#5d3415';
      if ((z === -half || z === half) && y === 3 && x > -7 && x < 7) c = '#c89b4d';
      addV(shipVoxels, x, y, z, c);
    }
  }
}

// Deck
for (let x = -9; x <= 8; x++)
  for (let z = -2; z <= 2; z++)
    addV(shipVoxels, x, 4, z, ((x + z) % 2 === 0) ? '#d9b380' : '#cda671');

// Stern cabin
addBox(shipVoxels, -9, 5, -2, 4, 2, 5, '#e8e0c8');
addV(shipVoxels, -8, 5, 2, '#ffd76a');
addV(shipVoxels, -7, 5, 2, '#ffd76a');
addV(shipVoxels, -8, 5, -2, '#ffd76a');
addV(shipVoxels, -7, 5, -2, '#ffd76a');
addBox(shipVoxels, -10, 7, -3, 5, 1, 7, '#8a3324');
addBox(shipVoxels, -9, 8, -2, 4, 1, 5, '#6e271c');

// Bow deck + rails + cannons
for (let x = 7; x <= 9; x++) for (let z = -1; z <= 1; z++) addV(shipVoxels, x, 5, z, '#cda671');
for (let x = -8; x <= 7; x++) {
  addV(shipVoxels, x, 5, 3, '#4a2a12');
  addV(shipVoxels, x, 5, -3, '#4a2a12');
}
[-4, 0, 4].forEach(x => {
  addBox(shipVoxels, x, 4, 3, 1, 1, 2, '#222222');
  addBox(shipVoxels, x, 4, -5, 1, 1, 2, '#222222');
});

// Cargo
addCrate(shipVoxels, -3, 5, -1);
addCrate(shipVoxels, 2, 5, 0);
addBarrel(shipVoxels, 4, 5, -1);
addBarrel(shipVoxels, -5, 5, 1);

// Masts, yards, sails, flags
const masts = [
  { x: 6,  top: 17, bot: 8, topSail: 12, half: 3 },
  { x: 0,  top: 19, bot: 8, topSail: 13, half: 4 },
  { x: -6, top: 16, bot: 7, topSail: 11, half: 3 }
];
for (const m of masts) {
  for (let y = 4; y <= m.top; y++) addV(shipVoxels, m.x, y, 0, '#5d3d20');
  [m.bot - 1, m.topSail + 1, m.top - 2].forEach(yy => {
    for (let z = -m.half - 1; z <= m.half + 1; z++) addV(shipVoxels, m.x, yy, z, '#5d3d20');
  });
  addSquareSail(shipVoxels, m.x, m.bot, m.topSail, m.half);
  const tb = m.topSail + 2, tt = m.top - 1;
  if (tt >= tb) addSquareSail(shipVoxels, m.x, tb, tt, Math.max(1, m.half - 1));
  addV(shipVoxels, m.x, m.top, 1, '#d93a2b');
  addV(shipVoxels, m.x, m.top, 2, '#d93a2b');
  addV(shipVoxels, m.x, m.top - 1, 1, '#d93a2b');
}

// Bowsprit + triangular sails
addLine(shipVoxels, 9, 4, 0, 14, 9, 0, '#5d3d20');
addV(shipVoxels, 14, 9, 1, '#d93a2b');
for (let x = 6; x <= 14; x++) {
  const upper = 17 - (x - 6);
  for (let y = 9; y <= upper; y++)
    addV(shipVoxels, x, y, 0, (y % 2 === 0) ? '#f3efe3' : '#e9e2cf');
}
for (let x = -6; x >= -13; x--) {
  const upper = 16 - (-6 - x);
  for (let y = 9; y <= upper; y++) addV(shipVoxels, x, y, 0, '#f3efe3');
}

// Rigging
addLine(shipVoxels, 6, 17, 0, 0, 19, 0, '#222222');
addLine(shipVoxels, 0, 19, 0, -6, 16, 0, '#222222');
addLine(shipVoxels, 6, 17, 0, 14, 9, 0, '#222222');
addLine(shipVoxels, 0, 19, 0, 10, 5, 0, '#222222');
addLine(shipVoxels, -6, 16, 0, -10, 5, 0, '#222222');
addLine(shipVoxels, 0, 19, 0, 0, 4, 3, '#222222');
addLine(shipVoxels, 0, 19, 0, 0, 4, -3, '#222222');
addLine(shipVoxels, 6, 17, 0, 6, 4, 3, '#222222');
addLine(shipVoxels, -6, 16, 0, -6, 4, -3, '#222222');

// ---------- Water ----------
const waterPalette = ['#2f8fc7', '#358fc2', '#2a7fb8', '#3fa3d6', '#2673a8'];
for (let x = -38; x <= 38; x++) {
  for (let z = -10; z <= 32; z++) {
    if (x >= -24 && x <= 14 && z >= -15 && z <= -7) continue; // quay
    const dx = x - 20, dz = z - 12;
    if (dx * dx + dz * dz <= 20) continue; // lighthouse island
    let c = waterPalette[(((x * 7 + z * 13) % waterPalette.length) + waterPalette.length) % waterPalette.length];
    if (x >= -12 && x <= 12 && z >= -5 && z <= 5 && (x === -12 || x === 12 || z === -5 || z === 5)) c = '#e8f6ff';
    else if (dx * dx + dz * dz > 20 && dx * dx + dz * dz <= 30) c = '#e8f6ff';
    waterVoxels.push({ x, y: 0, z, c });
  }
}

// ---------- Clouds & birds ----------
function cloud(cx, cy, cz) {
  for (let dx = -4; dx <= 4; dx++)
    for (let dz = -3; dz <= 3; dz++)
      for (let dy = -1; dy <= 1; dy++) {
        if ((dx * dx) / 16 + (dz * dz) / 9 + (dy * dy) / 1.5 > 1) continue;
        if (((dx * 37 + dz * 17 + dy * 11 + cx * 7) % 4) === 0) continue;
        addV(cloudVoxels, cx + dx, cy + dy, cz + dz, dy === 1 ? '#ffffff' : '#e8f3fb');
      }
}
cloud(-18, 22, -12); cloud(8, 24, 4); cloud(24, 20, 18);
cloud(-5, 26, -20); cloud(-25, 20, 10);

function bird(x, y, z) {
  addV(cloudVoxels, x, y, z, '#222222');
  addV(cloudVoxels, x - 1, y + 1, z, '#222222');
  addV(cloudVoxels, x + 1, y + 1, z, '#222222');
}
bird(12, 18, 8); bird(-8, 19, 6); bird(4, 20, -8); bird(18, 17, -4);

// ---------- Build meshes ----------
scene.add(makeInstanced(staticVoxels, true));

const shipGroup = new THREE.Group();
shipGroup.add(makeInstanced(shipVoxels, true));
scene.add(shipGroup);

const waterMesh = makeInstanced(waterVoxels, false);
scene.add(waterMesh);

const cloudsGroup = new THREE.Group();
cloudsGroup.add(makeInstanced(cloudVoxels, false));
scene.add(cloudsGroup);

document.getElementById('voxelCount').textContent =
  (staticVoxels.length + shipVoxels.length + waterVoxels.length + cloudVoxels.length).toLocaleString();

// ---------- UI ----------
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(28, 20, 32);
  controls.target.set(0, 3, 0);
});
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.classList.toggle('active', controls.autoRotate);
});

// ---------- Animation ----------
const clock = new THREE.Clock();
const waterDummy = new THREE.Object3D();

function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  for (let i = 0; i < waterVoxels.length; i++) {
    const v = waterVoxels[i];
    waterDummy.position.set(v.x, Math.sin(t * 1.4 + v.x * 0.35 + v.z * 0.3) * 0.13, v.z);
    waterDummy.updateMatrix();
    waterMesh.setMatrixAt(i, waterDummy.matrix);
  }
  waterMesh.instanceMatrix.needsUpdate = true;

  shipGroup.position.y = Math.sin(t * 1.1) * 0.18;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.02;
  shipGroup.rotation.x = Math.sin(t * 0.7 + 1) * 0.015;

  cloudsGroup.position.x = Math.sin(t * 0.07) * 2.5;
  cloudsGroup.position.y = Math.sin(t * 0.15) * 0.3;

  lighthouseLight.intensity = 2.5 + Math.sin(t * 2.5) * 1.2;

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