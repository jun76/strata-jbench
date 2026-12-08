Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome (it loads Three.js from a CDN, so it needs internet).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  html, body { margin:0; height:100%; overflow:hidden; background:#a8d6ea; }
  canvas { display:block; touch-action:none; cursor:grab; }
  #hud {
    position:fixed; left:14px; bottom:12px; z-index:5; pointer-events:none;
    color:#12303f; font:13px/1.6 system-ui,"Segoe UI",Roboto,sans-serif;
    background:rgba(255,255,255,.78); padding:8px 13px; border-radius:10px;
    box-shadow:0 2px 8px rgba(0,0,0,.18);
  }
  #hud b { font-size:14px; }
</style>
</head>
<body>
<div id="hud">
  <b>⛵ A sailing ship calling at a harbor</b><br>
  Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag (or Shift+drag) to pan &nbsp;·&nbsp; Double-click to reset
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function () {
'use strict';
if (!window.THREE) {
  document.body.innerHTML = '<p style="font:16px sans-serif;padding:20px">Could not load Three.js from the CDN — please check your internet connection.</p>';
  return;
}

/* ---------- renderer / scene / camera ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xa8d6ea);
scene.fog = new THREE.Fog(0xa8d6ea, 90, 190);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 600);

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x5f7484, 0.75));
const sun = new THREE.DirectionalLight(0xfff2d0, 1.05);
sun.position.set(-45, 60, -30);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -70; sun.shadow.camera.right = 70;
sun.shadow.camera.top = 70;   sun.shadow.camera.bottom = -70;
sun.shadow.camera.near = 1;   sun.shadow.camera.far = 250;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
scene.add(sun);

/* ---------- voxel helpers ---------- */
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
const matCache = new Map();
function mat(color, opts) {
  const key = color + '|' + JSON.stringify(opts || {});
  if (!matCache.has(key)) matCache.set(key, new THREE.MeshLambertMaterial(Object.assign({ color: color }, opts || {})));
  return matCache.get(key);
}
function vox(parent, x, y, z, color, sx, sy, sz, opts) {
  const m = new THREE.Mesh(boxGeo, mat(color, opts));
  m.position.set(x, y, z);
  m.scale.set(sx || 1, sy || 1, sz || 1);
  m.castShadow = true; m.receiveShadow = true;
  parent.add(m);
  return m;
}
function waveY(x, z, t) {
  return -0.5 + 0.14 * Math.sin(x * 0.55 + t * 1.7) + 0.12 * Math.sin(z * 0.5 - t * 1.35);
}

/* ---------- animated water (instanced) ---------- */
const TONES = [0x2f86c9, 0x2a74b4, 0x49a3dd];
const waterCells = [[], [], []];
for (let x = -40; x <= 13; x++) {
  for (let z = -40; z <= 39; z++) {
    const h = Math.abs((x * 73856093) ^ (z * 19349663)) % 100;
    waterCells[h < 60 ? 0 : h < 85 ? 1 : 2].push([x, z]);
  }
}
const waterMeshes = waterCells.map((cells, i) => {
  const m = new THREE.InstancedMesh(boxGeo, mat(TONES[i]), cells.length);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  m.receiveShadow = true;
  m.frustumCulled = false;
  scene.add(m);
  return m;
});
const dummy = new THREE.Object3D();
function updateWater(t) {
  waterCells.forEach((cells, i) => {
    const mesh = waterMeshes[i];
    for (let j = 0; j < cells.length; j++) {
      dummy.position.set(cells[j][0], waveY(cells[j][0], cells[j][1], t), cells[j][1]);
      dummy.updateMatrix();
      mesh.setMatrixAt(j, dummy.matrix);
    }
    mesh.instanceMatrix.needsUpdate = true;
  });
}

/* ---------- quay / land ---------- */
const land = vox(scene, 22, 0.5, -0.5, 0x9aa3ab, 15, 1, 80);
land.castShadow = false;
for (let z = -40; z <= 39; z++) {
  vox(scene, 14, 0.5, z, 0x7d868d);   // quay wall
  vox(scene, 14, -0.5, z, 0x667077);  // submerged wall
}

/* ---------- warehouse ---------- */
const wh = new THREE.Group(); scene.add(wh);
vox(wh, 21.5, 3.5, 0, 0xa9805a, 10, 5, 15);          // walls
vox(wh, 21.5, 6.5, 0, 0xb03a2e, 12, 1, 17);          // stepped red roof
vox(wh, 21.5, 7.5, 0, 0x9c2f26, 9, 1, 12);
vox(wh, 21.5, 8.5, 0, 0xb03a2e, 6, 1, 7);
vox(wh, 16.35, 2.5, 0, 0x4a3626, 0.5, 3, 2.6);       // door facing the pier
vox(wh, 16.35, 4.6, -4, 0x9fd8ef, 0.4, 1.6, 2.2);    // windows
vox(wh, 16.35, 4.6, 4, 0x9fd8ef, 0.4, 1.6, 2.2);
vox(wh, 19.5, 4.6, 7.7, 0x9fd8ef, 2.2, 1.6, 0.4);
vox(wh, 23.5, 4.6, 7.7, 0x9fd8ef, 2.2, 1.6, 0.4);

/* ---------- small house ---------- */
vox(scene, 23, 3, 13, 0xd8c9a3, 7, 4, 7);
vox(scene, 23, 5.5, 13, 0x4a6b8a, 9, 1, 9);
vox(scene, 19.35, 2.5, 13, 0x4a3626, 0.5, 3, 2);

/* ---------- pier ---------- */
const pier = new THREE.Group(); scene.add(pier);
for (let x = 4; x <= 13; x++)
  for (let z = -3; z <= 3; z++)
    vox(pier, x, 0.5, z, (x % 2 === 0) ? 0x9c6b3f : 0x8a5d36);
vox(pier, 5, 1.5, 2, 0x3f2f20, 0.7, 1, 0.7);         // bollards
vox(pier, 8, 1.5, 2, 0x3f2f20, 0.7, 1, 0.7);

/* ---------- dock crane ---------- */
const crane = new THREE.Group(); scene.add(crane);
for (let y = 1.5; y <= 5.5; y++) vox(crane, 11, y, 0, 0x6b4a2f);
for (let x = 7; x <= 10; x++)    vox(crane, x, 5.5, 0, 0x6b4a2f);
vox(crane, 7, 4.5, 0, 0x3a3a3a, 0.25, 1, 0.25);      // cable
vox(crane, 7, 3.2, 0, 0xc98f4a, 0.9, 0.9, 0.9);      // crate on the hook

/* ---------- cargo on the quay ---------- */
vox(scene, 15.5, 1.5, -10, 0xc98f4a);
vox(scene, 16.5, 1.5, -10, 0xc98f4a);
vox(scene, 15.5, 2.5, -10, 0xb4793a);
vox(scene, 16, 1.5, 8, 0x6f4a2c, 0.9, 1.2, 0.9);     // barrels
vox(scene, 17, 1.5, 8, 0x6f4a2c, 0.9, 1.2, 0.9);

/* ---------- lamp posts ---------- */
[-20, -6, 10].forEach(z => {
  for (let y = 1.5; y <= 4.5; y++) vox(scene, 15, y, z, 0x555c63);
  vox(scene, 15, 5.5, z, 0xffd75e, 0.9, 0.9, 0.9, { emissive: 0xffb84d, emissiveIntensity: 0.9 });
  const pl = new THREE.PointLight(0xffd75e, 0.55, 11);
  pl.position.set(15, 5.5, z);
  scene.add(pl);
});

/* ---------- the sailing ship ---------- */
const HULL = 0x8a5a33, TRIM = 0x5d3a1e, DECK = 0xd9b877,
      MAST = 0x7a4a2b, SAIL = 0xf3ede1, FLAG = 0xc0392b;
const ship = new THREE.Group();
ship.position.set(0, 0, 8);
scene.add(ship);

function baseHW(x) {                 // half-width profile: pointed bow, tapered stern
  if (x === 8 || x === -9) return 1;
  if (x === 7 || x === -8) return 2;
  return 3;
}
for (let x = -9; x <= 8; x++) {
  const b = baseHW(x);
  for (let z = -(b - 1); z <= b - 1; z++) vox(ship, x, 0, z, TRIM);   // keel
  for (let z = -b; z <= b; z++)           vox(ship, x, 1, z, HULL);   // sides
  for (let z = -b; z <= b; z++)                                     // gunwale + deck
    vox(ship, x, 2, z, Math.abs(z) === b ? TRIM : DECK);
}
for (let x = -8; x <= 7; x++) {                   // railings
  const b = baseHW(x);
  vox(ship, x, 3, b, TRIM);
  vox(ship, x, 3, -b, TRIM);
}
vox(ship, 8, 3, 0, TRIM);
for (let z = -1; z <= 1; z++) vox(ship, -9, 3, z, TRIM);

// bowsprit
vox(ship, 9, 3, 0, MAST, 1, 0.5, 0.5);
vox(ship, 10, 3.2, 0, MAST, 1, 0.4, 0.4);
vox(ship, 11, 3.4, 0, MAST, 1, 0.3, 0.3);

// stern cabin
vox(ship, -7, 3.5, 0, 0x8a5a33, 3, 2, 3);
vox(ship, -8.6, 3, 0, 0x3a2a1a, 0.3, 1.8, 1.4);
vox(ship, -7, 4.75, 0, TRIM, 3.4, 0.5, 3.4);

// masts, yards and sails
function mast(x, topY) {
  for (let y = 3; y <= topY; y++) vox(ship, x, y, 0, MAST, 0.6, 1, 0.6);
}
function sailRig(x, yardY, rows, halfW) {
  for (let z = -halfW - 1; z <= halfW + 1; z++) vox(ship, x, yardY, z, MAST, 0.5, 0.5, 1);
  const w = halfW * 2 + 1;
  for (let r = 0; r < rows; r++)
    vox(ship, x, yardY - 1 - r, 0, SAIL, 0.35, 1, w - r * 0.6);
}
mast(-2, 13); sailRig(-2, 12, 5, 4);
vox(ship, -2, 12.6, 0, TRIM, 1.2, 0.4, 1.2);        // crow's nest
const flag = vox(ship, -1.1, 14, 0, FLAG, 1.6, 0.7, 0.15);
mast(3, 10); sailRig(3, 9, 4, 3);

// deck props
vox(ship, 0, 3, 1, 0x6f4a2c, 0.8, 1, 0.8);
vox(ship, 1, 3, -1, 0xc98f4a, 0.9, 0.9, 0.9);
vox(ship, 6, 3, 0, 0x6f4a2c, 0.8, 1, 0.8);

/* ---------- mooring ropes (follow the ship's bobbing) ---------- */
const ropeMat = new THREE.LineBasicMaterial({ color: 0x2f2417 });
function makeRope(a, b) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(6), 3));
  const line = new THREE.Line(g, ropeMat);
  scene.add(line);
  return { line, a: new THREE.Vector3(...a), bLocal: new THREE.Vector3(...b) };
}
const ropes = [makeRope([8, 2, 2], [7, 2.5, -2.5]), makeRope([5, 2, 2], [-6, 2.5, -2.5])];
const tmp = new THREE.Vector3();
function updateRopes() {
  ropes.forEach(r => {
    tmp.copy(r.bLocal); ship.localToWorld(tmp);
    const p = r.line.geometry.attributes.position;
    p.setXYZ(0, r.a.x, r.a.y, r.a.z);
    p.setXYZ(1, tmp.x, tmp.y, tmp.z);
    p.needsUpdate = true;
  });
}

/* ---------- buoys ---------- */
const buoys = [];
[[-6, 15], [12, 22]].forEach(([bx, bz]) => {
  const g = new THREE.Group();
  vox(g, 0, 0, 0, 0xc0392b, 0.8, 0.8, 0.8);
  vox(g, 0, 0.55, 0, 0xffffff, 0.4, 0.4, 0.4);
  scene.add(g);
  buoys.push({ g, bx, bz });
});
function updateBuoys(t) {
  buoys.forEach(b => { b.g.position.set(b.bx, waveY(b.bx, b.bz, t) + 0.2, b.bz); });
}

/* ---------- seagulls ---------- */
const birds = [];
for (let i = 0; i < 3; i++) {
  const g = new THREE.Group();
  vox(g, 0, 0, 0, 0xf5f5f5, 1.1, 0.5, 0.5);
  vox(g, 0.7, 0, 0, 0xe8a020, 0.3, 0.2, 0.2);
  const wl = vox(g, 0, 0.15, 0.5, 0xe8e8e8, 0.5, 0.12, 1.0);
  const wr = vox(g, 0, 0.15, -0.5, 0xe8e8e8, 0.5, 0.12, 1.0);
  scene.add(g);
  birds.push({ g, wl, wr, phase: i * 2.1, r: 13 - i * 2, h: 15 + i * 2.5, speed: 0.4 + i * 0.07, cx: -6, cz: -4 });
}
function updateBirds(t) {
  birds.forEach(b => {
    const a = t * b.speed + b.phase;
    b.g.position.set(b.cx + Math.cos(a) * b.r, b.h + Math.sin(t * 1.3 + b.phase) * 0.6, b.cz + Math.sin(a) * b.r);
    b.g.rotation.y = -(a + Math.PI / 2);
    const flap = Math.sin(t * 7 + b.phase) * 0.6;
    b.wl.rotation.x = flap; b.wr.rotation.x = -flap;
  });
}

/* ---------- clouds and voxel sun ---------- */
const clouds = [];
function makeCloud(x, y, z, speed) {
  const g = new THREE.Group();
  const n = 5 + Math.floor(Math.random() * 4);
  for (let i = 0; i < n; i++)
    vox(g, (Math.random() - 0.5) * 6, (Math.random() - 0.5) * 1.5, (Math.random() - 0.5) * 4,
        0xffffff, 2 + Math.random() * 2.5, 1.2, 2 + Math.random() * 2);
  g.position.set(x, y, z);
  scene.add(g);
  clouds.push({ g, speed });
}
makeCloud(-40, 24, -18, 1.1); makeCloud(-10, 28, 8, 0.8); makeCloud(25, 22, -28, 1.3);
function updateClouds(dt) {
  clouds.forEach(c => { c.g.position.x += c.speed * dt; if (c.g.position.x > 65) c.g.position.x = -65; });
}
const sunCube = vox(scene, -58, 46, -48, 0xffe27a, 7, 7, 7, { emissive: 0xffd05a, emissiveIntensity: 1 });
sunCube.castShadow = false; sunCube.receiveShadow = false;

/* ---------- ship animation ---------- */
function updateShip(t) {
  ship.position.y = 0.22 * Math.sin(t * 1.15);
  ship.rotation.z = 0.03 * Math.sin(t * 0.9 + 0.6);
  ship.rotation.x = 0.02 * Math.sin(t * 0.7 + 1.7);
  flag.scale.x = 1.6 * (1 + 0.12 * Math.sin(t * 6));
  flag.rotation.y = 0.25 * Math.sin(t * 6 + 0.5);
}

/* ---------- mouse / touch camera controls ---------- */
let theta = 1.0, phi = 0.42, dist = 55;
const target = new THREE.Vector3(2, 3, 3);
const HOME = { theta, phi, dist, target: target.clone() };
function updateCamera() {
  const cp = Math.cos(phi), sp = Math.sin(phi);
  camera.position.set(
    target.x + dist * cp * Math.sin(theta),
    target.y + dist * sp,
    target.z + dist * cp * Math.cos(theta));
  camera.lookAt(target);
}
const canvas = renderer.domElement;
const pointers = new Map();
let pinchDist = 0;
function pinchDistance() {
  const p = [...pointers.values()];
  return Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y);
}
function pan(dx, dy) {
  const fwd = new THREE.Vector3().subVectors(target, camera.position).normalize();
  const right = new THREE.Vector3().crossVectors(fwd, new THREE.Vector3(0, 1, 0)).normalize();
  const up = new THREE.Vector3().crossVectors(right, fwd).normalize();
  const k = dist * 0.0012;
  target.addScaledVector(right, -dx * k).addScaledVector(up, dy * k);
}
canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('pointerdown', e => {
  canvas.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, button: e.button, shift: e.shiftKey });
  if (pointers.size === 2) pinchDist = pinchDistance();
});
canvas.addEventListener('pointermove', e => {
  const p = pointers.get(e.pointerId);
  if (!p) return;
  const dx = e.clientX - p.x, dy = e.clientY - p.y;
  if (pointers.size === 2) {
    const d = pinchDistance();
    if (pinchDist > 0 && d > 0) dist = THREE.MathUtils.clamp(dist * pinchDist / d, 14, 140);
    pinchDist = d;
  } else {
    if (p.button === 2 || p.shift) pan(dx, dy);
    else {
      theta -= dx * 0.005;
      phi = THREE.MathUtils.clamp(phi + dy * 0.005, 0.05, 1.45);
    }
  }
  p.x = e.clientX; p.y = e.clientY;
  updateCamera();
});
function endPointer(e) {
  pointers.delete(e.pointerId);
  if (pointers.size < 2) pinchDist = 0;
}
canvas.addEventListener('pointerup', endPointer);
canvas.addEventListener('pointercancel', endPointer);
canvas.addEventListener('wheel', e => {
  e.preventDefault();
  dist = THREE.MathUtils.clamp(dist * Math.exp(e.deltaY * 0.001), 14, 140);
  updateCamera();
}, { passive: false });
canvas.addEventListener('dblclick', () => {
  theta = HOME.theta; phi = HOME.phi; dist = HOME.dist; target.copy(HOME.target);
  updateCamera();
});
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ---------- render loop ---------- */
updateCamera();
let t = 0;
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(0.05, 0.016 + 0);   // stable step; clock-free
  t += dt;
  updateWater(t);
  updateShip(t);
  updateRopes();
  updateBuoys(t);
  updateBirds(t);
  updateClouds(dt);
  renderer.render(scene, camera);
}
animate();
})();
</script>
</body>
</html>
```

**What you get**

- **The ship**: layered voxel hull with pointed bow/tapered stern, deck, railings, stern cabin, bowsprit, two masts with yards and tapered square sails, crow's nest, and a fluttering flag — moored alongside the pier with mooring lines that track its gentle bobbing and rolling.
- **The harbor**: animated voxel water waves, stone quay with warehouse (red stepped roof), a small house, plank pier with bollards, a dock crane lowering a crate, cargo crates and barrels, glowing lamp posts, and drifting buoys.
- **Ambience**: circling flapping seagulls, drifting voxel clouds casting moving shadows, a voxel sun, fog, and soft shadow mapping.
- **Controls**: left-drag orbits, scroll wheel zooms, right-drag (or Shift+drag) pans, double-click resets the view; touch works too (one finger orbits, pinch zooms).

The only external dependency is the Three.js CDN script; everything else is generated procedurally, so it renders instantly with no assets to load.