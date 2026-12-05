# 🚢 Voxel Harbor Scene

Save this as `harbor.html` and double-click to open it in Chrome. It uses Three.js from a CDN with a built-in mouse orbit control (drag to rotate, scroll to zoom). The water gently animates, the ship bobs at anchor, gulls circle, and clouds drift.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Art — A Sailing Ship Calling at a Harbor</title>
<style>
  body { margin: 0; overflow: hidden; background: #87ceeb; }
  #info {
    position: fixed; top: 12px; left: 12px; z-index: 2;
    font-family: system-ui, sans-serif; font-size: 14px; color: #fff;
    background: rgba(0,0,0,.45); padding: 8px 14px; border-radius: 10px;
    pointer-events: none;
  }
</style>
</head>
<body>
<div id="info">⚓ A Sailing Ship Calling at a Harbor &nbsp;—&nbsp; drag to orbit, scroll to zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
/* ============================== SETUP ============================== */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecdea);
scene.fog = new THREE.Fog(0x8ecdea, 70, 160);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 400);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputEncoding = THREE.sRGBEncoding;
document.body.appendChild(renderer.domElement);

/* Lights */
scene.add(new THREE.AmbientLight(0xbfd8ff, 0.5));
scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x3a5a40, 0.35));
const dl = new THREE.DirectionalLight(0xfff2d0, 0.95);
dl.position.set(35, 55, -25);
dl.castShadow = true;
dl.shadow.mapSize.set(2048, 2048);
Object.assign(dl.shadow.camera, { left:-55, right:55, top:55, bottom:-55, near:5, far:180 });
dl.shadow.bias = -0.0004;
scene.add(dl);

/* Voxel helpers */
const geoUnit = new THREE.BoxGeometry(1, 1, 1);
const matCache = {};
const mat = c => matCache[c] || (matCache[c] = new THREE.MeshLambertMaterial({ color: c }));
function vox(parent, x, y, z, color) {
  const m = new THREE.Mesh(geoUnit, mat(color));
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  parent.add(m);
  return m;
}
const lineMat = new THREE.LineBasicMaterial({ color: 0x2b2b2b });
function rope(parent, a, b) {
  const g = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(...a), new THREE.Vector3(...b)
  ]);
  parent.add(new THREE.Line(g, lineMat));
}

/* ============================== TERRAIN ============================== */
const dummy = new THREE.Object3D();

/* Animated water (instanced) */
const wPos = [];
let water;
(function buildWater() {
  const x0 = -15, x1 = 28, z0 = -20, z1 = 20;
  const count = (x1 - x0 + 1) * (z1 - z0 + 1);
  water = new THREE.InstancedMesh(geoUnit, new THREE.MeshLambertMaterial({ color: 0xffffff }), count);
  const cols = [new THREE.Color(0x2e7fb5), new THREE.Color(0x3b93c9), new THREE.Color(0x276d9e)];
  let i = 0;
  for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) {
    wPos.push([x, z, Math.random()]);
    dummy.position.set(x, 0, z); dummy.updateMatrix();
    water.setMatrixAt(i, dummy.matrix);
    water.setColorAt(i, cols[(Math.random() * 3) | 0]);
    i++;
  }
  water.instanceColor.needsUpdate = true;
  water.receiveShadow = true;
  scene.add(water);
})();

/* Grass shore + stone quay edge (instanced) */
(function buildLand() {
  const lx0 = -30, lx1 = -17, lz0 = -20, lz1 = 20;
  const count = (lx1 - lx0 + 1) * (lz1 - lz0 + 1);
  const grass = new THREE.InstancedMesh(geoUnit, new THREE.MeshLambertMaterial({ color: 0xffffff }), count);
  const gCols = [0x5f9e4a, 0x6cae55, 0x77b45f].map(c => new THREE.Color(c));
  let i = 0;
  for (let x = lx0; x <= lx1; x++) for (let z = lz0; z <= lz1; z++) {
    dummy.position.set(x, 1, z); dummy.updateMatrix();
    grass.setMatrixAt(i, dummy.matrix);
    grass.setColorAt(i, gCols[(Math.random() * 3) | 0]);
    i++;
  }
  grass.instanceColor.needsUpdate = true;
  grass.castShadow = grass.receiveShadow = true;
  scene.add(grass);

  const stone = new THREE.InstancedMesh(geoUnit, new THREE.MeshLambertMaterial({ color: 0xffffff }), (lz1 - lz0 + 1) * 2);
  const sCols = [0x8b8f94, 0x7b7f84, 0x999da2].map(c => new THREE.Color(c));
  i = 0;
  for (let z = lz0; z <= lz1; z++) for (const y of [0, 1]) {
    dummy.position.set(-16, y, z); dummy.updateMatrix();
    stone.setMatrixAt(i, dummy.matrix);
    stone.setColorAt(i, sCols[(Math.random() * 3) | 0]);
    i++;
  }
  stone.instanceColor.needsUpdate = true;
  stone.castShadow = stone.receiveShadow = true;
  scene.add(stone);
})();

/* ============================== THE SHIP ============================== */
const ship = new THREE.Group();
(function buildShip() {
  const dark = 0x4a2e18, wood = 0x7a4a26, trim = 0xc0392b, deckC = 0xa9743c, gold = 0xe0a933;
  const hwOf = x => x <= -8 ? 1 : x === -7 ? 2 : x >= 8 ? 0 : (x === 6 || x === 7) ? 1 : 2;

  // Hull (waterline rows + deck)
  for (let x = -8; x <= 8; x++) {
    const h = hwOf(x);
    for (let z = -h; z <= h; z++) {
      vox(ship, x, 1, z, dark);
      vox(ship, x, 2, z, Math.abs(z) === h ? trim : wood);   // red stripe
      vox(ship, x, 3, z, Math.abs(z) === h ? wood : deckC);  // gunwale + deck
    }
  }
  // Stern quarterdeck & forecastle
  for (let x = -8; x <= -5; x++) { const h = hwOf(x);
    for (let z = -h; z <= h; z++) vox(ship, x, 4, z, Math.abs(z) === h ? trim : deckC); }
  for (let x = 5; x <= 7; x++) { const h = hwOf(x);
    for (let z = -h; z <= h; z++) vox(ship, x, 4, z, Math.abs(z) === h ? trim : deckC); }
  // Bowsprit, stern lantern
  vox(ship, 9, 4, 0, dark); vox(ship, 10, 5, 0, dark); vox(ship, 11, 6, 0, dark);
  vox(ship, -8, 5, 0, gold);

  // Masts, yards, sails, flags
  const mastC = 0x5c3a1e;
  const mast = (x, top) => { for (let y = 4; y <= top; y++) vox(ship, x, y, 0, mastC); };
  mast(-1, 14); mast(4, 12);
  const yard = (x, y, half) => { for (let z = -half; z <= half; z++) vox(ship, x, y, z, mastC); };
  function sail(x, yardY, half, rows, emblem) {
    for (let r = 0; r < rows; r++) {
      const w = half - Math.max(0, Math.floor((rows - 1 - r) / 2));
      const b = Math.round(Math.sin((r + 0.6) / (rows + 0.6) * Math.PI)); // billow toward bow
      for (let z = -w; z <= w; z++) {
        let c = r === rows - 1 ? 0xe9e6da : 0xf6f4ea;
        if (emblem && r === 1 && Math.abs(z) <= 1) c = trim;
        vox(ship, x + b, yardY - 1 - r, z, c);
      }
    }
  }
  yard(-1, 13, 3); sail(-1, 13, 3, 2, false);
  yard(-1,  9, 5); sail(-1,  9, 5, 4, true);
  yard( 4, 11, 3); sail( 4, 11, 3, 2, false);
  yard( 4,  8, 4); sail( 4,  8, 4, 3, false);
  vox(ship, 0, 14, 0, trim); vox(ship, 1, 14, 0, trim);   // main flag
  vox(ship, 5, 12, 0, trim);                              // fore flag

  // Rigging
  rope(ship, [-1,14,0], [11,6,0]);
  rope(ship, [-1,14,0], [-8,4,0]);
  rope(ship, [ 4,12,0], [11,6,0]);
  rope(ship, [ 4,12,0], [-1,14,0]);
})();
ship.position.set(-2, 0, 4);
scene.add(ship);

/* Mooring ropes from ship to bollards */
rope(scene, [-3, 3.5, 1], [-4.5, 3.3, 2.3]);
rope(scene, [ 2, 3.5, 1], [ 0.5, 3.3, 2.3]);

/* ============================== PIER ============================== */
(function buildPier() {
  const wood = 0x8a5a2e, woodD = 0x6e4522;
  for (let x = -17; x <= 4; x++)
    for (let z = -1; z <= 1; z++)
      vox(scene, x, 2, z, ((x % 2) + 2) % 2 ? wood : woodD);
  for (let x = -16; x <= 4; x += 4)
    for (const z of [-1, 1])
      for (let y = 0; y <= 1; y++) vox(scene, x, y, z, woodD);
  for (const [bx, bz] of [[-13,1],[-8,1],[-3,1],[2,1],[-13,-1],[-8,-1],[-3,-1],[2,-1]])
    vox(scene, bx, 3, bz, 0x3a2a18);
  // Cargo: crates & barrels
  vox(scene, -10, 3, 0, 0x9a7b4f); vox(scene, -10, 4, 0, 0x7d6039); vox(scene, -9, 3, 0, 0x7d6039);
  vox(scene, -6, 3, -1, 0x5c3a21); vox(scene, -6, 4, -1, 0x6b4527);
  vox(scene, 0, 3, 0, 0x9a7b4f);
})();

/* ============================== BUILDINGS ============================== */
(function warehouse() {
  const brick = 0x9e4632, roofC = 0x4a5058, doorC = 0x4a2f1a;
  const isWindow = (x,y,z) => x === -19 && y === 4 && (z === -7 || z === -3);
  const isDoor   = (x,y,z) => x === -19 && (z === -6 || z === -5) && y <= 3;
  for (let x = -26; x <= -19; x++) for (let z = -8; z <= -1; z++) {
    if (!(x === -26 || x === -19 || z === -8 || z === -1)) continue;
    for (let y = 2; y <= 5; y++) {
      if (isWindow(x, y, z)) { vox(scene, x, y, z, 0xe9e9e2); continue; }
      if (isDoor(x, y, z))   { vox(scene, x, y, z, doorC);   continue; }
      vox(scene, x, y, z, brick);
    }
  }
  for (let r = 0; r < 4; r++)
    for (let x = -27; x <= -18; x++)
      for (let z = -8 + r; z <= -1 - r; z++) vox(scene, x, 6 + r, z, roofC);
})();

(function cottage() {
  const wall = 0xe8d8b0, roofC = 0xb5432e;
  for (let x = -25; x <= -20; x++) for (let z = 6; z <= 10; z++) {
    if (!(x === -25 || x === -20 || z === 6 || z === 10)) continue;
    for (let y = 2; y <= 4; y++) {
      const win = (x === -20 && (z === 6 || z === 10) && y === 3);
      const door = (x === -20 && z === 8 && y <= 3);
      vox(scene, x, y, z, win ? 0x9cc4d8 : door ? 0x4a2f1a : wall);
    }
  }
  for (let r = 0; r < 4; r++)
    for (let x = -26; x <= -19; x++)
      for (let z = 5 + r; z <= 11 - r; z++) vox(scene, x, 5 + r, z, roofC);
})();

(function lighthouse() {
  const X = -18, Z = 14;
  for (let y = 2; y <= 10; y++) {
    const c = Math.floor((y - 2) / 2) % 2 === 0 ? 0xf2f2ea : 0xc0392b;
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      if (Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;
      vox(scene, X + dx, y, Z + dz, c);
    }
  }
  const lamp = new THREE.Mesh(geoUnit, new THREE.MeshBasicMaterial({ color: 0xffdf6b }));
  lamp.position.set(X, 11, Z); scene.add(lamp);
  const pl = new THREE.PointLight(0xffc94d, 0.7, 30); pl.position.set(X, 12, Z); scene.add(pl);
  vox(scene, X, 12, Z, 0x2b2b2b); vox(scene, X, 13, Z, 0x2b2b2b);
})();

/* ============================== SKY DETAILS ============================== */
/* Sun */
const sun = new THREE.Mesh(new THREE.BoxGeometry(5, 5, 5),
  new THREE.MeshBasicMaterial({ color: 0xffd95e, fog: false }));
sun.position.set(42, 30, -38);
scene.add(sun);

/* Drifting clouds */
const clouds = [];
function cloud(cx, cy, cz) {
  const g = new THREE.Group();
  const n = 5 + (Math.random() * 5 | 0);
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(geoUnit, mat(0xffffff));
    m.position.set((Math.random() * 5 - 2) | 0, (Math.random() * 2) | 0, (Math.random() * 3 - 1) | 0);
    m.scale.set(1.5 + Math.random(), 1, 1.2 + Math.random());
    m.castShadow = true;
    g.add(m);
  }
  g.position.set(cx, cy, cz);
  scene.add(g); clouds.push(g);
}
cloud(-10, 20, -12); cloud(12, 23, 6); cloud(2, 18, 18); cloud(-25, 22, 8);

/* Circling gulls */
const gulls = [];
function gull(cx, cy, cz, r, phase) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(geoUnit, mat(0xf5f5f5));
  const wl = new THREE.Mesh(geoUnit, mat(0xdddddd)); wl.position.z = -1;
  const wr = new THREE.Mesh(geoUnit, mat(0xdddddd)); wr.position.z = 1;
  g.add(body, wl, wr); g.scale.setScalar(0.6);
  scene.add(g);
  gulls.push({ g, cx, cy, cz, r, phase, wl, wr });
}
gull(4, 13, 2, 9, 0);
gull(0, 15, -4, 12, 2.5);

/* ============================== MOUSE CONTROLS ============================== */
const target = new THREE.Vector3(-4, 5, 2);
let theta = 0.6, phi = 1.1, radius = 48;
let dragging = false, px = 0, py = 0;

function updateCamera() {
  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.cos(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.sin(theta)
  );
  camera.lookAt(target);
}
addEventListener('mousedown', e => { dragging = true; px = e.clientX; py = e.clientY; });
addEventListener('mouseup', () => dragging = false);
addEventListener('mousemove', e => {
  if (!dragging) return;
  theta -= (e.clientX - px) * 0.006;
  phi = Math.max(0.15, Math.min(1.5, phi + (e.clientY - py) * 0.006));
  px = e.clientX; py = e.clientY;
});
addEventListener('wheel', e => {
  radius = Math.max(15, Math.min(110, radius * (1 + Math.sign(e.deltaY) * 0.08)));
}, { passive: true });
addEventListener('touchstart', e => { dragging = true; px = e.touches[0].clientX; py = e.touches[0].clientY; });
addEventListener('touchend', () => dragging = false);
addEventListener('touchmove', e => {
  if (!dragging) return;
  const t = e.touches[0];
  theta -= (t.clientX - px) * 0.006;
  phi = Math.max(0.15, Math.min(1.5, phi + (t.clientY - py) * 0.006));
  px = t.clientX; py = t.clientY;
});
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
updateCamera();

/* ============================== ANIMATION LOOP ============================== */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // Gentle waves
  for (let i = 0; i < wPos.length; i++) {
    const [x, z, ph] = wPos[i];
    dummy.position.set(x, Math.sin(t * 1.3 + x * 0.4 + z * 0.55 + ph * 6.28) * 0.14, z);
    dummy.updateMatrix();
    water.setMatrixAt(i, dummy.matrix);
  }
  water.instanceMatrix.needsUpdate = true;

  // Ship bobbing at anchor
  ship.position.y = Math.sin(t * 0.9) * 0.12;
  ship.rotation.z = Math.sin(t * 0.7) * 0.02;
  ship.rotation.x = Math.sin(t * 0.55 + 1) * 0.015;

  // Drifting clouds
  for (const c of clouds) {
    c.position.x += 0.008;
    if (c.position.x > 45) c.position.x = -45;
  }

  // Circling gulls with flapping wings
  for (const b of gulls) {
    const a = t * 0.5 + b.phase;
    b.g.position.set(b.cx + Math.cos(a) * b.r, b.cy + Math.sin(t * 2 + b.phase) * 0.5, b.cz + Math.sin(a) * b.r);
    b.g.rotation.y = -a - Math.PI / 2;
    const flap = Math.sin(t * 9 + b.phase) * 0.4;
    b.wl.position.y = flap; b.wr.position.y = flap;
  }

  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

**What's in the scene:**
- **The ship** — wooden hull with red gunwale stripe, stern quarterdeck, bowsprit, two masts with billowing square sails (one with a red emblem), rigging lines, and flags
- **The harbor** — plank pier with mooring posts, bollards, mooring ropes, crates and barrels, a brick warehouse, a cottage, and a red-and-white striped lighthouse with a glowing lamp
- **The environment** — animated waves (instanced for performance), grassy shoreline with a stone quay, drifting clouds, a voxel sun, and gulls circling with flapping wings
- **Motion** — the ship gently bobs and rolls at anchor

**Controls:** left-drag to orbit, scroll wheel to zoom (touch drag also works). The camera is clamped so you can't dip below the water.