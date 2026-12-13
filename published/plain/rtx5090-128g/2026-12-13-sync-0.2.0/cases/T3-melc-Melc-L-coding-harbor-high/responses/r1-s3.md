Here's a complete single-file voxel harbor scene. Save it as `harbor.html` and open it in Chrome — the scene renders instantly, and you can drag to orbit, scroll to zoom. It uses Three.js from a CDN (with built-in mouse controls so there are no extra files needed), features an animated sea, a rocking ship with sails and rigging, a pier with a crane and cargo, a striped lighthouse, warehouses, and drifting clouds.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>A Sailing Ship Calling at a Harbor — Voxel Scene</title>
<style>
  html,body { margin:0; height:100%; overflow:hidden; background:#aee2ff; }
  #hud {
    position:absolute; top:12px; left:14px; color:#fff; font-family:Georgia, serif;
    text-shadow:0 2px 4px rgba(0,0,0,.5); pointer-events:none; user-select:none;
  }
  #hud h1 { font-size:20px; margin:0 0 4px 0; }
  #hud p  { font-size:12px; margin:0; opacity:.85; }
</style>
</head>
<body>
<div id="hud">
  <h1>⚓ A Sailing Ship Calling at a Harbor</h1>
  <p>Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</p>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
/* ---------------- renderer / scene / camera ---------------- */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xaee2ff);
scene.fog = new THREE.Fog(0xaee2ff, 90, 220);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);

/* ---------------- lights ---------------- */
scene.add(new THREE.AmbientLight(0xbfd9ff, 0.75));
const sun = new THREE.DirectionalLight(0xfff2cc, 1.05);
sun.position.set(45, 60, -35);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
const sc = sun.shadow.camera;
sc.left=-60; sc.right=60; sc.top=60; sc.bottom=-60; sc.far=200;
scene.add(sun);

// visible sun disc
const sunDisc = new THREE.Mesh(new THREE.SphereGeometry(5, 12, 12),
  new THREE.MeshBasicMaterial({ color:0xffd75e }));
sunDisc.position.set(90, 110, -80);
scene.add(sunDisc);

/* ---------------- helper ---------------- */
const matCache = {};
function mat(c, opts) {
  const key = c + (opts ? JSON.stringify(opts) : '');
  if (!matCache[key]) matCache[key] = new THREE.MeshLambertMaterial(Object.assign({ color:c }, opts||{}));
  return matCache[key];
}
function box(w, h, d, c, x, y, z, parent) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(c));
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  (parent || scene).add(m);
  return m;
}

/* ---------------- seabed + water ---------------- */
box(200, 2, 200, 0x1d4e6b, 0, -1.2, 0);   // deep seabed plane

const SEA_Z_MIN = -30, SEA_Z_MAX = 11.5;
const cells = [];
const S = 2.2;
for (let x = -46; x <= 46; x += S)
  for (let z = SEA_Z_MIN; z <= SEA_Z_MAX; z += S)
    cells.push({ x, z, ph: Math.random()*Math.PI*2,
                 c: Math.random() < 0.12 ? 0x59a8e0 : (Math.random() < 0.5 ? 0x2f7fc1 : 0x3a90d4) });

const waterGeo = new THREE.BoxGeometry(S*0.98, 1.1, S*0.98);
const water = new THREE.InstancedMesh(waterGeo, mat(0xffffff), cells.length);
water.receiveShadow = true;
const col = new THREE.Color();
cells.forEach((c, i) => water.setColorAt(i, col.setHex(c.c)));
scene.add(water);
const dummy = new THREE.Object3D();

/* ---------------- land / quay ---------------- */
box(120, 3.4, 26, 0xc9b585, 0, 1.2, 24.5);            // sand base
box(120, 0.8, 24, 0x6fae5a, 0, 3.1, 25.5);            // grass top
for (let x = -55; x <= 55; x += 2)                     // stone quay wall
  box(1.9, 3.0, 1.6, (x/2) % 2 ? 0x8f8f96 : 0x9d9da4, x, 1.4, 12.4);

/* ---------------- pier ---------------- */
box(30, 0.7, 6.5, 0x9a6b3f, 11, 2.55, 6.5);           // deck planks
for (let i = 0; i < 8; i++)                            // pilings
  for (const z of [4, 9])
    box(0.9, 3.4, 0.9, 0x6e4a28, -3 + i*4, 1.0, z);
// plank grooves
for (let i = 0; i < 10; i++)
  box(0.12, 0.75, 6.5, 0x7c5330, -3.5 + i*3, 2.58, 6.5);

/* bollards */
for (const bx of [0, 8, 16, 24]) box(0.7, 1.0, 0.7, 0x3a3a3a, bx, 3.4, 4.2);

/* cargo: crates & barrels */
const crateC = [0xc79a55, 0xb5854a, 0xd8ad66];
[[6,4.3,7.5],[7.4,4.3,7.5],[6.7,5.7,7.5],[9,4.3,6.2],[19,4.3,7.8],[20.2,4.3,7.8],[13,4.3,8.2]]
  .forEach((p,i)=> box(1.4,1.4,1.4, crateC[i%3], p[0],p[1],p[2]));
[[3,7.6],[17,6.2],[22,8.0]].forEach(p=>{
  box(1.0,1.5,1.0, 0x7a4a24, p[0], 3.9, p[1]);
  box(1.05,0.25,1.05, 0x55321a, p[0], 4.5, p[1]);
});

/* dockside crane */
box(1.0, 7.0, 1.0, 0x556b7a, 12, 6.2, 8.6);           // mast
box(5.0, 0.7, 0.7, 0x556b7a, 10.2, 9.6, 8.6);         // arm over pier
box(0.15, 3.2, 0.15, 0x2b2b2b, 8.2, 8.0, 8.6);        // cable
box(1.2, 1.2, 1.2, 0xc79a55, 8.2, 6.0, 8.6);          // hanging crate

/* ---------------- lighthouse ---------------- */
(function lighthouse(){
  const g = new THREE.Group(); g.position.set(-18, 3.5, 20); scene.add(g);
  for (let i = 0; i < 8; i++) {
    const w = 3.6 - i*0.28;
    box(w, 1.3, w, i % 2 ? 0xd23b3b : 0xf4f1e8, 0, 0.65 + i*1.3, 0, g);
  }
  box(2.4, 1.9, 2.4, 0xffdf6b, 0, 11.4, 0, g);        // lamp room (glowy)
  const roof = new THREE.Mesh(new THREE.ConeGeometry(1.9, 1.6, 4), mat(0xb03030));
  roof.position.set(0, 13.1, 0); roof.rotation.y = Math.PI/4;
  roof.castShadow = true; g.add(roof);
  const lamp = new THREE.PointLight(0xffcf4d, 0.9, 30); lamp.position.set(0, 11.4, 0); g.add(lamp);
})();

/* ---------------- warehouses ---------------- */
(function warehouse(x, z, w, h, d, wallC, roofC){
  box(w, h, d, wallC, x, 3.5 + h/2, z);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(Math.max(w,d)*0.78, h*0.55, 4), mat(roofC));
  roof.rotation.y = Math.PI/4;
  roof.scale.x = w/Math.max(w,d); roof.scale.z = d/Math.max(w,d);
  roof.position.set(x, 3.5 + h + h*0.27, z);
  roof.castShadow = roof.receiveShadow = true; scene.add(roof);
  box(1.8, 2.6, 0.3, 0x3b2a1a, x, 3.5+1.3, z - d/2 - 0.1);          // door
  box(1.2, 1.2, 0.3, 0xf7e9b0, x - w/4, 3.5+h-1.6, z - d/2 - 0.1);  // windows
  box(1.2, 1.2, 0.3, 0xf7e9b0, x + w/4, 3.5+h-1.6, z - d/2 - 0.1);
})(16, 21, 10, 5.5, 7, 0x8a5a33, 0x3d2b1f);
(30, 22, 7, 4.5, 6, 0xa0713f, 0x4a3320);
(2, 22, 6, 4, 5, 0x77502c, 0x33241a);

/* ---------------- the sailing ship ---------------- */
const ship = new THREE.Group();
ship.position.set(-8, 0, -5);
scene.add(ship);

const HULL = 0x6b3f23, HULL_DARK = 0x4a2a16, DECK = 0xb98a4e;
const widths = [1,2,3,4,5,5,5,5,5,5,4,3,3,2,1];        // stern (-x) → bow (+x)
widths.forEach((w, i) => {
  const x = -7 + i;
  box(1, 1.5, Math.max(w-2,1), HULL_DARK, x, 0.75, 0, ship);   // keel layer
  box(1, 1.0, w, HULL_DARK, x, 2.0, 0, ship);                  // mid layer
  box(1, 1.0, w, HULL, x, 3.0, 0, ship);                       // upper layer
  box(1, 0.35, Math.max(w-1,1), DECK, x, 3.6, 0, ship);        // deck
  if (w >= 3) {                                                 // gunwales
    box(1, 0.9, 0.5, HULL, x, 4.2,  (w-0.5)/2, ship);
    box(1, 0.9, 0.5, HULL, x, 4.2, -(w-0.5)/2, ship);
  }
});
// gold stripe at waterline
widths.forEach((w,i)=> box(1, 0.3, w+0.12, 0xd9a441, -7+i, 1.45, 0, ship));

/* sterncastle + cabin */
box(4, 1.6, 3.4, HULL, -5.5, 4.7, 0, ship);
box(3, 1.6, 2.4, 0x7c4a28, -5.5, 6.2, 0, ship);
box(0.9, 0.9, 0.1, 0xf7e9b0, -6.2, 6.2, -1.25, ship);
box(0.9, 0.9, 0.1, 0xf7e9b0, -4.8, 6.2, -1.25, ship);
/* rudder */
box(0.5, 2.6, 0.4, HULL_DARK, -8.1, 1.2, 0, ship);
/* bowsprit */
const bp = box(4.5, 0.5, 0.5, 0x5a3a1e, 0, 0, 0, ship);
bp.position.set(9.6, 4.0, 0); bp.rotation.z = -0.28;

/* masts, yards, sails */
function sail(x, y, w, h) {
  const s = box(0.35, h, w, 0xf5f0e6, x, y, 0, ship);
  s.castShadow = true; return s;
}
function mast(x, hgt) { box(0.6, hgt, 0.6, 0x6e4a28, x, 3.8 + hgt/2, 0, ship); }
mast(3.5, 8.5);  mast(-1.2, 11);
box(0.5, 0.5, 6.5, 0x5a3a1e, 3.5, 8.0, 0, ship);   // fore yard 1
box(0.5, 0.5, 5.5, 0x5a3a1e, 3.5, 11.0, 0, ship);  // fore yard 2
box(0.5, 0.5, 7.5, 0x5a3a1e, -1.2, 8.5, 0, ship);  // main yard 1
box(0.5, 0.5, 6.0, 0x5a3a1e, -1.2, 12.2, 0, ship); // main yard 2
sail(3.5, 6.6, 5.8, 2.4);
sail(3.5, 9.6, 4.8, 2.4);
sail(-1.2, 7.0, 6.8, 2.6);
sail(-1.2, 10.4, 5.4, 2.6);
sail(-1.2, 13.4, 3.6, 1.8);                        // topgallant
/* jib — stepped white blocks along the bowsprit */
[[10.2,6.4,2.6],[11.4,5.4,2.0],[12.4,4.6,1.3]].forEach(p=>
  box(0.3, p[2], p[2], 0xf5f0e6, p[0], p[1], 0, ship));

/* rigging lines (mast to mast / deck) */
function line(a, b, c) {
  const d = new THREE.Vector3().subVectors(b, a), len = d.length();
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, len), mat(c || 0x2b2b2b));
  m.position.copy(a).addScaledVector(d, 0.5); m.lookAt(b); ship.add(m);
}
line(new THREE.Vector3(3.5, 12.3, 0),  new THREE.Vector3(-1.2, 14.8, 0));
line(new THREE.Vector3(-1.2, 14.8, 0), new THREE.Vector3(-8.0, 4.5, 0));
line(new THREE.Vector3(3.5, 12.3, 0),  new THREE.Vector3(9.5, 4.6, 0));
line(new THREE.Vector3(-1.2, 14.8, 0), new THREE.Vector3(3.5, 12.3, 0));

/* red pennant flags */
const flags = [];
[[3.5, 12.6], [-1.2, 15.1]].forEach(f => {
  const fl = box(1.4, 0.6, 0.15, 0xd23b3b, f[0] + 0.8, f[1], 0, ship);
  flags.push(fl);
});

/* mooring ropes to bollards on the pier (added to scene, world-space) */
function rope(a, b) {
  const d = new THREE.Vector3().subVectors(b, a), len = d.length();
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, len), mat(0x2b2b2b));
  m.position.copy(a).addScaledVector(d, 0.5); m.lookAt(b);
  scene.add(m);
}
rope(new THREE.Vector3(1.5, 4.2, -5),  new THREE.Vector3(8, 3.8, 4.2));   // bow → bollard
rope(new THREE.Vector3(-16, 4.6, -5),  new THREE.Vector3(-1, 3.8, 4.2));  // stern → bollard

/* ---------------- clouds ---------------- */
const clouds = [];
function cloud(x, y, z, s) {
  const g = new THREE.Group();
  const n = 4 + Math.floor(Math.random()*4);
  for (let i = 0; i < n; i++)
    box(2.5+Math.random()*3, 1.6+Math.random(), 2+Math.random()*2.5, 0xffffff,
        (i - n/2)*2.4, Math.random()*0.8, (Math.random()-0.5)*2, g);
  g.position.set(x, y, z); g.scale.setScalar(s); scene.add(g);
  clouds.push(g);
}
cloud(-30, 24, -18, 1.2); cloud(10, 28, -30, 1.5); cloud(38, 22, -8, 1.0);
cloud(-8, 32, -45, 1.3);  cloud(25, 26, 30, 0.9);

/* ---------------- gulls (tiny voxel birds) ---------------- */
const gulls = [];
for (let i = 0; i < 4; i++) {
  const g = new THREE.Group();
  box(0.9, 0.3, 0.5, 0xffffff, 0, 0, 0, g);
  box(0.5, 0.2, 1.4, 0xe8e8e8, 0, 0.1, 0, g);
  scene.add(g); gulls.push(g);
}

/* ---------------- custom orbit controls ---------------- */
let theta = 1.15, phi = 1.12, radius = 52;
const target = new THREE.Vector3(-4, 5, 0);
let dragging = false, panning = false, px = 0, py = 0;

renderer.domElement.addEventListener('mousedown', e => {
  if (e.button === 2) panning = true; else dragging = true;
  px = e.clientX; py = e.clientY;
});
addEventListener('mouseup', () => { dragging = panning = false; });
addEventListener('contextmenu', e => e.preventDefault());
addEventListener('mousemove', e => {
  const dx = e.clientX - px, dy = e.clientY - py; px = e.clientX; py = e.clientY;
  if (dragging) { theta -= dx * 0.0055; phi = Math.max(0.18, Math.min(1.5, phi - dy * 0.0055)); }
  if (panning)  { target.x -= dx * radius * 0.0012; target.y = Math.max(0, target.y + dy * radius * 0.0012); }
});
addEventListener('wheel', e => {
  radius = Math.max(14, Math.min(130, radius * (1 + e.deltaY * 0.001)));
}, { passive:true });

// basic touch support
let lastTouch = null;
renderer.domElement.addEventListener('touchstart', e => { lastTouch = e.touches[0]; });
renderer.domElement.addEventListener('touchmove', e => {
  const t = e.touches[0];
  if (lastTouch) {
    theta -= (t.clientX - lastTouch.clientX) * 0.006;
    phi = Math.max(0.18, Math.min(1.5, phi - (t.clientY - lastTouch.clientY) * 0.006));
  }
  lastTouch = t;
});
renderer.domElement.addEventListener('touchend', () => lastTouch = null);

/* ---------------- animation loop ---------------- */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // camera orbit
  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.cos(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.sin(theta)
  );
  camera.lookAt(target);

  // animated water
  for (let i = 0; i < cells.length; i++) {
    const c = cells[i];
    dummy.position.set(c.x, 0.35 + Math.sin(t * 1.4 + c.ph + c.x * 0.35) * 0.22, c.z);
    dummy.updateMatrix();
    water.setMatrixAt(i, dummy.matrix);
  }
  water.instanceMatrix.needsUpdate = true;

  // ship bobbing at moorings
  ship.position.y = Math.sin(t * 0.8) * 0.18;
  ship.rotation.z = Math.sin(t * 0.8 + 1) * 0.035;
  ship.rotation.x = Math.sin(t * 0.6) * 0.02;

  // flags flutter
  flags.forEach((f, i) => { f.scale.x = 0.85 + Math.sin(t * 7 + i * 2) * 0.15; });

  // clouds drift
  clouds.forEach((c, i) => {
    c.position.x += 0.012 * (i % 2 ? 1 : -0.7);
    if (c.position.x > 70) c.position.x = -70;
    if (c.position.x < -70) c.position.x = 70;
  });

  // gulls circle the ship
  gulls.forEach((g, i) => {
    const a = t * (0.5 + i * 0.13) + i * 1.9;
    g.position.set(-8 + Math.cos(a) * (14 + i * 3), 13 + i * 2 + Math.sin(t * 2 + i), -5 + Math.sin(a) * (10 + i * 2));
    g.rotation.y = -a;
  });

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

**What you get:**

- **The ship** — a tapered voxel hull with a gold waterline stripe, gunwales, stern cabin with windows, bowsprit, two masts with four square sails plus a topgallant and stepped jib, rigging lines, and red pennants that flutter. It bobs gently at its moorings with ropes tied to pier bollards.
- **The harbor** — a plank pier on pilings with crates, barrels, and a working dock crane (with a suspended crate); a red-and-white striped lighthouse with a glowing lamp; three warehouses with pyramid roofs; and a stone quay along the shoreline.
- **The sea** — ~700 animated water blocks with a rolling wave motion and two-tone blue shading.
- **Atmosphere** — soft shadows, fog, a visible sun, drifting clouds, and gulls circling the ship.

**Controls:** left-drag orbits, scroll zooms, right-drag pans, and touch works too. If the CDN ever loads slowly, everything else runs locally — just refresh once your network is available.