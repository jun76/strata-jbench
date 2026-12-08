Here's a complete, self-contained voxel scene. Save it as `harbor.html` and open it in Chrome (it pulls Three.js from a CDN, so it needs internet). Everything is built procedurally — no external assets — so it renders instantly. You get a three-masted ship moored alongside a plank pier, a cobblestone quay with a brick warehouse and cottage, animated waves, circling seagulls, lamp glow, clouds, and full mouse orbit/zoom/pan (it even auto-rotates gently until you grab it).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #9cc7e2; }
  #hud {
    position: fixed; top: 12px; left: 12px; z-index: 5;
    font: 13px/1.5 system-ui, "Segoe UI", Roboto, sans-serif;
    color: #12303f; background: rgba(255,255,255,.78);
    padding: 10px 14px; border-radius: 10px;
    box-shadow: 0 2px 12px rgba(0,0,0,.18);
    pointer-events: none;
  }
  #hud b { font-size: 14px; }
  #hud span { opacity: .7; }
</style>
</head>
<body>
<div id="hud">
  <b>⛵ A Sailing Ship Calling at a Harbor</b><br>
  <span>drag = orbit · scroll = zoom · right-drag = pan</span>
</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>

<script>
  // Fallback notice if the CDN can't be reached
  setTimeout(() => {
    if (!window.__booted) {
      document.getElementById('hud').innerHTML +=
        '<br><b>⚠ Three.js could not load — this page needs an internet connection.</b>';
    }
  }, 4000);
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------------- palette ---------------- */
const C = {
  waterA:0x2e7cc0, waterB:0x2770b2, waterC:0x1f639f, foam:0x8fc3dd, quayFoam:0xcfe8f3,
  hull:0x4a2f1d, hullDeep:0x2f1f12, keel:0x241a10, trim:0xb03a3a, deck:0xc99b5f,
  mast:0x6b4a2b, sail:0xf2ecdd, sailAlt:0xe4dcc4,
  plankA:0x8a5f38, plankB:0x7b5230, post:0x5b3d24,
  cobbleA:0x8d8f96, cobbleB:0x7f828a, wallStone:0x6f727a,
  brick:0xa8574a, brickDark:0x8f463c, slate:0x55606e, glass:0x9fd6e8, door:0x5a3a22,
  plaster:0xe8e0cf,
  crate:0xb07c3e, barrel:0x7a4a2a, bollard:0x3d4046, lamp:0x2e2f33,
  cloud:0xf6f9fc, flag:0xd43f3f, buoyRed:0xd43f3f, buoyWhite:0xf2f2f2,
};

/* ---------------- voxel registry ---------------- */
const voxels = new Map();
const V = (x, y, z, c) => voxels.set(x + ',' + y + ',' + z, c);

// hull half-widths along the ship (x=0 bow … x=24 stern)
const HW = [0,1,2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,2,2,1,0];
const onHull = (x, z) => x >= 0 && x <= 24 && Math.abs(z) <= HW[x];
const onPier = (x, z) => x >= 6 && x <= 22 && z >= 5 && z <= 9;

/* ---------------- water (animated separately) ---------------- */
const water = [];
for (let x = -6; x <= 34; x++)
  for (let z = -16; z <= 9; z++) {
    if (onHull(x, z) || onPier(x, z)) continue;      // keep hull & pier cells clear
    let c;
    if (z === 9) c = C.quayFoam;                     // foam along the quay edge
    else if (z === 8) c = C.foam;
    else {
      const h = Math.abs(Math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1;
      c = h < .33 ? C.waterA : h < .66 ? C.waterB : C.waterC;
    }
    water.push({ x, z, c });
  }

/* ---------------- quay & pier ---------------- */
for (let x = -6; x <= 34; x++)
  for (let z = 10; z <= 22; z++) {
    V(x, 1, z, ((x * 7 + z * 13) % 5) < 2 ? C.cobbleA : C.cobbleB);
    if (z === 10) V(x, 0, 10, C.wallStone);          // quay wall face
  }
for (let x = 6; x <= 22; x++)
  for (let z = 5; z <= 9; z++) {
    V(x, 1, z, x % 2 ? C.plankB : C.plankA);         // plank stripes
    V(x, 0, z, C.post);                             // support row in the water
  }
V(8, 2, 6, C.bollard); V(18, 2, 6, C.bollard);      // mooring bollards

/* ---------------- the sailing ship ---------------- */
for (let x = 0; x <= 24; x++) {
  const hw = HW[x];
  if (hw === 0) { V(x,0,0,C.hullDeep); V(x,1,0,C.hull); V(x,2,0,C.trim); continue; }
  const kw = Math.min(hw, 1);
  for (let z = -kw; z <= kw; z++) V(x, -1, z, C.keel);
  for (let z = -hw; z <= hw; z++) {
    V(x, 0, z, C.hullDeep);                          // waterline row
    V(x, 1, z, C.hull);
    V(x, 2, z, Math.abs(z) === hw ? C.trim : C.deck);// red gunwale / tan deck
  }
}
V(-1,2,0,C.mast); V(-2,3,0,C.mast); V(-3,3,0,C.mast);   // bowsprit

// stern cabin
for (let x = 21; x <= 23; x++) {
  const hw = HW[x];
  for (let z = -hw; z <= hw; z++) { V(x,3,z,C.hull); V(x,4,z,C.hull); }
}
for (const w of [[21,4,2],[21,4,-2],[22,4,2],[22,4,-2],[23,4,1],[23,4,-1]])
  V(w[0], w[1], w[2], C.glass);
for (let x = 21; x <= 23; x++) {
  const hw = HW[x];
  for (let z = -hw; z <= hw; z++) V(x, 5, z, C.plankA);
}
V(22,6,0,C.mast); V(22,7,0,C.mast); V(23,7,0,C.flag); V(24,7,0,C.flag); // stern ensign
V(9,3,0,C.door); V(16,3,0,C.door);                                      // deck hatches

/* ---------------- masts, yards & sails ---------------- */
const mast = (x, top) => { for (let y = 3; y <= top; y++) V(x, y, 0, C.mast); };
mast(6, 11); mast(13, 17); mast(19, 11);
V(6,12,0,C.mast);  V(7,12,0,C.flag);
V(14,17,0,C.flag); V(15,17,0,C.flag);
V(19,12,0,C.mast); V(20,12,0,C.flag);

const rig = (x, yardY, half, rows, color) => {
  for (let z = -half; z <= half; z++) V(x, yardY, z, C.mast);   // yard beam
  for (let r = 0; r < rows; r++) {
    const y = yardY - 1 - r;
    const w = half - Math.floor(r / 2);                          // tapered foot
    for (let z = -w; z <= w; z++) V(x, y, z, color);
  }
};
rig(6, 11, 4, 3, C.sail);    rig(6, 7, 3, 3, C.sailAlt);
rig(13, 15, 5, 3, C.sail);   rig(13, 11, 4, 3, C.sailAlt); rig(13, 7, 3, 3, C.sail);
rig(19, 11, 3, 3, C.sailAlt); rig(19, 7, 2, 2, C.sail);

/* ---------------- harbor buildings ---------------- */
// brick warehouse with stepped slate roof
for (let x = 8; x <= 18; x++)
  for (let z = 13; z <= 19; z++)
    for (let y = 2; y <= 6; y++) V(x, y, z, C.brick);
for (let x = 8; x <= 18; x++) { V(x,2,13,C.brickDark); V(x,2,19,C.brickDark); }
for (let z = 13; z <= 19; z++) { V(8,2,z,C.brickDark); V(18,2,z,C.brickDark); }
V(13,2,13,C.door); V(13,3,13,C.door);
for (const wx of [10, 16]) { V(wx,4,13,C.glass); V(wx,5,13,C.glass); }
V(13,5,13,C.glass);
for (const wz of [14, 17]) { V(8,4,wz,C.glass); V(18,4,wz,C.glass); }
for (let x = 8; x <= 18; x++) for (let z = 13; z <= 19; z++) V(x, 7, z, C.slate);
for (let x = 8; x <= 18; x++) for (let z = 15; z <= 17; z++) V(x, 8, z, C.slate);
for (let x = 8; x <= 18; x++) V(x, 9, 16, C.slate);

// plaster cottage
for (let x = 24; x <= 30; x++)
  for (let z = 14; z <= 19; z++)
    for (let y = 2; y <= 5; y++) V(x, y, z, C.plaster);
V(27,2,14,C.door); V(27,3,14,C.door);
V(25,4,14,C.glass); V(29,4,14,C.glass);
for (let x = 24; x <= 30; x++) for (let z = 14; z <= 19; z++) V(x, 6, z, C.slate);
for (let x = 24; x <= 30; x++) for (let z = 16; z <= 17; z++) V(x, 7, z, C.slate);
V(29,7,16,C.brick); V(29,8,16,C.brick);   // chimney

/* ---------------- props, buoy, clouds ---------------- */
V(4,2,11,C.crate); V(5,2,11,C.crate); V(4,2,12,C.crate); V(4,3,11,C.crate);
V(21,2,11,C.barrel); V(22,2,12,C.barrel);
V(9,2,8,C.crate); V(10,2,8,C.crate); V(9,2,9,C.crate); V(9,3,8,C.crate);
V(13,2,8,C.barrel); V(14,2,9,C.barrel);
for (const [x, z] of [[3,11],[24,11]])
  for (let y = 2; y <= 5; y++) V(x, y, z, C.lamp);          // lamp posts (bulb added later)
V(28,1,-4,C.buoyRed); V(28,2,-4,C.buoyWhite); V(28,3,-4,C.mast); // channel buoy

const cloud = (cx, cy, cz) => {
  V(cx,cy,cz,C.cloud); V(cx+1,cy,cz,C.cloud); V(cx-1,cy,cz,C.cloud);
  V(cx,cy,cz+1,C.cloud); V(cx,cy,cz-1,C.cloud);
  V(cx+1,cy,cz+1,C.cloud); V(cx-1,cy,cz-1,C.cloud);
  V(cx,cy+1,cz,C.cloud); V(cx+1,cy+1,cz,C.cloud);
};
cloud(0, 15, -8); cloud(22, 16, 0); cloud(10, 14, 16);

/* ---------------- rigging & mooring ropes (thin lines) ---------------- */
const rigPts = [], ropePts = [];
const seg = (arr, a, b) => arr.push(...a, ...b);
seg(rigPts, [13,17,0], [-3,3,0]);                       // forestay
seg(rigPts, [13,17,0], [23,5,0]);                       // backstay
seg(rigPts, [13,17,0], [13,2,3]); seg(rigPts, [13,17,0], [13,2,-3]);
seg(rigPts, [6,12,0], [-3,3,0]);
seg(rigPts, [6,11,0], [6,2,3]);  seg(rigPts, [6,11,0], [6,2,-3]);
seg(rigPts, [19,12,0], [23,5,0]);
seg(rigPts, [19,11,0], [19,2,3]); seg(rigPts, [19,11,0], [19,2,-3]);
seg(ropePts, [4,2,3],  [8,2,6]);                        // bow line to bollard
seg(ropePts, [19,2,3], [18,2,6]);                       // stern line

/* ---------------- renderer / scene ---------------- */
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ antialias: true });
} catch (e) {
  document.getElementById('hud').innerHTML = '<b>WebGL is not available in this browser.</b>';
  throw e;
}
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9cc7e2);
scene.fog = new THREE.Fog(0x9cc7e2, 70, 190);

/* ---------------- instanced voxel meshes ---------------- */
const box = new THREE.BoxGeometry(1, 1, 1);
const dummy = new THREE.Object3D();
const tint = new THREE.Color();

const staticMesh = new THREE.InstancedMesh(box, new THREE.MeshLambertMaterial(), voxels.size);
{
  let i = 0;
  for (const [k, c] of voxels) {
    const [x, y, z] = k.split(',').map(Number);
    dummy.position.set(x, y, z);
    dummy.updateMatrix();
    staticMesh.setMatrixAt(i, dummy.matrix);
    staticMesh.setColorAt(i, tint.setHex(c));
    i++;
  }
}
staticMesh.castShadow = true;
staticMesh.receiveShadow = true;
scene.add(staticMesh);

const waterMat = new THREE.MeshPhongMaterial({ shininess: 40, specular: 0x335566 });
const waterMesh = new THREE.InstancedMesh(box, waterMat, water.length);
for (let i = 0; i < water.length; i++) waterMesh.setColorAt(i, tint.setHex(water[i].c));
waterMesh.receiveShadow = true;
scene.add(waterMesh);

/* ---------------- lights ---------------- */
scene.add(new THREE.HemisphereLight(0xbfe0f5, 0x3a6c8f, 0.9));

const sun = new THREE.DirectionalLight(0xfff1d6, 2.4);
sun.position.set(18, 34, -22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
const S = 46;
sun.shadow.camera.left = -S; sun.shadow.camera.right = S;
sun.shadow.camera.top = S;   sun.shadow.camera.bottom = -S;
sun.shadow.camera.near = 1;  sun.shadow.camera.far = 140;
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias = -0.0003;
sun.shadow.normalBias = 0.03;
sun.target.position.set(12, 2, 4);
scene.add(sun, sun.target);

// glowing lamp bulbs + warm point lights
const bulbMat = new THREE.MeshBasicMaterial({ color: 0xffe392 });
for (const [x, z] of [[3, 11], [24, 11]]) {
  const bulb = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.9, 0.9), bulbMat);
  bulb.position.set(x, 6, z);
  scene.add(bulb);
  const pl = new THREE.PointLight(0xffd966, 40, 18, 2);
  pl.position.set(x, 6.4, z);
  scene.add(pl);
}

/* ---------------- ropes & rigging ---------------- */
const makeLines = (pts, color) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  return new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color }));
};
scene.add(makeLines(rigPts, 0x4a453c));
scene.add(makeLines(ropePts, 0x2e2b26));

/* ---------------- seagulls ---------------- */
const gullWhite = new THREE.MeshLambertMaterial({ color: 0xf5f5f2 });
const gullGray  = new THREE.MeshLambertMaterial({ color: 0xb9bec4 });
const beakMat   = new THREE.MeshLambertMaterial({ color: 0xe8a13a });

function makeGull() {
  const g = new THREE.Group();
  const add = (mat, w, h, d, x, y, z) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    m.position.set(x, y, z); m.castShadow = true; g.add(m);
  };
  add(gullWhite, 1.2, 0.45, 0.5,  0,     0,    0);
  add(gullWhite, 0.5, 0.45, 0.45, 0.75,  0.28, 0);
  add(beakMat,   0.25, 0.18, 0.18, 1.1,  0.2,  0);
  add(gullGray,  0.45, 0.2,  0.3, -0.75, 0.1,  0);
  const wingL = new THREE.Group(); wingL.position.set(0, 0.25,  0.25); g.add(wingL);
  const wingR = new THREE.Group(); wingR.position.set(0, 0.25, -0.25); g.add(wingR);
  const wl = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.12, 1.1), gullGray);
  wl.position.set(0, 0, 0.55);  wl.castShadow = true; wingL.add(wl);
  const wr = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.12, 1.1), gullGray);
  wr.position.set(0, 0, -0.55); wr.castShadow = true; wingR.add(wr);
  return { group: g, wingL, wingR };
}

const gulls = [
  { ...makeGull(), r: 8,  y: 10,   speed: 0.55, phase: 0 },
  { ...makeGull(), r: 11, y: 12,   speed: 0.42, phase: 2.1 },
  { ...makeGull(), r: 13, y: 13.5, speed: 0.30, phase: 4.2 },
];
gulls.forEach(g => scene.add(g.group));

/* ---------------- camera & mouse controls ---------------- */
const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 600);
camera.position.set(-12, 15, -19);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(12, 4, 3);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 8;
controls.maxDistance = 150;
controls.maxPolarAngle = Math.PI * 0.49;   // don't dip below the water
controls.autoRotate = true;
controls.autoRotateSpeed = 0.6;
controls.addEventListener('start', () => { controls.autoRotate = false; });

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ---------------- animation loop ---------------- */
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const t = clock.getElapsedTime();

  // gentle waves
  for (let i = 0; i < water.length; i++) {
    const w = water[i];
    dummy.position.set(w.x, 0.12 * Math.sin(t * 1.4 + w.x * 0.55 + w.z * 0.75), w.z);
    dummy.updateMatrix();
    waterMesh.setMatrixAt(i, dummy.matrix);
  }
  waterMesh.instanceMatrix.needsUpdate = true;

  // circling, flapping seagulls
  for (const g of gulls) {
    const a = t * g.speed + g.phase;
    g.group.position.set(
      14 + g.r * Math.cos(a),
      g.y + 0.4 * Math.sin(t * 1.3 + g.phase),
      2 + g.r * Math.sin(a)
    );
    g.group.rotation.y = -(Math.PI / 2 + a);
    const f = Math.sin(t * 7 + g.phase) * 0.55;
    g.wingL.rotation.x = f;
    g.wingR.rotation.x = -f;
  }

  controls.update();
  renderer.render(scene, camera);
  window.__booted = true;
});
</script>
</body>
</html>
```

**What you'll see:**
- **The ship** — a three-masted square-rigged vessel with tapered hull, red gunwale trim, tan deck, stern cabin with windows and an ensign, bowsprit, hatches, rigging lines, and mooring ropes tied to bollards on the pier.
- **The harbor** — cobblestone quay, plank pier with support posts in the water, brick warehouse, plaster cottage with chimney, crates, barrels, glowing lamp posts, a channel buoy, and foam lines along the quay edge.
- **Motion** — animated waves, three flapping seagulls circling the harbor, and soft auto-rotation that stops as soon as you drag.

Everything is rendered with two `InstancedMesh` batches (a few thousand voxels total), so it loads and renders instantly. If you'd like variations — a lighthouse, sunset palette, more ships, or a first-person "walking the dock" mode — just ask.