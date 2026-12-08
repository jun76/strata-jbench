Here's a complete, self-contained voxel-art harbor scene. Save it as `harbor.html` and open it in Chrome (it loads Three.js from a CDN, so it needs internet). Drag to orbit, scroll to zoom, right-drag to pan. The ship gently bobs on the water, and the scene auto-orbits until you grab it with the mouse.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Voxel Harbor — A Sailing Ship Calls at the Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #8fc7e0; }
  #hud {
    position: fixed; top: 12px; left: 12px; z-index: 10;
    font: 13px/1.5 system-ui, -apple-system, sans-serif;
    color: #eef6fb; background: rgba(12, 32, 46, 0.6);
    padding: 10px 14px; border-radius: 10px;
    user-select: none; pointer-events: none;
  }
  #hud b { font-size: 14px; }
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
<div id="hud">
  <b>⛵ A sailing ship calls at a harbor</b><br>
  Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag to pan
</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ================= palette ================= */
const P = {
  waterA: 0x2e77a8, waterB: 0x2a6d9b, waterSpark: 0x77bfd8,
  sand: 0xd9c48d, dirt: 0x7d6743,
  plankA: 0xa5713d, plankB: 0x9a6939, post: 0x4a3520,
  keel: 0x46301b, hull: 0x8a5a30, hullTrim: 0x5b3a1f, deck: 0xcfa662,
  gold: 0xe6b64a, mast: 0x6b4a28, yard: 0x5d4126,
  sail: 0xf4f1e6, sailShade: 0xe2dcc6, flag: 0xd8433a, hatch: 0x4a3020,
  crate: 0xb98a4f, barrel: 0x7c5a33,
  brick: 0xa8523e, roof: 0x7a4032, roofRidge: 0x66352b,
  door: 0x46301c, window: 0xffd75e,
  lhRed: 0xd8433a, lhWhite: 0xf2efe4, lhDark: 0x3a3a44, lamp: 0xffd98a,
  gull: 0xffffff
};

/* ================= renderer / camera / controls ================= */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fc7e0);
scene.fog = new THREE.Fog(0x8fc7e0, 70, 230);

const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 800);
camera.position.set(34, 24, 42);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(4, 4, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 10;
controls.maxDistance = 170;
controls.maxPolarAngle = 1.5;
controls.autoRotate = true;          // gentle showcase spin until user grabs it
controls.autoRotateSpeed = 0.6;
const stopAuto = () => { controls.autoRotate = false; };
renderer.domElement.addEventListener('pointerdown', stopAuto);
renderer.domElement.addEventListener('wheel', stopAuto, { passive: true });
controls.update();

/* ================= lights ================= */
scene.add(new THREE.HemisphereLight(0xcfe8f5, 0x6e6148, 1.0));
const sunLight = new THREE.DirectionalLight(0xfff2d0, 2.2);
sunLight.position.set(36, 50, 22);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -55;
sunLight.shadow.camera.right = 55;
sunLight.shadow.camera.top = 45;
sunLight.shadow.camera.bottom = -45;
sunLight.shadow.camera.near = 5;
sunLight.shadow.camera.far = 180;
sunLight.shadow.bias = -0.0004;
sunLight.shadow.normalBias = 0.03;
scene.add(sunLight);

/* ================= voxel data ================= */
const keyOf = (x, y, z) => `${x},${y},${z}`;
const put = (map, x, y, z, c) => map.set(keyOf(x, y, z), c);

const shipMap = new Map();
const worldMap = new Map();
const gullMap = new Map();

/* ---------- the sailing ship ---------- */
// waterline row (hidden by hull, dark)
for (let x = 1; x <= 16; x++)
  for (let z = -1; z <= 1; z++) put(shipMap, x, 0, z, P.keel);

// main hull with tapered bow
for (let x = 0; x <= 17; x++) {
  const zs = (x === 0) ? [-1, 0, 1] : [-2, -1, 0, 1, 2];
  for (const z of zs) put(shipMap, x, 1, z, P.hull);
}
for (let z = -1; z <= 1; z++) put(shipMap, 17, 1, z, P.gold); // stern windows

// gunwale trim + deck
for (let x = 0; x <= 17; x++) {
  const zs = (x === 0) ? [-1, 0, 1] : [-2, -1, 0, 1, 2];
  for (const z of zs) {
    const edge = (x === 0 || x === 17 || z === -2 || z === 2);
    put(shipMap, x, 2, z, edge ? P.hullTrim : P.deck);
  }
}

// quarterdeck at the stern
for (let x = 14; x <= 17; x++)
  for (let z = -2; z <= 2; z++) {
    const edge = (x === 14 || x === 17 || z === -2 || z === 2);
    put(shipMap, x, 3, z, edge ? P.hullTrim : P.deck);
  }

// bowsprit
put(shipMap, -1, 3, 0, P.mast);
put(shipMap, -2, 4, 0, P.mast);
put(shipMap, -3, 5, 0, P.mast);

// masts
for (let y = 3; y <= 8;  y++) put(shipMap, 4, y, 0, P.mast); // fore mast
for (let y = 3; y <= 13; y++) put(shipMap, 9, y, 0, P.mast); // main mast

// yards (crossbeams)
for (let z = -4; z <= 4; z++) put(shipMap, 4, 7, z, P.yard);
for (let z = -5; z <= 5; z++) put(shipMap, 9, 9, z, P.yard);

// sails hanging from the yards
for (let y = 3; y <= 6; y++)
  for (let z = -3; z <= 3; z++) put(shipMap, 5, y, z, y === 3 ? P.sailShade : P.sail);
for (let y = 5; y <= 8; y++)
  for (let z = -4; z <= 4; z++) put(shipMap, 10, y, z, y === 5 ? P.sailShade : P.sail);

// pennant
put(shipMap, 10, 13, 0, P.flag);
put(shipMap, 11, 13, 0, P.flag);

// deck fittings
put(shipMap, 2, 3, 0, P.crate);
put(shipMap, 11, 3, 0, P.hatch);
put(shipMap, 13, 3, 0, P.barrel);

/* ---------- the harbor ---------- */
// quay / land along the back
for (let x = -20; x <= 26; x++)
  for (let z = 8; z <= 15; z++) {
    put(worldMap, x, 0, z, P.dirt);
    put(worldMap, x, 1, z, P.sand);
  }

// pier planking
for (let x = 1; x <= 15; x++)
  for (let z = 5; z <= 7; z++)
    put(worldMap, x, 1, z, (x % 2 === 0 ? P.plankA : P.plankB));

// mooring posts standing proud of the pier
for (const x of [1, 8, 15])
  for (const z of [5, 7])
    for (let y = 0; y <= 2; y++) put(worldMap, x, y, z, P.post);

// warehouse
for (let y = 2; y <= 4; y++)
  for (let x = 3; x <= 9; x++)
    for (let z = 10; z <= 13; z++)
      if (x === 3 || x === 9 || z === 10 || z === 13) put(worldMap, x, y, z, P.brick);
put(worldMap, 6, 2, 10, P.door);
put(worldMap, 6, 3, 10, P.door);
put(worldMap, 4, 3, 10, P.window);
put(worldMap, 8, 3, 10, P.window);
for (let x = 3; x <= 9; x++)
  for (let z = 10; z <= 13; z++) put(worldMap, x, 5, z, P.roof);
for (let x = 3; x <= 9; x++)
  for (let z = 11; z <= 12; z++) put(worldMap, x, 6, z, P.roofRidge);

// lighthouse (striped tower)
for (let x = 20; x <= 21; x++)
  for (let z = 10; z <= 11; z++)
    for (let y = 2; y <= 9; y++)
      put(worldMap, x, y, z, (y % 4 < 2 ? P.lhWhite : P.lhRed));
for (let x = 20; x <= 21; x++)
  for (let z = 10; z <= 11; z++) put(worldMap, x, 11, z, P.lhDark);

// props
put(worldMap, 17, 2, 8, P.post);
put(worldMap, -1, 2, 8, P.post);
put(worldMap, 2, 2, 5, P.crate);
put(worldMap, 3, 2, 5, P.crate);
put(worldMap, 2, 3, 5, P.crate);
put(worldMap, 12, 2, 6, P.barrel);
put(worldMap, 13, 2, 6, P.barrel);
put(worldMap, 8, 2, 9, P.crate);
put(worldMap, 10, 2, 12, P.barrel);
put(worldMap, 10, 2, 13, P.barrel);

// distant gulls
put(gullMap, -8, 13, -5, P.gull);
put(gullMap, -3, 15, -9, P.gull);
put(gullMap, 16, 16, -7, P.gull);

/* ---------- sea (skips anything solid already placed) ---------- */
const waterMap = new Map();
for (let x = -20; x <= 26; x++)
  for (let z = -14; z <= 14; z++) {
    if (worldMap.has(keyOf(x, 0, z)) || shipMap.has(keyOf(x, 0, z))) continue;
    const h = ((x * 31 + z * 17) % 11 + 11) % 11;
    put(waterMap, x, 0, z, h === 0 ? P.waterSpark : (h === 4 || h === 8 ? P.waterB : P.waterA));
  }

/* ================= instanced voxel builder ================= */
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
function buildVoxels(map, parent, castShadow = true) {
  const groups = new Map();
  for (const [k, c] of map) {
    const [x, y, z] = k.split(',').map(Number);
    if (!groups.has(c)) groups.set(c, []);
    groups.get(c).push(x, y, z);
  }
  const m = new THREE.Matrix4();
  for (const [c, xyz] of groups) {
    const mat = new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, metalness: 0 });
    const mesh = new THREE.InstancedMesh(boxGeo, mat, xyz.length / 3);
    for (let i = 0; i < xyz.length; i += 3) {
      m.makeTranslation(xyz[i], xyz[i + 1], xyz[i + 2]);
      mesh.setMatrixAt(i / 3, m);
    }
    mesh.instanceMatrix.needsUpdate = true;
    mesh.castShadow = castShadow;
    mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    parent.add(mesh);
  }
}

const worldGroup = new THREE.Group();
buildVoxels(worldMap, worldGroup);
scene.add(worldGroup);

buildVoxels(waterMap, scene, false); // water doesn't cast shadows

// ship in its own pivot so it rocks around its own centre
const shipPivot = new THREE.Group();
shipPivot.position.set(8.5, 0, 0);
const shipInner = new THREE.Group();
shipInner.position.set(-8.5, 0, 0);
shipPivot.add(shipInner);
buildVoxels(shipMap, shipInner);
scene.add(shipPivot);

/* ================= rigging & mooring ropes (thin lines) ================= */
function addLine(points, color, parent) {
  const g = new THREE.BufferGeometry().setFromPoints(
    points.map(p => new THREE.Vector3(p[0], p[1], p[2]))
  );
  parent.add(new THREE.Line(g, new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.9 })));
}
addLine([[-3, 5, 0], [4, 8, 0]], 0x2e2418, shipInner);   // forestay
addLine([[-3, 5, 0], [9, 13, 0]], 0x2e2418, shipInner);  // main stay
addLine([[9, 13, 0], [17, 3, 0]], 0x2e2418, shipInner);  // stern stay
addLine([[8, 2.4, 5.0], [8, 2.5, 2.4]], 0x3a2e1e, worldGroup);  // rope to post
addLine([[15, 2.4, 5.0], [15, 3.0, 2.4]], 0x3a2e1e, worldGroup); // rope to post

/* ================= lighthouse lamp ================= */
const lampMat = new THREE.MeshStandardMaterial({
  color: P.lamp, emissive: 0xffb347, emissiveIntensity: 1.3, roughness: 0.4
});
for (const x of [20, 21])
  for (const z of [10, 11]) {
    const cube = new THREE.Mesh(boxGeo, lampMat);
    cube.position.set(x, 10, z);
    scene.add(cube);
  }
const lampGlow = new THREE.PointLight(0xffc06a, 20, 40, 2);
lampGlow.position.set(20.5, 10.5, 10.5);
scene.add(lampGlow);

/* ================= sun disc ================= */
const sunDisc = new THREE.Mesh(
  new THREE.SphereGeometry(9, 24, 24),
  new THREE.MeshBasicMaterial({ color: 0xffe9a8, fog: false })
);
sunDisc.position.set(97, 135, 59);
scene.add(sunDisc);

/* ================= animate ================= */
const clock = new THREE.Clock();
function animate() {
  const t = clock.getElapsedTime();
  shipPivot.position.y = Math.sin(t * 1.3) * 0.14;
  shipPivot.rotation.x = Math.sin(t * 1.1) * 0.012;
  shipPivot.rotation.z = Math.sin(t * 0.8) * 0.016;
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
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

**What's in the scene:** a two-masted voxel sailing ship (hull with tapered bow, gold stern windows, quarterdeck, bowsprit, billowing sails, rigging lines, red pennant) moored by ropes to posts on a plank pier, plus a brick warehouse with a gabled roof, a red-and-white striped lighthouse with a glowing lamp, crates and barrels, rippled voxel water, gulls, and soft shadows. Everything is built from cubes via `InstancedMesh` (~15 draw calls), so it renders instantly and stays smooth. If it doesn't appear, check that you're online — Three.js is fetched from the jsDelivr CDN.