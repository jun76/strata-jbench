Paste this into a single `harbor.html` file and open it in Chrome. It uses Three.js from a CDN, so you’ll need an internet connection.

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
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: #bfe3f2;
      font-family: system-ui, -apple-system, Segoe UI, sans-serif;
    }
    canvas { display: block; }
    #hud {
      position: fixed;
      top: 14px;
      left: 14px;
      z-index: 2;
      pointer-events: none;
      color: #eef8ff;
      background: rgba(9, 30, 46, 0.74);
      border: 1px solid rgba(255,255,255,0.18);
      border-radius: 12px;
      padding: 11px 15px;
      box-shadow: 0 8px 26px rgba(0,0,0,0.18);
      backdrop-filter: blur(6px);
    }
    #hud h1 {
      margin: 0 0 4px;
      font-size: 16px;
      font-weight: 700;
      letter-spacing: 0.02em;
    }
    #hud p {
      margin: 0;
      font-size: 12px;
      opacity: 0.88;
    }
  </style>
</head>
<body>
  <div id="hud">
    <h1>Voxel Harbor — Sailing Ship Calling at Port</h1>
    <p>Drag to orbit · Scroll to zoom · Right-drag to pan</p>
  </div>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
  <script>
  (() => {
    'use strict';

    if (!window.THREE || !THREE.OrbitControls) {
      document.getElementById('hud').innerHTML =
        '<h1>Could not load Three.js</h1><p>Check your internet connection and reload.</p>';
      return;
    }

    // ---------------------------------------------------------------------
    // Renderer / scene / camera
    // ---------------------------------------------------------------------
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#bfe3f2');
    scene.fog = new THREE.Fog('#bfe3f2', 105, 225);

    const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 500);
    camera.position.set(54, 38, -64);

    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setSize(innerWidth, innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    document.body.appendChild(renderer.domElement);

    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 8, 3);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.minDistance = 20;
    controls.maxDistance = 150;
    controls.minPolarAngle = 0.15;
    controls.maxPolarAngle = 1.62;
    controls.update();

    // ---------------------------------------------------------------------
    // Lighting
    // ---------------------------------------------------------------------
    scene.add(new THREE.HemisphereLight(0xd8f3ff, 0x6b5948, 0.78));
    scene.add(new THREE.AmbientLight(0xffffff, 0.18));

    const sun = new THREE.DirectionalLight(0xfff2d6, 1.05);
    sun.position.set(45, 65, -35);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -85;
    sun.shadow.camera.right = 85;
    sun.shadow.camera.top = 85;
    sun.shadow.camera.bottom = -85;
    sun.shadow.camera.near = 10;
    sun.shadow.camera.far = 180;
    sun.shadow.bias = -0.0004;
    scene.add(sun);

    // ---------------------------------------------------------------------
    // Deterministic randomness and voxel helpers
    // ---------------------------------------------------------------------
    let seed = 6176524988;
    function rand() {
      seed = (1664525 * seed + 1013904223) >>> 0;
      return seed / 4294967296;
    }

    const WATER = ['#247ba0', '#2b8fb5', '#1f6f96', '#38a6c8', '#1a648b'];
    const STONE = ['#7d858a', '#8f989e', '#6d767c', '#9aa2a6'];
    const WOOD  = ['#9b6b3f', '#a87646', '#8f5f37', '#b07d4a'];

    const boxGeom = new THREE.BoxGeometry(1, 1, 1);
    const world = [];
    const ship = [];
    const clouds = [];
    const water = [];

    function addBlock(list, x, y, z, sx, sy, sz, color) {
      list.push({ x, y, z, sx, sy, sz, color });
    }
    function addCube(list, x, y, z, color) {
      addBlock(list, x, y, z, 1, 1, 1, color);
    }

    function makeInstanced(list, opts = {}) {
      const mat = new THREE.MeshStandardMaterial({
        color: 0xffffff,
        roughness: opts.roughness !== undefined ? opts.roughness : 0.84,
        metalness: opts.metalness !== undefined ? opts.metalness : 0.0
      });
      const mesh = new THREE.InstancedMesh(boxGeom, mat, list.length);
      const dummy = new THREE.Object3D();
      const col = new THREE.Color();

      for (let i = 0; i < list.length; i++) {
        const b = list[i];
        dummy.position.set(b.x, b.y, b.z);
        dummy.scale.set(
          b.sx !== undefined ? b.sx : 1,
          b.sy !== undefined ? b.sy : 1,
          b.sz !== undefined ? b.sz : 1
        );
        dummy.rotation.set(0, 0, 0);
        dummy.updateMatrix();
        mesh.setMatrixAt(i, dummy.matrix);

        col.set(b.color);
        mesh.setColorAt(i, col);
      }

      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      mesh.castShadow = opts.castShadow !== undefined ? opts.castShadow : true;
      mesh.receiveShadow = opts.receiveShadow !== undefined ? opts.receiveShadow : true;
      mesh.frustumCulled = false;
      return mesh;
    }

    function addLine(parent, points, color = 0x3a2d23, opacity = 0.8) {
      const geom = new THREE.BufferGeometry().setFromPoints(
        points.map(p => new THREE.Vector3(p[0], p[1], p[2]))
      );
      const mat = new THREE.LineBasicMaterial({ color, transparent: true, opacity });
      const line = new THREE.Line(geom, mat);
      line.frustumCulled = false;
      parent.add(line);
      return line;
    }

    // ---------------------------------------------------------------------
    // Water base and animated voxel tiles
    // ---------------------------------------------------------------------
    const baseWater = new THREE.Mesh(
      new THREE.BoxGeometry(190, 1, 150),
      new THREE.MeshStandardMaterial({ color: '#1e6c92', roughness: 0.45, metalness: 0.05 })
    );
    baseWater.position.set(0, -0.6, 0);
    baseWater.receiveShadow = true;
    scene.add(baseWater);

    function isDockFootprint(x, z) {
      return (
        (x >= -38 && x <= 38 && z >= 7 && z <= 20) ||
        (x >= -52 && x <= -39 && z >= 7 && z <= 13) ||
        (x >= 39 && x <= 48 && z >= 7 && z <= 12)
      );
    }

    for (let x = -74; x <= 74; x += 2) {
      for (let z = -56; z <= 56; z += 2) {
        if (isDockFootprint(x, z)) continue;

        const nearShip = x >= -22 && x <= 20 && z >= -10 && z <= 3;
        const nearDock = z >= 4 && z <= 6 && x >= -52 && x <= 48;

        let color = WATER[Math.floor(rand() * WATER.length)];
        if ((nearShip || nearDock) && rand() < 0.34) {
          color = rand() < 0.4 ? '#d8f6f6' : '#94dce8';
        }

        water.push({
          x, y: 0, z,
          sx: 1.96, sy: 0.45, sz: 1.96,
          color,
          amp: 0.08 + rand() * 0.06,
          phase: rand() * Math.PI * 2
        });
      }
    }

    const waterMesh = makeInstanced(water, {
      roughness: 0.42,
      metalness: 0.06,
      castShadow: false,
      receiveShadow: true
    });
    scene.add(waterMesh);
    const waterDummy = new THREE.Object3D();

    // ---------------------------------------------------------------------
    // Harbor structures
    // ---------------------------------------------------------------------
    function addQuay(x0, x1, z0, z1, topWood) {
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          for (let y = 0; y <= 3; y++) {
            let color;
            if (y < 3) {
              color = STONE[Math.abs(x * 3 + z * 5 + y * 7) % STONE.length];
            } else if (topWood && z !== z0) {
              color = WOOD[Math.abs(x + (z >> 1)) % WOOD.length];
            } else {
              color = STONE[Math.abs(x + z) % STONE.length];
            }
            addCube(world, x, y, z, color);
          }
        }
      }
    }

    addQuay(-38, 38, 7, 20, true);
    addQuay(-52, -39, 7, 13, false);
    addQuay(39, 48, 7, 12, false);

    // Dock edge fenders
    for (let x = -34; x <= 34; x += 8) {
      for (let y = 1; y <= 3; y++) addBlock(world, x, y, 6, 0.7, 1, 0.7, '#2a2420');
    }
    for (const x of [-50, -44, -40, 42, 46]) {
      for (let y = 1; y <= 3; y++) addBlock(world, x, y, 6, 0.7, 1, 0.7, '#2a2420');
    }

    function addBollard(x, z) {
      addBlock(world, x, 4, z, 0.8, 1, 0.8, '#3b4146');
      addBlock(world, x, 4.65, z, 1.15, 0.3, 1.15, '#596168');
    }
    for (const x of [-34, -22, -10, 6, 20, 32]) addBollard(x, 8);

    function addLamp(x, z, makeLight) {
      for (let y = 4; y <= 8; y++) {
        addBlock(world, x, y, z, 0.32, 1, 0.32, '#30363b');
      }
      addBlock(world, x, 8.7, z, 0.85, 0.3, 0.85, '#30363b');

      const bulb = new THREE.Mesh(
        new THREE.BoxGeometry(0.7, 0.75, 0.7),
        new THREE.MeshBasicMaterial({ color: '#ffe19a' })
      );
      bulb.position.set(x, 9.35, z);
      scene.add(bulb);

      addBlock(world, x, 9.85, z, 0.9, 0.3, 0.9, '#30363b');

      if (makeLight) {
        const lamp = new THREE.PointLight(0xffcf7a, 0.55, 26, 2);
        lamp.position.set(x, 9.35, z);
        scene.add(lamp);
      }
    }
    addLamp(-30, 14, true);
    addLamp(-14, 14, false);
    addLamp(2, 14, true);
    addLamp(16, 14, false);
    addLamp(30, 14, true);

    function addGabledBuilding(o) {
      const {
        x0, x1, z0, z1, baseY, height, rise,
        wallA, wallB, roofA, roofB,
        windowXs = [], doorX = null,
        windowColor = '#27435a', warm = false
      } = o;

      const mid = (z0 + z1) / 2;
      const half = (z1 - z0) / 2;
      const roofY = z => baseY + height + Math.round((1 - Math.abs(z - mid) / half) * rise);

      for (let y = baseY; y < baseY + height; y++) {
        for (let x = x0; x <= x1; x++) {
          for (let z = z0; z <= z1; z++) {
            if (!(x === x0 || x === x1 || z === z0 || z === z1)) continue;

            let color = ((x * 7 + y * 3 + z * 5) % 9 < 4) ? wallA : wallB;
            const frontOrBack = z === z0 || z === z1;
            const winRow =
              y === baseY + 3 ||
              y === baseY + 4 ||
              (height >= 9 && (y === baseY + 6 || y === baseY + 7));

            if (frontOrBack && winRow && windowXs.includes(x)) {
              color = (warm && ((x + y) % 3 === 0)) ? '#ffd98a' : windowColor;
            }
            if (z === z0 && doorX !== null && x >= doorX && x <= doorX + 1 && y <= baseY + 3) {
              color = '#3b2a20';
            }
            addCube(world, x, y, z, color);
          }
        }
      }

      // Triangular gable ends
      for (const x of [x0, x1]) {
        for (let z = z0; z <= z1; z++) {
          const ry = roofY(z);
          for (let y = baseY + height; y < ry; y++) {
            addCube(world, x, y, z, ((y + z) % 5 < 2) ? wallA : wallB);
          }
        }
      }

      // Stepped roof with overhang
      for (let x = x0 - 1; x <= x1 + 1; x++) {
        for (let z = z0 - 1; z <= z1 + 1; z++) {
          const zc = Math.max(z0, Math.min(z1, z));
          addCube(world, x, roofY(zc), z, ((x + z) % 6 < 3) ? roofA : roofB);
        }
      }

      // Chimney
      const cx = Math.round((x0 + x1) / 2) + 2;
      const cz = Math.round((z0 + z1) / 2);
      const cy = roofY(cz) + 1;
      for (let y = cy; y <= cy + 2; y++) addBlock(world, cx, y, cz, 1.2, 1, 1.2, '#6b4a42');
      addBlock(world, cx, cy + 3, cz, 1.5, 0.3, 1.5, '#493530');
    }

    addGabledBuilding({
      x0: -14, x1: 7, z0: 16, z1: 27,
      baseY: 4, height: 9, rise: 4,
      wallA: '#a45140', wallB: '#8d4033',
      roofA: '#3d4c5b', roofB: '#34414e',
      windowXs: [-11, -6, 1, 5], doorX: -3,
      windowColor: '#27435a', warm: true
    });

    addGabledBuilding({
      x0: 13, x1: 29, z0: 16, z1: 25,
      baseY: 4, height: 7, rise: 3,
      wallA: '#d1b07b', wallB: '#bd9968',
      roofA: '#3f5c52', roofB: '#344f47',
      windowXs: [16, 21, 26], doorX: 20,
      windowColor: '#294658', warm: true
    });

    addGabledBuilding({
      x0: -34, x1: -22, z0: 16, z1: 23,
      baseY: 4, height: 7, rise: 2,
      wallA: '#c7c2b0', wallB: '#b2ad9b',
      roofA: '#4a6378', roofB: '#3e5466',
      windowXs: [-31, -27, -24], doorX: -29,
      windowColor: '#29455a', warm: false
    });

    function addLighthouse(cx, cz) {
      for (let y = 4; y <= 18; y++) {
        const radius = y < 15 ? 2 : 1;
        for (let dx = -radius; dx <= radius; dx++) {
          for (let dz = -radius; dz <= radius; dz++) {
            if (radius === 2 && Math.abs(dx) + Math.abs(dz) > 3) continue;
            const band = Math.floor((y - 4) / 3) % 2;
            addCube(world, cx + dx, y, cz + dz, band === 0 ? '#f4efe4' : '#c7473a');
          }
        }
      }

      // Gallery
      for (let dx = -3; dx <= 3; dx++) {
        for (let dz = -3; dz <= 3; dz++) {
          addCube(world, cx + dx, 19, cz + dz, '#58626a');
        }
      }
      for (let dx = -3; dx <= 3; dx++) {
        addCube(world, cx + dx, 20, cz - 3, '#394148');
        addCube(world, cx + dx, 20, cz + 3, '#394148');
      }
      for (let dz = -2; dz <= 2; dz++) {
        addCube(world, cx - 3, 20, cz + dz, '#394148');
        addCube(world, cx + 3, 20, cz + dz, '#394148');
      }

      // Lantern room
      for (const y of [21, 22]) {
        for (const dx of [-1, 1]) {
          for (const dz of [-1, 1]) {
            addBlock(world, cx + dx, y, cz + dz, 0.45, 1, 0.45, '#2c3339');
          }
        }
      }
      const glass = new THREE.Mesh(
        new THREE.BoxGeometry(1.8, 2, 1.8),
        new THREE.MeshBasicMaterial({ color: '#ffe08a' })
      );
      glass.position.set(cx, 21.5, cz);
      scene.add(glass);

      addBlock(world, cx, 23, cz, 3, 1, 3, '#b63e32');
      addBlock(world, cx, 24, cz, 2, 1, 2, '#b63e32');
      addBlock(world, cx, 25, cz, 1, 1, 1, '#d7a24b');

      const beacon = new THREE.PointLight(0xffd17a, 0.95, 55, 2);
      beacon.position.set(cx, 21.5, cz);
      scene.add(beacon);
    }
    addLighthouse(-46, 10);

    function addCrate(list, x, y, z, size = 1.4, color = '#b77b45') {
      addBlock(list, x, y, z, size, size, size, color);
      addBlock(list, x, y, z, size + 0.05, 0.16, size + 0.05, '#6f4729');
      addBlock(list, x, y, z, 0.16, size + 0.05, size + 0.05, '#6f4729');
    }

    function addBarrel(list, x, y, z) {
      addBlock(list, x, y, z, 0.85, 1.2, 0.85, '#7a4d2b');
      addBlock(list, x, y + 0.35, z, 0.92, 0.12, 0.92, '#3c3732');
      addBlock(list, x, y - 0.35, z, 0.92, 0.12, 0.92, '#3c3732');
    }

    // Cargo stacks
    addCrate(world, -18, 4.2, 11, 1.4);
    addCrate(world, -18, 5.6, 11, 1.4);
    addCrate(world, -16, 4.2, 12, 1.4);
    addBarrel(world, -12, 4.1, 10);
    addBarrel(world, -12, 5.3, 10);
    addBarrel(world, -10, 4.1, 11);

    addCrate(world, 12, 4.2, 11, 1.4);
    addCrate(world, 12, 5.6, 11, 1.3);
    addCrate(world, 13, 4.2, 13, 1.4);
    addBarrel(world, 24, 4.1, 10);
    addBarrel(world, 25, 4.1, 10);

    function addPerson(list, x, baseY, z, shirt, hat) {
      addBlock(list, x, baseY + 0.5, z - 0.18, 0.28, 0.9, 0.28, '#3b3540');
      addBlock(list, x, baseY + 0.5, z + 0.18, 0.28, 0.9, 0.28, '#3b3540');
      addBlock(list, x, baseY + 1.35, z, 0.65, 0.9, 0.45, shirt);
      addBlock(list, x, baseY + 2.1, z, 0.45, 0.45, 0.45, '#d9a87c');
      addBlock(list, x, baseY + 2.4, z, 0.6, 0.2, 0.6, hat);
    }

    addPerson(world, -15, 3.5, 12, '#c75b45', '#6b4a2e');
    addPerson(world, 3, 3.5, 10, '#3e74a8', '#e0c56a');
    addPerson(world, 23, 3.5, 12, '#5c8a52', '#6b4a2e');
    addPerson(world, -26, 3.5, 14, '#9b5fa0', '#5b3a24');

    // Small dinghy near the dock
    function addDinghy(cx, cz) {
      for (let x = -3; x <= 3; x++) {
        const hw = Math.abs(x) >= 3 ? 0 : Math.abs(x) === 2 ? 1 : 2;
        for (let z = -hw; z <= hw; z++) {
          addCube(world, cx + x, 0.8, cz + z, '#7a4c2d');
          if (Math.abs(z) === hw) addCube(world, cx + x, 1.5, cz + z, '#8b5935');
        }
        if (x === -1 || x === 1) {
          for (let z = -1; z <= 1; z++) addCube(world, cx + x, 1.3, cz + z, '#b17c4a');
        }
      }
      addLine(scene, [[cx - 1, 1.5, cz - 2], [cx + 3, 1.0, cz - 4]], 0x5a3820, 0.9);
      addLine(scene, [[cx + 1, 1.5, cz + 2], [cx + 5, 1.0, cz + 4]], 0x5a3820, 0.9);
    }
    addDinghy(-29, 2);

    // Harbor crane
    const CRANE_TIP = { x: 10, y: 15, z: 0 };

    function addCrane() {
      const cx = 32, cz = 11;
      addBlock(world, cx, 4, cz, 5, 1, 5, '#4a4d50');

      for (let y = 5; y <= 13; y++) {
        addBlock(world, cx - 1, y, cz, 0.75, 1, 0.75, '#3b4247');
        addBlock(world, cx + 1, y, cz, 0.75, 1, 0.75, '#3b4247');
        addBlock(world, cx, y, cz - 1, 0.75, 1, 0.75, '#3b4247');
        addBlock(world, cx, y, cz + 1, 0.75, 1, 0.75, '#3b4247');
        if (y % 3 === 0) addBlock(world, cx, y, cz, 3, 0.35, 3, '#3b4247');
      }

      // Boom, voxel-stepped from tower to ship
      const start = { x: cx, y: 13, z: cz };
      const steps = 28;
      const seen = new Set();
      for (let i = 0; i <= steps; i++) {
        const t = i / steps;
        const x = Math.round(start.x + (CRANE_TIP.x - start.x) * t);
        const y = Math.round(start.y + (CRANE_TIP.y - start.y) * t);
        const z = Math.round(start.z + (CRANE_TIP.z - start.z) * t);
        const key = x + ',' + y + ',' + z;
        if (!seen.has(key)) {
          seen.add(key);
          addBlock(world, x, y, z, 1, 0.75, 1, '#5a4431');
        }
      }

      // Backstay and counterweight
      for (let i = 0; i <= 7; i++) {
        addBlock(world, cx, 13 + Math.round(i * 0.25), cz + 1 + i, 0.7, 0.7, 1, '#4a5156');
      }
      addBlock(world, cx, 5, cz + 7, 3, 2, 2, '#6a6d70');
      addBlock(world, CRANE_TIP.x, CRANE_TIP.y, CRANE_TIP.z, 0.9, 0.9, 0.9, '#30363a');
    }
    addCrane();

    const staticMesh = makeInstanced(world, { roughness: 0.86 });
    scene.add(staticMesh);

    // ---------------------------------------------------------------------
    // The sailing ship, built in local coordinates then placed beside quay
    // ---------------------------------------------------------------------
    function halfBeam(x) {
      if (x > 10) return Math.max(1, 5 - Math.round((x - 10) * 0.55));
      if (x < -14) return Math.max(3, 5 - Math.round((-14 - x) * 0.35));
      return 5;
    }

    function addMast(x, topY) {
      addBlock(ship, x, 6, 0, 0.8, 1, 0.8, '#5a3820');
      for (let y = 7; y <= topY; y++) {
        addBlock(ship, x, y, 0, 0.65, 1, 0.65, '#5a3820');
      }
      addBlock(ship, x, 6, 0, 1.4, 0.6, 1.4, '#3d2718');
    }

    function addYard(mastX, y, halfWidth) {
      for (let z = -halfWidth - 1; z <= halfWidth + 1; z++) {
        addBlock(ship, mastX, y, z, 0.7, 0.65, 1, '#5a3820');
      }
    }

    function addSail(mastX, yardY, halfWidth, height, stripe = false) {
      addYard(mastX, yardY, halfWidth);

      for (let row = 0; row < height; row++) {
        const y = yardY - 1 - row;
        let hw = halfWidth - (row > height - 3 ? (row - (height - 3)) * 2 : 0);
        if (hw < 1) continue;

        for (let z = -hw; z <= hw; z++) {
          let color = (row % 4 === 0) ? '#e5d7b9' : '#f3ead3';
          if (stripe && row === Math.floor(height / 2)) color = '#b84b3e';
          if (Math.abs(z) % 5 === 0 && row % 3 !== 0) color = '#e9ddc4';
          addBlock(ship, mastX + 0.55, y, z, 0.35, 1, 1, color);
        }
      }
    }

    function addJib(mastX, tipX, tipY, mastLowY, mastTopY) {
      for (let y = tipY + 1; y <= mastTopY - 1; y++) {
        let rightX;
        if (y <= mastLowY) {
          rightX = tipX + (mastX - tipX) * (y - tipY) / (mastLowY - tipY);
        } else {
          rightX = tipX + (mastX - tipX) * (y - tipY) / (mastTopY - tipY);
        }
        const ixEnd = Math.round(rightX);
        for (let x = mastX + 1; x <= ixEnd; x++) {
          addBlock(ship, x, y, 0.4, 1, 1, 0.35, ((x + y) % 6 === 0) ? '#e5d7b9' : '#f3ead3');
        }
      }
    }

    function addFlag(x, y, z, length, palette) {
      for (let i = 0; i < length; i++) {
        addBlock(
          ship,
          x + i,
          y + Math.round(Math.sin(i * 0.8) * 0.35),
          z,
          1, 0.7, 0.3,
          palette[i % palette.length]
        );
      }
    }

    // Hull
    const portXs = [-12, -8, -4, 0, 4, 8, 12];
    for (let x = -18; x <= 18; x++) {
      const hb = halfBeam(x);

      for (let y = 0; y <= 5; y++) {
        const shrink = y === 0 ? 2 : y === 1 ? 1 : 0;
        const hw = Math.max(1, hb - shrink);

        for (let z = -hw; z <= hw; z++) {
          const isEnd = x === -18 || x === 18;
          const side = Math.abs(z) === hw;
          const shell = y === 0 || isEnd || side || Math.abs(z) === hw - 1;

          if (y === 5) {
            addCube(ship, x, y, z, WOOD[Math.abs(x + z) % WOOD.length]);
          } else if (shell) {
            let color;
            if (y === 0) color = '#2b1b13';
            else if (y === 1) color = '#202020';
            else if (y === 2) color = '#6a3f24';
            else if (y === 3) color = '#764729';
            else color = (side || isEnd) ? '#9a342b' : '#4a2c1c';

            if (y === 3 && side && portXs.includes(x) && hw >= 3 && !isEnd) {
              color = '#e6c77b';
            }
            addCube(ship, x, y, z, color);
          }
        }
      }

      // Rails, with a boarding opening on starboard side
      for (const s of [-1, 1]) {
        const z = s * hb;
        if (!(s === 1 && x >= 1 && x <= 4)) {
          addBlock(ship, x, 5.85, z, 1, 0.7, 0.45, '#c99b49');
          if (x % 3 === 0) addBlock(ship, x, 6.8, z, 0.45, 1.4, 0.45, '#3a2418');
          addBlock(ship, x, 7.5, z, 1, 0.35, 0.35, '#5b3a24');
        }
      }
    }

    // Figurehead and bowsprit
    addBlock(ship, 19, 5.6, 0, 1.5, 0.8, 0.8, '#d5a84f');
    addBlock(ship, 20, 5.9, 0, 0.7, 1.1, 0.7, '#d5a84f');
    for (let i = 0; i <= 7; i++) {
      addBlock(ship, 18 + i, 6 + Math.round(i * 0.45), 0, 1, 0.55, 0.55, '#5a3820');
    }

    // Quarterdeck and cabin
    for (let x = -17; x <= -9; x++) {
      const hb = Math.min(4, halfBeam(x));
      for (let z = -hb; z <= hb; z++) {
        addCube(ship, x, 6, z, WOOD[Math.abs(x + z) % WOOD.length]);
      }
    }
    for (let y = 7; y <= 9; y++) {
      for (let x = -16; x <= -12; x++) {
        for (let z = -3; z <= 3; z++) {
          if (!(x === -16 || x === -12 || z === -3 || z === 3)) continue;
          let color = '#6a4025';
          if (x === -16 && y === 8 && Math.abs(z) <= 2 && z % 2 === 0) color = '#ffd98a';
          if (x === -12 && y === 7 && z === 0) color = '#2b1d15';
          addCube(ship, x, y, z, color);
        }
      }
    }
    for (let x = -17; x <= -11; x++) {
      for (let z = -4; z <= 4; z++) addCube(ship, x, 10, z, '#3c2b22');
    }

    // Forecastle
    for (let x = 11; x <= 16; x++) {
      const hb = Math.min(3, halfBeam(x));
      for (let z = -hb; z <= hb; z++) {
        addCube(ship, x, 6, z, WOOD[Math.abs(x + z) % WOOD.length]);
      }
      for (const s of [-1, 1]) {
        addBlock(ship, x, 7, s * hb, 1, 0.4, 0.4, '#5b3a24');
      }
    }

    // Deck details
    for (let x = 1; x <= 4; x++) {
      for (let z = -2; z <= 2; z++) {
        addBlock(ship, x, 5.8, z, 1, 0.6, 1, '#3a2a1e');
        addBlock(ship, x, 6.15, z, 0.9, 0.2, 0.9, '#8b5c35');
      }
    }
    addBlock(ship, -5, 6.2, 0, 0.9, 1.4, 0.9, '#5b3a24');
    addBlock(ship, -5, 7.1, 0, 1.3, 0.3, 1.3, '#d1a24d');

    addCrate(ship, -4, 6.2, 2, 1.2, '#b77b45');
    addBarrel(ship, -6, 6.1, 2);
    addBarrel(ship, -6, 7.3, 2);

    addBlock(ship, 3, 6.2, -3, 4, 0.6, 1.6, '#8b5935');
    addBlock(ship, 3, 6.6, -4, 4, 0.5, 0.3, '#a97444');
    addBlock(ship, 3, 6.6, -2, 4, 0.5, 0.3, '#a97444');

    // Masts and sails
    addMast(9, 28);
    addMast(-1, 35);
    addMast(-11, 25);

    addSail(9, 21, 6, 7, true);
    addSail(9, 26, 4, 4, false);

    addSail(-1, 23, 8, 8, true);
    addSail(-1, 29, 6, 5, false);
    addSail(-1, 33, 4, 3, false);

    addSail(-11, 20, 5, 6, false);
    addSail(-11, 24, 3, 3, false);

    addJib(9, 25, 9, 15, 27);

    // Flags
    addFlag(-1, 36, 0, 8, ['#c7473a', '#f4efe4', '#3f6b9a']);
    addFlag(9, 29, 0, 5, ['#f4efe4', '#c7473a']);
    addFlag(-11, 26, 0, 4, ['#3f6b9a', '#f4efe4']);
    addBlock(ship, -18, 9.5, 0, 0.4, 7, 0.4, '#5a3820');
    addFlag(-18, 13, 0, 5, ['#c7473a', '#f4efe4']);

    // Sailors on deck
    addPerson(ship, -3, 5.5, 2, '#3e74a8', '#d7a94b');
    addPerson(ship, 7, 5.5, -2, '#c75b45', '#6b4a2e');
    addPerson(ship, 13, 6.5, 1, '#5c8a52', '#e0c56a');

    const shipGroup = new THREE.Group();
    shipGroup.position.set(-2, 0, -3);
    scene.add(shipGroup);

    const shipMesh = makeInstanced(ship, { roughness: 0.8 });
    shipGroup.add(shipMesh);

    // Rigging
    const rope = 0x3a2d23;
    addLine(shipGroup, [[25, 9, 0], [9, 28, 0]], rope, 0.75);
    addLine(shipGroup, [[9, 28, 0], [-1, 35, 0]], rope, 0.75);
    addLine(shipGroup, [[-1, 35, 0], [-11, 25, 0]], rope, 0.75);
    addLine(shipGroup, [[-11, 25, 0], [-18, 12, 0]], rope, 0.75);

    function addShrouds(x, topY, spread) {
      for (const s of [-1, 1]) {
        addLine(shipGroup, [[x, topY - 1, 0], [x - 3, 6, s * spread]], rope, 0.65);
        addLine(shipGroup, [[x, topY - 1, 0], [x + 3, 6, s * spread]], rope, 0.65);
      }
    }
    addShrouds(9, 27, 5);
    addShrouds(-1, 34, 5);
    addShrouds(-11, 24, 4);

    // ---------------------------------------------------------------------
    // Voxel clouds and seagulls
    // ---------------------------------------------------------------------
    function addCloud(cx, cy, cz, s = 2) {
      for (let dx = -4; dx <= 4; dx++) {
        for (let dy = -1; dy <= 1; dy++) {
          for (let dz = -2; dz <= 2; dz++) {
            const d = Math.abs(dx) / 4 + Math.abs(dz) / 2 + Math.abs(dy);
            if (d < 1.6) {
              const color = dy > 0 ? '#ffffff' : (rand() < 0.35 ? '#eef7fc' : '#f9fdff');
              addBlock(clouds, cx + dx * s, cy + dy * s, cz + dz * s, s, s, s, color);
            }
          }
        }
      }
    }
    addCloud(-45, 42, -35, 2);
    addCloud(8, 46, -46, 2.2);
    addCloud(48, 40, -20, 2);
    addCloud(-16, 44, 36, 2);

    function addSeagull(x, y, z) {
      addBlock(clouds, x, y, z, 0.6, 0.3, 0.6, '#ffffff');
      addBlock(clouds, x - 0.8, y + 0.25, z, 0.9, 0.2, 0.3, '#ffffff');
      addBlock(clouds, x + 0.8, y + 0.25, z, 0.9, 0.2, 0.3, '#ffffff');
    }
    addSeagull(-10, 24, -14);
    addSeagull(12, 27, -18);
    addSeagull(-24, 22, -8);

    const cloudMesh = makeInstanced(clouds, {
      roughness: 1,
      castShadow: false,
      receiveShadow: false
    });
    scene.add(cloudMesh);

    // ---------------------------------------------------------------------
    // Dynamic ropes, gangplank, and crane cargo
    // ---------------------------------------------------------------------
    function makeDynamicRope(color = 0x2b2925) {
      const geom = new THREE.BufferGeometry();
      geom.setAttribute('position', new THREE.BufferAttribute(new Float32Array(6), 3));
      const mat = new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.9 });
      const line = new THREE.Line(geom, mat);
      line.frustumCulled = false;
      scene.add(line);
      return line;
    }

    function setDynamicRope(line, a, b) {
      const arr = line.geometry.attributes.position.array;
      arr[0] = a.x; arr[1] = a.y; arr[2] = a.z;
      arr[3] = b.x; arr[4] = b.y; arr[5] = b.z;
      line.geometry.attributes.position.needsUpdate = true;
    }

    const mooringSpecs = [
      { local: [13, 6, 3], fixed: new THREE.Vector3(20, 4.7, 8) },
      { local: [-17, 6, 3], fixed: new THREE.Vector3(-22, 4.7, 8) },
      { local: [4, 5.8, 5], fixed: new THREE.Vector3(6, 4.7, 8) }
    ];
    for (const m of mooringSpecs) m.line = makeDynamicRope(0x2b2925);

    function createGangplank() {
      const group = new THREE.Group();
      const baseLen = 8;
      const slats = 10;
      for (let i = 0; i < slats; i++) {
        const x = -baseLen / 2 + (i + 0.5) * (baseLen / slats);
        const slat = new THREE.Mesh(
          new THREE.BoxGeometry(baseLen / slats * 0.88, 0.25, 1.8),
          new THREE.MeshStandardMaterial({ color: WOOD[i % WOOD.length], roughness: 0.85 })
        );
        slat.position.set(x, 0, 0);
        slat.castShadow = true;
        slat.receiveShadow = true;
        group.add(slat);
      }

      const railMat = new THREE.MeshStandardMaterial({ color: '#5b3a24', roughness: 0.85 });
      for (const side of [-1, 1]) {
        const rail = new THREE.Mesh(new THREE.BoxGeometry(baseLen, 0.14, 0.14), railMat);
        rail.position.set(0, 0.75, side * 0.92);
        group.add(rail);

        for (let i = 0; i <= 4; i++) {
          const post = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.8, 0.14), railMat);
          post.position.set(-baseLen / 2 + i * baseLen / 4, 0.38, side * 0.92);
          group.add(post);
        }
      }

      scene.add(group);
      return { group, baseLen };
    }

    function orientGroupBetween(group, start, end, baseLen) {
      const delta = new THREE.Vector3().subVectors(end, start);
      const len = delta.length();
      const xAxis = delta.clone().normalize();
      const zAxis = new THREE.Vector3().crossVectors(xAxis, new THREE.Vector3(0, 1, 0));
      if (zAxis.lengthSq() < 1e-6) zAxis.set(0, 0, 1);
      else zAxis.normalize();
      const yAxis = new THREE.Vector3().crossVectors(zAxis, xAxis).normalize();

      const m = new THREE.Matrix4().makeBasis(xAxis, yAxis, zAxis);
      group.quaternion.setFromRotationMatrix(m);
      group.position.copy(start).add(end).multiplyScalar(0.5);
      group.scale.set(len / baseLen, 1, 1);
    }

    const gangplank = createGangplank();

    function createHangingCrate() {
      const g = new THREE.Group();
      const core = new THREE.Mesh(
        new THREE.BoxGeometry(1.6, 1.6, 1.6),
        new THREE.MeshStandardMaterial({ color: '#b77b45', roughness: 0.85 })
      );
      core.castShadow = true;
      core.receiveShadow = true;
      g.add(core);

      const bandMat = new THREE.MeshStandardMaterial({ color: '#6f4729', roughness: 0.85 });
      for (const y of [-0.35, 0.35]) {
        const band = new THREE.Mesh(new THREE.BoxGeometry(1.68, 0.16, 1.68), bandMat);
        band.position.y = y;
        g.add(band);
      }
      const vertical = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.68, 1.68), bandMat);
      g.add(vertical);

      return g;
    }

    const craneCrate = createHangingCrate();
    scene.add(craneCrate);
    const craneRope = makeDynamicRope(0x2b2925);

    // ---------------------------------------------------------------------
    // Animation loop
    // ---------------------------------------------------------------------
    const clock = new THREE.Clock();

    function animate() {
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();

      // Ship bob and roll
      shipGroup.position.y = 0.10 * Math.sin(t * 1.25);
      shipGroup.rotation.z = 0.012 * Math.sin(t * 0.85);
      shipGroup.rotation.x = 0.010 * Math.sin(t * 1.05 + 0.8);
      shipGroup.updateMatrixWorld(true);

      // Voxel water waves
      for (let i = 0; i < water.length; i++) {
        const d = water[i];
        const y =
          d.y +
          Math.sin(t * 1.35 + d.x * 0.16 + d.z * 0.11 + d.phase) * d.amp +
          Math.sin(t * 0.8 - d.x * 0.08 + d.z * 0.20) * 0.035;
        waterDummy.position.set(d.x, y, d.z);
        waterDummy.scale.set(d.sx, d.sy, d.sz);
        waterDummy.updateMatrix();
        waterMesh.setMatrixAt(i, waterDummy.matrix);
      }
      waterMesh.instanceMatrix.needsUpdate = true;

      // Mooring lines
      for (const m of mooringSpecs) {
        const a = shipGroup.localToWorld(new THREE.Vector3(m.local[0], m.local[1], m.local[2]));
        setDynamicRope(m.line, a, m.fixed);
      }

      // Gangplank connects moving ship to dock
      const plankStart = shipGroup.localToWorld(new THREE.Vector3(2, 5.65, 4));
      const plankEnd = new THREE.Vector3(3, 3.65, 8);
      orientGroupBetween(gangplank.group, plankStart, plankEnd, gangplank.baseLen);

      // Crane lifts/lowers cargo
      const crateY = 8.0 + Math.sin(t * 1.1) * 0.55;
      craneCrate.position.set(CRANE_TIP.x, crateY, CRANE_TIP.z);
      craneCrate.rotation.y = 0.08 * Math.sin(t * 0.45);
      setDynamicRope(
        craneRope,
        new THREE.Vector3(CRANE_TIP.x, CRANE_TIP.y, CRANE_TIP.z),
        new THREE.Vector3(CRANE_TIP.x, crateY + 0.85, CRANE_TIP.z)
      );

      controls.update();
      renderer.render(scene, camera);
    }

    animate();

    window.addEventListener('resize', () => {
      camera.aspect = innerWidth / innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(innerWidth, innerHeight);
    });
  })();
  </script>
</body>
</html>
```