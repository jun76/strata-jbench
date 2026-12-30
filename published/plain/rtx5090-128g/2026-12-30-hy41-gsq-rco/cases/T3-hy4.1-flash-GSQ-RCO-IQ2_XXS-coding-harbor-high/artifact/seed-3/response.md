Save this as `voxel-harbor.html` and open it in Chrome. It uses Three.js from a CDN, so it needs internet access.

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
      background: linear-gradient(180deg, #bfe9ff 0%, #eaf7ff 62%, #f7e9d2 100%);
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    canvas {
      display: block;
    }
    #hud {
      position: fixed;
      left: 16px;
      top: 16px;
      z-index: 2;
      padding: 12px 14px;
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.82);
      box-shadow: 0 8px 24px rgba(30, 55, 80, 0.14);
      color: #24384b;
      pointer-events: none;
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
      color: #4a6479;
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
    <h1>Voxel Harbor — Sailing Ship Calling at Port</h1>
    <p>Drag to orbit · Scroll to zoom · Right-drag to pan</p>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    const scene = new THREE.Scene();

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    document.body.appendChild(renderer.domElement);

    const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 250);
    camera.position.set(46, 34, 48);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 5, 0);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.enablePan = true;
    controls.minZoom = 0.55;
    controls.maxZoom = 3.0;
    controls.minPolarAngle = 0.25;
    controls.maxPolarAngle = Math.PI / 2 - 0.03;
    controls.update();

    function resize() {
      const w = window.innerWidth;
      const h = window.innerHeight;
      const aspect = w / h;
      const baseSize = 62;
      const viewHeight = aspect < 1 ? baseSize / aspect : baseSize;

      camera.left = -viewHeight * aspect / 2;
      camera.right = viewHeight * aspect / 2;
      camera.top = viewHeight / 2;
      camera.bottom = -viewHeight / 2;
      camera.updateProjectionMatrix();

      renderer.setSize(w, h);
    }

    window.addEventListener('resize', resize);
    resize();

    const hemi = new THREE.HemisphereLight(0xcbeaff, 0x6b5848, 1.15);
    scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xfff4d8, 1.35);
    sun.position.set(30, 45, 25);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -45;
    sun.shadow.camera.right = 45;
    sun.shadow.camera.top = 45;
    sun.shadow.camera.bottom = -45;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 160;
    sun.shadow.bias = -0.0005;
    scene.add(sun);

    class VoxelBatch {
      constructor(scene) {
        this.scene = scene;
        this.groups = new Map();
      }

      add(x, y, z, color, sx = 1, sy = 1, sz = 1) {
        const key = `${color}|${sx}|${sy}|${sz}`;
        if (!this.groups.has(key)) {
          this.groups.set(key, { color, sx, sy, sz, voxels: [] });
        }
        this.groups.get(key).voxels.push([x, y, z]);
      }

      build() {
        const geometry = new THREE.BoxGeometry(1, 1, 1);
        const dummy = new THREE.Object3D();

        for (const group of this.groups.values()) {
          const material = new THREE.MeshLambertMaterial({ color: group.color });
          const mesh = new THREE.InstancedMesh(geometry, material, group.voxels.length);
          mesh.castShadow = true;
          mesh.receiveShadow = true;

          group.voxels.forEach((v, i) => {
            dummy.position.set(v[0], v[1], v[2]);
            dummy.scale.set(group.sx, group.sy, group.sz);
            dummy.updateMatrix();
            mesh.setMatrixAt(i, dummy.matrix);
          });

          mesh.instanceMatrix.needsUpdate = true;
          this.scene.add(mesh);
        }
      }
    }

    const P = {
      water1: '#1f7fb8',
      water2: '#2892c8',
      waterDeep: '#14638e',
      waterSparkle: '#43b4e0',
      foam: '#bfefff',
      foam2: '#e4fbff',

      stoneDark: '#66717c',
      stoneMid: '#9aa5ae',
      stoneLight: '#c0c8ce',
      stoneEdge: '#7b8792',

      hullDark: '#4c2d1c',
      hullBrown: '#8b5634',
      hullTrim: '#b94736',
      deckWood: '#d3a066',
      mast: '#5a3a24',
      yard: '#6e4729',
      railDark: '#3c2618',

      sail: '#f7f1e2',
      sailShade: '#e3d6bd',
      rope: '#d7b27a',
      flag: '#d94135',

      cabinWhite: '#eee8dc',
      roofRed: '#a93d34',
      roofSlate: '#52627a',
      brick: '#a25443',
      cream: '#e6ddc9',
      door: '#4d3122',
      window: '#ffe58a',

      iron: '#303842',
      craneWood: '#7a5230',
      crate: '#b57b43',
      crateDark: '#8d5a32',
      barrel: '#7d4f2d',
      capstan: '#5c3c24',

      white: '#f4f2ec',
      red: '#c04438',
      lamp: '#ffe066',
      cloud: '#ffffff',
      cloudShade: '#dfeef6'
    };

    const batch = new VoxelBatch(scene);
    const add = (x, y, z, color, sx = 1, sy = 1, sz = 1) =>
      batch.add(x, y, z, color, sx, sy, sz);

    function addLine(a, b, color, step = 0.25, size = 0.22) {
      const dx = b[0] - a[0];
      const dy = b[1] - a[1];
      const dz = b[2] - a[2];
      const dist = Math.hypot(dx, dy, dz);
      const count = Math.max(1, Math.ceil(dist / step));

      for (let i = 0; i <= count; i++) {
        const t = i / count;
        add(
          a[0] + dx * t,
          a[1] + dy * t,
          a[2] + dz * t,
          color,
          size,
          size,
          size
        );
      }
    }

    // Ship footprint along z, centered around x = 2.
    function shipRange(z) {
      if (z === -9) return [1, 3];
      if (z === -8 || z === 6) return [0, 4];
      if (z === 7) return [1, 3];
      if (z === 8) return [2, 2];
      return [-1, 5];
    }

    const shipCells = new Set();
    for (let z = -9; z <= 8; z++) {
      const [lo, hi] = shipRange(z);
      for (let x = lo; x <= hi; x++) shipCells.add(`${x},${z}`);
    }

    const hasShip = (x, z) => shipCells.has(`${x},${z}`);

    function nearShip(x, z) {
      for (let dx = -1; dx <= 1; dx++) {
        for (let dz = -1; dz <= 1; dz++) {
          if (shipCells.has(`${x + dx},${z + dz}`)) return true;
        }
      }
      return false;
    }

    // Water basin with foam around the ship.
    for (let x = -20; x <= 7; x++) {
      for (let z = -18; z <= 18; z++) {
        const key = `${x},${z}`;
        let color = ((x + z) & 1) ? P.water1 : P.water2;

        const sparkle = ((x * 3 + z * 5) % 7 + 7) % 7;
        if (sparkle === 0) color = P.waterSparkle;

        if (shipCells.has(key)) color = P.waterDeep;
        else if (nearShip(x, z)) color = ((x + z) & 1) ? P.foam : P.foam2;

        add(x, 0, z, color);
      }
    }

    // Stone quay on the right side.
    for (let x = 8; x <= 20; x++) {
      for (let z = -18; z <= 18; z++) {
        add(x, 0, z, P.stoneDark);
        add(x, 1, z, x === 8 ? P.stoneEdge : ((x + z) & 1) ? P.stoneLight : P.stoneMid);
      }
    }

    // Breakwater and lighthouse at the back-left.
    for (let x = -20; x <= 7; x++) {
      for (let z = -16; z <= -15; z++) {
        add(x, 1, z, P.stoneDark);
        add(x, 2, z, ((x + z) & 1) ? P.stoneMid : P.stoneLight);
      }
    }

    for (let x = -19; x <= -15; x++) {
      for (let z = -18; z <= -14; z++) {
        if (z === -16 || z === -15) continue; // Already covered by breakwater.
        add(x, 1, z, P.stoneDark);
        add(x, 2, z, P.stoneMid);
      }
    }

    for (let y = 3; y <= 10; y++) {
      const band = Math.floor((y - 3) / 2) % 2 === 0 ? P.white : P.red;
      for (let x = -18; x <= -16; x++) {
        for (let z = -17; z <= -15; z++) {
          if (x === -16 && z === -16 && y === 3) {
            add(x, y, z, P.door);
            continue;
          }
          if (x === -16 && z === -16 && y === 8) {
            add(x, y, z, P.window);
            continue;
          }
          add(x, y, z, band);
        }
      }
    }

    add(-17, 11, -16, P.lamp);
    for (let x = -18; x <= -16; x++) {
      for (let z = -17; z <= -15; z++) add(x, 12, z, P.roofRed);
    }
    add(-17, 13, -16, P.roofRed);

    // Quay posts and mooring bollards.
    for (let z = -14; z <= 16; z += 6) add(8, 2, z, P.iron);
    for (const z of [-7, 7]) {
      add(8, 2, z, P.iron);
      add(8, 3, z, P.iron, 0.65, 1.0, 0.65);
    }

    function addBuilding(x0, z0, w, d, h, wall, roof) {
      const westDoorZ = Math.floor(z0 + d / 2);
      const southDoorX = Math.floor(x0 + w / 2);
      const winZs = [z0 + 1, z0 + d - 2];
      const winXs = [x0 + 1, x0 + w - 2];
      const winY = Math.min(4, h + 1);

      for (let y = 2; y <= h + 1; y++) {
        for (let x = x0; x < x0 + w; x++) {
          for (let z = z0; z < z0 + d; z++) {
            const westDoor = x === x0 && z === westDoorZ && y <= 3;
            const southDoor = z === z0 + d - 1 && x === southDoorX && y <= 3;
            const eastWindow = x === x0 + w - 1 && winZs.includes(z) && y === winY;
            const southWindow = z === z0 + d - 1 && winXs.includes(x) && y === winY;

            if (westDoor || southDoor || eastWindow || southWindow) continue;
            add(x, y, z, wall);
          }
        }
      }

      for (let y = 2; y <= 3; y++) {
        add(x0, y, westDoorZ, P.door);
        add(southDoorX, y, z0 + d - 1, P.door);
      }

      for (const z of winZs) add(x0 + w - 1, winY, z, P.window);
      for (const x of winXs) add(x, winY, z0 + d - 1, P.window);

      for (let x = x0; x < x0 + w; x++) {
        for (let z = z0; z < z0 + d; z++) add(x, h + 2, z, roof);
      }
      for (let x = x0 + 1; x < x0 + w - 1; x++) {
        for (let z = z0 + 1; z < z0 + d - 1; z++) add(x, h + 3, z, roof);
      }
    }

    addBuilding(12, -14, 7, 7, 5, P.brick, P.roofSlate);
    addBuilding(13, -4, 7, 7, 6, P.cream, P.roofRed);
    addBuilding(13, 7, 6, 7, 5, P.stoneLight, P.roofSlate);

    // Clock tower on the customs house.
    for (let y = 9; y <= 12; y++) {
      for (let x = 15; x <= 17; x++) {
        for (let z = 9; z <= 11; z++) {
          if (x === 17 && z === 10 && y === 11) {
            add(x, y, z, P.window);
            continue;
          }
          if (z === 11 && x === 16 && y === 9) {
            add(x, y, z, P.door);
            continue;
          }
          add(x, y, z, P.stoneLight);
        }
      }
    }
    for (let x = 15; x <= 17; x++) {
      for (let z = 9; z <= 11; z++) add(x, 13, z, P.roofRed);
    }
    add(16, 14, 10, P.roofRed);
    add(16, 15, 10, P.mast);
    add(17, 15, 10, P.flag);

    function addCrate(x, y, z, w = 1, h = 1, d = 1, color = P.crate) {
      for (let xx = x; xx < x + w; xx++) {
        for (let yy = y; yy < y + h; yy++) {
          for (let zz = z; zz < z + d; zz++) add(xx, yy, zz, color);
        }
      }
    }

    function addBarrel(x, y, z) {
      add(x, y, z, P.barrel);
      add(x, y + 1, z, P.barrel);
      add(x, y + 0.5, z, P.iron, 1.02, 0.12, 1.02);
    }

    // Cargo on the quay.
    addCrate(9, 2, -12, 2, 2, 2, P.crate);
    addCrate(10, 4, -12, 1, 1, 1, P.crateDark);
    addCrate(9, 2, -6, 2, 1, 2, P.crate);
    addCrate(11, 2, 3, 1, 2, 1, P.crateDark);
    addBarrel(10, 2, -8);
    addBarrel(10, 2, -7);
    addBarrel(11, 2, -8);

    // Harbor crane loading cargo.
    for (let x = 9; x <= 11; x++) {
      for (let z = 10; z <= 12; z++) add(x, 2, z, P.iron);
    }
    for (let y = 3; y <= 11; y++) add(10, y, 11, P.iron);

    addLine([9, 3, 11], [9.8, 6.8, 11], P.iron, 0.45, 0.3);

    const boom = [
      [10, 12, 11],
      [9, 13, 11],
      [8, 13, 11],
      [7, 14, 11],
      [6, 15, 11],
      [5, 16, 11]
    ];
    for (const [x, y, z] of boom) add(x, y, z, P.craneWood);

    add(11, 11, 11, P.craneWood);
    add(12, 11, 11, P.stoneDark);

    addLine([5, 15.5, 11], [5, 8.6, 11], P.rope, 0.3, 0.18);
    addCrate(5, 8, 11, 1, 1, 1, P.crate);

    // Sailing ship hull.
    for (let z = -9; z <= 8; z++) {
      const [lo, hi] = shipRange(z);

      for (let x = lo; x <= hi; x++) {
        const exposed =
          !hasShip(x - 1, z) ||
          !hasShip(x + 1, z) ||
          !hasShip(x, z - 1) ||
          !hasShip(x, z + 1);

        add(x, 1, z, P.hullDark);
        add(x, 2, z, P.hullBrown);
        add(x, 3, z, exposed ? P.hullTrim : P.deckWood);

        if (exposed && ((x + z) & 1) === 0) {
          add(x, 3.925, z, P.railDark, 0.28, 0.85, 0.28);
        }
      }
    }

    function addMast(x, z, top) {
      for (let y = 4; y <= top; y++) add(x, y, z, P.mast);
    }

    addMast(2, -4, 12);
    addMast(2, 1, 17);
    addMast(2, 6, 14);

    function addSquareSail(mastZ, y0, rows, halfW) {
      for (let y = y0; y < y0 + rows; y++) {
        for (let x = 2 - halfW; x <= 2 + halfW; x++) {
          const edge =
            x === 2 - halfW ||
            x === 2 + halfW ||
            y === y0 ||
            y === y0 + rows - 1;

          const z = edge && x !== 2 ? mastZ : mastZ + 1;
          add(x, y, z, edge ? P.sailShade : P.sail);
        }
      }

      for (let x = 2 - halfW; x <= 2 + halfW; x++) {
        if (x !== 2) add(x, y0 + rows, mastZ, P.yard);
      }
    }

    addSquareSail(-4, 7, 3, 2);
    addSquareSail(1, 7, 5, 3);
    addSquareSail(1, 13, 3, 2);
    addSquareSail(6, 7, 4, 2);
    addSquareSail(6, 12, 2, 1);

    // Bowsprit and triangular jib sail.
    const bowY = {};
    for (let z = 9; z <= 13; z++) {
      const y = Math.round(3.5 + (z - 8) * 0.55);
      bowY[z] = y;
      add(2, y, z, P.mast);
    }

    for (let z = 8; z <= 12; z++) {
      const yTop = 18 - z;
      for (let y = 5; y <= yTop; y++) {
        if (bowY[z] === y) continue;
        const edge = z === 8 || y === 5 || y === yTop;
        add(2, y, z, edge ? P.sailShade : P.sail, 0.85, 1, 0.85);
      }
    }

    // Thin rigging stays.
    addLine([1, 17, 1], [1, 4, -9], P.rope, 0.45, 0.14);
    addLine([3, 14, 6], [3, 6, 13], P.rope, 0.45, 0.14);
    addLine([3, 12, -4], [3, 4, -9], P.rope, 0.45, 0.14);

    // Masthead pennant.
    add(2, 18, 1, P.mast);
    add(3, 18, 1, P.flag);
    add(4, 18, 1, P.flag);
    add(3, 17, 1, P.flag);

    // Stern cabin.
    for (let x = 1; x <= 3; x++) {
      for (let z = -8; z <= -5; z++) {
        for (let y = 4; y <= 5; y++) {
          if (x === 1 && z === -7 && y === 4) {
            add(x, y, z, P.door);
            continue;
          }
          if (x === 3 && (z === -7 || z === -6) && y === 5) {
            add(x, y, z, P.window);
            continue;
          }
          add(x, y, z, P.cabinWhite);
        }
      }
    }
    for (let x = 1; x <= 3; x++) {
      for (let z = -8; z <= -5; z++) add(x, 6, z, P.roofRed);
    }
    add(2, 7, -7, P.iron);

    // Deck details.
    addBarrel(4, 4, -3);
    addBarrel(4, 4, -2);
    addCrate(0, 4, 3, 1, 1, 1, P.crate);
    add(2, 4, 3, P.capstan);
    add(2, 5, 3, P.capstan, 0.45, 0.6, 0.45);

    // Mooring ropes from ship to bollards.
    addLine([0, 3.5, -8], [8, 3, -7], P.rope, 0.25, 0.18);
    addLine([2, 3.5, 8], [8, 3, 7], P.rope, 0.25, 0.18);

    // Sloped gangway from ship deck to quay.
    for (let x = 5; x <= 9; x++) {
      const top = 3.5 - (x - 5) * 0.5;
      add(x, top - 0.125, -2, P.deckWood, 0.9, 0.25, 1.5);
    }

    // Blocky clouds.
    function addCloud(cx, cy, cz) {
      const voxels = [
        [0, 0, 0], [1, 0, 0], [2, 0, 0], [3, 0, 0],
        [1, 1, 0], [2, 1, 1], [0, 0, 1]
      ];
      for (const [dx, dy, dz] of voxels) {
        add(cx + dx, cy + dy, cz + dz, dy ? P.cloud : P.cloudShade);
      }
    }

    addCloud(-12, 20, -10);
    addCloud(8, 21, -13);
    addCloud(-5, 22, 13);

    batch.build();

    function animate() {
      controls.update();
      renderer.render(scene, camera);
      requestAnimationFrame(animate);
    }

    animate();
  </script>
</body>
</html>
```