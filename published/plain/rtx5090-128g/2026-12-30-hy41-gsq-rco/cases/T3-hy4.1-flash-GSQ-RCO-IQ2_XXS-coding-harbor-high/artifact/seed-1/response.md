Save this as `harbor.html` and open it in Chrome. Drag with the mouse to orbit, scroll to zoom, right-drag to pan.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Voxel Harbor — Sailing Ship Calling at a Harbor</title>
  <style>
    html, body {
      height: 100%;
      margin: 0;
      overflow: hidden;
      background: #a8dcf5;
    }
    canvas {
      display: block;
    }
    #hud {
      position: fixed;
      left: 16px;
      top: 16px;
      padding: 12px 16px;
      color: #17324a;
      background: rgba(255, 255, 255, 0.78);
      border: 1px solid rgba(255, 255, 255, 0.9);
      border-radius: 12px;
      font-family: system-ui, -apple-system, Segoe UI, sans-serif;
      box-shadow: 0 8px 24px rgba(25, 55, 80, 0.18);
      pointer-events: none;
    }
    #hud h1 {
      margin: 0 0 4px;
      font-size: 16px;
    }
    #hud p {
      margin: 0;
      font-size: 12px;
      opacity: 0.8;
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
    <h1>Voxel Harbor</h1>
    <p>Drag to orbit • Scroll to zoom • Right-drag to pan</p>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    // Small voxel unit. All scene geometry is built from scaled cubes.
    const V = 0.5;

    const C = {
      sky: '#a8dcf5',
      waterDeep: '#16638f',
      waterMid: '#2383b7',
      waterLight: '#38a8d6',
      foam: '#e9fbff',

      stone: '#a0a7aa',
      stoneDark: '#69757c',
      stoneLight: '#c4cccd',

      woodDark: '#442818',
      wood: '#73452a',
      woodLight: '#b88450',
      deck: '#c9975d',

      hullDark: '#3a2419',
      hullRed: '#9d3328',
      gold: '#d6a64a',
      rope: '#6d4c2e',
      mast: '#5a3520',
      porthole: '#244d68',

      sail: '#f6f1e2',
      sailShade: '#e2d9c4',
      sailStripe: '#d8cbb0',

      brick: '#a75b45',
      roof: '#6b3a2d',
      roofDark: '#4e2922',
      windowGlow: '#ffe6a0',
      lantern: '#ffd86b',
      metal: '#39424a',

      crate: '#c98e52',
      barrel: '#8b5a34',

      lighthouseWhite: '#f4f3ec',
      lighthouseRed: '#c83a33',

      flagRed: '#c72c2c',
      flagWhite: '#f8f8f4',
      flagBlue: '#315c9a',

      cloud: '#f7fcff',
      cloudHighlight: '#ffffff',
      skin: '#e0a87a',
      shirtBlue: '#3e75a5',
      shirtRed: '#b44a3a'
    };

    // Deterministic pseudo-random for repeatable voxel variation.
    let seed = 5556444549;
    function rand() {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    }

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(C.sky);
    scene.fog = new THREE.Fog(C.sky, 42, 95);

    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      powerPreference: 'high-performance'
    });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    document.body.appendChild(renderer.domElement);

    const camera = new THREE.PerspectiveCamera(
      45,
      window.innerWidth / window.innerHeight,
      0.1,
      150
    );
    camera.position.set(21, 15, 23);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(2, 5, -1);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.minDistance = 10;
    controls.maxDistance = 70;
    controls.maxPolarAngle = Math.PI * 0.49;
    controls.update();

    scene.add(new THREE.HemisphereLight(0xdff5ff, 0x52606c, 1.1));

    const sun = new THREE.DirectionalLight(0xfff4d6, 2.25);
    sun.position.set(-18, 30, 16);
    sun.target.position.set(2, 2, -2);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -32;
    sun.shadow.camera.right = 32;
    sun.shadow.camera.top = 32;
    sun.shadow.camera.bottom = -32;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 75;
    sun.shadow.bias = -0.0005;
    scene.add(sun);
    scene.add(sun.target);

    const X_AXIS = new THREE.Vector3(1, 0, 0);
    const Y_AXIS = new THREE.Vector3(0, 1, 0);
    const IDENTITY = new THREE.Quaternion();

    // Grid coordinate to world point:
    // cx,cz are voxel-grid centers; level is height in voxel units from water surface.
    function P(cx, level, cz) {
      return new THREE.Vector3(cx * V, level * V, cz * V);
    }

    class VoxelBuilder {
      constructor() {
        this.geometry = new THREE.BoxGeometry(1, 1, 1);
        this.groups = new Map();
      }

      addRaw(x, y, z, color, sx = V, sy = V, sz = V, quat = null, opts = {}) {
        const emissive = !!opts.emissive;
        const cast = opts.cast !== false;
        const receive = opts.receive !== false;
        const key = `${color}|${emissive}|${cast}|${receive}`;

        if (!this.groups.has(key)) {
          this.groups.set(key, {
            color,
            emissive,
            cast,
            receive,
            items: []
          });
        }

        this.groups.get(key).items.push({
          x, y, z, sx, sy, sz,
          quat: quat ? quat.clone() : null
        });
      }

      // cx,cz = grid center. by = bottom grid level.
      put(cx, by, cz, color, w = 1, h = 1, d = 1, opts = {}) {
        this.addRaw(
          cx * V,
          (by + h / 2) * V,
          cz * V,
          color,
          w * V,
          h * V,
          d * V,
          null,
          opts
        );
      }

      beam(a, b, color, thickness = V * 0.6, opts = {}) {
        const dir = new THREE.Vector3().subVectors(b, a);
        const len = dir.length();
        if (len < 1e-5) return;

        const q = new THREE.Quaternion().setFromUnitVectors(Y_AXIS, dir.normalize());
        const mid = new THREE.Vector3().addVectors(a, b).multiplyScalar(0.5);

        this.addRaw(mid.x, mid.y, mid.z, color, thickness, len, thickness, q, opts);
      }

      plank(a, b, color, height = V * 0.5, width = V * 3, opts = {}) {
        const dir = new THREE.Vector3().subVectors(b, a);
        const len = dir.length();
        if (len < 1e-5) return;

        const q = new THREE.Quaternion().setFromUnitVectors(X_AXIS, dir.normalize());
        const mid = new THREE.Vector3().addVectors(a, b).multiplyScalar(0.5);

        this.addRaw(mid.x, mid.y, mid.z, color, len, height, width, q, opts);
      }

      build(parent) {
        const dummy = new THREE.Object3D();

        for (const g of this.groups.values()) {
          const material = new THREE.MeshStandardMaterial({
            color: new THREE.Color(g.color),
            roughness: 0.85,
            metalness: g.color === C.metal || g.color === C.gold ? 0.35 : 0,
            emissive: g.emissive ? new THREE.Color(g.color) : new THREE.Color(0x000000),
            emissiveIntensity: g.emissive ? 0.65 : 0
          });

          const mesh = new THREE.InstancedMesh(this.geometry, material, g.items.length);

          g.items.forEach((it, i) => {
            dummy.position.set(it.x, it.y, it.z);
            dummy.quaternion.copy(it.quat || IDENTITY);
            dummy.scale.set(it.sx, it.sy, it.sz);
            dummy.updateMatrix();
            mesh.setMatrixAt(i, dummy.matrix);
          });

          mesh.instanceMatrix.needsUpdate = true;
          mesh.castShadow = g.cast;
          mesh.receiveShadow = g.receive;
          mesh.computeBoundingSphere();
          parent.add(mesh);
        }
      }
    }

    const v = new VoxelBuilder();

    function hullHalf(z) {
      if (z <= -18) return 1;
      if (z < -8) return Math.max(1, Math.round(4 * (z + 19) / 11));
      if (z > 10) return Math.max(1, Math.round(4 * (15 - z) / 5));
      return 4;
    }

    function addWater() {
      for (let ix = -36; ix <= 36; ix++) {
        for (let iz = -32; iz <= 32; iz++) {
          const r = rand();
          const c = r < 0.40 ? C.waterDeep : r < 0.78 ? C.waterMid : C.waterLight;
          const wave = Math.sin(ix * 0.35 + iz * 0.18) * V * 0.08;

          v.addRaw(
            ix * V,
            -V / 2 + wave,
            iz * V,
            c,
            V,
            V,
            V,
            null,
            { cast: false, receive: true }
          );

          if (r > 0.965) {
            v.addRaw(
              ix * V,
              wave + V * 0.06,
              iz * V,
              C.foam,
              V * 0.85,
              V * 0.18,
              V * 0.85,
              null,
              { cast: false, receive: false }
            );
          }
        }
      }
    }

    function addQuay() {
      // Solid stone quay foundation and top surface.
      for (let ix = 14; ix <= 36; ix++) {
        for (let iz = -24; iz <= 24; iz++) {
          for (let by = 0; by <= 3; by++) {
            let c = C.stone;
            if (ix === 14 || ix === 36 || iz === -24 || iz === 24) c = C.stoneDark;
            if (rand() < 0.12) c = C.stoneLight;
            v.put(ix, by, iz, c);
          }

          const woodDeck = ix >= 15 && ix <= 18 && Math.abs(iz) <= 20;
          let top = woodDeck
            ? (iz % 2 === 0 ? C.woodLight : C.deck)
            : (rand() < 0.12 ? C.stoneLight : C.stone);
          v.put(ix, 4, iz, top);
        }
      }

      // Stone coping along harbor edge.
      for (let iz = -24; iz <= 24; iz++) {
        v.put(14, 4, iz, C.stoneLight);
      }

      // Mooring bollards.
      for (const iz of [-16, -6, 4, 14]) {
        v.put(15, 5, iz, C.metal, 1, 2, 1);
        v.put(15, 7, iz, C.metal, 1.5, 0.45, 1.5);
      }
    }

    function addWarehouse(cx, cz, width, depth, height, wallColor, roofColor) {
      const left = cx - width / 2;
      const right = cx + width / 2;
      const back = cz - depth / 2;
      const front = cz + depth / 2;
      const wallBottom = 5;
      const roofBase = wallBottom + height;

      for (let by = wallBottom; by < roofBase; by++) {
        for (let ix = left; ix <= right; ix++) {
          for (let iz = back; iz <= front; iz++) {
            const isWall =
              ix === left || ix === right || iz === back || iz === front;
            if (!isWall) continue;

            let c = wallColor;
            if (by === wallBottom || by === roofBase - 1) c = C.stoneLight;
            if ((ix === left || ix === right) && (iz === back || iz === front)) {
              c = C.stoneLight;
            }

            // Front windows.
            if (
              iz === front &&
              (by === wallBottom + 2 || by === wallBottom + 3) &&
              (ix === cx - 3 || ix === cx || ix === cx + 3)
            ) {
              c = C.windowGlow;
            }

            // Harbor-facing door and side windows.
            if (
              ix === left &&
              iz === cz &&
              (by === wallBottom + 1 || by === wallBottom + 2)
            ) {
              c = C.woodDark;
            }

            if (
              ix === left &&
              (iz === cz - 3 || iz === cz + 3) &&
              (by === wallBottom + 2 || by === wallBottom + 3)
            ) {
              c = C.windowGlow;
            }

            v.put(ix, by, iz, c, 1, 1, 1, {
              emissive: c === C.windowGlow
            });
          }
        }
      }

      // Pitched voxel roof and gable ends.
      for (let ix = left; ix <= right; ix++) {
        const roofLevel =
          roofBase + Math.floor((width / 2 - Math.abs(ix - cx)) / 2);

        for (let by = roofBase; by < roofLevel; by++) {
          v.put(ix, by, front, wallColor);
          v.put(ix, by, back, wallColor);
        }

        for (let iz = back; iz <= front; iz++) {
          v.put(ix, roofLevel, iz, roofColor);
        }
      }

      for (let iz = back; iz <= front; iz++) {
        v.put(cx, roofBase + Math.floor(width / 4), iz, C.roofDark);
      }
    }

    function addLighthouse() {
      // Rocky breakwater.
      for (let ix = -34; ix <= -10; ix++) {
        for (let iz = -26; iz <= -21; iz++) {
          for (let by = 0; by <= 2; by++) {
            const c = rand() < 0.28 ? C.stoneDark : rand() < 0.55 ? C.stone : C.stoneLight;
            v.put(ix, by, iz, c);
          }
        }
      }

      const lx = -24;
      const lz = -23;

      for (let by = 3; by <= 18; by++) {
        const w = by < 8 ? 5 : by < 14 ? 4 : 3;
        const c = Math.floor((by - 3) / 3) % 2 === 0
          ? C.lighthouseWhite
          : C.lighthouseRed;
        v.put(lx, by, lz, c, w, 1, w);
      }

      v.put(lx, 18.5, lz, C.metal, 5.5, 0.5, 5.5);

      for (let by = 19; by <= 21; by++) {
        v.put(lx, by, lz, C.lantern, 3, 1, 3, {
          emissive: true,
          cast: false
        });
      }

      v.put(lx, 22, lz, C.lighthouseRed, 4, 1, 4);
      v.put(lx, 23, lz, C.metal, 1, 2, 1);

      const light = new THREE.PointLight(0xffd36a, 2.0, 16);
      light.position.set(lx * V, 20.5 * V, lz * V);
      scene.add(light);
    }

    function squareSail(cx, mastZ, bottomLevel, width, height, yaw, billowCells, stripeRow) {
      const q = new THREE.Quaternion().setFromAxisAngle(Y_AXIS, yaw);
      const base = P(cx, bottomLevel, mastZ);

      for (let row = 0; row < height; row++) {
        for (let col = 0; col < width; col++) {
          const u = -width / 2 + col + 0.5;
          const bulge =
            Math.sin(Math.PI * (col + 0.5) / width) *
            Math.sin(Math.PI * (row + 0.5) / height) *
            billowCells;

          const local = new THREE.Vector3(u * V, (row + 0.5) * V, bulge * V);
          local.applyQuaternion(q);
          const pos = base.clone().add(local);

          let c = C.sail;
          if (row === height - 1 || col === 0 || col === width - 1) {
            c = C.sailShade;
          }
          if (stripeRow >= 0 && row === stripeRow) {
            c = C.sailStripe;
          }

          v.addRaw(pos.x, pos.y, pos.z, c, V, V, V * 0.32, q);
        }
      }

      // Yardarm across the top of the sail.
      const yardLeft = P(cx, bottomLevel + height + 0.35, mastZ).add(
        new THREE.Vector3(-width / 2 - 0.6, 0, 0).multiplyScalar(V).applyQuaternion(q)
      );
      const yardRight = P(cx, bottomLevel + height + 0.35, mastZ).add(
        new THREE.Vector3(width / 2 + 0.6, 0, 0).multiplyScalar(V).applyQuaternion(q)
      );
      v.beam(yardLeft, yardRight, C.woodDark, V * 0.55);
    }

    function triangularJib(cx, mastZ, bowZ, bottomLevel, height) {
      for (let row = 0; row < height; row++) {
        const zMin = bowZ + (row / height) * (mastZ - bowZ);
        const denom = Math.max(0.001, mastZ - zMin);

        for (let z = Math.ceil(zMin); z <= mastZ; z++) {
          const bulge = Math.sin(Math.PI * (z - zMin) / denom) * 0.55;
          const c = z === Math.ceil(zMin) || z === mastZ ? C.sailShade : C.sail;

          v.addRaw(
            (cx + bulge) * V,
            (bottomLevel + row + 0.5) * V,
            z * V,
            c,
            V * 0.32,
            V,
            V
          );
        }
      }
    }

    function triangularSpanker(cx, mastZ, aftZ, bottomLevel, height) {
      for (let row = 0; row < height; row++) {
        const zMax = aftZ - (row / height) * (aftZ - mastZ);
        const denom = Math.max(0.001, zMax - mastZ);

        for (let z = mastZ; z <= Math.floor(zMax); z++) {
          const bulge = Math.sin(Math.PI * (z - mastZ) / denom) * 0.45;
          const c = z === mastZ || z === Math.floor(zMax) ? C.sailShade : C.sail;

          v.addRaw(
            (cx + bulge) * V,
            (bottomLevel + row + 0.5) * V,
            z * V,
            c,
            V * 0.32,
            V,
            V
          );
        }
      }
    }

    function addShip() {
      const cx = 5;
      const foreZ = -10;
      const mainZ = 0;
      const mizzenZ = 10;

      // Layered voxel hull.
      for (let z = -18; z <= 14; z++) {
        const half = hullHalf(z);

        for (let by = 0; by <= 4; by++) {
          let layerHalf = half;
          if (by === 0) layerHalf = Math.max(1, half - 2);
          if (by === 1) layerHalf = Math.max(1, half - 1);

          for (let dx = -layerHalf; dx <= layerHalf; dx++) {
            let c = C.hullDark;
            if (by === 3 || by === 4) {
              if (Math.abs(dx) === layerHalf) c = C.hullRed;
            }
            v.put(cx + dx, by, z, c);
          }
        }

        // Deck planks.
        for (let dx = -half; dx <= half; dx++) {
          const c = (dx + z) % 2 === 0 ? C.deck : C.woodLight;
          v.put(cx + dx, 5, z, c);
        }

        // Gold side trim.
        v.put(cx + half + 0.5, 4.55, z, C.gold, 0.4, 0.35, 1);
        v.put(cx - half - 0.5, 4.55, z, C.gold, 0.4, 0.35, 1);
      }

      // Portholes.
      for (const z of [-6, -3, 0, 3, 6, 9]) {
        const half = hullHalf(z);
        if (half < 2) continue;

        for (const side of [-1, 1]) {
          v.addRaw(
            (cx + side * (half + 0.55)) * V,
            3.55 * V,
            z * V,
            C.gold,
            V * 0.35,
            V * 0.7,
            V * 0.7
          );
          v.addRaw(
            (cx + side * (half + 0.78)) * V,
            3.55 * V,
            z * V,
            C.porthole,
            V * 0.22,
            V * 0.45,
            V * 0.45
          );
        }
      }

      // Forecastle deck.
      for (let z = -16; z <= -13; z++) {
        for (let dx = -2; dx <= 2; dx++) {
          v.put(cx + dx, 6, z, C.woodLight);
        }
      }
      v.put(cx, 7, -13, C.windowGlow, 1, 1, 1, { emissive: true });

      // Stern cabin.
      for (let z = 11; z <= 13; z++) {
        for (let dx = -3; dx <= 3; dx++) {
          for (let by = 6; by <= 9; by++) {
            const isWall = Math.abs(dx) === 3 || z === 11 || z === 13;
            if (!isWall) continue;

            let c = C.woodLight;
            if (z === 13 && Math.abs(dx) <= 1 && (by === 7 || by === 8)) {
              c = C.windowGlow;
            }
            if (dx === 3 && z === 12 && (by === 7 || by === 8)) {
              c = C.windowGlow;
            }

            v.put(cx + dx, by, z, c, 1, 1, 1, {
              emissive: c === C.windowGlow
            });
          }
        }
      }

      for (let z = 11; z <= 13; z++) {
        for (let dx = -4; dx <= 4; dx++) {
          const roofLevel = 10 + Math.floor((4 - Math.abs(dx)) / 2);
          v.put(cx + dx, roofLevel, z, C.roofDark);
        }
      }

      // Deck railings.
      for (let z = -16; z <= 13; z++) {
        const half = hullHalf(z);
        for (const side of [-1, 1]) {
          if (z % 3 === 0) {
            v.put(cx + side * (half + 0.5), 6, z, C.woodDark, 0.5, 1.2, 0.5);
          }
        }
      }

      for (let z = -16; z <= 12; z++) {
        const h1 = hullHalf(z);
        const h2 = hullHalf(z + 1);
        for (const side of [-1, 1]) {
          v.beam(
            P(cx + side * (h1 + 0.5), 7.2, z),
            P(cx + side * (h2 + 0.5), 7.2, z + 1),
            C.woodDark,
            V * 0.25
          );
        }
      }

      // Deck cargo.
      v.put(cx + 2, 6, -5, C.crate, 2, 2, 2);
      v.put(cx + 2, 6, -5, C.woodDark, 2.05, 0.25, 2.05);
      v.put(cx - 2, 6, 2, C.barrel, 1.5, 2, 1.5);
      v.put(cx - 2, 6.6, 2, C.woodDark, 1.55, 0.25, 1.55);

      // Masts.
      v.put(cx, 6, foreZ, C.mast, 1, 16, 1);    // top level 22
      v.put(cx, 6, mainZ, C.mast, 1, 21, 1);    // top level 27
      v.put(cx, 6, mizzenZ, C.mast, 1, 15, 1);  // top level 21

      // Crow's nest.
      v.put(cx, 23, mainZ, C.woodDark, 3, 0.7, 3);

      // Bowsprit.
      v.beam(P(cx, 6, -18), P(cx, 8, -25), C.woodDark, V * 0.7);

      // Square sails.
      squareSail(cx, foreZ, 9, 10, 6, 0.22, 1.2, 2);
      squareSail(cx, foreZ, 16, 7, 5, 0.22, 0.9, 2);

      squareSail(cx, mainZ, 9, 14, 7, 0.18, 1.5, 3);
      squareSail(cx, mainZ, 17, 10, 5, 0.18, 1.1, 2);
      squareSail(cx, mainZ, 23, 6, 3, 0.18, 0.7, 1);

      squareSail(cx, mizzenZ, 8, 8, 6, 0.14, 1.0, 2);
      squareSail(cx, mizzenZ, 15, 6, 4, 0.14, 0.8, 1);

      // Triangular jib and aft spanker.
      triangularJib(cx, foreZ, -24, 8, 10);
      triangularSpanker(cx, mizzenZ, 15, 8, 8);

      // Rigging / stays / shrouds.
      v.beam(P(cx, 22, foreZ), P(cx, 8, -25), C.rope, V * 0.16);
      v.beam(P(cx, 27, mainZ), P(cx, 22, foreZ), C.rope, V * 0.14);
      v.beam(P(cx, 21, mizzenZ), P(cx, 27, mainZ), C.rope, V * 0.14);
      v.beam(P(cx, 21, mizzenZ), P(cx, 6, 14), C.rope, V * 0.14);

      for (const [mz, top] of [[foreZ, 22], [mainZ, 27], [mizzenZ, 21]]) {
        v.beam(P(cx, top, mz), P(cx - 4, 6, mz - 2), C.rope, V * 0.12);
        v.beam(P(cx, top, mz), P(cx + 4, 6, mz - 2), C.rope, V * 0.12);
        v.beam(P(cx, top, mz), P(cx - 4, 6, mz + 2), C.rope, V * 0.12);
        v.beam(P(cx, top, mz), P(cx + 4, 6, mz + 2), C.rope, V * 0.12);
      }

      // Main-mast flag.
      v.put(cx, 27, mainZ, C.mast, 1, 4, 1);

      for (let i = 1; i <= 7; i++) {
        for (let j = 0; j < 3; j++) {
          let c = j === 1 ? C.flagWhite : C.flagRed;
          if (i <= 2 && j === 2) c = C.flagBlue;

          v.addRaw(
            (cx + i) * V,
            (29 + j + 0.5) * V,
            (mainZ + Math.sin(i * 0.7) * 0.35) * V,
            c,
            V,
            V,
            V * 0.35
          );
        }
      }
    }

    function addMooring() {
      const cx = 5;

      // Gangplank from ship deck to quay.
      v.plank(
        P(cx + 4.5, 6, 3),
        P(13.5, 5, 3),
        C.woodLight,
        V * 0.45,
        V * 3
      );

      // Mooring ropes.
      const ropes = [
        { shipZ: -12, bollardZ: -16 },
        { shipZ: -2, bollardZ: -6 },
        { shipZ: 8, bollardZ: 14 }
      ];

      for (const r of ropes) {
        const half = hullHalf(r.shipZ);
        v.beam(
          P(cx + half + 0.5, 6, r.shipZ),
          P(15, 7, r.bollardZ),
          C.rope,
          V * 0.18
        );
      }
    }

    function addCrane() {
      const bx = 17;
      const bz = 7;

      v.put(bx, 5, bz, C.woodDark, 3, 1, 3);
      v.put(bx, 6, bz, C.woodDark, 2, 10, 2);

      // Boom and counter-jib.
      v.beam(P(bx, 16, bz), P(10, 21, 1), C.woodDark, V * 0.6);
      v.beam(P(bx, 16, bz), P(21, 19, bz + 2), C.metal, V * 0.35);
      v.beam(P(bx, 11, bz), P(12, 20, 3), C.wood, V * 0.35);

      // Pulley, hanging rope and cargo crate.
      v.put(10, 20, 1, C.metal, 1, 1, 1);
      v.beam(P(10, 20, 1), P(10, 12, 1), C.rope, V * 0.12);
      v.put(10, 10, 1, C.crate, 3, 2, 3);
      v.put(10, 10.9, 1, C.woodDark, 3.05, 0.25, 3.05);
    }

    function crate(x, by, z, w = 3, h = 2, d = 3) {
      v.put(x, by, z, C.crate, w, h, d);
      v.put(x, by + h * 0.45, z, C.woodDark, w * 1.02, 0.25, d * 1.02);
    }

    function barrel(x, by, z) {
      v.put(x, by, z, C.barrel, 1.5, 2, 1.5);
      v.put(x, by + 0.5, z, C.woodDark, 1.55, 0.25, 1.55);
      v.put(x, by + 1.3, z, C.woodDark, 1.55, 0.25, 1.55);
    }

    function worker(x, by, z, shirt) {
      v.put(x, by, z, C.woodDark, 0.5, 1.5, 0.5);
      v.put(x, by + 1.5, z, shirt, 1, 1.5, 0.7);
      v.put(x, by + 3, z, C.skin, 0.8, 0.9, 0.8);
      v.put(x + 0.7, by + 1.6, z, shirt, 0.4, 1.2, 0.4);
      v.put(x - 0.7, by + 1.6, z, shirt, 0.4, 1.2, 0.4);
    }

    function addCargoAndWorkers() {
      crate(16, 5, -7, 3, 2, 3);
      crate(19, 5, -7, 3, 2, 3);
      crate(17, 7, -7, 2.5, 2, 2.5);
      crate(16, 5, 11, 3, 2, 3);

      barrel(20, 5, -3);
      barrel(20, 5, -1.5);
      barrel(21, 5, 10);

      worker(16, 5, -2, C.shirtBlue);
      worker(18, 5, 5, C.shirtRed);
      worker(20, 5, -5, C.shirtBlue);
      worker(7.5, 6, 3, C.shirtRed);
    }

    function addFoam() {
      for (let z = -19; z <= 15; z++) {
        const half = hullHalf(Math.max(-18, Math.min(14, z)));
        const wobble = Math.sin(z * 0.8) * 0.5;

        for (const side of [-1, 1]) {
          v.addRaw(
            (5 + side * (half + 1.2 + wobble)) * V,
            V * 0.06,
            z * V,
            C.foam,
            V * 1.2,
            V * 0.18,
            V * 0.8,
            null,
            { cast: false, receive: false }
          );
        }
      }

      for (let iz = -24; iz <= 24; iz++) {
        v.addRaw(
          13.2 * V,
          V * 0.06,
          iz * V,
          C.foam,
          V * 0.8,
          V * 0.16,
          V * 0.9,
          null,
          { cast: false, receive: false }
        );
      }
    }

    function addCloud(cx, level, cz) {
      for (let dx = -5; dx <= 5; dx++) {
        for (let dy = 0; dy <= 2; dy++) {
          for (let dz = -3; dz <= 3; dz++) {
            if (Math.abs(dx) + Math.abs(dz) * 1.3 + dy * 1.5 <= 5.2 + rand() * 1.4) {
              const c = dy === 2 ? C.cloudHighlight : C.cloud;
              v.addRaw(
                (cx + dx) * V,
                (level + dy) * V,
                (cz + dz) * V,
                c,
                V,
                V,
                V,
                null,
                { cast: false, receive: false }
              );
            }
          }
        }
      }
    }

    function addBird(x, y, z, dir = 1) {
      const body = new THREE.Vector3(x, y, z);
      const leftWing = new THREE.Vector3(x - V * 2, y + V * 0.4, z - V * dir);
      const rightWing = new THREE.Vector3(x + V * 2, y + V * 0.4, z + V * dir);

      v.addRaw(x, y, z, C.cloudHighlight, V, V * 0.5, V * 0.5, null, {
        cast: false,
        receive: false
      });

      v.beam(leftWing, body, C.cloudHighlight, V * 0.35, {
        cast: false,
        receive: false
      });
      v.beam(body, rightWing, C.cloudHighlight, V * 0.35, {
        cast: false,
        receive: false
      });
    }

    addWater();
    addQuay();
    addLighthouse();
    addWarehouse(27, -14, 12, 12, 7, C.brick, C.roof);
    addWarehouse(28, 14, 10, 10, 6, C.brick, C.roof);
    addShip();
    addMooring();
    addCrane();
    addCargoAndWorkers();
    addFoam();

    addCloud(-15, 32, -14);
    addCloud(12, 35, -10);
    addCloud(-3, 37, 8);

    addBird(-2.5, 7.5, -7.5, 1);
    addBird(7.5, 8.5, 5.0, -1);
    addBird(-6.0, 10.0, 2.0, 1);

    v.build(scene);

    renderer.render(scene, camera);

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