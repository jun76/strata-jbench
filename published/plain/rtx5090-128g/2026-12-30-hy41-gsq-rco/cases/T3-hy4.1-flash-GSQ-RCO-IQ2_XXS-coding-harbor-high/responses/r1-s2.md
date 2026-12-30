Save this as a single `.html` file and open it in Chrome. It uses Three.js from a CDN, so you need internet access.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Voxel Harbor — Sailing Ship Calling at Port</title>
  <style>
    html, body {
      margin: 0;
      height: 100%;
      overflow: hidden;
      background: #aadcf7;
      font-family: system-ui, -apple-system, Segoe UI, sans-serif;
    }
    canvas {
      display: block;
    }
    #hud {
      position: fixed;
      left: 16px;
      top: 16px;
      z-index: 10;
      pointer-events: none;
      color: #17324a;
      background: rgba(255, 255, 255, 0.78);
      border: 1px solid rgba(255,255,255,0.9);
      border-radius: 12px;
      padding: 10px 14px;
      box-shadow: 0 6px 20px rgba(20, 50, 80, 0.18);
    }
    #hud strong {
      display: block;
      font-size: 15px;
      letter-spacing: 0.02em;
    }
    #hud span {
      display: block;
      margin-top: 3px;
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
    <strong>Voxel Harbor</strong>
    <span>Drag to orbit · scroll to zoom · right-drag to pan</span>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    // ---------- Renderer / camera ----------
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    document.body.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xaadcf7);
    scene.fog = new THREE.Fog(0xaadcf7, 85, 170);

    const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.1, 300);
    camera.position.set(38, 28, -48);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(-2, 6, 4);
    controls.enableDamping = true;
    controls.dampingFactor = 0.07;
    controls.minDistance = 18;
    controls.maxDistance = 130;
    controls.maxPolarAngle = Math.PI / 2 - 0.03;
    controls.update();

    // ---------- Lighting ----------
    scene.add(new THREE.HemisphereLight(0xdff4ff, 0x657686, 1.15));

    const sun = new THREE.DirectionalLight(0xfff1cf, 2.0);
    sun.position.set(35, 55, -30);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -70;
    sun.shadow.camera.right = 70;
    sun.shadow.camera.top = 70;
    sun.shadow.camera.bottom = -70;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 170;
    sun.shadow.bias = -0.0005;
    scene.add(sun);

    const fill = new THREE.DirectionalLight(0x9fd2ff, 0.5);
    fill.position.set(-30, 20, 30);
    scene.add(fill);

    // ---------- Voxel helpers ----------
    class VoxelBuilder {
      constructor() {
        this.voxels = new Map();
      }

      add(x, y, z, color) {
        this.voxels.set(`${x},${y},${z}`, { x, y, z, color });
      }

      build(parent = scene, castShadow = true, receiveShadow = true) {
        const geometry = new THREE.BoxGeometry(0.985, 0.985, 0.985);
        const material = new THREE.MeshLambertMaterial({ color: 0xffffff });
        const mesh = new THREE.InstancedMesh(geometry, material, this.voxels.size);

        const matrix = new THREE.Matrix4();
        const color = new THREE.Color();
        let i = 0;

        for (const v of this.voxels.values()) {
          matrix.makeTranslation(v.x + 0.5, v.y + 0.5, v.z + 0.5);
          mesh.setMatrixAt(i, matrix);
          color.set(v.color);
          mesh.setColorAt(i, color);
          i++;
        }

        mesh.instanceMatrix.needsUpdate = true;
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
        mesh.castShadow = castShadow;
        mesh.receiveShadow = receiveShadow;
        parent.add(mesh);
        return mesh;
      }
    }

    function hash3(x, y, z) {
      const n = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453123;
      return n - Math.floor(n);
    }

    function pick(colors, x, y, z) {
      return colors[Math.floor(hash3(x, y, z) * colors.length)];
    }

    function addRod(parent, a, b, radius = 0.06, color = 0x4a3320) {
      const va = new THREE.Vector3(...a);
      const vb = new THREE.Vector3(...b);
      const dir = vb.clone().sub(va);
      const len = dir.length();
      const geo = new THREE.CylinderGeometry(radius, radius, len, 6);
      const mat = new THREE.MeshLambertMaterial({ color });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.copy(va).add(vb).multiplyScalar(0.5);
      mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
      mesh.castShadow = true;
      parent.add(mesh);
      return mesh;
    }

    function addCrate(builder, x, y, z, w = 2, h = 2, d = 2, color = 0xc38d4e) {
      for (let dx = 0; dx < w; dx++) {
        for (let dy = 0; dy < h; dy++) {
          for (let dz = 0; dz < d; dz++) {
            const edge = dx === 0 || dx === w - 1 || dy === 0 || dy === h - 1 || dz === 0 || dz === d - 1;
            builder.add(x + dx, y + dy, z + dz, edge ? 0x9d6a36 : color);
          }
        }
      }
    }

    function addBarrel(builder, x, y, z) {
      const wood = 0x8a5530;
      const band = 0x574034;
      for (let dx = 0; dx < 2; dx++) {
        for (let dz = 0; dz < 2; dz++) {
          builder.add(x + dx, y, z + dz, band);
          builder.add(x + dx, y + 1, z + dz, wood);
          builder.add(x + dx, y + 2, z + dz, band);
        }
      }
    }

    function addBuilding(builder, x0, x1, z0, z1, y0, h, wallColors, roofColors, trim, doorX) {
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          if (x === x0 || x === x1 || z === z0 || z === z1) {
            for (let y = y0; y < y0 + h; y++) {
              builder.add(x, y, z, pick(wallColors, x, y, z));
            }
          }
        }
      }

      for (let x = x0 + 2; x <= x1 - 2; x += 3) {
        if (Math.abs(x - doorX) <= 1) continue;
        for (const z of [z0, z1]) {
          builder.add(x, y0 + 3, z, 0x9ad8f5);
          builder.add(x, y0 + 4, z, 0x9ad8f5);
          builder.add(x - 1, y0 + 3, z, trim);
          builder.add(x + 1, y0 + 3, z, trim);
          builder.add(x - 1, y0 + 4, z, trim);
          builder.add(x + 1, y0 + 4, z, trim);
        }
      }

      for (let y = y0; y <= y0 + 2; y++) {
        builder.add(doorX, y, z0, 0x4a3020);
      }
      builder.add(doorX, y0 + 2, z0, trim);

      for (let x = x0; x <= x1; x++) {
        builder.add(x, y0 + h - 1, z0, trim);
        builder.add(x, y0 + h - 1, z1, trim);
      }

      const midZ = Math.round((z0 + z1) / 2);
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          const dist = Math.abs(z - midZ);
          const dy = Math.max(0, 2 - Math.floor(dist / 2));
          builder.add(x, y0 + h + dy, z, pick(roofColors, x, dy, z));
        }
      }
    }

    function halfWidth(x) {
      if (x <= -10) return 3;
      if (x <= 6) return 4;
      if (x <= 8) return 3;
      if (x <= 10) return 2;
      if (x <= 11) return 1;
      return 0;
    }

    function addSquareSail(builder, mastX, topY, rows, halfW, bulge) {
      for (let r = 0; r < rows; r++) {
        const y = topY - 1 - r;
        const taper = Math.max(1, halfW - Math.floor(r / 4));
        for (let z = -taper; z <= taper; z++) {
          const profile = Math.cos((z / Math.max(1, taper)) * Math.PI / 2);
          const billow = Math.round(
            bulge * Math.sin(Math.PI * (r + 0.5) / rows) * Math.max(0.35, profile)
          );
          const x = mastX + billow;

          const shade = Math.abs(z) === taper ? 0xe3dccd : (r % 3 === 0 ? 0xffffff : 0xf5f1e6);
          builder.add(x, y, z, shade);

          if (billow > 0 && Math.abs(z) < taper - 1) {
            builder.add(x - 1, y, z, 0xe8e3d4);
          }
        }
      }
    }

    function addTree(builder, x, z, baseY) {
      for (let y = baseY; y <= baseY + 2; y++) builder.add(x, y, z, 0x6b4429);
      for (let dx = -1; dx <= 1; dx++) {
        for (let dz = -1; dz <= 1; dz++) {
          if (Math.abs(dx) + Math.abs(dz) <= 2) {
            builder.add(x + dx, baseY + 3, z + dz, pick([0x2d7c46, 0x389154, 0x256839], x + dx, baseY, z + dz));
          }
        }
      }
      builder.add(x, baseY + 4, z, 0x389154);
    }

    function addGull(builder, x, y, z) {
      builder.add(x, y, z, 0xffffff);
      builder.add(x, y, z - 1, 0xffffff);
      builder.add(x, y, z + 1, 0xffffff);
      builder.add(x + 1, y, z, 0xe8f4ff);
      builder.add(x, y + 1, z, 0xffffff);
    }

    // ---------- Water ----------
    const water = new VoxelBuilder();
    const waterColors = [0x1977b8, 0x1d84c6, 0x238fd0, 0x2a9ad8, 0x166eab];
    const foamColors = [0xeef8ff, 0xd9f2ff, 0xbfe9ff];

    for (let x = -40; x < 40; x++) {
      for (let z = -28; z < 14; z++) {
        water.add(x, -1, z, pick(waterColors, x, -1, z));
      }
    }

    // Foam around the moored sailing ship
    for (let ix = -12; ix <= 12; ix++) {
      const w = halfWidth(ix);
      const wx = -5 + ix;
      for (const side of [-1, 1]) {
        const wz = 2 + side * (w + 1);
        if (hash3(wx, 0, wz) > 0.28) {
          water.add(wx, 0, wz, pick(foamColors, wx, 0, wz));
        }
      }
    }
    for (let x = 7; x <= 11; x++) {
      for (let z = -2; z <= 6; z++) {
        if (hash3(x, 0, z) > 0.62) water.add(x, 0, z, pick(foamColors, x, 0, z));
      }
    }

    // Foam around pier pilings and quay edge
    for (let x = -24; x <= 18; x += 4) {
      water.add(x, 0, 7, 0xd9f2ff);
      if (hash3(x, 0, 7) > 0.5) water.add(x + 1, 0, 7, 0xeef8ff);
    }
    for (let x = -38; x <= 38; x++) {
      if (hash3(x, 0, 13) > 0.55) water.add(x, 0, 13, pick(foamColors, x, 0, 13));
    }

    // Foam around small rowboat
    for (let x = 12; x <= 22; x++) {
      for (let z = -15; z <= -9; z++) {
        const dx = Math.abs(x - 17);
        const dz = Math.abs(z + 12);
        if ((dx === 5 || dz === 3) && hash3(x, 0, z) > 0.35) {
          water.add(x, 0, z, pick(foamColors, x, 0, z));
        }
      }
    }

    water.build(scene, false, true);

    // ---------- Harbor land, quay, pier, buildings ----------
    const harbor = new VoxelBuilder();
    const stoneColors = [0x88949d, 0x9aa5ad, 0x77848f, 0xa9b2b8];
    const darkStoneColors = [0x66727c, 0x75828c, 0x59656f];
    const plankColors = [0x9a6a3d, 0xaa7647, 0x8d5f36, 0xb27d4c];

    // Stone quay
    for (let x = -40; x < 40; x++) {
      for (let z = 14; z < 26; z++) {
        for (let y = -1; y <= 1; y++) {
          harbor.add(x, y, z, y < 1 ? pick(darkStoneColors, x, y, z) : pick(stoneColors, x, y, z));
        }
      }
      harbor.add(x, 1, 14, 0x59656f);
    }

    // Grassy hills behind the quay
    for (let x = -40; x < 40; x++) {
      for (let z = 26; z < 36; z++) {
        const height = 1 + Math.floor(hash3(x, 0, z) * 3);
        for (let y = 0; y <= height; y++) {
          harbor.add(x, y, z, y === height ? pick([0x3c8d52, 0x48a05d, 0x327b47], x, y, z) : 0x6f6a57);
        }
      }
    }
    for (const [tx, tz] of [[-35, 29], [-27, 31], [-18, 28], [-4, 32], [10, 29], [24, 31], [34, 28]]) {
      const height = 1 + Math.floor(hash3(tx, 0, tz) * 3);
      addTree(harbor, tx, tz, height + 1);
    }

    // Left breakwater and lighthouse base
    for (let x = -40; x < -29; x++) {
      for (let z = -12; z < 14; z++) {
        for (let y = -1; y <= 1; y++) {
          harbor.add(x, y, z, y === 1 ? pick(stoneColors, x, y, z) : pick(darkStoneColors, x, y, z));
        }
      }
    }
    for (let x = -36; x <= -30; x++) {
      for (let z = 7; z <= 12; z++) {
        if (hash3(x, 2, z) > 0.55) harbor.add(x, 2, z, pick(stoneColors, x, 2, z));
      }
    }

    // Wooden pier extending into the harbor
    for (let x = -24; x <= 18; x++) {
      for (let z = 8; z <= 13; z++) {
        harbor.add(x, 1, z, z === 8 ? 0x7c512f : pick(plankColors, x, 1, z));
      }
    }
    for (let x = -24; x <= 18; x += 4) {
      for (let y = -1; y <= 0; y++) {
        harbor.add(x, y, 8, 0x5c3b24);
        harbor.add(x, y, 13, 0x5c3b24);
      }
    }

    // Pier bollards
    for (const x of [-15, -5, 3, 12]) {
      harbor.add(x, 2, 8, 0x3d4650);
      harbor.add(x, 3, 8, 0x596673);
    }

    // Pier cargo and tools
    addCrate(harbor, -22, 2, 10, 2, 2, 2);
    addCrate(harbor, -20, 2, 11, 2, 2, 2);
    addBarrel(harbor, 14, 2, 10);
    addBarrel(harbor, 16, 2, 10);
    addCrate(harbor, 8, 2, 11, 2, 2, 2);

    // Little handcart
    for (let x = 7; x <= 10; x++) harbor.add(x, 2, 11, 0x8b5a34);
    harbor.add(7, 3, 11, 0x6b4429);
    harbor.add(10, 3, 11, 0x6b4429);
    harbor.add(7, 1, 10, 0x333333);
    harbor.add(10, 1, 10, 0x333333);

    // Waterfront warehouses
    addBuilding(
      harbor, -25, -12, 17, 24, 2, 6,
      [0xb85a48, 0xa84d3c, 0xc66a56],
      [0x526776, 0x61798a],
      0x44362f,
      -19
    );
    addBuilding(
      harbor, 4, 18, 18, 24, 2, 5,
      [0xc49a67, 0xb98c59, 0xd0a875],
      [0x48606d, 0x587280],
      0x4d3c2f,
      11
    );
    addBuilding(
      harbor, -8, 0, 19, 24, 2, 5,
      [0xf0e5cf, 0xe7dbc2, 0xf5ebd6],
      [0x3f6ea1, 0x4f7eb0],
      0x334b62,
      -4
    );

    // Harbor master flag
    for (let y = 7; y <= 12; y++) harbor.add(0, y, 24, 0x4b3320);
    for (let x = 1; x <= 3; x++) {
      harbor.add(x, 11, 24, 0x2a6fb5);
      harbor.add(x, 12, 24, 0xf4d35e);
    }

    // Quay crates and barrels
    addCrate(harbor, -23, 2, 15, 3, 2, 2);
    addCrate(harbor, 20, 2, 16, 2, 3, 2);
    addBarrel(harbor, 2, 2, 15);
    addBarrel(harbor, 4, 2, 15);

    // Lighthouse
    const lx = -32;
    const lz = 10;
    for (let y = 2; y <= 15; y++) {
      const stripe = (y >= 5 && y <= 6) || (y >= 9 && y <= 10) || (y >= 13 && y <= 14);
      for (let dx = -2; dx <= 2; dx++) {
        for (let dz = -2; dz <= 2; dz++) {
          if (dx * dx + dz * dz <= 4) {
            harbor.add(lx + dx, y, lz + dz, stripe ? 0xd94a43 : 0xf5f2e8);
          }
        }
      }
    }
    harbor.add(lx, 8, lz - 2, 0x24384a);
    harbor.add(lx, 12, lz - 2, 0x24384a);

    for (let dx = -2; dx <= 2; dx++) {
      for (let dz = -2; dz <= 2; dz++) {
        if (Math.abs(dx) === 2 || Math.abs(dz) === 2) {
          harbor.add(lx + dx, 16, lz + dz, 0x394653);
        }
      }
    }
    for (let y = 17; y <= 19; y++) {
      for (let dx = -1; dx <= 1; dx++) {
        for (let dz = -1; dz <= 1; dz++) {
          harbor.add(lx + dx, y, lz + dz, 0xffe08a);
        }
      }
    }
    for (let dx = -1; dx <= 1; dx++) {
      for (let dz = -1; dz <= 1; dz++) harbor.add(lx + dx, 20, lz + dz, 0xd94a43);
    }
    harbor.add(lx, 21, lz, 0xd94a43);

    const beacon = new THREE.PointLight(0xffe08a, 2.0, 32);
    beacon.position.set(lx + 0.5, 18.5, lz + 0.5);
    scene.add(beacon);

    // Harbor crane
    for (let y = 2; y <= 3; y++) {
      for (let x = 19; x <= 21; x++) {
        for (let z = 13; z <= 15; z++) {
          harbor.add(x, y, z, 0x66727c);
        }
      }
    }
    for (let y = 4; y <= 13; y++) {
      harbor.add(20, y, 14, 0x394653);
      harbor.add(21, y, 14, 0x4a5867);
    }
    for (let y = 12; y <= 13; y++) {
      harbor.add(22, y, 14, 0x66727c);
      harbor.add(23, y, 14, 0x66727c);
    }
    addCrate(harbor, 9, 6, 3, 3, 3, 3, 0xc38d4e);

    // Voxel clouds and seagulls
    for (let x = -35; x <= -24; x++) {
      for (let z = -20; z <= -14; z++) {
        if (hash3(x, 25, z) > 0.35) harbor.add(x, 25, z, 0xffffff);
        if (hash3(x, 26, z) > 0.55) harbor.add(x, 26, z, 0xf5fbff);
      }
    }
    for (let x = 8; x <= 22; x++) {
      for (let z = 12; z <= 18; z++) {
        if (hash3(x, 27, z) > 0.45) harbor.add(x, 27, z, 0xffffff);
        if (hash3(x, 28, z) > 0.65) harbor.add(x, 28, z, 0xf5fbff);
      }
    }
    addGull(harbor, 10, 15, -16);
    addGull(harbor, -22, 18, -10);
    addGull(harbor, 22, 17, 5);

    harbor.build(scene, true, true);

    // ---------- Static rods: crane, mooring lines, gangway ----------
    addRod(scene, [20.5, 13.5, 14.5], [10.5, 16.5, 4.5], 0.25, 0x394653);
    addRod(scene, [20.5, 10.5, 14.5], [15.5, 14.5, 9.5], 0.10, 0x394653);
    addRod(scene, [10.5, 16.5, 4.5], [10.5, 9.5, 4.5], 0.05, 0x3a2d20);

    // Mooring ropes from ship side to pier bollards
    addRod(scene, [-15, 4.2, 6], [-15, 3.8, 8], 0.055, 0x5c4026);
    addRod(scene, [-5, 4.2, 6], [-5, 3.8, 8], 0.055, 0x5c4026);
    addRod(scene, [3, 4.2, 5], [3, 3.8, 8], 0.055, 0x5c4026);

    // Gangway from ship deck to pier
    addRod(scene, [1, 4.2, 6], [1, 2.2, 8], 0.38, 0xa06c3d);
    addRod(scene, [0.5, 4.7, 6], [0.5, 2.7, 8], 0.05, 0x4a3320);
    addRod(scene, [1.5, 4.7, 6], [1.5, 2.7, 8], 0.05, 0x4a3320);

    // ---------- Sailing ship ----------
    const ship = new THREE.Group();
    ship.position.set(-5, 0, 2);
    scene.add(ship);

    const sb = new VoxelBuilder();
    const deckColors = [0xb88452, 0xc5925d, 0xa97645, 0xcd9b67];

    // Hull
    for (let ix = -12; ix <= 12; ix++) {
      const wTop = halfWidth(ix);
      const wLow = Math.max(0, wTop - 1);

      for (let iy = 0; iy <= 3; iy++) {
        const w = iy < 2 ? wLow : wTop;
        for (let iz = -w; iz <= w; iz++) {
          const edge = iz === -w || iz === w || ix === -12 || ix === 12 || iy === 0;

          if (iy === 3) {
            sb.add(ix, iy, iz, edge ? 0x5b3a24 : pick(deckColors, ix, iy, iz));
          } else if (edge || iy === 0) {
            let col;
            if (iy === 0) col = 0x24384a;
            else if (iy === 1) col = 0x2c526e;
            else col = 0xf2e7d0;
            sb.add(ix, iy, iz, col);
          }
        }
      }
    }

    // Gunwale and rail posts
    for (let ix = -12; ix <= 12; ix++) {
      const w = halfWidth(ix);
      if (w > 0) {
        sb.add(ix, 4, -w, 0x4b2e1a);
        sb.add(ix, 4, w, 0x4b2e1a);
        if (ix % 3 === 0) {
          sb.add(ix, 5, -w, 0x6b4429);
          sb.add(ix, 5, w, 0x6b4429);
        }
      }
    }
    sb.add(12, 4, 0, 0x4b2e1a);

    // Bowsprit
    sb.add(13, 4, 0, 0x6b4429);
    sb.add(14, 4, 0, 0x6b4429);
    sb.add(15, 5, 0, 0x6b4429);
    sb.add(16, 5, 0, 0x6b4429);
    sb.add(17, 6, 0, 0x6b4429);
    sb.add(13, 3, 0, 0xf1c65d);

    // Stern cabin
    for (let x = -11; x <= -7; x++) {
      for (let z = -3; z <= 3; z++) {
        if (x === -11 || x === -7 || z === -3 || z === 3) {
          for (let y = 4; y <= 6; y++) sb.add(x, y, z, 0x70472b);
        }
      }
    }
    for (let x = -11; x <= -7; x++) {
      for (let z = -3; z <= 3; z++) sb.add(x, 7, z, 0x3d5264);
    }
    sb.add(-10, 5, -3, 0x9ad8f5);
    sb.add(-8, 5, -3, 0x9ad8f5);
    sb.add(-10, 5, 3, 0x9ad8f5);
    sb.add(-8, 5, 3, 0x9ad8f5);
    sb.add(-9, 4, 3, 0x3a2418);
    sb.add(-9, 5, 3, 0x3a2418);

    // Deck cargo, hatch, barrels
    for (let x = -3; x <= 1; x++) {
      for (let z = -2; z <= 2; z++) {
        sb.add(x, 4, z, x === -3 || x === 1 || z === -2 || z === 2 ? 0x5b3a24 : 0x8b5a34);
      }
    }
    addCrate(sb, -2, 5, -1, 2, 2, 2);
    addBarrel(sb, 2, 4, -2);
    addBarrel(sb, 2, 4, 1);

    // Sails first, then masts/yards override center lines
    addSquareSail(sb, 0, 16, 6, 6, 2);
    addSquareSail(sb, 0, 21, 4, 4, 1);
    addSquareSail(sb, 7, 14, 5, 4, 2);
    addSquareSail(sb, 7, 17, 3, 3, 1);
    addSquareSail(sb, -8, 13, 4, 3, 1);

    // Masts
    for (let y = 4; y <= 21; y++) sb.add(0, y, 0, 0x6b4429);
    for (let y = 4; y <= 17; y++) sb.add(7, y, 0, 0x6b4429);
    for (let y = 4; y <= 14; y++) sb.add(-8, y, 0, 0x6b4429);

    // Yards
    for (let z = -6; z <= 6; z++) sb.add(0, 16, z, 0x5b3a24);
    for (let z = -4; z <= 4; z++) sb.add(0, 21, z, 0x5b3a24);
    for (let z = -5; z <= 5; z++) sb.add(7, 14, z, 0x5b3a24);
    for (let z = -3; z <= 3; z++) sb.add(7, 17, z, 0x5b3a24);
    for (let z = -4; z <= 4; z++) sb.add(-8, 13, z, 0x5b3a24);

    // Stern flag
    for (let y = 7; y <= 12; y++) sb.add(-11, y, 0, 0x4b3320);
    for (let x = -10; x <= -8; x++) {
      sb.add(x, 11, 0, 0xd94a43);
      sb.add(x, 12, 0, 0xf4d35e);
    }

    sb.build(ship, true, true);

    // Ship rigging
    const rope = 0x4a3320;
    addRod(ship, [0.5, 21.5, 0.5], [12.5, 4.5, 0.5], 0.045, rope);
    addRod(ship, [0.5, 21.5, 0.5], [-12.5, 4.5, 0.5], 0.045, rope);
    addRod(ship, [7.5, 17.5, 0.5], [17.5, 6.5, 0.5], 0.045, rope);
    addRod(ship, [7.5, 17.5, 0.5], [-11.5, 4.5, 0.5], 0.04, rope);
    addRod(ship, [-8.5, 14.5, 0.5], [-12.5, 4.5, 0.5], 0.04, rope);
    addRod(ship, [0.5, 16.5, 6.5], [4.5, 4.5, 4.5], 0.035, rope);
    addRod(ship, [0.5, 16.5, -5.5], [-4.5, 4.5, -4.5], 0.035, rope);
    addRod(ship, [7.5, 14.5, 5.5], [10.5, 4.5, 3.5], 0.035, rope);
    addRod(ship, [7.5, 14.5, -4.5], [3.5, 4.5, -4.5], 0.035, rope);

    // ---------- Small rowboat ----------
    const boat = new THREE.Group();
    boat.position.set(17, 0, -12);
    scene.add(boat);

    const bb = new VoxelBuilder();
    for (let x = -4; x <= 4; x++) {
      const w = x === 4 ? 0 : (x === 3 ? 1 : 2);
      for (let y = 0; y <= 2; y++) {
        const ww = y === 0 ? Math.max(0, w - 1) : w;
        for (let z = -ww; z <= ww; z++) {
          const edge = z === -ww || z === ww || x === -4 || x === 4 || y === 0;
          if (edge || y === 2) {
            bb.add(x, y, z, y === 1 ? 0xf2e7d0 : 0xb94b3c);
          }
        }
      }
    }
    bb.add(-2, 2, -1, 0x8b5a34);
    bb.add(-2, 2, 1, 0x8b5a34);
    bb.add(0, 2, 0, 0x8b5a34);
    bb.build(boat, true, true);

    addRod(boat, [-1, 2.5, -2], [-1, 2.5, 2], 0.05, 0xa06c3d);
    addRod(boat, [1, 2.5, -2], [1, 2.5, 2], 0.05, 0xa06c3d);

    // ---------- Animation ----------
    function animate(time = 0) {
      const t = time * 0.001;
      boat.position.y = Math.sin(t * 1.7) * 0.08;
      boat.rotation.z = Math.sin(t * 1.3) * 0.035;
      controls.update();
      renderer.render(scene, camera);
      requestAnimationFrame(animate);
    }

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  </script>
</body>
</html>
```