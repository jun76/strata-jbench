Here's a complete, self-contained voxel scene. Save it as `harbor.html` and open it in Chrome — it loads Three.js from a CDN, renders instantly, and gives you full mouse control (drag to orbit, scroll to zoom, right-drag to pan). The ship even gently bobs on the waves while seagulls circle overhead.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #aee0f5; }
  #hud {
    position: fixed; top: 12px; left: 14px; color: #1e3a4f;
    font: 14px/1.5 system-ui, sans-serif;
    background: rgba(255,255,255,.7); padding: 8px 14px;
    border-radius: 10px; pointer-events: none;
  }
</style>
</head>
<body>
<div id="hud"><b>⛵ A Sailing Ship Calling at a Harbor</b><br>
Drag: rotate &nbsp;•&nbsp; Scroll: zoom &nbsp;•&nbsp; Right-drag: pan</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Renderer / scene / camera ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xaee0f5);
scene.fog = new THREE.Fog(0xaee0f5, 70, 170);

const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 500);
camera.position.set(26, 17, 30);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, -1);
controls.enableDamping = true;
controls.maxPolarAngle = Math.PI * 0.49;

// ---------- Lights ----------
scene.add(new THREE.AmbientLight(0xbfd8ff, 0.8));
const sun = new THREE.DirectionalLight(0xfff2d8, 1.7);
sun.position.set(35, 45, 20);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -50, right: 50, top: 50, bottom: -50, near: 1, far: 150 });
scene.add(sun);

// ---------- Voxel helpers ----------
const staticV = [], shipV = [];
const V = (arr, x, y, z, c) => arr.push([x, y, z, c]);

function line(arr, x0, y0, z0, x1, y1, z1, c) {
  const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0));
  for (let i = 0; i <= n; i++) {
    const t = n ? i / n : 0;
    arr.push([Math.round(x0 + (x1 - x0) * t), Math.round(y0 + (y1 - y0) * t),
              Math.round(z0 + (z1 - z0) * t), c]);
  }
}

function meshify(arr) {
  const m = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1, 1, 1), new THREE.MeshLambertMaterial(), arr.length);
  const d = new THREE.Object3D(), col = new THREE.Color();
  arr.forEach((v, i) => {
    d.position.set(v[0], v[1], v[2]);
    d.updateMatrix();
    m.setMatrixAt(i, d.matrix);
    m.setColorAt(i, col.set(v[3]));
  });
  m.castShadow = m.receiveShadow = true;
  return m;
}

// ---------- Water ----------
for (let x = -46; x <= 46; x++)
  for (let z = -46; z <= 8; z++) {
    const c = Math.random() < 0.12 ? 0x2a67a5 : (Math.random() < 0.5 ? 0x2e6fb0 : 0x3579bd);
    V(staticV, x, -0.5, z, c);   // top surface at y=0
  }

// ---------- Shore & beach ----------
for (let x = -46; x <= 46; x++)
  for (let z = 8; z <= 34; z++) {
    const c = z <= 9 ? 0xd6c08a : (Math.random() < 0.15 ? 0x5f8c44 : 0x6f9c50);
    V(staticV, x, 0, z, c);
  }
// bushes
for (let i = 0; i < 16; i++) {
  const bx = -40 + Math.floor(Math.random() * 80);
  const bz = 12 + Math.floor(Math.random() * 18);
  V(staticV, bx, 1, bz, 0x3f7a34);
  if (Math.random() < 0.5) V(staticV, bx + 1, 1, bz, 0x4c8a3d);
}

// ---------- Pier / dock ----------
for (let x = -15; x <= 12; x++)
  for (let z = -6; z <= -4; z++)
    V(staticV, x, 1, z, x % 2 ? 0x8a6a45 : 0x7d5e3d);
for (const px of [-15, -11, -7, -3, 1, 5, 9, 12])
  for (const pz of [-6, -4])
    for (const py of [-1, 0]) V(staticV, px, py, pz, 0x4a3623);
for (const bx of [-13, -7, -1, 5, 11]) V(staticV, bx, 2, -4, 0x3a2c1d); // bollards

// crates & barrel on the pier
V(staticV, 0, 2, -5, 0xb08040); V(staticV, 1, 2, -5, 0x9a6e36); V(staticV, 0, 3, -5, 0xa87838);
V(staticV, 8, 2, -5, 0x6e4a2a); V(staticV, 8, 3, -5, 0x7d5533);

// ---------- Lighthouse ----------
for (let y = 2; y <= 8; y++) {
  const c = y % 2 ? 0xc0392b : 0xf5f5f0;
  for (let dx = -1; dx <= 1; dx++)
    for (let dz = -1; dz <= 1; dz++) {
      if (Math.abs(dx) + Math.abs(dz) === 2 && y > 3) continue; // taper
      V(staticV, -13 + dx, y, -5 + dz, c);
    }
}
V(staticV, -13, 9, -5, 0xffd94a);  // lamp room
V(staticV, -13, 10, -5, 0xc0392b); // cap

// ---------- Warehouse buildings ----------
function building(x0, x1, z0, z1, h, wall, roofC, doorX) {
  for (let x = x0; x <= x1; x++)
    for (let z = z0; z <= z1; z++)
      for (let y = 1; y <= h; y++) {
        if (!(x === x0 || x === x1 || z === z0 || z === z1)) continue;
        let c = wall;
        if (z === z0 && y === 1 && x === doorX) c = 0x5b3a24;                    // door
        if (z === z0 && (y === 3 || y === 4) && (x - x0) % 3 === 1) c = 0x9fd8ef; // windows
        V(staticV, x, y, z, c);
      }
  for (let x = x0 - 1; x <= x1 + 1; x++)
    for (let z = z0 - 1; z <= z1 + 1; z++) V(staticV, x, h + 1, z, roofC);
}
building(-22, -14, 11, 17, 5, 0x9c4a3c, 0x3f3f46, -18);
building(4, 11, 13, 19, 4, 0xd8c9a3, 0x7a4a2f, 7);

// ---------- Buoys ----------
V(staticV, 16, 0, 3, 0xd0342c); V(staticV, 16, 1, 3, 0xf0f0f0);
V(staticV, -19, 0, 4, 0x2e8b57);

// ---------- Mooring ropes (ship -> pier) ----------
line(staticV, 6, 3, -2, 6, 1, -4, 0xc9b489);
line(staticV, -2, 3, -2, -2, 1, -4, 0xc9b489);

// ---------- The sailing ship ----------
const hullW = x => Math.abs(x) >= 9 ? 1 : 2;
for (let x = -9; x <= 9; x++) {
  const w = hullW(x);
  for (let z = -(w - 1); z <= w - 1; z++) V(shipV, x, 0, z, 0x54351f); // narrow bottom
  for (let z = -w; z <= w; z++) {
    const outer = Math.abs(z) === w || x === 9 || x === -9;
    V(shipV, x, 1, z, outer ? 0xd9a441 : 0x6b4423);           // gold stripe course
    V(shipV, x, 2, z, outer ? 0x54351f : 0xb08850);           // gunwale / deck
  }
}
for (let x = -5; x <= 8; x += 2) { V(shipV, x, 3, 2, 0x4a2f1a); V(shipV, x, 3, -2, 0x4a2f1a); } // rail posts
for (let x = -9; x <= -7; x++) { V(shipV, x, 3, 0, 0xb08850); V(shipV, x, 4, 2, 0x4a2f1a); V(shipV, x, 4, -2, 0x4a2f1a); } // quarterdeck

// masts
for (let y = 3; y <= 15; y++) V(shipV, 3, y, 0, 0x7a5230);   // mainmast
for (let y = 3; y <= 11; y++) V(shipV, -3, y, 0, 0x7a5230);  // foremast

// yards
for (let z = -4; z <= 4; z++) V(shipV, 3, 13, z, 0x7a5230);
for (let z = -5; z <= 5; z++) V(shipV, 3, 9, z, 0x7a5230);
for (let z = -3; z <= 3; z++) V(shipV, -3, 10, z, 0x7a5230);

// billowing sails (bulge toward the bow)
function sail(xm, y0, y1, halfZ, bulgeMax) {
  for (let z = -halfZ; z <= halfZ; z++) {
    const b = Math.round((1 - Math.abs(z) / halfZ) * bulgeMax);
    for (let y = y0; y <= y1; y++)
      V(shipV, xm + b, y, z, (y + z) % 2 ? 0xf2ead8 : 0xe6dbc2);
  }
}
sail(3, 10, 12, 4, 1);
sail(3, 5, 8, 5, 2);
sail(-3, 6, 8, 3, 1);

// bowsprit, stays, flag
line(shipV, 9, 3, 0, 13, 5, 0, 0x7a5230);
line(shipV, 3, 14, 0, 13, 5, 0, 0xd8c9a3);   // forestay
line(shipV, 3, 14, 0, -8, 4, 0, 0xd8c9a3);   // backstay
V(shipV, 4, 15, 0, 0xc0392b); V(shipV, 5, 15, 0, 0xc0392b); // flag

const shipGroup = new THREE.Group();
shipGroup.add(meshify(shipV));
scene.add(shipGroup);
scene.add(meshify(staticV));

// ---------- Seagulls ----------
const gulls = [];
for (let i = 0; i < 3; i++) {
  const g = new THREE.Group();
  const white = new THREE.MeshLambertMaterial({ color: 0xffffff });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.35, 0.35), white);
  const wings = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.1, 1.5), white);
  wings.position.y = 0.12;
  g.add(body, wings);
  g.traverse(o => o.castShadow = true);
  scene.add(g);
  gulls.push({ g, phase: i * 2.1, r: 15 + i * 4, h: 11 + i * 2, speed: 0.22 + i * 0.06 });
}

// ---------- Animate ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  shipGroup.position.y = 0.18 * Math.sin(t * 0.9);
  shipGroup.rotation.x = 0.025 * Math.sin(t * 0.7);
  shipGroup.rotation.z = 0.015 * Math.sin(t * 0.5 + 1);

  for (const s of gulls) {
    const a = t * s.speed + s.phase;
    s.g.position.set(Math.cos(a) * s.r, s.h + Math.sin(t * 1.3 + s.phase) * 0.6,
                     Math.sin(a) * s.r * 0.6 + 2);
    s.g.rotation.y = -a;
  }

  controls.update();
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:**
- **The ship** — a full voxel galleon with tapered hull, gold stripe course, deck railings, quarterdeck, bowsprit, two masts with yards, gently **bulging billowing sails**, rigging lines, and a red flag. It bobs and rolls on the water.
- **The harbor** — a wooden pier with pilings, bollards, crates and barrels, a red-and-white striped **lighthouse**, two warehouses with windows and doors, mooring ropes tying the ship to the dock, and floating buoys.
- **Atmosphere** — a varied-blue voxel sea, sandy beach, grassy shore with bushes, soft shadows, fog, and three animated seagulls circling the harbor.

Everything is drawn with `InstancedMesh` (one draw call per group), so it runs smoothly, and the only dependency is Three.js from the CDN — no build step needed.