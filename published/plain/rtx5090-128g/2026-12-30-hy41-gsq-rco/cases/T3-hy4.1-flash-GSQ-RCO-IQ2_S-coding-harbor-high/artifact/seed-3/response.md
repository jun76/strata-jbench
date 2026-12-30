Paste this into a single file, e.g. `harbor.html`, and open it in Chrome. It uses CDN Three.js, so it needs an internet connection.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Voxel Harbor - Sailing Ship Calling at Port</title>
  <style>
    html, body {
      margin: 0;
      height: 100%;
      overflow: hidden;
      background: #bfe7ff;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    #hud {
      position: fixed;
      left: 16px;
      top: 16px;
      padding: 10px 14px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.78);
      color: #18344a;
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
      pointer-events: none;
      user-select: none;
    }
    #hud b { font-size: 14px; }
    #hud span { display: block; margin-top: 3px; font-size: 12px; opacity: 0.85; }
  </style>
</head>
<body>
  <div id="hud">
    <b>A sailing ship calling at a harbor</b>
    <span>Drag to orbit · Scroll to zoom · Right-drag to pan</span>
  </div>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

  <script>
  (() => {
    'use strict';

    const C = {
      water1: 0x4bb9d8,
      water2: 0x39a7c8,
      water3: 0x62cbe1,
      waterBase: 0x217ba0,

      stone: 0x8e949c,
      stoneLight: 0xb0b5bb,
      stoneDark: 0x697079,
      paver1: 0xb8b1a0,
      paver2: 0xa9a292,

      wood: 0x986238,
      woodLight: 0xc58d52,
      woodDark: 0x6c4226,
      rail: 0x4b2d1a,
      deck: 0xc99a62,
      hull: 0x5c361f,
      hullDark: 0x382113,
      hullStripe: 0xf2e6ca,
      mast: 0x8c562f,

      sail: 0xf8f1df,
      sailShade: 0xe9ddc4,
      sailSeam: 0xd8c9aa,
      rope: 0x4b3323,

      brick: 0xb95e44,
      brickLight: 0xcf7857,
      roofRed: 0x8d332d,
      roofDark: 0x652725,
      roofBlue: 0x3f6f8e,
      roofBlueDark: 0x2e5672,

      window: 0x87c6dc,
      windowWarm: 0xffd77a,
      door: 0x583824,
      iron: 0x394248,
      red: 0xc83b35,
      blue: 0x2f6098,
      white: 0xffffff,
      cream: 0xfff4d6,
      skin: 0xf0c29b,
      gold: 0xffd45a,
      sand: 0xd8c48a
    };

    class VoxelBuilder {
      constructor() {
        this.items = [];
      }

      box(x, y, z, sx = 1, sy = 1, sz = 1, color = 0xffffff, rx = 0, ry = 0, rz = 0) {
        this.items.push({ x, y, z, sx, sy, sz, color, rx, ry, rz });
      }

      cube(x, y, z, color, size = 1) {
        this.box(x, y, z, size, size, size, color);
      }

      rope(a, b, color = C.rope, step = 0.38, thick = 0.13, sag = 0) {
        const dx = b[0] - a[0];
        const dy = b[1] - a[1];
        const dz = b[2] - a[2];
        const dist = Math.hypot(dx, dy, dz);
        const n = Math.max(1, Math.ceil(dist / step));

        for (let i = 0; i <= n; i++) {
          const t = i / n;
          const drop = -sag * 4 * t * (1 - t);
          this.box(
            a[0] + dx * t,
            a[1] + dy * t + drop,
            a[2] + dz * t,
            thick, thick, thick,
            color
          );
        }
      }

      build() {
        const geo = new THREE.BoxGeometry(1, 1, 1);
        const mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
        const mesh = new THREE.InstancedMesh(geo, mat, this.items.length);
        mesh.castShadow = true;
        mesh.receiveShadow = true;

        const dummy = new THREE.Object3D();
        const col = new THREE.Color();

        for (let i = 0; i < this.items.length; i++) {
          const it = this.items[i];
          dummy.position.set(it.x, it.y, it.z);
          dummy.rotation.set(it.rx, it.ry, it.rz);
          dummy.scale.set(it.sx, it.sy, it.sz);
          dummy.updateMatrix();

          mesh.setMatrixAt(i, dummy.matrix);
          col.setHex(it.color);
          mesh.setColorAt(i, col);
        }

        mesh.instanceMatrix.needsUpdate = true;
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
        return mesh;
      }
    }

    // ---------- Scene / renderer ----------
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xbfe7ff);
    scene.fog = new THREE.Fog(0xbfe7ff, 46, 112);

    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 200);
    camera.position.set(-22, 16, 24);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    document.body.appendChild(renderer.domElement);

    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.target.set(3, 4, 0);
    controls.minDistance = 12;
    controls.maxDistance = 75;
    controls.maxPolarAngle = Math.PI * 0.49;
    controls.update();

    // ---------- Lighting ----------
    scene.add(new THREE.HemisphereLight(0xffffff, 0x6d8ea3, 0.88));

    const sun = new THREE.DirectionalLight(0xfff1cf, 1.05);
    sun.position.set(-20, 36, 20);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -45;
    sun.shadow.camera.right = 45;
    sun.shadow.camera.top = 45;
    sun.shadow.camera.bottom = -45;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 110;
    sun.shadow.bias = -0.0004;
    scene.add(sun);

    const fill = new THREE.DirectionalLight(0x9ad6ff, 0.28);
    fill.position.set(22, 12, -20);
    scene.add(fill);

    // ---------- Animated voxel water ----------
    const waterBase = new THREE.Mesh(
      new THREE.PlaneGeometry(180, 180),
      new THREE.MeshLambertMaterial({ color: C.waterBase })
    );
    waterBase.rotation.x = -Math.PI / 2;
    waterBase.position.y = -0.42;
    waterBase.receiveShadow = true;
    scene.add(waterBase);

    const QUAY_X_MIN = 6;
    const QUAY_X_MAX = 26;
    const QUAY_Z_HALF = 14;

    const waterData = [];
    for (let x = -34; x <= 30; x++) {
      for (let z = -28; z <= 28; z++) {
        if (x >= QUAY_X_MIN && x <= QUAY_X_MAX && z >= -QUAY_Z_HALF && z <= QUAY_Z_HALF) continue;
        const h = Math.abs((x * 17 + z * 31 + x * z * 7) % 9);
        const col = h < 3 ? C.water1 : h < 7 ? C.water2 : C.water3;
        waterData.push({ x, z, col, phase: x * 0.45 + z * 0.33 });
      }
    }

    const waterGeo = new THREE.BoxGeometry(0.98, 0.20, 0.98);
    const waterMat = new THREE.MeshLambertMaterial({ color: 0xffffff });
    const waterMesh = new THREE.InstancedMesh(waterGeo, waterMat, waterData.length);
    waterMesh.castShadow = false;
    waterMesh.receiveShadow = true;

    const waterColor = new THREE.Color();
    for (let i = 0; i < waterData.length; i++) {
      waterColor.setHex(waterData[i].col);
      waterMesh.setColorAt(i, waterColor);
    }
    if (waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate = true;
    scene.add(waterMesh);

    // ---------- Helpers ----------
    function crate(b, x, yBase, z, size = 1, color = C.woodLight) {
      b.box(x, yBase + size / 2, z, size * 0.95, size * 0.95, size * 0.95, color);
      b.box(x, yBase + size * 0.5, z, size * 0.99, 0.11, size * 0.99, C.woodDark);
      b.box(x, yBase + size * 0.5, z - size * 0.49, size * 0.98, 0.12, 0.08, C.woodDark);
    }

    function barrel(b, x, yBase, z) {
      b.box(x, yBase + 0.65, z, 0.78, 1.3, 0.78, C.wood);
      b.box(x, yBase + 0.35, z, 0.85, 0.12, 0.85, C.iron);
      b.box(x, yBase + 0.96, z, 0.85, 0.12, 0.85, C.iron);
      b.box(x, yBase + 1.32, z, 0.72, 0.08, 0.72, C.woodLight);
    }

    function person(b, x, yBase, z, shirt = C.red, hat = C.white) {
      b.box(x - 0.16, yBase + 0.28, z, 0.22, 0.56, 0.28, C.iron);
      b.box(x + 0.16, yBase + 0.28, z, 0.22, 0.56, 0.28, C.iron);
      b.box(x, yBase + 0.86, z, 0.58, 0.62, 0.36, shirt);
      b.box(x - 0.36, yBase + 0.88, z, 0.17, 0.48, 0.25, shirt);
      b.box(x + 0.36, yBase + 0.88, z, 0.17, 0.48, 0.25, shirt);
      b.cube(x, yBase + 1.38, z, C.skin, 0.38);
      b.box(x, yBase + 1.62, z, 0.58, 0.14, 0.48, hat);
    }

    function bollard(b, x, yBase, z) {
      b.cube(x, yBase + 0.25, z, C.iron, 0.65);
      b.box(x, yBase + 0.66, z, 1.15, 0.35, 0.58, C.iron);
    }

    function lamp(b, x, z) {
      b.box(x, 4.75, z, 0.28, 4.5, 0.28, C.iron);
      b.box(x, 7.25, z, 0.68, 0.62, 0.68, C.windowWarm);
      b.box(x, 7.68, z, 0.86, 0.18, 0.86, C.iron);
    }

    function cart(b, x, yBase, z) {
      b.box(x, yBase + 0.65, z, 1.85, 0.36, 1.15, C.woodLight);
      b.box(x - 0.7, yBase + 0.25, z - 0.65, 0.45, 0.45, 0.22, C.iron);
      b.box(x + 0.7, yBase + 0.25, z - 0.65, 0.45, 0.45, 0.22, C.iron);
      b.box(x - 0.7, yBase + 0.25, z + 0.65, 0.45, 0.45, 0.22, C.iron);
      b.box(x + 0.7, yBase + 0.25, z + 0.65, 0.45, 0.45, 0.22, C.iron);
      b.box(x - 1.35, yBase + 0.65, z, 0.9, 0.14, 0.14, C.woodDark, 0, 0, 0.1);
    }

    function house(b, x0, x1, z0, z1, wallColor, roofColor, opts = {}) {
      const h = opts.height || 5;
      const wallAlt = opts.wallAlt || wallColor;
      const roofAlt = opts.roofAlt || roofColor;

      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          for (let y = 3; y <= 2 + h; y++) {
            const wc = ((x * 7 + z * 11 + y * 3) % 11 === 0) ? wallAlt : wallColor;
            b.cube(x, y, z, wc);
          }
        }
      }

      // Stepped voxel gable roof.
      let level = 0;
      while (z0 + level <= z1 - level) {
        const y = 3 + h + level;
        for (let x = x0; x <= x1; x++) {
          for (let z = z0 + level; z <= z1 - level; z++) {
            b.cube(x, y, z, ((x + z) & 1) ? roofColor : roofAlt);
          }
        }
        level++;
      }

      // Water-facing windows and door.
      const face = x0 - 0.56;
      const wy = opts.windowY || 5;
      for (let z = z0 + 1; z <= z1 - 1; z += 2) {
        b.box(face, wy, z, 0.12, 0.68, 0.68, opts.warmWindows ? C.windowWarm : C.window);
        b.box(face - 0.04, wy, z, 0.08, 0.12, 0.76, C.woodDark);
      }

      const doorZ = Math.floor((z0 + z1) / 2);
      b.box(face, 3.4, doorZ, 0.14, 1.8, 0.92, C.door);
      b.box(face - 0.05, 4.45, doorZ, 0.2, 0.18, 1.25, C.woodDark);
    }

    // ---------- Harbor / quay / town ----------
    const harbor = new VoxelBuilder();

    // Stone quay walls.
    for (let z = -QUAY_Z_HALF; z <= QUAY_Z_HALF; z++) {
      for (let y = -1; y <= 1; y++) {
        harbor.cube(QUAY_X_MIN, y, z, ((z + y) & 1) ? C.stone : C.stoneDark);
        harbor.cube(QUAY_X_MAX, y, z, C.stoneDark);
      }
    }
    for (let x = QUAY_X_MIN; x <= QUAY_X_MAX; x++) {
      for (let y = -1; y <= 1; y++) {
        harbor.cube(x, y, -QUAY_Z_HALF, C.stoneDark);
        harbor.cube(x, y, QUAY_Z_HALF, C.stoneDark);
      }
    }

    // Quay top.
    for (let x = QUAY_X_MIN; x <= QUAY_X_MAX; x++) {
      for (let z = -QUAY_Z_HALF; z <= QUAY_Z_HALF; z++) {
        harbor.cube(x, 2, z, ((x * 3 + z * 5) & 1) ? C.paver1 : C.paver2);
      }
    }
    for (let z = -QUAY_Z_HALF; z <= QUAY_Z_HALF; z++) {
      harbor.box(QUAY_X_MIN, 2.56, z, 1.05, 0.12, 1.02, C.stoneLight);
    }

    // Wooden pier extending toward the ship.
    for (let z = -5; z <= 5; z++) {
      for (let x = 3; x <= 5; x++) {
        harbor.cube(x, 2, z, ((x + z) & 1) ? C.woodLight : C.wood);
      }
      harbor.box(3.0, 2.56, z, 0.15, 0.12, 1.0, C.rail);
    }
    for (const x of [3, 5]) {
      for (const z of [-5, 0, 5]) {
        for (let y = -2; y <= 1; y++) harbor.cube(x, y, z, C.woodDark);
      }
    }
    for (const z of [-5, 0, 5]) {
      harbor.box(4, 1.35, z, 3.2, 0.28, 0.42, C.woodDark);
    }

    // Bollards.
    bollard(harbor, 4, 2.5, -4);
    bollard(harbor, 4, 2.5, 4);
    bollard(harbor, 5, 2.5, 0);
    bollard(harbor, 6, 2.5, -10);
    bollard(harbor, 6, 2.5, 10);

    // Gangplank from ship to pier.
    const gpAngle = Math.atan2(2.6 - 3.4, 4 - 0);
    harbor.box(2.0, 3.0, 2.0, 4.4, 0.24, 1.25, C.woodLight, 0, 0, gpAngle);
    harbor.box(2.0, 3.25, 1.35, 4.4, 0.18, 0.12, C.rail, 0, 0, gpAngle);
    harbor.box(2.0, 3.25, 2.65, 4.4, 0.18, 0.12, C.rail, 0, 0, gpAngle);

    // Mooring ropes.
    harbor.rope([-2, 4.0, -9], [4, 3.2, -4], C.rope, 0.32, 0.12, 0.45);
    harbor.rope([-2, 4.0, 8], [4, 3.2, 4], C.rope, 0.32, 0.12, 0.45);
    harbor.rope([0, 3.6, 0], [5, 3.2, 0], C.rope, 0.32, 0.12, 0.25);

    // Warehouses and houses.
    house(harbor, 10, 16, -8, -2, C.brick, C.roofRed, {
      height: 5,
      wallAlt: C.brickLight,
      roofAlt: C.roofDark,
      windowY: 6,
      warmWindows: true
    });
    // Warehouse loading door and awning.
    harbor.box(9.38, 3.7, -5, 0.15, 2.4, 1.45, C.door);
    harbor.box(9.05, 5.05, -5, 1.05, 0.18, 2.1, C.roofRed);
    harbor.box(15, 9.5, -7, 0.75, 3.0, 0.75, C.stoneDark);
    harbor.box(15, 11.2, -7, 0.95, 0.25, 0.95, C.iron);

    house(harbor, 10, 14, 2, 6, 0xd9c49d, C.roofBlue, {
      height: 3,
      wallAlt: 0xe8d6b5,
      roofAlt: C.roofBlueDark,
      windowY: 4,
      warmWindows: true
    });

    house(harbor, 14, 20, 9, 13, 0xcfb38e, C.roofRed, {
      height: 4,
      wallAlt: 0xe0caa7,
      roofAlt: C.roofDark,
      windowY: 5,
      warmWindows: true
    });

    // Clock tower on the custom house.
    for (let x = 14; x <= 16; x++) {
      for (let z = 10; z <= 12; z++) {
        for (let y = 7; y <= 12; y++) {
          const edge = x === 14 || x === 16 || z === 10 || z === 12;
          harbor.cube(x, y, z, edge ? 0xd9c49d : C.stoneLight);
        }
      }
    }
    for (let x = 14; x <= 16; x++) {
      for (let z = 10; z <= 12; z++) harbor.cube(x, 13, z, C.roofRed);
    }
    harbor.cube(15, 14, 11, C.roofDark);
    harbor.box(13.44, 10.2, 11, 0.12, 1.15, 1.15, C.white);
    harbor.box(13.36, 10.2, 11, 0.08, 0.08, 0.45, C.iron);
    harbor.box(13.36, 10.35, 11, 0.08, 0.35, 0.08, C.iron);

    // Lighthouse.
    const lx = 22;
    const lz = -12;
    for (let y = 3; y <= 15; y++) {
      const stripe = Math.floor((y - 3) / 3) % 2 === 0 ? C.white : C.red;
      for (let dx = -1; dx <= 1; dx++) {
        for (let dz = -1; dz <= 1; dz++) {
          if (Math.abs(dx) === 1 && Math.abs(dz) === 1) continue;
          harbor.cube(lx + dx, y, lz + dz, stripe);
        }
      }
    }
    for (let dx = -2; dx <= 2; dx++) {
      for (let dz = -2; dz <= 2; dz++) {
        if (Math.abs(dx) === 2 && Math.abs(dz) === 2) continue;
        harbor.box(lx + dx, 15.65, lz + dz, 1.0, 0.22, 1.0, C.iron);
      }
    }
    for (let y = 16; y <= 18; y++) {
      for (let dx = -1; dx <= 1; dx++) {
        for (let dz = -1; dz <= 1; dz++) {
          const isCorner = Math.abs(dx) === 1 && Math.abs(dz) === 1;
          harbor.cube(lx + dx, y, lz + dz, isCorner ? C.iron : C.windowWarm);
        }
      }
    }
    for (let dx = -1; dx <= 1; dx++) {
      for (let dz = -1; dz <= 1; dz++) harbor.cube(lx + dx, 19, lz + dz, C.red);
    }
    harbor.cube(lx, 20, lz, C.roofDark);
    harbor.box(20.44, 4.0, lz, 0.14, 1.5, 0.7, C.door);

    const glow = new THREE.Mesh(
      new THREE.SphereGeometry(1.35, 16, 12),
      new THREE.MeshBasicMaterial({ color: 0xfff2a8, transparent: true, opacity: 0.34, depthWrite: false })
    );
    glow.position.set(lx, 17.2, lz);
    scene.add(glow);

    const beacon = new THREE.PointLight(0xffe6a3, 1.3, 24);
    beacon.position.set(lx, 17.2, lz);
    scene.add(beacon);

    // Dock crane.
    harbor.box(8, 7.75, 7, 0.55, 10.5, 0.55, C.woodDark);
    harbor.box(8, 6.2, 6, 0.38, 7.4, 0.38, C.wood);
    harbor.box(8, 6.2, 8, 0.38, 7.4, 0.38, C.wood);
    harbor.box(5.5, 11.5, 7, 6.2, 0.36, 0.45, C.woodLight, 0, 0, -0.54);
    harbor.box(8, 13.0, 7, 0.8, 0.35, 0.8, C.iron);
    harbor.rope([8, 13, 7], [3, 13, 7], C.rope, 0.35, 0.10, 0);
    harbor.rope([3, 13, 7], [3, 7.35, 7], C.rope, 0.35, 0.10, 0);
    harbor.cube(3, 13, 7, C.iron, 0.5);
    crate(harbor, 3, 6.1, 7, 1.2, C.woodLight);

    // Cargo, barrels, lamps, carts, workers.
    crate(harbor, 8, 2.5, -4, 1.0);
    crate(harbor, 9, 2.5, -4, 1.0);
    crate(harbor, 8, 3.5, -4, 0.9);
    crate(harbor, 4, 2.5, -2, 0.8);
    crate(harbor, 5, 2.5, 3, 0.8);
    barrel(harbor, 7, 2.5, -6);
    barrel(harbor, 7, 2.5, -7);
    barrel(harbor, 8, 2.5, 2);
    barrel(harbor, 4, 2.5, 3);
    cart(harbor, 8, 2.5, -10);
    lamp(harbor, 7, -10);
    lamp(harbor, 7, 9);

    person(harbor, 4, 2.5, 0, C.red, C.white);
    person(harbor, 5, 2.5, -3, C.blue, C.woodDark);
    person(harbor, 8, 2.5, 0, C.woodLight, C.red);
    person(harbor, 10, 2.5, 4, C.blue, C.white);

    // Buoys.
    function buoy(b, x, z) {
      b.box(x, 0.25, z, 0.85, 0.65, 0.85, C.red);
      b.box(x, 0.82, z, 0.5, 0.6, 0.5, C.white);
      b.box(x, 1.38, z, 0.2, 0.6, 0.2, C.iron);
    }
    buoy(harbor, -10, -13);
    buoy(harbor, -14, 10);

    // ---------- Sailing ship ----------
    const ship = new VoxelBuilder();

    function hullRange(z) {
      if (z === -10) return [-2, -2];
      if (z === -9) return [-3, -1];
      if (z === -8) return [-4, 0];
      if (z >= -7 && z <= 8) return [-4, 1];
      if (z === 9 || z === 10) return [-3, 0];
      return null;
    }

    for (let z = -10; z <= 10; z++) {
      const [min, max] = hullRange(z);
      const w = max - min + 1;

      // Narrow bottom.
      const bMin = w > 2 ? min + 1 : min;
      const bMax = w > 2 ? max - 1 : max;
      for (let x = bMin; x <= bMax; x++) {
        ship.cube(x, 0, z, C.hullDark);
      }

      // Hull sides with waterline stripe.
      for (let x = min; x <= max; x++) {
        ship.cube(x, 1, z, C.hullDark);
        const edge = x === min || x === max;
        ship.cube(x, 2, z, edge ? C.hullStripe : C.hull);
      }

      // Deck and gunwales.
      for (let x = min; x <= max; x++) {
        const edge = x === min || x === max || w <= 2;
        ship.cube(x, 3, z, edge ? C.hull : (((x + z) & 1) ? C.deck : C.woodLight));
      }

      // Side rails.
      if (w > 1) {
        ship.box(min, 3.75, z, 0.28, 0.42, 1.02, C.rail);
        ship.box(max, 3.75, z, 0.28, 0.42, 1.02, C.rail);
        if ((z + 10) % 3 === 0) {
          ship.box(min, 4.15, z, 0.28, 0.75, 0.28, C.rail);
          ship.box(max, 4.15, z, 0.28, 0.75, 0.28, C.rail);
        }
      }
    }

    // Gunport details.
    for (const z of [-4, -1, 2]) {
      ship.box(-4.56, 1.85, z, 0.12, 0.42, 0.45, C.iron);
      ship.box(1.56, 1.85, z, 0.12, 0.42, 0.45, C.iron);
    }

    // Bow rail, bowsprit, rudder.
    ship.box(-2, 4.0, -10, 1.3, 0.35, 0.25, C.rail);
    ship.box(-1.5, 4.0, 10, 3.4, 0.35, 0.25, C.rail);
    ship.rope([-2, 4, -10], [-2, 6, -14], C.mast, 0.28, 0.34, 0);
    ship.box(-2, 1.5, 10.6, 0.5, 3.4, 0.3, C.rail);

    // Raised forecastle.
    for (let z = -9; z <= -7; z++) {
      const [min, max] = hullRange(z);
      for (let x = min + 1; x <= max - 1; x++) {
        ship.cube(x, 4, z, C.deck);
      }
    }
    ship.box(-2, 4.55, -9, 1.0, 0.35, 0.25, C.rail);
    ship.box(-2, 4.55, -8, 3.0, 0.35, 0.25, C.rail);

    // Aft cabin.
    for (let x = -3; x <= 0; x++) {
      for (let z = 6; z <= 8; z++) {
        for (let y = 4; y <= 5; y++) {
          ship.cube(x, y, z, ((x + z + y) & 1) ? C.woodLight : C.wood);
        }
      }
    }
    for (let x = -3; x <= 0; x++) {
      for (let z = 6; z <= 8; z++) ship.cube(x, 6, z, C.roofRed);
    }
    ship.cube(-2, 7, 7, C.roofDark);
    ship.cube(-1, 7, 7, C.roofDark);
    ship.box(-3.56, 5, 7, 0.12, 0.55, 0.55, C.windowWarm);
    ship.box(-3.56, 5, 8, 0.12, 0.55, 0.55, C.windowWarm);
    ship.box(-2, 5, 8.56, 0.55, 0.55, 0.12, C.windowWarm);
    ship.box(-1, 5, 8.56, 0.55, 0.55, 0.12, C.windowWarm);
    ship.box(-2, 4.05, 5.44, 0.85, 1.15, 0.12, C.door);

    // Deck props and sailors.
    crate(ship, -3, 3.5, 1, 0.7);
    barrel(ship, 0, 3.5, -2);
    person(ship, -3, 3.5, -3, C.white, C.blue);
    person(ship, 0, 3.5, 3, C.red, C.white);

    // Masts.
    function addMast(z, topY) {
      for (let y = 4; y <= topY; y++) {
        ship.box(-2, y, z, 0.55, 1.02, 0.55, C.mast);
      }
    }
    addMast(-6, 16);
    addMast(0, 19);
    addMast(4, 14);

    function yard(z, y, x0, x1) {
      ship.box((x0 + x1) / 2, y, z + 0.25, x1 - x0 + 1.65, 0.28, 0.34, C.mast);
    }

    function sail(z, x0, x1, y0, y1, bulge = 1.0, stripe = false) {
      const zBase = z + 0.55;
      for (let x = x0; x <= x1; x++) {
        for (let y = y0; y <= y1; y++) {
          const u = (x - x0) / (x1 - x0);
          const v = (y - y0) / (y1 - y0);
          const billow = bulge * Math.sin(Math.PI * u) * (0.35 + 0.65 * Math.sin(Math.PI * v));
          const zz = zBase + billow;

          let col = ((x + y) % 6 === 0) ? C.sailShade : C.sail;
          if (x === x0 || x === x1) col = C.sailSeam;
          if (stripe && y === y0 + 3) col = C.sailSeam;

          ship.box(x, y, zz, 0.98, 0.98, 0.22, col);
        }
      }
      yard(z, y1 + 0.5, x0, x1);
      yard(z, y0 - 0.5, x0, x1);
    }

    // Square sails.
    sail(-6, -5, 1, 7, 12, 0.9, false);
    sail(-6, -4, 0, 13, 15, 0.65, false);

    sail(0, -6, 2, 8, 14, 1.25, true);
    sail(0, -5, 1, 15, 18, 0.85, false);

    sail(4, -4, 0, 7, 11, 0.75, false);

    // Rigging.
    function stay(a, b, sag = 0.03) {
      ship.rope(a, b, C.rope, 0.42, 0.10, sag);
    }

    stay([-2, 19, 0], [-2, 4, -10]);
    stay([-2, 19, 0], [-2, 4, 10]);
    stay([-2, 16, -6], [-2, 6, -14]);
    stay([-2, 16, -6], [-2, 4, 0]);
    stay([-2, 14, 4], [-2, 4, 10]);

    for (const [top, z] of [[17, 0], [15, -6], [13, 4]]) {
      stay([-2, top, z], [-4, 4, z - 1]);
      stay([-2, top, z], [-4, 4, z + 1]);
      stay([-2, top, z], [1, 4, z - 1]);
      stay([-2, top, z], [1, 4, z + 1]);
    }

    // Flags.
    ship.box(-2, 20.2, 0, 0.28, 1.8, 0.28, C.mast);
    for (let i = 0; i < 5; i++) {
      ship.box(-2, 20.4 + 0.12 * Math.sin(i * 1.1), 0.75 + i * 0.85, 0.18, 0.56, 0.88, (i & 1) ? C.white : C.red);
    }
    ship.box(-2, 6.0, 10, 0.24, 4.0, 0.24, C.mast);
    for (let i = 0; i < 3; i++) {
      ship.box(-2, 7.4, 10.65 + i * 0.85, 0.18, 0.52, 0.85, i === 1 ? C.white : C.blue);
    }

    // ---------- Clouds and seagulls ----------
    const skyBits = new VoxelBuilder();

    function cloud(cx, cy, cz) {
      skyBits.box(cx, cy, cz, 6, 1.1, 3, C.white);
      skyBits.box(cx - 2.2, cy + 0.8, cz + 0.2, 3.5, 1.0, 2.2, C.cream);
      skyBits.box(cx + 2.4, cy + 0.6, cz - 0.2, 3.2, 0.9, 2.0, C.white);
      skyBits.box(cx + 0.3, cy + 1.5, cz, 2.6, 0.8, 1.8, C.white);
    }

    cloud(-18, 22, -16);
    cloud(5, 24, -22);
    cloud(-5, 23, 17);

    function seagull(x, y, z) {
      skyBits.box(x, y, z, 0.28, 0.12, 0.28, C.white);
      skyBits.box(x - 0.42, y + 0.06, z, 0.72, 0.08, 0.16, C.white, 0, 0, 0.35);
      skyBits.box(x + 0.42, y + 0.06, z, 0.72, 0.08, 0.16, C.white, 0, 0, -0.35);
    }

    seagull(-11, 18.5, -8);
    seagull(-14, 19.5, -4);
    seagull(2, 20, 10);

    // ---------- Build instanced meshes ----------
    scene.add(harbor.build());
    scene.add(ship.build());

    const skyMesh = skyBits.build();
    skyMesh.castShadow = false;
    skyMesh.receiveShadow = false;
    scene.add(skyMesh);

    // ---------- Animation ----------
    const clock = new THREE.Clock();
    const waterDummy = new THREE.Object3D();

    function animate() {
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();

      for (let i = 0; i < waterData.length; i++) {
        const d = waterData[i];
        waterDummy.position.set(d.x, -0.1 + 0.07 * Math.sin(t * 1.8 + d.phase), d.z);
        waterDummy.rotation.set(0, 0, 0);
        waterDummy.scale.set(1, 1, 1);
        waterDummy.updateMatrix();
        waterMesh.setMatrixAt(i, waterDummy.matrix);
      }
      waterMesh.instanceMatrix.needsUpdate = true;

      controls.update();
      renderer.render(scene, camera);
    }
    animate();

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  })();
  </script>
</body>
</html>
```