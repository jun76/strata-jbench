Save this as `index.html` and open it in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Voxel Harbor — Sailing Ship Calling at Port</title>
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <style>
    html, body {
      margin: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: #bfe5ff;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    canvas { display: block; }
    #hint {
      position: fixed;
      left: 16px;
      bottom: 14px;
      padding: 10px 14px;
      border-radius: 10px;
      color: #173447;
      background: rgba(255, 255, 255, 0.78);
      box-shadow: 0 6px 22px rgba(25, 60, 90, 0.18);
      font-size: 13px;
      letter-spacing: 0.2px;
      pointer-events: none;
      user-select: none;
    }
  </style>
</head>
<body>
  <div id="hint">Voxel Harbor — drag to orbit, scroll to zoom, right-drag to pan</div>

  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

  <script>
  (() => {
    'use strict';

    // ---------------- Renderer / scene ----------------
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;
    document.body.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xbfe5ff);
    scene.fog = new THREE.Fog(0xbfe5ff, 85, 155);

    const camera = new THREE.PerspectiveCamera(
      45,
      window.innerWidth / window.innerHeight,
      0.1,
      300
    );
    camera.position.set(42, 30, -42);

    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 7, 2);
    controls.enableDamping = true;
    controls.dampingFactor = 0.07;
    controls.minDistance = 18;
    controls.maxDistance = 120;
    controls.maxPolarAngle = Math.PI * 0.53;
    controls.update();

    scene.add(new THREE.HemisphereLight(0xdff4ff, 0x60727a, 0.75));

    const sun = new THREE.DirectionalLight(0xfff1d0, 1.25);
    sun.position.set(35, 55, -28);
    sun.castShadow = true;
    sun.shadow.mapSize.width = 2048;
    sun.shadow.mapSize.height = 2048;
    sun.shadow.camera.left = -55;
    sun.shadow.camera.right = 55;
    sun.shadow.camera.top = 55;
    sun.shadow.camera.bottom = -55;
    sun.shadow.camera.near = 10;
    sun.shadow.camera.far = 150;
    sun.shadow.bias = -0.0005;
    scene.add(sun);

    const cubeGeo = new THREE.BoxGeometry(1, 1, 1);
    const voxelMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.88,
      metalness: 0.02,
      flatShading: true
    });
    const waterMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.35,
      metalness: 0.05,
      flatShading: true
    });
    const foamMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.5,
      transparent: true,
      opacity: 0.9
    });
    const cloudMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 1,
      flatShading: true
    });

    // ---------------- Deterministic randomness ----------------
    let seed = 246813579;
    function rand() {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    }
    function pick(arr) {
      return arr[Math.floor(rand() * arr.length)];
    }
    function shade(hex, factor) {
      const c = new THREE.Color(hex);
      c.multiplyScalar(factor);
      return c.getHex();
    }
    function jitter(hex, amount = 0.06) {
      return shade(hex, 1 + (rand() - 0.5) * amount);
    }

    // ---------------- Voxel builder ----------------
    class VoxelBuilder {
      constructor() {
        this.map = new Map();
      }

      set(x, y, z, color, s = 1) {
        const c = Array.isArray(color) ? pick(color) : color;
        const key = `${x.toFixed(2)}|${y.toFixed(2)}|${z.toFixed(2)}|${s.toFixed(2)}`;
        this.map.set(key, { x, y, z, color: c, s });
      }

      box(x0, y0, z0, x1, y1, z1, color, s = 1) {
        for (let x = x0; x <= x1; x++) {
          for (let y = y0; y <= y1; y++) {
            for (let z = z0; z <= z1; z++) {
              this.set(x, y, z, color, s);
            }
          }
        }
      }

      line(x0, y0, z0, x1, y1, z1, color, s = 0.18, step = 0.35) {
        const dx = x1 - x0;
        const dy = y1 - y0;
        const dz = z1 - z0;
        const len = Math.hypot(dx, dy, dz);
        const n = Math.max(1, Math.ceil(len / step));
        for (let i = 0; i <= n; i++) {
          const t = i / n;
          this.set(x0 + dx * t, y0 + dy * t, z0 + dz * t, color, s);
        }
      }

      build(material, castShadow = true, receiveShadow = true) {
        const voxels = Array.from(this.map.values());
        const mesh = new THREE.InstancedMesh(cubeGeo, material, voxels.length);
        const dummy = new THREE.Object3D();
        const c = new THREE.Color();

        for (let i = 0; i < voxels.length; i++) {
          const v = voxels[i];
          dummy.position.set(v.x, v.y, v.z);
          dummy.scale.set(v.s, v.s, v.s);
          dummy.updateMatrix();
          mesh.setMatrixAt(i, dummy.matrix);

          c.setHex(v.color);
          mesh.setColorAt(i, c);
        }

        mesh.instanceMatrix.needsUpdate = true;
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
        mesh.castShadow = castShadow;
        mesh.receiveShadow = receiveShadow;
        mesh.frustumCulled = false;
        return mesh;
      }
    }

    // ---------------- Palettes ----------------
    const waterPalette = [0x2d8fc4, 0x2b87bb, 0x349bd0, 0x2482b6, 0x3aa6d5];
    const shallowPalette = [0x44b6d7, 0x3eaed2, 0x54c3df];
    const plankPalette = [0xb88955, 0xc2925d, 0xa97849, 0xc89a65];
    const cobblePalette = [0x9aa0a0, 0xadb0aa, 0x858c8e, 0xb8b8ad];
    const stonePalette = [0x8d9496, 0x7c8588, 0xa3a8a5, 0x747c80];
    const sailPalette = [0xf4ead4, 0xeee2c6, 0xf7efdc, 0xe8dab8];

    // Ship hull width profile, local x = bow/stern axis, z = port/starboard
    function shipHalfWidth(x, y) {
      let top;
      if (x < -11) top = 4 - Math.floor((-11 - x) / 2);
      else if (x > 7) top = Math.max(1, Math.round(4 * (1 - (x - 7) / 9)));
      else top = 4;

      top = Math.min(4, Math.max(1, top));
      if (y === 0) top -= 2;
      else if (y === 1) top -= 1;
      return Math.max(0, top);
    }

    // ---------------- Helpers ----------------
    function addDoor(b, x0, x1, y0, h, z, col = 0x6b4429) {
      b.box(x0, y0, z, x1, y0 + h - 1, z, jitter(col, 0.05));
      b.set(x1, y0 + Math.floor(h / 2), z - 1, 0xf0cf6b, 0.2);
    }

    function addWindow(b, x, y, z, glass = 0x9edbf2) {
      b.set(x, y, z, jitter(glass, 0.03));
    }

    function building(b, x0, x1, z0, z1, wallTop, wallColor, roofColor, opts = {}) {
      const base = 4;
      const mid = (z0 + z1) / 2;
      const half = (z1 - z0) / 2;
      const roofY = (z) => wallTop + 1 + Math.round(half - Math.abs(z - mid));

      // Walls
      for (let y = base; y <= wallTop; y++) {
        for (let x = x0; x <= x1; x++) {
          for (let z = z0; z <= z1; z++) {
            let col = wallColor;
            if (
              opts.timber &&
              (x === x0 || x === x1 || y === base || y === wallTop ||
                ((x - x0) % 4 === 0 && z === z0))
            ) {
              col = 0x5c3b26;
            }
            b.set(x, y, z, jitter(col, 0.045));
          }
        }
      }

      // Gable ends
      for (const x of [x0, x1]) {
        for (let z = z0; z <= z1; z++) {
          const top = roofY(z);
          for (let y = wallTop + 1; y < top; y++) {
            b.set(x, y, z, jitter(wallColor, 0.04));
          }
        }
      }

      // Stepped voxel roof
      for (let z = z0 - 1; z <= z1 + 1; z++) {
        const y = roofY(z);
        b.box(x0 - 1, y, z, x1 + 1, y, z, jitter(roofColor, 0.05));
      }
    }

    function crate(b, x, y, z, w = 1, h = 1, d = 1) {
      const wood = 0xba8b52;
      const dark = 0x704b2d;
      for (let xx = x; xx < x + w; xx++) {
        for (let yy = y; yy < y + h; yy++) {
          for (let zz = z; zz < z + d; zz++) {
            let col = wood;
            if (w > 1 || h > 1 || d > 1) {
              const border =
                ((xx === x || xx === x + w - 1) && (yy === y || yy === y + h - 1)) ||
                ((zz === z || zz === z + d - 1) && (yy === y || yy === y + h - 1)) ||
                ((xx === x || xx === x + w - 1) && (zz === z || zz === z + d - 1));
              if (border) col = dark;
            }
            b.set(xx, yy, zz, jitter(col, 0.05));
          }
        }
      }
    }

    function barrel(b, x, y, z) {
      b.box(x, y, z, x, y + 1, z, jitter(0x9b6238, 0.05));
      b.set(x, y, z, 0x4a3628);
      b.set(x, y + 1, z, 0x4a3628);
    }

    function person(b, x, groundY, z, shirt, pants = 0x37474f, hat = 0x4e342e) {
      const s = 0.36;
      b.set(x - s * 0.55, groundY + s * 0.5, z, pants, s);
      b.set(x + s * 0.55, groundY + s * 0.5, z, pants, s);
      b.set(x, groundY + s * 1.45, z, shirt, s);
      b.set(x, groundY + s * 2.20, z, 0xf0c69b, s);
      b.set(x, groundY + s * 2.62, z, hat, s);
    }

    function rowboat(b, cx, cz) {
      for (let x = -3; x <= 3; x++) {
        const w = Math.abs(x) <= 1 ? 1 : 0;
        for (let z = -w; z <= w; z++) {
          const col = (z === -w || z === w) ? 0x6d452a : 0x9a6840;
          b.set(cx + x, 1, cz + z, jitter(col, 0.05));
        }
      }
      for (let z = -1; z <= 1; z++) {
        b.set(cx, 2, cz + z, 0x70482c, 0.6);
      }
      b.line(cx - 2, 2.1, cz - 1, cx + 2, 2.1, cz + 1, 0x8c6239, 0.16, 0.4);
      b.line(cx - 2, 2.1, cz + 1, cx + 2, 2.1, cz - 1, 0x8c6239, 0.16, 0.4);
    }

    function cloud(b, cx, cy, cz, w, d) {
      for (let x = -w; x <= w; x++) {
        for (let z = -d; z <= d; z++) {
          const edge = Math.abs(x) / w + Math.abs(z) / d;
          if (edge > 1.45 && rand() < 0.6) continue;
          const h = Math.max(1, Math.round(2.2 - edge * 0.7 + rand() * 1.3));
          for (let y = 0; y < h; y++) {
            b.set(cx + x, cy + y, cz + z, jitter(y === 0 ? 0xf3f8ff : 0xffffff, 0.025));
          }
        }
      }
    }

    // ---------------- Water ----------------
    const water = new VoxelBuilder();
    for (let x = -40; x <= 40; x++) {
      for (let z = -30; z <= 7; z++) {
        const wave = Math.sin(x * 0.34 + z * 0.42) + Math.sin(x * 0.17 - z * 0.31);
        let col = z >= 4 ? pick(shallowPalette) : pick(waterPalette);
        if (wave > 1.15) col = 0x5ec5e5;
        else if (wave < -1.15) col = 0x1f72a6;
        water.set(x, 0, z, jitter(col, 0.05));
      }
    }

    // ---------------- Harbor ----------------
    const harbor = new VoxelBuilder();

    // Quay wall + deck
    for (let x = -34; x <= 34; x++) {
      for (let z = 8; z <= 22; z++) {
        for (let y = 1; y <= 2; y++) {
          let col = pick(stonePalette);
          if (z === 8 && y === 1) col = 0x5c686d;
          if (z === 8 && y === 2) col = 0x8e9795;
          if ((x + 100) % 9 === 0 && z === 8) col = 0x4c565a;
          harbor.set(x, y, z, jitter(col, 0.07));
        }

        const top = z <= 10 ? pick(plankPalette) : pick(cobblePalette);
        harbor.set(x, 3, z, jitter(top, 0.05));
      }
    }

    // Wooden fenders along quay face
    for (let x = -34; x <= 34; x += 6) {
      harbor.box(x, 1, 7, x, 2, 7, jitter(0x4b3c31, 0.05));
    }

    // Bollards
    const bollardXs = [-28, -18, -8, 6, 16, 22, 30];
    for (const x of bollardXs) {
      harbor.box(x, 4, 8, x, 5, 8, 0x3b2d22);
      harbor.set(x, 5, 8, 0x6b5440);
    }

    // Steps down to the water
    for (let step = 0; step < 2; step++) {
      const z = 7 - step;
      const y = 2 - step;
      harbor.box(-31, y, z, -28, y, z, jitter(pick(stonePalette), 0.05));
    }

    // Small right-hand finger jetty
    for (let x = 25; x <= 31; x++) {
      for (let z = 3; z <= 7; z++) {
        harbor.set(x, 3, z, jitter(pick(plankPalette), 0.06));
      }
    }
    for (const x of [25, 31]) {
      for (const z of [3, 7]) {
        harbor.box(x, 1, z, x, 4, z, 0x4c3526);
      }
    }

    // Waterfront buildings
    building(harbor, -30, -20, 14, 21, 10, 0xa45543, 0x485665);
    addDoor(harbor, -27, -25, 4, 4, 14);
    addWindow(harbor, -29, 8, 14);
    addWindow(harbor, -22, 8, 14);
    addWindow(harbor, -29, 9, 14);
    addWindow(harbor, -22, 9, 14);
    harbor.box(-28, 12, 19, -27, 14, 20, 0x6b5147);

    building(harbor, -16, -8, 15, 21, 9, 0xe7d6aa, 0xc85f3c, { timber: true });
    addDoor(harbor, -12, -11, 4, 3, 15);
    addWindow(harbor, -15, 6, 15);
    addWindow(harbor, -9, 6, 15);
    addWindow(harbor, -14, 8, 15);
    addWindow(harbor, -10, 8, 15);
    harbor.box(-15, 11, 19, -14, 14, 20, 0x8b6a58);

    building(harbor, -4, 7, 15, 22, 10, 0xdcd6c3, 0x3c5a7a);
    addDoor(harbor, 1, 2, 4, 3, 15);
    for (let y = 4; y <= 9; y++) {
      harbor.set(0, y, 14, 0xece8da);
      harbor.set(3, y, 14, 0xece8da);
    }
    addWindow(harbor, -2, 6, 15);
    addWindow(harbor, 5, 6, 15);
    addWindow(harbor, -2, 9, 15);
    addWindow(harbor, 5, 9, 15);

    // Customs house clock tower
    for (let y = 11; y <= 17; y++) {
      for (let x = 0; x <= 3; x++) {
        for (let z = 16; z <= 19; z++) {
          if (x === 0 || x === 3 || z === 16 || z === 19 || y === 17) {
            harbor.set(x, y, z, jitter(y === 14 ? 0xb8b0a0 : 0xdcd6c3, 0.035));
          }
        }
      }
    }
    harbor.box(1, 15, 16, 2, 16, 16, 0xffdf7d);
    harbor.set(2, 16, 15, 0x2d2d2d, 0.2);
    harbor.box(0, 18, 16, 3, 18, 19, 0x2d4c6b);
    harbor.box(1, 19, 17, 2, 19, 18, 0x2d4c6b);
    harbor.set(1, 20, 17, 0xe6c15a);

    building(harbor, 11, 17, 15, 20, 8, 0x90bad6, 0xb84b47);
    addDoor(harbor, 14, 14, 4, 3, 15);
    addWindow(harbor, 12, 6, 15);
    addWindow(harbor, 16, 6, 15);
    harbor.box(16, 10, 18, 16, 12, 19, 0x8b6a58);

    building(harbor, 20, 29, 14, 20, 10, 0xc8a06a, 0x4d5360);
    addDoor(harbor, 23, 25, 4, 4, 14);
    addWindow(harbor, 21, 8, 14);
    addWindow(harbor, 27, 8, 14);
    harbor.box(27, 12, 18, 28, 14, 19, 0x6b5147);

    // Lighthouse
    for (let y = 4; y <= 16; y++) {
      const stripe = Math.floor((y - 4) / 3) % 2 === 0 ? 0xf2eee2 : 0xc94b3d;
      for (let x = 30; x <= 32; x++) {
        for (let z = 10; z <= 12; z++) {
          const corner =
            (x === 30 && z === 10) ||
            (x === 32 && z === 10) ||
            (x === 30 && z === 12) ||
            (x === 32 && z === 12);
          if (!corner) harbor.set(x, y, z, jitter(stripe, 0.03));
        }
      }
    }
    harbor.box(29, 17, 9, 33, 17, 13, 0x4b5055);
    for (let y = 18; y <= 19; y++) {
      for (let x = 30; x <= 32; x++) {
        for (let z = 10; z <= 12; z++) {
          if (x === 30 || x === 32 || z === 10 || z === 12) {
            harbor.set(x, y, z, 0xffe28a);
          }
        }
      }
    }
    harbor.box(29, 20, 9, 33, 20, 13, 0xc94b3d);
    harbor.box(30, 21, 10, 32, 21, 12, 0xc94b3d);
    harbor.set(31, 22, 11, 0xf4cf6b);

    const beacon = new THREE.PointLight(0xffdd77, 0.8, 24);
    beacon.position.set(31, 18.5, 11);
    scene.add(beacon);

    // Harbor crane
    harbor.box(19, 4, 9, 20, 13, 10, jitter(0x7b5634, 0.04));
    for (let y = 4; y <= 13; y += 3) harbor.set(19, y, 9, 0x4b3322);
    harbor.line(19.5, 13.5, 9.5, 12.5, 15.5, 7.5, 0x7b5634, 0.55, 0.6);
    harbor.line(20.5, 13.5, 10.5, 24.5, 8.5, 12.5, 0x7b5634, 0.45, 0.6);
    harbor.line(12.5, 15.5, 7.5, 12.5, 10.5, 7.5, 0x3d3328, 0.16, 0.35);
    crate(harbor, 12, 7, 7, 1, 2, 1);

    // Cargo
    crate(harbor, -19, 4, 10, 2, 2, 2);
    crate(harbor, -17, 4, 10, 1, 1, 1);
    crate(harbor, -19, 6, 10, 1, 1, 1);
    barrel(harbor, -15, 4, 11);
    barrel(harbor, -14, 4, 11);
    crate(harbor, 7, 4, 10, 2, 2, 1);
    crate(harbor, 10, 4, 11, 1, 1, 1);
    barrel(harbor, 16, 4, 9);
    barrel(harbor, 17, 4, 9);
    crate(harbor, 24, 4, 5, 2, 2, 2);

    // Tiny dockworkers
    person(harbor, -8.0, 3.5, 10.0, 0x2f6f9e, 0x34495e, 0x3b2f2a);
    person(harbor, -7.3, 3.5, 10.4, 0xd66b5a, 0x2b2b2b, 0x6d4c35);
    person(harbor, 5.0, 3.5, 9.2, 0x4c8c5a, 0x2f3a40, 0x9b7653);
    person(harbor, 17.5, 3.5, 11.2, 0x9a4c78, 0x30363d, 0x4b352c);
    person(harbor, 26.6, 3.5, 6.2, 0xc38a3c, 0x3a4651, 0x2e3c46);

    // Small foreground rowboat
    rowboat(harbor, -24, -12);

    // ---------------- Sailing ship ----------------
    const ship = new VoxelBuilder();

    // Hull and deck
    for (let x = -15; x <= 15; x++) {
      for (let y = 0; y <= 3; y++) {
        const w = shipHalfWidth(x, y);
        for (let z = -w; z <= w; z++) {
          let col;
          if (y === 3) {
            col = ((x + z) & 1) ? 0xc19360 : 0xb38452;
          } else if (z === -w || z === w) {
            if (y === 0) col = 0x8d4034;
            else if (y === 1) col = 0x7a3f31;
            else col = 0x5b3725;
          } else {
            col = 0x7a4a2d;
          }
          ship.set(x, y, z, jitter(col, 0.05));
        }
      }
    }

    // Gold waterline stripe + portholes
    for (let x = -14; x <= 14; x++) {
      const w = shipHalfWidth(x, 2);
      if (w > 0) {
        ship.set(x, 2, -w, jitter(0xd7b66f, 0.04));
        ship.set(x, 2, w, jitter(0xd7b66f, 0.04));
      }
    }
    for (const x of [-10, -6, -2, 2, 6, 10]) {
      const w = shipHalfWidth(x, 2);
      if (w > 0) {
        ship.set(x, 2, -w, 0x243746);
        ship.set(x, 2, w, 0x243746);
      }
    }

    // Bulwarks, leaving a gangway gap on starboard side
    for (let x = -13; x <= 13; x++) {
      const w = shipHalfWidth(x, 3);
      for (const side of [-w, w]) {
        if (side > 0 && x >= 1 && x <= 3) continue;
        ship.set(x, 4, side, jitter(x % 4 === 0 ? 0x563623 : 0x71492d, 0.05));
        if (x % 4 === 0) ship.set(x, 5, side, 0x4d3020);
      }
    }

    // Deck hatch and small deck cargo
    ship.box(3, 3, -2, 5, 3, 1, 0x7b5534);
    ship.box(3, 3, -2, 5, 3, -2, 0x5a3a24);
    ship.box(3, 3, 1, 5, 3, 1, 0x5a3a24);
    crate(ship, 4, 4, -1, 1, 1, 1);
    barrel(ship, 6, 4, -1);

    // Stern cabin
    for (let x = -13; x <= -7; x++) {
      for (let y = 4; y <= 6; y++) {
        for (let z = -3; z <= 3; z++) {
          if (x === -13 || x === -7 || Math.abs(z) === 3 || y === 6) {
            const col = y === 6 ? 0x5b3824 : (Math.abs(z) === 3 ? 0x7b4d2f : 0x8a5b38);
            ship.set(x, y, z, jitter(col, 0.05));
          }
        }
      }
    }
    ship.box(-14, 7, -4, -6, 7, 4, 0x4f3425);
    ship.box(-13, 7, -3, -7, 7, 3, 0x6b452b);
    for (const x of [-11, -9]) {
      ship.set(x, 5, -3, 0x9ed8ee);
      ship.set(x, 5, 3, 0x9ed8ee);
    }
    ship.set(-14, 8, 0, 0xffd166);

    // Forecastle
    for (let x = 10; x <= 13; x++) {
      for (let z = -2; z <= 2; z++) {
        ship.set(x, 4, z, (Math.abs(z) === 2 || x === 13) ? 0x6b452b : 0x8c5c38);
        ship.set(x, 5, z, jitter(pick(plankPalette), 0.04));
      }
    }
    ship.set(15, 4, 0, 0xe3be68);
    ship.set(16, 5, 0, 0xe3be68);

    // Square sails
    function squareSail(mastX, bottom, top, maxZ) {
      for (let y = bottom; y <= top; y++) {
        for (let z = -maxZ; z <= maxZ; z++) {
          const v = (y - bottom) / (top - bottom);
          const billow = Math.round(
            1.25 * Math.sin(Math.PI * v) *
            Math.cos((Math.abs(z) / (maxZ + 1)) * Math.PI / 2)
          );
          const x = mastX + billow;
          let col = sailPalette[(y + z + 100) % sailPalette.length];
          if (z === 0 || Math.abs(z) === maxZ) col = 0xe2d5b8;
          ship.set(x, y, z, jitter(col, 0.025));
        }
      }
    }

    squareSail(-1, 8, 12, 5);
    squareSail(-1, 14, 16, 4);
    squareSail(8, 8, 10, 4);
    squareSail(8, 12, 13, 3);

    // Jib sail
    for (let x = 8; x <= 19; x++) {
      const top = Math.round(16 - (9 / 11) * (x - 8));
      for (let y = 7; y <= top; y++) {
        ship.set(x, y, 0, jitter(sailPalette[(x + y + 40) % sailPalette.length], 0.025));
      }
    }

    // Spanker sail
    for (let x = -14; x <= -9; x++) {
      const top = Math.round(6 + 7 * (x + 14) / 5);
      for (let y = 6; y <= top; y++) {
        ship.set(x, y, 0, jitter(sailPalette[(x + y + 80) % sailPalette.length], 0.025));
      }
    }

    // Masts, crosstrees, yards, bowsprit
    for (let y = 4; y <= 20; y++) ship.set(-1, y, 0, 0x6b4426);
    for (let y = 4; y <= 17; y++) ship.set(8, y, 0, 0x6b4426);
    for (let y = 7; y <= 15; y++) ship.set(-9, y, 0, 0x6b4426);

    ship.box(-1, 18, -2, -1, 18, 2, 0x4f3320);
    ship.box(8, 15, -2, 8, 15, 2, 0x4f3320);
    ship.box(-9, 13, -1, -9, 13, 1, 0x4f3320);

    ship.box(-1, 13, -5, -1, 13, 5, 0x543622);
    ship.box(-1, 17, -4, -1, 17, 4, 0x543622);
    ship.box(8, 11, -4, 8, 11, 4, 0x543622);
    ship.box(8, 14, -3, 8, 14, 3, 0x543622);
    ship.line(-9, 13, 0, -14, 11, 0, 0x543622, 0.5, 0.6);
    ship.line(14, 5, 0, 20, 7, 0, 0x6b4426, 0.55, 0.65);

    // Rigging
    const rope = 0x3b3127;
    ship.line(8, 17, 0, 20, 7, 0, rope, 0.16, 0.35);
    ship.line(-1, 20, 0, 20, 7, 0, rope, 0.15, 0.45);
    ship.line(-1, 20, 0, -14, 7, 0, rope, 0.15, 0.45);
    ship.line(8, 17, 0, -1, 20, 0, rope, 0.14, 0.4);
    ship.line(-9, 15, 0, -14, 6, 0, rope, 0.14, 0.4);

    for (const [mx, top, zSpan] of [[-1, 20, 4], [8, 17, 3], [-9, 15, 2]]) {
      ship.line(mx, top, 0, mx - 2, 4, -zSpan, rope, 0.14, 0.45);
      ship.line(mx, top, 0, mx - 2, 4, zSpan, rope, 0.14, 0.45);
    }

    // Pennants
    for (let x = -7; x <= -2; x++) ship.set(x, 20, 0, x === -2 ? 0xffd166 : 0xc9443b);
    for (let x = 3; x <= 7; x++) ship.set(x, 17, 0, x === 7 ? 0xffd166 : 0x2d70ad);
    for (let x = -13; x <= -10; x++) ship.set(x, 15, 0, 0xe5b64f);

    // Gangplank to the quay
    for (let z = 4; z <= 9; z++) {
      for (let x = 1; x <= 3; x++) {
        ship.set(x, 3, z, jitter(pick(plankPalette), 0.04));
      }
    }
    ship.line(1, 4, 4, 1, 4, 9, 0x5a3a24, 0.18, 0.35);
    ship.line(3, 4, 4, 3, 4, 9, 0x5a3a24, 0.18, 0.35);

    // Mooring ropes from ship to bollards
    harbor.line(-18, 5, 8, -12, 4.4, 1, rope, 0.14, 0.35);
    harbor.line(22, 5, 8, 14, 4.4, -1, rope, 0.14, 0.35);
    harbor.line(6, 5, 8, 3, 4.2, 2, rope, 0.14, 0.35);

    // ---------------- Foam ----------------
    const foam = new VoxelBuilder();
    for (let x = -34; x <= 34; x++) {
      if (rand() < 0.4) foam.set(x, 0.56, 7.55, jitter(0xe9f9ff, 0.03), 0.25);
    }
    for (let x = -14; x <= 14; x++) {
      const w = shipHalfWidth(x, 1);
      if (rand() < 0.75) foam.set(x, 0.56, -2 - w - 0.65, 0xe9f9ff, 0.25);
      if (rand() < 0.55) foam.set(x, 0.56, -2 + w + 0.65, 0xe9f9ff, 0.25);
    }
    for (let i = 0; i < 18; i++) {
      const a = rand() * Math.PI * 2;
      foam.set(16 + Math.cos(a) * 2, 0.56, -2 + Math.sin(a) * 2, 0xe9f9ff, 0.22);
    }

    // ---------------- Clouds ----------------
    const clouds = new VoxelBuilder();
    cloud(clouds, -28, 28, -20, 5, 3);
    cloud(clouds, 14, 31, -27, 7, 3);
    cloud(clouds, 30, 29, 18, 5, 3);
    cloud(clouds, -22, 30, 22, 6, 3);

    // ---------------- Build meshes ----------------
    scene.add(water.build(waterMat, false, true));
    scene.add(harbor.build(voxelMat, true, true));

    const shipGroup = new THREE.Group();
    shipGroup.position.set(0, -0.08, -2);
    shipGroup.add(ship.build(voxelMat, true, true));
    scene.add(shipGroup);

    const foamMesh = foam.build(foamMat, false, false);
    scene.add(foamMesh);

    const cloudMesh = clouds.build(cloudMat, false, false);
    scene.add(cloudMesh);

    // ---------------- Animation ----------------
    const clock = new THREE.Clock();

    function animate() {
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();

      shipGroup.position.y = -0.08 + Math.sin(t * 0.9) * 0.05;
      shipGroup.rotation.x = Math.sin(t * 0.75) * 0.012;
      shipGroup.rotation.z = Math.sin(t * 0.55) * 0.005;
      foamMesh.position.y = Math.sin(t * 1.8) * 0.025;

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