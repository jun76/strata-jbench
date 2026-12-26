Here is a complete, single-file voxel harbor scene. Save it as `harbor.html` and open it in Chrome — it loads Three.js from a CDN and is mouse-controllable immediately.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Harbor Arrival — Voxel Sailing Ship</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #87cdea; font-family: Arial, sans-serif; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 18px; left: 18px; z-index: 10;
    background: rgba(255,255,255,0.82); backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.7); border-radius: 14px;
    padding: 14px 18px; max-width: 340px; box-shadow: 0 8px 24px rgba(0,0,0,0.18);
  }
  .panel h1 { margin: 0 0 6px; font-size: 24px; color: #173a5c; }
  .panel p { margin: 0; color: #4a6578; line-height: 1.45; font-size: 14px; }
  .hint {
    position: absolute; bottom: 18px; left: 18px; z-index: 10;
    color: #fff; background: rgba(20,55,85,0.55); padding: 9px 14px;
    border-radius: 999px; font-size: 13px; backdrop-filter: blur(6px);
  }
  #spinBtn {
    position: absolute; bottom: 18px; right: 18px; z-index: 10;
    border: none; border-radius: 999px; padding: 10px 16px;
    background: #ffffff; color: #173a5c; font-weight: 700; cursor: pointer;
    box-shadow: 0 6px 18px rgba(0,0,0,0.2);
  }
  #spinBtn:hover { background: #ffe9a8; }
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
  <h1>⚓ Harbor Arrival</h1>
  <p>A voxel sailing ship moored beside a stone quay, lighthouse island, cottages, crates, and drifting clouds.</p>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>
<button id="spinBtn">⏸ Pause auto-orbit</button>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Voxel builder ---------- */
class VoxelBuilder {
  constructor() { this.map = new Map(); }
  set(x, y, z, color) { this.map.set(`${x}|${y}|${z}`, { x, y, z, color }); }
  box(x0, x1, y0, y1, z0, z1, color) {
    for (let x = x0; x <= x1; x++)
      for (let y = y0; y <= y1; y++)
        for (let z = z0; z <= z1; z++) this.set(x, y, z, color);
  }
  build() {
    const entries = [...this.map.values()];
    const geo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0.05 });
    const mesh = new THREE.InstancedMesh(geo, mat, entries.length);
    const m = new THREE.Matrix4();
    const col = new THREE.Color();
    entries.forEach((v, i) => {
      m.makeTranslation(v.x, v.y, v.z);
      mesh.setMatrixAt(i, m);
      mesh.setColorAt(i, col.set(v.color));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }
}

function lineVoxel(b, x0, y0, z0, x1, y1, z1, color) {
  const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0));
  if (steps === 0) { b.set(x0, y0, z0, color); return; }
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    b.set(
      Math.round(x0 + (x1 - x0) * t),
      Math.round(y0 + (y1 - y0) * t),
      Math.round(z0 + (z1 - z0) * t),
      color
    );
  }
}

function person(b, x, yBase, z, coat) {
  b.set(x, yBase, z, 0x2b2b2b);
  b.set(x, yBase + 1, z, coat);
  b.set(x, yBase + 2, z, 0xf2c89b);
}

function house(b, x0, z0, w, d, h, wall, roof) {
  b.box(x0, x0 + w - 1, 2, h + 1, z0, z0 + d - 1, wall);
  for (let zz = z0 + 1; zz < z0 + d - 1; zz += 2) {
    b.set(x0, 3, zz, 0xffd95e);
    if (h >= 4) b.set(x0, 4, zz, 0xffd95e);
  }
  const mid = z0 + Math.floor(d / 2);
  b.set(x0, 2, mid, 0x6b3f22);
  b.set(x0, 3, mid, 0x6b3f22);
  let level = 0;
  while (w - 2 * level > 0 && d - 2 * level > 0) {
    b.box(x0 + level, x0 + w - 1 - level, h + 2 + level, h + 2 + level, z0 + level, z0 + d - 1 - level, roof);
    level++;
  }
  b.set(x0 + 1, h + 3, z0 + 1, 0x888888);
  b.set(x0 + 1, h + 4, z0 + 1, 0x888888);
}

function tree(b, x, z) {
  b.box(x, x, 2, 4, z, z, 0x6b3f22);
  for (let dx = -2; dx <= 2; dx++)
    for (let dy = 5; dy <= 8; dy++)
      for (let dz = -2; dz <= 2; dz++) {
        if (dx * dx + dz * dz + (dy - 6) * (dy - 6) <= 6) {
          b.set(x + dx, dy, z + dz, ((dx + dz + dy) % 3 === 0) ? 0x3e8e3a : 0x5aa94c);
        }
      }
  b.set(x, 9, z, 0x3e8e3a);
}

/* ---------- Static harbor world ---------- */
const world = new VoxelBuilder();
const isIsland = (x, z) => {
  const dx = (x + 26) / 7, dz = z / 9;
  return dx * dx + dz * dz <= 1;
};

// Water
for (let x = -42; x <= 12; x++) {
  for (let z = -32; z <= 32; z++) {
    if (isIsland(x, z)) continue;
    world.set(x, -1, z, 0x1d6a9e);
    let c = ((x * 3 + z * 5) % 7 === 0) ? 0x6ec6e8 : ((x + z) % 3 === 0 ? 0x3aa6d8 : 0x2f8fc2);
    if ((x * 7 + z * 11) % 23 === 0) c = 0xeaf7ff;
    world.set(x, 0, z, c);
  }
}

// Land / quay
for (let x = 13; x <= 38; x++) {
  for (let z = -28; z <= 28; z++) {
    world.set(x, 0, z, 0x7a5a38);
    let top;
    if (x <= 16) top = ((x + z) % 2 === 0) ? 0x9c9c9c : 0x8f8f8f;
    else if (Math.abs(z) <= 1 && x >= 18) top = 0xdcc88a;
    else top = ((x + z) % 3 === 0) ? 0x5fae4e : 0x68bd52;
    world.set(x, 1, z, top);
  }
}
world.box(13, 13, 2, 2, -28, 28, 0x8a8a8a);

// Wooden pier
world.box(6, 13, 1, 1, 2, 6, 0x8b5e34);
for (let x = 6; x <= 13; x++)
  for (let z = 2; z <= 6; z++)
    world.set(x, 1, z, ((x + z) % 2 === 0) ? 0x8b5e34 : 0x7d5230);
world.set(6, 0, 2, 0x4a3320); world.set(6, 0, 6, 0x4a3320);
world.set(12, 0, 2, 0x4a3320); world.set(12, 0, 6, 0x4a3320);
world.box(6, 6, 2, 2, 2, 6, 0x5a3a22);

// Bollards, crates, barrels, stalls
[[-8], [0], [8], [-16], [16]].forEach(([z]) => world.set(14, 2, z, 0x2c2c2c));
world.box(15, 16, 2, 3, 9, 10, 0xa06a35);
world.box(15, 16, 4, 5, 9, 10, 0x8f5d2e);
world.box(17, 18, 2, 3, 11, 12, 0xa06a35);
world.set(16, 2, 5, 0x8b5e34); world.set(16, 3, 5, 0x6e4526);
world.set(17, 2, 5, 0x8b5e34); world.set(17, 3, 5, 0x6e4526);
world.set(15, 2, 7, 0x8b5e34); world.set(15, 3, 7, 0x6e4526);
world.box(18, 20, 2, 3, -5, -4, 0x9c6d38);
world.box(17, 21, 4, 4, -6, -3, 0xc94a3a);
world.box(24, 26, 2, 3, 14, 15, 0x9c6d38);
world.box(23, 27, 4, 4, 13, 16, 0x3f7a9e);

// Mooring lines
lineVoxel(world, 3, 2, 3, 6, 1, 3, 0x222222);
lineVoxel(world, 3, 2, -3, 6, 1, -3, 0x222222);

// Lighthouse island
for (let x = -34; x <= -18; x++) {
  for (let z = -10; z <= 10; z++) {
    if (!isIsland(x, z)) continue;
    world.set(x, 0, z, 0x6f5234);
    const r = ((x + 26) * (x + 26)) / 49 + (z * z) / 81;
    world.set(x, 1, z, r > 0.5 ? 0xdcc88a : 0x5fae4e);
  }
}
for (let x = -29; x <= -23; x++)
  for (let z = -4; z <= 4; z++)
    if (((x + 26) / 3) ** 2 + (z / 4) ** 2 <= 1) world.set(x, 2, z, 0x5fae4e);

for (let y = 2; y <= 9; y++)
  world.box(-27, -25, y, y, -1, 1, y % 2 === 0 ? 0xf5f5f5 : 0xd94a3f);
world.box(-27, -25, 10, 10, -1, 1, 0x222222);
world.set(-26, 10, 0, 0xffd95e);
world.box(-27, -25, 11, 11, -1, 1, 0xc93a30);
world.set(-26, 12, 0, 0xc93a30);
world.set(-26, 13, 0, 0xc93a30);
world.set(-25, 2, 0, 0x6b3f22);

// Houses, trees, people, birds
house(world, 20, -20, 5, 4, 4, 0xf3e6c8, 0xc94a3a);
house(world, 26, -13, 6, 4, 5, 0xe8e0cc, 0x7a4a2a);
house(world, 21, 2, 5, 4, 4, 0xd9c6a5, 0x5a6f83);
house(world, 28, 8, 6, 4, 5, 0xf0e6d0, 0xc94a3a);
house(world, 20, 16, 5, 4, 4, 0xd8d0c0, 0x7a4a2a);
house(world, 30, 18, 5, 4, 4, 0xe8e4d8, 0x5a6f83);
tree(world, 18, -8); tree(world, 24, 14); tree(world, 34, -4);
tree(world, 35, 10); tree(world, 18, 24); tree(world, -24, 6);
person(world, 14, 2, -5, 0x2f6db3);
person(world, 16, 2, 4, 0xc94a3a);
person(world, 18, 2, -3, 0x3e8e3a);
world.set(-12, 17, -12, 0xffffff); world.set(-11, 17, -11, 0xffffff);
world.set(-13, 17, -13, 0xffffff);
world.set(8, 18, 10, 0xffffff); world.set(9, 18, 9, 0xffffff);

/* ---------- Ship ---------- */
const ship = new VoxelBuilder();
const widths = { -8:2, -7:3, -6:3, -5:3, -4:3, -3:3, -2:3, -1:3, 0:3, 1:3, 2:3, 3:3, 4:3, 5:3, 6:3, 7:2, 8:2, 9:1, 10:0 };

for (let z = -8; z <= 10; z++) {
  const half = widths[z];
  for (let x = -half; x <= half; x++) {
    ship.set(x, 1, z, 0x7a2f22);
    ship.set(x, 2, z, 0x5a3a22);
    if (half > 0 && Math.abs(x) === half && z % 2 === 1) ship.set(x, 2, z, 0xf7c948);
    ship.set(x, 3, z, (half > 0 && Math.abs(x) === half) ? 0x5a3a22 : 0xc99a5c);
  }
  if (half > 0) {
    ship.set(half, 4, z, 0x4a3320);
    ship.set(-half, 4, z, 0x4a3320);
  }
}
// Figurehead
ship.set(0, 3, 11, 0xffd95e); ship.set(0, 4, 11, 0xffffff); ship.set(0, 4, 12, 0xffd95e);

// Stern castle + cabin
ship.box(-2, 2, 4, 4, -8, -4, 0x6b3f22);
ship.box(-2, 2, 5, 6, -8, -5, 0xf3e8d0);
ship.box(-2, 2, 7, 7, -8, -5, 0x8a3c2a);
ship.set(-2, 5, -7, 0xffd95e); ship.set(2, 5, -7, 0xffd95e);
ship.set(-2, 6, -6, 0xffd95e); ship.set(2, 6, -6, 0xffd95e);

// Amidships cabin + bow cabin
ship.box(-2, 2, 4, 5, -1, 2, 0xf3e8d0);
ship.box(-2, 2, 6, 6, -1, 2, 0x7a4a2a);
ship.set(-2, 4, 0, 0xffd95e); ship.set(2, 4, 0, 0xffd95e);
ship.box(-1, 1, 4, 4, 5, 7, 0xffffff);
ship.box(-1, 1, 5, 5, 5, 7, 0x6b3f22);

// Masts
function mast(z, height) {
  ship.box(0, 0, 4, height, z, z, 0x4a3320);
  ship.set(0, height + 1, z, 0x3a2818);
}
mast(6, 12); mast(0, 14); mast(-5, 10);

// Rigging (before sails)
const rig = 0x3a2e20;
lineVoxel(ship, 0, 14, 0, 0, 4, 10, rig);
lineVoxel(ship, 0, 14, 0, 0, 4, -8, rig);
lineVoxel(ship, 0, 14, 0, 0, 12, 6, rig);
lineVoxel(ship, 0, 14, 0, 0, 10, -5, rig);
lineVoxel(ship, 0, 14, 0, 3, 4, 2, rig);
lineVoxel(ship, 0, 14, 0, -3, 4, 2, rig);
lineVoxel(ship, 0, 12, 6, 0, 4, 10, rig);
lineVoxel(ship, 0, 10, -5, 0, 4, -8, rig);

function yard(z, y, half) {
  ship.box(-half, half, y, y, z, z, 0x5a3a22);
  ship.set(-half, y, z, 0x3a2818);
  ship.set(half, y, z, 0x3a2818);
}
function sail(z, x0, x1, y0, y1) {
  for (let x = x0; x <= x1; x++)
    for (let y = y0; y <= y1; y++)
      ship.set(x, y, z, (x === x0 || x === x1 || y === y0) ? 0xdcdcdc : (y % 2 === 0 ? 0xf7f7f2 : 0xe8e8e0));
}
yard(6, 11, 4);  sail(6, -3, 3, 6, 10);
yard(0, 13, 5);  sail(0, -4, 4, 10, 12);
yard(0, 9, 4);   sail(0, -3, 3, 5, 8);
yard(-5, 9, 3);  sail(-5, -2, 2, 5, 8);

// Jib (triangular fore sail) + bowsprit
for (let z = 7; z <= 14; z++) {
  const topY = Math.round(12 + (5 - 12) * (z - 6) / 8);
  for (let y = 5; y <= topY; y++)
    ship.set(0, y, z, y % 2 === 0 ? 0xf7f7f2 : 0xe8e8e0);
}
lineVoxel(ship, 0, 4, 9, 0, 7, 14, 0x4a3320);

// Flags, crew, cannons
lineVoxel(ship, 0, 14, 0, 0, 16, 0, 0x3a2818);
ship.box(1, 3, 15, 16, 0, 0, 0xd93636);
ship.box(1, 2, 12, 13, 6, 6, 0x2f6db3);
person(ship, 1, 4, 3, 0xc94a3a);
person(ship, -1, 4, -2, 0x2f6db3);
person(ship, 2, 4, 6, 0x3e8e3a);
person(ship, 0, 4, -6, 0xffffff);
for (let z = -3; z <= 3; z += 2) {
  ship.set(2, 4, z, 0x222222); ship.set(2, 4, z + 1, 0x222222);
  ship.set(-2, 4, z, 0x222222); ship.set(-2, 4, z + 1, 0x222222);
}

/* ---------- Clouds ---------- */
const clouds = new VoxelBuilder();
function cloud(cx, cz, cy) {
  for (let dx = -4; dx <= 4; dx++)
    for (let dy = -1; dy <= 1; dy++)
      for (let dz = -2; dz <= 2; dz++) {
        if ((dx * dx) / 16 + (dy * dy) / 1.2 + (dz * dz) / 4 <= 1.15)
          clouds.set(cx + dx, cy + dy, cz + dz, dy < 0 ? 0xddeef5 : 0xffffff);
      }
}
cloud(-20, -10, 19); cloud(10, 12, 20); cloud(25, -20, 19);
cloud(-5, 20, 21); cloud(35, 5, 19);

/* ---------- Scene ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87cdea);
scene.fog = new THREE.Fog(0x87cdea, 70, 140);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 200);
camera.position.set(24, 16, 24);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x6b8a5a, 0.9));
const sun = new THREE.DirectionalLight(0xffe6b0, 2.2);
sun.position.set(25, 35, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55; sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55; sun.shadow.camera.bottom = -55;
sun.shadow.camera.far = 120;
sun.shadow.bias = -0.0005;
scene.add(sun);

const worldMesh = world.build();
const shipMesh = ship.build();
const cloudMesh = clouds.build();
cloudMesh.castShadow = false;
cloudMesh.receiveShadow = false;
scene.add(worldMesh, shipMesh, cloudMesh);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 12;
controls.maxDistance = 90;
controls.maxPolarAngle = Math.PI * 0.495;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.5;

const spinBtn = document.getElementById('spinBtn');
spinBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  spinBtn.textContent = controls.autoRotate ? '⏸ Pause auto-orbit' : '▶ Resume auto-orbit';
});

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipMesh.position.y = Math.sin(t * 0.8) * 0.12;
  shipMesh.rotation.x = Math.sin(t * 0.55) * 0.012;
  shipMesh.rotation.z = Math.sin(t * 0.7) * 0.015;
  cloudMesh.position.x = Math.sin(t * 0.05) * 3;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```