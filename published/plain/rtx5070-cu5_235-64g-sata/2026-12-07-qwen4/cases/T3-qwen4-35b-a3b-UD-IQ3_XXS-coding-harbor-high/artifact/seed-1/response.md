Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome (it pulls Three.js from a CDN, so it needs internet). Drag to orbit, scroll to zoom, right-drag to pan.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin:0; height:100%; overflow:hidden; background:#8ec9ec; }
  #hud {
    position:fixed; top:14px; left:14px; z-index:5; pointer-events:none; user-select:none;
    font-family:system-ui, sans-serif; color:#1d3b53;
    background:rgba(255,255,255,.6); backdrop-filter:blur(6px);
    padding:10px 14px; border-radius:12px; box-shadow:0 4px 14px rgba(0,40,70,.18);
  }
  #hud h1 { margin:0; font-size:15px; }
  #hud p  { margin:4px 0 0; font-size:11.5px; opacity:.75; }
</style>
</head>
<body>
<div id="hud">
  <h1>⛵ A Sailing Ship Calling at a Harbor</h1>
  <p>drag to orbit · scroll to zoom · right-drag to pan</p>
</div>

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

/* ============================== renderer / scene / camera ============================== */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ec9ec);
scene.fog = new THREE.Fog(0x8ec9ec, 85, 220);

const camera = new THREE.PerspectiveCamera(45, innerWidth/innerHeight, 0.1, 500);
camera.position.set(27, 16, 33);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(-1, 4, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8;
controls.maxDistance = 150;
controls.maxPolarAngle = Math.PI * 0.495;

/* ============================== lights ============================== */
scene.add(new THREE.HemisphereLight(0xcfe6ff, 0x3c6b8a, 0.95));

const sun = new THREE.DirectionalLight(0xfff1d6, 1.7);
sun.position.set(48, 72, 26);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -60; sun.shadow.camera.right = 60;
sun.shadow.camera.top = 60;   sun.shadow.camera.bottom = -60;
sun.shadow.camera.near = 10;  sun.shadow.camera.far = 200;
sun.shadow.bias = -0.0002;
sun.shadow.normalBias = 0.3;
scene.add(sun);

const fill = new THREE.DirectionalLight(0x9db8ff, 0.4);
fill.position.set(-35, 24, -30);
scene.add(fill);

/* ============================== helpers ============================== */
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(),
      _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _c = new THREE.Color();

let _seed = 12345;
const rnd  = () => (_seed = (_seed * 16807) % 2147483647) / 2147483647;
const pick = a => a[(rnd() * a.length) | 0];

function bake(list, parent = scene, opts = {}) {
  const geo  = opts.geo || new THREE.BoxGeometry(1, 1, 1);
  const mesh = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial(), list.length);
  for (let i = 0; i < list.length; i++) {
    const b = list[i];
    _p.set(b.x, b.y, b.z);
    _s.set(b.sx || 1, b.sy || 1, b.sz || 1);
    _m.compose(_p, _q, _s);
    mesh.setMatrixAt(i, _m);
    mesh.setColorAt(i, _c.set(b.c));
  }
  mesh.instanceColor.needsUpdate = true;
  mesh.castShadow    = opts.cast !== false;
  mesh.receiveShadow = opts.recv !== false;
  mesh.frustumCulled = opts.cull !== false;
  parent.add(mesh);
  return mesh;
}

/* ============================== water ============================== */
const waterList = [];
for (let z = -22; z <= 7; z++)
  for (let x = -34; x <= 34; x++)
    waterList.push({
      x, y:0.25, z,
      c: rnd() < 0.06 ? 0x4aa3dd : pick([0x2f86c9, 0x2b7cb9, 0x3189c7, 0x3a92d1]),
      sx:1, sy:1, sz:1
    });
const waterMesh = bake(waterList, scene, {
  geo: new THREE.BoxGeometry(1, 0.5, 1), cast:false, cull:false
});

/* seabed */
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(500, 500),
  new THREE.MeshLambertMaterial({ color:0x175166 })
);
floor.rotation.x = -Math.PI/2;
floor.position.y = -2.4;
scene.add(floor);

/* ============================== lamps (glowy boxes) ============================== */
const lampGeo = new THREE.BoxGeometry(1, 1, 1);
const lampMat = new THREE.MeshStandardMaterial({
  color:0xfff3cf, emissive:0xffc46b, emissiveIntensity:0.7, roughness:0.4
});
const lhMat = lampMat.clone();
function lampMesh(x, y, z, s, mat = lampMat) {
  const m = new THREE.Mesh(lampGeo, mat);
  m.position.set(x, y, z);
  m.scale.set(s[0], s[1], s[2]);
  scene.add(m);
  return m;
}

/* ============================== static world boxes ============================== */
const S = [];
const push = (x,y,z,c,sx=1,sy=1,sz=1) => S.push({x,y,z,c,sx,sy,sz});

/* --- stone quay --- */
const stone = [0x9aa0a6, 0x8d9298, 0xa6abb0, 0x7f858c];
for (let z = 8; z <= 24; z++)
  for (let x = -30; x <= 30; x++)
    push(x, 1.0, z, pick(stone), 1, 3, 1);
for (let x = -30; x <= 30; x++)                 // capstone lip along water edge
  push(x, 2.6, 8, 0x5d646b, 1.04, 0.3, 1.04);

/* --- steps down to the water (west side) --- */
push(-20,  1.00, 7.0, 0x9aa0a6, 4.0, 2.0, 2.0);  // top 2.0
push(-20,  0.25, 5.5, 0x8d9298, 3.6, 2.5, 1.0);  // top 1.5
push(-20, -0.25, 4.5, 0x868c93, 3.2, 2.5, 1.0);  // top 1.0
push(-20, -0.75, 3.5, 0x7f858c, 2.8, 2.5, 1.0);  // top 0.5 (waterline)

/* --- bollards --- */
function bollard(x) {
  push(x, 3.1,  8.6, 0x2c3e50, 0.8, 1.2, 0.8);
  push(x, 3.78, 8.6, 0x34495e, 1.0, 0.24, 1.0);
}
bollard(-13); bollard(9); bollard(22);

/* --- mooring ropes (sagging voxel lines) --- */
function rope(ax,ay,az,bx,by,bz,sag,n=16) {
  for (let i = 0; i <= n; i++) {
    const t = i/n;
    push(ax+(bx-ax)*t, ay+(by-ay)*t - Math.sin(Math.PI*t)*sag, az+(bz-az)*t,
         0x6b543f, 0.26, 0.26, 0.26);
  }
}
rope(-11.3, 3.9, 2.5, -13, 3.7, 8.6, 1.1);   // stern line
rope(  6.6, 3.9, 2.5,   9, 3.7, 8.6, 1.0);   // bow line
rope(  7.6, 3.7, 1.2,  12, 2.9, 3.0, 0.6, 12); // bow line to pier piling

/* --- wooden pier --- */
for (let z = -10; z <= 7; z++)
  push(16, 2.0, z, ((z % 2) + 2) % 2 ? 0x8d6b48 : 0x7d5a3c, 8.6, 0.35, 0.92);
push(16, 2.3, 7.7, 0x8d6b48, 8.6, 0.35, 1.0);          // step up to quay
for (const z of [-10, -4, 2, 7])
  for (const x of [12, 16, 20])
    push(x, 0.6, z, 0x4e342e, 0.9, 3.4, 0.9);          // pilings
push(12, 0.9,  3,  0x3e2723, 1.05, 3.8, 1.05);         // tall mooring piling
push(12, 2.95, 3,  0x2c3e50, 1.15, 0.3, 1.15);

/* --- warehouse --- */
const brick = [0xa34a2a, 0x9c4527, 0xac502e];
for (let x = 13; x <= 25; x++)
  for (let y = 3; y <= 7; y++) { push(x, y, 13, pick(brick)); push(x, y, 21, pick(brick)); }
for (let z = 14; z <= 20; z++)
  for (let y = 3; y <= 7; y++) { push(13, y, z, pick(brick)); push(25, y, z, pick(brick)); }
const slate = [0x3f4a55, 0x46525e, 0x39434e];
for (const [y, z0, z1] of [[8,13,21],[9,14,20],[10,15,19],[11,16,18],[12,17,17]])
  for (let x = 13; x <= 25; x++)
    for (let z = z0; z <= z1; z++) push(x, y, z, pick(slate));
push(19,   4.0, 12.35, 0x4e342e, 3.0, 3.0, 0.35);      // big door
push(15.5, 5.0, 12.35, 0x2c4a63, 1.7, 1.5, 0.3);       // windows
push(22.5, 5.0, 12.35, 0x2c4a63, 1.7, 1.5, 0.3);

/* --- cottage --- */
const plaster = [0xefe0bd, 0xe8d8b0, 0xf4e7c6];
for (let x = -17; x <= -11; x++)
  for (let y = 3; y <= 6; y++) { push(x, y, 14, pick(plaster)); push(x, y, 19, pick(plaster)); }
for (let z = 15; z <= 18; z++)
  for (let y = 3; y <= 6; y++) { push(-17, y, z, pick(plaster)); push(-11, y, z, pick(plaster)); }
const tile = [0xb03a2e, 0xa53428, 0xba4132];
for (const [y, z0, z1] of [[7,13,20],[8,14,19],[9,15,18],[10,16,17]])
  for (let x = -17; x <= -11; x++)
    for (let z = z0; z <= z1; z++) push(x, y, z, pick(tile));
push(-15.5, 9.8, 16.5, 0x7d4a2f, 1.2, 3.6, 1.2);       // chimney
push(-14,   4.0, 13.35, 0x6d4c2f, 1.6, 2.6, 0.3);      // door
push(-16,   5.0, 13.35, 0x2c4a63, 1.2, 1.2, 0.3);      // windows
push(-12,   5.0, 13.35, 0x2c4a63, 1.2, 1.2, 0.3);

/* --- lighthouse --- */
for (let i = 0; i <= 10; i++) {
  const y = 3 + i;
  const s = i <= 2 ? 4 : (i <= 6 ? 3 : 2);
  push(-25, y, 10, i % 2 === 0 ? 0xc0392b : 0xf4f1ea, s, 1, s);
}
push(-25, 13.8, 10, 0x2c3e50, 3.6, 0.5, 3.6);          // gallery
for (const dx of [-0.8, 0.8])
  for (const dz of [-0.8, 0.8]) push(-25+dx, 15.0, 10+dz, 0x2c3e50, 0.25, 1.9, 0.25);
push(-25, 16.1, 10, 0xc0392b, 2.8, 0.4, 2.8);
push(-25, 16.6, 10, 0xc0392b, 1.5, 0.6, 1.5);
push(-25, 17.1, 10, 0xf1c40f, 0.4, 0.5, 0.4);
lampMesh(-25, 15.0, 10, [1.7, 1.7, 1.7], lhMat);       // pulsing beacon

/* --- cargo: crates & barrels --- */
function crate(x, z, s, c, baseY = 2.5) {
  push(x, baseY + s/2,     z, c, s, s, s);
  push(x, baseY + s + 0.06, z, 0x6e4a26, s*0.92, 0.12, s*0.92);
}
function barrel(x, z, baseY = 2.5) {
  push(x, baseY + 0.9, z, 0x7b4a21, 1.15, 1.8, 1.15);
  push(x, baseY + 0.9, z, 0x5d3a1a, 1.25, 0.25, 1.25);
}
crate(-1.5, 10.5, 1.5, 0xb98a4d);
crate(-0.1, 11.7, 1.5, 0xa9793f);
crate(-1.4, 10.6, 1.3, 0xc99a5b, 4.0);                 // stacked
barrel(5.5, 10.2); barrel(6.8, 11.4);
crate(13.8, -7.5, 1.4, 0xb98a4d, 2.175);
crate(15.3, -8.3, 1.2, 0xa9793f, 2.175);
crate(14.2, -6.0, 1.1, 0xc99a5b, 3.575);
barrel(18.5, -1.5, 2.175); barrel(17.2, -0.4, 2.175);
push(3.5, 2.58, 10.5, 0x6b543f, 1.1, 0.18, 1.1);       // rope coil
push(3.5, 2.72, 10.5, 0x7d6349, 0.7, 0.14, 0.7);

/* --- lamp posts on the quay --- */
function lampPost(x) {
  push(x, 4.6,  9.6,  0x26323d, 0.35, 4.2, 0.35);
  push(x, 6.75, 9.15, 0x26323d, 0.28, 0.28, 1.1);
  push(x, 6.86, 8.8,  0x26323d, 0.7,  0.18, 0.7);
  lampMesh(x, 6.35, 8.8, [0.55, 0.8, 0.55]);
}
lampPost(-5); lampPost(17);
push(19.2, 3.5, -9.2, 0x26323d, 0.3, 2.6, 0.3);        // pier lantern pole
push(19.2, 5.62, -9.2, 0x26323d, 0.55, 0.2, 0.55);
lampMesh(19.2, 5.15, -9.2, [0.5, 0.6, 0.5]);

/* --- rocks --- */
push(-29,   0.1, -15,  0x6f7a83, 2.4, 1.4, 2.0);
push(-27.5, -0.2, -16.5, 0x64707a, 1.3, 1.2, 1.3);
push(30,    -0.1, -20, 0x6f7a83, 1.8, 1.2, 1.6);

bake(S);

/* ============================== the sailing ship ============================== */
const shipBoxes = [];
const SB = (x,y,z,c,sx=1,sy=1,sz=1) => shipBoxes.push({x,y,z,c,sx,sy,sz});

const below = [0x7e2f23, 0x8a382a];                       // antifouling red
const above = [0x6e421f, 0x7a4a26, 0x855429];             // oak hull
function layer(y, x0, x1, hw, cols) {
  for (let x = x0; x <= x1; x++)
    for (let z = -hw; z <= hw; z++) SB(x, y, z, pick(cols));
}
layer(-0.5, -5, 5, 1, below);
layer( 0.5, -7, 7, 2, below);
layer( 1.5, -8, 8, 2, above);
layer( 2.5, -9, 9, 3, above);

/* gunwale ring with gold trim posts */
for (let x = -8; x <= 8; x++)
  for (const z of [-3, 3]) SB(x, 3.5, z, x % 4 === 0 ? 0xd9a441 : 0x54331a);
for (let z = -3; z <= 3; z++) { SB(9, 3.5, z, 0x54331a); SB(-9, 3.5, z, 0x54331a); }

/* deck + stern quarterdeck */
for (let x = -8; x <= 8; x++)
  for (let z = -2; z <= 2; z++) SB(x, 2.85, z, x % 2 ? 0xc9a86a : 0xbd9c5f, 1, 0.4, 1);
SB(-7.3, 3.8, 0, 0xb98a4d, 3.4, 1.4, 4.6);

/* bow stem, figurehead, bowsprit, rudder, keel */
SB(9.5, 1.9, 0,  0x54331a, 1.1, 4.6, 1.4);
SB(10.1, 4.35, 0, 0xd9a441, 0.5, 0.5, 0.4);
for (let i = 0; i < 5; i++) SB(10.3 + i*0.75, 4.3 + i*0.32, 0, 0x6e421f, 0.85, 0.32, 0.32);
SB(-9.6, 0.8, 0, 0x3e2723, 0.45, 2.8, 0.3);
SB(0, -1.15, 0,  0x3e2723, 11, 0.6, 0.5);

/* masts, crow's nest, yards & square sails */
SB(0,     9.5,  0, 0x7a5230, 0.8, 13,  0.8);
SB(5.5,   8.25, 0, 0x7a5230, 0.7, 10.5, 0.7);
SB(-7.3,  8.05, 0, 0x7a5230, 0.6, 7.2, 0.6);
SB(0,     13.8, 0, 0x6e421f, 1.9, 0.7, 1.9);
SB(0,     15.2, 0, 0x5d4037, 0.45, 0.45, 10.5);
SB(0,     11.4, 0, 0xf4f1e4, 0.28, 6.6, 8.8);
SB(5.5,   12.4, 0, 0x5d4037, 0.4,  0.4,  8.4);
SB(5.5,   8.9,  0, 0xf2eee0, 0.26, 5.6, 7.0);
SB(-7.3,  11.0, 0, 0x5d4037, 0.35, 0.35, 5.6);
SB(-7.3,  8.6,  0, 0xefe9d8, 0.24, 4.2, 4.6);

/* jib sail (filled triangle along the forestay) */
for (let x = 6.2; x <= 12.1; x += 0.65) {
  const yHigh = 6.0 + (12.4 - x) * 0.93;
  for (let y = 5.9; y <= yHigh - 0.35; y += 0.95)
    SB(x, y, 0, 0xf2eee0, 0.68, 0.9, 0.22);
}

/* flags */
SB(0, 16.3, 0, 0x7a5230, 0.3, 1.4, 0.3);
SB(0.75, 16.5, 0,  0xc0392b, 1.1, 0.55, 0.14);
SB(1.55, 16.55, 0, 0xc0392b, 0.7, 0.45, 0.12);
SB(0.35, 16.35, 0, 0xf1c40f, 0.4, 0.4,  0.15);
SB(-8.6, 5.2, 0, 0x5d4037, 0.22, 1.6, 0.22);
SB(-8.15, 5.7, 0, 0xc0392b, 0.9, 0.5, 0.12);

/* gunports */
for (const x of [-5, -2, 1, 4])
  for (const s of [-1, 1]) SB(x, 2.2, s * 3.55, 0x1b1b1b, 0.6, 0.6, 0.25);

const shipGroup = new THREE.Group();
bake(shipBoxes, shipGroup);
shipGroup.position.set(-2, 0, 2.5);
scene.add(shipGroup);

/* ============================== dinghy & buoy ============================== */
const dinghyList = [];
const D = (x,y,z,c,sx,sy,sz) => dinghyList.push({x,y,z,c,sx,sy,sz});
D(0, 0.15, 0,     0x8a5a2b, 3.6, 0.45, 1.9);
D(0, 0.6, -0.8,   0x6e421f, 3.6, 0.55, 0.3);
D(0, 0.6,  0.8,   0x6e421f, 3.6, 0.55, 0.3);
D(-1.65, 0.6, 0,  0x6e421f, 0.3, 0.55, 1.3);
D(1.65, 0.6, 0,   0x6e421f, 0.3, 0.55, 1.3);
D(0, 0.52, 0,     0xa9793f, 0.5, 0.25, 1.6);
const dinghy = new THREE.Group();
bake(dinghyList, dinghy);
dinghy.position.set(10, 0.35, -7);
dinghy.rotation.y = 0.5;
scene.add(dinghy);

const buoyList = [];
buoyList.push({x:0, y:0.3,  z:0, c:0xd64541, sx:1.0, sy:0.9, sz:1.0});
buoyList.push({x:0, y:0.85, z:0, c:0xf4f1ea, sx:0.7, sy:0.3, sz:0.7});
buoyList.push({x:0, y:1.2,  z:0, c:0xd64541, sx:0.4, sy:0.5, sz:0.4});
const buoy = new THREE.Group();
bake(buoyList, buoy);
buoy.position.set(24, 0.1, -14);
scene.add(buoy);

/* ============================== clouds ============================== */
const cloudMat = new THREE.MeshLambertMaterial({ color:0xffffff });
const clouds = [];
function addCloud(x, y, z, s, speed) {
  const g = new THREE.Group();
  const parts = [
    [0,0,0, 3.6,1.1,2.2], [2.1,0.3,0.4, 2.2,1.0,1.7], [-2.0,0.25,-0.4, 2.4,1.0,1.6],
    [0.5,0.85,0.1, 2.1,0.8,1.3], [-0.9,0.1,1.0, 1.6,0.8,1.1]
  ];
  for (const p of parts) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(p[3]*s, p[4]*s, p[5]*s), cloudMat);
    m.position.set(p[0]*s, p[1]*s, p[2]*s);
    g.add(m);
  }
  g.position.set(x, y, z);
  scene.add(g);
  clouds.push({ g, speed, base:x });
}
addCloud(-35, 20, -25, 1.6, 0.55);
addCloud( 10, 23, -35, 2.2, 0.40);
addCloud( 35, 19, -10, 1.3, 0.70);
addCloud(-15, 22,   5, 1.8, 0.50);
addCloud( 45, 21,  15, 1.4, 0.60);

/* ============================== seagulls ============================== */
const gullMat  = new THREE.MeshLambertMaterial({ color:0xffffff });
const gullBeak = new THREE.MeshLambertMaterial({ color:0xf39c12 });
const gullGeoBody = new THREE.BoxGeometry(0.45, 0.3, 1.0);
const gullGeoWing = new THREE.BoxGeometry(1.4, 0.1, 0.55);
const gulls = [];
for (let i = 0; i < 3; i++) {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(gullGeoBody, gullMat));
  const beak = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.12, 0.28), gullBeak);
  beak.position.set(0, 0, 0.62);
  g.add(beak);
  const pivots = [];
  for (const s of [-1, 1]) {
    const piv = new THREE.Group();
    piv.position.set(s * 0.2, 0.08, 0);
    const w = new THREE.Mesh(gullGeoWing, gullMat);
    w.position.x = s * 0.7;
    piv.add(w); g.add(piv);
    pivots.push({ piv, s });
  }
  scene.add(g);
  gulls.push({ g, pivots, R:15 + i*4.5, sp:0.3 + i*0.08, ph:i*2.2, y0:11 + i*1.5 });
}

/* ============================== animation ============================== */
const clock = new THREE.Clock();

renderer.setAnimationLoop(() => {
  const t = clock.getElapsedTime();

  /* rolling waves */
  for (let i = 0; i < waterList.length; i++) {
    const x = waterList[i].x, z = waterList[i].z;
    const y = 0.25
      + Math.sin(t * 1.35 + x * 0.42 + z * 0.31) * 0.10
      + Math.sin(t * 2.10 + z * 0.60 + x * 0.11) * 0.05;
    _m.makeTranslation(x, y, z);
    waterMesh.setMatrixAt(i, _m);
  }
  waterMesh.instanceMatrix.needsUpdate = true;

  /* ship at anchor */
  shipGroup.position.y  = Math.sin(t * 0.85) * 0.16;
  shipGroup.rotation.z  = Math.sin(t * 0.62 + 1) * 0.028;
  shipGroup.rotation.x  = Math.sin(t * 0.50 + 2) * 0.012;

  /* small craft */
  dinghy.position.y = 0.35 + Math.sin(t * 1.1 + 2) * 0.12;
  dinghy.rotation.z = Math.sin(t * 0.9 + 1) * 0.05;
  buoy.position.y   = 0.1  + Math.sin(t * 1.2 + 4) * 0.14;
  buoy.rotation.z   = Math.sin(t * 1.0 + 2) * 0.08;

  /* drifting clouds */
  for (const c of clouds)
    c.g.position.x = ((c.base + t * c.speed + 75) % 150) - 75;

  /* circling, flapping gulls */
  for (const b of gulls) {
    const th = t * b.sp + b.ph;
    b.g.position.set(
      Math.cos(th) * b.R,
      b.y0 + Math.sin(t * 1.4 + b.ph) * 0.9,
      Math.sin(th) * b.R * 0.72 - 3
    );
    b.g.rotation.y = Math.atan2(-Math.sin(th), 0.72 * Math.cos(th));
    const flap = Math.sin(t * 7 + b.ph) * 0.55;
    for (const p of b.pivots) p.piv.rotation.z = p.s * flap;
  }

  /* lighthouse beacon pulse */
  lhMat.emissiveIntensity = 0.8 + Math.sin(t * 2.2) * 0.5;

  controls.update();
  renderer.render(scene, camera);
});

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:** a three-masted voxel sailing ship (hull with red waterline stripe, gold-trimmed gunwale, square sails, jib, bowsprit, flags, gunports) moored with sagging rope lines to the quay and a pier piling; a stone quay with steps, bollards, a red-and-white lighthouse with a pulsing beacon, a brick warehouse and a cottage; a plank pier with pilings, crates, barrels and a lantern; plus animated waves, a bobbing dinghy and buoy, drifting clouds, circling seagulls, and real-time shadows. Everything is built from instanced boxes, so it stays fast.