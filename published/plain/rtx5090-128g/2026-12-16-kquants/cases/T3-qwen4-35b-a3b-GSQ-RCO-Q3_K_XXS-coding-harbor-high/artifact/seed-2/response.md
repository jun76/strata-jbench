Here's a complete, self-contained voxel harbor scene. Save it as an `.html` file and open in Chrome (it loads Three.js from a CDN, so it needs internet). Drag to orbit, scroll to zoom.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #9fd4ee; }
  #info {
    position: fixed; top: 10px; left: 12px; z-index: 2;
    color: #08304a; font-family: system-ui, sans-serif; font-size: 14px;
    background: rgba(255,255,255,.7); padding: 8px 12px; border-radius: 8px;
    user-select: none; pointer-events: none;
  }
</style>
</head>
<body>
<div id="info">⛵ Voxel Harbor — drag to orbit, scroll to zoom</div>

<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- renderer / scene / camera ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd4ee);
scene.fog = new THREE.Fog(0x9fd4ee, 90, 220);

const camera = new THREE.PerspectiveCamera(55, innerWidth / innerHeight, 0.1, 500);
camera.position.set(38, 24, 36);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(6, 4, -4);
controls.enableDamping = true;
controls.maxPolarAngle = 1.52;
controls.minDistance = 12;
controls.maxDistance = 140;

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x33506b, 0.9));
const sun = new THREE.DirectionalLight(0xfff2d0, 1.6);
sun.position.set(45, 60, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -80, right: 80, top: 80, bottom: -80, near: 1, far: 200 });
scene.add(sun);

/* ---------- voxel helpers ---------- */
const BOX = new THREE.BoxGeometry(1, 1, 1);
const put = (store, x, y, z, c) => ((store[c] ??= []).push([x, y, z]), store);
function build(store, parent) {
  for (const c in store) {
    const list = store[c];
    const mesh = new THREE.InstancedMesh(BOX, new THREE.MeshLambertMaterial({ color: c }), list.length);
    const m = new THREE.Matrix4();
    list.forEach(([x, y, z], i) => { m.setPosition(x, y, z); mesh.setMatrixAt(i, m); });
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    parent.add(mesh);
  }
}

const A = {};   // static world voxels
const S = {};   // ship voxels (own group so it can rock)

/* ---------- shore ---------- */
for (let x = -42; x <= 42; x++) {
  for (let z = -32; z <= -13; z++) {
    put(A, x, 0, z, 0xb59b6d);                                   // sand / quay side
    put(A, x, 1, z, Math.abs(x * 7 + z * 13) % 11 === 0 ? 0x7cb342 : 0xa8a29a); // cobble + grass patches
  }
}

/* ---------- pier / jetty ---------- */
for (let x = -6; x <= 2; x++)
  for (let z = -13; z <= 6; z++) put(A, x, 1, z, 0x8a6a45);
for (const [px, pz] of [[-6,-11],[-6,-4],[-6,3],[-6,6],[2,-11],[2,-4],[2,3],[2,6]])
  put(A, px, 0, pz, 0x5d452c);                                   // piles
put(A, 1, 2,  4, 0x2b2b2b);                                      // bollards
put(A, 1, 2, -8, 0x2b2b2b);
for (let x = -5; x <= -4; x++) for (let y = 2; y <= 3; y++) for (let z = -3; z <= -2; z++) put(A, x, y, z, 0xb07a3e);
for (let x = -4; x <= -3; x++) for (let y = 2; y <= 3; y++) put(A, x, y, 0, 0x9a6a33);
put(A, 0, 2, -6, 0x7a4a24); put(A, 0, 3, -6, 0x7a4a24);          // barrels

/* ---------- buildings ---------- */
function house(cx, cz, w, d, wall, roof) {
  for (let x = cx; x <= cx + w; x++)
    for (let z = cz; z <= cz + d; z++)
      for (let y = 2; y <= 4; y++)
        if (x === cx || x === cx + w || z === cz || z === cz + d) {
          const door = z === cz + d && x === cx + ((w / 2) | 0) && y <= 3;
          const win  = y === 3 && (x === cx || x === cx + w) && z !== cz && z !== cz + d;
          put(A, x, y, z, door ? 0x6b4226 : win ? 0x9ad1ff : wall);
        }
  for (let y = 5; y <= 7; y++) {
    const i = y - 4;
    for (let x = cx - 1 + i; x <= cx + w + 1 - i; x++)
      for (let z = cz - 1 + i; z <= cz + d + 1 - i; z++) put(A, x, y, z, roof);
  }
}
house(-34, -24, 6, 5, 0xe8d8b8, 0xc0392b);
house(-20, -24, 6, 5, 0x7fb3d5, 0x5d452c);
house(  2, -24, 6, 5, 0xf0d264, 0xc0392b);
house( 16, -24, 8, 6, 0x9a8866, 0x6d5a3f);

/* ---------- lighthouse ---------- */
for (let y = 2; y <= 12; y++) {
  const r = y <= 5 ? 2 : 1;
  for (let x = -r; x <= r; x++)
    for (let z = -r; z <= r; z++)
      put(A, 33 + x, y, -20 + z, (y >= 7 && y <= 8) ? 0xc0392b : 0xf2f2f2);
}
put(A, 33, 13, -20, 0xffd54f);   // lamp
put(A, 33, 14, -20, 0xc0392b);   // cap
const lamp = new THREE.PointLight(0xffe08a, 60, 60, 2);
lamp.position.set(33, 13, -20);
scene.add(lamp);

/* ---------- the ship ---------- */
const HULL = 0x7a4a24, HULL_D = 0x5d3a1a, DECK = 0xd2a56a, RIM = 0x8a5a2e,
      SAIL = 0xf5f0e6, MAST = 0x6e4522, RED = 0xc0392b;

// hull with tapered bow & stern
for (let z = -9; z <= 9; z++) {
  const half  = Math.max(0, Math.min(3, 9 - Math.abs(z)));
  const halfL = Math.max(0, half - 1);
  for (let x = -halfL; x <= halfL; x++) put(S, x, 0, z, HULL_D);
  for (let x = -half; x <= half; x++) { put(S, x, 1, z, HULL); put(S, x, 2, z, DECK); }
  if (half > 0) for (let x = -half; x <= half; x++)
    if (Math.abs(x) === half) put(S, x, 3, z, RIM);
}

// stern cabin with windows and roof
for (let z = -8; z <= -5; z++)
  for (let x = -2; x <= 2; x++) {
    put(S, x, 3, z, RIM);
    if (Math.abs(x) === 2 || z === -8 || z === -5) {
      const isWin = z === -5 && Math.abs(x) === 1;
      put(S, x, 4, z, isWin ? 0x9ad1ff : HULL);
    }
  }
for (let z = -8; z <= -5; z++) for (let x = -2; x <= 2; x++) put(S, x, 5, z, RIM);

// masts
for (let y = 3; y <= 13; y++) put(S, 0, y,  0, MAST);   // main
for (let y = 3; y <= 10; y++) put(S, 0, y,  5, MAST);   // fore
for (let y = 3; y <=  9; y++) put(S, 0, y, -4, MAST);   // mizzen

// billowing square sails on yards
function squareSail(mastZ, yardY, width) {
  for (let x = -width - 1; x <= width + 1; x++) if (x !== 0) put(S, x, yardY, mastZ, MAST);
  for (let x = -width; x <= width; x++) {
    const t = (x + width) / (2 * width);
    const bulge = Math.round(Math.sin(t * Math.PI) * 1.5);
    for (let y = yardY - 1; y >= yardY - 3; y--) put(S, x, y, mastZ + bulge, SAIL);
  }
}
squareSail( 0, 12, 2);
squareSail( 0,  6, 3);
squareSail( 5,  9, 2);
squareSail(-4,  8, 2);

// bowsprit + flag
for (let z = 10; z <= 12; z++) put(S, 0, 3, z, MAST);
put(S, 1, 13, 0, RED); put(S, 2, 13, 0, RED);

const ship = new THREE.Group();
build(S, ship);
ship.position.set(8, 0, 0);
scene.add(ship);
build(A, scene);

/* ---------- animated water ---------- */
const waterPos = [];
const water = new THREE.InstancedMesh(
  BOX, new THREE.MeshLambertMaterial(), 91 * 47
);
water.receiveShadow = true;
const col = new THREE.Color();
let wi = 0;
for (let x = -45; x <= 45; x++)
  for (let z = -12; z <= 34; z++) {
    waterPos.push([x, z]);
    col.setHex([0x2f86c9, 0x2a76b5, 0x3a94d6][Math.abs(x * 3 + z * 5) % 3]);
    water.setColorAt(wi++, col);
  }
water.instanceColor.needsUpdate = true;
scene.add(water);

/* ---------- clouds & sun ---------- */
const clouds = [];
function cloud(x, y, z, s) {
  const g = new THREE.Group();
  const mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
  for (const [bx, by, bz, sx, sy, sz] of [
    [0,0,0,3,1.5,2], [2,.5,.5,2,1.2,1.6], [-2,.3,-.4,2,1.2,1.5], [1,-.2,1,1.6,1,1.2], [-1,.6,.8,1.4,1,1]
  ]) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(sx * s, sy * s, sz * s), mat);
    m.position.set(bx * s, by * s, bz * s);
    g.add(m);
  }
  g.position.set(x, y, z);
  g.userData.speed = 0.6 + Math.random() * 0.8;
  scene.add(g);
  clouds.push(g);
}
cloud(-30, 24, -15, 2.0); cloud(5, 27, -25, 2.6); cloud(35, 22, 5, 1.8); cloud(-15, 26, 15, 2.2);

const sunBox = new THREE.Mesh(new THREE.BoxGeometry(7, 7, 2), new THREE.MeshBasicMaterial({ color: 0xffe066 }));
sunBox.position.set(60, 46, 34);
scene.add(sunBox);

/* ---------- animation ---------- */
const clock = new THREE.Clock();
const dummy = new THREE.Object3D();

function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // ship rock & bob
  ship.rotation.z = 0.05 * Math.sin(t * 0.9);
  ship.rotation.x = 0.02 * Math.sin(t * 0.7 + 1.3);
  ship.position.y = 0.15 * Math.sin(t * 0.9 + 0.5);

  // waves
  for (let i = 0; i < waterPos.length; i++) {
    const [x, z] = waterPos[i];
    dummy.position.set(x,
      0.22 * Math.sin(x * 0.35 + t * 1.4) + 0.18 * Math.sin(z * 0.45 + t * 1.1 + x * 0.1), z);
    dummy.updateMatrix();
    water.setMatrixAt(i, dummy.matrix);
  }
  water.instanceMatrix.needsUpdate = true;

  // drifting clouds
  for (const c of clouds) {
    c.position.x += c.userData.speed * 0.02;
    if (c.position.x > 60) c.position.x = -60;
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

What's in the scene:
- **Sailing ship** — tapered hull, deck with gunwales, stern cabin with windows, three masts with billowing square sails, bowsprit, and a red flag. It gently rocks and bobs on the waves.
- **Harbor** — a wooden jetty with piles, bollards, crates and barrels, colorful waterfront houses, and a red-and-white striped lighthouse with a warm point light.
- **Environment** — animated three-tone voxel water, drifting voxel clouds, a blocky sun, soft shadows, and atmospheric fog.
- **Controls** — OrbitControls with damping: drag to orbit, scroll to zoom.

Everything is built from instanced voxel cubes (one `InstancedMesh` per color) so it renders fast, and it's all in one file with no build step.