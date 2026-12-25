Paste this entire file into one `.html` file and open it in Chrome. It uses Three.js from a CDN, and the scene is fully mouse-controlled (drag to orbit, scroll to zoom).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voxel Harbor — Sailing Ship</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; overflow: hidden; font-family: Arial, Helvetica, sans-serif; background: #87c5e8; }
  canvas { display: block; }
  #panel {
    position: fixed; top: 16px; left: 16px; z-index: 10;
    background: rgba(255,255,255,0.88); border: 1px solid rgba(0,0,0,0.15);
    border-radius: 12px; padding: 14px 16px; max-width: 340px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.18);
  }
  #panel h1 { margin: 0 0 6px; font-size: 22px; color: #173d5a; }
  #panel p { margin: 0 0 8px; font-size: 14px; line-height: 1.45; color: #334155; }
  #panel .hint { font-size: 13px; color: #5a6b7a; }
  #controls {
    position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%);
    z-index: 10; display: flex; gap: 8px; flex-wrap: wrap; justify-content: center;
  }
  button {
    border: 1px solid rgba(0,0,0,0.15); background: rgba(255,255,255,0.92);
    border-radius: 999px; padding: 9px 14px; font-size: 14px; cursor: pointer;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  }
  button:hover { background: #dbeafe; }
  button.active { background: #2563eb; color: white; }
</style>
</head>
<body>

<div id="panel">
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p>A 3D voxel harbor scene: a bobbing sailing ship, wooden pier, lighthouse, houses, trees, clouds, and seagulls.</p>
  <p class="hint"><b>Mouse:</b> drag to orbit &nbsp;•&nbsp; scroll to zoom &nbsp;•&nbsp; right-drag to pan</p>
</div>

<div id="controls">
  <button id="viewFront">Ship Front</button>
  <button id="viewHarbor">Harbor</button>
  <button id="viewTop">Top View</button>
  <button id="viewClose">Ship Close</button>
  <button id="autoRotate">Auto-Rotate: Off</button>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

<script>
  // ---------- Voxel data ----------
  const staticVoxels = [];
  const shipVoxels = [];
  const cloudVoxels = [];

  function add(list, x, y, z, color) {
    list.push({ x, y, z, c: color });
  }

  function fill(list, x0, y0, z0, x1, y1, z1, color) {
    for (let x = x0; x <= x1; x++)
      for (let y = y0; y <= y1; y++)
        for (let z = z0; z <= z1; z++)
          add(list, x, y, z, color);
  }

  function line(list, x1, y1, z1, x2, y2, z2, color) {
    const steps = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1), Math.abs(z2 - z1));
    if (steps === 0) return;
    for (let i = 0; i <= steps; i++) {
      add(list,
        Math.round(x1 + (x2 - x1) * i / steps),
        Math.round(y1 + (y2 - y1) * i / steps),
        Math.round(z1 + (z2 - z1) * i / steps),
        color);
    }
  }

  // ---------- Water ----------
  const waterCols = [0x2e7fb8, 0x358fb8, 0x2a6fa8, 0x3fa0c8];
  for (let x = -32; x <= 32; x++) {
    for (let z = -22; z <= 11; z++) {
      add(staticVoxels, x, 0, z, waterCols[Math.abs(x * 7 + z * 13) % 4]);
      const inPier = x >= -5 && x <= 5 && z >= 2 && z <= 11;
      if (!inPier && (x * 3 + z * 5) % 17 === 0) {
        add(staticVoxels, x, 1, z, 0x4bb0d8); // wave bump
      }
    }
  }

  // ---------- Land, sand and quay ----------
  fill(staticVoxels, -32, 1, 12, 32, 1, 14, 0xe8d29a); // sand
  const grassCols = [0x5aa84a, 0x4f9e3f, 0x62b455];
  for (let x = -32; x <= 32; x++) {
    for (let z = 15; z <= 28; z++) {
      add(staticVoxels, x, 1, z, grassCols[Math.abs(x + z * 3) % 3]);
    }
  }
  fill(staticVoxels, -32, 2, 12, 32, 2, 12, 0x8d8d8d); // quay wall top

  // ---------- Pier ----------
  fill(staticVoxels, -4, 1, 2, 4, 1, 11, 0x8a5a2e);
  for (let z = 2; z <= 11; z += 3) {
    fill(staticVoxels, -4, 2, z, -4, 3, z, 0x5e3d1f);
    fill(staticVoxels,  4, 2, z,  4, 3, z, 0x5e3d1f);
  }
  fill(staticVoxels, -2, 2, 4, -1, 2, 4, 0xbd8a4a);
  fill(staticVoxels,  3, 2, 7,  3, 3, 7, 0x8a5a2e);
  fill(staticVoxels, -3, 2, 8, -2, 2, 8, 0xbd8a4a);

  // ---------- Buildings ----------
  function house(x, z, w, d, wall, roof, h) {
    fill(staticVoxels, x, 2, z, x + w - 1, 2 + h - 1, z + d - 1, wall);
    add(staticVoxels, x + 1, 3, z - 1, 0xffe9a0);
    add(staticVoxels, x + w - 2, 3, z - 1, 0xffe9a0);
    add(staticVoxels, x + Math.floor(w / 2), 2, z - 1, 0x6b4226);

    let inset = 0;
    while (true) {
      const x0 = x + inset, x1 = x + w - 1 - inset;
      const z0 = z + inset, z1 = z + d - 1 - inset;
      if (x0 > x1 || z0 > z1) break;
      fill(staticVoxels, x0, 2 + h + inset, z0, x1, 2 + h + inset, z1, roof);
      inset++;
      if (inset >= 4) break;
    }
    add(staticVoxels, x + 1, 2 + h + 2, z + 1, 0x8d8d8d);
  }

  house(-24, 19, 6, 5, 0xf2e6d5, 0x8a3b2e, 4);
  house(-17, 20, 5, 4, 0xe8d8b0, 0x4a6a8a, 3);
  house(-11, 19, 6, 5, 0xfde8c0, 0x9a4a3a, 4);
  house(-4, 20, 5, 4, 0xdce8f0, 0x5a7a3a, 3);
  house(3, 19, 6, 5, 0xf0d0c0, 0x6a3a6a, 4);
  house(9, 20, 5, 4, 0xfff0d8, 0x3a5a9a, 3);
  house(24, 19, 6, 5, 0xe8e0d0, 0x7a4a2e, 4);

  function tree(x, z) {
    fill(staticVoxels, x, 2, z, x, 4, z, 0x6b4226);
    for (let dx = -1; dx <= 1; dx++)
      for (let dz = -1; dz <= 1; dz++)
        for (let y = 5; y <= 7; y++) {
          if (y === 7 && Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;
          add(staticVoxels, x + dx, y, z + dz, y === 7 ? 0x4fa844 : 0x5fb34e);
        }
  }
  tree(-20, 24); tree(-6, 24); tree(6, 24); tree(22, 24);
  tree(-28, 17); tree(28, 17); tree(-14, 25); tree(14, 25);

  function lighthouse(x, z) {
    for (let y = 2; y <= 10; y++) {
      const c = (Math.floor((y - 2) / 2) % 2 === 0) ? 0xf5f5f5 : 0xd43a2e;
      fill(staticVoxels, x - 1, y, z - 1, x + 1, y, z + 1, c);
    }
    fill(staticVoxels, x - 1, 11, z - 1, x + 1, 11, z + 1, 0x333333);
    add(staticVoxels, x, 12, z, 0xffd94a);
    fill(staticVoxels, x - 1, 13, z - 1, x + 1, 13, z + 1, 0xb03030);
    add(staticVoxels, x, 14, z, 0xb03030);
  }
  lighthouse(16, 22);

  function lamp(x, z) {
    fill(staticVoxels, x, 2, z, x, 4, z, 0x222222);
    add(staticVoxels, x, 5, z, 0xffd94a);
    add(staticVoxels, x, 6, z, 0x222222);
  }
  lamp(-20, 13); lamp(-12, 13); lamp(0, 13); lamp(12, 13); lamp(20, 13);

  fill(staticVoxels, -14, 2, 13, -13, 3, 13, 0xb98a4e);
  fill(staticVoxels, 14, 2, 13, 15, 3, 13, 0xb98a4e);
  add(staticVoxels, 12, 1, -6, 0xd33a2e); // buoys
  add(staticVoxels, -14, 1, -8, 0xd33a2e);
  add(staticVoxels, 18, 1, -12, 0xd33a2e);

  function smallBoat(x, z) {
    fill(staticVoxels, x, 0, z, x + 4, 0, z + 2, 0x6b3a1f);
    fill(staticVoxels, x, 1, z, x + 4, 1, z + 2, 0x8a4a2a);
    fill(staticVoxels, x + 2, 2, z + 1, x + 2, 5, z + 1, 0x5a3a20);
    fill(staticVoxels, x + 1, 3, z + 1, x + 2, 4, z + 1, 0xffffff);
  }
  smallBoat(10, 5);
  smallBoat(-13, 5);

  // ---------- Sailing ship ----------
  for (let x = -9; x <= 8; x++) {
    let half = 3;
    if (x >= 6 && x <= 7) half = 2;
    if (x === 8) half = 1;
    fill(shipVoxels, x, 0, -half, x, 0, half, 0x5a3020);
    fill(shipVoxels, x, 1, -half, x, 1, half, 0x7a3a26);
    const half2 = half > 1 ? half - 1 : 1;
    fill(shipVoxels, x, 2, -half2, x, 2, half2, 0x8a4a2e);
    const deckHalf = x <= 5 ? 2 : 1;
    fill(shipVoxels, x, 3, -deckHalf, x, 3, deckHalf, 0xc89a5a);
  }
  add(shipVoxels, 9, 0, 0, 0x5a3020); add(shipVoxels, 9, 1, 0, 0x7a3a26);
  add(shipVoxels, 9, 2, 0, 0x8a4a2e); add(shipVoxels, 10, 1, 0, 0x5a3020);
  add(shipVoxels, -10, 0, 0, 0x5a3020); add(shipVoxels, -10, 1, 0, 0x7a3a26);
  add(shipVoxels, -10, 2, 0, 0x8a4a2e);

  fill(shipVoxels, -8, 4, -2, 7, 4, -2, 0x5a3020);
  fill(shipVoxels, -8, 4,  2, 7, 4,  2, 0x5a3020);

  fill(shipVoxels, -8, 4, -1, -5, 6, 1, 0xf5f0e6);
  fill(shipVoxels, -9, 7, -2, -4, 7, 2, 0x6b4226);
  add(shipVoxels, -7, 5, -2, 0xffe9a0); add(shipVoxels, -6, 5, -2, 0xffe9a0);
  add(shipVoxels, -7, 5,  2, 0xffe9a0); add(shipVoxels, -6, 5,  2, 0xffe9a0);

  fill(shipVoxels, 4, 4, -1, 6, 5, 1, 0xf5f0e6);
  fill(shipVoxels, 3, 6, -2, 7, 6, 2, 0x6b4226);

  fill(shipVoxels, 2, 4, -2, 2, 5, -2, 0x8a5a2e);
  fill(shipVoxels, -3, 4, 2, -2, 5, 2, 0xbd8a4a);
  add(shipVoxels, 2, 4, 1, 0x2a5a9a); add(shipVoxels, 2, 5, 1, 0xf0c8a0);
  add(shipVoxels, -2, 4, -1, 0xa03a2e); add(shipVoxels, -2, 5, -1, 0xf0c8a0);

  // Masts and yards
  fill(shipVoxels, 0, 4, 0, 0, 19, 0, 0x5a3a20);
  fill(shipVoxels, -6, 4, 0, -6, 16, 0, 0x5a3a20);
  fill(shipVoxels, 6, 4, 0, 6, 15, 0, 0x5a3a20);
  fill(shipVoxels, -4, 17, 0, 4, 17, 0, 0x5a3a20);
  fill(shipVoxels, -4, 11, 0, 4, 11, 0, 0x5a3a20);
  fill(shipVoxels, -9, 10, 0, -5, 10, 0, 0x5a3a20);
  fill(shipVoxels, 0, 20, 0, 2, 20, 0, 0xd33a2e);
  fill(shipVoxels, -6, 17, 0, -4, 17, 0, 0xd33a2e);
  fill(shipVoxels, 6, 16, 0, 8, 16, 0, 0xd33a2e);

  // Main sail
  for (let y = 12; y <= 17; y++) {
    let x0 = -4, x1 = 4;
    if (y === 17) { x0 = -3; x1 = 3; }
    for (let x = x0; x <= x1; x++) {
      if (x === 0) continue;
      add(shipVoxels, x, y, 0, (x === x0 || x === x1) ? 0xdcd6c8 : 0xf5f0e6);
    }
  }
  // Rear sail
  for (let y = 10; y <= 15; y++) {
    let x0 = -9, x1 = -5;
    if (y === 15) { x0 = -8; x1 = -6; }
    for (let x = x0; x <= x1; x++) {
      if (x === -6) continue;
      add(shipVoxels, x, y, 0, (x === x0 || x === x1) ? 0xdcd6c8 : 0xf5f0e6);
    }
  }
  // Triangular jib sail
  for (let y = 10; y <= 15; y++) {
    const xMax = Math.round((y - 10) * 6 / 5);
    for (let x = 0; x <= xMax; x++) {
      if (x === 0 || x === 6) continue;
      add(shipVoxels, x, y, 0, 0xf5f0e6);
    }
  }

  // Rigging
  line(shipVoxels, 0, 19, 0, 9, 3, 0, 0x222222);
  line(shipVoxels, 0, 19, 0, -9, 3, 0, 0x222222);
  line(shipVoxels, 6, 15, 0, 9, 3, 0, 0x222222);
  line(shipVoxels, -6, 16, 0, -10, 3, 0, 0x222222);

  // ---------- Clouds ----------
  function cloud(cx, cy, cz) {
    fill(cloudVoxels, cx, cy, cz, cx + 5, cy, cz + 2, 0xffffff);
    fill(cloudVoxels, cx + 1, cy + 1, cz, cx + 4, cy + 1, cz + 1, 0xffffff);
  }
  cloud(-22, 22, -12); cloud(-6, 25, -16); cloud(12, 24, -8);
  cloud(20, 26, 8); cloud(-18, 24, 12);

  // ---------- Scene ----------
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x87c5e8);
  scene.fog = new THREE.Fog(0xaad6f5, 60, 120);

  const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 200);
  camera.position.set(30, 18, 26);

  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);

  scene.add(new THREE.HemisphereLight(0xbfeaff, 0x6b8a5a, 0.9));
  const sun = new THREE.DirectionalLight(0xfff2d0, 1.25);
  sun.position.set(20, 30, 10);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -40; sun.shadow.camera.right = 40;
  sun.shadow.camera.top = 40; sun.shadow.camera.bottom = -40;
  scene.add(sun);

  function buildInstanced(voxels) {
    const map = new Map();
    for (const v of voxels) {
      const key = v.x + ',' + v.y + ',' + v.z;
      if (!map.has(key)) map.set(key, v);
    }
    const list = [...map.values()];
    const mesh = new THREE.InstancedMesh(
      new THREE.BoxGeometry(1, 1, 1),
      new THREE.MeshLambertMaterial(),
      list.length
    );
    const m = new THREE.Matrix4();
    list.forEach((v, i) => {
      m.makeTranslation(v.x, v.y, v.z);
      mesh.setMatrixAt(i, m);
      mesh.setColorAt(i, new THREE.Color(v.c));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }

  const staticMesh = buildInstanced(staticVoxels);
  scene.add(staticMesh);

  const shipMesh = buildInstanced(shipVoxels);
  shipMesh.position.set(0, 0.5, -2);
  scene.add(shipMesh);

  const cloudMesh = buildInstanced(cloudVoxels);
  cloudMesh.castShadow = false;
  scene.add(cloudMesh);

  // Birds
  const birds = [];
  function makeBird(radius, speed, offset, height) {
    const g = new THREE.Group();
    const mat = new THREE.MeshLambertMaterial({ color: 0x222222 });
    const body = new THREE.Mesh(new THREE.BoxGeometry(1, 0.5, 0.5), mat);
    const wL = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.2, 1), mat); wL.position.set(-1, 0.2, 0);
    const wR = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.2, 1), mat); wR.position.set( 1, 0.2, 0);
    g.add(body, wL, wR);
    scene.add(g);
    birds.push({ g, radius, speed, offset, height });
  }
  makeBird(14, 0.25, 0, 23);
  makeBird(18, 0.18, 2.5, 25);
  makeBird(12, 0.32, 4.5, 21);
  makeBird(20, 0.14, 1.2, 27);

  // ---------- Controls ----------
  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 6, 4);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.minDistance = 10;
  controls.maxDistance = 90;
  controls.maxPolarAngle = Math.PI * 0.49;

  let tween = null;
  function flyTo(px, py, pz, tx, ty, tz) {
    tween = {
      startPos: camera.position.clone(),
      endPos: new THREE.Vector3(px, py, pz),
      startTarget: controls.target.clone(),
      endTarget: new THREE.Vector3(tx, ty, tz),
      t: 0
    };
  }

  document.getElementById('viewFront').onclick = () => flyTo(20, 9, 16, 0, 8, -2);
  document.getElementById('viewHarbor').onclick = () => flyTo(28, 16, 30, 0, 6, 8);
  document.getElementById('viewTop').onclick = () => flyTo(0, 45, 8, 0, 2, 2);
  document.getElementById('viewClose').onclick = () => flyTo(10, 8, 8, 0, 8, -2);

  const autoBtn = document.getElementById('autoRotate');
  autoBtn.onclick = () => {
    controls.autoRotate = !controls.autoRotate;
    controls.autoRotateSpeed = 1.0;
    autoBtn.textContent = 'Auto-Rotate: ' + (controls.autoRotate ? 'On' : 'Off');
    autoBtn.classList.toggle('active', controls.autoRotate);
  };

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  // ---------- Animation ----------
  const clock = new THREE.Clock();
  function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime();

    shipMesh.position.y = 0.5 + Math.sin(t * 0.8) * 0.25;
    shipMesh.rotation.z = Math.sin(t * 0.6) * 0.02;
    shipMesh.rotation.x = Math.sin(t * 0.5) * 0.015;

    cloudMesh.position.x = Math.sin(t * 0.08) * 2;
    cloudMesh.position.y = Math.sin(t * 0.15) * 0.4;

    birds.forEach(b => {
      const a = t * b.speed + b.offset;
      b.g.position.set(Math.cos(a) * b.radius, b.height + Math.sin(t * 1.2 + b.offset) * 1, Math.sin(a) * b.radius + 2);
      b.g.rotation.y = -a;
    });

    if (tween) {
      tween.t += 0.04;
      const k = Math.min(tween.t, 1);
      const ease = k * k * (3 - 2 * k);
      camera.position.lerpVectors(tween.startPos, tween.endPos, ease);
      controls.target.lerpVectors(tween.startTarget, tween.endTarget, ease);
      if (k >= 1) tween = null;
    }

    controls.update();
    renderer.render(scene, camera);
  }
  animate();
</script>
</body>
</html>
```