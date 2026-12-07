Here's a complete, self-contained voxel harbor scene. Paste it into a single `.html` file (e.g. `voxel-harbor.html`) and open it in Chrome — it loads Three.js + OrbitControls from a CDN, so no build step is needed.

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>A Sailing Ship Calling at a Harbor</title>
  <style>
    html, body { margin: 0; height: 100%; overflow: hidden; background: #7ec8e3; }
    canvas { display: block; }
  </style>
</head>
<body>
<script src="https://cdn.jsdelivr.net/npm/three@0.134.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.134.0/examples/js/controls/OrbitControls.js"></script>
<script>
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x7ec8e3);
scene.fog = new THREE.Fog(0x7ec8e3, 60, 140);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);
camera.position.set(38, 26, 46);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
document.body.appendChild(renderer.domElement);

const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(0, 6, 0);
controls.enableDamping = true;
controls.maxDistance = 150;
controls.minDistance = 5;

// lights
scene.add(new THREE.HemisphereLight(0xbfe8ff, 0x334455, 0.9));
const sun = new THREE.DirectionalLight(0xfff2df, 1.0);
sun.position.set(60, 90, 30);
scene.add(sun);

// voxel helper: adds a cube centered at (x,y,z)
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
function vox(x, y, z, color) {
  const m = new THREE.Mesh(boxGeo, new THREE.MeshLambertMaterial({ color }));
  m.position.set(x, y, z);
  scene.add(m);
  return m;
}

// ---- Water (single big block + surface cubes) ----
const deepSea = new THREE.Mesh(new THREE.BoxGeometry(70, 8, 70),
  new THREE.MeshLambertMaterial({ color: 0x1b4a8a }));
deepSea.position.set(0, -4, 0);
scene.add(deepSea);

for (let gx = -30; gx <= 30; gx += 2)
  for (let gz = -30; gz <= 30; gz += 2)
    vox(gx, 0, gz, 0x3aa7d9); // surface tiles

// ---- Harbor: land plateau ----
for (let lx = -30; lx <= -8; lx++)
  for (let lz = -10; lz <= 10; lz++)
    vox(lx, 1, lz, 0x6b8f2a); // grass/land surface

// ---- Warehouse buildings ----
function building(x0, x1, z0, z1, roofColor) {
  for (let bx = x0; bx <= x1; bx++)
    for (let bz = z0; bz <= z1; bz++)
      for (let by = 2; by <= 6; by++)
        vox(bx, by, bz, 0xd7b67a); // walls
  // roof
  for (let rx = x0; rx <= x1; rx++)
    for (let rz = z0; rz <= z1; rz++)
      vox(rx, 7, rz, roofColor);
}
building(-28, -22, -6, -2, 0xc23b3b);
building(-18, -12, -6, -2, 0x5a7d9a);
building(-10, -8, 2, 6, 0x8a6d3b);

// ---- Wooden pier/dock ----
for (let px = -24; px <= 6; px++)
  for (let pz = 0; pz <= 2; pz++)
    vox(px, 2, pz, 0x8b6a3e); // planks
// pier posts
for (let px = -24; px <= 6; px += 4)
  for (let pz = 0; pz <= 2; pz++)
    for (let py = 0; py <= 1; py++)
      vox(px, py, pz, 0x6d4a2e);

// ---- Crates & barrels on the dock ----
vox(-20, 3, 1, 0xa87b4a); // crate
vox(-18, 3, 1, 0x9a6b3a);
vox(-12, 3, 0, 0xb08a5a);
vox(-6, 3, 1, 0x7d5a3a);
vox(2, 3, 1, 0xa87b4a);

// ---- Sailing ship (moored alongside the pier) ----
// hull base + sides, ship centered along x=0, beam at z=3..7
for (let sx = -8; sx <= 8; sx++)
  for (let sz = 3; sz <= 7; sz++)
    vox(sx, 1, sz, 0x7d5a3a);          // hull floor/keel
for (let sx = -8; sx <= 8; sx++) {
  vox(sx, 2, 3, 0x6d4a2e);             // port side wall
  vox(sx, 2, 7, 0x6d4a2e);             // starboard side wall
  vox(sx, 3, 3, 0x6d4a2e);
  vox(sx, 3, 7, 0x6d4a2e);
}
// deck planks
for (let sx = -8; sx <= 8; sx++)
  for (let sz = 4; sz <= 6; sz++)
    vox(sx, 4, sz, 0x9a7b4e);

// stern cabin (quarter deck)
for (let cx = -8; cx <= -4; cx++)
  for (let cz = 4; cz <= 6; cz++)
    for (let cy = 5; cy <= 7; cy++)
      vox(cx, cy, cz, 0x8a6d3b);
// cabin roof
for (let rx = -8; rx <= -4; rx++)
  for (let rz = 4; rz <= 6; rz++)
    vox(rx, 8, rz, 0x5a3b2e);

// masts
for (let my = 4; my <= 12; my++) vox(0, my, 5, 0x5d4a2e); // main mast
for (let fy = 4; fy <= 10; fy++) vox(4, fy, 5, 0x5d4a2e); // fore mast

// yardarms
for (let ya = 3; ya <= 7; ya++) {
  vox(0, 8, ya, 0x5d4a2e);             // main yardarm
  vox(4, 8, ya, 0x5d4a2e);             // fore yardarm
}

// sails (white panels hung from the yardarms)
for (let mx = -2; mx <= 2; mx++)
  for (let msy = 6; msy <= 9; msy++)
    vox(mx, msy, 5, 0xf2ede3);         // main sail
for (let fx = 2; fx <= 6; fx++)
  for (let fsy = 6; fsy <= 8; fsy++)
    vox(fx, fsy, 5, 0xf2ede3);         // fore sail

// bowsprit extending from the bow
for (let bsx = 9; bsx <= 13; bsx++)
  vox(bsx, 4, 5, 0x5d4a2e);

// pennant flags at mast tops
vox(0, 12, 5, 0xd23b3b);
vox(1, 12, 5, 0xffffff);
vox(-1, 12, 5, 0xd23b3b);

// cargo crates on deck
vox(-3, 5, 4, 0xa87b4a);
vox(-3, 5, 6, 0x9a6b3a);
vox(-2, 5, 5, 0xb08a5a);
vox(3, 5, 5, 0x7d5a3a);

// ---- Buoy floating near the harbor ----
vox(-2, 1, 12, 0xd23b3b); // buoy marker
vox(-2, 2, 12, 0xffffff);

// ---- Seagull (simple voxel bird) ----
const gull = new THREE.Group();
const body = new THREE.Mesh(new THREE.BoxGeometry(1, 0.5, 1),
  new THREE.MeshLambertMaterial({ color: 0xffffff }));
const head = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 0.5),
  new THREE.MeshLambertMaterial({ color: 0xf2f2f2 }));
head.position.set(0.5, 0.3, 0);
const beak = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.2, 0.2),
  new THREE.MeshLambertMaterial({ color: 0xffa500 }));
beak.position.set(1, 0.3, 0);
const wingL = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.2, 0.3),
  new THREE.MeshLambertMaterial({ color: 0xe8e8e8 }));
wingL.position.set(-0.6, 0.2, 0);
const wingR = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.2, 0.3),
  new THREE.MeshLambertMaterial({ color: 0xe8e8e8 }));
wingR.position.set(0.6, 0.2, 0);
gull.add(body, head, beak, wingL, wingR);
gull.position.set(6, 9, 8);
scene.add(gull);

// animation loop: orbit + gentle gull circling
function animate() {
  requestAnimationFrame(animate);
  const t = performance.now() * 0.001;
  // gull circles over the harbor
  const gx = 6 + Math.cos(t * 0.5) * 12;
  const gz = 8 + Math.sin(t * 0.5) * 12;
  gull.position.set(gx, 9 + Math.sin(t * 0.5) * 2, gz);
  wingL.rotation.z = Math.sin(t * 3) * 0.3;
  wingR.rotation.z = -Math.sin(t * 3) * 0.3;
  controls.update();
  renderer.render(scene, camera);
}
animate();

window.addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**How it works:**
- Every element (water, land, buildings, pier, ship, sails, crates) is built from 1-unit cubes via the `vox()` helper — pure Minecraft-style voxel art.
- **The ship** is a two-masted sailing vessel moored alongside the pier: hull, deck, stern cabin, main/fore masts with yardarms, white voxel sails, bowsprit, and pennant flags.
- **The harbor** has a grass plateau, three warehouses with colored roofs, a wooden dock with posts, cargo crates, and a buoy out in the water.
- **Mouse controls**: click-drag to orbit, scroll to zoom (OrbitControls with damping). The camera starts looking down at the ship from the harbor side.
- A small voxel seagull circles over the harbor with flapping wings for a bit of life.

Just open the file in Chrome and drag with the mouse to explore the scene.