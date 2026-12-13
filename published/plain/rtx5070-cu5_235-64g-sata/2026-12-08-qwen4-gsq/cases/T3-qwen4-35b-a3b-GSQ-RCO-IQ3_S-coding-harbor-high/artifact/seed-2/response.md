Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open in Chrome — no build step needed.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — Sailing Ship Calling</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #87ceeb; }
  #info {
    position: fixed; top: 10px; left: 10px; z-index: 10;
    color: #fff; font-family: sans-serif; font-size: 13px;
    background: rgba(0,0,0,0.45); padding: 8px 12px; border-radius: 8px;
    pointer-events: none;
  }
</style>
</head>
<body>
<div id="info">🚢 Voxel Harbor — <b>drag</b> to orbit, <b>scroll</b> to zoom, <b>right-drag</b> to pan</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
// ---------- Basic setup ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x9fd4ef, 90, 220);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 500);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

// ---------- Lights ----------
scene.add(new THREE.AmbientLight(0xffffff, 0.55));
const sun = new THREE.DirectionalLight(0xfff2cc, 0.9);
sun.position.set(60, 80, -40);
scene.add(sun);

// ---------- Voxel helpers ----------
const matCache = {};
function mat(c) {
  if (!matCache[c]) matCache[c] = new THREE.MeshLambertMaterial({ color: c });
  return matCache[c];
}
function box(x, y, z, w, h, d, c, parent) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(c));
  m.position.set(x, y, z);
  (parent || scene).add(m);
  return m;
}
function stickBetween(a, b, thick, c, parent) { // thin beam between two points
  const dir = new THREE.Vector3().subVectors(b, a);
  const m = new THREE.Mesh(new THREE.BoxGeometry(thick, thick, dir.length()), mat(c));
  m.position.copy(a).add(b).multiplyScalar(0.5);
  m.lookAt(b);
  (parent || scene).add(m);
  return m;
}

// ---------- Sea ----------
box(0, -1.0, 0, 200, 2, 200, '#1668b0');               // water body (top at y=0)
const sparkles = [];
for (let i = 0; i < 60; i++) {
  const s = box((Math.random()-0.5)*140, 0.08, (Math.random()-0.5)*140,
                1.4, 0.15, 0.6, '#7cc4f0');
  s.userData.phase = Math.random() * Math.PI * 2;
  sparkles.push(s);
}

// ---------- Shore ----------
box(0, 0.4, 45, 200, 2, 66, '#4a8f3f');                // grassy land, z >= 12
box(0, 0.55, 13.5, 200, 2.2, 5, '#dcc48a');            // sandy beach edge
box(0, 0.3, 11.6, 200, 1.6, 1.2, '#8a7a55');           // sea wall

// ---------- Pier ----------
const pier = new THREE.Group(); scene.add(pier);
for (let z = 16; z >= -8; z -= 2) box(-10, 1.3, z, 12, 0.45, 1.7, '#8a5a2b', pier);
for (let z = 16; z >= -8; z -= 4) {
  box(-15.5, -0.3, z, 1, 3.4, 1, '#5c3b1c', pier);
  box(-4.5,  -0.3, z, 1, 3.4, 1, '#5c3b1c', pier);
}
box(-10, 1.8, -8.5, 12, 0.6, 0.6, '#6e4520', pier);    // end rail
// Bollards
for (const z of [10, 2, -4]) box(-4.5, 2.0, z, 0.9, 1.0, 0.9, '#333', pier);

// ---------- Lighthouse on rocks ----------
const lh = new THREE.Group(); lh.position.set(-22, 0, -4); scene.add(lh);
box(0, -0.2, 0, 9, 3, 9, '#6f6f6f', lh);
box(1, -0.2, 3, 5, 2.4, 5, '#7d7d7d', lh);
for (let i = 0; i < 8; i++) {
  const w = 4.4 - i * 0.35;
  box(0, 2.2 + i * 1.5, 0, w, 1.5, w, i % 2 ? '#c0392b' : '#f5f5f5', lh);
}
box(0, 13.9, 0, 3.4, 1.6, 3.4, '#2c3e50', lh);
const lamp = box(0, 13.9, 0, 2.6, 1.1, 2.6, '#ffe066', lh);
lamp.material = new THREE.MeshLambertMaterial({ color: 0xffe066, emissive: 0xffb300 });
box(0, 15.1, 0, 2.2, 0.8, 2.2, '#c0392b', lh);
const lhLight = new THREE.PointLight(0xffcc55, 0.8, 40);
lhLight.position.set(-22, 14, -4); scene.add(lhLight);

// ---------- Buildings ----------
function house(x, z, w, d, wallH, wallC, roofC) {
  const g = new THREE.Group(); g.position.set(x, 1.4, z); scene.add(g);
  box(0, wallH/2, 0, w, wallH, d, wallC, g);
  box(0, 1.3, d/2 + 0.08, 2.2, 2.6, 0.2, '#5a3a1a', g);           // door
  for (const wx of [-w/3, w/3])
    box(wx, wallH*0.62, d/2 + 0.08, 1.5, 1.5, 0.2, '#bfe3ff', g); // windows
  const steps = Math.max(3, Math.round(d/1.6));
  for (let i = 0; i < steps; i++) {
    const zh = d/2 + 0.3 - (i+0.5) * ((d/2+0.3)/(steps/2));
    box(0, wallH + 0.4 + i*0.8, 0, w + 0.6, 0.85, Math.max(0.5, zh*2), roofC, g);
  }
  return g;
}
house(-2,  24, 13, 9, 6, '#c94f3d', '#7d1f1f');   // big warehouse
house( 16, 27, 10, 8, 5, '#e8e2d0', '#444a52');   // second warehouse
house( 30, 22,  8, 7, 5, '#f0ead6', '#2f5d8a');   // captain's house

// Warehouse crates & barrels on the quay
for (const [x, z, s] of [[-16, 20, 1.6], [-14, 22, 1.6], [-15.5, 21.6, 1.4],
                         [8, 18, 1.6], [9.5, 18.3, 1.3], [24, 16, 1.5]]) {
  box(x, 1.4 + s/2, z, s, s, s, '#9a6b34');
}
for (const [x, z] of [[-17.5, 18], [11, 18], [12.3, 18.5]]) {
  box(x, 2.1, z, 1.1, 1.4, 1.1, '#6e4520');
  box(x, 2.5, z, 1.25, 0.2, 1.25, '#3d3d3d');
}

// ---------- Pier crane ----------
const crane = new THREE.Group(); crane.position.set(-14.5, 1.5, 6); scene.add(crane);
box(0, 2, 0, 1.2, 4, 1.2, '#7a4a22', crane);
box(0, 4.3, 0, 1.6, 0.8, 1.6, '#5c3b1c', crane);
stickBetween(new THREE.Vector3(0, 4.4, 0), new THREE.Vector3(9, 9, -3), 0.5, '#8a5a2b', crane);
stickBetween(new THREE.Vector3(9, 9, -3), new THREE.Vector3(9, 4, -3), 0.15, '#222', crane);
box(9, 3.2, -3, 1.5, 1.5, 1.5, '#9a6b34', crane); // crate being loaded

// ---------- Sailing ship ----------
const ship = new THREE.Group();
ship.position.set(9, 0, 2);
ship.rotation.y = -0.06;
scene.add(ship);

const HULL = '#4a2f17', TRIM = '#a02c2c', DECK = '#c8a15e', SAIL = '#f2ecdc';
// Stepped hull layers (bow points toward +x)
const hullLayers = [
  { y: 0.6, x0: -8,   x1: 8,   w: 2.6, c: HULL },
  { y: 1.7, x0: -10,  x1: 10,  w: 4.6, c: HULL },
  { y: 2.8, x0: -11,  x1: 11,  w: 6.0, c: HULL },
  { y: 3.9, x0: -12,  x1: 12,  w: 7.0, c: HULL },
];
for (const L of hullLayers) {
  box((L.x0+L.x1)/2, L.y, 0, L.x1-L.x0+1, 1.05, L.w, L.c, ship);
}
box(0, 4.55, 0, 25, 0.5, 7.3, TRIM, ship);            // red trim stripe
box(0.5, 4.95, 0, 22, 0.35, 6.0, DECK, ship);         // deck

// Stern castle with windows
box(-9.5, 5.9, 0, 6, 1.6, 6.4, HULL, ship);
box(-9.5, 7.0, 0, 5, 1.0, 5.6, HULL, ship);
for (const wx of [-11, -9.5, -8])
  box(wx, 6.0, 3.25, 0.9, 0.9, 0.15, '#ffd97a', ship);
box(-12.2, 6.5, 0, 0.6, 3.2, 4.5, TRIM, ship);        // transom

// Bowsprit + stem
stickBetween(new THREE.Vector3(12, 4.6, 0), new THREE.Vector3(19, 8.5, 0), 0.55, '#6e4520', ship);
stickBetween(new THREE.Vector3(12, 0.4, 0), new THREE.Vector3(14.5, 4.8, 0), 0.7, HULL, ship);

// Masts, yards, sails, flags
function mast(mx, h, sailW) {
  box(mx, 5 + h/2, 0, 0.7, h, 0.7, '#6e4520', ship);
  const heights = [8.5, 13, 17];
  heights.forEach((hy, i) => {
    if (hy > h + 4.5) return;
    const sw = sailW * (1 - i * 0.22);
    box(mx, hy, 0, 0.35, 0.35, sw + 1, '#5c3b1c', ship);        // yard
    box(mx, hy - sw*0.32, 0, 0.45, sw * 0.6, sw, SAIL, ship);   // sail panel
  });
  box(mx, 5 + h + 0.7, 0, 1.6, 0.9, 0.15, TRIM, ship);          // flag
  return 5 + h;
}
const topFore = mast(6, 13, 9);
const topMain = mast(-2, 15, 10);
mast(-8.5, 8, 5.5); // mizzen

// Rigging
stickBetween(new THREE.Vector3(19, 8.5, 0), new THREE.Vector3(6, topFore + 0.3, 0), 0.12, '#222', ship);
stickBetween(new THREE.Vector3(6, topFore + 0.3, 0), new THREE.Vector3(-2, topMain + 0.3, 0), 0.12, '#222', ship);
stickBetween(new THREE.Vector3(-2, topMain + 0.3, 0), new THREE.Vector3(-8.5, 13.3, 0), 0.12, '#222', ship);
stickBetween(new THREE.Vector3(6, 12, 3.2), new THREE.Vector3(6, 8, 0.4), 0.1, '#222', ship);
stickBetween(new THREE.Vector3(6, 12, -3.2), new THREE.Vector3(6, 8, -0.4), 0.1, '#222', ship);

// Buoy out front
box(24, 0.4, -8, 1.2, 1.2, 1.2, '#e67e22');
box(24, 1.3, -8, 0.5, 0.8, 0.5, '#c0392b');

// ---------- Sun & clouds ----------
const sunBox = box(70, 60, -70, 9, 9, 1, '#fff176');
sunBox.material = new THREE.MeshLambertMaterial({ color: 0xfff176, emissive: 0xffe14d });
const clouds = [];
function cloud(cx, cy, cz, s) {
  const g = new THREE.Group(); g.position.set(cx, cy, cz);
  box(0, 0, 0, 7*s, 2*s, 4*s, '#ffffff', g);
  box(2.5*s, 0.9*s, 0.5*s, 4*s, 1.6*s, 3*s, '#ffffff', g);
  box(-2.5*s, 0.6*s, -0.4*s, 3.5*s, 1.4*s, 2.5*s, '#f4f4f4', g);
  g.userData.speed = 0.4 + Math.random() * 0.5;
  scene.add(g); clouds.push(g);
}
cloud(-40, 32, -30, 1.4); cloud(10, 38, -55, 1.8);
cloud(45, 30, 15, 1.2);   cloud(-25, 36, 40, 1.5);

// ---------- Mouse orbit controls ----------
let theta = 0.85, phi = 1.12, radius = 72;
const target = new THREE.Vector3(0, 4, 6);
let dragging = false, panning = false, lastX = 0, lastY = 0;

function updateCamera() {
  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.sin(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.cos(theta)
  );
  camera.lookAt(target);
}
updateCamera();

renderer.domElement.addEventListener('mousedown', e => {
  dragging = e.button === 0; panning = e.button === 2;
  lastX = e.clientX; lastY = e.clientY;
});
addEventListener('mouseup', () => { dragging = panning = false; });
addEventListener('mousemove', e => {
  const dx = e.clientX - lastX, dy = e.clientY - lastY;
  lastX = e.clientX; lastY = e.clientY;
  if (dragging) {
    theta -= dx * 0.005;
    phi = Math.min(1.45, Math.max(0.25, phi - dy * 0.005));
  } else if (panning) {
    const right = new THREE.Vector3().setFromMatrixColumn(camera.matrix, 0);
    const up = new THREE.Vector3().setFromMatrixColumn(camera.matrix, 1);
    const k = radius * 0.0016;
    target.addScaledVector(right, -dx * k).addScaledVector(up, dy * k);
  }
});
addEventListener('wheel', e => {
  radius = Math.min(160, Math.max(18, radius * (1 + e.deltaY * 0.001)));
}, { passive: true });
addEventListener('contextmenu', e => e.preventDefault());
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

// ---------- Animation ----------
function animate() {
  requestAnimationFrame(animate);
  const t = performance.now() * 0.001;

  // Ship gently bobbing at anchor
  ship.position.y = Math.sin(t * 1.1) * 0.18;
  ship.rotation.z = Math.sin(t * 0.9) * 0.025;
  ship.rotation.x = Math.sin(t * 0.7 + 1.3) * 0.018;

  // Water sparkle
  for (const s of sparkles) s.position.y = 0.08 + Math.sin(t * 1.5 + s.userData.phase) * 0.1;

  // Drifting clouds
  for (const c of clouds) {
    c.position.x += c.userData.speed * 0.02;
    if (c.position.x > 100) c.position.x = -100;
  }

  // Lighthouse lamp pulse
  lhLight.intensity = 0.6 + Math.sin(t * 2) * 0.35;

  updateCamera();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

**What's in the scene:**
- A **two-mastered sailing ship** with a stepped voxel hull, red trim stripe, stern castle with lit windows, bowsprit, three-tiered sails, rigging lines, and flags — gently bobbing at anchor
- A **wooden pier** with pilings, bollards, and a working **davit crane** mid-load with a suspended crate
- A **striped lighthouse** on rocky islets with a pulsing warm lamp
- **Warehouses and the captain's house** with stepped voxel gable roofs, doors, windows, crates, and barrels
- **Animated water sparkle**, drifting clouds, sun, sandy shore, and a sea wall

**Controls:** left-drag to orbit, scroll to zoom, right-drag to pan. Only dependency is Three.js from a CDN, so it renders immediately on open.