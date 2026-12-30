Paste this into a single file like `voxel-harbor.html` and open it in Chrome. It uses Three.js from a CDN, so you need internet access.

```html
<!doctype html>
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
      background: #bfe8ff;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    canvas { display: block; }
    #hud {
      position: fixed;
      top: 14px;
      left: 14px;
      z-index: 10;
      pointer-events: none;
      color: #17313d;
      background: rgba(255, 255, 255, 0.72);
      border: 1px solid rgba(255, 255, 255, 0.85);
      border-radius: 12px;
      padding: 12px 14px;
      box-shadow: 0 8px 24px rgba(20, 60, 80, 0.15);
      backdrop-filter: blur(6px);
    }
    #hud h1 {
      margin: 0 0 5px;
      font-size: 17px;
      letter-spacing: 0.2px;
    }
    #hud p {
      margin: 0;
      font-size: 12px;
      opacity: 0.85;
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
    <p>Drag to orbit · Scroll to zoom · Right-drag to pan</p>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    // ---------------------------------------------------------------------
    // Basic scene
    // ---------------------------------------------------------------------
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xbfe8ff);
    scene.fog = new THREE.Fog(0xbfe8ff, 80, 190);

    const camera = new THREE.PerspectiveCamera(
      45,
      window.innerWidth / window.innerHeight,
      0.1,
      400
    );
    camera.position.set(56, 39, 62);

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
    controls.target.set(0, 9, -5);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.minDistance = 24;
    controls.maxDistance = 150;
    controls.maxPolarAngle = Math.PI / 2 - 0.04;
    controls.update();

    scene.add(new THREE.HemisphereLight(0xdff5ff, 0x4a6d78, 1.15));

    const sun = new THREE.DirectionalLight(0xfff0d2, 2.1);
    sun.position.set(45, 70, 35);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -65;
    sun.shadow.camera.right = 65;
    sun.shadow.camera.top = 65;
    sun.shadow.camera.bottom = -65;
    sun.shadow.camera.near = 10;
    sun.shadow.camera.far = 180;
    sun.shadow.bias = -0.0004;
    sun.shadow.camera.updateProjectionMatrix();
    scene.add(sun);

    const fill = new THREE.DirectionalLight(0xa8d7ff, 0.45);
    fill.position.set(-40, 30, -20);
    scene.add(fill);

    // Distant ocean floor plane under the voxel water tiles.
    const oceanPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(300, 300),
      new THREE.MeshStandardMaterial({ color: 0x135f7b, roughness: 0.95 })
    );
    oceanPlane.rotation.x = -Math.PI / 2;
    oceanPlane.position.y = -0.52;
    oceanPlane.receiveShadow = true;
    scene.add(oceanPlane);

    // ---------------------------------------------------------------------
    // Deterministic random + voxel builder
    // ---------------------------------------------------------------------
    let seed = 1032602432;
    function rand() {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 4294967296;
    }
    function pick(arr) {
      return arr[Math.floor(rand() * arr.length)];
    }

    class VoxelBuilder {
      constructor() {
        this.cells = new Map();
      }

      add(x, y, z, color) {
        x = Math.round(x);
        y = Math.round(y);
        z = Math.round(z);
        this.cells.set(`${x},${y},${z}`, color);
      }

      box(x0, y0, z0, x1, y1, z1, color) {
        for (let x = x0; x <= x1; x++) {
          for (let y = y0; y <= y1; y++) {
            for (let z = z0; z <= z1; z++) {
              this.add(x, y, z, color);
            }
          }
        }
      }

      build(castShadow = true, receiveShadow = true) {
        const count = this.cells.size;
        if (count === 0) return null;

        const geo = new THREE.BoxGeometry(0.985, 0.985, 0.985);
        const mat = new THREE.MeshStandardMaterial({
          color: 0xffffff,
          roughness: 0.86,
          metalness: 0.02,
          flatShading: true
        });

        const mesh = new THREE.InstancedMesh(geo, mat, count);
        mesh.castShadow = castShadow;
        mesh.receiveShadow = receiveShadow;
        mesh.frustumCulled = false;

        const dummy = new THREE.Object3D();
        const color = new THREE.Color();
        let i = 0;

        for (const [key, col] of this.cells) {
          const [x, y, z] = key.split(',').map(Number);
          dummy.position.set(x, y, z);
          dummy.updateMatrix();
          mesh.setMatrixAt(i, dummy.matrix);

          color.set(col);
          mesh.setColorAt(i, color);
          i++;
        }

        mesh.instanceMatrix.needsUpdate = true;
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
        return mesh;
      }
    }

    function addVoxelLine(builder, a, b, color) {
      const steps = Math.max(
        Math.abs(b[0] - a[0]),
        Math.abs(b[1] - a[1]),
        Math.abs(b[2] - a[2])
      );
      for (let i = 0; i <= steps; i++) {
        const t = steps === 0 ? 0 : i / steps;
        builder.add(
          a[0] + (b[0] - a[0]) * t,
          a[1] + (b[1] - a[1]) * t,
          a[2] + (b[2] - a[2]) * t,
          color
        );
      }
    }

    const water = new VoxelBuilder();
    const harbor = new VoxelBuilder();
    const ship = new VoxelBuilder();
    const sky = new VoxelBuilder();

    // Ship hull half-width by longitudinal coordinate x and height y.
    function hullHalf(x, y) {
      const maxHalf = 5;
      let shape;
      if (x >= 0) {
        shape = Math.sqrt(Math.max(0, 1 - Math.pow(x / 18.5, 2)));
      } else {
        shape = 0.62 + 0.38 * Math.min(1, (x + 18) / 8);
      }
      const heightFactor = 0.55 + 0.45 * (y - 1) / 5;
      return Math.max(0, Math.floor(maxHalf * shape * heightFactor + 0.35));
    }

    // ---------------------------------------------------------------------
    // Voxel water + foam
    // ---------------------------------------------------------------------
    const WATER_COLORS = [
      '#176b8a', '#1d7798', '#2183a3', '#288fad',
      '#309ab8', '#36a4bf', '#1f7d9e'
    ];
    const FOAM_COLORS = ['#c6f2f4', '#9fe1e8', '#7fd3e1', '#e7fbfc'];

    for (let x = -52; x <= 52; x++) {
      for (let z = -36; z <= 36; z++) {
        water.add(x, 0, z, pick(WATER_COLORS));
      }
    }

    // Foam around the ship's waterline.
    for (let x = -18; x <= 18; x++) {
      const hw = hullHalf(x, 6);
      water.add(x, 0, -hw - 1, pick(FOAM_COLORS));
      water.add(x, 0, hw + 1, pick(FOAM_COLORS));
      if (rand() < 0.45) water.add(x, 0, -hw - 2, pick(FOAM_COLORS));
      if (rand() < 0.45) water.add(x, 0, hw + 2, pick(FOAM_COLORS));
    }

    // Foam along quay wall and pier tips.
    for (let x = -42; x <= 42; x++) {
      if (rand() < 0.45) water.add(x, 0, -19, pick(FOAM_COLORS));
    }
    for (const px of [-16, -11, -6, 8, 13, 18]) {
      water.add(px, 0, -10, pick(FOAM_COLORS));
      if (rand() < 0.5) water.add(px + 1, 0, -10, pick(FOAM_COLORS));
    }

    // Foam around small rowboat.
    for (let x = -35; x <= -25; x++) {
      const hw = Math.max(0, Math.round(2 * (1 - Math.abs(x + 30) / 5)));
      water.add(x, 0, 15 + hw + 1, pick(FOAM_COLORS));
      water.add(x, 0, 15 - hw - 1, pick(FOAM_COLORS));
    }

    // ---------------------------------------------------------------------
    // Stone quay
    // ---------------------------------------------------------------------
    for (let x = -42; x <= 42; x++) {
      for (let z = -28; z <= -20; z++) {
        for (let y = 1; y <= 4; y++) {
          let c;
          if (y === 4) {
            c = pick(['#b8b6ab', '#c4c2b7', '#aba99f']);
          } else if (z === -20) {
            c = pick(['#777d80', '#868b8d', '#6c7377']);
          } else {
            c = pick(['#8e9496', '#9aa0a2', '#83898b']);
          }
          if ((x + y) % 9 === 0 && y < 4) c = '#6e7477';
          harbor.add(x, y, z, c);
        }
      }
    }

    // Wooden fenders along quay front.
    for (let x = -40; x <= 40; x += 8) {
      for (let y = 1; y <= 4; y++) {
        harbor.add(x, y, -19, '#3e332c');
      }
    }

    // ---------------------------------------------------------------------
    // Timber piers
    // ---------------------------------------------------------------------
    function addPier(x0, x1, z0, z1) {
      // Pilings.
      for (let z = z0; z <= z1; z += 5) {
        for (let y = 0; y <= 3; y++) {
          harbor.add(x0, y, z, '#4c3324');
          harbor.add(x1, y, z, '#4c3324');
        }
      }

      // Side beams.
      for (let x = x0; x <= x1; x += 4) {
        harbor.add(x, 3, z0, '#4c3324');
        harbor.add(x, 3, z1, '#4c3324');
      }

      // Planks.
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          let c = z % 2 === 0 ? '#a97645' : '#be8b54';
          if (rand() < 0.15) c = '#d0a16b';
          harbor.add(x, 4, z, c);
        }
      }

      // Bollards.
      for (const x of [x0, x1]) {
        harbor.add(x, 5, z1, '#333333');
        harbor.add(x, 6, z1, '#444444');
      }
      const mid = Math.round((x0 + x1) / 2);
      harbor.add(mid, 5, z1, '#333333');
      harbor.add(mid, 6, z1, '#444444');
    }

    addPier(-16, -6, -20, -9);
    addPier(8, 18, -20, -9);

    // Stepped gangplank from pier to ship deck.
    for (let z = -9; z <= -5; z++) {
      const y = 4 + Math.floor((z + 9) / 2);
      for (let x = -12; x <= -10; x++) {
        harbor.add(x, y, z, z % 2 === 0 ? '#c9965b' : '#b5814e');
      }
    }

    // ---------------------------------------------------------------------
    // Harbor buildings
    // ---------------------------------------------------------------------
    function addPitchedBuilding(x0, x1, z0, z1, y0, y1, wallColors, roofColors) {
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          for (let y = y0; y <= y1; y++) {
            harbor.add(x, y, z, pick(wallColors));
          }
        }
      }

      const zc = Math.round((z0 + z1) / 2);
      const maxHalf = Math.ceil((z1 - z0) / 2);

      for (let y = y1 + 1; y <= y1 + maxHalf + 1; y++) {
        const half = maxHalf - (y - (y1 + 1));
        for (let x = x0 - 1; x <= x1 + 1; x++) {
          for (let z = zc - half; z <= zc + half; z++) {
            harbor.add(x, y, z, pick(roofColors));
          }
        }
      }
    }

    // Red brick warehouse.
    addPitchedBuilding(
      -38, -26, -27, -21, 5, 12,
      ['#9e4a3d', '#a85143', '#8f4137'],
      ['#3f4a56', '#485464', '#36414c']
    );

    harbor.box(-34, 15, -24, -34, 20, -24, '#8d3f35');
    harbor.add(-34, 20, -24, '#333333');

    for (const wx of [-36, -29]) {
      for (const wy of [8, 10]) {
        harbor.add(wx, wy, -21, '#24455d');
        harbor.add(wx + 1, wy, -21, '#24455d');
      }
    }
    for (let y = 5; y <= 8; y++) {
      harbor.add(-32, y, -21, '#4a2d22');
    }

    // Harbor office.
    addPitchedBuilding(
      22, 32, -27, -21, 5, 10,
      ['#d8d3c0', '#e3decb', '#cbc6b3'],
      ['#294a68', '#345a7b', '#23405a']
    );

    for (const wx of [24, 30]) {
      for (const wy of [7, 9]) {
        harbor.add(wx, wy, -21, '#315b74');
        harbor.add(wx + 1, wy, -21, '#315b74');
      }
    }
    harbor.add(27, 9, -21, '#315b74');
    for (let y = 5; y <= 7; y++) {
      harbor.add(27, y, -21, '#5b3a28');
    }

    // Office flagpole.
    for (let y = 14; y <= 20; y++) {
      harbor.add(22, y, -24, '#4c4c4c');
    }
    harbor.add(23, 19, -24, '#d6453d');
    harbor.add(24, 19, -24, '#f4f1e6');
    harbor.add(25, 19, -24, '#2f6fa5');
    harbor.add(23, 18, -24, '#f4f1e6');
    harbor.add(24, 18, -24, '#d6453d');

    // ---------------------------------------------------------------------
    // Lighthouse
    // ---------------------------------------------------------------------
    function addLighthouse(cx, cz, baseY) {
      for (let y = baseY; y <= baseY + 18; y++) {
        for (let dx = -2; dx <= 2; dx++) {
          for (let dz = -2; dz <= 2; dz++) {
            if (dx * dx + dz * dz <= 5) {
              let c;
              if (y < baseY + 3) {
                c = '#9a9c98';
              } else {
                c = Math.floor((y - (baseY + 3)) / 3) % 2 === 0
                  ? '#f1ede4'
                  : '#c94b42';
              }
              harbor.add(cx + dx, y, cz + dz, c);
            }
          }
        }
      }

      harbor.add(cx, 13, cz + 2, '#f0c76b');
      harbor.add(cx, 20, cz + 2, '#f0c76b');

      // Balcony.
      for (let dx = -3; dx <= 3; dx++) {
        for (let dz = -3; dz <= 3; dz++) {
          if (dx * dx + dz * dz <= 10) {
            harbor.add(cx + dx, 24, cz + dz, '#3e4448');
          }
        }
      }

      // Lantern room.
      for (let y = 25; y <= 27; y++) {
        for (let dx = -1; dx <= 1; dx++) {
          for (let dz = -1; dz <= 1; dz++) {
            const corner = Math.abs(dx) + Math.abs(dz) === 2;
            harbor.add(cx + dx, y, cz + dz, corner ? '#4b4440' : '#ffe08a');
          }
        }
      }

      // Roof.
      for (let dx = -2; dx <= 2; dx++) {
        for (let dz = -2; dz <= 2; dz++) {
          if (dx * dx + dz * dz <= 5) {
            harbor.add(cx + dx, 28, cz + dz, '#b23a35');
          }
        }
      }
      harbor.add(cx, 29, cz, '#333333');

      const glow = new THREE.PointLight(0xffd67a, 1.2, 26);
      glow.position.set(cx, 26, cz);
      scene.add(glow);
    }

    addLighthouse(38, -24, 5);

    // ---------------------------------------------------------------------
    // Harbor crane
    // ---------------------------------------------------------------------
    harbor.box(18, 5, -25, 21, 6, -22, '#454a4e');

    for (let y = 7; y <= 18; y++) {
      harbor.add(20, y, -23, '#596066');
      harbor.add(20, y, -22, '#596066');
    }

    harbor.box(17, 7, -25, 19, 9, -23, '#3c4a52');
    harbor.add(17, 8, -22, '#f0c76b');
    harbor.add(18, 8, -22, '#f0c76b');

    for (let z = -23; z <= -10; z++) {
      harbor.add(20, 18, z, '#596066');
      if (z % 3 === 0) harbor.add(19, 18, z, '#6c7377');
    }

    addVoxelLine(harbor, [20, 14, -23], [20, 18, -13], '#596066');

    for (let y = 13; y <= 17; y++) {
      harbor.add(20, y, -11, '#333333');
    }
    harbor.box(19, 10, -12, 21, 12, -10, '#c68c4b');
    harbor.add(20, 11, -10, '#9b6837');

    // ---------------------------------------------------------------------
    // Cargo, barrels, rowboat
    // ---------------------------------------------------------------------
    function addCrate(x, y, z, size, base, dark) {
      for (let dx = 0; dx < size; dx++) {
        for (let dy = 0; dy < size; dy++) {
          for (let dz = 0; dz < size; dz++) {
            const edge =
              dx === 0 || dx === size - 1 ||
              dy === 0 || dy === size - 1 ||
              dz === 0 || dz === size - 1;
            harbor.add(x + dx, y + dy, z + dz, edge ? dark : base);
          }
        }
      }
    }

    function addBarrel(x, y, z) {
      for (let dx = 0; dx <= 1; dx++) {
        for (let dz = 0; dz <= 1; dz++) {
          for (let dy = 0; dy <= 2; dy++) {
            harbor.add(x + dx, y + dy, z + dz, dy === 1 ? '#5b3422' : '#9a5a32');
          }
        }
      }
    }

    addCrate(10, 5, -16, 2, '#c68c4b', '#8e5f31');
    addCrate(12, 5, -16, 2, '#b77e42', '#80552b');
    addCrate(11, 7, -15, 2, '#d5a15c', '#936a3a');
    addBarrel(15, 5, -14);
    addBarrel(16, 5, -13);

    addCrate(-24, 5, -23, 2, '#c68c4b', '#8e5f31');
    addCrate(-22, 5, -23, 2, '#d5a15c', '#936a3a');
    addBarrel(-20, 5, -23);

    // Little rowboat in the foreground water.
    for (let x = -34; x <= -26; x++) {
      const hw = Math.max(0, Math.round(2 * (1 - Math.abs(x + 30) / 5)));
      for (let y = 1; y <= 2; y++) {
        for (let z = 15 - hw; z <= 15 + hw; z++) {
          const edge = Math.abs(z - 15) === hw;
          harbor.add(x, y, z, edge ? '#9b6138' : '#6e4329');
        }
      }
    }
    for (const sx of [-32, -28]) {
      for (let z = 14; z <= 16; z++) {
        harbor.add(sx, 3, z, '#c9965b');
      }
    }
    addVoxelLine(harbor, [-31, 3, 13], [-29, 3, 17], '#d8c69c');
    addVoxelLine(harbor, [-31, 3, 17], [-29, 3, 13], '#d8c69c');

    // ---------------------------------------------------------------------
    // Voxel clouds
    // ---------------------------------------------------------------------
    const CLOUD_COLORS = ['#ffffff', '#f4fbff', '#e8f4fa', '#eef8ff'];

    function addCloud(cx, cy, cz, s) {
      for (let dx = -s; dx <= s; dx++) {
        for (let dz = -1; dz <= 1; dz++) {
          if (Math.abs(dx) === s && Math.abs(dz) === 1 && rand() < 0.35) continue;
          sky.add(cx + dx, cy, cz + dz, pick(CLOUD_COLORS));
          if (Math.abs(dx) < s || (dx === 0 && dz === 0)) {
            sky.add(cx + dx, cy + 1, cz + dz, pick(CLOUD_COLORS));
          }
        }
      }
      for (const dx of [-Math.floor(s / 2), 0, Math.floor(s / 2)]) {
        sky.add(cx + dx, cy + 2, cz, pick(CLOUD_COLORS));
      }
    }

    addCloud(-36, 34, -26, 5);
    addCloud(34, 35, -34, 6);
    addCloud(15, 37, 28, 5);
    addCloud(-28, 32, 30, 4);
    addCloud(0, 40, -42, 6);

    // ---------------------------------------------------------------------
    // Build static meshes
    // ---------------------------------------------------------------------
    scene.add(water.build(false, true));
    scene.add(harbor.build(true, true));
    scene.add(sky.build(false, false));

    // ---------------------------------------------------------------------
    // Sailing ship
    // ---------------------------------------------------------------------
    function buildHull() {
      // Hull body.
      for (let x = -18; x <= 18; x++) {
        for (let y = 1; y <= 5; y++) {
          const hw = hullHalf(x, y);
          for (let z = -hw; z <= hw; z++) {
            const outer = Math.abs(z) === hw;
            let c;
            if (outer) {
              if (y === 3) c = '#e9dfc5';             // white waterline stripe
              else if (y <= 2) c = '#4a2d24';         // dark lower hull
              else c = '#7a3f2d';                     // warm upper hull
            } else {
              c = '#4b2c24';
            }
            ship.add(x, y, z, c);
          }
        }
      }

      // Deck.
      for (let x = -18; x <= 18; x++) {
        const hw = hullHalf(x, 6);
        for (let z = -hw; z <= hw; z++) {
          const c = Math.abs(z) === hw
            ? '#5a3225'
            : ((x + z) % 2 === 0 ? '#c9965b' : '#bd8a52');
          ship.add(x, 6, z, c);
        }
      }

      // Gunwales and rail posts.
      for (let x = -18; x <= 18; x++) {
        const hw = hullHalf(x, 6);
        if (hw > 0) {
          ship.add(x, 7, -hw, '#4c2b20');
          ship.add(x, 7, hw, '#4c2b20');
          if (x % 4 === 0) {
            ship.add(x, 8, -hw, '#4c2b20');
            ship.add(x, 8, hw, '#4c2b20');
          }
        }
      }
      for (let z = -3; z <= 3; z++) {
        ship.add(-18, 7, z, '#4c2b20');
      }

      // Portholes.
      for (let x = -14; x <= 14; x += 4) {
        const hw = hullHalf(x, 4);
        if (hw >= 3) {
          ship.add(x, 4, -hw, '#f1c66a');
          ship.add(x, 4, hw, '#f1c66a');
        }
      }

      // Stern cabin.
      ship.box(-17, 7, -3, -11, 10, 3, '#8b4b34');
      for (let x = -18; x <= -10; x++) {
        for (let z = -4; z <= 4; z++) {
          ship.add(x, 11, z, '#5a2e25');
        }
      }
      for (const wx of [-15, -13]) {
        for (const wy of [8, 9]) {
          ship.add(wx, wy, 3, '#f2cf80');
          ship.add(wx, wy, -3, '#f2cf80');
        }
      }
      for (let y = 7; y <= 9; y++) {
        ship.add(-11, y, 0, '#3e281d');
      }

      // Raised forecastle.
      for (let x = 12; x <= 17; x++) {
        const hw = hullHalf(x, 6);
        for (let z = -hw; z <= hw; z++) {
          ship.add(x, 7, z, '#a97444');
        }
        if (hw > 0) {
          ship.add(x, 8, -hw, '#4c2b20');
          ship.add(x, 8, hw, '#4c2b20');
        }
      }

      // Bowsprit.
      addVoxelLine(ship, [18, 7, 0], [26, 10, 0], '#5a3422');

      // Mooring cleats.
      const cleats = [
        [-15, -4],
        [-6, -5],
        [8, -4],
        [16, -2]
      ];
      for (const [cx, cz] of cleats) {
        ship.add(cx, 7, cz, '#2c2a28');
      }
    }

    function addSquareSail(mx, y0, y1, halfW, bulgeAmount = 1) {
      const SAIL = ['#fff0d1', '#f7e8c8', '#eadbc0', '#f4e5c7'];

      for (let y = y0; y <= y1; y++) {
        for (let z = -halfW; z <= halfW; z++) {
          // Scalloped bottom edge.
          if (y === y0 && Math.abs(z) >= halfW - 1) continue;

          const edge = Math.abs(z) / halfW;
          const bulge = Math.round(bulgeAmount * (1 - edge));
          let c = y % 4 === 0 ? '#eadbc0' : pick(SAIL);
          if (Math.abs(z) === halfW) c = '#dcc8a4';
          if (z % 4 === 0) c = '#f4e5c7';

          ship.add(mx + bulge, y, z, c);
        }
      }

      // Upper and lower yards.
      for (let z = -halfW - 1; z <= halfW + 1; z++) {
        ship.add(mx, y1 + 1, z, '#5c3a25');
      }
      for (let z = -halfW; z <= halfW; z++) {
        ship.add(mx, y0 - 1, z, '#6d472c');
      }
    }

    function buildSailsAndMasts() {
      // Main mast square sails.
      addSquareSail(0, 12, 18, 7, 1);
      addSquareSail(0, 20, 25, 5, 1);

      // Fore mast square sails.
      addSquareSail(11, 12, 17, 6, 1);
      addSquareSail(11, 19, 22, 4, 1);

      // Mizzen lateen sail.
      for (let y = 12; y <= 22; y++) {
        const t = (y - 12) / 10;
        const xStart = Math.round(-18 + 8 * t);
        const xEnd = -8;
        for (let x = xStart; x <= xEnd; x++) {
          const c = x === xStart ? '#dcc8a4' : (y % 3 === 0 ? '#eadbc0' : '#fff0d1');
          ship.add(x, y, 0, c);
        }
      }
      addVoxelLine(ship, [-18, 12, 0], [-9, 23, 0], '#5c3a25');

      // Jib sail.
      for (let y = 9; y <= 23; y++) {
        const t = (23 - y) / 14;
        const left = Math.round(11 + 7 * t);
        const right = Math.round(11 + 15 * t);
        for (let x = left; x <= right; x++) {
          const c = x === left || x === right ? '#dcc8a4' : '#fff0d1';
          ship.add(x, y, 0, c);
        }
      }

      // Masts.
      for (let y = 7; y <= 31; y++) ship.add(0, y, 0, '#4b2e1e');
      for (let y = 7; y <= 27; y++) ship.add(11, y, 0, '#4b2e1e');
      for (let y = 7; y <= 24; y++) ship.add(-9, y, 0, '#4b2e1e');

      // Pennant at main mast top.
      ship.add(1, 31, 0, '#d6453d');
      ship.add(2, 31, 0, '#f4f1e6');
      ship.add(3, 31, 0, '#d6453d');
      ship.add(4, 31, 0, '#f4f1e6');
      ship.add(1, 32, 0, '#f4f1e6');
      ship.add(2, 32, 0, '#d6453d');
      ship.add(1, 33, 0, '#d6453d');
    }

    buildHull();
    buildSailsAndMasts();

    const shipGroup = new THREE.Group();
    scene.add(shipGroup);
    shipGroup.add(ship.build(true, true));

    function addShipRigging(group) {
      const pairs = [];
      function seg(a, b) {
        pairs.push(new THREE.Vector3(...a), new THREE.Vector3(...b));
      }

      const masts = [
        { x: -9, h: 24 },
        { x: 0, h: 31 },
        { x: 11, h: 27 }
      ];

      for (const m of masts) {
        seg([m.x, m.h, 0], [m.x - 3, 7, -hullHalf(m.x - 3, 6)]);
        seg([m.x, m.h, 0], [m.x - 3, 7, hullHalf(m.x - 3, 6)]);
        seg([m.x, m.h, 0], [m.x + 3, 7, -hullHalf(m.x + 3, 6)]);
        seg([m.x, m.h, 0], [m.x + 3, 7, hullHalf(m.x + 3, 6)]);
      }

      seg([0, 31, 0], [-18, 8, 0]);
      seg([0, 31, 0], [11, 27, 0]);
      seg([11, 27, 0], [26, 10, 0]);
      seg([-9, 24, 0], [-18, 7, 0]);

      const geo = new THREE.BufferGeometry().setFromPoints(pairs);
      const mat = new THREE.LineBasicMaterial({
        color: 0x2e241b,
        transparent: true,
        opacity: 0.7
      });
      group.add(new THREE.LineSegments(geo, mat));
    }

    addShipRigging(shipGroup);

    // ---------------------------------------------------------------------
    // Mooring ropes, updated with ship bob
    // ---------------------------------------------------------------------
    const mooringDefs = [
      { bollard: new THREE.Vector3(-16, 6.5, -9), cleat: new THREE.Vector3(-15, 7.3, -4) },
      { bollard: new THREE.Vector3(-6, 6.5, -9),  cleat: new THREE.Vector3(-6, 7.3, -5) },
      { bollard: new THREE.Vector3(8, 6.5, -9),   cleat: new THREE.Vector3(8, 7.3, -4) },
      { bollard: new THREE.Vector3(18, 6.5, -9),  cleat: new THREE.Vector3(16, 7.3, -2) }
    ];

    const ropeMat = new THREE.LineBasicMaterial({ color: 0xd2b887 });
    const ropes = mooringDefs.map((def) => {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(5 * 3), 3));
      const line = new THREE.Line(geo, ropeMat);
      line.frustumCulled = false;
      scene.add(line);
      return { line, def };
    });

    function updateRopes() {
      const end = new THREE.Vector3();
      for (const { line, def } of ropes) {
        end.copy(def.cleat).applyMatrix4(shipGroup.matrixWorld);
        const pos = line.geometry.attributes.position;

        for (let i = 0; i < 5; i++) {
          const t = i / 4;
          const x = THREE.MathUtils.lerp(def.bollard.x, end.x, t);
          const y = THREE.MathUtils.lerp(def.bollard.y, end.y, t) - 0.32 * Math.sin(Math.PI * t);
          const z = THREE.MathUtils.lerp(def.bollard.z, end.z, t);
          pos.setXYZ(i, x, y, z);
        }

        pos.needsUpdate = true;
      }
    }

    // ---------------------------------------------------------------------
    // Resize + animation
    // ---------------------------------------------------------------------
    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    const clock = new THREE.Clock();

    function animate() {
      requestAnimationFrame(animate);

      const t = clock.getElapsedTime();
      shipGroup.position.y = Math.sin(t * 1.1) * 0.18;
      shipGroup.rotation.x = Math.sin(t * 0.9) * 0.014;
      shipGroup.rotation.z = Math.sin(t * 0.6) * 0.006;
      shipGroup.updateMatrixWorld(true);

      updateRopes();
      controls.update();
      renderer.render(scene, camera);
    }

    animate();
  </script>
</body>
</html>
```