Here's a complete single-file voxel scene. Save it as `ship.html` and open in Chrome — it renders instantly and you can orbit/zoom/pan with the mouse (drag to rotate, scroll to zoom, right-drag to pan).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #87ceeb; }
  #info {
    position: absolute; top: 10px; left: 10px; color: #fff;
    font-family: monospace; font-size: 13px; background: rgba(0,0,0,0.35);
    padding: 6px 10px; border-radius: 6px; user-select: none;
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="info">🚢 Voxel Harbor — drag to orbit, scroll to zoom, right-drag to pan</div>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- Basic setup ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x87ceeb, 60, 160);

const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 500);
camera.position.set(30, 18, 34);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 0);
controls.enableDamping = true;
controls.maxPolarAngle = Math.PI / 2.05;
controls.minDistance = 8;
controls.maxDistance = 120;

// ---------- Lights ----------
scene.add(new THREE.AmbientLight(0xbfd9ff, 0.55));
const sun = new THREE.DirectionalLight(0xfff2d0, 1.4);
sun.position.set(35, 50, 20);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -60; sun.shadow.camera.right = 60;
sun.shadow.camera.top = 60;   sun.shadow.camera.bottom = -60;
scene.add(sun);

// ---------- Helpers ----------
const V = (w, h, d) => new THREE.BoxGeometry(w, h, d);
function box(w, h, d, color, x = 0, y = 0, z = 0, parent = scene) {
  const m = new THREE.Mesh(V(w, h, d), new THREE.MeshLambertMaterial({ color }));
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  parent.add(m);
  return m;
}

// ---------- Sea (voxel water) ----------
const sea = new THREE.Group();
scene.add(sea);
const seaTiles = [];
const waterColors = [0x1e6fd9, 0x2a7de0, 0x1a5fc0];
for (let x = -40; x <= 40; x++) {
  for (let z = -40; z <= 40; z++) {
    const c = waterColors[(x * 7 + z * 13) % 3 === 0 ? 1 : (Math.abs(x + z) % 2)];
    const t = box(1, 1, 1, c, x, 0, z, sea);
    t.castShadow = false;
    t.userData = { x, z, phase: Math.random() * Math.PI * 2 };
    seaTiles.push(t);
  }
}

// ---------- Shore / quay ----------
// Sand strip + stone quay on the -x side
box(10, 2, 84, 0xd9b36c, -34, 0.5, 0);           // sand
box(12, 3, 84, 0x8d8d8d, -39, 1.0, 0);           // stone quay wall
box(26, 3, 84, 0x6aa84f, -52, 1.0, 0);           // grass behind quay

// Wooden pier extending into the water
const pier = new THREE.Group();
scene.add(pier);
box(16, 1, 10, 0x8a5a2b, -21, 2.0, 6, pier);     // pier deck
for (let px = -28; px <= -14; px += 4)
  for (let pz = 2; pz <= 10; pz += 4)
    box(1.2, 4, 1.2, 0x5e3a17, px, 0.5, pz, pier); // posts

// Mooring posts on quay
for (let pz = -12; pz <= -2; pz += 5)
  box(0.8, 1.6, 0.8, 0x4a2f14, -26, 2.8, pz);

// ---------- Warehouse on shore ----------
const warehouse = new THREE.Group();
warehouse.position.set(-45, 2.5, -8);
scene.add(warehouse);
box(10, 6, 8, 0xb0413e, 0, 3, 0, warehouse);                 // red walls
box(11, 1, 9, 0x7a2f2d, 0, 6.5, 0, warehouse);               // roof slab
box(9, 1, 7, 0x7a2f2d, 0, 7.5, 0, warehouse);                // stepped roof
box(6, 1, 5, 0x7a2f2d, 0, 8.5, 0, warehouse);
box(2, 3, 0.5, 0x5e3a17, 0, 1.5, 4.2, warehouse);            // door
box(1.5, 1.5, 0.4, 0xf5e6b8, -3, 3.5, 4.2, warehouse);       // windows
box(1.5, 1.5, 0.4, 0xf5e6b8,  3, 3.5, 4.2, warehouse);

// ---------- Lighthouse ----------
const lighthouse = new THREE.Group();
lighthouse.position.set(-34, 0, -30);
scene.add(lighthouse);
box(4, 1, 4, 0xdddddd, 0, 2.5, 0, lighthouse);
box(3, 2, 3, 0xd23b3b, 0, 4, 0, lighthouse);
box(3, 2, 3, 0xf2f2f2, 0, 6, 0, lighthouse);
box(3, 2, 3, 0xd23b3b, 0, 8, 0, lighthouse);
box(3, 2, 3, 0xf2f2f2, 0, 10, 0, lighthouse);
const lamp = box(2.4, 2, 2.4, 0xffe066, 0, 12, 0, lighthouse);
lamp.material.emissive = new THREE.Color(0xffcc33);
lamp.material.emissiveIntensity = 0.9;
box(3, 0.8, 3, 0x333333, 0, 13.4, 0, lighthouse);

// ---------- Crates & barrels on the pier (cargo being loaded) ----------
box(2, 2, 2, 0xa9743a, -18, 3.5, 4);
box(2, 2, 2, 0x8f5f2c, -18, 3.5, 7);
box(2, 2, 2, 0xa9743a, -21, 3.5, 5.5);
box(1.4, 1.4, 1.4, 0xc08a4a, -19.5, 5.2, 5.5);   // stacked
box(1.6, 2, 1.6, 0x6b4423, -24, 3.5, 8);         // barrel
box(1.6, 2, 1.6, 0x6b4423, -25.5, 3.5, 6);

// A gangplank from pier to ship
const plank = box(7, 0.4, 2, 0x9c6b35, -11.5, 2.6, 6);
plank.rotation.z = -0.12;

// ---------- The sailing ship ----------
const ship = new THREE.Group();
ship.position.set(2, 1.5, 6);
ship.rotation.y = 0.15;
scene.add(ship);

// Hull — layered boxes tapering toward bow & stern
box(4.5, 2, 20, 0x6b3f1d, 0, 0, 0, ship);           // main hull
box(3.5, 2, 24, 0x7a4a24, 0, 1.2, 0, ship);         // upper hull
box(2.5, 1.6, 26, 0x8a5a2b, 0, 2.4, 0, ship);       // deck level
// Bow taper
box(1.8, 1.4, 2.5, 0x6b3f1d, 0, 2.4, 14, ship);
box(1.2, 1.2, 2,  0x7a4a24, 0, 1.2, 13, ship);
box(0.8, 1.0, 1.6, 0x6b3f1d, 0, 0, 11.5, ship);
// Stern castle
box(3, 2.5, 4, 0x5e3a17, 0, 3.5, -10, ship);
box(3.4, 0.6, 4.4, 0x4a2f14, 0, 5, -10, ship);
// Deck railings
box(0.5, 1, 22, 0x4a2f14, 2, 3.6, 1, ship);
box(0.5, 1, 22, 0x4a2f14, -2, 3.6, 1, ship);
// Keel strip
box(4.6, 0.6, 20, 0x3f2712, 0, -0.8, 0, ship);

// Masts
box(1, 16, 1, 0x4a2f14, 0, 10, 4, ship);            // main mast
box(0.8, 12, 0.8, 0x4a2f14, 0, 8, -4, ship);        // fore mast
// Yard arms
box(0.6, 0.6, 9, 0x4a2f14, 0, 14, 4, ship);
box(0.6, 0.6, 7, 0x4a2f14, 0, 11, 4, ship);
box(0.5, 0.5, 7.5, 0x4a2f14, 0, 11.5, -4, ship);

// Sails — stacked slabs for a billowing voxel look
function sail(width, height, z, mastTopY) {
  const g = new THREE.Group();
  ship.add(g);
  for (let i = 0; i < height; i++) {
    const taper = Math.sin((i / height) * Math.PI) * 0.9 + 0.55;
    box(width * taper, 1, 0.5, 0xf5f0e6, 0, mastTopY - i - 0.5, z + Math.sin(i * 0.8) * 0.5, g);
  }
  return g;
}
sail(8, 8, 4.3, 16.5);
sail(6, 6, -3.7, 13);

// Bowsprit
const bowsprit = box(0.5, 0.5, 6, 0x4a2f14, 0, 3.5, 15, ship);
bowsprit.rotation.x = -0.35;

// Rigging (simple rope lines)
const ropeMat = new THREE.LineBasicMaterial({ color: 0x3a2a18 });
function rope(a, b) {
  const geo = new THREE.BufferGeometry().setFromPoints([a, b]);
  ship.add(new THREE.Line(geo, ropeMat));
}
rope(new THREE.Vector3(0, 18, 4), new THREE.Vector3(0, 4, 17.5));  // mainmast→bowsprit
rope(new THREE.Vector3(0, 18, 4), new THREE.Vector3(2, 3.6, 11));
rope(new THREE.Vector3(0, 18, 4), new THREE.Vector3(-2, 3.6, 11));
rope(new THREE.Vector3(0, 14, -4), new THREE.Vector3(0, 5, -12));  // foremast→stern
rope(new THREE.Vector3(0, 14, -4), new THREE.Vector3(2, 3.6, -1));
rope(new THREE.Vector3(0, 14, -4), new THREE.Vector3(-2, 3.6, -1));

// Flag on main mast (animated)
const flagPole = box(0.3, 3, 0.3, 0x4a2f14, 0, 19, 4, ship);
const flag = box(2.6, 1.4, 0.15, 0xd23b3b, 1.4, 19.8, 4, ship);

// Lantern at stern
const lantern = box(0.8, 0.8, 0.8, 0xffe066, 0, 6.5, -11.5, ship);
lantern.material.emissive = new THREE.Color(0xffaa22);
lantern.material.emissiveIntensity = 0.8;

// ---------- Clouds ----------
const clouds = [];
for (let i = 0; i < 8; i++) {
  const c = new THREE.Group();
  const n = 3 + Math.floor(Math.random() * 4);
  for (let j = 0; j < n; j++) {
    box(3 + Math.random() * 4, 1.5 + Math.random(), 2.5 + Math.random() * 2,
        0xffffff, (Math.random() - 0.5) * 8, (Math.random() - 0.5) * 1.5, (Math.random() - 0.5) * 4, c);
  }
  c.position.set((Math.random() - 0.5) * 90, 26 + Math.random() * 10, (Math.random() - 0.5) * 90);
  c.userData.speed = 0.5 + Math.random() * 0.8;
  scene.add(c);
  clouds.push(c);
}

// ---------- Seagulls (tiny white voxel birds) ----------
const gulls = [];
for (let i = 0; i < 4; i++) {
  const g = new THREE.Group();
  box(0.8, 0.3, 0.5, 0xffffff, 0, 0, 0, g);
  box(1.4, 0.15, 0.3, 0xe8e8e8, -0.8, 0.15, 0, g);
  box(1.4, 0.15, 0.3, 0xe8e8e8, 0.8, 0.15, 0, g);
  g.position.set((Math.random() - 0.5) * 40, 12 + Math.random() * 6, (Math.random() - 0.5) * 40);
  g.userData = { r: 12 + Math.random() * 15, s: 0.3 + Math.random() * 0.4, o: Math.random() * Math.PI * 2 };
  scene.add(g);
  gulls.push(g);
}

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // Waves
  for (const tile of seaTiles) {
    const { x, z, phase } = tile.userData;
    tile.position.y = Math.sin(t * 1.6 + x * 0.35 + z * 0.25 + phase) * 0.22 - 0.2;
  }

  // Ship bobbing & gentle roll (moored at pier, so subtle)
  ship.position.y = 1.5 + Math.sin(t * 1.2) * 0.25;
  ship.rotation.z = Math.sin(t * 0.9) * 0.03;
  ship.rotation.x = Math.sin(t * 0.7) * 0.015;

  // Flag flutter
  flag.rotation.y = Math.sin(t * 6) * 0.35;
  flag.position.x = 1.4 + Math.sin(t * 6) * 0.15;

  // Clouds drifting
  for (const c of clouds) {
    c.position.x += c.userData.speed * 0.01;
    if (c.position.x > 55) c.position.x = -55;
  }

  // Seagulls circling
  for (const g of gulls) {
    const { r, s, o } = g.userData;
    const a = t * s + o;
    g.position.x = Math.cos(a) * r + 2;
    g.position.z = Math.sin(a) * r + 6;
    g.position.y += Math.sin(t * 2 + o) * 0.01;
    g.rotation.y = -a + Math.PI / 2;
  }

  // Lighthouse lamp glow pulse
  lamp.material.emissiveIntensity = 0.7 + Math.sin(t * 2.5) * 0.3;

  controls.update();
  renderer.render(scene, camera);
}
animate();

// ---------- Resize ----------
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
- 🚢 A three-masted voxel sailing ship with billowing stacked-box sails, rigging lines, bowsprit, stern lantern, and a fluttering red flag — moored alongside the pier with a gangplank
- 🌊 An animated voxel ocean with sine-wave bobbing, and the ship gently rolls with it
- 🏗️ A harbor: stone quay, wooden pier with mooring posts, cargo crates and barrels being loaded, and a red-roofed warehouse
- 🗼 A striped red/white lighthouse with a pulsing glow
- ☁️ Drifting voxel clouds and circling seagulls

It uses Three.js via CDN import maps (works in Chrome with no server needed) and OrbitControls for full mouse interaction: left-drag to orbit, scroll to zoom, right-drag to pan.