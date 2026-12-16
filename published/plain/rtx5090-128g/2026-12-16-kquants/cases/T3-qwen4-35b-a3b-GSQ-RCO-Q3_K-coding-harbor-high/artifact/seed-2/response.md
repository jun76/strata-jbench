Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome (it loads Three.js from a CDN, so you'll need internet on first open). Drag to orbit, scroll to zoom, right-drag to pan.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #a8d8f0; }
  #hud {
    position: fixed; top: 12px; left: 14px; color: #123;
    font-family: system-ui, sans-serif; font-size: 13px; line-height: 1.5;
    background: rgba(255,255,255,0.55); padding: 8px 12px; border-radius: 8px;
    pointer-events: none; user-select: none;
  }
  #hud b { font-size: 15px; }
</style>
</head>
<body>
<div id="hud"><b>Voxel Harbor</b><br>Drag: rotate &nbsp;·&nbsp; Scroll: zoom &nbsp;·&nbsp; Right-drag: pan</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
if (typeof THREE === 'undefined') {
  document.body.innerHTML = '<p style="font-family:sans-serif;padding:2em">Could not load Three.js — check your internet connection.</p>';
} else {
/* ============================================================
   Setup
============================================================ */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xa8d8f0);
scene.fog = new THREE.Fog(0xa8d8f0, 70, 170);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputEncoding = THREE.sRGBEncoding;
document.body.appendChild(renderer.domElement);

/* ============================================================
   Lights
============================================================ */
scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x8a6f4e, 0.6));

const sunLight = new THREE.DirectionalLight(0xfff2d8, 1.0);
sunLight.position.set(25, 45, 15);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -55; sunLight.shadow.camera.right = 55;
sunLight.shadow.camera.top = 55;   sunLight.shadow.camera.bottom = -55;
sunLight.shadow.camera.near = 5;   sunLight.shadow.camera.far = 130;
sunLight.shadow.bias = -0.0004;
scene.add(sunLight);

const lighthouseLight = new THREE.PointLight(0xffc46b, 1.0, 28);
lighthouseLight.position.set(12, 8, -18);
scene.add(lighthouseLight);

// Decorative voxel sun
const sunBox = new THREE.Mesh(
  new THREE.BoxGeometry(7, 7, 7),
  new THREE.MeshBasicMaterial({ color: 0xffe9a3, fog: false })
);
sunBox.position.set(-50, 36, -65);
scene.add(sunBox);

/* ============================================================
   Voxel helpers — collect cubes, then bake into InstancedMesh
============================================================ */
function makeInstanced(list) {
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
  const mesh = new THREE.InstancedMesh(geo, mat, list.length);
  const m = new THREE.Matrix4();
  const c = new THREE.Color();
  list.forEach((v, i) => {
    m.setPosition(v.x, v.y, v.z);
    mesh.setMatrixAt(i, m);
    mesh.setColorAt(i, c.set(v.c));
  });
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

/* ============================================================
   World: sand, pier, buildings, props
============================================================ */
const world = [];
const add = (x, y, z, c) => world.push({ x, y, z, c });

// Sandy shore (behind the pier)
for (let x = -40; x <= 40; x++) for (let z = -40; z <= -14; z++) {
  let c = 0xd9c286;
  const r = Math.random();
  if (r < 0.25) c = 0xcbb276; else if (r < 0.4) c = 0xe4cf9c;
  add(x, 1, z, c);
}

// Wooden pier along the shore
for (let x = -18; x <= 14; x++) for (let z = -13; z <= -10; z++) {
  let c = (x & 1) ? 0x8a5a2e : 0x7c4f27;
  if (z === -10) c = 0x5f3c1e;             // darker front edge
  add(x, 1, z, c);
}
// Mooring bollards on the pier edge
for (let x = -16; x <= 12; x += 4) add(x, 2, -10, 0x2e3138);

// Warehouse (brick, stepped slate roof)
for (let x = -12; x <= -4; x++) for (let z = -22; z <= -15; z++) {
  if (!(x === -12 || x === -4 || z === -22 || z === -15)) continue; // walls only
  for (let y = 2; y <= 5; y++) {
    let c = ((x + z + y) & 1) ? 0xa8503a : 0x9c4834;
    if (z === -15 && (x === -9 || x === -8) && y <= 3) c = 0x4a2f1c;          // door
    else if (z === -15 && (x === -11 || x === -5) && (y === 3 || y === 4)) c = 0xbfe3f2; // windows
    add(x, y, z, c);
  }
}
[[-22,-15,6],[-21,-16,7],[-20,-17,8],[-19,-18,9]].forEach(([za, zb, y]) => {
  for (let x = -13; x <= -3; x++) for (let z = za; z <= zb; z++)
    add(x, y, z, Math.random() < 0.3 ? 0x565f6b : 0x4d5560);
});

// Little harbor house (cream walls, red roof)
for (let x = 2; x <= 8; x++) for (let z = -23; z <= -18; z++) {
  if (!(x === 2 || x === 8 || z === -23 || z === -18)) continue;
  for (let y = 2; y <= 4; y++) {
    let c = ((x + z + y) & 1) ? 0xe8dcc0 : 0xdccfb2;
    if (z === -18 && x === 5 && y <= 3) c = 0x4a2f1c;
    else if (z === -18 && (x === 3 || x === 7) && y === 3) c = 0xbfe3f2;
    add(x, y, z, c);
  }
}
[[-23,-18,5],[-22,-19,6],[-21,-20,7]].forEach(([za, zb, y]) => {
  for (let x = 1; x <= 9; x++) for (let z = za; z <= zb; z++)
    add(x, y, z, Math.random() < 0.3 ? 0xc25a36 : 0xb3502f);
});

// Lighthouse (red/white bands, lamp room, cap)
for (let y = 2; y <= 7; y++) {
  const band = (y <= 3) ? 0xf2f0ea : (y <= 5) ? 0xd0463a : 0xf2f0ea;
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) add(12 + dx, y, -18 + dz, band);
}
for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
  add(12 + dx, 8, -18 + dz, (dx === 0 && dz === 0) ? 0xffd37a : 0x33383f); // lamp + gallery
  add(12 + dx, 9, -18 + dz, 0x33383f);                                      // cap
}

// Cargo on the pier
[[-1,-12],[0,-12],[2,-11],[3,-12],[7,-12],[8,-11],[10,-12]].forEach(([x, z]) => add(x, 2, z, 0xb8874d));
add(0, 3, -12, 0xa97a42); add(8, 3, -11, 0xa97a42);
add(1, 2, -11, 0x6d4a2a); add(-3, 2, -12, 0x6d4a2a);

// Rocks near the shore
add(-24, 0, -4, 0x8d939b); add(22, 0, -6, 0x7f868f); add(-18, 0, 8, 0x8d939b);

scene.add(makeInstanced(world));

/* ============================================================
   Water (animated)
============================================================ */
const water = [];
for (let x = -40; x <= 40; x++) for (let z = -9; z <= 40; z++) {
  let c = 0x2f6fce;
  const r = Math.random();
  if (r < 0.3) c = 0x2a63bd; else if (r < 0.45) c = 0x3d7ad8;
  water.push({ x, z, c, ph: Math.random() * 6.28 });
}
const waterMesh = makeInstanced(water);
waterMesh.castShadow = false;
scene.add(waterMesh);

/* ============================================================
   The sailing ship (its own group, so it can bob on the waves)
============================================================ */
const ship = [];
const sAdd = (x, y, z, c) => ship.push({ x, y, z, c });

// Hull: keel, lower hull, prow, deck layer with red waterline stripe
for (let x = -6; x <= 3; x++) for (let z = -1; z <= 1; z++) sAdd(x, 1, z, 0x452a14);
for (let x = -8; x <= 5; x++) for (let z = -2; z <= 2; z++) sAdd(x, 2, z, 0x6b3d1e);
sAdd(6,2,-1,0x6b3d1e); sAdd(6,2,0,0x6b3d1e); sAdd(6,2,1,0x6b3d1e); sAdd(7,2,0,0x452a14);
for (let x = -9; x <= 6; x++) for (let z = -3; z <= 3; z++)
  sAdd(x, 3, z, (x === -9 || x === 6 || Math.abs(z) === 3) ? 0xc43b2e : 0xa9743f);

// Stern castle with railing, window and lantern
for (let x = -9; x <= -7; x++) for (let z = -3; z <= 3; z++)
  sAdd(x, 4, z, (x === -9 && z === 0) ? 0xf3e9c9 : 0xa9743f);
for (let x = -9; x <= -7; x++) { sAdd(x, 5, -3, 0x54402a); sAdd(x, 5, 3, 0x54402a); }
for (let z = -2; z <= 2; z++) sAdd(-9, 5, z, 0x54402a);
sAdd(-9, 6, 0, 0x54402a); sAdd(-9, 7, 0, 0xffd37a);

// Main mast, yard, billowing main sail
for (let y = 4; y <= 18; y++) sAdd(-2, y, 0, 0x54402a);
for (let z = -4; z <= 4; z++) sAdd(-2, 14, z, 0x54402a);
for (let y = 8; y <= 13; y++) {
  const shrink = (13 - y) * 0.15;
  for (let i = -3; i <= 3; i++) {
    const off = Math.round(Math.sin((i + 3) / 6 * Math.PI) * (1.6 - shrink));
    sAdd(-1 + off, y, i, 0xf3edda);
  }
}

// Fore mast, yard, fore sail
for (let y = 4; y <= 14; y++) sAdd(4, y, 0, 0x54402a);
for (let z = -3; z <= 3; z++) sAdd(4, 12, z, 0x54402a);
for (let y = 8; y <= 11; y++) {
  const shrink = (11 - y) * 0.2;
  for (let i = -2; i <= 2; i++) {
    const off = Math.round(Math.sin((i + 2) / 4 * Math.PI) * (1.3 - shrink));
    sAdd(5 + off, y, i, 0xf3edda);
  }
}

// Bowsprit, pennants, flags
sAdd(7,4,0,0x54402a); sAdd(8,5,0,0x54402a); sAdd(9,6,0,0x54402a); sAdd(10,7,0,0xc43b2e);
sAdd(-1,17,0,0xc43b2e); sAdd(0,17,0,0xc43b2e); sAdd(1,17,0,0xc43b2e);
sAdd(5,14,0,0xc43b2e);

// A little dinghy floating nearby
for (let x = 9; x <= 12; x++) for (let z = 1; z <= 3; z++)
  if (x === 9 || x === 12 || z === 1 || z === 3) add(x, 1, z, 0x7a4a26);

const shipGroup = new THREE.Group();
shipGroup.position.set(-1, 0, -6.5);   // moored alongside the pier
shipGroup.add(makeInstanced(ship));
scene.add(shipGroup);

/* ============================================================
   Drifting voxel clouds
============================================================ */
const clouds = [];
const cloudGeo = new THREE.BoxGeometry(1, 1, 1);
const cloudMat = new THREE.MeshLambertMaterial({ color: 0xffffff });
function makeCloud(x, y, z) {
  const g = new THREE.Group();
  [[0,0,0],[1,0,0],[2,0,0],[3,0,0],[1,1,0],[2,1,0],[2,0,1],[1,0,1]].forEach(p => {
    const m = new THREE.Mesh(cloudGeo, cloudMat);
    m.position.set(p[0], p[1], p[2]);
    m.castShadow = true;
    g.add(m);
  });
  g.position.set(x, y, z);
  g.scale.setScalar(1.6);
  scene.add(g);
  clouds.push({ g, speed: 0.5 + Math.random() * 0.6 });
}
makeCloud(-30, 22, -12); makeCloud(5, 25, -25); makeCloud(25, 21, 5); makeCloud(-10, 27, 10);

/* ============================================================
   Simple orbit controls (drag / wheel / right-drag / pinch)
============================================================ */
const target = new THREE.Vector3(0, 4, -4);
let theta = 0.9, phi = 1.12, radius = 46;
const clampRadius = r => Math.max(12, Math.min(140, r));
const clampPhi = p => Math.max(0.12, Math.min(1.52, p));

const el = renderer.domElement;
const pointers = new Map();
let prevPinch = 0;
const pinchDist = () => {
  const a = [...pointers.values()];
  return Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y);
};

el.addEventListener('contextmenu', e => e.preventDefault());
el.addEventListener('pointerdown', e => {
  el.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, button: e.button });
  if (pointers.size === 2) prevPinch = pinchDist();
});
el.addEventListener('pointermove', e => {
  const p = pointers.get(e.pointerId);
  if (!p) return;
  if (pointers.size === 2) {
    p.x = e.clientX; p.y = e.clientY;
    const d = pinchDist();
    if (prevPinch > 0 && d > 0) radius = clampRadius(radius * prevPinch / d);
    prevPinch = d;
  } else {
    const dx = e.clientX - p.x, dy = e.clientY - p.y;
    p.x = e.clientX; p.y = e.clientY;
    if (p.button === 2 || e.shiftKey) {
      const r = new THREE.Vector3().setFromMatrixColumn(camera.matrix, 0);
      const u = new THREE.Vector3().setFromMatrixColumn(camera.matrix, 1);
      const k = radius * 0.0011;
      target.addScaledVector(r, -dx * k).addScaledVector(u, dy * k);
      target.x = Math.max(-50, Math.min(50, target.x));
      target.y = Math.max(0, Math.min(30, target.y));
      target.z = Math.max(-50, Math.min(50, target.z));
    } else {
      theta -= dx * 0.005;
      phi = clampPhi(phi - dy * 0.005);
    }
  }
});
const endPointer = e => { pointers.delete(e.pointerId); prevPinch = 0; };
el.addEventListener('pointerup', endPointer);
el.addEventListener('pointercancel', endPointer);
el.addEventListener('wheel', e => {
  e.preventDefault();
  radius = clampRadius(radius * Math.exp(e.deltaY * 0.001));
}, { passive: false });

window.addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ============================================================
   Animation loop
============================================================ */
const clock = new THREE.Clock();
const m4 = new THREE.Matrix4();

function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // Gentle waves
  for (let i = 0; i < water.length; i++) {
    const w = water[i];
    const y = Math.sin(t * 1.6 + w.x * 0.45 + w.z * 0.35 + w.ph * 0.3) * 0.14;
    m4.setPosition(w.x, y, w.z);
    waterMesh.setMatrixAt(i, m4);
  }
  waterMesh.instanceMatrix.needsUpdate = true;

  // Ship bobbing at anchor
  shipGroup.position.y = Math.sin(t * 0.9) * 0.12;
  shipGroup.rotation.x = Math.sin(t * 0.7) * 0.02;
  shipGroup.rotation.z = Math.sin(t * 0.5 + 1) * 0.025;

  // Clouds drifting
  for (const c of clouds) {
    c.g.position.x += c.speed * 0.016;
    if (c.g.position.x > 55) c.g.position.x = -55;
  }

  // Lighthouse pulse
  lighthouseLight.intensity = 0.8 + 0.6 * Math.sin(t * 2.5);

  // Camera
  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.cos(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.sin(theta)
  );
  camera.lookAt(target);

  renderer.render(scene, camera);
}
animate();
}
</script>
</body>
</html>
```

**What's in the scene:**
- A two-masted sailing ship with billowing sails (each sail column is offset by a sine curve for a curved look), bowsprit, stern castle with lantern, red waterline stripe, and pennants — moored alongside the pier with a gentle bobbing animation.
- A wooden pier with mooring bollards, cargo crates and barrels, a brick warehouse with a stepped roof, a cream cottage, and a striped lighthouse with a pulsing light.
- Animated waves, drifting clouds that cast shadows, a voxel sun, fog for depth, and soft shadow mapping.

Everything is built from voxels via `InstancedMesh`, so it renders instantly and runs smoothly. If you'd like changes — more ships, a night scene, or a different camera angle — just ask!