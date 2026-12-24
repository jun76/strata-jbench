Paste the following into a single HTML file and open it in Chrome. It uses Three.js from a CDN and renders immediately — drag to orbit, scroll to zoom.```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  body { margin: 0; overflow: hidden; font-family: Arial, sans-serif; }
  canvas { position: fixed; inset: 0; display: block; }
  .title {
    position: fixed; top: 16px; left: 16px; padding: 12px 16px;
    background: rgba(255,255,255,.82); border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0,0,0,.15); pointer-events: none;
  }
  .title h1 { margin: 0; font-size: 24px; color: #123b5e; }
  .title p { margin: 6px 0 0; font-size: 13px; color: #40556a; }
  .controls {
    position: fixed; top: 16px; right: 16px; display: flex; gap: 8px;
  }
  .controls button {
    padding: 8px 12px; border: 0; border-radius: 10px; cursor: pointer;
    background: #ffffff; color: #123b5e; font-weight: bold;
    box-shadow: 0 3px 8px rgba(0,0,0,.18);
  }
  .help {
    position: fixed; left: 16px; bottom: 16px; padding: 8px 12px;
    background: rgba(255,255,255,.75); border-radius: 10px;
    font-size: 13px; color: #40556a; pointer-events: none;
  }
</style>
</head>
<body>
<div class="title">
  <h1>Voxel Harbor</h1>
  <p>A sailing ship calling at the harbor</p>
</div>
<div class="controls">
  <button id="resetBtn">Reset View</button>
  <button id="rotateBtn">Auto-Rotate: On</button>
</div>
<div class="help">Drag with mouse to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Double-click to reset</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fd3f0);
scene.fog = new THREE.Fog(0x8fd3f0, 70, 130);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 200);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
document.body.appendChild(renderer.domElement);

// Lights
scene.add(new THREE.AmbientLight(0xffffff, 0.65));
const sun = new THREE.DirectionalLight(0xffffff, 1.1);
sun.position.set(25, 35, 20);
scene.add(sun);
scene.add(new THREE.HemisphereLight(0xcceeff, 0x6a8a55, 0.6));

// Voxel helpers
const boxGeo = new THREE.BoxGeometry(1, 1, 1);
const matCache = new Map();
function getMat(color) {
  if (!matCache.has(color)) {
    matCache.set(color, new THREE.MeshLambertMaterial({ color }));
  }
  return matCache.get(color);
}
function V(parent, x, y, z, color, size = 1) {
  const m = new THREE.Mesh(boxGeo, getMat(color));
  m.position.set(x, y, z);
  m.scale.set(size, size, size);
  parent.add(m);
  return m;
}
function hash(x, z) {
  const n = Math.sin(x * 127.1 + z * 311.7) * 43758.5453;
  return n - Math.floor(n);
}

// Water
const waterColors = ["#2a7fbf", "#3b9ad5", "#1e6aa8", "#4fb3d9", "#3589c2"];
for (let x = -25; x <= 25; x++) {
  for (let z = -13; z <= 25; z++) {
    if (x >= -10 && x <= -5 && z >= -13 && z <= -2) continue; // pier
    V(scene, x, -1, z, waterColors[Math.floor(hash(x, z) * waterColors.length)]);
  }
}

// Foam around ship
for (let x = -8; x <= 8; x++) {
  if (hash(x, 1) > 0.45) V(scene, 5 + x, -1, 1, "#e8f6ff");
  if (hash(x, 7) > 0.45) V(scene, 5 + x, -1, 7, "#e8f6ff");
}

// Land
const grass = ["#5a8a3a", "#6a9a4a", "#4a7a35", "#7aa85a"];
for (let x = -25; x <= 25; x++) {
  for (let z = -20; z <= -14; z++) {
    V(scene, x, -1, z, grass[Math.floor(hash(x + 100, z) * grass.length)]);
  }
}
for (let x = -10; x <= 10; x++) V(scene, x, -1, -17, "#c9b28a"); // sandy path

// Pier / dock
for (let x = -10; x <= -5; x++) {
  for (let z = -14; z <= -2; z++) {
    V(scene, x, 0, z, ((x + z) % 2 === 0) ? "#9a6a3a" : "#8a5f38");
  }
}
[-10, -7, -5].forEach(x => [-14, -9, -2].forEach(z => V(scene, x, -1, z, "#5a3a22")));

// Cargo on pier
V(scene, -9, 1, -5, "#b0804a"); V(scene, -9, 2, -5, "#c9a13a");
V(scene, -8, 1, -5, "#8a6a3a");
V(scene, -6, 1, -6, "#6e4a2a"); V(scene, -6, 1, -4, "#6e4a2a");
V(scene, -7, 1, -9, "#6e4a2a");
// Lanterns
V(scene, -10, 1, -3, "#3a3a3a"); V(scene, -10, 2, -3, "#3a3a3a"); V(scene, -10, 3, -3, "#ffd93a");
V(scene, -5, 1, -13, "#3a3a3a"); V(scene, -5, 2, -13, "#3a3a3a"); V(scene, -5, 3, -13, "#ffd93a");
// Rope from pier to ship
V(scene, -5, 1, -2, "#2f2f2f"); V(scene, -4, 1, 0, "#2f2f2f"); V(scene, -3, 1, 2, "#2f2f2f");

// ---- Ship ----
const ship = new THREE.Group();
ship.position.set(5, 0, 4);
scene.add(ship);

// Hull
for (let x = -8; x <= 8; x++) {
  let w = (x === -8 || x === 8) ? 1 : (x === -7 || x === 7 ? 3 : 5);
  for (let i = 0; i < w; i++) {
    const z = i - Math.floor(w / 2);
    V(ship, x, 0, z, "#5e2f24");
    V(ship, x, 1, z, (w > 1 && Math.abs(z) === Math.floor(w / 2)) ? "#c9a13a" : "#7a4a2a");
    V(ship, x, 2, z, ((x + z) % 2 === 0) ? "#a67c46" : "#8a6240");
  }
}
V(ship, -9, 1, 0, "#c9a13a"); V(ship, 9, 1, 0, "#c9a13a");

// Cabin
for (let x = -3; x <= 1; x++) {
  for (let z = -1; z <= 1; z++) {
    const isWindow = (z === 1 || z === -1) && (x === -2 || x === 0);
    V(ship, x, 3, z, isWindow ? "#3a8ac9" : "#e9e9e2");
    V(ship, x, 4, z, "#e9e9e2");
    V(ship, x, 5, z, "#a33d2e");
  }
}
V(ship, -1, 6, 0, "#3a3a3a"); // chimney

// Masts
for (let y = 3; y <= 12; y++) V(ship, -4, y, 0, "#5a3a22");
for (let y = 3; y <= 11; y++) V(ship, 4, y, 0, "#5a3a22");
V(ship, -4, 12, -1, "#5a3a22"); V(ship, -4, 12, 1, "#5a3a22");
V(ship, 4, 11, -1, "#5a3a22"); V(ship, 4, 11, 1, "#5a3a22");

// Sails
for (let x = -7; x <= -1; x++) {
  if (x === -4) continue;
  for (let y = 6; y <= 11; y++) V(ship, x, y, 0, "#f6f6f0");
}
for (let x = 1; x <= 7; x++) {
  if (x === 4) continue;
  for (let y = 6; y <= 10; y++) V(ship, x, y, 0, "#f6f6f0");
}
// Flags
V(ship, 5, 12, 0, "#d63a2f"); V(ship, 6, 12, 0, "#d63a2f"); V(ship, 7, 12, 0, "#d63a2f");
V(ship, -3, 13, 0, "#ffd93a"); V(ship, -2, 13, 0, "#ffd93a");
// Deck cargo
V(ship, -6, 3, 2, "#8a5a2a"); V(ship, -6, 3, -2, "#8a5a2a");
V(ship, 6, 3, 1, "#b0804a"); V(ship, 6, 3, -1, "#b0804a");

// Small boat
const boat = new THREE.Group();
boat.position.set(-15, 0, 12);
boat.rotation.y = 0.3;
scene.add(boat);
for (let x = -2; x <= 2; x++) {
  const w = (x === 0 ? 3 : 2);
  for (let i = 0; i < w; i++) V(boat, x, 0, i - Math.floor(w / 2), "#6e4a2a");
  for (let i = 0; i < w; i++) V(boat, x, 1, i - Math.floor(w / 2), "#8a5f38");
}
for (let y = 2; y <= 5; y++) V(boat, 0, y, 0, "#5a3a22");
V(boat, -1, 3, 0, "#f6f6f0"); V(boat, 1, 3, 0, "#f6f6f0");
V(boat, -1, 4, 0, "#f6f6f0"); V(boat, 1, 4, 0, "#f6f6f0");

// Lighthouse
for (let y = 0; y <= 6; y++) V(scene, -20, y, -18, (y % 2 === 0) ? "#f2f2f2" : "#d63a2f");
V(scene, -19, 0, -18, "#9a9aa0"); V(scene, -21, 0, -18, "#9a9aa0");
V(scene, -20, 7, -18, "#ffe93a"); V(scene, -20, 8, -18, "#a33d2e");

// Houses
function house(cx, cz, w, d, h, wall, roof) {
  const x0 = cx - Math.floor(w / 2), z0 = cz - Math.floor(d / 2);
  for (let x = x0; x < x0 + w; x++) {
    for (let z = z0; z < z0 + d; z++) {
      for (let y = 0; y < h; y++) {
        const isWindow = z === z0 + d - 1 && y === 1 && (x === x0 + 1 || x === x0 + w - 2);
        V(scene, x, y, z, isWindow ? "#3a8ac9" : wall);
      }
    }
  }
  // stepped roof
  for (let level = 0; level < 2; level++) {
    const shrink = level;
    if (w - 2 * shrink <= 0 || d - 2 * shrink <= 0) break;
    for (let x = x0 + shrink; x < x0 + w - shrink; x++) {
      for (let z = z0 + shrink; z < z0 + d - shrink; z++) {
        V(scene, x, h + level, z, roof);
      }
    }
  }
}
house(-13, -18, 4, 3, 3, "#e8e0d0", "#a33d2e");
house(-6, -18, 5, 3, 3, "#f2e8d8", "#8a3a2a");
house(3, -18, 4, 3, 2, "#e8e0d0", "#a33d2e");
house(12, -18, 5, 3, 3, "#d8e0e8", "#5a5a6a");

// Trees
function tree(x, z) {
  V(scene, x, 0, z, "#5a3a22"); V(scene, x, 1, z, "#5a3a22"); V(scene, x, 2, z, "#5a3a22");
  [[x, z], [x - 1, z], [x + 1, z], [x, z - 1], [x, z + 1]].forEach(p => V(scene, p[0], 3, p[1], "#4a7a35"));
  [[x, z], [x - 1, z], [x + 1, z]].forEach(p => V(scene, p[0], 4, p[1], "#6a9a4a"));
  V(scene, x, 5, z, "#5a8a3a");
}
tree(-17, -16); tree(-2, -16); tree(8, -16); tree(18, -16); tree(-25, -17);

// Clouds
function cloud(x, y, z) {
  [[0,0,0],[1,0,0],[2,0,0],[0,0,1],[1,0,1],[0,1,0],[1,1,0]].forEach(o => V(scene, x + o[0], y + o[1], z + o[2], "#ffffff"));
}
cloud(-15, 15, -10); cloud(-5, 16, 4); cloud(8, 15, -6); cloud(18, 16, 6); cloud(-20, 17, 10);

// Seagulls
const birds = [];
for (let i = 0; i < 3; i++) {
  const g = new THREE.Group();
  V(g, 0, 0, 0, "#ffffff"); V(g, -1, 0, 0, "#ffffff"); V(g, 1, 0, 0, "#ffffff");
  scene.add(g); birds.push(g);
}

// Mouse / touch orbit controls
let theta = 0.85, phi = 1.12, radius = 38, dragging = false, lastX = 0, lastY = 0, autoRotate = true;
function updateCamera() {
  camera.position.set(
    radius * Math.sin(phi) * Math.sin(theta),
    radius * Math.cos(phi) + 2,
    radius * Math.sin(phi) * Math.cos(theta)
  );
  camera.lookAt(0, 2.5, 0);
}
const dom = renderer.domElement;
dom.addEventListener("pointerdown", e => { dragging = true; lastX = e.clientX; lastY = e.clientY; dom.setPointerCapture(e.pointerId); });
dom.addEventListener("pointermove", e => {
  if (!dragging) return;
  theta -= (e.clientX - lastX) * 0.005;
  phi = Math.max(0.25, Math.min(1.45, phi - (e.clientY - lastY) * 0.005));
  lastX = e.clientX; lastY = e.clientY;
});
dom.addEventListener("pointerup", () => dragging = false);
dom.addEventListener("wheel", e => {
  e.preventDefault();
  radius = Math.max(15, Math.min(60, radius + e.deltaY * 0.03));
}, { passive: false });
dom.addEventListener("dblclick", () => { theta = 0.85; phi = 1.12; radius = 38; });

document.getElementById("resetBtn").addEventListener("click", () => { theta = 0.85; phi = 1.12; radius = 38; });
const rotateBtn = document.getElementById("rotateBtn");
rotateBtn.addEventListener("click", () => {
  autoRotate = !autoRotate;
  rotateBtn.textContent = "Auto-Rotate: " + (autoRotate ? "On" : "Off");
});

window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  ship.position.y = Math.sin(t * 1.2) * 0.12;
  ship.rotation.z = Math.sin(t * 1.2) * 0.015;
  ship.rotation.x = Math.cos(t * 0.9) * 0.02;
  birds.forEach((b, i) => {
    const a = t * 0.3 + i * 2.1;
    b.position.set(5 + Math.cos(a) * 12, 8 + Math.sin(t + i) * 0.5, 4 + Math.sin(a) * 12);
    b.rotation.y = -a;
  });
  if (autoRotate && !dragging) theta += 0.002;
  updateCamera();
  renderer.render(scene, camera);
}
updateCamera();
animate();
</script>
</body>
</html>
```

