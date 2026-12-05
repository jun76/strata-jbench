Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome (it needs internet access once, to pull Three.js from a CDN):

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at the Port</title>
<style>
  body { margin: 0; overflow: hidden; background: #000; }
  #info {
    position: absolute; top: 12px; left: 12px; color: #fff;
    font-family: 'Segoe UI', sans-serif; font-size: 14px;
    background: rgba(0,0,0,0.35); padding: 8px 14px; border-radius: 8px;
    pointer-events: none; text-shadow: 0 1px 2px #000;
  }
</style>
</head>
<body>
<div id="info">⛵ <b>Voxel Harbor</b> — drag to orbit &nbsp;•&nbsp; scroll to zoom &nbsp;•&nbsp; right-drag to pan</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

<script>
if (!window.THREE) {
  document.getElementById('info').innerText = 'Could not load Three.js — please check your internet connection.';
} else {
(function () {
  // ---------- Renderer / Scene / Camera ----------
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x8ecfef);
  scene.fog = new THREE.Fog(0x8ecfef, 70, 190);

  const camera = new THREE.PerspectiveCamera(55, innerWidth / innerHeight, 0.1, 500);
  camera.position.set(34, 24, 34);

  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(innerWidth, innerHeight);
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);

  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.target.set(2, 4, 0);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.minDistance = 10;
  controls.maxDistance = 130;
  controls.maxPolarAngle = Math.PI * 0.495;

  // ---------- Lights ----------
  scene.add(new THREE.HemisphereLight(0xcfe6ff, 0x2f6fa8, 0.65));
  const sun = new THREE.DirectionalLight(0xfff2d8, 1.0);
  sun.position.set(60, 80, -50);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -60; sun.shadow.camera.right = 60;
  sun.shadow.camera.top = 60;   sun.shadow.camera.bottom = -60;
  sun.shadow.camera.near = 1;   sun.shadow.camera.far = 250;
  scene.add(sun);

  // ---------- Voxel helpers ----------
  const boxGeo = new THREE.BoxGeometry(1, 1, 1);
  const matCache = {};
  function mat(color) {
    if (!matCache[color]) matCache[color] = new THREE.MeshLambertMaterial({ color });
    return matCache[color];
  }
  function vox(x, y, z, color, opts) {
    opts = opts || {};
    const m = new THREE.Mesh(boxGeo, mat(color));
    m.position.set(x, y, z);
    if (opts.cast) m.castShadow = true;
    if (opts.receive) m.receiveShadow = true;
    (opts.parent || scene).add(m);
    return m;
  }

  // ---------- Seabed ----------
  const bed = new THREE.Mesh(new THREE.BoxGeometry(320, 2, 320), mat(0x0c3f66));
  bed.position.y = -3;
  scene.add(bed);

  // ---------- Animated water ----------
  const waterTiles = [];
  const waterCols = [0x1a6fb5, 0x1e78c2, 0x2183cf, 0x16619f, 0x2a8ed6];
  for (let x = -22; x <= 11; x++) {
    for (let z = -22; z <= 22; z++) {
      const c = waterCols[(Math.random() * waterCols.length) | 0];
      const m = vox(x, 0, z, c, { receive: true });
      waterTiles.push(m);
    }
  }

  // ---------- Stone quay ----------
  const stoneCols = [0x9aa0a8, 0x878d96, 0x7b818a];
  for (let z = -22; z <= 22; z++) {
    for (let x = 12; x <= 24; x++) {
      vox(x, 2, z, stoneCols[(Math.random() * 3) | 0], { receive: true });
    }
    for (let y = 0; y <= 1; y++) vox(12, y, z, 0x6d737c, { cast: true, receive: true });
  }

  // ---------- Wooden pier ----------
  for (let x = 4; x <= 11; x++)
    for (let z = 3; z <= 5; z++)
      vox(x, 2, z, (x % 2 ? 0x8f6b3f : 0x7d5c35), { cast: true, receive: true });
  [[4,3],[7,3],[11,3],[4,5],[7,5],[11,5],[11,4]].forEach(function (p) {
    for (let y = 0; y <= 1; y++) vox(p[0], y, p[1], 0x4e3822, { cast: true });
  });
  // bollard
  vox(11, 3, 4, 0x2b2b2b, { cast: true });

  // ---------- Crates & barrels on the pier / quay ----------
  [[5,3,4],[6,3,4],[6,3,3],[9,3,5]].forEach(function (p) { vox(p[0],p[1],p[2],0xb9895a,{cast:true}); });
  vox(5, 4, 4, 0xa87a4d, { cast: true });
  [[10,3,3],[10,3,5]].forEach(function (p) {
    vox(p[0],p[1],p[2],0x7a5230,{cast:true});
    vox(p[0],p[1]+1,p[2],0x8a5f38,{cast:true});
  });

  // ---------- Warehouse ----------
  for (let x = 17; x <= 21; x++)
    for (let z = 8; z <= 13; z++)
      for (let y = 3; y <= 6; y++) {
        const edge = (x === 17 || x === 21 || z === 8 || z === 13);
        if (!edge) continue;
        let c = 0x8f5b45;
        if (z === 8 && x === 19 && y <= 4) c = 0x3a2a1a;                    // door
        if (z === 8 && (x === 18 || x === 20) && y === 5) c = 0x27323a;    // windows
        vox(x, y, z, c, { cast: true, receive: true });
      }
  for (let y = 7; y <= 10; y++) {
    const inset = y - 7;
    for (let x = 16 + inset; x <= 22 - inset; x++)
      for (let z = 8; z <= 13; z++)
        vox(x, y, z, 0x503c30, { cast: true });
  }

  // ---------- Lighthouse with rotating beam ----------
  const LH = { x: 14, z: 7 };
  for (let y = 3; y <= 9; y++) {
    const stripe = (Math.floor((y - 3) / 2) % 2 === 0) ? 0xe8e8e8 : 0xd23b2f;
    for (let dx = -1; dx <= 1; dx++)
      for (let dz = -1; dz <= 1; dz++)
        if (!(Math.abs(dx) === 1 && Math.abs(dz) === 1 && y < 5))
          vox(LH.x + dx, y, LH.z + dz, stripe, { cast: true });
  }
  const lampMat = new THREE.MeshBasicMaterial({ color: 0xffe98a });
  const lamp = new THREE.Mesh(boxGeo, lampMat);
  lamp.scale.set(0.9, 0.9, 0.9);
  lamp.position.set(LH.x, 10, LH.z);
  scene.add(lamp);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) vox(LH.x + dx, 11, LH.z + dz, 0x333333, { cast: true });
  vox(LH.x, 12, LH.z, 0xd23b2f, { cast: true });
  const lampLight = new THREE.PointLight(0xffdf80, 0.55, 45);
  lampLight.position.set(LH.x, 10, LH.z);
  scene.add(lampLight);

  const beamGroup = new THREE.Group();
  beamGroup.position.set(LH.x, 10, LH.z);
  const beamMat = new THREE.MeshBasicMaterial({ color: 0xfff2a8, transparent: true, opacity: 0.3 });
  [1, -1].forEach(function (s) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(14, 0.5, 0.5), beamMat);
    b.position.x = s * 7.5;
    beamGroup.add(b);
  });
  scene.add(beamGroup);

  // ---------- The sailing ship ----------
  const ship = new THREE.Group();
  scene.add(ship);
  const HULL = 0x6f4e2e, HULL_D = 0x5d4027, RED = 0x802f23, DECK = 0xa8834f, TRIM = 0x3e2a18;

  // hull
  for (let z = -5; z <= 5; z++) for (let x = -1; x <= 1; x++) vox(x, 0, z, HULL_D, { parent: ship, cast: true });
  for (let z = -6; z <= 6; z++) for (let x = -2; x <= 2; x++)
    vox(x, 1, z, Math.abs(x) === 2 ? RED : HULL, { parent: ship, cast: true });
  for (let z = -6; z <= 6; z++) for (let x = -2; x <= 2; x++) vox(x, 2, z, DECK, { parent: ship, cast: true, receive: true });
  // gunwales
  for (let z = -6; z <= 6; z++) { vox(-2, 3, z, TRIM, { parent: ship, cast: true }); vox(2, 3, z, TRIM, { parent: ship, cast: true }); }
  for (let x = -2; x <= 2; x++) { vox(x, 3, -6, TRIM, { parent: ship, cast: true }); vox(x, 3, 6, TRIM, { parent: ship, cast: true }); }
  // stern castle
  for (let z = 4; z <= 6; z++) for (let x = -2; x <= 2; x++)
    vox(x, 4, z, (z === 6 && Math.abs(x) <= 1) ? 0x7ec8e3 : HULL, { parent: ship, cast: true });
  vox(0, 5, 6, 0xffd76e, { parent: ship, cast: true }); // stern lantern
  // bowsprit
  vox(0, 3, -7, HULL_D, { parent: ship, cast: true });
  vox(0, 4, -8, HULL_D, { parent: ship, cast: true });

  // masts
  function mast(z, top) { for (let y = 3; y <= top; y++) vox(0, y, z, 0x6b4a2a, { parent: ship, cast: true }); }
  mast(-3, 12); mast(0, 15); mast(3, 10);
  // fore top platform (fighting top)
  [[-1,-3],[1,-3],[0,-4],[0,-2]].forEach(function (p) { vox(p[0], 12, p[1], TRIM, { parent: ship, cast: true }); });

  // sails (with slight forward belly)
  function sail(z, yardY, w, rows) {
    for (let x = -w; x <= w; x++) vox(x, yardY, z, 0x3a2a18, { parent: ship, cast: true });
    for (let r = 1; r <= rows; r++)
      for (let x = -w; x <= w; x++)
        vox(x, yardY - r, z - (0.45 + (x === 0 ? 0.35 : 0)), 0xf2efe6, { parent: ship, cast: true });
  }
  sail(-3, 11, 2, 3); sail(-3, 6, 2, 2);
  sail(0, 13, 3, 4);  sail(0, 7, 3, 2);
  sail(3, 9, 2, 2);

  // rigging (sagging voxel rope)
  function stay(a, b, n) {
    for (let i = 1; i < n; i++) {
      const t = i / n;
      vox(a[0] + (b[0]-a[0]) * t, a[1] + (b[1]-a[1]) * t - Math.sin(t*Math.PI)*0.5, a[2] + (b[2]-a[2]) * t, 0x2a1c10, { parent: ship });
    }
  }
  stay([0,4,-8],[0,12,-3], 9);
  stay([0,12,-3],[0,15,0], 8);
  stay([0,15,0],[0,10,3], 8);
  stay([0,10,3],[0,5,6], 8);

  // flag
  vox(0, 16, 0, TRIM, { parent: ship, cast: true });
  [[1,16],[2,16],[1,15],[2,15]].forEach(function (p) { vox(p[0], p[1], 0, 0xd23b2f, { parent: ship, cast: true }); });

  // deck cargo
  vox(-1, 3, -4, 0xb9895a, { parent: ship, cast: true });
  vox( 1, 3, -4, 0xa87a4d, { parent: ship, cast: true });
  vox( 1, 3,  2, 0x7a5230, { parent: ship, cast: true });

  ship.position.set(1, 0.45, -1);

  // ---------- Seagulls ----------
  const gulls = [];
  function makeGull(phase, radius, speed, h) {
    const g = new THREE.Group();
    const wMat = new THREE.MeshLambertMaterial({ color: 0xffffff });
    const body = new THREE.Mesh(boxGeo, wMat); body.scale.set(0.35, 0.3, 0.7); g.add(body);
    const head = new THREE.Mesh(boxGeo, wMat); head.scale.set(0.22, 0.22, 0.22); head.position.set(0, 0.22, 0.42); g.add(head);
    const wl = new THREE.Group(), wr = new THREE.Group();
    const wlM = new THREE.Mesh(boxGeo, wMat); wlM.scale.set(0.7, 0.08, 0.35); wlM.position.x = -0.5; wl.add(wlM);
    const wrM = new THREE.Mesh(boxGeo, wMat); wrM.scale.set(0.7, 0.08, 0.35); wrM.position.x = 0.5; wr.add(wrM);
    wl.position.x = -0.15; wr.position.x = 0.15;
    g.add(wl); g.add(wr);
    scene.add(g);
    gulls.push({ g: g, wl: wl, wr: wr, phase: phase, radius: radius, speed: speed, h: h });
  }
  makeGull(0, 15, 0.35, 13);
  makeGull(2.1, 12, 0.45, 15);
  makeGull(4.4, 18, 0.28, 11);

  // ---------- Clouds ----------
  const clouds = [];
  function makeCloud(x, y, z) {
    const g = new THREE.Group();
    const m = new THREE.MeshLambertMaterial({ color: 0xfdfdff });
    const n = 6 + ((Math.random() * 5) | 0);
    for (let i = 0; i < n; i++) {
      const c = new THREE.Mesh(boxGeo, m);
      c.scale.set(1 + Math.random() * 2.5, 0.7 + Math.random() * 0.6, 1 + Math.random() * 1.6);
      c.position.set(Math.round(Math.random() * 6 - 3), Math.round(Math.random() * 2 - 1), Math.round(Math.random() * 4 - 2));
      g.add(c);
    }
    g.position.set(x, y, z);
    scene.add(g);
    clouds.push({ g: g, speed: 0.6 + Math.random() * 0.8 });
  }
  makeCloud(-30, 24, -20); makeCloud(10, 28, -35); makeCloud(35, 22, 15); makeCloud(-15, 26, 30);

  // ---------- Sun in the sky ----------
  const sunMesh = new THREE.Mesh(boxGeo, new THREE.MeshBasicMaterial({ color: 0xffe066 }));
  sunMesh.scale.set(9, 9, 9);
  sunMesh.position.set(95, 75, -85);
  scene.add(sunMesh);

  // ---------- Animation ----------
  const clock = new THREE.Clock();
  function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime();

    // rolling waves
    for (let i = 0; i < waterTiles.length; i++) {
      const m = waterTiles[i];
      m.position.y = Math.sin(t * 1.6 + m.position.x * 0.35 + m.position.z * 0.22) * 0.22
                   + Math.sin(t * 0.9 + m.position.z * 0.5) * 0.1;
    }

    // ship gently bobbing at anchor
    ship.position.y = 0.45 + Math.sin(t * 0.9) * 0.15;
    ship.rotation.z = Math.sin(t * 0.7) * 0.03;
    ship.rotation.x = Math.sin(t * 0.55 + 1.3) * 0.02;

    // lighthouse beam sweep
    beamGroup.rotation.y = t * 0.9;

    // seagulls circling
    for (let i = 0; i < gulls.length; i++) {
      const s = gulls[i];
      const a = t * s.speed + s.phase;
      s.g.position.set(8 + Math.cos(a) * s.radius, s.h + Math.sin(t * 1.7 + s.phase) * 0.6, Math.sin(a) * s.radius);
      s.g.rotation.y = -a - Math.PI / 2;
      const flap = Math.sin(t * 9 + s.phase) * 0.5;
      s.wl.rotation.z = flap;
      s.wr.rotation.z = -flap;
    }

    // drifting clouds
    for (let i = 0; i < clouds.length; i++) {
      const c = clouds[i];
      c.g.position.x += c.speed * 0.016;
      if (c.g.position.x > 80) c.g.position.x = -80;
    }

    controls.update();
    renderer.render(scene, camera);
  }
  animate();

  // ---------- Resize ----------
  window.addEventListener('resize', function () {
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
  });
})();
}
</script>
</body>
</html>
```

**What's in the scene:**

- **The ship** — full voxel galleon: layered hull with a red waterline stripe, raised stern castle with glowing stern lantern, bowsprit, three masts with belly-forward sails, sagging voxel rigging, fighting top, cargo on deck, and a red flag. It bobs and rolls gently on the swell.
- **The harbor** — a wooden pier with pilings, a bollard, crates and barrels, a stone quay wall, a brick warehouse with a gabled roof, and a red/white striped lighthouse with a rotating light beam.
- **The sea** — ~1,300 animated water tiles in mixed blue shades with layered sine waves.
- **Atmosphere** — voxel seagulls circling with flapping wings, drifting clouds, a sky sun, soft shadows, and fog for depth.

**Controls:** left-drag to orbit, scroll wheel to zoom, right-drag to pan (OrbitControls with damping for smooth movement).

One note: since it loads Three.js from a CDN, you need an internet connection the first time you open it. If you'd like it to work fully offline, I can show you how to inline the library instead.