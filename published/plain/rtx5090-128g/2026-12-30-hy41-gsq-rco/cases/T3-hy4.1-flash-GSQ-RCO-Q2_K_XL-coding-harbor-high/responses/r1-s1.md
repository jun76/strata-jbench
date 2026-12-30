Save this as a single `.html` file and open it in Chrome. Drag to orbit, scroll to zoom, right-drag to pan.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Voxel Harbor — Sailing Ship Calling at a Harbor</title>
  <style>
    html, body {
      margin: 0;
      height: 100%;
      overflow: hidden;
      background: #a9dcff;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    canvas { display: block; }
    #hud {
      position: fixed;
      top: 16px;
      left: 16px;
      padding: 12px 16px;
      border-radius: 12px;
      color: #10243a;
      background: rgba(255, 255, 255, 0.72);
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
      pointer-events: none;
      user-select: none;
      backdrop-filter: blur(6px);
    }
    #hud h1 {
      margin: 0 0 4px;
      font-size: 16px;
      letter-spacing: 0.02em;
    }
    #hud p {
      margin: 0;
      font-size: 12px;
      opacity: 0.78;
    }
  </style>

  <script type="importmap">
  {
    "imports": {
      "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
      "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
    }
  }
  </script>
</head>
<body>
  <div id="hud">
    <h1>A Sailing Ship Calling at a Harbor</h1>
    <p>Drag: orbit · Scroll: zoom · Right-drag: pan</p>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    // ------------------------------------------------------------
    // Scene, camera, renderer
    // ------------------------------------------------------------
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xa9dcff);
    scene.fog = new THREE.Fog(0xa9dcff, 72, 150);

    const camera = new THREE.PerspectiveCamera(
      45,
      window.innerWidth / window.innerHeight,
      0.1,
      300
    );
    camera.position.set(38, 27, 38);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    document.body.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 5, 4);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.minDistance = 18;
    controls.maxDistance = 120;
    controls.maxPolarAngle = Math.PI * 0.49;
    controls.update();

    // ------------------------------------------------------------
    // Lighting
    // ------------------------------------------------------------
    const hemi = new THREE.HemisphereLight(0xdff4ff, 0x5a7553, 0.95);
    scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xfff0d0, 1.45);
    sun.position.set(40, 60, 28);
    sun.target.position.set(0, 0, 0);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -60;
    sun.shadow.camera.right = 60;
    sun.shadow.camera.top = 60;
    sun.shadow.camera.bottom = -60;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 160;
    sun.shadow.bias = -0.0005;
    sun.shadow.normalBias = 0.03;
    scene.add(sun);
    scene.add(sun.target);

    // ------------------------------------------------------------
    // Voxel palette
    // ------------------------------------------------------------
    const C = {
      water: [0x4fb4dc, 0x54bfe3, 0x47aad5, 0x5fc8e8, 0x3f9fca],
      foam: 0xeafcff,

      stone: [0xb8b2a6, 0xc7c1b5, 0xaaa59a, 0xd0cabc],
      quayLip: 0xd7d1c4,
      grass: [0x66ad55, 0x72b85d, 0x5fa04e, 0x7ec067],

      wood: 0xa66d3f,
      woodLight: 0xc7935a,
      woodAlt: 0xd4a36a,
      woodDark: 0x5e3922,

      hull: 0x6c3e25,
      hullDark: 0x3e2518,
      stripe: 0xe0bc72,

      sail: 0xf7f2e1,
      sailShade: 0xe9dfc5,
      rope: 0x3a2b1f,

      brick: 0xb85d47,
      brickDark: 0x9b4938,
      roof: 0x4b5d70,
      roofLight: 0x60758a,
      creamWall: 0xe8ddc5,
      orangeRoof: 0xc86a43,
      window: 0x8bd7f5,

      red: 0xd64a3c,
      white: 0xf8f5eb,
      blue: 0x356fa8,
      iron: 0x4a5056,
      gold: 0xe7c45e,
      lantern: 0xffdf77,

      cloud: 0xffffff,
      cloudShade: 0xdfeaf5,
      skin: 0xf0c29a,
      pants: 0x3c526e
    };

    // ------------------------------------------------------------
    // Deterministic hash and instanced voxel batching
    // ------------------------------------------------------------
    function hash(x, z) {
      const n = Math.sin(x * 127.1 + z * 311.7) * 43758.5453;
      return n - Math.floor(n);
    }

    function pick(arr, x, z) {
      return arr[Math.floor(hash(x, z) * arr.length)];
    }

    const boxGeo = new THREE.BoxGeometry(1, 1, 1);

    class VoxelBatch {
      constructor(opts = {}) {
        this.opts = opts;
        this.groups = new Map();
      }

      add(color, x, y, z, sx = 1, sy = 1, sz = 1, q = null) {
        let arr = this.groups.get(color);
        if (!arr) {
          arr = [];
          this.groups.set(color, arr);
        }
        arr.push({ x, y, z, sx, sy, sz, q: q ? q.clone() : null });
      }

      beam(color, a, b, thickness = 0.15) {
        const va = new THREE.Vector3(a[0], a[1], a[2]);
        const vb = new THREE.Vector3(b[0], b[1], b[2]);
        const dir = vb.clone().sub(va);
        const len = dir.length();
        if (len < 1e-5) return;

        const q = new THREE.Quaternion().setFromUnitVectors(
          new THREE.Vector3(0, 1, 0),
          dir.clone().normalize()
        );

        this.add(
          color,
          (a[0] + b[0]) / 2,
          (a[1] + b[1]) / 2,
          (a[2] + b[2]) / 2,
          thickness,
          len,
          thickness,
          q
        );
      }

      flush(scene) {
        const dummy = new THREE.Object3D();

        for (const [color, items] of this.groups) {
          const mat = new THREE.MeshStandardMaterial({
            color,
            roughness: this.opts.roughness ?? 0.85,
            metalness: this.opts.metalness ?? 0,
            emissive: this.opts.emissive ?? 0x000000,
            emissiveIntensity: this.opts.emissiveIntensity ?? 0
          });

          const mesh = new THREE.InstancedMesh(boxGeo, mat, items.length);
          mesh.castShadow = this.opts.castShadow ?? true;
          mesh.receiveShadow = this.opts.receiveShadow ?? true;

          for (let i = 0; i < items.length; i++) {
            const it = items[i];
            dummy.position.set(it.x, it.y, it.z);
            dummy.scale.set(it.sx, it.sy, it.sz);

            if (it.q) dummy.quaternion.copy(it.q);
            else dummy.quaternion.identity();

            dummy.updateMatrix();
            mesh.setMatrixAt(i, dummy.matrix);
          }

          mesh.instanceMatrix.needsUpdate = true;
          mesh.computeBoundingSphere();
          scene.add(mesh);
        }
      }
    }

    const waterBatch = new VoxelBatch({
      castShadow: false,
      receiveShadow: true,
      roughness: 0.35,
      metalness: 0.05
    });
    const foamBatch = new VoxelBatch({
      castShadow: false,
      receiveShadow: false,
      roughness: 0.6
    });
    const solid = new VoxelBatch({
      castShadow: true,
      receiveShadow: true,
      roughness: 0.85
    });
    const cloudBatch = new VoxelBatch({
      castShadow: false,
      receiveShadow: false,
      roughness: 1
    });
    const glowBatch = new VoxelBatch({
      castShadow: false,
      receiveShadow: false,
      roughness: 0.3,
      emissive: 0xffc45a,
      emissiveIntensity: 0.9
    });

    // ------------------------------------------------------------
    // Small voxel helpers
    // ------------------------------------------------------------
    function fillRect(batch, color, x0, x1, z0, z1, y, height = 1, sx = 1, sz = 1) {
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          batch.add(color, x, y, z, sx, height, sz);
        }
      }
    }

    function addBollard(batch, x, baseY, z) {
      batch.add(C.iron, x, baseY + 0.24, z, 0.36, 0.48, 0.36);
      batch.add(C.iron, x, baseY + 0.52, z, 0.52, 0.12, 0.52);
    }

    function addCrate(batch, x, baseY, z, s = 1) {
      batch.add(C.woodLight, x, baseY + s / 2, z, s, s, s);
      const bandY = baseY + s / 2;
      batch.add(C.woodDark, x, bandY, z + s / 2 + 0.025, s * 0.95, s * 0.12, 0.05);
      batch.add(C.woodDark, x, bandY, z - s / 2 - 0.025, s * 0.95, s * 0.12, 0.05);
      batch.add(C.woodDark, x + s / 2 + 0.025, bandY, z, 0.05, s * 0.12, s * 0.95);
      batch.add(C.woodDark, x - s / 2 - 0.025, bandY, z, 0.05, s * 0.12, s * 0.95);
    }

    function addBarrel(batch, x, baseY, z, h = 0.9, s = 0.65) {
      batch.add(C.woodDark, x, baseY + h / 2, z, s, h, s);
      batch.add(C.iron, x, baseY + h * 0.3, z, s + 0.05, 0.08, s + 0.05);
      batch.add(C.iron, x, baseY + h * 0.72, z, s + 0.05, 0.08, s + 0.05);
    }

    function addPerson(batch, x, baseY, z, shirt, pants = C.pants) {
      batch.add(pants, x - 0.18, baseY + 0.35, z, 0.28, 0.7, 0.35);
      batch.add(pants, x + 0.18, baseY + 0.35, z, 0.28, 0.7, 0.35);
      batch.add(shirt, x, baseY + 1.05, z, 0.7, 0.75, 0.45);
      batch.add(C.skin, x, baseY + 1.65, z, 0.45, 0.45, 0.45);
      batch.add(shirt, x - 0.5, baseY + 1.05, z, 0.22, 0.65, 0.25);
      batch.add(shirt, x + 0.5, baseY + 1.05, z, 0.22, 0.65, 0.25);
    }

    function addCloud(batch, cx, cy, cz) {
      batch.add(C.cloud, cx, cy, cz, 4, 1.2, 3);
      batch.add(C.cloudShade, cx + 2, cy + 0.8, cz - 0.4, 3, 1.1, 2);
      batch.add(C.cloud, cx - 2, cy + 0.5, cz + 0.5, 3, 1.0, 2);
      batch.add(C.cloud, cx + 0.2, cy + 1.5, cz, 2, 1.0, 2);
    }

    function shipHalf(x) {
      if (x === -11) return 2;
      if (x === -10) return 3;
      if (x <= 7) return 4;
      if (x === 8) return 4;
      if (x === 9) return 3;
      if (x === 10) return 2;
      if (x === 11) return 1;
      if (x === 12) return 0;
      return 4;
    }

    function addPlankBetween(batch, color, a, b, width, thickness) {
      const va = new THREE.Vector3(a[0], a[1], a[2]);
      const vb = new THREE.Vector3(b[0], b[1], b[2]);
      const dir = vb.clone().sub(va);
      const len = dir.length();
      const q = new THREE.Quaternion().setFromUnitVectors(
        new THREE.Vector3(0, 1, 0),
        dir.clone().normalize()
      );
      batch.add(
        color,
        (a[0] + b[0]) / 2,
        (a[1] + b[1]) / 2,
        (a[2] + b[2]) / 2,
        width,
        len,
        thickness,
        q
      );
    }

    function addSquareSail(batch, mastX, yBottom, yTop, halfSpan, bulge, rows, cols) {
      const rowH = (yTop - yBottom) / rows;

      for (let r = 0; r < rows; r++) {
        const y = yBottom + (r + 0.5) * rowH;
        const rowSpan = halfSpan - (r === 0 || r === rows - 1 ? 0.35 : 0);
        const colStep = (2 * rowSpan) / (cols - 1);

        for (let c = 0; c < cols; c++) {
          const z = 1 - rowSpan + c * colStep;
          const u = (z - 1) / (rowSpan || 1);
          const bulgeX = Math.round(bulge * (1 - u * u) * 2) / 2;
          const color = (r + c) % 9 === 0 ? C.sailShade : C.sail;

          batch.add(
            color,
            mastX + 0.25 + bulgeX,
            y,
            z,
            0.22,
            rowH * 0.98,
            colStep * 0.98
          );
        }
      }

      batch.beam(
        C.woodDark,
        [mastX, yBottom, 1 - halfSpan - 0.5],
        [mastX, yBottom, 1 + halfSpan + 0.5],
        0.22
      );
      batch.beam(
        C.woodDark,
        [mastX, yTop, 1 - halfSpan - 0.5],
        [mastX, yTop, 1 + halfSpan + 0.5],
        0.22
      );
    }

    // ------------------------------------------------------------
    // Water
    // ------------------------------------------------------------
    for (let x = -48; x <= 48; x++) {
      for (let z = -42; z <= 13; z++) {
        waterBatch.add(pick(C.water, x, z), x, -0.15, z, 1, 0.3, 1);
      }
    }

    function addFoam(x, z, sx = 0.9, sz = 0.35) {
      foamBatch.add(C.foam, x, 0.035, z, sx, 0.07, sz);
    }

    // Foam along stone shoreline
    for (let x = -40; x <= 40; x++) {
      if (hash(x, 14) > 0.28) addFoam(x, 13.35, 0.9, 0.25);
    }

    // Foam along pier edge
    for (let x = -16; x <= 16; x++) {
      if (hash(x, 7) > 0.35) addFoam(x, 7.2, 0.8, 0.3);
    }

    // Foam alongside the ship
    for (let x = -11; x <= 12; x++) {
      const half = shipHalf(x);
      const z = half > 0 ? 1 + half + 0.9 : 2.2;
      if (hash(x, z) > 0.25) addFoam(x, z, 0.85, 0.35);
    }

    // ------------------------------------------------------------
    // Land, stone quay, wooden pier
    // ------------------------------------------------------------
    for (let x = -48; x <= 48; x++) {
      for (let z = 14; z <= 42; z++) {
        const color =
          z <= 18 ? pick(C.stone, x, z) :
          z <= 22 ? pick(C.stone, x + 17, z + 9) :
          pick(C.grass, x, z);

        solid.add(color, x, 0.6, z, 1, 1.2, 1);
      }
    }

    // Stone lip along the quay, except where the pier joins
    for (let x = -48; x <= 48; x++) {
      if (x >= -16 && x <= 16) continue;
      solid.add(C.quayLip, x, 1.23, 13.65, 1, 0.08, 0.35);
    }

    // Wooden pier planks
    for (let x = -16; x <= 16; x++) {
      for (let z = 8; z <= 13; z++) {
        solid.add((x + z) % 5 === 0 ? C.woodAlt : C.wood, x, 1.12, z, 1, 0.16, 1);
      }
    }

    // Pier support posts
    for (const x of [-16, -10, -4, 4, 10, 16]) {
      for (const z of [8, 11, 13]) {
        solid.add(C.woodDark, x, 0.5, z, 0.45, 2.0, 0.45);
        solid.add(C.woodDark, x, 1.55, z, 0.55, 0.12, 0.55);
      }
    }

    // Low pier rail along sea edge, with gap for gangplank
    for (let x = -16; x <= 16; x++) {
      if (x >= 3 && x <= 5) continue;
      solid.add(C.woodDark, x, 1.42, 7.6, 1, 0.18, 0.18);
    }

    // Bollards
    for (const x of [-10, 8]) addBollard(solid, x, 1.2, 8);
    for (const x of [-32, -22, 22, 32]) addBollard(solid, x, 1.2, 14.2);

    // Dock lanterns
    for (const x of [-15, 15]) {
      solid.add(C.iron, x, 2.0, 8, 0.18, 1.6, 0.18);
      glowBatch.add(C.lantern, x, 2.95, 8, 0.45, 0.45, 0.45);
      solid.add(C.iron, x, 3.25, 8, 0.55, 0.15, 0.55);
    }

    // ------------------------------------------------------------
    // Harbor buildings
    // ------------------------------------------------------------
    // Brick warehouse
    const wx0 = -31, wx1 = -19, wz0 = 20, wz1 = 28;
    for (let x = wx0; x <= wx1; x++) {
      for (let z = wz0; z <= wz1; z++) {
        for (let y = 1.7; y <= 5.7; y += 1) {
          if (x === wx0 || x === wx1 || z === wz0 || z === wz1) {
            const brickColor = (x + z + Math.round(y)) % 7 === 0 ? C.brickDark : C.brick;
            solid.add(brickColor, x, y, z, 1, 1, 1);
          }
        }
      }
    }

    fillRect(solid, C.roof, wx0 - 1, wx1 + 1, wz0 - 1, wz1 + 1, 6.35, 0.7);
    fillRect(solid, C.roofLight, wx0, wx1, wz0, wz1, 7.05, 0.7);
    fillRect(solid, C.roof, wx0 + 1, wx1 - 1, wz0 + 1, wz1 - 1, 7.75, 0.7);

    solid.add(C.woodDark, -25, 2.2, 19.42, 2, 2, 0.12);
    for (const x of [-29, -27, -22, -20]) {
      solid.add(C.window, x, 4.0, 19.42, 0.8, 0.8, 0.12);
    }
    solid.add(C.window, -25, 5.0, 19.42, 0.8, 0.5, 0.12);

    // Harbor master house
    const hx0 = 17, hx1 = 23, hz0 = 23, hz1 = 28;
    for (let x = hx0; x <= hx1; x++) {
      for (let z = hz0; z <= hz1; z++) {
        for (let y = 1.7; y <= 3.7; y += 1) {
          if (x === hx0 || x === hx1 || z === hz0 || z === hz1) {
            solid.add(C.creamWall, x, y, z, 1, 1, 1);
          }
        }
      }
    }

    fillRect(solid, C.orangeRoof, hx0 - 1, hx1 + 1, hz0 - 1, hz1 + 1, 4.35, 0.7);
    fillRect(solid, C.orangeRoof, hx0, hx1, hz0, hz1, 5.05, 0.7);
    solid.add(C.woodDark, 20, 2.1, 22.42, 1.4, 1.8, 0.12);
    solid.add(C.window, 18, 3.0, 22.42, 0.8, 0.7, 0.12);
    solid.add(C.window, 22, 3.0, 22.42, 0.8, 0.7, 0.12);

    // Lighthouse
    const lx = 27, lz = 18;
    for (let i = 0; i <= 8; i++) {
      const y = 1.7 + i;
      const stripeColor = Math.floor(i / 2) % 2 === 0 ? C.white : C.red;
      for (let x = lx - 1; x <= lx + 1; x++) {
        for (let z = lz - 1; z <= lz + 1; z++) {
          solid.add(stripeColor, x, y, z, 1, 1, 1);
        }
      }
    }

    fillRect(solid, C.quayLip, lx - 1, lx + 1, lz - 1, lz + 1, 10.3, 0.25);

    for (let x = lx - 1; x <= lx + 1; x++) {
      for (let z = lz - 1; z <= lz + 1; z++) {
        glowBatch.add(C.lantern, x, 11.0, z, 0.9, 1.2, 0.9);
      }
    }

    solid.add(C.iron, lx, 11.0, lz, 0.15, 1.35, 0.15);
    fillRect(solid, C.red, lx - 1, lx + 1, lz - 1, lz + 1, 11.85, 0.5);
    solid.add(C.red, lx, 12.35, lz, 1.2, 0.5, 1.2);
    solid.add(C.woodDark, lx, 2.2, 16.42, 0.9, 1.7, 0.12);

    const lighthouseLight = new THREE.PointLight(0xffcf70, 24, 35, 2);
    lighthouseLight.position.set(lx, 11.0, lz);
    scene.add(lighthouseLight);

    // Harbor crane
    for (let x = 12; x <= 14; x++) {
      for (let z = 15; z <= 17; z++) {
        solid.add(C.iron, x, 1.5, z, 1, 0.6, 1);
      }
    }
    solid.add(C.iron, 13, 4.5, 16, 0.7, 6.0, 0.7);
    solid.beam(C.iron, [13, 7.4, 16], [10, 9.0, 8.5], 0.45);
    solid.beam(C.iron, [13, 7.4, 16], [13, 7.4, 19.0], 0.35);
    solid.add(C.iron, 13, 6.2, 19, 1.2, 1.0, 1.2);
    solid.beam(C.rope, [10, 9.0, 8.5], [10, 4.35, 8.5], 0.06);
    addCrate(solid, 10, 3.2, 8.5, 1.1);

    // Cargo on quay and pier
    addCrate(solid, -14, 1.2, 16, 1);
    addCrate(solid, -13, 1.2, 16, 1);
    addCrate(solid, -14, 2.2, 16, 1);
    addBarrel(solid, -11, 1.2, 16);

    addCrate(solid, -12, 1.2, 10, 1);
    addBarrel(solid, 12, 1.2, 10);
    addBarrel(solid, 13, 1.2, 10);

    // Dock workers
    addPerson(solid, -7, 1.2, 11, C.red);
    addPerson(solid, 2, 1.2, 12, C.blue);
    addPerson(solid, -17, 1.2, 15, C.gold);
    addPerson(solid, 16, 1.2, 15, C.white);

    // ------------------------------------------------------------
    // Sailing ship
    // ------------------------------------------------------------
    const centerZ = 1;

    // Hull and deck
    for (let x = -11; x <= 12; x++) {
      const half = shipHalf(x);
      const lowerHalf = Math.max(0, half - 1);

      // Lower dark hull, partly submerged
      for (let z = centerZ - lowerHalf; z <= centerZ + lowerHalf; z++) {
        solid.add(C.hullDark, x, -0.05, z, 1, 0.45, 1);
      }

      // Main hull
      for (let z = centerZ - half; z <= centerZ + half; z++) {
        solid.add(C.hull, x, 0.42, z, 1, 0.55, 1);
        solid.add(z === centerZ - half || z === centerZ + half ? C.hullDark : C.hull,
          x, 0.92, z, 1, 0.5, 1);

        const deckColor = Math.abs(x) % 2 === 0 ? C.woodLight : C.woodAlt;
        solid.add(deckColor, x, 1.22, z, 1, 0.14, 1);
      }

      if (half > 0) {
        // Painted side stripe
        solid.add(C.stripe, x, 0.72, centerZ + half + 0.52, 1, 0.14, 0.08);
        solid.add(C.stripe, x, 0.72, centerZ - half - 0.52, 1, 0.14, 0.08);

        // Gunwale
        solid.add(C.woodDark, x, 1.45, centerZ + half, 1, 0.32, 0.35);
        solid.add(C.woodDark, x, 1.45, centerZ - half, 1, 0.32, 0.35);
      }
    }

    // Gunwale posts
    for (let x = -10; x <= 10; x += 3) {
      const half = shipHalf(x);
      if (half <= 0) continue;
      if (!(x >= 2 && x <= 5)) {
        solid.add(C.woodDark, x, 1.75, centerZ + half, 0.28, 0.45, 0.28);
      }
      solid.add(C.woodDark, x, 1.75, centerZ - half, 0.28, 0.45, 0.28);
    }

    // Raised stern castle
    for (let x = -11; x <= -8; x++) {
      const innerHalf = Math.min(2, Math.max(0, shipHalf(x) - 1));
      for (let z = centerZ - innerHalf; z <= centerZ + innerHalf; z++) {
        solid.add(C.woodDark, x, 1.55, z, 1, 0.45, 1);
        solid.add(C.wood, x, 2.15, z, 1, 0.55, 1);
        solid.add(C.wood, x, 2.75, z, 1, 0.55, 1);
        solid.add(C.woodLight, x, 3.15, z, 1, 0.14, 1);
      }
    }
    for (const x of [-10, -9, -8]) {
      glowBatch.add(C.lantern, x, 2.5, 3.55, 0.6, 0.55, 0.08);
    }

    // Raised forecastle and bowsprit
    for (let x = 8; x <= 11; x++) {
      const innerHalf = Math.max(0, shipHalf(x) - 1);
      for (let z = centerZ - innerHalf; z <= centerZ + innerHalf; z++) {
        solid.add(C.wood, x, 1.55, z, 1, 0.45, 1);
        solid.add(C.woodLight, x, 1.85, z, 1, 0.14, 1);
      }
    }
    solid.beam(C.woodDark, [11, 1.7, 1], [15.5, 2.5, 1], 0.3);
    solid.add(C.gold, 12.5, 1.4, 1, 0.7, 0.7, 0.7);

    // Deck hatch, cargo, sailor
    solid.add(C.woodDark, -2, 1.36, 1, 3, 0.14, 2.5);
    solid.add(C.woodLight, -2, 1.44, 1, 2.5, 0.1, 2);
    addCrate(solid, 3, 1.29, -1, 0.9);
    addBarrel(solid, 4, 1.29, -1, 0.8, 0.55);
    addCrate(solid, -4, 1.29, 3, 0.8);
    addPerson(solid, 2, 1.29, 4, C.blue);

    // Masts
    function addMast(x, topY) {
      solid.add(C.woodDark, x, (1.29 + topY) / 2, 1, 0.55, topY - 1.29, 0.55);
      solid.add(C.iron, x, 1.35, 1, 0.8, 0.12, 0.8);
    }

    addMast(-7, 10.5);
    addMast(0, 15.2);
    addMast(6, 12.2);

    // Crow's nest
    fillRect(solid, C.wood, -1, 1, 0, 2, 11.85, 0.25);
    for (const x of [-1, 1]) {
      for (const z of [0, 2]) {
        solid.add(C.woodDark, x, 12.15, z, 0.2, 0.5, 0.2);
      }
    }

    // Square sails
    addSquareSail(solid, -7, 3.0, 6.2, 2.5, 0.5, 5, 9);
    addSquareSail(solid, -7, 7.0, 9.2, 1.8, 0.3, 4, 7);

    addSquareSail(solid, 0, 3.3, 7.4, 4.2, 0.9, 6, 11);
    addSquareSail(solid, 0, 8.2, 11.7, 3.2, 0.7, 5, 9);
    addSquareSail(solid, 0, 12.3, 14.1, 2.2, 0.5, 4, 7);

    addSquareSail(solid, 6, 3.2, 6.5, 3.3, 0.6, 5, 9);
    addSquareSail(solid, 6, 7.2, 10.2, 2.5, 0.4, 4, 7);

    // Rigging
    solid.beam(C.rope, [0, 15.2, 1], [12, 1.7, 1], 0.07);
    solid.beam(C.rope, [0, 15.2, 1], [-11, 3.1, 1], 0.07);
    solid.beam(C.rope, [0, 15.2, 1], [0, 1.5, 5], 0.07);
    solid.beam(C.rope, [0, 15.2, 1], [0, 1.5, -3], 0.07);

    solid.beam(C.rope, [6, 12.2, 1], [11.5, 1.8, 1], 0.07);
    solid.beam(C.rope, [6, 12.2, 1], [6, 1.5, 5], 0.07);
    solid.beam(C.rope, [6, 12.2, 1], [6, 1.5, -3], 0.07);

    solid.beam(C.rope, [-7, 10.5, 1], [-11, 3.1, 1], 0.07);
    solid.beam(C.rope, [-7, 10.5, 1], [-7, 1.5, 4], 0.07);
    solid.beam(C.rope, [-7, 10.5, 1], [-7, 1.5, -2], 0.07);

    // Main mast pennant
    solid.add(C.woodDark, 0, 15.55, 1, 0.15, 0.7, 0.15);
    solid.add(C.red, -0.9, 15.65, 1, 1.5, 0.4, 0.12);
    solid.add(C.white, -2.0, 15.65, 1, 0.7, 0.3, 0.12);

    // Gangplank from pier to ship
    addPlankBetween(solid, C.woodLight, [4, 1.38, 4.9], [4, 1.22, 7.7], 2, 0.22);
    solid.beam(C.woodDark, [3, 1.58, 5.0], [3, 1.42, 7.7], 0.1);
    solid.beam(C.woodDark, [5, 1.58, 5.0], [5, 1.42, 7.7], 0.1);

    // Mooring ropes
    solid.beam(C.rope, [-10, 1.7, 8], [-9, 1.5, 5.5], 0.07);
    solid.beam(C.rope, [8, 1.7, 8], [8, 1.5, 5.5], 0.07);

    // ------------------------------------------------------------
    // Clouds
    // ------------------------------------------------------------
    addCloud(cloudBatch, -25, 22, -30);
    addCloud(cloudBatch, 16, 24, -25);
    addCloud(cloudBatch, 36, 21, -12);
    addCloud(cloudBatch, -42, 20, 10);

    // ------------------------------------------------------------
    // Flush all voxel batches into GPU instanced meshes
    // ------------------------------------------------------------
    waterBatch.flush(scene);
    foamBatch.flush(scene);
    solid.flush(scene);
    cloudBatch.flush(scene);
    glowBatch.flush(scene);

    // ------------------------------------------------------------
    // Render loop
    // ------------------------------------------------------------
    function animate() {
      requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    }
    animate();

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>
```