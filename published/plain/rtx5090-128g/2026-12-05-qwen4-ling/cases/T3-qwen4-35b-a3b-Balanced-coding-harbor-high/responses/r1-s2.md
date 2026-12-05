Here's a complete, self-contained voxel harbor scene. Paste it into a file like `harbor.html` and open it in Chrome — the only external dependency is Three.js from a CDN, and mouse controls are built in (drag to orbit, scroll to zoom, and it auto-orbits gently until you grab it).

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor - A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #8ec9ee; }
  canvas { display: block; touch-action: none; }
  #info {
    position: fixed; top: 12px; left: 12px; color: #fff;
    font-family: monospace; font-size: 13px;
    background: rgba(0,0,0,0.35); padding: 8px 12px; border-radius: 8px;
    pointer-events: none; user-select: none;
  }
</style>
</head>
<body>
<div id="info">A SAILING SHIP CALLING AT A HARBOR<br>drag = orbit &nbsp;|&nbsp; scroll = zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
/* ============================================================
   VOXEL HARBOR SCENE
   ============================================================ */

// ---------- palette ----------
const C = {
  HULL:'#8b5a2b', HULL_D:'#5e3a1f', DECK:'#d9a45b', MAST:'#6b4423',
  SAIL:'#f2ede0', RED:'#c0392b', GOLD:'#f1c40f', DARKWD:'#3d2b17',
  ROPE:'#2b2b2b', PLANK_A:'#a9743c', PLANK_B:'#96652f', POST:'#4e3418',
  CRATE:'#b07b3e', BARREL:'#7a4a21', SAND:'#e2c275', STONE:'#8d9aa5',
  ROCK:'#6f7d84', WHITE:'#f5f5f5', DOOR:'#4a2f16',
  WATER:['#2e6db4','#3378c2','#2a63a8','#3b83c9','#4b93cf']
};

const sceneVox = [];   // static environment
const shipVox  = [];   // ship (bobs on the waves)

function pushV(list, x, y, z, c, s = 1) { list.push({ x, y, z, c, s }); }

function sline(list, x1,y1,z1, x2,y2,z2, c, s) {
  const n = Math.max(Math.abs(x2-x1), Math.abs(y2-y1), Math.abs(z2-z1), 1);
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    pushV(list, x1+(x2-x1)*t, y1+(y2-y1)*t, z1+(z2-z1)*t, c, s);
  }
}

/* ============================================================
   THE SHIP
   ============================================================ */
(function buildShip(){
  // --- hull: tapered at bow, squared at stern ---
  for (let x = -7; x <= 7; x++) {
    const hw = (x >= 7) ? 0 : (x >= 6) ? 1 : (x <= -7) ? 1 : 2;
    const bw = Math.max(hw - 1, 0);
    for (let z = -bw; z <= bw; z++) pushV(shipVox, x, 1, z, C.HULL_D);       // bottom
    for (let z = -hw; z <= hw; z++) pushV(shipVox, x, 2, z, C.HULL);         // side
    for (let z = -hw; z <= hw; z++)                                          // deck level
      pushV(shipVox, x, 3, z, Math.abs(z) === hw ? C.HULL : C.DECK);
  }
  pushV(shipVox, 7, 4, 0, C.HULL);                       // stem (raised bow)
  pushV(shipVox, -8, 1, 0, C.HULL_D, 0.8);               // rudder

  // bulwarks (gunwale rail)
  for (let x = -6; x <= 6; x++) {
    pushV(shipVox, x, 4,  2, C.HULL);
    pushV(shipVox, x, 4, -2, C.HULL);
  }

  // stern castle + windows + red roof + lantern
  for (let y = 4; y <= 5; y++)
    for (let x = -7; x <= -6; x++)
      for (let z = -1; z <= 1; z++) {
        let c = C.HULL;
        if (y === 5 && x === -6) c = C.DOOR;             // window band facing forward
        pushV(shipVox, x, y, z, c);
      }
  for (let x = -7; x <= -6; x++)
    for (let z = -1; z <= 1; z++) pushV(shipVox, x, 6, z, C.RED);
  pushV(shipVox, -7, 7, 0, C.GOLD, 0.8);                 // stern lantern

  // barrels + a hatch on deck
  pushV(shipVox, -4, 4,  1, C.BARREL);
  pushV(shipVox, -4, 4, -1, C.BARREL);
  pushV(shipVox,  1, 3,  0, C.DARKWD, 0.9);

  // bowsprit
  pushV(shipVox,  8, 3, 0, C.MAST, 0.7);
  pushV(shipVox,  9, 4, 0, C.MAST, 0.7);
  pushV(shipVox, 10, 5, 0, C.MAST, 0.7);

  // masts
  for (let y = 4; y <= 13; y++) pushV(shipVox, -1, y, 0, C.MAST);  // main
  for (let y = 4; y <= 12; y++) pushV(shipVox,  4, y, 0, C.MAST);  // fore

  // main sail (with a slight belly) + yardarm
  for (let y = 6; y <= 11; y++) {
    const hwS = (y <= 8) ? 3 : 2;
    for (let z = -hwS; z <= hwS; z++) {
      const dx = Math.abs(z) <= 1 ? 1 : 0;
      pushV(shipVox, -1 + dx, y, z, C.SAIL);
    }
  }
  for (let z = -4; z <= 4; z++) pushV(shipVox, -1, 12, z, C.DARKWD);

  // fore sail + yardarm
  for (let y = 6; y <= 9; y++)
    for (let z = -2; z <= 2; z++) {
      const dx = Math.abs(z) <= 1 ? 1 : 0;
      pushV(shipVox, 4 + dx, y, z, C.SAIL);
    }
  for (let z = -3; z <= 3; z++) pushV(shipVox, 4, 10, z, C.DARKWD);

  // rigging + jib
  sline(shipVox, -1, 13, 0,  9, 4, 0, C.ROPE, 0.12);    // forestay
  sline(shipVox, -1, 13, 0, -7, 4, 0, C.ROPE, 0.12);    // backstay
  sline(shipVox, 10, 5, 0,  4, 12, 0, C.SAIL, 0.3);     // jib sheet line

  // flags
  pushV(shipVox, 0, 14, 0, C.RED, 0.9);  pushV(shipVox, 1, 14, 0, C.RED, 0.7);
  pushV(shipVox, 5, 13, 0, C.RED, 0.8);  pushV(shipVox, 6, 13, 0, C.RED, 0.6);
})();

/* ============================================================
   THE HARBOR (environment)
   ============================================================ */
const waterSkip = new Set();     // "x,z" keys where water must not be placed
const IC = { x: -25, z: -13 };   // lighthouse island centre

(function buildHarbor(){
  // --- pier deck ---
  for (let x = -20; x <= 8; x++)
    for (let z = -11; z <= -9; z++)
      pushV(sceneVox, x, 2, z, (x % 2 === 0) ? C.PLANK_A : C.PLANK_B);

  // --- pier posts + cross beams ---
  for (let x = -20; x <= 8; x += 4) {
    for (const z of [-11, -9]) {
      pushV(sceneVox, x, 1, z, C.POST);
      pushV(sceneVox, x, 0, z, C.POST);
      waterSkip.add(x + ',' + z);
    }
    for (let z = -11; z <= -9; z++) pushV(sceneVox, x, 1, z, C.POST);
  }

  // --- bollards ---
  for (const bx of [-16, -8, 0, 6]) pushV(sceneVox, bx, 2.85, -10, C.DARKWD, 0.7);

  // --- lamp posts ---
  for (const lx of [-18, 2]) {
    for (let y = 3; y <= 5; y++) pushV(sceneVox, lx, y, -10, C.ROPE, 0.5);
  }

  // --- crates ---
  function crate(x0, y0, z0, n = 2) {
    for (let y = y0; y < y0 + n; y++)
      for (let x = x0; x < x0 + n; x++)
        for (let z = z0; z < z0 + n; z++) pushV(sceneVox, x, y, z, C.CRATE);
  }
  crate(-15, 3, -11);  crate(-15, 5, -11, 1);
  crate( -2, 3, -11);

  // --- barrels ---
  for (const [bx, bz] of [[-10,-10],[-9,-10],[5,-10]])
    for (let y = 3; y <= 4; y++) pushV(sceneVox, bx, y, bz, C.BARREL);

  // --- crane over the water ---
  for (let y = 3; y <= 7; y++) pushV(sceneVox, 7, y, -10, C.DARKWD, 0.8);
  for (let z = -9; z <= -6; z++) pushV(sceneVox, 7, 7, z, C.DARKWD, 0.8);
  sline(sceneVox, 7, 6.5, -6, 7, 4.6, -6, C.ROPE, 0.12);
  crate(6, 3, -7);

  // --- mooring ropes: ship -> pier ---
  sline(sceneVox, -6, 4, -2.2, -6, 3, -8.8, C.ROPE, 0.13);
  sline(sceneVox,  6, 4, -2.2,  6, 3, -8.8, C.ROPE, 0.13);

  // --- lighthouse island ---
  for (let x = IC.x - 5; x <= IC.x + 5; x++)
    for (let z = IC.z - 5; z <= IC.z + 5; z++) {
      const d2 = (x - IC.x) ** 2 + (z - IC.z) ** 2;
      if (d2 <= 12) pushV(sceneVox, x, 0, z, C.SAND);
      if (d2 <= 2)  pushV(sceneVox, x, 1, z, C.STONE);
    }
  pushV(sceneVox, IC.x + 4, 1, IC.z + 2, C.ROCK, 0.8);
  pushV(sceneVox, IC.x - 3, 1, IC.z - 3, C.ROCK, 0.9);

  // --- lighthouse tower (white/red bands, cut-corner cylinder) ---
  for (let y = 2; y <= 9; y++)
    for (let dx = -1; dx <= 1; dx++)
      for (let dz = -1; dz <= 1; dz++) {
        if (Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;   // cut corners
        let c = (y % 4 < 2) ? C.WHITE : C.RED;
        if (y === 2 && dx === 0 && dz === 1) c = C.DOOR;          // door
        pushV(sceneVox, IC.x + dx, y, IC.z + dz, c);
      }
  for (let dx = -1; dx <= 1; dx++)                                // gallery
    for (let dz = -1; dz <= 1; dz++)
      pushV(sceneVox, IC.x + dx, 10, IC.z + dz, C.DARKWD);

  // --- seagulls & clouds ---
  function bird(x, y, z) {
    pushV(sceneVox, x, y, z, C.WHITE, 0.45);
    pushV(sceneVox, x - 0.5, y + 0.1, z, '#dddddd', 0.3);
    pushV(sceneVox, x + 0.5, y + 0.1, z, '#dddddd', 0.3);
  }
  bird(-14, 14, -3); bird(10, 16, 6); bird(19, 11, -2);

  function cloud(cx, cy, cz) {
    for (const [dx, dy, dz] of [[0,0,0],[1,0,0],[2,0,0],[3,0,0],[1,0,1],[2,1,0]])
      pushV(sceneVox, cx + dx, cy + dy, cz + dz, C.WHITE);
  }
  cloud(-12, 26, -28); cloud(16, 30, -18); cloud(2, 24, 12);
})();

/* ---------- water (with gaps for the island and pier posts) ---------- */
(function buildWater(){
  for (let x = -45; x <= 45; x++)
    for (let z = -35; z <= 35; z++) {
      if (waterSkip.has(x + ',' + z)) continue;
      if ((x - IC.x) ** 2 + (z - IC.z) ** 2 <= 14) continue;
      const c = C.WATER[Math.floor(Math.random() * C.WATER.length)];
      pushV(sceneVox, x, 0, z, c);
    }
})();

/* ============================================================
   RENDERER / SCENE
   ============================================================ */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ec9ee);
scene.fog = new THREE.Fog(0x8ec9ee, 90, 260);

const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 500);

// lights
scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x2a5f8f, 0.85));
const sun = new THREE.DirectionalLight(0xfff1d6, 0.95);
sun.position.set(45, 70, 30);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -70, right: 70, top: 70, bottom: -70, near: 1, far: 220 });
scene.add(sun);

const lampLight = new THREE.PointLight(0xffcf5e, 1.0, 45);
lampLight.position.set(IC.x, 11.4, IC.z);
scene.add(lampLight);

// sun disc in the sky
const sunDisc = new THREE.Mesh(
  new THREE.SphereGeometry(6, 16, 16),
  new THREE.MeshBasicMaterial({ color: 0xffe066 })
);
sunDisc.position.set(-70, 60, -110);
scene.add(sunDisc);

/* ---------- voxel -> instanced meshes ---------- */
function buildMeshes(vox, parent) {
  const byColor = new Map();
  for (const v of vox) {
    let arr = byColor.get(v.c);
    if (!arr) { arr = []; byColor.set(v.c, arr); }
    arr.push(v);
  }
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const pos = new THREE.Vector3(), quat = new THREE.Quaternion(), scl = new THREE.Vector3();
  const M = new THREE.Matrix4();
  for (const [c, arr] of byColor) {
    const mesh = new THREE.InstancedMesh(
      geo, new THREE.MeshLambertMaterial({ color: c }), arr.length);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    arr.forEach((v, i) => {
      pos.set(v.x, v.y, v.z);
      scl.set(v.s, v.s, v.s);
      M.compose(pos, quat, scl);
      mesh.setMatrixAt(i, M);
    });
    parent.add(mesh);
  }
}

const shipGroup = new THREE.Group();
buildMeshes(shipVox, shipGroup);
scene.add(shipGroup);
buildMeshes(sceneVox, scene);

// glowing lamp boxes (basic material so they "glow")
const lampGlow = new THREE.Mesh(
  new THREE.BoxGeometry(1.5, 1.5, 1.5),
  new THREE.MeshBasicMaterial({ color: 0xffd966 })
);
lampGlow.position.set(IC.x, 11.4, IC.z);
scene.add(lampGlow);

const roof = new THREE.Mesh(
  new THREE.BoxGeometry(2, 1, 2),
  new THREE.MeshLambertMaterial({ color: 0xc0392b })
);
roof.position.set(IC.x, 12.5, IC.z);
roof.rotation.y = Math.PI / 4;
roof.castShadow = true;
scene.add(roof);

// small pier lamp glows
for (const lx of [-18, 2]) {
  const g = new THREE.Mesh(
    new THREE.BoxGeometry(0.8, 0.8, 0.8),
    new THREE.MeshBasicMaterial({ color: 0xffe9a3 })
  );
  g.position.set(lx, 5.9, -10);
  scene.add(g);
}

/* ============================================================
   MOUSE / TOUCH CONTROLS (orbit + zoom)
   ============================================================ */
const target = new THREE.Vector3(0, 4, -2);
let theta = 0.55, phi = 1.12, radius = 58, autoOrbit = true;
let dragging = false, lastX = 0, lastY = 0;

function updateCamera() {
  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.sin(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.cos(theta)
  );
  camera.lookAt(target);
}

const el = renderer.domElement;
el.addEventListener('pointerdown', e => {
  dragging = true; autoOrbit = false; lastX = e.clientX; lastY = e.clientY;
  el.setPointerCapture(e.pointerId);
});
el.addEventListener('pointermove', e => {
  if (!dragging) return;
  theta -= (e.clientX - lastX) * 0.005;
  phi   -= (e.clientY - lastY) * 0.005;
  phi = Math.max(0.25, Math.min(1.45, phi));
  lastX = e.clientX; lastY = e.clientY;
});
el.addEventListener('pointerup', () => dragging = false);
el.addEventListener('wheel', e => {
  e.preventDefault();
  radius = Math.max(15, Math.min(160, radius * Math.exp(e.deltaY * 0.001)));
}, { passive: false });

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ============================================================
   ANIMATION LOOP
   ============================================================ */
const clock = new THREE.Clock();
function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  if (autoOrbit) theta += 0.0018;

  // ship bobbing on the swell
  shipGroup.position.y = 0.16 * Math.sin(t * 1.2);
  shipGroup.rotation.z = 0.030 * Math.sin(t * 0.9);
  shipGroup.rotation.x = 0.022 * Math.sin(t * 1.1 + 1.3);

  // lighthouse lamp pulse
  const p = 1 + 0.15 * Math.sin(t * 3);
  lampGlow.scale.set(p, p, p);
  lampLight.intensity = 0.9 + 0.3 * Math.sin(t * 3);

  updateCamera();
  renderer.render(scene, camera);
}
updateCamera();
animate();
</script>
</body>
</html>
```

**What's in the scene:**
- **Sailing ship** — tapered hull with stern castle, bulwarks, bowsprit, two masts with billowing square sails, rigging lines, jib, red pennants, stern lantern, and cargo barrels on deck. It gently **bobs and rolls** on the swell.
- **Harbor** — a long plank pier on posts with crates, barrels, bollards, lamp posts, a working-looking **davit crane** lowering a crate over the water, and mooring ropes tying the ship to the dock.
- **Lighthouse island** — a striped red/white tower with a door, gallery, and a **pulsing glowing lamp** with a real point light.
- **Atmosphere** — varied-blue water, soft shadows, fog, a sun disc, voxel clouds, and a few seagulls.

**Controls:** drag with the mouse to orbit, scroll to zoom. It slowly auto-orbits on load until you first click. Everything is batched into `InstancedMesh` per color, so it stays fast (~7k voxels, a handful of draw calls) even with shadows enabled.