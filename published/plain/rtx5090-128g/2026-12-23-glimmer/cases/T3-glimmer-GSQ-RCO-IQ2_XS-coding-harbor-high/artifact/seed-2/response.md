```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sailing Ship at the Harbor — Voxel Scene</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #8bd3f2; font-family: sans-serif; }
  canvas { display: block; }
  .ui {
    position: absolute; top: 16px; left: 16px; padding: 12px 16px;
    background: rgba(255,255,255,0.88); border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.18); pointer-events: none;
  }
  .ui h1 { margin: 0; font-size: 22px; color: #173a5f; }
  .ui p { margin: 6px 0 0; font-size: 13px; color: #4a5f77; }
  .hint {
    position: absolute; bottom: 16px; left: 16px; padding: 8px 12px;
    background: rgba(255,255,255,0.8); border-radius: 10px; font-size: 13px; color: #334a60;
    pointer-events: none;
  }
  .buttons {
    position: absolute; bottom: 16px; right: 16px; display: flex; gap: 8px;
  }
  .buttons button {
    padding: 9px 14px; border: none; border-radius: 10px; cursor: pointer;
    background: #ffffff; color: #173a5f; font-weight: 600; box-shadow: 0 2px 8px rgba(0,0,0,0.15);
  }
  .buttons button:hover { background: #e8f3ff; }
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
<div class="ui">
  <h1>Sailing Ship Calling at the Harbor</h1>
  <p>3D voxel scene — ship, quay, houses, lighthouse and boats</p>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>
<div class="buttons">
  <button id="resetBtn">Reset View</button>
  <button id="rotateBtn">Auto-Rotate: Off</button>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / Scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8bd3f2);
scene.fog = new THREE.Fog(0x8bd3f2, 55, 130);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(18, 13, -18);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 10;
controls.maxDistance = 80;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = false;
controls.autoRotateSpeed = 1.0;

// ---------- Lights ----------
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x6a8a5a, 1.25));

const sunLight = new THREE.DirectionalLight(0xfff2d8, 1.6);
sunLight.position.set(24, 26, -14);
sunLight.castShadow = true;
sunLight.shadow.camera.left = -45;
sunLight.shadow.camera.right = 45;
sunLight.shadow.camera.top = 45;
sunLight.shadow.camera.bottom = -45;
sunLight.shadow.camera.near = 1;
sunLight.shadow.camera.far = 100;
scene.add(sunLight);

// ---------- Voxel builder ----------
class VoxelBuilder {
  constructor() { this.map = new Map(); }
  add(x, y, z, color) {
    if (!this.map.has(color)) this.map.set(color, []);
    this.map.get(color).push([x, y, z]);
  }
  fill(x1, x2, y1, y2, z1, z2, color) {
    for (let x = x1; x <= x2; x++)
      for (let y = y1; y <= y2; y++)
        for (let z = z1; z <= z2; z++) this.add(x, y, z, color);
  }
  build() {
    const group = new THREE.Group();
    const geo = new THREE.BoxGeometry(1, 1, 1);
    const dummy = new THREE.Object3D();

    for (const [color, positions] of this.map) {
      const mesh = new THREE.InstancedMesh(
        geo,
        new THREE.MeshStandardMaterial({ color, roughness: 0.9, metalness: 0 }),
        positions.length
      );
      positions.forEach((p, i) => {
        dummy.position.set(p[0], p[1], p[2]);
        dummy.updateMatrix();
        mesh.setMatrixAt(i, dummy.matrix);
      });
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      group.add(mesh);
    }
    return group;
  }
}

function line(builder, x1, y1, z1, x2, y2, z2, color) {
  const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
  for (let i = 0; i <= steps; i++) {
    builder.add(
      Math.round(x1 + (x2 - x1) * i / steps),
      Math.round(y1 + (y2 - y1) * i / steps),
      Math.round(z1 + (z2 - z1) * i / steps),
      color
    );
  }
}

// ---------- World: water, quay, land ----------
const world = new VoxelBuilder();

// Water
for (let x = -30; x <= 30; x++) {
  for (let z = -26; z <= 9; z++) {
    const r = ((x + z) % 3 + 3) % 3;
    const color = r === 0 ? '#3a8fd6' : r === 1 ? '#2e7ec0' : '#4aa9e8';
    world.add(x, 0, z, color);
    if ((x * 3 + z * 5) % 11 === 0 && !(Math.abs(x) <= 9 && Math.abs(z) <= 4)) {
      world.add(x, 1, z, '#7fc6e8');
    }
  }
}

// Quay foundation + platform
world.fill(-18, 18, 0, 0, 10, 11, '#5a5a5a');
world.fill(-18, 18, 1, 1, 10, 11, '#9a9a93');
[-15, -9, -3, 3, 9, 15].forEach(x => world.add(x, 2, 10, '#333333'));

// Land
for (let x = -30; x <= 30; x++) {
  for (let z = 12; z <= 24; z++) {
    let color;
    if (z === 12) color = '#d9c39a';
    else if (z === 13 || z === 14) color = ((x % 2 === 0) ? '#c9b38a' : '#d4c098');
    else {
      const r = ((x + z) % 4 + 4) % 4;
      color = ['#4a9a4a', '#5aa65a', '#3f8f3f', '#6bb36b'][r];
    }
    world.add(x, 0, z, color);
  }
}

// Houses
function makeHouse(b, cx, cz, w, d, h, wall, roof) {
  const x1 = cx - Math.floor(w / 2), x2 = cx + Math.floor(w / 2);
  const z1 = cz - Math.floor(d / 2), z2 = cz + Math.floor(d / 2);
  b.fill(x1, x2, 1, h, z1, z2, wall);
  b.add(cx, 1, z1, '#5a3a22'); // door
  if (h >= 2) {
    b.add(x1 + 1, 2, z1, '#ffdd66');
    b.add(x2 - 1, 2, z1, '#ffdd66');
  }
  for (let layer = 0; layer < 3; layer++) {
    b.fill(x1 + layer, x2 - layer, h + 1 + layer, h + 1 + layer, z1 + layer, z2 - layer, roof);
  }
  b.add(x2 - 1, h + 1, z2 - 1, '#666666');
  b.add(x2 - 1, h + 2, z2 - 1, '#666666');
}
makeHouse(world, -16, 17, 5, 4, 2, '#e8d5b0', '#a34a3a');
makeHouse(world, -9, 17, 5, 4, 3, '#f2e8d0', '#6b4a8a');
makeHouse(world, -2, 18, 6, 4, 2, '#d9c9a0', '#8a4a2a');
makeHouse(world, 5, 17, 5, 4, 3, '#e8e0c8', '#c04a3a');
makeHouse(world, 11, 17, 5, 4, 2, '#f0e6cc', '#5a7a4a');

// Lighthouse
for (let y = 1; y <= 9; y++) {
  world.fill(19, 20, y, y, 17, 18, y % 2 === 0 ? '#ffffff' : '#c33a3a');
}
world.fill(19, 20, 10, 10, 17, 18, '#666666');
world.fill(19, 20, 11, 11, 17, 18, '#ffe66e');
makeHouse(world, 23, 19, 3, 3, 1, '#e8d5b0', '#8a4a2a');

// Trees
function makeTree(b, x, z) {
  b.fill(x, x, 1, 3, z, z, '#6a4a2a');
  for (let dx = -1; dx <= 1; dx++)
    for (let dz = -1; dz <= 1; dz++)
      for (let y = 4; y <= 6; y++) {
        if (dx === 0 && dz === 0 && y === 4) continue;
        if (Math.abs(dx) + Math.abs(dz) === 2 && y === 4) continue;
        b.add(x + dx, y, z + dz, y === 6 ? '#3f8f3f' : '#5aa65a');
      }
}
makeTree(world, -24, 16);
makeTree(world, -20, 20);
makeTree(world, -12, 21);
makeTree(world, 14, 21);
makeTree(world, 24, 21);
makeTree(world, -27, 14);

// Crates and barrels on the quay
function crate(b, cx, cz) { b.fill(cx - 1, cx, 2, 3, cz - 1, cz, '#8a6a3a'); }
crate(world, -13, 10);
crate(world, -6, 10);
crate(world, 4, 10);
crate(world, 9, 10);
world.add(-11, 2, 11, '#7a4a2a'); world.add(-11, 3, 11, '#9a6a3a');
world.add(7, 2, 11, '#7a4a2a'); world.add(7, 3, 11, '#9a6a3a');

// Dock posts
[-17, -14, 14, 17].forEach(x => { world.add(x, 1, 9, '#6a4a2a'); world.add(x, 2, 9, '#6a4a2a'); });

// Small boats
function makeSmallBoat(b, cx, cz) {
  for (let dx = -2; dx <= 2; dx++) {
    const half = Math.abs(dx) === 2 ? 0 : 1;
    b.fill(cx + dx, cx + dx, 1, 1, cz - half, cz + half, '#8a4a2a');
  }
  b.fill(cx - 1, cx + 1, 2, 2, cz - 1, cz + 1, '#c9a86a');
  b.fill(cx, cx, 3, 5, cz, cz, '#4a3a22');
  b.fill(cx, cx, 3, 4, cz - 1, cz + 1, '#f7f7f2');
}
makeSmallBoat(world, -20, 5);
makeSmallBoat(world, 16, 4);
makeSmallBoat(world, -14, 8);

// Sun
world.fill(24, 26, 18, 20, -16, -14, '#ffe600');

// ---------- Ship ----------
const ship = new VoxelBuilder();

function hullHalf(x) {
  const a = Math.abs(x);
  return a <= 6 ? 3 : a === 7 ? 2 : 1;
}
for (let x = -8; x <= 8; x++) {
  const h = hullHalf(x);
  ship.fill(x, x, 1, 1, -Math.max(0, h - 1), Math.max(0, h - 1), '#5a3a22');
  ship.fill(x, x, 2, 2, -h, h, '#8a4a2a');
}
ship.fill(-7, 7, 3, 3, -2, 2, '#c9a86a'); // deck

// Cabin + stern castle
ship.fill(-2, 2, 4, 5, -1, 1, '#f2e8d0');
ship.fill(-2, 2, 6, 6, -1, 1, '#8a4a2a');
ship.fill(-6, -4, 4, 5, -1, 1, '#e8d5b0');
ship.add(-1, 4, -1, '#ffdd66'); ship.add(1, 4, -1, '#ffdd66');
ship.add(-1, 4, 1, '#ffdd66'); ship.add(1, 4, 1, '#ffdd66');
ship.add(-5, 4, -1, '#ffdd66'); ship.add(-5, 4, 1, '#ffdd66');

// Deck details: crate, barrels, cannons
ship.fill(5, 6, 4, 4, -1, 1, '#8a6a3a');
ship.add(6, 5, 0, '#9a6a3a');
[-4, -2, 0, 2, 4].forEach(x => {
  ship.add(x, 4, 2, '#222222'); ship.add(x, 4, -2, '#222222');
});

// Figurehead
ship.add(9, 3, 0, '#e6c600');
ship.add(8, 4, 0, '#e6c600');

// Masts
ship.fill(-3, -3, 4, 12, 0, 0, '#4a3a22');
ship.fill(3, 3, 4, 10, 0, 0, '#4a3a22');

// Sails
function makeSail(b, mastX, bottomY, topY, halfBottom, halfTop) {
  for (let y = bottomY; y <= topY; y++) {
    const t = (y - bottomY) / (topY - bottomY);
    const half = Math.round(halfBottom + (halfTop - halfBottom) * t);
    for (let z = -half; z <= half; z++) {
      const color = y % 3 === 0 ? '#c9c9c9' : (z % 2 === 0 ? '#f7f7f2' : '#e6e6e6');
      b.add(mastX, y, z, color);
    }
  }
}
makeSail(ship, -3, 6, 11, 4, 2); // main sail
makeSail(ship, 3, 5, 9, 3, 1);  // fore sail

// Flag
ship.add(-3, 13, 1, '#c33a3a'); ship.add(-3, 13, 2, '#c33a3a'); ship.add(-3, 13, 3, '#c33a3a');

// Rigging
line(ship, -3, 12, 0, 8, 4, 0, '#333333');
line(ship, -3, 12, 0, -8, 4, 0, '#333333');
line(ship, 3, 10, 0, 8, 4, 0, '#333333');
line(ship, 3, 10, 0, -8, 4, 0, '#333333');

// ---------- Clouds ----------
const clouds = new VoxelBuilder();
function makeCloud(b, cx, cy, cz) {
  b.fill(cx - 2, cx + 1, cy, cy, cz - 1, cz + 1, '#ffffff');
  b.fill(cx - 1, cx + 2, cy + 1, cy + 1, cz - 1, cz + 1, '#ffffff');
  b.fill(cx - 1, cx + 1, cy + 2, cy + 2, cz, cz, '#e6e6e6');
  b.add(cx - 3, cy, cz, '#ffffff');
  b.add(cx + 3, cy + 1, cz, '#e6e6e6');
}
makeCloud(clouds, -12, 16, -8);
makeCloud(clouds, 4, 17, 2);
makeCloud(clouds, 16, 16, -12);
makeCloud(clouds, -20, 17, 6);
makeCloud(clouds, 22, 17, 8);
makeCloud(clouds, 0, 18, -16);

scene.add(world.build());
const shipGroup = ship.build();
scene.add(shipGroup);
const cloudGroup = clouds.build();
scene.add(cloudGroup);

// ---------- UI ----------
const resetBtn = document.getElementById('resetBtn');
const rotateBtn = document.getElementById('rotateBtn');
resetBtn.addEventListener('click', () => {
  camera.position.set(18, 13, -18);
  controls.target.set(0, 3, 2);
  controls.update();
});
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = `Auto-Rotate: ${controls.autoRotate ? 'On' : 'Off'}`;
});

// ---------- Resize + animation ----------
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
function animate() {
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t * 1.3) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 1.3) * 0.02;
  shipGroup.rotation.x = Math.cos(t * 1.1) * 0.015;
  cloudGroup.position.x = Math.sin(t * 0.15) * 2.0;
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}
animate();
</script>
</body>
</html>
```