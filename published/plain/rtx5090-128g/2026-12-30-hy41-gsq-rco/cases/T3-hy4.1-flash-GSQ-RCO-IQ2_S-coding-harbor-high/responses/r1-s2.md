Save this as `voxel-harbor.html` and open it in Chrome. Drag with the mouse to orbit, scroll to zoom, and right-drag to pan.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Voxel Harbor — Sailing Ship Calling at Port</title>

  <style>
    html, body {
      margin: 0;
      height: 100%;
      overflow: hidden;
      background: #a9dcf5;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    canvas {
      display: block;
    }
    #hud, #hint {
      position: fixed;
      z-index: 2;
      pointer-events: none;
      color: #173042;
      text-shadow: 0 1px 0 rgba(255,255,255,.6);
    }
    #hud {
      top: 16px;
      left: 18px;
      padding: 12px 16px;
      background: rgba(255,255,255,.74);
      border: 1px solid rgba(255,255,255,.9);
      border-radius: 12px;
      box-shadow: 0 8px 24px rgba(18,52,76,.12);
      backdrop-filter: blur(6px);
    }
    #hud h1 {
      margin: 0;
      font-size: 18px;
      letter-spacing: .02em;
    }
    #hud p {
      margin: 4px 0 0;
      font-size: 12px;
      opacity: .78;
    }
    #hint {
      bottom: 14px;
      left: 18px;
      padding: 8px 12px;
      background: rgba(255,255,255,.64);
      border-radius: 10px;
      font-size: 12px;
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
    <p>A sailing ship calling at port</p>
  </div>
  <div id="hint">Drag to orbit · Scroll to zoom · Right-drag to pan</div>

  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    // ---------- Renderer / Scene / Camera ----------
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xa9dcf5);
    scene.fog = new THREE.Fog(0xa9dcf5, 70, 145);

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
    renderer.toneMappingExposure = 1.02;
    document.body.appendChild(renderer.domElement);

    renderer.domElement.addEventListener('contextmenu', e => e.preventDefault());

    const camera = new THREE.PerspectiveCamera(
      44,
      window.innerWidth / window.innerHeight,
      0.1,
      250
    );
    camera.position.set(31, 20, 34);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 5, 0);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.minDistance = 14;
    controls.maxDistance = 95;
    controls.minPolarAngle = 0.15;
    controls.maxPolarAngle = Math.PI * 0.49;
    controls.update();

    // ---------- Lighting ----------
    const hemi = new THREE.HemisphereLight(0xdff4ff, 0x64707a, 0.9);
    scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xfff0cf, 2.2);
    sun.position.set(28, 42, 22);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -55;
    sun.shadow.camera.right = 55;
    sun.shadow.camera.top = 55;
    sun.shadow.camera.bottom = -55;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 120;
    sun.shadow.bias = -0.0004;
    scene.add(sun);

    const fill = new THREE.DirectionalLight(0x9fcaff, 0.5);
    fill.position.set(-28, 18, -20);
    scene.add(fill);

    // Deep sea base under the voxel water tiles
    const seaFloor = new THREE.Mesh(
      new THREE.PlaneGeometry(240, 240),
      new THREE.MeshStandardMaterial({ color: 0x1d6a9b, roughness: 0.75 })
    );
    seaFloor.rotation.x = -Math.PI / 2;
    seaFloor.position.y = -0.55;
    seaFloor.receiveShadow = true;
    scene.add(seaFloor);

    // ---------- Voxel Engine ----------
    const cubeGeometry = new THREE.BoxGeometry(1, 1, 1);
    const voxelMaterial = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.82,
      metalness: 0.02
    });
    const waterMaterial = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.38,
      metalness: 0.06
    });

    function hash(x, y, z, seed = 0) {
      const n = Math.sin(x * 127.1 + y * 311.7 + z * 74.7 + seed * 19.19) * 43758.5453;
      return n - Math.floor(n);
    }

    function tint(hex, delta) {
      const c = new THREE.Color(hex);
      c.offsetHSL(0, 0, delta);
      return c.getHex();
    }

    class Voxels {
      constructor(parent, material = voxelMaterial, castShadow = true, receiveShadow = true) {
        this.parent = parent;
        this.material = material;
        this.castShadow = castShadow;
        this.receiveShadow = receiveShadow;
        this.cells = new Map();
      }

      add(x, y, z, color) {
        x = Math.round(x);
        y = Math.round(y);
        z = Math.round(z);
        const hex = color instanceof THREE.Color ? color.getHex() : color;
        this.cells.set(`${x},${y},${z}`, hex);
      }

      fill(x0, x1, y0, y1, z0, z1, color) {
        const xa = Math.min(x0, x1), xb = Math.max(x0, x1);
        const ya = Math.min(y0, y1), yb = Math.max(y0, y1);
        const za = Math.min(z0, z1), zb = Math.max(z0, z1);
        for (let x = xa; x <= xb; x++) {
          for (let y = ya; y <= yb; y++) {
            for (let z = za; z <= zb; z++) {
              this.add(x, y, z, typeof color === 'function' ? color(x, y, z) : color);
            }
          }
        }
      }

      line(x0, y0, z0, x1, y1, z1, color) {
        const dx = x1 - x0;
        const dy = y1 - y0;
        const dz = z1 - z0;
        const steps = Math.max(Math.abs(dx), Math.abs(dy), Math.abs(dz));
        if (steps === 0) {
          this.add(x0, y0, z0, color);
          return;
        }
        for (let i = 0; i <= steps; i++) {
          const t = i / steps;
          this.add(
            Math.round(x0 + dx * t),
            Math.round(y0 + dy * t),
            Math.round(z0 + dz * t),
            color
          );
        }
      }

      build() {
        const mesh = new THREE.InstancedMesh(cubeGeometry, this.material, this.cells.size);
        mesh.castShadow = this.castShadow;
        mesh.receiveShadow = this.receiveShadow;
        mesh.frustumCulled = false;

        const dummy = new THREE.Object3D();
        let i = 0;
        for (const [key, hex] of this.cells) {
          const [x, y, z] = key.split(',').map(Number);
          dummy.position.set(x, y, z);
          dummy.scale.set(1, 1, 1);
          dummy.updateMatrix();
          mesh.setMatrixAt(i, dummy.matrix);
          mesh.setColorAt(i, new THREE.Color(hex));
          i++;
        }
        mesh.instanceMatrix.needsUpdate = true;
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;

        this.parent.add(mesh);
        return mesh;
      }
    }

    function crate(v, x, y, z, s = 2) {
      if (s === 1) {
        v.add(x, y, z, 0xa97542);
        return;
      }
      for (let dx = 0; dx < s; dx++) {
        for (let dy = 0; dy < s; dy++) {
          for (let dz = 0; dz < s; dz++) {
            const edge = dx === 0 || dx === s - 1 || dy === 0 || dy === s - 1 || dz === 0 || dz === s - 1;
            const c = edge
              ? 0x6f4728
              : tint(0xb9844b, (hash(x + dx, y + dy, z + dz, 12) - 0.5) * 0.08);
            v.add(x + dx, y + dy, z + dz, c);
          }
        }
      }
    }

    function barrel(v, x, y, z) {
      v.add(x, y, z, 0x8a4f28);
      v.add(x, y + 1, z, 0x4a2b1c);
      v.add(x, y + 2, z, 0x9b5b30);
    }

    function person(v, x, y, z, coat) {
      v.add(x, y, z, 0x2b3340);
      v.add(x, y + 1, z, coat);
      v.add(x, y + 2, z, 0xf1c27d);
    }

    // ---------- Harbor ----------
    const harbor = new Voxels(scene);

    // Stone quay and front wall
    for (let x = -30; x <= 30; x++) {
      for (let z = -24; z <= -7; z++) {
        let c = 0x9fa49e;
        const r = hash(x, 1, z, 4);
        if (z === -7) c = 0xc9c4ad;
        else if (r < 0.18) c = 0x8c9494;
        else if (r > 0.82) c = 0xb5b8ae;
        harbor.add(x, 1, z, c);
      }
      harbor.add(x, 0, -7, 0x697277);
      harbor.add(x, -1, -7, 0x566066);
    }
    for (let z = -24; z <= -7; z++) {
      harbor.add(-30, 0, z, 0x6b7378);
      harbor.add(30, 0, z, 0x6b7378);
    }

    // Wooden dock fenders
    for (const x of [-22, -12, -2, 8, 18, 28]) {
      harbor.fill(x, x, 1, 2, -6, -6, 0x4b3323);
      harbor.add(x, 3, -6, 0x6b482e);
    }

    // Bollards
    function bollard(x) {
      harbor.add(x, 2, -7, 0x30363a);
      harbor.add(x, 3, -7, 0x252a2d);
      harbor.add(x - 1, 3, -7, 0x252a2d);
      harbor.add(x + 1, 3, -7, 0x252a2d);
    }
    for (const x of [-12, -4, 12, 20]) bollard(x);

    // Dock lamps
    for (const x of [-18, -6, 6, 18]) {
      for (let y = 2; y <= 6; y++) harbor.add(x, y, -10, 0x30363a);
      harbor.add(x, 7, -10, 0xffdf7a);
      harbor.add(x, 8, -10, 0x252a2d);
    }

    // Cargo on the quay
    crate(harbor, -8, 2, -11, 2);
    crate(harbor, -5, 2, -11, 2);
    crate(harbor, 4, 2, -12, 2);
    crate(harbor, 7, 2, -9, 2);
    barrel(harbor, -2, 2, -11);
    barrel(harbor, 1, 2, -11);
    barrel(harbor, 10, 2, -9);

    function building(x0, x1, z0, z1, h, wall, roof) {
      harbor.fill(
        x0, x1, 2, h, z0, z1,
        (x, y, z) => tint(wall, (hash(x, y, z, 7) - 0.5) * 0.07)
      );
      for (let x = x0; x <= x1; x++) harbor.add(x, 2, z1, 0x77746d);

      harbor.fill(x0 - 1, x1 + 1, h + 1, h + 1, z0 - 1, z1 + 1, roof);
      harbor.fill(x0 + 1, x1 - 1, h + 2, h + 2, z0, z1, tint(roof, 0.05));

      for (let x = x0 + 2; x <= x1 - 2; x += 3) {
        harbor.add(x, 4, z1, 0x2b4b61);
        harbor.add(x, 5, z1, 0x2b4b61);
        harbor.add(x, 3, z1, 0xe3dcc8);
      }
    }

    // Warehouses and customs house
    building(-25, -14, -18, -13, 7, 0xa95747, 0x394b5b);
    harbor.fill(-21, -20, 2, 4, -13, -13, 0x5a3622);
    harbor.add(-20, 3, -13, 0xd9ad55);

    building(14, 25, -18, -13, 7, 0xc89b72, 0x8b4b3b);
    harbor.fill(19, 20, 2, 4, -13, -13, 0x5a3622);
    harbor.add(20, 3, -13, 0xd9ad55);

    building(-7, 6, -20, -14, 8, 0xd9c8a4, 0x2f6479);
    harbor.fill(-1, 0, 2, 4, -14, -14, 0x6d4528);
    harbor.add(0, 3, -14, 0xd9ad55);

    // Clock tower
    harbor.fill(
      -1, 2, 9, 14, -17, -14,
      (x, y, z) => tint(0xd9c8a4, (hash(x, y, z, 9) - 0.5) * 0.05)
    );
    harbor.add(0, 12, -14, 0xffdf72);
    harbor.add(1, 12, -14, 0xffdf72);
    harbor.add(0, 13, -14, 0xffdf72);
    harbor.add(1, 13, -14, 0xffdf72);
    harbor.add(0, 13, -14, 0x22272b);
    harbor.add(1, 12, -14, 0x22272b);
    harbor.fill(-2, 3, 15, 15, -18, -13, 0xb24b3c);
    harbor.fill(-1, 2, 16, 16, -17, -14, 0xb24b3c);
    harbor.fill(0, 0, 17, 20, -15, -15, 0x5a3922);
    for (let x = 1; x <= 4; x++) {
      harbor.add(x, 19, -15, x % 2 ? 0xc23b36 : 0xffffff);
      harbor.add(x, 20, -15, x % 2 ? 0xffffff : 0xc23b36);
    }

    // Trees behind the waterfront
    function tree(x, z) {
      harbor.fill(x, x, 2, 4, z, z, 0x6b4b2e);
      harbor.fill(x - 1, x + 1, 5, 6, z - 1, z + 1, 0x3f7d4e);
      harbor.add(x, 7, z, 0x4f9259);
    }
    tree(-28, -22);
    tree(-11, -22);
    tree(10, -22);
    tree(25, -22);

    // Harbor crane unloading a cargo crate
    function buildCrane(x, z) {
      harbor.fill(x - 1, x + 1, 2, 3, z - 1, z + 1, 0x39434a);
      for (let y = 4; y <= 11; y++) {
        harbor.add(x - 1, y, z, 0x354047);
        harbor.add(x + 1, y, z, 0x354047);
        harbor.add(x, y, z, 0x49565e);
      }
      for (const y of [5, 7, 9, 11]) harbor.fill(x - 1, x + 1, y, y, z, z, 0x4e5b63);

      const tx = x - 6;
      const ty = 10;
      const tz = z + 8;

      harbor.line(x, 11, z, tx, ty, tz, 0xd18c37);
      harbor.line(x - 1, 11, z, tx - 1, ty, tz, 0xd18c37);
      harbor.line(x, 8, z, tx, ty, tz, 0x455058);
      harbor.fill(x + 2, x + 3, 2, 4, z - 1, z + 1, 0x5c6468);

      harbor.add(tx, ty, tz, 0x22272b);
      for (let y = ty - 1; y >= 7; y--) harbor.add(tx, y, tz, 0x2a2f33);
      harbor.add(tx, 7, tz, 0x1f2427);
      crate(harbor, tx - 1, 5, tz - 1, 2);
    }
    buildCrane(15, -10);

    // Lighthouse
    function buildLighthouse(cx, cz) {
      for (let y = 2; y <= 3; y++) {
        for (let dx = -2; dx <= 2; dx++) {
          for (let dz = -2; dz <= 2; dz++) {
            if (Math.abs(dx) + Math.abs(dz) <= 3) {
              harbor.add(cx + dx, y, cz + dz, y === 3 ? 0xe6e2d4 : 0x9a9d97);
            }
          }
        }
      }
      for (let y = 4; y <= 15; y++) {
        const stripe = Math.floor((y - 4) / 3) % 2 === 0 ? 0xf4eee1 : 0xc94a3d;
        for (let dx = -1; dx <= 1; dx++) {
          for (let dz = -1; dz <= 1; dz++) {
            harbor.add(cx + dx, y, cz + dz, stripe);
          }
        }
      }
      harbor.fill(cx - 1, cx + 1, 16, 16, cz - 1, cz + 1, 0x22272b);
      harbor.fill(cx - 1, cx + 1, 17, 18, cz - 1, cz + 1, 0xffdf72);
      harbor.fill(cx - 1, cx + 1, 19, 19, cz - 1, cz + 1, 0xc94a3d);
      harbor.add(cx, 20, cz, 0xc94a3d);
      harbor.add(cx, 2, cz + 2, 0x4b3526);
      harbor.add(cx, 3, cz + 2, 0x4b3526);
    }
    buildLighthouse(28, -10);

    // Dock workers
    person(harbor, -9, 2, -9, 0x275d8a);
    person(harbor, -8, 2, -9, 0xc34b40);
    person(harbor, 5, 2, -10, 0x4b8a5a);
    person(harbor, 11, 2, -8, 0xd49b2a);

    // Gangplank from quay to ship port side
    for (let z = -7; z <= -4; z++) {
      const y = Math.round(1 + (z + 7) * 0.65);
      for (let x = -2; x <= 0; x++) harbor.add(x, y, z, 0x9c6b3b);
      harbor.add(-2, y + 1, z, 0x5b3a22);
      harbor.add(0, y + 1, z, 0x5b3a22);
    }

    // Mooring ropes
    harbor.line(12, 3, -7, 11, 4, 1, 0x3c2d22);
    harbor.line(-12, 3, -7, -11, 4, 1, 0x3c2d22);

    // Small rowboat
    for (let x = -20; x <= -16; x++) {
      const inset = x === -20 || x === -16 ? 0 : 1;
      if (inset) harbor.add(x, 0, 9, 0x6d4328);
      harbor.fill(x, x, 1, 1, 9 - inset, 9 + inset, 0x8a5530);
    }
    harbor.fill(-19, -17, 2, 2, 9, 9, 0x6b4228);
    harbor.line(-18, 2, 8, -15, 2, 6, 0xd2b27b);

    // Buoy
    harbor.add(22, 1, 14, 0xd6453c);
    harbor.add(22, 2, 14, 0xf6efe2);
    harbor.add(22, 3, 14, 0xd6453c);

    harbor.build();

    // ---------- Sailing Ship ----------
    function hullHalf(y, x) {
      const base = [1, 2, 3, 4][y] ?? 4;
      let factor = 1;
      if (x > 6) factor = (11 - x) / 4;
      else if (x < -8) factor = 0.55 + (x + 10) * 0.225;
      return Math.max(1, Math.round(base * Math.max(0.25, factor)));
    }

    const shipPivot = new THREE.Group();
    shipPivot.position.set(0, 0, 1);
    scene.add(shipPivot);

    const ship = new Voxels(shipPivot);

    // Hull layers
    for (let y = 0; y <= 2; y++) {
      for (let x = -10; x <= 10; x++) {
        const half = hullHalf(y, x);
        for (let z = -half; z <= half; z++) {
          let c;
          if (y === 0) c = 0x432719;
          else if (y === 1) c = tint(0x7b4a2b, (hash(x, y, z, 31) - 0.5) * 0.08);
          else c = tint(0x8e5733, (hash(x, y, z, 32) - 0.5) * 0.06);

          if (y === 2 && Math.abs(z) === half) c = 0xd6ad63;
          ship.add(x, y, z, c);
        }
      }
    }

    // Gunports
    for (const x of [-7, -3, 1, 5]) {
      ship.add(x, 2, hullHalf(2, x), 0x2b211d);
      ship.add(x, 2, -hullHalf(2, x), 0x2b211d);
    }

    // Deck
    for (let x = -10; x <= 10; x++) {
      const half = hullHalf(3, x);
      for (let z = -half; z <= half; z++) {
        const c = Math.abs(z) === half
          ? 0x56341f
          : tint(0xb6844e, (hash(x, 3, z, 33) - 0.5) * 0.08);
        ship.add(x, 3, z, c);
      }
    }

    // Bulwarks and railing posts
    for (let x = -9; x <= 9; x++) {
      const half = hullHalf(3, x);
      ship.add(x, 4, -half, 0x4a2b1c);
      ship.add(x, 4, half, 0x4a2b1c);
      if (x % 3 === 0) {
        ship.add(x, 5, -half, 0xd6ad63);
        ship.add(x, 5, half, 0xd6ad63);
      }
    }

    // Stern cabin
    ship.fill(-9, -6, 4, 6, -3, 3, 0x4d2f1e);
    ship.fill(-10, -10, 4, 6, -2, 2, 0x4d2f1e);
    ship.fill(-10, -5, 7, 7, -3, 3, 0x3b2418);
    ship.line(-10, 7, -3, -5, 7, -3, 0xd6ad63);
    ship.line(-10, 7, 3, -5, 7, 3, 0xd6ad63);
    ship.add(-8, 5, 3, 0xffdf72);
    ship.add(-7, 5, 3, 0xffdf72);
    ship.add(-8, 5, -3, 0xffdf72);
    ship.add(-7, 5, -3, 0xffdf72);
    ship.add(-10, 5, 0, 0xffdf72);

    // Sails: thin billowing voxel surfaces
    function sailSurface(x0, x1, loFn, hiFn, bulge, seed) {
      for (let x = x0; x <= x1; x++) {
        const lo = Math.round(loFn(x));
        const hi = Math.round(hiFn(x));
        if (hi < lo) continue;
        for (let y = lo; y <= hi; y++) {
          const nx = (x - x0) / Math.max(1, x1 - x0);
          const ny = (y - lo) / Math.max(1, hi - lo);
          const z = Math.round(bulge * Math.sin(Math.PI * nx) * Math.sin(Math.PI * ny));
          const edge = x === x0 || x === x1 || y === lo || y === hi;
          const shade = -0.015 * z + (hash(x, y, z, seed) - 0.5) * 0.03;
          ship.add(x, y, z, edge ? 0xe8ddc0 : tint(0xf7f0d8, shade));
        }
      }
    }

    // Main gaff sail and topsail
    sailSurface(-10, -3, () => 8, x => 14 + (3 / 7) * (x + 10), 2.0, 40);
    sailSurface(-8, -3, () => 16, x => 16 + (3 / 5) * (x + 8), 1.2, 41);

    // Forward jib and fore topsail
    sailSurface(4, 14, x => 7 - 0.1 * (x - 4), x => 14 - 0.8 * (x - 4), 2.0, 42);
    sailSurface(4, 8, () => 12, x => 17 - 1.25 * (x - 4), 1.0, 43);

    // Spars, rigging, masts, bowsprit
    ship.line(-10, 14, 0, -3, 17, 0, 0x5b3a22);
    ship.line(-10, 8, 0, -3, 8, 0, 0x5b3a22);
    ship.line(-8, 16, 0, -3, 19, 0, 0x5b3a22);
    ship.line(4, 14, 0, 14, 6, 0, 0x4b3524);
    ship.line(4, 12, 0, 8, 12, 0, 0x5b3a22);
    ship.line(4, 17, 0, 8, 12, 0, 0x5b3a22);
    ship.line(9, 4, 0, 14, 6, 0, 0x6f4929);

    ship.fill(-3, -3, 4, 20, 0, 0, 0x5a3820);
    ship.fill(4, 4, 4, 18, 0, 0, 0x5a3820);

    // Flags
    for (let x = -2; x <= 1; x++) {
      ship.add(x, 20, 0, x % 2 ? 0xc23b36 : 0xf7f0d8);
    }
    ship.add(5, 18, 0, 0xc23b36);
    ship.add(6, 18, 0, 0xf7f0d8);

    // Deck hatch, cargo, helm, crew
    ship.fill(-1, 1, 4, 4, -1, 1, 0x6b4428);
    for (let x = -1; x <= 1; x++) {
      ship.add(x, 4, -1, 0x4a2b1c);
      ship.add(x, 4, 1, 0x4a2b1c);
    }
    ship.add(-1, 4, 0, 0x4a2b1c);
    ship.add(1, 4, 0, 0x4a2b1c);

    crate(ship, 1, 4, -2, 1);
    crate(ship, 6, 4, 1, 1);
    barrel(ship, -1, 4, 2);
    barrel(ship, 0, 4, 2);

    ship.fill(-5, -5, 4, 5, 0, 0, 0x5b3a22);
    ship.add(-5, 6, 0, 0xd6ad63);

    person(ship, -5, 4, 1, 0x24527f);
    person(ship, 7, 4, -2, 0xb7473c);

    ship.build();

    // ---------- Animated Voxel Water ----------
    const skipWater = new Set();

    // Do not place water cubes where the ship's lower hull sits.
    for (let x = -10; x <= 10; x++) {
      const half = hullHalf(0, x);
      for (let lz = -half; lz <= half; lz++) {
        skipWater.add(`${x},${1 + lz}`);
      }
    }
    // Rowboat bottom footprint
    for (let x = -19; x <= -17; x++) skipWater.add(`${x},9`);

    function waterColor(x, z) {
      const r = hash(x, 0, z, 11);
      let c = r < 0.33 ? 0x267fb7 : r < 0.66 ? 0x2d8fc6 : 0x2377ae;

      // Foam along quay
      if (z === -6) c = 0xb6e8e6;

      // Foam near the ship
      const lz = z - 1;
      if (x >= -9 && x <= 9 && (Math.abs(lz) === 5 || Math.abs(lz) === 6) && r > 0.25) {
        c = 0xc5f2ee;
      }
      if (x >= 10 && x <= 14 && Math.abs(lz) <= 2 && r > 0.35) {
        c = 0xd4f8f4;
      }
      if (x >= -12 && x <= -10 && Math.abs(lz) <= 2 && r > 0.45) {
        c = 0xc5f2ee;
      }

      // Small wake near rowboat and buoy ripple
      if (z === 8 && x >= -22 && x <= -15 && r > 0.4) c = 0xb7e7e3;
      if (x === 22 && z === 14) c = 0xd4f8f4;

      return c;
    }

    const waterCells = [];
    for (let x = -40; x <= 40; x++) {
      for (let z = -6; z <= 36; z++) {
        if (skipWater.has(`${x},${z}`)) continue;
        waterCells.push({ x, z, color: waterColor(x, z) });
      }
    }

    const waterMesh = new THREE.InstancedMesh(
      cubeGeometry,
      waterMaterial,
      waterCells.length
    );
    waterMesh.castShadow = false;
    waterMesh.receiveShadow = true;
    waterMesh.frustumCulled = false;

    const dummy = new THREE.Object3D();
    for (let i = 0; i < waterCells.length; i++) {
      const cell = waterCells[i];
      dummy.position.set(cell.x, 0, cell.z);
      dummy.scale.set(1, 0.65, 1);
      dummy.updateMatrix();
      waterMesh.setMatrixAt(i, dummy.matrix);
      waterMesh.setColorAt(i, new THREE.Color(cell.color));
    }
    waterMesh.instanceMatrix.needsUpdate = true;
    if (waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate = true;
    scene.add(waterMesh);

    // ---------- Clouds and Seagulls ----------
    const skyVoxels = new Voxels(scene, voxelMaterial, false, false);

    function cloud(cx, cy, cz) {
      skyVoxels.fill(
        cx - 3, cx + 3, cy, cy + 1, cz - 1, cz + 1,
        (x, y, z) => hash(x, y, z, 50) > 0.22 ? 0xffffff : 0xeaf6ff
      );
      skyVoxels.fill(cx - 2, cx + 2, cy + 2, cy + 2, cz, cz, 0xffffff);
    }
    cloud(-22, 25, -10);
    cloud(18, 27, -24);
    cloud(31, 24, 18);
    cloud(-8, 28, 24);

    function gull(x, y, z) {
      skyVoxels.add(x, y, z, 0xffffff);
      skyVoxels.add(x - 1, y + 1, z, 0xffffff);
      skyVoxels.add(x + 1, y + 1, z, 0xffffff);
    }
    gull(-14, 16, 10);
    gull(16, 17, 14);
    gull(4, 15, 19);

    skyVoxels.build();

    // ---------- Animation Loop ----------
    const clock = new THREE.Clock();

    function animate() {
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();

      // Gentle harbor swell
      shipPivot.position.y = Math.sin(t * 1.15) * 0.06;
      shipPivot.rotation.z = Math.sin(t * 0.75) * 0.006;
      shipPivot.rotation.x = Math.sin(t * 1.05 + 0.7) * 0.010;

      // Gentle voxel water motion
      for (let i = 0; i < waterCells.length; i++) {
        const cell = waterCells[i];
        const y =
          Math.sin(cell.x * 0.34 + t * 1.35 + cell.z * 0.18) * 0.07 +
          Math.cos(cell.z * 0.48 - t * 1.0) * 0.05;
        dummy.position.set(cell.x, y, cell.z);
        dummy.scale.set(1, 0.65, 1);
        dummy.updateMatrix();
        waterMesh.setMatrixAt(i, dummy.matrix);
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
  </script>
</body>
</html>
```