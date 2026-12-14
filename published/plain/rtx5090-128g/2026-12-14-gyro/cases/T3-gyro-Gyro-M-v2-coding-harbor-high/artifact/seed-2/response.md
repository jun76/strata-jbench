```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voxel Scene: A Sailing Ship Calling at a Harbor</title>
<style>
  html, body {
    margin: 0;
    height: 100%;
    overflow: hidden;
    background: #1c3143;
  }
  canvas {
    display: block;
  }
  #ui {
    position: absolute;
    left: 12px;
    top: 12px;
    color: #fff;
    font: 12px/1.4 system-ui, sans-serif;
    background: rgba(0, 0, 0, 0.35);
    padding: 8px 10px;
    border-radius: 8px;
    pointer-events: none;
  }
  #ui b {
    color: #ffd66b;
  }
</style>
</head>
<body>
<div id="ui">
  <b>A sailing ship calling at a harbor</b><br>
  Drag left to orbit · Wheel to zoom · Right/middle drag to pan · Double-click to reset
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function () {
  if (!window.THREE) {
    document.getElementById("ui").innerHTML =
      "<b>Could not load Three.js</b><br>Open this file with an internet connection.";
    return;
  }

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x9fc6de);
  scene.fog = new THREE.Fog(0x9fc6de, 110, 320);

  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  document.body.appendChild(renderer.domElement);

  const camera = new THREE.PerspectiveCamera(
    55,
    window.innerWidth / window.innerHeight,
    0.5,
    600
  );

  const hemi = new THREE.HemisphereLight(0xd8ecff, 0x8b735b, 0.9);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xffe8bd, 0.85);
  sun.position.set(75, 145, 60);
  scene.add(sun);

  const fill = new THREE.DirectionalLight(0x87b2ff, 0.25);
  fill.position.set(-70, 70, -50);
  scene.add(fill);

  const boxGeo = new THREE.BoxGeometry(1, 1, 1);
  const staticMat = new THREE.MeshPhongMaterial({
    color: 0xffffff,
    flatShading: true,
    shininess: 10
  });

  const MAX_STATIC = 35000;
  const staticMesh = new THREE.InstancedMesh(boxGeo, staticMat, MAX_STATIC);
  staticMesh.frustumCulled = false;
  staticMesh.instanceColor = new THREE.InstancedBufferAttribute(
    new Float32Array(MAX_STATIC * 3),
    3
  );
  staticMesh.userData.count = 0;

  const dummy = new THREE.Object3D();
  const tmpColor = new THREE.Color();

  function addBox(x, y, z, sx, sy, sz, color, transform, rx, ry, rz) {
    const idx = staticMesh.userData.count;
    if (idx >= MAX_STATIC) return;

    dummy.position.set(x, y, z);
    dummy.scale.set(sx, sy, sz);
    dummy.rotation.set(rx || 0, ry || 0, rz || 0);
    dummy.updateMatrix();

    if (transform) {
      dummy.matrix.premultiply(transform);
    }

    staticMesh.setMatrixAt(idx, dummy.matrix);
    staticMesh.setColorAt(idx, tmpColor.set(color));
    staticMesh.userData.count = idx + 1;
  }

  let seed = 987654321;
  function rnd() {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  }

  function pick(arr) {
    return arr[(rnd() * arr.length) | 0];
  }

  const woodPalette = [0x7a5230, 0x94673f, 0x624128, 0xc0854b];
  const groundPalette = [0x53643c, 0x6b7c45, 0x87785c, 0x646b71];
  const cratePalette = [
    0xb5773e,
    0xd19a54,
    0x8a5b30,
    0x4a76a3,
    0x38685c,
    0xc24b3f
  ];
  const barrelPalette = [0x9b6b3e, 0x7e532c, 0xc0854b];

  const quayTop = 4.0;
  const deckCenter = quayTop + 0.18;
  const surfaceY = deckCenter + 0.18;

  // -----------------------------
  // Harbor land, quay, piers
  // -----------------------------

  // Base land / quay platform
  addBox(0, 1.95, -55, 180, 4, 80, 0x4f6350);

  // Ground patches behind the quay
  for (let x = -85; x <= 85; x += 4) {
    for (let z = -80; z <= -20; z += 4) {
      addBox(x, quayTop + 0.05, z, 3.8, 0.25, 3.8, pick(groundPalette));
    }
  }

  // Quay retaining wall
  addBox(0, 2, -15, 180, 4, 3, 0x778089);
  for (let x = -88; x <= 88; x += 3) {
    for (let y = 1.4; y <= 4.2; y += 1.4) {
      addBox(x, y, -16.5, 2.6, 1.3, 0.8, pick([0x737b83, 0x8d939a, 0x5d666d]));
    }
  }

  // Wooden quay deck
  for (let x = -85; x <= 85; x += 3) {
    for (let z = -18; z <= -14; z += 2.1) {
      addBox(x, deckCenter, z, 2.8, 0.36, 1.8, pick(woodPalette));
    }
  }

  function pier(cx) {
    // Deck
    addBox(cx, deckCenter, -6, 10, 0.36, 28, 0x976d46);

    // Side boards
    addBox(cx - 5.1, deckCenter - 0.18, -6, 0.4, 0.8, 28, 0x694229);
    addBox(cx + 5.1, deckCenter - 0.18, -6, 0.4, 0.8, 28, 0x694229);

    // Pilings and cross beams
    for (let z = -18; z <= 6; z += 4) {
      addBox(cx - 4, 2.0, z, 1, 3.4, 1, 0x3e2a1a);
      addBox(cx + 4, 2.0, z, 1, 3.4, 1, 0x3e2a1a);
    }

    // Bollards on pier edge
    for (let z = -12; z <= 0; z += 6) {
      addBox(cx + 3.5, surfaceY + 0.5, z, 0.8, 1.0, 0.8, 0x303030);
      addBox(cx + 3.5, surfaceY + 1.15, z, 1.2, 0.25, 1.2, 0x474747);
    }
  }

  pier(-38);
  pier(38);

  function line(x1, z1, x2, z2, count, sx, sy, sz, color) {
    const dx = x2 - x1;
    const dz = z2 - z1;
    const ry = -Math.atan2(dz, dx);

    for (let i = 0; i < count; i++) {
      const u = count === 1 ? 0 : i / (count - 1);
      addBox(
        x1 + dx * u,
        2.6,
        z1 + dz * u,
        sx,
        sy,
        sz,
        color,
        null,
        0,
        ry,
        0
      );
    }
  }

  // Breakwaters forming the harbor mouth
  line(-70, -18, -55, 28, 32, 3.5, 4, 3.5, 0x8d9189);
  line(70, -18, 55, 28, 32, 3.5, 4, 3.5, 0x797e77);

  // Rocks around the harbor
  for (let i = 0; i < 140; i++) {
    const x = -90 + rnd() * 180;
    const z = -18 + rnd() * 105;
    if (Math.abs(x) < 28 && z > -20 && z < 14) continue;
    if (x > 48 && z < -12) continue;

    addBox(
      x,
      0.7 + rnd() * 1.8,
      z,
      1.2 + rnd() * 2.2,
      0.8 + rnd() * 1.6,
      1.2 + rnd() * 2.2,
      pick([0x656b67, 0x858b87, 0x4f5852])
    );
  }

  // -----------------------------
  // Harbor buildings
  // -----------------------------

  function warehouse(x, z, w, d, h, wall, roof) {
    // Foundation to keep it grounded
    addBox(x, quayTop + 0.2, z, w + 0.6, 0.5, d + 0.6, 0x4a4338);

    // Walls
    addBox(x, quayTop + h / 2, z, w, h, d, wall);

    // Roof
    addBox(x, quayTop + h + 0.75, z, w + 1.4, 1.2, d + 1.4, roof);
    addBox(x, quayTop + h + 1.4, z, w + 1.6, 0.4, 0.8, roof);

    // Door on harbor-facing side
    const frontZ = z + d / 2 + 0.5;
    addBox(x, quayTop + 2.6, frontZ, 3, 4.4, 0.6, 0x2f2419);

    // Windows
    const n = Math.max(2, Math.floor(w / 4));
    for (let i = 0; i < n; i++) {
      const wx = x - w / 2 + 2.5 + i * (w - 5) / (n - 1);
      addBox(wx, quayTop + h * 0.62, frontZ, 1.1, 1.5, 0.35, pick([
        0xd8df72,
        0xb8d8e6,
        0x79a8c3
      ]));
    }
  }

  warehouse(-42, -55, 14, 12, 8, 0xd2c9a4, 0x9b3422);
  warehouse(-12, -70, 18, 14, 10, 0xc89a75, 0x41596b);
  warehouse(18, -58, 12, 10, 7, 0xd7d1b9, 0x743a31);
  warehouse(42, -62, 15, 12, 8, 0xbfc5c6, 0x503d2d);

  // Trees
  function tree(x, z) {
    addBox(x, 6.0, z, 0.8, 4.0, 0.8, 0x5c3a23);
    addBox(x, 9.5, z, 3.2, 2.4, 3.2, 0x4b7838);
    addBox(x, 11.6, z, 2.2, 1.6, 2.2, 0x68944b);
  }

  for (let i = 0; i < 20; i++) {
    const x = -80 + rnd() * 160;
    const z = -70 + rnd() * 55;
    if (z < -16 && Math.abs(x) < 45) continue;
    tree(x, z);
  }

  // -----------------------------
  // Crane
  // -----------------------------

  function crane(x, z) {
    addBox(x, quayTop + 1.5, z, 2.5, 3, 2.5, 0x8a836b);
    addBox(x, quayTop + 4.5, z, 0.9, 4.5, 0.9, 0x6f4e2e);

    // Angled boom
    addBox(
      x + 6.5,
      quayTop + 6.3,
      z,
      13,
      0.8,
      1.0,
      0x6f4e3e,
      null,
      0,
      0,
      0.08
    );

    // Chain / hook / cargo
    addBox(x + 12.5, quayTop + 3.2, z, 0.12, 3.2, 0.12, 0x2f2f2f);
    addBox(x + 12.5, quayTop + 1.2, z, 1.6, 1.6, 1.6, pick(cratePalette));
  }

  crane(-38, 4);
  crane(38, -2);

  // -----------------------------
  // Cargo on dock
  // -----------------------------

  function crateStack(x, z, s, levels) {
    for (let i = 0; i < levels; i++) {
      addBox(x + i * 0.5, surfaceY + i * s + s / 2, z, s, s, s, pick(cratePalette));
    }
  }

  crateStack(-42, -10, 1.4, 2);
  crateStack(-39, -2, 1.3, 3);
  crateStack(39, -4, 1.4, 2);
  crateStack(42, -10, 1.3, 2);

  function barrel(x, y, z, s) {
    addBox(x, y, z, s, s, s, pick(barrelPalette));
    addBox(x, y + s * 0.42, z, s * 1.1, 0.16, s * 1.1, 0x352415);
    addBox(x, y - s * 0.42, z, s * 1.1, 0.16, s * 1.1, 0x352415);
  }

  for (let i = 0; i < 24; i++) {
    const x = -45 + rnd() * 14;
    const z = -18 + rnd() * 22;
    barrel(x, surfaceY + 0.7, z, 1.3);
  }

  for (let i = 0; i < 16; i++) {
    const x = 30 + rnd() * 14;
    const z = -16 + rnd() * 22;
    barrel(x, surfaceY + 0.7, z, 1.2);
  }

  // Bollards along quay edge
  for (let x = -20; x <= 20; x += 10) {
    addBox(x, surfaceY + 0.5, -16, 0.8, 1.0, 0.8, 0x303030);
    addBox(x, surfaceY + 1.15, -16, 1.2, 0.25, 1.2, 0x474747);
  }

  // Mooring lines
  addBox(-12, 5.7, -13, 0.16, 0.16, 6.0, 0xd8cea8);
  addBox(8, 5.7, -13, 0.16, 0.16, 6.0, 0xd8cea8);

  // Gangplank from pier toward ship
  addBox(-25, 5.55, -6, 13, 0.35, 1.5, 0xa17a4f, null, 0, 0, 0.07);

  // -----------------------------
  // Sailing ship
  // -----------------------------

  const shipPos = new THREE.Vector3(-1, 0, -6);
  const shipMatrix = new THREE.Matrix4().compose(
    shipPos,
    new THREE.Quaternion(),
    new THREE.Vector3(1, 1, 1)
  );

  const shipDeck = 6.2;
  const shipDeckTop = 6.35;

  function buildShip() {
    const hullRed = 0x7c3a2a;
    const hullBrown = 0x5d3b25;
    const hullDark = 0x382016;
    const stripe = 0xb99063;
    const mast = 0x796040;
    const sail = 0xf1e6c7;
    const deck = 0xa26a3c;

    // Hull slices along x-axis
    for (let x = -16; x <= 14; x += 2) {
      const t = Math.max(0, 1 - Math.abs(x) / 18);
      const halfW = 1.5 + 3 * t;

      // Below waterline
      addBox(x, 1.0, 0, 2.2, 2.6, halfW * 2 + 0.4, hullRed, shipMatrix);

      // Main hull
      addBox(x, 4.0, 0, 2.2, 3.0, halfW * 2, hullBrown, shipMatrix);

      // Sheer stripe
      addBox(x, 5.7, 0, 2.2, 0.6, halfW * 2 + 1.0, stripe, shipMatrix);

      // Deck planks
      addBox(x, shipDeck, 0, 2.1, 0.3, halfW * 2 - 0.5, deck, shipMatrix);
    }

    // Sterncastle
    addBox(-15, 5.2, 0, 6, 2.8, 8.5, hullDark, shipMatrix);
    addBox(-16, 7.3, 0, 5, 0.7, 7.5, stripe, shipMatrix);

    // Stern windows
    for (let z = -3; z <= 3; z += 2) {
      addBox(-17.8, 6.4, z, 0.6, 0.8, 1.2, 0xe5d26b, shipMatrix);
    }

    // Bow
    addBox(15, 3.0, 0, 4, 3.5, 3.6, hullBrown, shipMatrix);
    addBox(19, 2.8, 0, 4, 2.8, 2.6, hullBrown, shipMatrix);
    addBox(21, 2.7, 0, 3, 2.0, 1.6, hullBrown, shipMatrix);
    addBox(22.5, 3.0, 0, 2, 0.7, 0.5, hullDark, shipMatrix);

    // Gun ports
    for (let gx = -12; gx <= 10; gx += 4) {
      const t = Math.max(0, 1 - Math.abs(gx) / 18);
      const halfW = 1.5 + 3 * t;

      addBox(gx, 4.0, halfW + 0.12, 1, 1.4, 0.35, 0x1b0d07, shipMatrix);
      addBox(gx, 4.0, -halfW - 0.12, 1, 1.4, 0.35, 0x1b0d07, shipMatrix);
    }

    function mastAt(x, h) {
      addBox(x, shipDeck + h / 2, 0, 0.8, h, 0.8, mast, shipMatrix);
      addBox(x, shipDeck + h + 0.6, 0, 1.2, 0.6, 1.2, 0x8b7152, shipMatrix);
    }

    function yard(x, y, w) {
      addBox(x, y, 0, w, 0.7, 0.7, mast, shipMatrix);
    }

    function setSail(x, y, w, h) {
      addBox(x, y, 0, w, h, 0.35, sail, shipMatrix);
    }

    function furlSail(x, y, w) {
      addBox(x, y, 0, w, 0.55, 0.85, 0xd8c79c, shipMatrix);
    }

    // Main mast and sails
    mastAt(-1, 17);
    yard(-1, 11.5, 12);
    setSail(-1, 9.5, 12, 3.8);

    yard(-1, 15.5, 9);
    furlSail(-1, 13.5, 9);

    yard(-1, 18.6, 5);
    furlSail(-1, 17.0, 5);

    // Foremast and sails
    mastAt(10, 11);
    yard(10, 10.5, 9);
    setSail(10, 8.2, 9, 3.6);

    yard(10, 14.2, 6.5);
    furlSail(10, 12.5, 6.5);

    // Mizzen mast and sail
    mastAt(-13, 10);
    yard(-13, 12.0, 6.5);
    setSail(-13, 9.5, 6.5, 3.4);

    // Bowsprit
    addBox(20, 8.5, 0, 16, 0.7, 0.7, mast, shipMatrix, 0, 0, 0.18);
    addBox(28, 9.3, 0, 1.2, 1.0, 1.2, 0x8b7152, shipMatrix, 0, 0, 0.18);

    // Flag poles
    addBox(-19, 8.0, 0, 0.25, 3.5, 0.25, 0x9a9a9a, shipMatrix);
    addBox(28, 8.0, 0, 0.25, 3.5, 0.25, 0x9a9a9a, shipMatrix);

    // Cargo on deck
    const deckCargo = [
      [-10, 0.5],
      [-5, -1.5],
      [2, 1.5],
      [7, -0.5]
    ];
    for (const [dx, dz] of deckCargo) {
      addBox(dx, shipDeckTop + 0.9, dz, 1.8, 1.8, 1.8, pick(cratePalette), shipMatrix);
    }

    for (let i = 0; i < 8; i++) {
      addBox(
        8 + i * 0.9,
        shipDeckTop + 0.7,
        -1 + rnd() * 2,
        1.4,
        1.4,
        1.4,
        pick(barrelPalette),
        shipMatrix
      );
    }
  }

  buildShip();

  // Finalize static instanced mesh
  staticMesh.count = staticMesh.userData.count;
  staticMesh.instanceMatrix.needsUpdate = true;
  staticMesh.instanceColor.needsUpdate = true;
  scene.add(staticMesh);

  // -----------------------------
  // Water
  // -----------------------------

  const waterBase = [];
  for (let x = -88; x <= 88; x += 8) {
    for (let z = -20; z <= 84; z += 8) {
      waterBase.push({ x, z });
    }
  }

  const waterMat = new THREE.MeshPhongMaterial({
    color: 0xffffff,
    flatShading: true,
    shininess: 45,
    specular: new THREE.Color(0x7090b0)
  });

  const waterMesh = new THREE.InstancedMesh(boxGeo, waterMat, waterBase.length);
  waterMesh.frustumCulled = false;
  waterMesh.instanceColor = new THREE.InstancedBufferAttribute(
    new Float32Array(waterBase.length * 3),
    3
  );

  const waterColor = new THREE.Color();
  for (let i = 0; i < waterBase.length; i++) {
    const b = waterBase[i];

    dummy.position.set(b.x, -0.8, b.z);
    dummy.scale.set(8, 2.6, 8);
    dummy.rotation.set(0, 0, 0);
    dummy.updateMatrix();

    waterMesh.setMatrixAt(i, dummy.matrix);

    waterColor.setHSL(0.57, 0.72, 0.32 + rnd() * 0.1);
    waterMesh.setColorAt(i, waterColor);
  }

  waterMesh.count = waterBase.length;
  waterMesh.instanceMatrix.needsUpdate = true;
  waterMesh.instanceColor.needsUpdate = true;
  scene.add(waterMesh);

  // -----------------------------
  // Dynamic flags
  // -----------------------------

  function makeFlag(localX, localY, sx, sy, color, dir) {
    const world = new THREE.Vector3(localX, localY, 0).applyMatrix4(shipMatrix);

    const geo = new THREE.BoxGeometry(sx, sy, 0.12);
    geo.translate((sx / 2) * dir, 0, 0);

    const mat = new THREE.MeshPhongMaterial({
      color,
      side: THREE.DoubleSide,
      flatShading: true
    });

    const flag = new THREE.Mesh(geo, mat);
    flag.position.copy(world);
    scene.add(flag);
    return flag;
  }

  const flagStern = makeFlag(-19, 8.0, 4.0, 2.4, 0xd23a3a, -1);
  const flagJack = makeFlag(28, 8.5, 2.2, 2.0, 0x1c56a3, 1);

  // -----------------------------
  // Lighthouse
  // -----------------------------

  let beacon = null;
  let beaconLight = null;

  function lighthouse(x, z) {
    let y = quayTop;
    let size = 6.5;
    const stripe = [0xffffff, 0xd64343];

    for (let i = 0; i < 5; i++) {
      addBox(x, y + size / 2, z, size, size, size, stripe[i % 2]);
      y += size;
      size -= 0.8;
    }

    // Gallery platform
    addBox(x, y + 0.4, z, size + 1.4, 0.5, size + 1.4, 0x3a3a3a);
    y += 0.5;

    // Beacon light
    const pos = new THREE.Vector3(x, y + 1.2, z);
    const beaconMat = new THREE.MeshBasicMaterial({ color: 0xfff4c6 });
    beaconMat.fog = false;

    beacon = new THREE.Mesh(boxGeo, beaconMat);
    beacon.scale.set(2.2, 2.2, 2.2);
    beacon.position.copy(pos);
    scene.add(beacon);

    beaconLight = new THREE.PointLight(0xfff0c0, 1.2, 160, 2);
    beaconLight.position.copy(pos);
    scene.add(beaconLight);

    // Roof cap
    addBox(x, y + 2.7, z, size * 0.45, 0.5, size * 0.45, 0x2a2118);
    addBox(x, y + 4.0, z, 0.5, 1.0, 0.5, 0x2a2118);
  }

  lighthouse(76, -20);

  // -----------------------------
  // Sky extras
  // -----------------------------

  const sunMat = new THREE.MeshBasicMaterial({ color: 0xffeeb8 });
  sunMat.fog = false;
  const sunDisc = new THREE.Mesh(boxGeo, sunMat);
  sunDisc.scale.set(14, 14, 14);
  sunDisc.position.set(120, 150, -120);
  scene.add(sunDisc);

  const cloudMat = new THREE.MeshBasicMaterial({
    color: 0xffffff,
    transparent: true,
    opacity: 0.85
  });
  cloudMat.fog = false;

  const clouds = [];
  for (let i = 0; i < 12; i++) {
    const c = new THREE.Mesh(boxGeo, cloudMat);
    c.position.set(
      -140 + rnd() * 280,
      70 + rnd() * 28,
      -140 + rnd() * 240
    );
    c.scale.set(
      10 + rnd() * 16,
      3 + rnd() * 3,
      8 + rnd() * 14
    );
    clouds.push(c);
    scene.add(c);
  }

  // -----------------------------
  // Camera controls
  // -----------------------------

  const target = new THREE.Vector3(0, 10, -10);
  let radius = 105;
  let theta = Math.PI * 0.38;
  let phi = Math.PI * 0.35;

  function updateCamera() {
    phi = Math.max(0.15, Math.min(1.45, phi));

    const x = target.x + radius * Math.sin(phi) * Math.cos(theta);
    const z = target.z + radius * Math.sin(phi) * Math.sin(theta);
    const y = target.y + radius * Math.cos(phi);

    camera.position.set(x, y, z);
    camera.lookAt(target);
  }

  resetCamera();

  function resetCamera() {
    target.set(0, 10, -10);
    radius = 105;
    theta = Math.PI * 0.38;
    phi = Math.PI * 0.35;
    updateCamera();
  }

  let dragging = false;
  let panning = false;
  let lastX = 0;
  let lastY = 0;

  const canvas = renderer.domElement;

  canvas.addEventListener("pointerdown", (e) => {
    dragging = true;
    panning = e.button !== 0;
    lastX = e.clientX;
    lastY = e.clientY;
    canvas.setPointerCapture(e.pointerId);
  });

  canvas.addEventListener("pointermove", (e) => {
    if (!dragging) return;

    const dx = e.clientX - lastX;
    const dy = e.clientY - lastY;
    lastX = e.clientX;
    lastY = e.clientY;

    if (panning) {
      const panScale = radius * 0.0015;
      const dir = new THREE.Vector3().subVectors(camera.position, target).normalize();
      const worldUp = new THREE.Vector3(0, 1, 0);
      const right = new THREE.Vector3().crossVectors(dir, worldUp).normalize();
      const up = new THREE.Vector3().crossVectors(right, dir).normalize();

      target.add(right.multiplyScalar(dx * panScale));
      target.add(up.multiplyScalar(-dy * panScale));
    } else {
      theta -= dx * 0.004;
      phi -= dy * 0.004;
    }

    updateCamera();
  });

  canvas.addEventListener("pointerup", (e) => {
    dragging = false;
    try {
      canvas.releasePointerCapture(e.pointerId);
    } catch (err) {
      // ignore
    }
  });

  canvas.addEventListener("pointercancel", () => {
    dragging = false;
  });

  window.addEventListener("wheel", (e) => {
    radius *= Math.exp(e.deltaY * 0.001);
    radius = Math.max(45, Math.min(300, radius));
    updateCamera();
  }, { passive: true });

  canvas.addEventListener("dblclick", resetCamera);
  canvas.addEventListener("contextmenu", (e) => e.preventDefault());

  window.addEventListener("resize", () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  // -----------------------------
  // Animation loop
  // -----------------------------

  const clock = new THREE.Clock();

  function animate() {
    requestAnimationFrame(animate);

    const dt = clock.getDelta();
    const t = clock.elapsedTime;

    // Animate water
    for (let i = 0; i < waterBase.length; i++) {
      const b = waterBase[i];

      const wave =
        Math.sin(b.x * 0.055 + t * 1.2) * 0.22 +
        Math.cos(b.z * 0.048 + t * 0.8) * 0.15 +
        Math.sin((b.x + b.z) * 0.012 + t * 0.6) * 0.08;

      dummy.position.set(b.x, -0.8 + wave, b.z);
      dummy.scale.set(8, 2.6, 8);
      dummy.rotation.set(0, 0, 0);
      dummy.updateMatrix();

      waterMesh.setMatrixAt(i, dummy.matrix);
    }
    waterMesh.instanceMatrix.needsUpdate = true;

    // Beacon
    if (beacon) {
      beacon.rotation.y += dt * 1.1;
    }
    if (beaconLight) {
      beaconLight.intensity = 1.0 + Math.sin(t * 2.2) * 0.35;
    }

    // Flags
    if (flagStern) {
      flagStern.rotation.y = Math.sin(t * 2.0 + 0.3) * 0.22 + 0.1;
      flagStern.rotation.z = Math.sin(t * 2.7 + 0.7) * 0.07;
    }
    if (flagJack) {
      flagJack.rotation.y = Math.sin(t * 3.0 + 1.1) * 0.28 + 0.15;
      flagJack.rotation.z = Math.sin(t * 3.7 + 1.3) * 0.06;
    }

    // Clouds drift
    for (const c of clouds) {
      c.position.x += dt * 3.5;
      if (c.position.x > 220) c.position.x = -220;
    }

    renderer.render(scene, camera);
  }

  animate();
})();
</script>
</body>
</html>
```