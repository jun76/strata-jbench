```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  body { margin: 0; overflow: hidden; font-family: Arial, sans-serif; }
  #ui {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,.88); border-radius: 12px;
    padding: 14px 16px; box-shadow: 0 4px 16px rgba(0,0,0,.25);
    max-width: 320px; backdrop-filter: blur(6px);
  }
  h1 { margin: 0 0 6px; font-size: 22px; }
  p { margin: 0 0 10px; font-size: 13px; color: #444; }
  .buttons { display: flex; gap: 6px; flex-wrap: wrap; }
  button {
    padding: 7px 10px; border: 1px solid #ccc; border-radius: 8px;
    background: #fff; cursor: pointer; font-size: 13px;
  }
  button.active { background: #2e7fb8; color: #fff; border-color: #2e7fb8; }
  #hint {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    background: rgba(0,0,0,.55); color: #fff; padding: 7px 12px;
    border-radius: 20px; font-size: 13px; z-index: 10;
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
  <h1>Voxel Harbor</h1>
  <p>A sailing ship calling at a harbor. Drag with the mouse to orbit, scroll to zoom, right-drag to pan.</p>
  <div class="buttons">
    <button data-view="overview" class="active">Overview</button>
    <button data-view="ship">Ship Close</button>
    <button data-view="harbor">Harbor</button>
    <button data-view="top">Top View</button>
    <button id="autoBtn">Auto-Rotate: Off</button>
  </div>
</div>
<div id="hint">Drag = orbit &nbsp;•&nbsp; Scroll = zoom &nbsp;•&nbsp; Right-drag = pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Renderer / scene / camera
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87B8D9);
scene.fog = new THREE.Fog(0xA8D8F0, 60, 130);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(28, 18, 28);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.05;
controls.minDistance = 8;
controls.maxDistance = 80;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotateSpeed = 1.2;

// Lights
scene.add(new THREE.HemisphereLight(0xffffff, 0x555555, 0.9));
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.position.set(20, 30, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -40; sun.shadow.camera.right = 40;
sun.shadow.camera.top = 40; sun.shadow.camera.bottom = -40;
scene.add(sun);

const lighthouseLight = new THREE.PointLight(0xFFD166, 30, 25, 2);
lighthouseLight.position.set(-20, 11, -15);
scene.add(lighthouseLight);

// Seeded random
function mulberry32(a) {
  return function() {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = t + Math.imul(t ^ (t >>> 7), 61 | t) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rand = mulberry32(123456);
const pick = arr => arr[Math.floor(rand() * arr.length)];

// Voxel builder: one InstancedMesh per color
function makeBuilder() {
  return {
    map: new Map(),
    add(x, y, z, color) {
      if (!this.map.has(color)) this.map.set(color, []);
      this.map.get(color).push([x, y, z]);
    },
    addBox(x, y, z, dx, dy, dz, color) {
      for (let i = 0; i < dx; i++)
        for (let j = 0; j < dy; j++)
          for (let k = 0; k < dz; k++)
            this.add(x + i, y + j, z + k, color);
    },
    addLine(x1, y1, z1, x2, y2, z2, color) {
      const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
      for (let i = 0; i <= steps; i++) {
        const t = steps === 0 ? 0 : i / steps;
        this.add(Math.round(x1 + (x2 - x1) * t), Math.round(y1 + (y2 - y1) * t), Math.round(z1 + (z2 - z1) * t), color);
      }
    }
  };
}

function build(builder, parent) {
  builder.map.forEach((positions, color) => {
    const mesh = new THREE.InstancedMesh(
      new THREE.BoxGeometry(1, 1, 1),
      new THREE.MeshLambertMaterial({ color }),
      positions.length
    );
    const dummy = new THREE.Object3D();
    positions.forEach((p, i) => {
      dummy.position.set(p[0], p[1], p[2]);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    parent.add(mesh);
  });
}

// ---------- WORLD ----------
const world = makeBuilder();

// Water
const waterColors = ['#3A8FD0', '#2E7FB8', '#4AA3D8', '#1E6FA0'];
for (let x = -25; x <= 25; x++) {
  for (let z = -9; z <= 30; z++) {
    if (x >= -12 && x <= 12 && z >= -9 && z <= -3) continue; // pier area
    let c = pick(waterColors);
    if (rand() < 0.03) c = '#FFFFFF';
    world.add(x, 0, z, c);
  }
}

// Land
const grassColors = ['#5B9B3E', '#6AAE4A', '#4E8A36', '#7BB45A'];
for (let x = -25; x <= 25; x++) {
  for (let z = -20; z <= -10; z++) {
    world.add(x, 0, z, z === -10 ? '#D9C29A' : pick(grassColors));
  }
}

// Back hills backdrop
world.addBox(-25, 0, -21, 51, 1, 1, '#4A7A3A');
world.addBox(-25, 1, -22, 51, 1, 1, '#3E6B35');
world.addBox(-25, 2, -23, 51, 1, 1, '#5A8A4A');

// Pier / dock
for (let x = -12; x <= 12; x++) {
  for (let z = -9; z <= -3; z++) {
    world.add(x, 1, z, ((x + z) % 2 === 0) ? '#C49A5E' : '#A67C4D');
  }
}
[-12, -6, 0, 6, 12].forEach(x => {
  world.add(x, 0, -9, '#5A3E2A');
  world.add(x, 0, -3, '#5A3E2A');
});
[-11, -5, 5, 11].forEach(x => world.addBox(x, 2, -3, 1, 2, 1, '#3E2B1E'));
world.addBox(-12, 2, -4, 1, 3, 1, '#4A3525'); world.add(-12, 5, -4, '#FFD166');
world.addBox(12, 2, -4, 1, 3, 1, '#4A3525'); world.add(12, 5, -4, '#FFD166');
world.addBox(-9, 2, -6, 2, 2, 2, '#8A5A2E');
world.addBox(-9, 4, -6, 2, 1, 2, '#A67C4D');
world.addBox(-6, 2, -5, 1, 2, 1, '#6B4426');
world.addBox(6, 2, -5, 1, 2, 1, '#6B4426');
[-8, -4, 4, 8].forEach(x => world.add(x, 2, -2, '#E9C44A'));

// Fence along harbour edge
for (let x = -25; x <= 25; x += 2) {
  if (x >= -12 && x <= 12) continue;
  world.add(x, 1, -10, '#4A3525');
}

// Houses
function buildHouse(b, x0, z0, w, d, h, wall, roof) {
  const cx = x0 + Math.floor(w / 2);
  for (let y = 1; y <= h; y++) {
    for (let x = x0; x < x0 + w; x++) {
      for (let z = z0; z < z0 + d; z++) {
        const edge = x === x0 || x === x0 + w - 1 || z === z0 || z === z0 + d - 1;
        if (!edge) continue;
        if (z === z0 + d - 1 && x === cx && y <= 2) continue;
        if (z === z0 + d - 1 && (x === x0 + 1 || x === x0 + w - 2) && y === 2) continue;
        b.add(x, y, z, wall);
      }
    }
  }
  b.addBox(cx, 1, z0 + d - 1, 1, 2, 1, '#3E2B1E');
  b.add(x0 + 1, 2, z0 + d - 1, '#9AD6E8');
  b.add(x0 + w - 2, 2, z0 + d - 1, '#9AD6E8');
  b.addBox(x0, h + 1, z0, w, 1, d, roof);
  if (w >= 3 && d >= 3) b.addBox(x0 + 1, h + 2, z0 + 1, w - 2, 1, d - 2, roof);
  if (w >= 5 && d >= 5) b.addBox(x0 + 2, h + 3, z0 + 2, w - 4, 1, d - 4, roof);
}
buildHouse(world, -11, -18, 5, 5, 3, '#F8F6EE', '#8B5A2B');
buildHouse(world, -4, -18, 5, 5, 3, '#F8F6EE', '#C0392B');
buildHouse(world, 3, -18, 5, 5, 3, '#F8F6EE', '#8B5A2B');
buildHouse(world, 13, -17, 6, 5, 4, '#8B5A2B', '#3E2B1E');

// Trees
function buildTree(b, x, z) {
  b.addBox(x, 1, z, 1, 2, 1, '#6B4426');
  const leafColors = ['#4E8A36', '#5B9B3E', '#6AAE4A'];
  for (let dx = -1; dx <= 1; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;
      b.add(x + dx, 3, z + dz, pick(leafColors));
    }
  }
  b.addBox(x - 1, 4, z - 1, 2, 1, 2, '#4E8A36');
}
buildTree(world, -16, -12);
buildTree(world, -21, -12);
buildTree(world, 16, -12);
buildTree(world, 22, -12);

// Lighthouse
function buildLighthouse(b, x, z) {
  for (let y = 1; y <= 9; y++) {
    b.add(x, y, z, Math.floor((y - 1) / 2) % 2 === 0 ? '#F8F6EE' : '#C0392B');
  }
  b.addBox(x - 1, 10, z - 1, 3, 1, 3, '#F8F6EE');
  b.add(x, 11, z, '#FFD166');
  for (let dx = -1; dx <= 1; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (dx !== 0 || dz !== 0) b.add(x + dx, 12, z + dz, '#3E2B1E');
    }
  }
}
buildLighthouse(world, -20, -15);

// Buoys and seagulls
world.addBox(-8, 1, 15, 1, 1, 1, '#C0392B'); world.add(-8, 2, 15, '#FFD166');
world.addBox(11, 1, 19, 1, 1, 1, '#E67E22'); world.add(11, 2, 19, '#FFD166');
function addGull(b, x, y, z) {
  b.add(x - 1, y, z, '#FFFFFF'); b.add(x + 1, y, z, '#FFFFFF');
  b.add(x, y + 1, z, '#FFFFFF'); b.add(x, y, z + 1, '#FFFFFF');
}
addGull(world, -5, 9, 12); addGull(world, 8, 10, 16); addGull(world, 18, 9, 6);

build(world, scene);

// ---------- MAIN SHIP ----------
const shipGroup = new THREE.Group();
scene.add(shipGroup);
const shipB = makeBuilder();

for (let x = -9; x <= 9; x++) {
  const isEnd = x === 9 || x === -9;
  const zStart = isEnd ? 0 : -1;
  const width = isEnd ? 1 : 3;
  shipB.addBox(x, 1, zStart, 1, 1, width, '#6B4426');
  shipB.addBox(x, 2, zStart, 1, 1, width, '#8B5A2B');
  shipB.addBox(x, 3, zStart, 1, 1, width, '#D9C29A');
}
shipB.addBox(10, 3, 0, 1, 2, 1, '#E9B44A'); // bow post
shipB.addBox(-10, 3, 0, 1, 2, 1, '#E9B44A'); // stern post

shipB.addBox(-3, 4, -1, 5, 2, 3, '#F8F6EE'); // cabin
shipB.addBox(-3, 6, -1, 5, 1, 3, '#8B5A2B');
shipB.addBox(-2, 7, 0, 3, 1, 1, '#8B5A2B');

shipB.addBox(4, 4, 0, 1, 9, 1, '#6B4426');  // main mast
shipB.addBox(-4, 4, 0, 1, 6, 1, '#6B4426'); // fore mast

for (let y = 6; y <= 11; y++) {
  for (let z = -4; z <= 4; z++) {
    if (z === 0) continue;
    shipB.add(4, y, z, y === 8 ? '#C0392B' : '#F8F6EE');
  }
}
for (let z = -4; z <= 4; z++) if (z !== 0) shipB.add(4, 5, z, '#E9B44A');

for (let y = 5; y <= 8; y++) {
  for (let z = -3; z <= 3; z++) {
    if (z === 0) continue;
    shipB.add(-4, y, z, y === 6 ? '#C0392B' : '#F8F6EE');
  }
}
for (let z = -3; z <= 3; z++) if (z !== 0) shipB.add(-4, 4, z, '#E9B44A');

shipB.addBox(4, 13, 1, 1, 1, 3, '#C0392B'); // flag
shipB.addBox(-4, 10, 1, 1, 1, 2, '#2E7FB8');

function addPerson(b, x, z, coat) {
  b.addBox(x, 4, z, 1, 2, 1, coat);
  b.add(x, 6, z, '#E8C39A');
}
addPerson(shipB, -6, 0, '#2E5A8A');
addPerson(shipB, 6, 0, '#4E8A36');

shipB.addBox(-7, 4, -1, 1, 2, 1, '#6B4426');
shipB.addBox(7, 4, 1, 1, 2, 1, '#6B4426');
shipB.addBox(2, 4, -1, 2, 1, 1, '#8A5A2E');
shipB.add(-8, 4, 1, '#FFD166');
shipB.add(8, 4, -1, '#FFD166');
[-8, -4, 4, 8].forEach(x => shipB.add(x, 2, -2, '#E9C44A'));

build(shipB, shipGroup);

// ---------- SMALL BOATS ----------
const boat1 = new THREE.Group(); scene.add(boat1);
const b1 = makeBuilder();
b1.addBox(14, 1, 11, 4, 1, 3, '#6B4426');
b1.addBox(14, 2, 11, 4, 1, 3, '#D9C29A');
b1.addBox(15, 3, 12, 1, 4, 1, '#6B4426');
for (let y = 4; y <= 5; y++) {
  for (let z = 10; z <= 14; z++) if (z !== 12) b1.add(15, y, z, '#F8F6EE');
}
build(b1, boat1);

const boat2 = new THREE.Group(); scene.add(boat2);
const b2 = makeBuilder();
b2.addBox(-16, 1, 10, 4, 1, 1, '#8B5A2B');
b2.addBox(-16, 2, 10, 4, 1, 1, '#D9C29A');
b2.addBox(-15, 3, 10, 1, 1, 1, '#2E5A8A');
b2.add(-15, 4, 10, '#E8C39A');
build(b2, boat2);

// ---------- CLOUDS ----------
const cloudGroup = new THREE.Group(); scene.add(cloudGroup);
const cloudB = makeBuilder();
function addCloud(cx, cy, cz) {
  for (let dx = -2; dx <= 2; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      if (Math.abs(dx) === 2 && Math.abs(dz) === 1) continue;
      cloudB.add(cx + dx, cy, cz + dz, '#FFFFFF');
    }
  }
  cloudB.addBox(cx - 1, cy + 1, cz, 3, 1, 2, '#F8F6EE');
  cloudB.add(cx, cy + 2, cz, '#F8F6EE');
}
addCloud(-12, 14, -12);
addCloud(10, 15, -6);
addCloud(20, 14, 8);
addCloud(-18, 15, 10);
build(cloudB, cloudGroup);

// ---------- UI ----------
function setView(name) {
  if (name === 'overview') { camera.position.set(28, 18, 28); controls.target.set(0, 3, 0); }
  if (name === 'ship') { camera.position.set(14, 8, 13); controls.target.set(0, 4, 0); }
  if (name === 'harbor') { camera.position.set(-14, 8, -8); controls.target.set(-5, 3, -10); }
  if (name === 'top') { camera.position.set(0, 38, 0.1); controls.target.set(0, 0, 0); }
  controls.update();
}
document.querySelectorAll('[data-view]').forEach(btn => {
  btn.addEventListener('click', () => {
    setView(btn.dataset.view);
    document.querySelectorAll('[data-view]').forEach(b => b.classList.toggle('active', b === btn));
  });
});
const autoBtn = document.getElementById('autoBtn');
autoBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  autoBtn.textContent = controls.autoRotate ? 'Auto-Rotate: On' : 'Auto-Rotate: Off';
});

// Resize
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// Animation
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 1.2) * 0.18;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.02;
  shipGroup.rotation.x = Math.cos(t * 1.1) * 0.015;
  boat1.position.y = Math.sin(t * 1.4 + 1) * 0.12;
  boat2.position.y = Math.sin(t * 1.3 + 2) * 0.10;
  cloudGroup.position.x = Math.sin(t * 0.15) * 2;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```