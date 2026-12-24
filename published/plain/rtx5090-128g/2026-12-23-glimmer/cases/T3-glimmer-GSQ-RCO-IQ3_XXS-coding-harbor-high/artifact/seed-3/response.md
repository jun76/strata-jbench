```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; overflow: hidden; font-family: Arial, Helvetica, sans-serif; background: #87c5e8; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 18px; left: 18px; z-index: 10;
    background: rgba(255,255,255,0.82); backdrop-filter: blur(8px);
    border: 1px solid rgba(255,255,255,0.7); border-radius: 14px;
    padding: 14px 18px; max-width: 340px; box-shadow: 0 8px 24px rgba(0,0,0,0.18);
  }
  .panel h1 { margin: 0 0 6px; font-size: 24px; letter-spacing: 0.5px; color: #17324a; }
  .panel p { margin: 0; font-size: 13px; line-height: 1.5; color: #42586a; }
  .badge {
    display: inline-block; margin-bottom: 10px; padding: 4px 8px; border-radius: 999px;
    background: #2f86c4; color: white; font-size: 11px; font-weight: bold; letter-spacing: 0.08em;
  }
  .controls {
    position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%); z-index: 10;
    display: flex; gap: 10px; align-items: center;
  }
  .controls button {
    border: none; border-radius: 10px; padding: 10px 14px; cursor: pointer;
    background: rgba(255,255,255,0.9); color: #17324a; font-weight: bold; font-size: 13px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  }
  .controls button:hover { background: #fff; }
  .hint { font-size: 12px; color: #17324a; background: rgba(255,255,255,0.75); padding: 10px 12px; border-radius: 10px; }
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
  <span class="badge">VOXEL ART • 3D</span>
  <h1>⚓ A Sailing Ship at Harbor</h1>
  <p>A three-masted sailing ship moored beside a dock, lighthouse, houses, crates and barrels — built entirely from voxels.</p>
</div>

<div class="controls">
  <button id="resetBtn">Reset View</button>
  <button id="rotateBtn">Pause Rotation</button>
  <div class="hint">Drag to orbit • Scroll to zoom • Right-drag to pan</div>
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c5e8);
scene.fog = new THREE.Fog(0x87c5e8, 80, 170);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 300);
camera.position.set(38, 28, 38);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 6, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 15;
controls.maxDistance = 95;
controls.maxPolarAngle = Math.PI * 0.49;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;

/* ---------- Lights ---------- */
scene.add(new THREE.HemisphereLight(0xbfd9ff, 0x6a5a3a, 1.0));

const sun = new THREE.DirectionalLight(0xfff2cc, 1.8);
sun.position.set(35, 55, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55;
sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55;
sun.shadow.camera.bottom = -55;
sun.shadow.camera.far = 140;
sun.shadow.bias = -0.0005;
scene.add(sun);

const beacon = new THREE.PointLight(0xffdd55, 28, 35, 2);
beacon.position.set(34.5, 11, -23.5);
scene.add(beacon);

/* ---------- Voxel builder ---------- */
function createBuilder() {
  const map = new Map();
  const key = (x, y, z) => x + ',' + y + ',' + z;

  function add(x, y, z, color) {
    map.set(key(x, y, z), { x, y, z, color });
  }

  function box(x0, x1, y0, y1, z0, z1, color) {
    for (let x = x0; x <= x1; x++)
      for (let y = y0; y <= y1; y++)
        for (let z = z0; z <= z1; z++)
          add(x, y, z, color);
  }

  function line(x1, y1, z1, x2, y2, z2, color) {
    const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
    if (steps === 0) { add(x1, y1, z1, color); return; }
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      add(
        Math.round(x1 + (x2 - x1) * t),
        Math.round(y1 + (y2 - y1) * t),
        Math.round(z1 + (z2 - z1) * t),
        color
      );
    }
  }

  function build() {
    const mesh = new THREE.InstancedMesh(
      new THREE.BoxGeometry(1, 1, 1),
      new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0.05 }),
      map.size
    );
    const m = new THREE.Matrix4();
    const col = new THREE.Color();
    let i = 0;
    map.forEach(v => {
      m.makeTranslation(v.x, v.y, v.z);
      mesh.setMatrixAt(i, m);
      mesh.setColorAt(i, col.set(v.color));
      i++;
    });
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    return mesh;
  }

  return { add, box, line, build };
}

/* ---------- Static: water, land, dock, harbor ---------- */
const staticB = createBuilder();

// Water
for (let x = -32; x <= 19; x++) {
  for (let z = -32; z <= 32; z++) {
    let color = '#2470ad';
    if ((x + z) % 9 === 0) color = '#e8f4f8';
    else if ((x * 3 + z * 5) % 4 === 0) color = '#2f86c4';
    staticB.add(x, 0, z, color);
  }
}

// Distant shores / hills
for (let x = -32; x <= 19; x++) {
  staticB.add(x, 1, -31, '#5a8a3a');
  staticB.add(x, 1, 31, '#5a8a3a');
  if (x % 3 === 0) staticB.add(x, 2, -31, '#4a7a3a');
  if (x % 4 === 0) staticB.add(x, 2, 31, '#4a7a3a');
}
for (let z = -30; z <= 30; z++) {
  staticB.add(-32, 1, z, '#7a7f7a');
  if (z % 4 === 0) staticB.add(-32, 2, z, '#5a8a3a');
}

// Land
for (let x = 20; x <= 40; x++) {
  for (let z = -30; z <= 30; z++) {
    staticB.add(x, 0, z, ((x + z) % 2 === 0) ? '#d9c49a' : '#cbb78e');
    if ((x * 13 + z * 7) % 17 === 0) staticB.add(x, 1, z, '#bfae83');
  }
}

// Dock platform
for (let x = 12; x <= 20; x++) {
  for (let z = -11; z <= 11; z++) {
    staticB.add(x, 1, z, (x % 2 === 0) ? '#8a5a2b' : '#9c6b36');
  }
}
// Dock piles
for (const x of [12, 19]) {
  for (const z of [-10, -5, 0, 5, 10]) staticB.add(x, 0, z, '#3a2a18');
}
// Dock posts
for (const z of [-10, 10]) staticB.box(12, 12, 2, 3, z, z, '#3a2a18');

// Foam around the ship and dock
for (let z = -17; z <= 17; z++) {
  if (z % 3 === 0) { staticB.add(-5, 1, z, '#ffffff'); staticB.add(5, 1, z, '#ffffff'); }
  if (z % 4 === 0) { staticB.add(-6, 1, z, '#d9eef8'); staticB.add(6, 1, z, '#d9eef8'); }
}
for (let z = -11; z <= 11; z++) if (z % 3 === 0) staticB.add(11, 1, z, '#ffffff');

// Gangplank from dock to ship
for (let x = 4; x <= 12; x++) {
  const y = Math.round(4 - (x - 4) * 0.3);
  staticB.add(x, y, 0, '#a06a35');
  staticB.add(x, y + 1, -1, '#5d3a1f');
}

// Buoys
for (const [x, z, c] of [[-10, 10, '#c03030'], [-12, -8, '#ffffff'], [10, -12, '#c03030'], [-8, -18, '#ffffff']]) {
  staticB.add(x, 1, z, c);
  staticB.add(x, 2, z, '#ffffff');
}

// Small rowboat
staticB.box(-9, -5, 1, 1, 13, 15, '#5d3a1f');
staticB.box(-8, -6, 2, 2, 14, 14, '#d9b978');
staticB.add(-7, 3, 14, '#2e5a8a');
staticB.add(-7, 4, 14, '#e8b88a');

// Crates and barrels on the dock
staticB.box(14, 15, 2, 2, -8, -7, '#c19a5b');
staticB.box(14, 15, 3, 3, -8, -7, '#b78d4f');
staticB.box(16, 16, 2, 2, -8, -7, '#c19a5b');
staticB.box(15, 16, 2, 2, 5, 6, '#7a4a26');
staticB.box(15, 16, 3, 3, 5, 6, '#5d3820');
staticB.box(18, 19, 2, 2, 8, 9, '#c19a5b');

// Houses
function house(x0, z0, w, d, wall, roof) {
  staticB.box(x0, x0 + w - 1, 1, 3, z0, z0 + d - 1, wall);
  staticB.add(x0, 1, z0 + Math.floor(d / 2), '#4a3320');
  staticB.add(x0, 2, z0 + 1, '#2e5a8a');
  staticB.add(x0, 2, z0 + d - 2, '#2e5a8a');
  staticB.box(x0 - 1, x0 + w, 4, 4, z0 - 1, z0 + d, roof);
  staticB.box(x0, x0 + w - 1, 5, 5, z0, z0 + d - 1, roof);
  if (w >= 4) staticB.box(x0 + 1, x0 + w - 2, 6, 6, z0 + 1, z0 + d - 2, roof);
}
house(26, -20, 5, 5, '#efe0b0', '#a04040');
house(26, -10, 5, 5, '#f0e8d8', '#3a6bb0');
house(26, 0, 5, 5, '#e8c49a', '#7a4a28');
house(26, 10, 5, 5, '#b8b8b8', '#4a7a3a');

// Warehouse
staticB.box(33, 39, 1, 4, -13, 3, '#8a6a45');
staticB.box(32, 40, 5, 5, -14, 4, '#4a4a4a');
staticB.box(34, 38, 6, 6, -12, 2, '#4a4a4a');
for (const z of [-10, -5, 0]) staticB.add(33, 2, z, '#2e5a8a');
staticB.add(33, 1, -5, '#3a2a18');

// Lighthouse
staticB.box(33, 36, 0, 0, -25, -22, '#8a8d8f');
for (let y = 1; y <= 8; y++) {
  staticB.box(34, 35, y, y, -24, -23, (y % 2 === 0) ? '#c03030' : '#ffffff');
}
staticB.box(33, 36, 9, 9, -25, -22, '#222222');
staticB.box(34, 35, 10, 10, -24, -23, '#ffdd55');

// Trees
function tree(x, z) {
  staticB.box(x, x, 1, 3, z, z, '#6b4423');
  staticB.box(x - 1, x + 1, 4, 4, z - 1, z + 1, '#3d8a35');
  staticB.box(x - 1, x + 1, 5, 5, z - 1, z + 1, '#4aa84a');
  staticB.add(x, 6, z, '#5ab85a');
}
tree(28, 18);
tree(34, 18);
tree(29, -26);
tree(28, 24);

/* ---------- Ship ---------- */
const shipB = createBuilder();

// Tapered hull
for (let z = -16; z <= 16; z++) {
  let half;
  if (z < -8) half = Math.round(((z + 16) / 8) * 3);
  else if (z > 8) half = Math.round(((16 - z) / 8) * 3);
  else half = 3;

  for (let x = -half; x <= half; x++) {
    shipB.add(x, 1, z, '#8a2e2e');
    shipB.add(x, 2, z, '#4a2e18');
    shipB.add(x, 3, z, '#6b4526');
  }
  if (half >= 1) {
    for (let x = -(half - 1); x <= half - 1; x++) {
      shipB.add(x, 4, z, ((x + z) % 2 === 0) ? '#d9b978' : '#cfa86a');
    }
  }
}

// Bow figurehead
shipB.add(0, 3, -17, '#d9a832');
shipB.add(0, 4, -17, '#d9a832');

// Stern cabin
shipB.box(-2, 2, 5, 5, 10, 14, '#f0ead8');
shipB.add(-2, 5, 11, '#2e5a8a');
shipB.add(2, 5, 12, '#2e5a8a');
shipB.add(-2, 5, 13, '#2e5a8a');
shipB.box(-3, 3, 6, 6, 9, 15, '#8a2e2e');
shipB.box(-2, 2, 7, 7, 11, 13, '#5d2323');

// Bow cabin
shipB.box(-1, 1, 5, 5, -12, -9, '#7a5230');
shipB.add(-1, 5, -11, '#2e5a8a');
shipB.add(1, 5, -10, '#2e5a8a');

// Masts
shipB.box(0, 0, 5, 18, -11, -11, '#4a3320'); // bow mast
shipB.box(0, 0, 5, 24, 0, 0, '#4a3320');     // main mast
shipB.box(0, 0, 5, 18, 11, 11, '#4a3320');   // stern mast

// Yards
shipB.box(-6, 6, 18, 18, -11, -11, '#5d3a1f');
shipB.box(-6, 6, 20, 20, 0, 0, '#5d3a1f');
shipB.box(-4, 4, 24, 24, 0, 0, '#5d3a1f');
shipB.box(-6, 6, 17, 17, 11, 11, '#5d3a1f');

// Sails
shipB.box(-4, 4, 12, 17, -11, -11, '#f5f0e6');
shipB.box(-5, 5, 13, 19, 0, 0, '#f5f0e6');
shipB.box(-3, 3, 21, 23, 0, 0, '#f5f0e6');
shipB.box(-4, 4, 11, 16, 11, 11, '#f5f0e6');

// Sail shading / seams
for (let x = -4; x <= 4; x += 2) for (let y = 12; y <= 17; y++) shipB.add(x, y, -11, '#e6e0d0');
for (let x = -5; x <= 5; x += 2) for (let y = 13; y <= 19; y++) shipB.add(x, y, 0, '#e6e0d0');
for (let x = -3; x <= 3; x += 2) for (let y = 21; y <= 23; y++) shipB.add(x, y, 0, '#e6e0d0');
for (let x = -4; x <= 4; x += 2) for (let y = 11; y <= 16; y++) shipB.add(x, y, 11, '#e6e0d0');
for (let x = -4; x <= 4; x++) shipB.add(x, 14, -11, '#c8c0b0');
for (let x = -5; x <= 5; x++) shipB.add(x, 15, 0, '#c8c0b0');
for (let x = -5; x <= 5; x++) shipB.add(x, 18, 0, '#c8c0b0');
for (let x = -4; x <= 4; x++) shipB.add(x, 13, 11, '#c8c0b0');

// Triangular jib sails
for (let z = -10; z <= -2; z++) {
  const topY = Math.round(16 - (z + 11) * 0.9);
  for (let y = 7; y <= topY; y++) shipB.add(1, y, z, '#f2ece0');
}
for (let z = 2; z <= 10; z++) {
  const topY = Math.round(15 - (z - 1) * 0.8);
  for (let y = 7; y <= topY; y++) shipB.add(-1, y, z, '#f2ece0');
}

// Rigging
shipB.line(0, 24, 0, 0, 5, -16, '#222222');
shipB.line(0, 24, 0, 0, 6, 15, '#222222');
shipB.line(0, 18, -11, 0, 5, -16, '#333333');
shipB.line(0, 17, 11, 0, 6, 15, '#333333');
shipB.line(0, 18, -11, 0, 24, 0, '#333333');
shipB.line(0, 17, 11, 0, 24, 0, '#333333');

// Flags
shipB.box(1, 2, 25, 26, 0, 0, '#c03030');
shipB.box(1, 2, 19, 19, -11, -11, '#d9a832');
shipB.box(1, 2, 18, 18, 11, 11, '#3a6bb0');

// Cannons
for (const z of [-6, -3, 3, 6]) {
  for (const side of [-1, 1]) {
    shipB.add(side * 2, 5, z, '#222222');
    shipB.add(side * 3, 5, z, '#d9a832');
  }
}

// Deck cargo and crew
shipB.box(2, 2, 5, 5, 8, 8, '#7a4a26');
shipB.box(-2, -2, 5, 5, -7, -7, '#c19a5b');
function crew(x, z, body) {
  shipB.add(x, 5, z, body);
  shipB.add(x, 6, z, '#e8b88a');
}
crew(2, -5, '#2e5a8a');
crew(-2, 5, '#a03030');
crew(1, -12, '#4a7a3a');
crew(-1, 8, '#7a5230');

/* ---------- Clouds ---------- */
const cloudB = createBuilder();
function cloud(cx, cy, cz, w) {
  cloudB.box(cx, cx + w, cy, cy, cz, cz + 2, '#ffffff');
  cloudB.box(cx + 1, cx + w - 1, cy + 1, cy + 1, cz, cz + 2, '#f0f0f0');
  cloudB.box(cx + 2, cx + w - 2, cy + 2, cy + 2, cz + 1, cz + 1, '#ffffff');
}
cloud(-18, 20, -12, 6);
cloud(10, 22, 15, 7);
cloud(24, 21, -20, 5);
cloud(-8, 24, 8, 5);

/* ---------- Add to scene ---------- */
scene.add(staticB.build());

const shipGroup = new THREE.Group();
shipGroup.add(shipB.build());
scene.add(shipGroup);

const cloudsGroup = new THREE.Group();
cloudsGroup.add(cloudB.build());
scene.add(cloudsGroup);

/* ---------- UI ---------- */
const resetBtn = document.getElementById('resetBtn');
const rotateBtn = document.getElementById('rotateBtn');

resetBtn.addEventListener('click', () => {
  camera.position.set(38, 28, 38);
  controls.target.set(0, 6, 0);
});

function updateRotateBtn() {
  rotateBtn.textContent = controls.autoRotate ? 'Pause Rotation' : 'Resume Rotation';
}
rotateBtn.addEventListener('click', () => {
  controls.autoRotate = !controls.autoRotate;
  updateRotateBtn();
});
controls.addEventListener('start', () => {
  if (controls.autoRotate) { controls.autoRotate = false; updateRotateBtn(); }
});

/* ---------- Resize ---------- */
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ---------- Animation ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  shipGroup.position.y = Math.sin(t * 0.9) * 0.18;
  shipGroup.rotation.z = Math.sin(t * 0.9) * 0.012;
  shipGroup.rotation.x = Math.sin(t * 0.6 + 1) * 0.008;

  cloudsGroup.position.x += 0.015;
  if (cloudsGroup.position.x > 22) cloudsGroup.position.x = -22;

  beacon.intensity = 22 + Math.sin(t * 4) * 12;

  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```