Here's a complete, self-contained voxel harbor scene. It uses Three.js from a CDN (with custom mouse controls built in, so no extra files needed), renders instantly, and supports **left-drag to orbit, wheel to zoom, right-drag to pan**. Save it as `harbor.html` and open in Chrome.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor - A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #8ecdf0; }
  canvas { display: block; }
  #hud {
    position: fixed; top: 10px; left: 12px; color: #fff;
    font-family: monospace; font-size: 13px;
    background: rgba(0,0,0,0.35); padding: 6px 10px; border-radius: 6px;
    pointer-events: none; user-select: none;
  }
</style>
</head>
<body>
<div id="hud">🚢 Voxel Harbor — drag: orbit · wheel: zoom · right-drag: pan</div>
<script src="https://cdn.jsdelivr.net/npm/three@0.152.2/build/three.min.js"></script>
<script>
// ---------- Renderer / Scene / Camera ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecdf0);
scene.fog = new THREE.Fog(0x8ecdf0, 90, 220);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 600);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

// ---------- Lights ----------
scene.add(new THREE.AmbientLight(0xffffff, 0.55));
const sun = new THREE.DirectionalLight(0xfff2d8, 1.0);
sun.position.set(40, 60, 30);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -70; sun.shadow.camera.right = 70;
sun.shadow.camera.top = 70;   sun.shadow.camera.bottom = -70;
sun.shadow.camera.far = 200;
scene.add(sun);

// ---------- Helpers ----------
const matCache = {};
function mat(c) {
  if (!matCache[c]) matCache[c] = new THREE.MeshLambertMaterial({ color: c });
  return matCache[c];
}
function box(w, h, d, c, x, y, z, parent) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(c));
  m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true;
  (parent || scene).add(m);
  return m;
}
function ropeBetween(p1, p2, color) {
  const len = p1.distanceTo(p2);
  const r = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, len), mat(color));
  r.position.copy(p1).add(p2).multiplyScalar(0.5);
  r.lookAt(p2);
  r.castShadow = true;
  scene.add(r);
}

// ---------- Water ----------
const water = box(400, 1, 400, 0x2a7ab8, 0, -0.5, 0);
water.castShadow = false;

// ---------- Quay & Pier ----------
const C_WOOD = 0x8a5a2b, C_WOOD_D = 0x6b4423, C_QUAY = 0x9aa0a6;
box(90, 4, 40, C_QUAY, 0, 0.5, 26);                    // quay
box(30, 0.8, 7, C_WOOD, 0, 2.1, 6.5);                  // pier deck
for (let i = 0; i < 9; i++)                            // pier planks lines
  box(29.4, 0.1, 0.4, C_WOOD_D, 0, 2.55, 3.6 + i*0.75);
for (const px of [-12, -6, 0, 6, 12])                  // pilings
  for (const pz of [4, 9])
    box(1, 5, 1, C_WOOD_D, px, 0.5, pz);
// mooring posts
for (const px of [-9, 9]) {
  box(0.7, 1.6, 0.7, C_WOOD_D, px, 3.3, 4.4);
  box(0.9, 0.3, 0.9, 0x3b2a17, px, 4.15, 4.4);
}

// ---------- Ship ----------
const ship = new THREE.Group();
scene.add(ship);
const C_HULL = 0x5b3a1e, C_DECK = 0xc9a86a, C_RED = 0xb03a2e, C_SAIL = 0xf3ecd8;

// hull layers
box(20, 1.5, 5.0, C_HULL, 0, 0.0, 0, ship);
box(22, 1.7, 6.4, C_HULL, 0, 1.45, 0, ship);
box(22.3, 0.55, 6.7, C_RED, 0, 2.55, 0, ship);          // red trim
box(20.5, 0.4, 6.0, C_DECK, 0, 3.0, 0, ship);           // deck
// bow taper + bowsprit
box(2.6, 1.7, 4.2, C_HULL, 12.1, 1.45, 0, ship);
box(2.0, 1.5, 2.6, C_HULL, 14.2, 1.7, 0, ship);
box(5.0, 0.4, 0.4, C_WOOD_D, 16.4, 2.9, 0, ship);
// stern castle + cabin
box(4.2, 2.6, 6.4, C_HULL, -11.2, 3.6, 0, ship);
box(3.2, 2.0, 4.2, C_WOOD, -11.0, 5.9, 0, ship);
box(3.5, 0.3, 4.6, C_RED, -11.0, 7.05, 0, ship);
box(0.5, 0.7, 0.7, 0x274060, -9.35, 6.1, 1.2, ship);    // windows
box(0.5, 0.7, 0.7, 0x274060, -9.35, 6.1, -1.2, ship);

// masts, yards, square sails
function mast(x, baseH, midY, lowY, sailW, sailH) {
  box(0.55, baseH + 5, 0.55, C_WOOD_D, x, 3 + (baseH+5)/2, 0, ship);
  box(sailW + 0.8, 0.35, 0.35, C_WOOD_D, x + 0.15, midY, 0, ship);
  box(sailW + 1.4, 0.35, 0.35, C_WOOD_D, x + 0.15, lowY, 0, ship);
  box(0.35, sailH, sailW, C_SAIL, x + 0.45, midY - sailH/2 - 0.2, 0, ship);
  box(0.35, sailH, sailW + 1.0, C_SAIL, x + 0.45, lowY - sailH/2 - 0.2, 0, ship);
  box(0.4, 0.5, sailW, C_RED, x + 0.45, midY - sailH + 0.2, 0, ship);
  box(0.4, 0.5, sailW + 1.0, C_RED, x + 0.45, lowY - sailH + 0.2, 0, ship);
}
mast(8, 9, 13.5, 9.5, 5.0, 3.0);     // foremast
mast(1, 12, 16.5, 11.5, 6.0, 3.8);   // mainmast
mast(-6.5, 7, 11.5, 8.0, 4.2, 2.6);  // mizzen

// pennant flag on mainmast
box(0.2, 2.2, 0.2, C_WOOD_D, 1, 20.6, 0, ship);
const flag = box(2.2, 1.0, 0.12, C_RED, 2.2, 21.2, 0, ship);

// mooring ropes to pier posts
ropeBetween(new THREE.Vector3(13.5, 3.2, 1.5), new THREE.Vector3(9, 4.1, 4.4), 0xd8cfa8);
ropeBetween(new THREE.Vector3(-12.5, 3.2, 1.5), new THREE.Vector3(-9, 4.1, 4.4), 0xd8cfa8);

// ---------- Harbor buildings on the quay ----------
function warehouse(x, z, w, h, d, wall, roof) {
  box(w, h, d, wall, x, 2.5 + h/2, z);
  box(w + 0.6, 0.8, d + 0.6, roof, x, 2.5 + h + 0.4, z);
  box(w - 2, 0.8, d - 2, roof, x, 2.5 + h + 1.2, z);
  box(2.2, 3.0, 0.4, C_WOOD_D, x, 2.5 + 1.5, z - d/2 - 0.1);   // door
  box(1.4, 1.4, 0.3, 0x3a5a7a, x - w/4, 2.5 + h - 1.5, z - d/2 - 0.1); // window
  box(1.4, 1.4, 0.3, 0x3a5a7a, x + w/4, 2.5 + h - 1.5, z - d/2 - 0.1);
}
warehouse(-16, 19, 9, 6, 7, 0xb0563a, 0x7a3020);
warehouse(3, 20, 11, 5, 7, 0xd8b25a, 0x4a6a8a);
warehouse(18, 21, 8, 5, 6, 0x8a8f96, 0x55606a);

// ---------- Crane ----------
const crane = new THREE.Group(); crane.position.set(13, 2.5, 14); scene.add(crane);
box(2.4, 1.0, 2.4, 0x4a4f56, 0, 0.5, 0, crane);
box(1.2, 9, 1.2, 0xd9a020, 0, 5.5, 0, crane);
box(9, 0.8, 0.8, 0xd9a020, -4.5, 10.2, 0, crane);        // arm over pier
box(0.15, 4.5, 0.15, 0x333333, -8.5, 8.0, 0, crane);     // cable
const hookCrate = box(2, 2, 2, C_WOOD, -8.5, 4.8, 0, crane); // cargo crate
box(2.2, 0.3, 2.2, C_WOOD_D, -8.5, 5.9, 0, crane);

// ---------- Lighthouse at pier end ----------
const lh = new THREE.Group(); lh.position.set(15.5, 2.5, 6.5); scene.add(lh);
box(3, 0.8, 3, 0x777d84, 0, 0.4, 0, lh);
for (let i = 0; i < 7; i++)
  box(1.9, 1.5, 1.9, i % 2 ? 0xffffff : 0xc0392b, 0, 1.55 + i*1.5, 0, lh);
const lamp = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.4, 1.4),
  new THREE.MeshBasicMaterial({ color: 0xffe066 }));
lamp.position.set(0, 12.3, 0); lh.add(lamp);
const lampLight = new THREE.PointLight(0xffe066, 0.8, 40);
lampLight.position.set(0, 12.3, 0); lh.add(lampLight);

// ---------- Pier clutter: crates & barrels ----------
function crate(x, z, s, y) {
  box(s, s, s, C_WOOD, x, y + s/2, z);
  box(s + 0.15, 0.2, s + 0.15, C_WOOD_D, x, y + s - 0.1, z);
}
crate(-4, 7, 1.8, 2.5); crate(-2.2, 7.6, 1.4, 2.5); crate(-3.2, 6.6, 1.2, 2.5 + 1.8);
crate(4, 7.4, 1.6, 2.5); crate(5.6, 7.0, 1.1, 2.5);
box(1.1, 1.5, 1.1, 0x7a4a24, 0.5, 3.25, 7.2);   // barrel
box(1.1, 1.5, 1.1, 0x7a4a24, 1.7, 3.25, 7.6);

// ---------- Buoy ----------
box(1.4, 1.2, 1.4, 0xc0392b, 24, 0.4, 10);
box(1.5, 0.35, 1.5, 0xffffff, 24, 0.75, 10);
box(0.25, 1.2, 0.25, 0x555555, 24, 1.5, 10);

// ---------- Sun & clouds ----------
const sunBox = new THREE.Mesh(new THREE.BoxGeometry(9, 9, 2),
  new THREE.MeshBasicMaterial({ color: 0xffdd55 }));
sunBox.position.set(-60, 55, -80); scene.add(sunBox);

const clouds = [];
function cloud(x, y, z, s) {
  const g = new THREE.Group(); g.position.set(x, y, z);
  box(6*s, 1.6*s, 3*s, 0xffffff, 0, 0, 0, g);
  box(3.5*s, 1.6*s, 2.2*s, 0xffffff, 1.2*s, 1.1*s, 0, g);
  box(2.5*s, 1.2*s, 1.8*s, 0xffffff, -1.5*s, 0.9*s, 0.4*s, g);
  g.children.forEach(c => { c.castShadow = false; });
  scene.add(g); clouds.push(g);
}
cloud(-30, 34, -20, 1.6); cloud(20, 40, -40, 2.2); cloud(45, 30, 10, 1.3);
cloud(-50, 38, 20, 1.8);

// ---------- Seagulls ----------
const gulls = [];
function gull(r, h, speed, phase) {
  const g = new THREE.Group();
  box(0.9, 0.35, 0.4, 0xffffff, 0, 0, 0, g);
  box(0.35, 0.3, 0.3, 0xffffff, 0.55, 0.15, 0, g);
  const wl = box(0.9, 0.1, 0.35, 0xf0f0f0, 0, 0.15, 0.4, g);
  const wr = box(0.9, 0.1, 0.35, 0xf0f0f0, 0, 0.15, -0.4, g);
  wl.position.x = 0; wl.rotation.z = 0;
  g.userData = { r, h, speed, phase, wl, wr };
  g.children.forEach(c => c.castShadow = false);
  scene.add(g); gulls.push(g);
}
gull(26, 18, 0.35, 0); gull(30, 22, -0.28, 2.1); gull(20, 15, 0.45, 4.2);

// ---------- Camera controls (custom orbit / zoom / pan) ----------
let camTheta = 0.85, camPhi = 1.12, camR = 52;
const target = new THREE.Vector3(0, 5, 4);
let dragging = false, panning = false, lastX = 0, lastY = 0;
const dom = renderer.domElement;
dom.addEventListener('contextmenu', e => e.preventDefault());
dom.addEventListener('pointerdown', e => {
  dragging = true; panning = (e.button === 2);
  lastX = e.clientX; lastY = e.clientY;
});
window.addEventListener('pointerup', () => dragging = false);
window.addEventListener('pointermove', e => {
  if (!dragging) return;
  const dx = e.clientX - lastX, dy = e.clientY - lastY;
  lastX = e.clientX; lastY = e.clientY;
  if (panning) {
    const dir = new THREE.Vector3(); camera.getWorldDirection(dir);
    const right = new THREE.Vector3().crossVectors(dir, camera.up).normalize();
    const up = new THREE.Vector3().crossVectors(right, dir).normalize();
    target.addScaledVector(right, -dx * camR * 0.0016);
    target.addScaledVector(up, dy * camR * 0.0016);
  } else {
    camTheta -= dx * 0.006;
    camPhi -= dy * 0.006;
    camPhi = Math.max(0.12, Math.min(1.52, camPhi));
  }
});
dom.addEventListener('wheel', e => {
  camR *= e.deltaY > 0 ? 1.12 : 0.89;
  camR = Math.max(12, Math.min(160, camR));
  e.preventDefault();
}, { passive: false });

// ---------- Animation ----------
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // ship gently rocking
  ship.rotation.z = Math.sin(t * 0.7) * 0.022;
  ship.rotation.x = Math.sin(t * 0.9 + 1) * 0.015;
  ship.position.y = Math.sin(t * 1.1) * 0.12;
  flag.rotation.y = Math.sin(t * 5) * 0.35;

  // crane cargo gently swaying
  hookCrate.rotation.y = Math.sin(t * 0.8) * 0.15;

  // lighthouse lamp pulse
  lampLight.intensity = 0.6 + Math.sin(t * 2.2) * 0.35;

  // clouds drifting
  clouds.forEach((c, i) => {
    c.position.x += (i % 2 ? 0.01 : -0.008);
    if (c.position.x > 90) c.position.x = -90;
    if (c.position.x < -90) c.position.x = 90;
  });

  // seagulls circling + flapping
  gulls.forEach(g => {
    const u = g.userData, a = t * u.speed + u.phase;
    g.position.set(Math.cos(a) * u.r, u.h + Math.sin(t * 1.3 + u.phase) * 1.5, Math.sin(a) * u.r);
    g.rotation.y = -a + (u.speed > 0 ? Math.PI/2 : -Math.PI/2);
    const f = Math.sin(t * 9 + u.phase) * 0.55;
    u.wl.rotation.x = f; u.wr.rotation.x = -f;
  });

  // camera update
  camera.position.set(
    target.x + camR * Math.sin(camPhi) * Math.sin(camTheta),
    target.y + camR * Math.cos(camPhi),
    target.z + camR * Math.sin(camPhi) * Math.cos(camTheta)
  );
  camera.lookAt(target);

  renderer.render(scene, camera);
}
animate();

// ---------- Resize ----------
window.addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:**
- 🚢 A three-masted voxel sailing ship with square sails, red trim, stern cabin, bowsprit, pennant flag, and mooring ropes tied to the pier — it gently rocks on the water.
- ⚓ A wooden pier with pilings, planks, crates, and barrels; a yellow crane lowering a cargo crate.
- 🏭 Warehouses on the quay, a red-and-white striped lighthouse with a pulsing lamp.
- ☁️ Drifting clouds, a voxel sun, circling seagulls with flapping wings, and a buoy.

Only requirement is an internet connection for the Three.js CDN (standard in Chrome). Drag with the left mouse button to orbit, scroll to zoom, and right-drag to pan around the harbor.