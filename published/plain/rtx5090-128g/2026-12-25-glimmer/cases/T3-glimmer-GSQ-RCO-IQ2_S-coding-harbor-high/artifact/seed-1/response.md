```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sailing Ship at Harbor — Voxel Diorama</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #8fd1ee; font-family: Arial, sans-serif; }
  #app { position: fixed; inset: 0; }
  .hud {
    position: absolute; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,.85); border-radius: 12px; padding: 14px 16px;
    box-shadow: 0 6px 18px rgba(0,0,0,.18); max-width: 340px;
  }
  .hud h1 { margin: 0 0 6px; font-size: 22px; color: #17324f; }
  .hud p { margin: 0; color: #3a5a73; font-size: 14px; line-height: 1.45; }
  .hud .buttons { margin-top: 12px; display: flex; gap: 8px; }
  .hud button {
    border: 0; border-radius: 999px; padding: 8px 14px; cursor: pointer;
    background: #17324f; color: #fff; font-size: 13px;
  }
  .hud button:hover { background: #2a5d8a; }
  .hint {
    position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
    z-index: 10; background: rgba(23,50,79,.82); color: #fff;
    padding: 8px 14px; border-radius: 999px; font-size: 13px;
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="app"></div>

<div class="hud">
  <h1>⚓ Sailing Ship at Harbor</h1>
  <p>A voxel diorama: a tall ship bobbing in the harbor beside a dock, lighthouse, houses, crates and cranes.</p>
  <div class="buttons">
    <button id="rotateBtn">⏸ Pause rotation</button>
    <button id="resetBtn">Reset view</button>
  </div>
</div>
<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Voxel builder (one InstancedMesh per colour) ----------
class VoxelBuilder {
  constructor() { this.voxels = new Map(); }
  add(x, y, z, color) {
    if (!this.voxels.has(color)) this.voxels.set(color, []);
    this.voxels.get(color).push([x, y, z]);
  }
  fill(x0, x1, y0, y1, z0, z1, color) {
    for (let x = x0; x <= x1; x++)
      for (let y = y0; y <= y1; y++)
        for (let z = z0; z <= z1; z++) this.add(x, y, z, color);
  }
  build() {
    const group = new THREE.Group();
    const dummy = new THREE.Object3D();
    for (const [color, list] of this.voxels) {
      const mesh = new THREE.InstancedMesh(
        new THREE.BoxGeometry(1, 1, 1),
        new THREE.MeshStandardMaterial({ color, roughness: 0.85, metalness: 0.05 }),
        list.length
      );
      list.forEach((p, i) => {
        dummy.position.set(p[0], p[1], p[2]);
        dummy.rotation.set(0, 0, 0);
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

const hullWidths = {
  '-10': 0, '-9': 1, '-8': 2, '-7': 2.5, '-6': 3, '-5': 3.5, '-4': 3.5, '-3': 3.5,
  '-2': 3.5, '-1': 3.5, '0': 3.5, '1': 3.5, '2': 3.5, '3': 3.5, '4': 3.2, '5': 3,
  '6': 2.5, '7': 2, '8': 1.5, '9': 1, '10': 0
};
function hullHalfWidth(x) { return hullWidths[x] ?? 3; }

// ---------- Scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fd1ee);
scene.fog = new THREE.Fog(0x9ed6f0, 45, 95);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById('app').appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(18, 14, 18);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, -4);
controls.enableDamping = true;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.5;
controls.minDistance = 10;
controls.maxDistance = 60;
controls.maxPolarAngle = Math.PI * 0.49;

const sun = new THREE.DirectionalLight(0xfff1d6, 2.2);
sun.position.set(20, 30, 12);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -35; sun.shadow.camera.right = 35;
sun.shadow.camera.top = 35; sun.shadow.camera.bottom = -35;
sun.shadow.camera.near = 1; sun.shadow.camera.far = 90;
scene.add(sun);
scene.add(new THREE.HemisphereLight(0xbfd9ff, 0x8a6a4a, 0.8));

// ---------- Helpers ----------
function addHouse(b, cx, cz, w, d, h, wall, roof) {
  const x0 = cx - Math.floor(w / 2), x1 = x0 + w - 1;
  const z0 = cz - Math.floor(d / 2), z1 = z0 + d - 1;
  for (let y = 1; y <= h; y++)
    for (let x = x0; x <= x1; x++)
      for (let z = z0; z <= z1; z++) {
        let col = wall;
        if (z === z1 && y === 2 && x % 2 === 0) col = '#222222';
        if (z === z1 && y === h && x % 2 === 1) col = '#222222';
        if (z === z1 && y === 1 && x === cx) col = '#6a4426';
        b.add(x, y, z, col);
      }
  for (let s = 1; s <= 3; s++) {
    if (x0 + s > x1 - s || z0 + s > z1 - s) break;
    b.fill(x0 + s, x1 - s, h + s, h + s, z0 + s, z1 - s, roof);
  }
  b.add(x1 - 1, h + 2, z0 + 1, '#5a6266'); // chimney
}

function addTree(b, cx, cz) {
  b.add(cx, 1, cz, '#6a4426');
  b.add(cx, 2, cz, '#6a4426');
  for (let dx = -1; dx <= 1; dx++)
    for (let dy = 3; dy <= 5; dy++)
      for (let dz = -1; dz <= 1; dz++)
        if (!(Math.abs(dx) === 1 && Math.abs(dz) === 1 && dy === 3))
          b.add(cx + dx, dy, cz + dz, (dx + dz) % 2 === 0 ? '#3f9e57' : '#4aa862');
}

function addBarrel(b, x, z, y0) {
  b.add(x, y0, z, '#7a4a2a');
  b.add(x, y0 + 1, z, '#9a6236');
}

// ---------- Static world: water, dock, harbour ----------
const staticB = new VoxelBuilder();

// water with foam around the ship
for (let x = -26; x <= 26; x++) {
  for (let z = -10; z <= 26; z++) {
    const foam = x >= -11 && x <= 11 &&
      ((x >= -10 && x <= 10 && Math.abs(z) === Math.floor(hullHalfWidth(x)) + 1) ||
       (Math.abs(x) === 11 && Math.abs(z) <= 1));
    if (foam) staticB.add(x, 0, z, '#e8f2f5');
    else staticB.add(x, 0, z, (x + z) % 3 === 0 ? '#3a9fe6' : (x + z) % 5 === 0 ? '#2473c2' : '#2e8cd8');
  }
}
// sandy shore
staticB.fill(-26, 26, 0, 0, 27, 27, '#e8c87a');
for (let z = -10; z <= 27; z++) {
  staticB.add(-27, 0, z, '#e8c87a');
  staticB.add(27, 0, z, '#e8c87a');
}
// grass behind the dock
for (let x = -25; x <= 25; x++)
  for (let z = -16; z <= -30; z++)
    staticB.add(x, 0, z, (x + z) % 7 === 0 ? '#8a6a4a' : (x + z) % 2 === 0 ? '#3f9e57' : '#4aa862');

// dock
for (let x = -19; x <= 19; x++)
  for (let z = -15; z <= -11; z++)
    staticB.add(x, 1, z, z === -11 && x % 2 === 0 ? '#d8dde1' : '#9aa3a8');
for (let x = -18; x <= 18; x += 3) {
  staticB.add(x, 0, -14, '#5a6266');
  staticB.add(x, 0, -12, '#5a6266');
}
// dock posts, lanterns, bollards
for (let x = -18; x <= 18; x += 4) staticB.add(x, 2, -11, '#222222');
for (const x of [-12, -6, 0, 6, 12]) {
  staticB.add(x, 2, -11, '#222222');
  staticB.add(x, 3, -11, '#ffd95a');
}
// crates and barrels on the dock
staticB.add(-5, 2, -13, '#d9a05a'); staticB.add(-5, 3, -13, '#c99a4a');
staticB.add(-4, 2, -12, '#d9a05a');
staticB.add(5, 2, -14, '#d9a05a'); staticB.add(5, 3, -14, '#c99a4a');
staticB.add(6, 2, -13, '#d9a05a');
staticB.add(14, 2, -13, '#d9a05a'); staticB.add(13, 2, -12, '#d9a05a');
addBarrel(staticB, -10, -13, 2);
addBarrel(staticB, -11, -12, 2);
addBarrel(staticB, 16, -12, 2);

// lighthouse
for (let y = 2; y <= 9; y++)
  staticB.fill(-16, -14, y, y, -14, -12, Math.floor((y - 2) / 2) % 2 === 0 ? '#f5f2ea' : '#c93a2e');
for (let x = -16; x <= -14; x++)
  for (let z = -14; z <= -12; z++)
    staticB.add(x, 10, z, (x === -15 && z === -13) ? '#ffd95a' : '#222222');
for (let dx = -1; dx <= 1; dx++)
  for (let dz = -1; dz <= 1; dz++)
    if (Math.abs(dx) + Math.abs(dz) <= 1) staticB.add(-15 + dx, 11, -13 + dz, '#7a2a20');
staticB.add(-15, 12, -13, '#222222');

// harbour houses and trees
addHouse(staticB, -18, -20, 4, 4, 2, '#c96a4a', '#7a3d2a');
addHouse(staticB, -9, -20, 5, 4, 3, '#d9a35e', '#5a6e8a');
addHouse(staticB, -3, -21, 4, 4, 2, '#e8dcc0', '#7a3d2a');
addHouse(staticB, 4, -20, 5, 4, 3, '#f5f2ea', '#7a3d2a');
addHouse(staticB, 10, -21, 4, 4, 2, '#c96a4a', '#5a6e8a');
addHouse(staticB, 16, -20, 5, 4, 4, '#e8dcc0', '#7a3d2a');
addTree(staticB, -13, -18);
addTree(staticB, 7, -18);
addTree(staticB, 19, -18);
addTree(staticB, -22, -18);

// crane
staticB.fill(11, 11, 2, 8, -13, -13, '#4a4f52');
staticB.fill(11, 11, 8, 8, -13, -9, '#6a6e72');
staticB.fill(10, 12, 8, 8, -13, -13, '#6a6e72');
for (let i = 0; i < 5; i++) staticB.add(11, 3 + i, -14 + i, '#222222');
staticB.fill(11, 11, 5, 7, -9, -9, '#222222');
staticB.add(11, 4, -9, '#ffd95a');

scene.add(staticB.build());

// ---------- The sailing ship ----------
const shipB = new VoxelBuilder();
const portholes = new Set([-8, -5, -2, 1, 4, 7]);

// hull, deck and bulwark
for (let x = -10; x <= 10; x++) {
  const zw = Math.floor(hullHalfWidth(x));
  for (let z = -zw; z <= zw; z++) {
    shipB.add(x, 1, z, Math.abs(z) === zw ? '#5b321a' : '#4a2c17');
    if (Math.abs(z) === zw) {
      shipB.add(x, 2, z, portholes.has(x) ? '#e8b84a' : '#8a4a26');
      if (x > -10 && x < 10) shipB.add(x, 4, z, '#5b321a');
    }
    shipB.add(x, 3, z, (x + z) % 2 === 0 ? '#e0a95f' : '#d9a35e');
  }
  if (x === -10 || x === 10) shipB.add(x, 4, 0, '#5b321a');
}
// stern cabin
for (const x of [-9, -8, -7]) shipB.add(x, 4, 0, '#d9a35e');
for (let z = -1; z <= 1; z++) {
  shipB.add(-8, 5, z, z === 1 ? '#222222' : '#8a4a26');
  shipB.add(-8, 6, z, '#3d2a16');
}
// main cabin
for (let x = -4; x <= -2; x++)
  for (let z = -2; z <= 2; z++) {
    shipB.add(x, 4, z, '#8a4a26');
    shipB.add(x, 5, z, z === 2 && (x === -3 || x === -2) ? '#222222' : '#8a4a26');
    shipB.add(x, 6, z, '#3d2a16');
  }
// ship's wheel
shipB.add(-6, 4, 0, '#222222'); shipB.add(-6, 5, 0, '#222222');
shipB.add(-7, 5, 0, '#222222'); shipB.add(-5, 5, 0, '#222222');
// deck barrels and crates
addBarrel(shipB, 3, -2, 4); addBarrel(shipB, 4, 2, 4);
addBarrel(shipB, 5, -1, 4); addBarrel(shipB, -1, -2, 4);
addBarrel(shipB, -1, 2, 4); addBarrel(shipB, 7, 1, 4);
shipB.add(2, 4, 2, '#d9a05a'); shipB.add(0, 4, -2, '#d9a05a'); shipB.add(6, 4, 1, '#d9a05a');
// anchor on the bow
shipB.add(9, 4, 0, '#222222'); shipB.add(9, 5, 0, '#222222'); shipB.add(8, 4, 0, '#222222');

// masts and yards
function addMast(x, height) {
  for (let y = 4; y <= height; y++) shipB.add(x, y, 0, '#4a301a');
  shipB.add(x, height + 1, 0, '#d9a441');
}
function addYard(x, y, half) {
  for (let z = -half; z <= half; z++) if (z !== 0) shipB.add(x, y, z, '#6a4426');
}
addMast(1, 15); addYard(1, 14, 5);
addMast(6, 13); addYard(6, 12, 4);
addMast(-6, 11); addYard(-6, 10, 3);

// sails (mast column left visible through the centre)
function addSail(x, yBot, yTop, zHalf) {
  for (let y = yBot; y <= yTop; y++)
    for (let z = -zHalf; z <= zHalf; z++) {
      if (z === 0) continue;
      const border = y === yBot || y === yTop || Math.abs(z) === zHalf;
      shipB.add(x, y, z, border ? '#c93a2e' : (y + z) % 2 === 0 ? '#f5efe6' : '#e8ddc9');
    }
}
addSail(1, 6, 13, 4);   // main sail
addSail(6, 6, 11, 3);   // fore sail
addSail(-6, 6, 9, 2);   // mizzen sail

// flag and hanging lanterns
shipB.add(1, 17, -1, '#c93a2e'); shipB.add(1, 17, -2, '#c93a2e');
shipB.add(1, 18, -1, '#f5f2ea'); shipB.add(1, 18, -2, '#f5f2ea');
shipB.add(1, 6, 2, '#ffd95a'); shipB.add(6, 6, 2, '#ffd95a'); shipB.add(-6, 6, 2, '#ffd95a');

// rigging
function addRope(x0, y0, x1, y1) {
  const steps = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0));
  for (let i = 1; i < steps; i++)
    shipB.add(Math.round(x0 + (x1 - x0) * i / steps), Math.round(y0 + (y1 - y0) * i / steps), 0, '#2a2a2a');
}
addRope(1, 15, 10, 4); addRope(1, 15, -10, 4);
addRope(6, 13, 10, 4); addRope(-6, 11, -10, 4);

const shipGroup = shipB.build();
scene.add(shipGroup);

// ---------- Clouds ----------
const clouds = [];
function makeCloud(cx, cy, cz, scale) {
  const b = new VoxelBuilder();
  for (let dx = -scale; dx <= scale; dx++)
    for (let dy = -1; dy <= 1; dy++)
      for (let dz = -scale; dz <= scale; dz++)
        if (dx * dx + dz * dz + dy * dy * 2 <= scale * scale + 2 && !(Math.abs(dx) === scale && Math.abs(dz) === scale))
          b.add(dx, dy, dz, dy < 0 ? '#cfe4f2' : '#ffffff');
  const g = b.build();
  g.position.set(cx, cy, cz);
  g.traverse(o => { if (o.isMesh) o.castShadow = false; });
  scene.add(g);
  clouds.push(g);
}
makeCloud(-18, 22, -12, 3);
makeCloud(-5, 24, 4, 4);
makeCloud(10, 21, -6, 3);
makeCloud(18, 23, 10, 3);
makeCloud(-10, 25, 14, 2);

// ---------- Birds ----------
const birds = [];
function makeBird(phase) {
  const b = new VoxelBuilder();
  b.add(0, 0, 0, '#222222');
  b.add(-1, 0, 1, '#222222');
  b.add(1, 0, 1, '#222222');
  const g = b.build();
  g.scale.setScalar(0.8);
  g.userData.phase = phase;
  g.traverse(o => { if (o.isMesh) o.castShadow = false; });
  scene.add(g);
  birds.push(g);
}
makeBird(0); makeBird(2.1); makeBird(4.2);

// lighthouse lamp
const lighthouseLight = new THREE.PointLight(0xffd95a, 12, 12, 1.5);
lighthouseLight.position.set(-15, 11, -13);
scene.add(lighthouseLight);

// ---------- UI ----------
const rotateBtn = document.getElementById('rotateBtn');
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  rotateBtn.textContent = controls.autoRotate ? '⏸ Pause rotation' : '▶ Auto-rotate';
});
document.getElementById('resetBtn').addEventListener('click', () => {
  camera.position.set(18, 14, 18);
  controls.target.set(0, 4, -4);
});

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // gentle bobbing on the water
  shipGroup.position.y = Math.sin(t * 1.2) * 0.12;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.015;
  shipGroup.rotation.x = Math.cos(t * 0.7) * 0.01;

  for (const c of clouds) {
    c.position.x += 0.015;
    if (c.position.x > 35) c.position.x = -35;
  }
  for (const bird of birds) {
    const a = t * 0.5 + bird.userData.phase;
    bird.position.set(Math.cos(a) * 14, 13 + Math.sin(t + bird.userData.phase) * 1, Math.sin(a) * 14);
    bird.rotation.y = -a;
  }
  lighthouseLight.intensity = Math.sin(t * 3) > 0.2 ? 18 : 3;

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