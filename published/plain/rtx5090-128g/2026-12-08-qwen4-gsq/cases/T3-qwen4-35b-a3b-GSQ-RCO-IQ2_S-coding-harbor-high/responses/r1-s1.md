Here's a complete, self-contained voxel harbor scene. It uses Three.js from a CDN (so you just need an internet connection), renders instantly, and supports mouse orbit/zoom/pan. The ship bobs on animated waves, and seagulls circle overhead.

Save this as `harbor.html` and open it in Chrome:

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #9bd3ee; }
  #hud {
    position: fixed; top: 10px; left: 12px; z-index: 5;
    color: #123; font: 13px/1.5 system-ui, sans-serif;
    background: rgba(255,255,255,.78); padding: 8px 12px; border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0,0,0,.15);
  }
</style>
</head>
<body>
<div id="hud"><b>A Sailing Ship Calling at a Harbor</b><br>Drag: orbit &nbsp;·&nbsp; Wheel: zoom &nbsp;·&nbsp; Right-drag: pan</div>

<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

<script>
/* ---------- basics ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9bd3ee);
scene.fog = new THREE.Fog(0x9bd3ee, 70, 160);

const camera = new THREE.PerspectiveCamera(55, innerWidth / innerHeight, 0.1, 600);
camera.position.set(30, 24, 36);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(-1, 4, 2);
controls.enableDamping = true;
controls.minDistance = 8;
controls.maxDistance = 130;
controls.maxPolarAngle = Math.PI * 0.49;

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3f6d8e, 0.85));
const sun = new THREE.DirectionalLight(0xffeecb, 1.0);
sun.position.set(35, 50, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -55; sun.shadow.camera.right = 55;
sun.shadow.camera.top = 55;   sun.shadow.camera.bottom = -55;
sun.shadow.camera.near = 5;   sun.shadow.camera.far = 180;
sun.shadow.bias = -0.0004;
scene.add(sun);

const lampLight = new THREE.PointLight(0xffc46b, 0.7, 14);
lampLight.position.set(5, 4.5, 10);
scene.add(lampLight);

/* ---------- voxel helpers ---------- */
const geo = new THREE.BoxGeometry(1, 1, 1);
const dummy = new THREE.Object3D();
const buckets = {};                       // color -> list of [x,y,z]
function vox(color, x, y, z) {
  (buckets[color] || (buckets[color] = [])).push([x, y, z]);
}
function bake() {
  for (const color in buckets) {
    const list = buckets[color];
    const mesh = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ color }), list.length);
    list.forEach((p, i) => {
      dummy.position.set(p[0], p[1], p[2]);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    });
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    scene.add(mesh);
  }
}

/* ---------- deep water base (prevents gaps under animated tiles) ---------- */
const deep = new THREE.Mesh(
  new THREE.BoxGeometry(64, 2, 48),
  new THREE.MeshLambertMaterial({ color: 0x1d4d85 })
);
deep.position.set(0, -1.2, -6);
scene.add(deep);

/* ---------- animated sea ---------- */
const waterA = [], waterB = [];
for (let x = -20; x <= 20; x++)
  for (let z = -16; z <= 8; z++) {
    const rec = { x, z, phase: x * 0.55 + z * 0.85, i: 0 };
    (((x + z) & 1) ? waterA : waterB).push(rec);
  }
function makeWater(list, color) {
  const mesh = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ color }), list.length);
  list.forEach((r, i) => {
    r.i = i;
    dummy.position.set(r.x, 0, r.z);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
  });
  mesh.receiveShadow = true;
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  scene.add(mesh);
  return mesh;
}
const waterPairs = [
  [makeWater(waterA, '#2e6cb0'), waterA],
  [makeWater(waterB, '#3577bd'), waterB]
];

/* ---------- pier / quay ---------- */
for (let x = -20; x <= 20; x++)
  for (let z = 9; z <= 16; z++) {
    vox('#5d3a20', x, 0, z);
    vox(((x + z) & 1) ? '#9c6b40' : '#8a5a33', x, 1, z);
  }
[-20, -15, -10, 5, 10, 15, 20].forEach(x => vox('#3f2a1a', x, 1, 8)); // mooring posts
vox('#d8c08a', -3, 2, 8);  // mooring ropes to the ship
vox('#d8c08a', 1, 2, 8);

/* ---------- warehouse (brick) ---------- */
for (let y = 2; y <= 4; y++)
  for (let x = -15; x <= -9; x++)
    for (let z = 11; z <= 14; z++) {
      if (!(x === -15 || x === -9 || z === 11 || z === 14)) continue; // walls only
      let c = '#a05a45';
      if (z === 11) {                                   // face toward the water
        if (x === -12 && y <= 3) c = '#4a3018';         // door
        else if ((x === -14 || x === -10) && y === 3) c = '#f2d98c'; // windows
      }
      vox(c, x, y, z);
    }
for (let x = -16; x <= -8; x++) for (let z = 10; z <= 15; z++) vox('#5a4634', x, 5, z); // roof overhang
for (let x = -15; x <= -9; x++) for (let z = 12; z <= 13; z++) vox('#5a4634', x, 6, z); // ridge

/* ---------- house (cream + blue roof) ---------- */
for (let y = 2; y <= 4; y++)
  for (let x = 7; x <= 12; x++)
    for (let z = 11; z <= 14; z++) {
      if (!(x === 7 || x === 12 || z === 11 || z === 14)) continue;
      let c = '#efe3c8';
      if (z === 11) {
        if (x === 9 && y <= 3) c = '#6b4226';
        else if ((x === 7 || x === 12) && y === 3) c = '#f2d98c';
      }
      vox(c, x, y, z);
    }
for (let x = 6; x <= 13; x++) for (let z = 10; z <= 15; z++) vox('#4a6b8a', x, 5, z);
for (let x = 7; x <= 12; x++) for (let z = 12; z <= 13; z++) vox('#4a6b8a', x, 6, z);

/* ---------- dockside crane ---------- */
for (let y = 2; y <= 6; y++) vox('#6b4a2c', -18, y, 10);
vox('#6b4a2c', -18, 7, 9); vox('#6b4a2c', -18, 7, 8); vox('#6b4a2c', -18, 7, 7);
vox('#241a10', -18, 6, 7);           // hanging rope
vox('#b08a4f', -18, 5, 7);           // crate being unloaded

/* ---------- crates, barrels, lamp post ---------- */
vox('#b08a4f', -6, 2, 10); vox('#b08a4f', -5, 2, 10); vox('#b08a4f', -6, 3, 10);
vox('#6b4a2c', 3, 2, 10);
vox('#6b4a2c', 14, 2, 12);
vox('#b08a4f', 17, 2, 13);
vox('#2e2e36', 5, 2, 10); vox('#2e2e36', 5, 3, 10);
vox('#f6c96a', 5, 4, 10);            // lamp

/* ---------- the sailing ship (own group, so it can bob) ---------- */
const ship = new THREE.Group();
{
  const matCache = {};
  const mat = c => matCache[c] || (matCache[c] = new THREE.MeshLambertMaterial({ color: c }));
  const V = (c, x, y, z) => {
    const m = new THREE.Mesh(geo, mat(c));
    m.position.set(x, y, z);
    m.castShadow = m.receiveShadow = true;
    ship.add(m);
  };
  const KEEL='#3a2415', HULL2='#8a4a2a', HULL3='#6b3b22', DECK='#c9a15f',
        RAIL='#4a2c17', MAST='#6b4a2c', YARD='#3f2a16', SAIL='#f5f0e4',
        FLAG='#d64545', GOLD='#e9b93d', DARK='#241a10', WIN='#f2d98c';

  for (let x = -5; x <= 5; x++) for (let z = -1; z <= 1; z++) V(KEEL, x, 1, z);       // keel
  for (let x = -6; x <= 6; x++) for (let z = -2; z <= 2; z++) V(HULL2, x, 2, z);      // lower hull
  for (let x = -7; x <= 7; x++) for (let z = -2; z <= 2; z++) {                        // upper hull
    if (x === 7 && Math.abs(z) === 2) continue;                                        // tapered bow
    let c = HULL3;
    if (x === 7 && z === 0) c = GOLD;                                                  // prow trim
    else if (x === -7 && z === 0) c = WIN;                                             // stern window
    else if (Math.abs(z) === 2 && (x === -4 || x === -1 || x === 2)) c = DARK;         // gun ports
    V(c, x, 3, z);
  }
  for (let x = -6; x <= 6; x++) for (let z = -2; z <= 2; z++) V(DECK, x, 4, z);        // deck
  for (let x = -7; x <= -5; x++) for (let z = -2; z <= 2; z++) V(HULL3, x, 5, z);      // sterncastle
  for (let x = -4; x <= 7; x++) { V(RAIL, x, 5, -2); V(RAIL, x, 5, 2); }               // railings
  V(RAIL, -6, 6, 0);                                                                   // helm block

  // main mast + sail
  for (let y = 5; y <= 15; y++) V(MAST, -3, y, 0);
  for (let z = -3; z <= 3; z++) { V(YARD, -3, 14, z); V(YARD, -3, 9, z); }
  for (let y = 10; y <= 13; y++) {
    const bx = (y === 11 || y === 12) ? 1 : 0;              // slight belly in the sail
    for (let z = -2; z <= 2; z++) V(SAIL, -3 + bx, y, z);
  }
  // fore mast + sail
  for (let y = 5; y <= 13; y++) V(MAST, 3, y, 0);
  for (let z = -2; z <= 2; z++) { V(YARD, 3, 12, z); V(YARD, 3, 8, z); }
  for (let y = 9; y <= 11; y++) {
    const bx = (y === 10) ? 1 : 0;
    for (let z = -2; z <= 2; z++) V(SAIL, 3 + bx, y, z);
  }
  // flags
  V(GOLD, -3, 16, 0); V(FLAG, -2, 15, 0); V(FLAG, -1, 15, 0);
  V(FLAG, 4, 13, 0);  V(FLAG, 5, 13, 0);
  // bowsprit
  V(RAIL, 8, 5, 0); V(RAIL, 9, 5, 0); V(RAIL, 10, 5, 0); V(GOLD, 11, 5, 0);
  // rigging stays
  [[4,12],[5,11],[6,10],[7,9],[8,8],[9,7],[10,6]].forEach(p => V(DARK, p[0], p[1], 0));
  [[-4,14],[-5,13],[-6,12],[-7,11]].forEach(p => V(DARK, p[0], p[1], 0));
}
ship.position.set(-2, 0, 5);
scene.add(ship);

bake(); // build all static voxels

/* ---------- clouds ---------- */
const clouds = [];
function cloud(x, y, z) {
  const g = new THREE.Group();
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff });
  [[0,0,0],[1,0,0],[2,0,0],[3,0,0],[1,1,0],[2,1,0],[0,0,1],[1,0,1],[2,0,1]]
    .forEach(o => { const b = new THREE.Mesh(geo, m); b.position.set(o[0], o[1], o[2]); g.add(b); });
  g.position.set(x, y, z);
  g.userData = { x0: x, phase: Math.random() * 6 };
  scene.add(g);
  clouds.push(g);
}
cloud(-18, 20, -10); cloud(6, 22, -16); cloud(16, 19, 4);

/* ---------- seagulls ---------- */
const gulls = [];
function makeGull(cx, cz, r, h, s, phase) {
  const g = new THREE.Group();
  const wm = new THREE.MeshLambertMaterial({ color: 0xffffff });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.5, 1.0), wm); g.add(body);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.4, 0.4), wm);
  head.position.set(0, 0.35, 0.5); g.add(head);
  const rwg = new THREE.BoxGeometry(1.4, 0.14, 0.6); rwg.translate(0.7, 0, 0);
  const rw = new THREE.Mesh(rwg, wm); rw.position.set(0.3, 0.15, 0); g.add(rw);
  const lwg = new THREE.BoxGeometry(1.4, 0.14, 0.6); lwg.translate(-0.7, 0, 0);
  const lw = new THREE.Mesh(lwg, wm); lw.position.set(-0.3, 0.15, 0); g.add(lw);
  g.userData = { cx, cz, r, h, s, phase, rw, lw };
  scene.add(g);
  gulls.push(g);
}
makeGull(0, -4, 13, 11, 0.35, 0);
makeGull(-6, 0, 9, 13, -0.45, 2.1);
makeGull(4, -8, 16, 12, 0.28, 4.2);

/* ---------- animation ---------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // gentle waves
  waterPairs.forEach(([mesh, list]) => {
    for (let i = 0; i < list.length; i++) {
      const r = list[i];
      dummy.position.set(r.x, 0.12 * Math.sin(t * 1.6 + r.phase), r.z);
      dummy.updateMatrix();
      mesh.setMatrixAt(r.i, dummy.matrix);
    }
    mesh.instanceMatrix.needsUpdate = true;
  });

  // ship bobbing at anchor
  ship.position.y = 0.12 * Math.sin(t * 1.1);
  ship.rotation.x = 0.025 * Math.sin(t * 0.9 + 0.6);
  ship.rotation.z = 0.015 * Math.sin(t * 1.3);

  // drifting clouds
  clouds.forEach(g => {
    g.position.x = g.userData.x0 + 3 * Math.sin(t * 0.08 + g.userData.phase);
  });

  // circling, flapping gulls
  gulls.forEach(g => {
    const u = g.userData, th = t * u.s + u.phase;
    g.position.set(u.cx + u.r * Math.cos(th), u.h + 0.6 * Math.sin(t * 1.7 + u.phase), u.cz + u.r * Math.sin(th));
    g.rotation.y = -th;
    const flap = 0.55 * Math.sin(t * 7 + u.phase);
    u.rw.rotation.z = flap;
    u.lw.rotation.z = -flap;
  });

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
- A two-masted voxel sailing ship with tapered bow, bowsprit, gun ports, stern window, bulging white sails, rigging stays, and red pennants — moored to the quay with visible mooring lines, gently bobbing and rolling.
- Animated checkerboard sea with sine waves, a wooden pier with planks and mooring posts, a brick warehouse and a cream house with stepped roofs, a dockside crane unloading a crate, crates/barrels, and a warm lamp post.
- Drifting voxel clouds and flapping seagulls circling the harbor, plus fog, soft shadows, and hemisphere + sun lighting.

**Controls:** left-drag to orbit, scroll to zoom, right-drag to pan. It only needs internet access once to fetch Three.js from the CDN — everything else is inline.