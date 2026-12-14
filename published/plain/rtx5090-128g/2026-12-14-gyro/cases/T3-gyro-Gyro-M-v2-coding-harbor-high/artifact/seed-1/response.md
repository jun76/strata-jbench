Save this as `harbor.html` and open it in Chrome. It uses Three.js from a CDN, but everything else is contained in the single file.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Voxel Harbor — A Sailing Ship Calling at Harbor</title>
  <style>
    html, body {
      margin: 0;
      height: 100%;
      overflow: hidden;
      background: #7eb1cf;
    }

    #hud {
      position: fixed;
      left: 12px;
      top: 12px;
      color: #fff;
      font: 12px/1.4 system-ui, -apple-system, sans-serif;
      background: rgba(10, 30, 42, 0.45);
      padding: 8px 10px;
      border-radius: 8px;
      pointer-events: none;
      text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
    }
  </style>

  <script>
    window.addEventListener("error", function (e) {
      const hud = document.getElementById("hud");
      if (hud) hud.textContent = "Render error: " + e.message;
    });
  </script>
</head>

<body>
  <div id="hud">Drag to orbit · scroll to zoom · right-drag to pan</div>

  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

  <script>
    (function () {
      if (typeof THREE === "undefined" || typeof THREE.OrbitControls === "undefined") {
        document.getElementById("hud").textContent =
          "Failed to load Three.js from CDN. Check your internet connection.";
        return;
      }

      try {
        // ------------------------------------------------------------------
        // Basic scene
        // ------------------------------------------------------------------
        const scene = new THREE.Scene();

        const skyColor = new THREE.Color(0xa9cfe8);
        scene.background = skyColor;
        scene.fog = new THREE.Fog(skyColor, 80, 260);

        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.setSize(window.innerWidth, window.innerHeight);

        if (THREE.sRGBEncoding !== undefined) renderer.outputEncoding = THREE.sRGBEncoding;
        if (THREE.ACESFilmicToneMapping !== undefined) renderer.toneMapping = THREE.ACESFilmicToneMapping;
        if (THREE.ACESFilmicToneMapping !== undefined) renderer.toneMappingExposure = 1.08;

        document.body.appendChild(renderer.domElement);

        const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(36, 22, 42);

        const controls = new THREE.OrbitControls(camera, renderer.domElement);
        controls.target.set(0, 4, 0);
        controls.enableDamping = true;
        controls.dampingFactor = 0.06;
        controls.minDistance = 12;
        controls.maxDistance = 160;
        controls.maxPolarAngle = Math.PI * 0.49;

        // ------------------------------------------------------------------
        // Lighting
        // ------------------------------------------------------------------
        const hemi = new THREE.HemisphereLight(0xbfe6ff, 0x2f485b, 0.72);
        scene.add(hemi);

        const sun = new THREE.DirectionalLight(0xfff2cc, 2.25);
        sun.position.set(65, 95, 35);
        scene.add(sun);

        const fill = new THREE.DirectionalLight(0x8fb8ff, 0.55);
        fill.position.set(-45, 35, -18);
        scene.add(fill);

        // ------------------------------------------------------------------
        // Deterministic pseudo-random helpers
        // ------------------------------------------------------------------
        let _seed = 987654321;
        function rand() {
          _seed = (_seed * 1664525 + 1013904223) >>> 0;
          return _seed / 4294967296;
        }

        function pick(arr) {
          return arr[Math.floor(rand() * arr.length)];
        }

        // ------------------------------------------------------------------
        // Voxel instanced mesh helpers
        // ------------------------------------------------------------------
        const MAX_STATIC = 90000;

        const boxGeometry = new THREE.BoxGeometry(1, 1, 1);
        const boxMaterial = new THREE.MeshStandardMaterial({
          roughness: 0.96,
          metalness: 0.03,
          flatShading: true
        });

        const staticMesh = new THREE.InstancedMesh(boxGeometry, boxMaterial, MAX_STATIC);
        staticMesh.count = 0;
        scene.add(staticMesh);

        const dummy = new THREE.Object3D();
        const tmpColor = new THREE.Color();
        let staticCount = 0;

        function addBox(x, y, z, sx, sy, sz, color, rx, ry, rz) {
          if (staticCount >= MAX_STATIC) return;

          dummy.position.set(x, y, z);
          dummy.scale.set(sx, sy, sz);
          dummy.rotation.set(rx || 0, ry || 0, rz || 0);
          dummy.updateMatrix();

          staticMesh.setMatrixAt(staticCount, dummy.matrix);
          staticMesh.setColorAt(staticCount, tmpColor.set(color));
          staticCount++;
        }

        // Adds a unit voxel whose top surface is exactly at yTop.
        function addTop(x, z, yTop, color, sx, sz) {
          addBox(x, yTop - 0.5, z, sx || 1, 1, sz || 1, color);
        }

        // ------------------------------------------------------------------
        // Palette
        // ------------------------------------------------------------------
        const waterMid = [0x235e80, 0x2b6e92, 0x1c5072];
        const waterDeep = [0x10364f, 0x0f2f46, 0x184564];

        const dockWood = [0xa86c39, 0xb47b41, 0x8d572c];
        const stone = [0x897b68, 0x9e8d76, 0x756552];
        const wetStone = [0x554a3e, 0x60544a];
        const landStone = [0xa28c71, 0xb5a085, 0x8b7a65];
        const grass = [0x5d7a3a, 0x6d8f43];

        const hullUnder = [0x2f1d11, 0x3a2414];
        const hullDark = [0x482a18, 0x543018];
        const hullMain = [0x895329, 0x784322, 0x9b6330];
        const deck = [0xa86b37, 0xb77642, 0x8e5a2b];

        const mast = [0x312317, 0x412c1d];
        const sail = [0xfbf7e7, 0xf1e8d3, 0xe7dcc2];

        const crate = [0xa87a43, 0xc19461, 0x8d6435];
        const barrel = [0x6e4a2f, 0x7f5b38, 0x5b3d26];

        const wallColors = [0xcbb892, 0xb49b72, 0xa9a9a3, 0x92a5ae];
        const roofColors = [0xa74435, 0x8e3a2b, 0x7a5333];
        const foliage = [0x567938, 0x678a44, 0x47652c];

        // ------------------------------------------------------------------
        // Simple line rigging points
        // ------------------------------------------------------------------
        const linePoints = [];

        function line(x1, y1, z1, x2, y2, z2) {
          linePoints.push(x1, y1, z1, x2, y2, z2);
        }

        // ------------------------------------------------------------------
        // Animated voxel water
        // ------------------------------------------------------------------
        const MAX_WATER = 7000;
        const waterGeometry = new THREE.BoxGeometry(1, 1, 1);
        const waterMaterial = new THREE.MeshStandardMaterial({
          roughness: 0.55,
          metalness: 0.04,
          flatShading: true
        });

        const waterMesh = new THREE.InstancedMesh(waterGeometry, waterMaterial, MAX_WATER);
        waterMesh.count = 0;
        waterMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
        scene.add(waterMesh);

        const waterCells = [];

        function addWaterCell(x, z, color) {
          if (waterCells.length >= MAX_WATER) return;

          const i = waterCells.length;
          const phase = rand() * Math.PI * 2;
          const baseY = -0.56 + (rand() - 0.5) * 0.05;

          waterCells.push({ x, z, baseY, phase });

          dummy.position.set(x, baseY, z);
          dummy.scale.set(1.02, 1, 1.02);
          dummy.rotation.set(0, 0, 0);
          dummy.updateMatrix();

          waterMesh.setMatrixAt(i, dummy.matrix);
          waterMesh.setColorAt(i, tmpColor.set(color));
        }

        // Sea grid. The harbor is land/dock in z <= 0, so water is z > 0.
        for (let x = -32; x < 34; x++) {
          for (let z = 1; z < 38; z++) {
            const depth = (z - 1) / 30;
            const color = depth > 0.55 ? pick(waterDeep) : pick(waterMid);
            addWaterCell(x, z, color);
          }
        }

        // A large plane underneath the voxel water to fill the far sea.
        const seaPlane = new THREE.Mesh(
          new THREE.PlaneGeometry(600, 600),
          new THREE.MeshStandardMaterial({ color: 0x123956, roughness: 0.9 })
        );
        seaPlane.rotation.x = -Math.PI / 2;
        seaPlane.position.y = -0.72;
        scene.add(seaPlane);

        // ------------------------------------------------------------------
        // Harbor land and quay
        // ------------------------------------------------------------------

        // Dock surface: x from -26 to 26, z from 0 down to -21.
        // Top surface at yTop = 2.
        for (let x = -26; x <= 26; x++) {
          for (let z = 0; z >= -21; z--) {
            addTop(x, z, 2, pick(dockWood));
            addTop(x, z, 1, pick(stone));
            addTop(x, z, 0, pick(wetStone));
          }
        }

        // Land behind the quay.
        for (let x = -26; x <= 26; x++) {
          for (let z = -22; z >= -38; z--) {
            const topColor = rand() < 0.25 ? pick(grass) : pick(landStone);
            addTop(x, z, 2, topColor);
            addTop(x, z, 1, pick(stone));
          }
        }

        // Small breakwater extending into the sea.
        for (let i = 0; i < 16; i++) {
          const x = -25 + i;
          const z = Math.max(1, Math.round(2 + Math.sin(i * 0.35) * 1.5));
          addTop(x, z, 1, pick(stone));
        }

        // ------------------------------------------------------------------
        // Buildings
        // ------------------------------------------------------------------
        function addBuilding(cx, cz, w, d, h, wallColor, roofColor) {
          const baseY = 2;

          // Wall.
          addBox(cx, baseY + h / 2, cz, w, h, d, wallColor);

          // Blocky roof tiers.
          let y = baseY + h;
          let rw = w;
          let rd = d;

          for (let i = 0; i < 3 && rw > 1 && rd > 1; i++) {
            addBox(cx, y + 0.5, cz, rw, 1, rd, i === 0 ? roofColor : pick(roofColors));
            rw -= 2;
            rd -= 2;
            y += 1;
          }

          // Windows on the harbor-facing side.
          const frontZ = cz + d / 2;

          for (let wx = -w / 2 + 1.2; wx <= w / 2 - 1.2; wx += 2.2) {
            addBox(cx + wx, baseY + 1.6, frontZ + 0.04, 0.85, 1.05, 0.18, 0xffe3a0);
            if (h > 3) {
              addBox(cx + wx, baseY + h - 1.2, frontZ + 0.04, 0.85, 1.05, 0.18, 0x3a5568);
            }
          }

          // Door.
          addBox(cx, baseY + 0.8, frontZ + 0.06, 1.0, 1.6, 0.20, 0x4e351c);
        }

        addBuilding(-17, -10, 7, 5, 4, 0xc09a69, 0xa14233);
        addBuilding(-7, -11, 7, 6, 5, 0xd5bd91, 0x8f3b2b);
        addBuilding(4, -10, 6, 6, 4, 0xb7c0c7, 0x715236);
        addBuilding(12, -13, 7, 7, 5, 0x9aa5ad, 0x7e5334);

        // ------------------------------------------------------------------
        // Lighthouse
        // ------------------------------------------------------------------
        function addLighthouse(cx, cz) {
          // Base platform.
          addTop(cx, cz, 3, pick(stone), 5, 5);

          // Tower layers with red/white bands.
          for (let i = 0; i < 10; i++) {
            const size = 4.0 - i * 0.24;
            const color = i % 2 === 0 ? 0xf6f2e7 : 0xd94f35;
            addBox(cx, 3.5 + i, cz, size, 1, size, color);
          }

          // Gallery below lamp room.
          addBox(cx, 12.9, cz, 2.2, 0.6, 2.2, 0x2b333d);

          // Roof above lamp room.
          addBox(cx, 14.3, cz, 2.1, 0.5, 2.1, 0x8f3d2c);

          // Lamp room + light.
          const lampRoom = new THREE.Mesh(
            new THREE.BoxGeometry(1.7, 0.8, 1.7),
            new THREE.MeshBasicMaterial({ color: 0xffe4a5 })
          );
          lampRoom.position.set(cx, 13.6, cz);
          scene.add(lampRoom);

          const beaconLight = new THREE.PointLight(0xffd680, 2.2, 35);
          beaconLight.position.set(cx, 13.6, cz);
          scene.add(beaconLight);
        }

        addLighthouse(21, -8);

        // ------------------------------------------------------------------
        // Dock details: bollards, crates, barrels, crane, gangplank
        // ------------------------------------------------------------------

        // Bollards along the dock edge.
        for (let x = -24; x <= 24; x += 4) {
          addBox(x, 2.4, 0, 0.55, 0.8, 0.55, 0x4f3c2b);
        }

        // Cargo crates.
        for (let i = 0; i < 34; i++) {
          const x = Math.round(-18 + rand() * 36);
          const z = Math.round(-8 + rand() * 7);
          const w = 0.8 + rand() * 0.7;
          const h = 0.7 + rand() * 0.7;
          addBox(x, 2 + h / 2, z, w, h, w, pick(crate));
        }

        // Barrels.
        for (let i = 0; i < 14; i++) {
          const x = Math.round(-16 + rand() * 32);
          const z = Math.round(-7 + rand()* 6);
          for (let dy = 0; dy < 2; dy++) {
            addTop(x, z, 3 + dy, pick(barrel), 0.85, 0.85);
          }
        }

        // Simple harbor crane.
        const craneX = 8;
        const craneZ = -3;

        addBox(craneX, 2.4, craneZ, 1.4, 0.8, 1.4, 0x775233);
        addBox(craneX, 4.8, craneZ, 0.45, 4.2, 0.45, pick(mast));
        addBox(craneX, 6.8, craneZ + 2.6, 0.45, 0.45, 5.8, pick(mast));
        addBox(craneX, 6.55, craneZ + 2.6, 0.35, 0.2, 0.35, 0x303030);
        addBox(craneX, 6.5, craneZ - 1.3, 0.7, 0.6, 0.7, 0x5a4634);

        // Hanging cargo and rope lines.
        addBox(craneX, 2.95, craneZ + 2.0, 0.65, 0.7, 0.65, pick(crate));
        line(craneX, 6.6, craneZ + 2.6, craneX, 3.3, craneZ + 2.0);
        line(craneX, 3.3, craneZ + 2.0, 6.5, 3.1, 1);

        // Gangplank from quay to ship side.
        const gpStartY = 2;
        const gpEndY = 3;
        const gpStartZ = 0;
        const gpEndZ = 1;
        const dy = gpEndY - gpStartY;
        const dz = gpEndZ - gpStartZ;
        const gpLen = Math.sqrt(dy * dy + dz * dz);
        const gpAngle = -Math.atan2(dy, dz);

        addBox(0, (gpStartY + gpEndY) / 2 + 0.1, (gpStartZ + gpEndZ) / 2, 2.0, 0.22, gpLen + 0.18, pick(deck), gpAngle, 0, 0);
        addBox(-1, (gpStartY + gpEndY) / 2 + 0.3, (gpStartZ + gpEndZ) / 2, 0.14, 0.14, gpLen + 0.3, pick(deck), gpAngle, 0, 0);
        addBox(1, (gpStartY + gpEndY) / 2 + 0.3, (gpStartZ + gpEndZ) / 2, 0.14, 0.14, gpLen + 0.3, pick(deck), gpAngle, 0, 0);

        // ------------------------------------------------------------------
        // Sailing ship
        // ------------------------------------------------------------------
        const shipX = 0;
        const shipZ = 6;
        const halfLen = 13;

        function hullHalfAtX(lx) {
          const t = Math.abs(lx) / halfLen;
          return Math.max(0, Math.round(5 * Math.pow(1 - t, 0.45)));
        }

        // Hull + deck.
        for (let lx = -halfLen; lx <= halfLen; lx++) {
          const half = hullHalfAtX(lx);

          // Underwater hull row, top surface at y = 0.
          let hw = Math.max(0, half - 1);
          for (let z = -hw; z <= hw; z++) {
            addBox(shipX + lx, -0.5, shipZ + z, 1, 1, 1, pick(hullUnder));
          }

          // Main hull side, top surface at y = 1.
          for (let z = -half; z <= half; z++) {
            const c = Math.abs(z) === half ? pick(hullDark) : pick(hullMain);
            addBox(shipX + lx, 0.5, shipZ + z, 1, 1, 1, c);
          }

          // Inner hull row, top surface at y = 2.
          hw = Math.max(0, half - 1);
          for (let z = -hw; z <= hw; z++) {
            addBox(shipX + lx, 1.5, shipZ + z, 1, 1, 1, pick(hullMain));
          }

          // Deck top surface at y = 3.
          hw = Math.max(0, half - 2);
          for (let z = -hw; z <= hw; z++) {
            addBox(shipX + lx, 2.5, shipZ + z, 1, 1, 1, pick(deck));
          }
        }

        // Sterncastle and captain's cabin.
        const cabinX = shipX - 9;
        const cabinZ = shipZ;
        const cabinDepth = 3.2;
        const cabinPortZ = cabinZ - cabinDepth / 2;
        const cabinStarboardZ = cabinZ + cabinDepth / 2;

        addBox(cabinX, 3.5, cabinZ, 7, 1, 4, 0x805c38);
        addBox(cabinX, 5.4, cabinZ, 5, 2.4, cabinDepth, 0xd6c297);
        addBox(cabinX, 6.8, cabinZ, 5.6, 0.6, 3.8, 0x8f3d2c);

        for (let wx = -1.5; wx <= 1.5; wx += 1.5) {
          addBox(cabinX + wx, 5.2, cabinPortZ - 0.1, 0.7, 0.8, 0.2, 0xffe0a4);
          addBox(cabinX + wx, 5.2, cabinStarboardZ + 0.1, 0.7, 0.8, 0.2, 0xffe0a4);
        }

        // Bowsprit and small jib.
        addBox(shipX + 15, 3.2, shipZ, 6.5, 0.35, 0.35, pick(mast));
        addBox(shipX + 14, 4.2, shipZ, 1.8, 2.1, 0.35, pick(sail));

        // Mast helper.
        function addMast(localX, h, yards, sails) {
          const mx = shipX + localX;

          // Mast pole.
          addBox(mx, 3 + h / 2, shipZ, 0.5, h, 0.5, pick(mast));

          // Yard arms.
          for (let i = 0; i < yards.length; i++) {
            const y = yards[i][0];
            const width = yards[i][1];
            addBox(mx, y, shipZ, 0.45, 0.45, width, pick(mast));
          }

          // Sails.
          for (let i = 0; i < sails.length; i++) {
            const y = sails[i][0];
            const sh = sails[i][1];
            const sw = sails[i][2];
            addBox(mx, y, shipZ, 0.35, sh, sw, pick(sail));
          }
        }

        // Main mast.
        const mainTop = 21;
        addMast(0, 18, [
          [17, 15],
          [12, 17],
          [8, 12]
        ], [
          [14.2, 4, 12],
          [9.5, 5.0, 15],
          [5.4, 4.0, 11]
        ]);

        // Foremast.
        const foreTop = 18;
        addMast(8, 15, [
          [15, 11],
          [10, 13]
        ], [
          [12.2, 4, 9],
          [7.7, 4.5, 11]
        ]);

        // Mizzen mast.
        const mizTop = 15;
        addMast(-6, 12, [
          [13, 9],
          [9, 10]
        ], [
          [11, 3, 7],
          [6.9, 4, 8]
        ]);

        // Flag.
        addBox(shipX, mainTop + 1.0, shipZ, 0.25, 0.8, 0.8, 0xd0332d);

        // ------------------------------------------------------------------
        // Rigging lines
        // ------------------------------------------------------------------
        function addShrouds(localX, top, half) {
          for (let s = -1; s <= 1; s += 2) {
            const targetZ = shipZ + s * Math.max(1.6, half + 0.3);
            line(shipX + localX, top, shipZ, shipX + localX, 3.2, targetZ);
            line(shipX + localX, top - 4, shipZ, shipX + localX, 3.2, targetZ);
          }
        }

        addShrouds(0, mainTop, hullHalfAtX(0));
        addShrouds(8, foreTop, hullHalfAtX(8));
        addShrouds(-6, mizTop, hullHalfAtX(-6));

        // Stays.
        line(shipX, mainTop, shipZ, shipX + 8, foreTop, shipZ);
        line(shipX, mainTop, shipZ, shipX - 6, mizTop, shipZ);
        line(shipX + 8, foreTop, shipZ, shipX + 18, 3.2, shipZ);
        line(shipX, mainTop, shipZ, shipX - 11, 6.6, shipZ);

        // Mooring lines from ship to dock bollards.
        for (let mx = -8; mx <= 8; mx += 8) {
          line(shipX + mx, 3.1, 1, mx, 2.8, 0);
        }

        // ------------------------------------------------------------------
        // Small boats
        // ------------------------------------------------------------------
        function addSmallBoat(x, z) {
          for (let bx = -2; bx <= 2; bx++) {
            const hw = Math.max(0, 2 - Math.abs(bx));
            for (let bz = -hw; bz <= hw; bz++) {
              addBox(x + bx, 0.5, z + bz, 1, 1, 1, pick(hullMain));
            }
          }

          addTop(x, z, 1, pick(deck));
          addBox(x, 2.5, z, 0.4, 3, 0.4, pick(mast));
          addBox(x, 3.2, z, 0.25, 2, 3.4, pick(sail));
        }

        addSmallBoat(-14, 15);
        addSmallBoat(-19, 11);
        addSmallBoat(20, 17);

        // ------------------------------------------------------------------
        // Trees
        // ------------------------------------------------------------------
        function addTree(x, z) {
          addBox(x, 3, z, 0.7, 2, 0.7, 0x543d28);
          addBox(x, 4.4, z, 2.1, 1.4, 2.1, pick(foliage));
          addBox(x, 5.3, z, 1.5, 1.0, 1.5, pick(foliage));
        }

        addTree(-24, -28);
        addTree(-17, -32);
        addTree(22, -30);
        addTree(2, -34);
        addTree(9, -27);

        // ------------------------------------------------------------------
        // Clouds
        // ------------------------------------------------------------------
        const cloudColor = 0xf7fbff;
        for (let i = 0; i < 7; i++) {
          const x = -45 + i * 17 + rand() * 8;
          const z = -55 + rand() * 35;
          const y = 42 + rand() * 10;

          addBox(x, y, z, 8, 1.4, 5, cloudColor);
          addBox(x + 2.5, y - 0.8, z - 1.2, 6, 1.1, 4, cloudColor);
          addBox(x - 2.0, y + 0.5, z + 1.5, 4.5, 1.0, 3.0, cloudColor);
        }

        // ------------------------------------------------------------------
        // Finalize instanced meshes and rigging
        // ------------------------------------------------------------------
        staticMesh.count = staticCount;
        staticMesh.instanceMatrix.needsUpdate = true;
        if (staticMesh.instanceColor) staticMesh.instanceColor.needsUpdate = true;

        waterMesh.count = waterCells.length;
        if (waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate = true;

        if (linePoints.length > 0) {
          const lineGeo = new THREE.BufferGeometry();
          lineGeo.setAttribute("position", new THREE.Float32BufferAttribute(linePoints, 3));

          const lineMat = new THREE.LineBasicMaterial({ color: 0x2d2016 });
          const lines = new THREE.LineSegments(lineGeo, lineMat);
          scene.add(lines);
        }

        // ------------------------------------------------------------------
        // Resize
        // ------------------------------------------------------------------
        window.addEventListener("resize", function () {
          camera.aspect = window.innerWidth / window.innerHeight;
          camera.updateProjectionMatrix();
          renderer.setSize(window.innerWidth, window.innerHeight);
        });

        // ------------------------------------------------------------------
        // Animation loop
        // ------------------------------------------------------------------
        const clock = new THREE.Clock();

        function updateWater(t) {
          const count = waterCells.length;

          for (let i = 0; i < count; i++) {
            const c = waterCells[i];

            const wave =
              Math.sin(t * 0.8 + c.phase + c.x * 0.25 + c.z * 0.15) * 0.12 +
              Math.cos(t * 0.55 + c.phase * 0.8 - c.z * 0.22) * 0.10;

            const y = c.baseY + wave;

            dummy.position.set(c.x, y, c.z);
            dummy.scale.set(1.02, 1, 1.02);
            dummy.rotation.set(0, 0, 0);
            dummy.updateMatrix();

            waterMesh.setMatrixAt(i, dummy.matrix);
          }

          waterMesh.instanceMatrix.needsUpdate = true;
        }

        function animate() {
          requestAnimationFrame(animate);

          const t = clock.getElapsedTime();
          updateWater(t);

          controls.update();
          renderer.render(scene, camera);
        }

        renderer.render(scene, camera);
        animate();
      } catch (err) {
        document.getElementById("hud").textContent = "Error: " + err.message;
      }
    })();
  </script>
</body>
</html>
```