Paste this into a single HTML file and open it in Chrome. It uses Three.js from CDN, so the first load needs internet.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  body { margin:0; overflow:hidden; font-family: system-ui, sans-serif; background:#9fd3ec; }
  canvas { position:fixed; inset:0; display:block; }
  .hud { position:fixed; top:16px; left:16px; padding:12px 16px; background:rgba(255,255,255,.75); backdrop-filter:blur(8px); border-radius:12px; box-shadow:0 4px 18px rgba(0,0,0,.15); pointer-events:none; }
  .hud h1 { margin:0; font-size:22px; }
  .hud p { margin:6px 0 0; font-size:14px; color:#334; }
  .stats { margin-top:8px; font-size:13px; font-weight:600; }
  .controls { position:fixed; left:16px; bottom:16px; display:flex; gap:8px; flex-wrap:wrap; }
  button { padding:9px 12px; border:0; border-radius:999px; background:#1e6f9e; color:#fff; cursor:pointer; font-weight:600; box-shadow:0 3px 10px rgba(0,0,0,.18); }
  button:hover { background:#164e77; }
  .help { position:fixed; right:16px; bottom:16px; padding:12px 14px; background:rgba(255,255,255,.75); backdrop-filter:blur(8px); border-radius:12px; font-size:13px; pointer-events:none; }
</style>
</head>
<body>

<div class="hud">
  <h1>Voxel Harbor — Sailing Ship Calling In</h1>
  <p>Drag to orbit &nbsp;•&nbsp; Scroll to zoom</p>
  <div class="stats">Voxels: <span id="voxelCount">0</span> &nbsp;•&nbsp; Three.js</div>
</div>

<div class="controls">
  <button id="btnRotate">Auto Rotate: On</button>
  <button id="btnReset">Reset View</button>
  <button id="btnTop">Top View</button>
  <button id="btnShip">Ship</button>
  <button id="btnHarbor">Harbor</button>
</div>

<div class="help">
  <b>Mouse:</b> drag = orbit<br>
  <b>Wheel:</b> zoom<br>
  <b>Keys:</b> arrows = rotate, + / − = zoom
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
let voxelCount = 0;
let azimuth = 0.65;
let elevation = 0.42;
let distance = 27;
let autoRotate = true;
let dragging = false;
let lastX = 0, lastY = 0;
const target = new THREE.Vector3(0, 2, 2);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd3ec);
scene.fog = new THREE.Fog(0x9fd3ec, 50, 95);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xcceeff, 0x8a6a42, 0.9));
const sunLight = new THREE.DirectionalLight(0xffffff, 1.1);
sunLight.position.set(20, 30, 20);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
scene.add(sunLight);

const world = new THREE.Group(); scene.add(world);
const shipGroup = new THREE.Group(); shipGroup.position.set(0, 0, 6); scene.add(shipGroup);
const cloudsGroup = new THREE.Group(); scene.add(cloudsGroup);

const geometry = new THREE.BoxGeometry(1, 1, 1);
const materialCache = {};

function materialFor(color) {
  if (!materialCache[color]) {
    materialCache[color] = new THREE.MeshLambertMaterial({ color });
  }
  return materialCache[color];
}
function addVoxel(parent, x, y, z, color) {
  const mesh = new THREE.Mesh(geometry, materialFor(color));
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  voxelCount++;
}
function fillBox(parent, x0, x1, y0, y1, z0, z1, color) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      for (let z = z0; z <= z1; z++)
        addVoxel(parent, x, y, z, color);
}

function buildWater() {
  for (let x = -18; x <= 18; x++) {
    for (let z = -8; z <= 18; z++) {
      addVoxel(world, x, -1, z, '#174a70');
      let c = ['#2f7fb5', '#3f9bd6', '#5bb3e6', '#2a6a9e'][Math.abs(x * 3 + z * 7) % 4];
      if ((x * 7 + z * 11) % 13 === 0) c = '#e8f4ff';
      addVoxel(world, x, 0, z, c);
    }
  }
}

function buildLand() {
  for (let x = -18; x <= 18; x++) {
    for (let z = -18; z <= -9; z++) {
      addVoxel(world, x, -1, z, '#8a6a42');
      let c;
      if (z === -9) c = '#e8d49b';
      else if (z === -12) c = '#c9a88a';
      else c = ['#6db344', '#5aa03a', '#7fc45a'][Math.abs(x * 3 + z * 5) % 3];
      addVoxel(world, x, 0, z, c);
    }
  }
  for (let x = -16; x <= 16; x += 2) {
    if (x >= -9 && x <= -7) continue;
    addVoxel(world, x, 1, -9, '#6e4426');
  }
}

function buildDock(x0, x1, z0, z1) {
  for (let x = x0; x <= x1; x++)
    for (let z = z0; z <= z1; z++) {
      const edge = (x === x0 || x === x1 || z === z0 || z === z1);
      addVoxel(world, x, 1, z, edge ? '#6e4426' : '#8a5a33');
    }
}

function buildHouse(x0, z0, w, d) {
  for (let x = x0; x <= x0 + w - 1; x++) {
    for (let z = z0; z <= z0 + d - 1; z++) {
      for (let y = 1; y <= 2; y++) {
        let c = '#e8e6d0';
        if (z === z0 + d - 1 && y === 1 && x === x0 + Math.floor(w / 2)) c = '#6e4426';
        else if (z === z0 + d - 1 && y === 2 && (x === x0 + 1 || x === x0 + w - 2)) c = '#2a6fb0';
        addVoxel(world, x, y, z, c);
      }
    }
  }
  fillBox(world, x0, x0 + w - 1, 3, 3, z0, z0 + d - 1, '#b94a2e');
  if (w >= 3 && d >= 3) {
    fillBox(world, x0 + 1, x0 + w - 2, 4, 4, z0 + 1, z0 + d - 2, '#b94a2e');
  }
}

function buildTree(x, z) {
  fillBox(world, x, x, 1, 2, z, z, '#5a3a22');
  fillBox(world, x - 1, x + 1, 3, 4, z - 1, z + 1, '#4a9a3a');
  addVoxel(world, x, 5, z, '#5fae44');
  addVoxel(world, x + 1, 5, z, '#5fae44');
  addVoxel(world, x - 1, 5, z, '#5fae44');
  addVoxel(world, x, 5, z + 1, '#5fae44');
  addVoxel(world, x, 5, z - 1, '#5fae44');
}

function buildLighthouse() {
  for (let y = 1; y <= 8; y++) {
    for (let x = 12; x <= 13; x++) {
      for (let z = -13; z <= -12; z++) {
        let c = (Math.floor((y - 1) / 2) % 2 === 0) ? '#f7f7f0' : '#9aa0a8';
        if (y === 1 && z === -12 && x === 12) c = '#6e4426';
        addVoxel(world, x, y, z, c);
      }
    }
  }
  fillBox(world, 12, 13, 9, 9, -13, -12, '#d63a2e');
  fillBox(world, 12, 13, 10, 10, -13, -12, '#ffd23f');
}

function makeSail(x0, x1, y0, y1, stripeY, mastX) {
  for (let x = x0; x <= x1; x++) {
    for (let y = y0; y <= y1; y++) {
      if (x === mastX) continue;
      let c = y === stripeY ? '#d63a2e' : '#f7f7f0';
      if (x === x0 || x === x1) c = '#d9d9d9';
      addVoxel(shipGroup, x, y, 0, c);
    }
  }
}

function buildShip() {
  const hull = [
    [-6, -1, 1], [-5, -1, 1], [-4, -2, 2], [-3, -2, 2], [-2, -2, 2],
    [-1, -2, 2], [0, -2, 2], [1, -2, 2], [2, -2, 2], [3, -2, 1],
    [4, -1, 1], [5, -1, 0], [6, 0, 0]
  ];
  for (const [x, zMin, zMax] of hull) {
    for (let z = zMin; z <= zMax; z++) {
      addVoxel(shipGroup, x, 1, z, '#4a3320');
      addVoxel(shipGroup, x, 2, z, (z === zMin || z === zMax) ? '#6e4426' : '#a67a4a');
    }
    addVoxel(shipGroup, x, 1, zMin - 1, '#ffffff');
    addVoxel(shipGroup, x, 1, zMax + 1, '#ffffff');
  }
  addVoxel(shipGroup, -7, 1, 0, '#ffffff');
  addVoxel(shipGroup, 7, 1, 0, '#ffffff');

  // Stern cabin
  for (let x = -5; x <= -3; x++) {
    for (let z = -1; z <= 1; z++) {
      if (x === -4 && z === 0) continue;
      addVoxel(shipGroup, x, 3, z, (x === -3 && z === 0) ? '#2a6fb0' : '#e8e6d0');
      if (!(x === -4 && z === 0)) addVoxel(shipGroup, x, 4, z, '#b94a2e');
    }
  }
  // Central cabin
  for (let x = -2; x <= 2; x++) {
    for (let z = -1; z <= 1; z++) {
      if (x === 0 && z === 0) continue;
      addVoxel(shipGroup, x, 3, z, (z === 1 && (x === -1 || x === 1)) ? '#2a6fb0' : '#e8e6d0');
      if (!(x === 0 && z === 0)) addVoxel(shipGroup, x, 4, z, '#b94a2e');
    }
  }

  addVoxel(shipGroup, 4, 3, 1, '#a67a4a');
  addVoxel(shipGroup, 5, 3, 0, '#7a4a2a');
  addVoxel(shipGroup, -6, 3, 1, '#a67a4a');

  // Masts
  fillBox(shipGroup, 0, 0, 3, 12, 0, 0, '#5a3a22');
  fillBox(shipGroup, 3, 3, 3, 10, 0, 0, '#5a3a22');
  fillBox(shipGroup, -4, -4, 3, 9, 0, 0, '#5a3a22');

  // Sails
  makeSail(-3, 3, 7, 12, 9, 0);
  makeSail(1, 5, 3, 6, 4, 3);
  makeSail(-5, -1, 3, 6, 4, -4);

  // Flags
  addVoxel(shipGroup, 0, 13, 0, '#5a3a22');
  for (let x = 1; x <= 3; x++) addVoxel(shipGroup, x, 13, 0, '#d63a2e');
  addVoxel(shipGroup, 3, 11, 0, '#5a3a22');
  addVoxel(shipGroup, 4, 11, 0, '#d63a2e');
  addVoxel(shipGroup, 6, 3, 0, '#d63a2e');
}

function buildSmallBoat(cx, cz) {
  fillBox(world, cx - 1, cx + 2, 1, 1, cz - 1, cz + 1, '#4a3320');
  fillBox(world, cx - 1, cx + 2, 2, 2, cz - 1, cz + 1, '#a67a4a');
  fillBox(world, cx, cx, 3, 5, cz, cz, '#5a3a22');
  for (let x = cx - 1; x <= cx + 1; x++) {
    for (let y = 3; y <= 4; y++) {
      if (x === cx) continue;
      addVoxel(world, x, y, cz, '#f7f7f0');
    }
  }
}

function buildCloud(cx, cy, cz) {
  const offsets = [[0,0,0],[1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[1,0,1],[-1,0,1],[0,0,2],[1,-1,0],[0,-1,1],[-1,-1,0]];
  for (const [dx, dy, dz] of offsets) {
    addVoxel(cloudsGroup, cx + dx, cy + dy, cz + dz, dy === -1 ? '#c9d4d8' : '#ffffff');
  }
}

function buildClouds() {
  buildCloud(-10, 15, -10);
  buildCloud(5, 16, 5);
  buildCloud(12, 15, -5);
  buildCloud(-5, 15, 12);
  buildCloud(15, 16, 10);

  const sunOffsets = [[0,0,0],[1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[0,1,0],[0,-1,0]];
  for (const [dx, dy, dz] of sunOffsets) addVoxel(world, -16 + dx, 15 + dy, -14 + dz, '#ffd23f');

  addVoxel(world, 6, 11, 9, '#ffffff');
  addVoxel(world, 7, 11, 9, '#ffffff');
  addVoxel(world, 5, 11, 9, '#ffffff');
  addVoxel(world, -8, 12, 8, '#ffffff');
  addVoxel(world, -9, 12, 8, '#ffffff');
  addVoxel(world, -7, 12, 8, '#ffffff');
}

buildWater();
buildLand();
buildDock(-9, -7, -10, 3);
buildDock(8, 10, -10, -2);
fillBox(world, -9, -8, 2, 2, -4, -3, '#a67a4a');
fillBox(world, 8, 9, 2, 2, -6, -5, '#a67a4a');
fillBox(world, -11, -10, 1, 2, -11, -11, '#a67a4a');
fillBox(world, 14, 15, 1, 2, -11, -11, '#a67a4a');

buildHouse(-16, -16, 4, 3);
buildHouse(-5, -16, 4, 3);
buildHouse(3, -16, 4, 3);
buildHouse(15, -16, 3, 3);

buildTree(-12, -16);
buildTree(-2, -17);
buildTree(8, -16);
buildTree(16, -14);
buildTree(-16, -12);
buildTree(0, -17);

buildLighthouse();
buildShip();
buildSmallBoat(12, 8);
buildSmallBoat(-13, 11);
buildClouds();

document.getElementById('voxelCount').textContent = voxelCount;

function updateCamera() {
  const x = target.x + distance * Math.cos(elevation) * Math.sin(azimuth);
  const y = target.y + distance * Math.sin(elevation);
  const z = target.z + distance * Math.cos(elevation) * Math.cos(azimuth);
  camera.position.set(x, y, z);
  camera.lookAt(target);
}

renderer.domElement.addEventListener('pointerdown', e => {
  dragging = true; lastX = e.clientX; lastY = e.clientY;
});
window.addEventListener('pointerup', () => dragging = false);
renderer.domElement.addEventListener('pointermove', e => {
  if (!dragging) return;
  azimuth += (e.clientX - lastX) * 0.005;
  elevation += (e.clientY - lastY) * 0.005;
  elevation = Math.max(0.05, Math.min(1.35, elevation));
  lastX = e.clientX; lastY = e.clientY;
});
renderer.domElement.addEventListener('wheel', e => {
  e.preventDefault();
  distance = Math.max(14, Math.min(40, distance + e.deltaY * 0.02));
}, { passive: false });

window.addEventListener('keydown', e => {
  if (e.key === 'ArrowLeft') azimuth -= 0.05;
  if (e.key === 'ArrowRight') azimuth += 0.05;
  if (e.key === 'ArrowUp') elevation = Math.min(1.35, elevation + 0.05);
  if (e.key === 'ArrowDown') elevation = Math.max(0.05, elevation - 0.05);
  if (e.key === '+') distance = Math.max(14, distance - 2);
  if (e.key === '-') distance = Math.min(40, distance + 2);
});

const btnRotate = document.getElementById('btnRotate');
btnRotate.addEventListener('click', () => {
  autoRotate = !autoRotate;
  btnRotate.textContent = 'Auto Rotate: ' + (autoRotate ? 'On' : 'Off');
});
document.getElementById('btnReset').addEventListener('click', () => {
  azimuth = 0.65; elevation = 0.42; distance = 27; target.set(0, 2, 2);
});
document.getElementById('btnTop').addEventListener('click', () => {
  elevation = 1.15; azimuth = 0.2;
});
document.getElementById('btnShip').addEventListener('click', () => {
  target.set(0, 3, 6); distance = 18;
});
document.getElementById('btnHarbor').addEventListener('click', () => {
  target.set(0, 2, -8); distance = 24;
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const start = performance.now();
function animate() {
  requestAnimationFrame(animate);
  const t = (performance.now() - start) / 1000;
  shipGroup.position.y = Math.sin(t * 1.4) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 1.4) * 0.015;
  cloudsGroup.position.x = Math.sin(t * 0.25) * 0.6;
  if (autoRotate && !dragging) azimuth += 0.0025;
  updateCamera();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```