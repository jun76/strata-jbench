```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — A Sailing Ship Calling</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 100%; height: 100%; overflow: hidden; font-family: Arial, sans-serif; }
  #scene-container { position: absolute; inset: 0; }
  canvas { display: block; }
  .panel {
    position: absolute; top: 18px; left: 18px; z-index: 10;
    background: rgba(255,255,255,.88); border: 1px solid rgba(0,0,0,.15);
    border-radius: 12px; padding: 14px 16px; max-width: 340px;
    box-shadow: 0 8px 24px rgba(0,0,0,.18);
  }
  .panel h1 { font-size: 22px; line-height: 1.2; }
  .panel p { margin-top: 8px; color: #555; font-size: 13px; line-height: 1.45; }
  .buttons { display: flex; gap: 8px; margin-top: 12px; flex-wrap: wrap; }
  button {
    border: 0; border-radius: 8px; padding: 8px 12px;
    background: #1e7bbf; color: white; cursor: pointer; font-size: 13px;
  }
  button.active { background: #e67a20; }
  .hint {
    position: absolute; left: 50%; bottom: 16px; transform: translateX(-50%);
    z-index: 10; background: rgba(0,0,0,.55); color: white;
    padding: 8px 14px; border-radius: 999px; font-size: 13px; white-space: nowrap;
  }
</style>
</head>
<body>
<div id="scene-container"></div>

<div class="panel">
  <h1>⚓ A Sailing Ship Calling at a Harbor</h1>
  <p>Voxel harbor scene with a sailing ship, pier, lighthouse, houses, boats, and animated waves.</p>
  <div class="buttons">
    <button id="resetBtn">Reset View</button>
    <button id="autoBtn">Auto-Rotate</button>
    <button id="sunsetBtn">Sunset</button>
  </div>
</div>

<div class="hint">Drag to orbit &nbsp;•&nbsp; Scroll / pinch to zoom</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
  if (typeof THREE === 'undefined') {
    document.querySelector('.hint').textContent = 'Could not load Three.js — check your connection.';
  } else {

  // ---------- Scene setup ----------
  const container = document.getElementById('scene-container');
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x8ec9e8);
  scene.fog = new THREE.Fog(0x8ec9e8, 45, 115);

  const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 200);

  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  container.appendChild(renderer.domElement);

  const hemi = new THREE.HemisphereLight(0xbfe8ff, 0x6a8a55, 0.85);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xffffff, 1.15);
  sun.position.set(20, 28, 12);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -35; sun.shadow.camera.right = 35;
  sun.shadow.camera.top = 35; sun.shadow.camera.bottom = -35;
  sun.shadow.camera.near = 1; sun.shadow.camera.far = 90;
  scene.add(sun);

  // ---------- Voxel helpers ----------
  const materialCache = {};
  function getMaterial(color) {
    if (!materialCache[color]) {
      materialCache[color] = new THREE.MeshLambertMaterial({ color });
    }
    return materialCache[color];
  }
  const unitBox = new THREE.BoxGeometry(1, 1, 1);

  function voxel(x, y, z, color, parent = scene, size = 1) {
    const mesh = new THREE.Mesh(unitBox, getMaterial(color));
    mesh.position.set(x, y, z);
    if (size !== 1) mesh.scale.set(size, size, size);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    parent.add(mesh);
    return mesh;
  }

  function addBlock(x, y, z, w, h, d, color, parent = scene) {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), getMaterial(color));
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    parent.add(mesh);
    return mesh;
  }

  function addLine(x1, y1, z1, x2, y2, z2, color, parent = scene) {
    const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
    if (!steps) return;
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      voxel(
        Math.round(x1 + (x2 - x1) * t),
        Math.round(y1 + (y2 - y1) * t),
        Math.round(z1 + (z2 - z1) * t),
        color, parent
      );
    }
  }

  // ---------- Water ----------
  const waterVoxels = [];
  const waterColors = ['#3a8fd6', '#4aafe0', '#2e7cc4', '#5fb8e8'];

  addBlock(0, -1.4, -3.5, 49, 1, 22, '#1a4a6b');

  for (let x = -24; x <= 24; x++) {
    for (let z = -14; z <= 7; z++) {
      const idx = ((x * 3 + z) % 4 + 4) % 4;
      waterVoxels.push(voxel(x, 0, z, waterColors[idx]));
    }
  }

  // ---------- Land / harbor ----------
  for (let x = -18; x <= 18; x++) {
    for (let z = 8; z <= 20; z++) {
      const color = ((x + z) % 4 === 0) ? '#c9b48a' : '#5a9a4a';
      voxel(x, -1, z, color);
    }
  }
  for (let x = -18; x <= 18; x++) voxel(x, 0, 10, '#d9c99a'); // path

  // Pier
  for (let x = -9; x <= 9; x++) {
    for (let z = 5; z <= 7; z++) {
      voxel(x, 1, z, ((x + z) % 2 === 0) ? '#8a5a35' : '#9a6a42');
    }
  }
  [-9, -5, 0, 5, 9].forEach(x => [5, 7].forEach(z => voxel(x, 0, z, '#5a3a25')));

  // Pier lamps
  [-8, 0, 8].forEach(x => {
    voxel(x, 2, 6, '#5a3a25');
    voxel(x, 3, 6, '#5a3a25');
    voxel(x, 4, 6, '#ffe766');
  });

  // Pier crates and barrels
  voxel(-6, 2, 6, '#a67a4b'); voxel(-6, 3, 6, '#a67a4b'); voxel(-5, 2, 6, '#a67a4b');
  voxel(6, 2, 6, '#7a4a2b'); voxel(6, 3, 6, '#7a4a2b'); voxel(7, 2, 6, '#7a4a2b');

  // Houses
  function house(x0, x1, z0, z1, h, wall, roof) {
    for (let y = 0; y < h; y++) {
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          const isWindow = y === 1 && x % 2 === 0 && (z === z0 || z === z1);
          voxel(x, y, z, isWindow ? '#7fc8e8' : wall);
        }
      }
    }
    for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) voxel(x, h, z, roof);
    if (x1 - x0 >= 2 && z1 - z0 >= 2) {
      for (let x = x0 + 1; x < x1; x++) for (let z = z0 + 1; z < z1; z++) voxel(x, h + 1, z, roof);
    }
  }
  house(-16, -13, 12, 14, 3, '#f5e8d0', '#c94a3a');
  house(-7, -4, 12, 14, 4, '#fff2c8', '#8b4a2b');
  house(3, 6, 12, 14, 3, '#ffffff', '#4a9a5a');
  house(10, 13, 12, 14, 4, '#d8e8f0', '#8b2f2f');
  house(-12, -9, 16, 18, 3, '#e8d8b0', '#6b8a3a');
  house(5, 8, 16, 18, 3, '#f0e0d0', '#c94a3a');

  // Lighthouse
  for (let x = -15; x <= -14; x++) for (let z = 16; z <= 17; z++) voxel(x, 0, z, '#9aa0a8');
  const towerColors = ['#ffffff', '#e33a2e', '#ffffff', '#e33a2e', '#ffffff', '#e33a2e'];
  towerColors.forEach((c, i) => {
    for (let x = -15; x <= -14; x++) for (let z = 16; z <= 17; z++) voxel(x, 1 + i, z, c);
  });
  for (let x = -15; x <= -14; x++) for (let z = 16; z <= 17; z++) voxel(x, 7, z, '#ffe766');
  voxel(-15, 8, 16, '#e33a2e');
  const lighthouseLight = new THREE.PointLight(0xffe766, 1.2, 18);
  lighthouseLight.position.set(-14.5, 7.5, 16.5);
  scene.add(lighthouseLight);

  // Trees
  function tree(x, z) {
    voxel(x, 0, z, '#6b4a2b'); voxel(x, 1, z, '#6b4a2b'); voxel(x, 2, z, '#6b4a2b');
    for (let dx = -1; dx <= 1; dx++) {
      for (let dz = -1; dz <= 1; dz++) {
        voxel(x + dx, 3, z + dz, ((dx + dz) % 2 === 0) ? '#4a9a4a' : '#3a8a3a');
      }
    }
    voxel(x, 4, z, '#4a9a4a');
  }
  tree(-17, 9); tree(17, 9); tree(-10, 19); tree(14, 19); tree(0, 19);

  // Crane
  voxel(8, 0, 9, '#e8c832');
  for (let y = 1; y <= 6; y++) voxel(8, y, 9, '#e8c832');
  for (let x = 5; x <= 11; x++) voxel(x, 6, 9, '#e8c832');
  addLine(11, 6, 9, 11, 3, 9, '#333333');
  voxel(11, 2, 9, '#333333');

  // Land barrels and rocks
  voxel(-2, 0, 18, '#7a4a2b'); voxel(-2, 1, 18, '#7a4a2b'); voxel(-3, 0, 18, '#7a4a2b');
  voxel(-18, 0, 8, '#8a8a8a'); voxel(-17, 0, 8, '#9a9a9a'); voxel(18, 0, 8, '#8a8a8a');

  // Small islands
  for (let x = -23; x <= -19; x++) for (let z = -12; z <= -8; z++) voxel(x, 0, z, '#5a9a4a');
  for (let x = 19; x <= 23; x++) for (let z = -10; z <= -6; z++) voxel(x, 0, z, '#5a9a4a');
  tree(-21, -10); tree(21, -8);

  // ---------- The sailing ship ----------
  const ship = new THREE.Group();
  scene.add(ship);

  function hullHalf(x) {
    const a = Math.abs(x);
    if (a <= 4) return 3;
    if (a === 5) return 2;
    if (a === 6) return 1;
    return 0;
  }

  for (let x = -7; x <= 7; x++) {
    const half = hullHalf(x);
    for (let z = -half; z <= half; z++) {
      voxel(x, 1, z, '#8b2f2f', ship);
      voxel(x, 2, z, '#ffffff', ship);
    }
  }
  for (let x = -6; x <= 6; x++) {
    const half = Math.abs(x) <= 5 ? 2 : 1;
    for (let z = -half; z <= half; z++) {
      voxel(x, 3, z, ((x + z) % 2 === 0) ? '#d9b38c' : '#c9a87c', ship);
    }
  }
  voxel(7, 3, 0, '#d9b38c', ship);
  voxel(-7, 3, 0, '#d9b38c', ship);

  // Masts
  for (let y = 4; y <= 12; y++) voxel(0, y, 0, '#6b4a2b', ship);
  for (let y = 4; y <= 10; y++) {
    voxel(-4, y, 0, '#6b4a2b', ship);
    voxel(4, y, 0, '#6b4a2b', ship);
  }

  // Sails (z = 1, just in front of the masts)
  function sail(x1, x2, y1, y2) {
    for (let x = x1; x <= x2; x++) {
      for (let y = y1; y <= y2; y++) {
        voxel(x, y, 1, ((x + y) % 2 === 0) ? '#ffffff' : '#f1f3e8', ship);
      }
    }
  }
  sail(-2, 2, 6, 11);   // main
  sail(-6, -2, 5, 9);   // fore
  sail(2, 6, 5, 9);    // aft

  // Ropes
  addLine(0, 12, 0, 7, 3, 0, '#4a3a2a', ship);
  addLine(0, 12, 0, -7, 3, 0, '#4a3a2a', ship);
  addLine(-4, 10, 0, -7, 3, 0, '#4a3a2a', ship);
  addLine(4, 10, 0, 7, 3, 0, '#4a3a2a', ship);

  // Cabin
  for (let x = -2; x <= 2; x++) {
    for (let z = -1; z <= 1; z++) {
      const window = (z === 1 || z === -1) && x % 2 === 0;
      voxel(x, 4, z, window ? '#7fc8e8' : '#ffffff', ship);
    }
  }
  for (let x = -1; x <= 1; x++) for (let z = -1; z <= 1; z++) voxel(x, 5, z, '#6b4a2b', ship);

  // Crew, cannons, lifeboats
  voxel(-3, 4, 0, '#1e7bbf', ship); voxel(-3, 5, 0, '#f2c9a0', ship);
  voxel(3, 4, 0, '#c94a3a', ship); voxel(3, 5, 0, '#f2c9a0', ship);
  [-2, 0, 2].forEach(x => { voxel(x, 4, 2, '#333333', ship); voxel(x, 4, -2, '#333333', ship); });
  voxel(-4, 4, 2, '#ffffff', ship); voxel(-4, 4, -2, '#ffffff', ship);
  voxel(4, 4, 2, '#ffffff', ship); voxel(4, 4, -2, '#ffffff', ship);

  // Flag
  voxel(0, 13, 0, '#e33a2e', ship);
  voxel(1, 13, 0, '#e33a2e', ship);

  // ---------- Small boats ----------
  const smallBoats = [];
  function smallBoat(x, z, phase) {
    const g = new THREE.Group();
    for (let bx = -2; bx <= 2; bx++) {
      const half = Math.abs(bx) === 2 ? 0 : 1;
      for (let bz = -half; bz <= half; bz++) {
        voxel(bx, 1, bz, '#8b2f2f', g);
        voxel(bx, 2, bz, '#d9b38c', g);
      }
    }
    for (let y = 3; y <= 5; y++) voxel(0, y, 0, '#6b4a2b', g);
    for (let sx = -1; sx <= 1; sx++) for (let sy = 4; sy <= 5; sy++) voxel(sx, sy, 1, '#ffffff', g);
    g.position.set(x, 0, z);
    scene.add(g);
    smallBoats.push({ group: g, phase });
  }
  smallBoat(-14, 0, 0);
  smallBoat(13, -3, 1.3);

  // Buoy
  const buoy = voxel(10, 0, -8, '#e33a2e');

  // ---------- Clouds ----------
  const clouds = [];
  function makeCloud(x, y, z) {
    const g = new THREE.Group();
    [[0,0,0],[1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[1,0,1],[-1,0,-1],[0,1,0]].forEach(o => voxel(o[0], o[1], o[2], '#ffffff', g));
    g.position.set(x, y, z);
    scene.add(g);
    clouds.push(g);
  }
  makeCloud(-15, 15, -5);
  makeCloud(5, 16, 3);
  makeCloud(18, 14, -8);
  makeCloud(-8, 17, 10);
  makeCloud(12, 16, 12);

  // ---------- Camera controls (mouse / touch) ----------
  let theta = 0.85, phi = 1.05, radius = 32;
  let autoRotate = false, sunset = false;
  const target = new THREE.Vector3(0, 2.5, 0);

  function updateCamera() {
    camera.position.set(
      target.x + radius * Math.sin(phi) * Math.cos(theta),
      target.y + radius * Math.cos(phi),
      target.z + radius * Math.sin(phi) * Math.sin(theta)
    );
    camera.lookAt(target);
  }
  updateCamera();

  let dragging = false, lastX = 0, lastY = 0;
  renderer.domElement.addEventListener('pointerdown', e => {
    dragging = true; lastX = e.clientX; lastY = e.clientY;
    try { renderer.domElement.setPointerCapture(e.pointerId); } catch (err) {}
  });
  renderer.domElement.addEventListener('pointermove', e => {
    if (!dragging) return;
    theta -= (e.clientX - lastX) * 0.005;
    phi -= (e.clientY - lastY) * 0.005;
    phi = Math.max(0.3, Math.min(1.35, phi));
    lastX = e.clientX; lastY = e.clientY;
  });
  renderer.domElement.addEventListener('pointerup', () => dragging = false);
  renderer.domElement.addEventListener('pointercancel', () => dragging = false);
  renderer.domElement.addEventListener('wheel', e => {
    e.preventDefault();
    radius = Math.max(15, Math.min(55, radius * (1 + Math.sign(e.deltaY) * 0.08)));
  }, { passive: false });

  // ---------- Buttons ----------
  document.getElementById('resetBtn').addEventListener('click', () => {
    theta = 0.85; phi = 1.05; radius = 32;
  });

  const autoBtn = document.getElementById('autoBtn');
  autoBtn.addEventListener('click', () => {
    autoRotate = !autoRotate;
    autoBtn.classList.toggle('active', autoRotate);
    autoBtn.textContent = autoRotate ? 'Stop Auto-Rotate' : 'Auto-Rotate';
  });

  const sunsetBtn = document.getElementById('sunsetBtn');
  sunsetBtn.addEventListener('click', () => {
    sunset = !sunset;
    sunsetBtn.classList.toggle('active', sunset);
    sunsetBtn.textContent = sunset ? 'Day' : 'Sunset';
    if (sunset) {
      scene.background.set(0xff9a3d);
      scene.fog.color.set(0xff9a3d);
      hemi.color.set(0xffd9a0); hemi.groundColor.set(0x6a4a35);
      sun.color.set(0xffa040);
    } else {
      scene.background.set(0x8ec9e8);
      scene.fog.color.set(0x8ec9e8);
      hemi.color.set(0xbfe8ff); hemi.groundColor.set(0x6a8a55);
      sun.color.set(0xffffff);
    }
  });

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  // ---------- Animation ----------
  function animate() {
    const t = performance.now() / 1000;

    if (autoRotate) theta += 0.0025;

    waterVoxels.forEach((mesh, i) => {
      mesh.position.y = Math.sin(t * 1.4 + mesh.position.x * 0.5 + mesh.position.z * 0.5) * 0.12;
    });

    ship.position.y = Math.sin(t * 1.2) * 0.12;
    ship.rotation.z = Math.sin(t * 1.0) * 0.015;
    ship.rotation.x = Math.cos(t * 0.9) * 0.015;

    smallBoats.forEach(b => {
      b.group.position.y = Math.sin(t * 1.3 + b.phase) * 0.08;
    });
    buoy.position.y = Math.sin(t * 1.5) * 0.12;

    clouds.forEach(c => {
      c.position.x += 0.02;
      if (c.position.x > 28) c.position.x = -28;
    });

    updateCamera();
    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }
  animate();

  }
</script>
</body>
</html>
```