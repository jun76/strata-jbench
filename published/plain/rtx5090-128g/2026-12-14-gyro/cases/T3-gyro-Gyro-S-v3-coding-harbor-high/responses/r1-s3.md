Save this as a single `.html` file and open it in Chrome. It loads Three.js from a CDN, so you need an internet connection. Drag to orbit, scroll to zoom.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Voxel Harbor Ship</title>
  <style>
    html, body {
      margin: 0;
      height: 100%;
      overflow: hidden;
      background: #123;
    }
    canvas {
      display: block;
    }
    #hint {
      position: absolute;
      bottom: 12px;
      left: 12px;
      color: #fff;
      font-family: monospace;
      font-size: 12px;
      opacity: 0.75;
      pointer-events: none;
      text-shadow: 0 1px 2px #000;
    }
    #fallback {
      display: none;
      position: absolute;
      top: 12px;
      left: 12px;
      color: #fff;
      font-family: monospace;
      font-size: 14px;
      background: rgba(0, 0, 0, 0.65);
      padding: 10px 12px;
      border-radius: 8px;
      pointer-events: none;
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
  <div id="fallback">Could not load Three.js. Check your internet connection.</div>
  <div id="hint">Drag mouse to orbit • scroll to zoom</div>

  <script type="module">
    (async () => {
      const fallback = document.getElementById("fallback");

      try {
        const THREE = await import("three");
        const { OrbitControls } = await import("three/addons/controls/OrbitControls.js");

        const BOX = new THREE.BoxGeometry(1, 1, 1);
        const Y_AXIS = new THREE.Vector3(0, 1, 0);

        class VoxelBuilder {
          constructor(max, opts = {}) {
            this.max = max;
            this.count = 0;

            const material = new THREE.MeshStandardMaterial({
              roughness: opts.roughness ?? 0.85,
              metalness: opts.metalness ?? 0,
              flatShading: true
            });

            this.mesh = new THREE.InstancedMesh(BOX, material, max);
            this.mesh.count = 0;
            this.mesh.castShadow = opts.cast !== false;
            this.mesh.receiveShadow = opts.receive !== false;

            this.dummy = new THREE.Object3D();
            this.colorCache = new Map();
          }

          color(hex) {
            let c = this.colorCache.get(hex);
            if (!c) {
              c = new THREE.Color(hex);
              this.colorCache.set(hex, c);
            }
            return c;
          }

          add(cx, cy, cz, sx = 1, sy = 1, sz = 1, color = 0xffffff, rx = 0, ry = 0, rz = 0) {
            if (this.count >= this.max) return;

            this.dummy.quaternion.set(0, 0, 0, 1);
            this.dummy.position.set(cx, cy, cz);
            this.dummy.scale.set(sx, sy, sz);
            this.dummy.rotation.set(rx, ry, rz);
            this.dummy.updateMatrix();

            const i = this.count++;
            this.mesh.setMatrixAt(i, this.dummy.matrix);
            this.mesh.setColorAt(i, this.color(color));
            this.mesh.count = this.count;
          }

          addRod(x1, y1, z1, x2, y2, z2, thickness = 0.15, color = 0x222222) {
            if (this.count >= this.max) return;

            const p1 = new THREE.Vector3(x1, y1, z1);
            const p2 = new THREE.Vector3(x2, y2, z2);
            const dir = p2.clone().sub(p1);
            const len = dir.length();

            if (len < 1e-3) return;

            const mid = p1.clone().add(p2).multiplyScalar(0.5);

            this.dummy.position.copy(mid);
            this.dummy.scale.set(thickness, len, thickness);
            this.dummy.quaternion.setFromUnitVectors(Y_AXIS, dir.normalize());
            this.dummy.updateMatrix();

            const i = this.count++;
            this.mesh.setMatrixAt(i, this.dummy.matrix);
            this.mesh.setColorAt(i, this.color(color));
            this.mesh.count = this.count;
          }

          finish() {
            this.mesh.count = this.count;
            this.mesh.instanceMatrix.needsUpdate = true;
            if (this.mesh.instanceColor) {
              this.mesh.instanceColor.needsUpdate = true;
            }
          }
        }

        function pick(arr) {
          return arr[Math.floor(Math.random() * arr.length)];
        }

        // Renderer / camera / controls
        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.outputColorSpace = THREE.SRGBColorSpace;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.15;
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        document.body.appendChild(renderer.domElement);

        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x87b6d6);
        scene.fog = new THREE.Fog(0x87b6d6, 60, 160);

        const camera = new THREE.PerspectiveCamera(
          55,
          window.innerWidth / window.innerHeight,
          0.1,
          400
        );
        camera.position.set(28, 18, 30);

        const controls = new OrbitControls(camera, renderer.domElement);
        controls.target.set(6, 4.5, 12);
        controls.enableDamping = true;
        controls.dampingFactor = 0.05;
        controls.enablePan = false;
        controls.minDistance = 8;
        controls.maxDistance = 120;
        controls.maxPolarAngle = Math.PI * 0.52;

        window.addEventListener("resize", () => {
          camera.aspect = window.innerWidth / window.innerHeight;
          camera.updateProjectionMatrix();
          renderer.setSize(window.innerWidth, window.innerHeight);
        });

        // Lights
        scene.add(new THREE.HemisphereLight(0xb7d8f7, 0x62503b, 0.7));

        const sun = new THREE.DirectionalLight(0xffe8c6, 1.2);
        sun.position.set(28, 42, 18);
        sun.castShadow = true;
        sun.shadow.mapSize.set(2048, 2048);
        sun.shadow.camera.near = 1;
        sun.shadow.camera.far = 140;
        sun.shadow.camera.left = -65;
        sun.shadow.camera.right = 65;
        sun.shadow.camera.top = 65;
        sun.shadow.camera.bottom = -65;
        sun.shadow.bias = -0.0005;
        sun.shadow.normalBias = 0.02;
        sun.target.position.set(0, 0, 12);
        scene.add(sun);
        scene.add(sun.target);

        const lampLight = new THREE.PointLight(0xffe08a, 0.7, 45, 2);
        lampLight.position.set(-0.5, 7.1, 24.5);
        lampLight.castShadow = false;
        scene.add(lampLight);

        // Harbor: land, dock, warehouse, lighthouse, cargo, crane, boats
        const harborBuilder = new VoxelBuilder(5200, { roughness: 0.85 });

        function buildHarbor(b) {
          const stone = [0x776e65, 0x8b847b, 0x696159];
          const grass = [0x566b41, 0x67794a, 0x4b5a34];
          const dockWood = [0xa9835a, 0x9a7651, 0xb5906a];
          const brick = [0xa45239, 0xb85c42, 0x914733];
          const roof = [0x302822, 0x3b312a];
          const crate = [0x856341, 0x937250, 0x6f5436];
          const barrel = [0x6b4a2b, 0x795839];
          const darkWood = 0x34261b;
          const craneWood = 0x6d5238;
          const rope = 0x302822;
          const windowColor = 0xffd36b;
          const treeTrunk = [0x65472b, 0x553a22];
          const leaf = [0x2f6b39, 0x3d7a48, 0x265a2d];

          // Land behind the quay
          for (let x = -22; x <= -2; x++) {
            for (let z = 0; z <= 22; z++) {
              b.add(x, 0.5, z, 1, 1, 1, pick(stone));
              b.add(x, 1.5, z, 1, 1, 1, pick(stone));
              b.add(x, 2.5, z, 1, 1, 1, pick(grass));
            }
          }

          // Dock / pier alongside the harbor
          for (let x = -2; x <= 2; x++) {
            for (let z = 0; z <= 25; z++) {
              b.add(x, 0.5, z, 1, 1, 1, pick(stone));
              b.add(x, 1.5, z, 1, 1, 1, pick(stone));
              b.add(x, 2.5, z, 1, 1, 1, pick(dockWood));
            }
          }

          // Dock edge curb
          for (let z = 0; z <= 25; z++) {
            b.add(2.35, 2.85, z, 0.4, 0.7, 1, pick(dockWood));
          }

          // Bollards
          for (const z of [3, 6, 9, 12, 15, 18, 21]) {
            b.add(2.45, 3.2, z, 0.35, 1.1, 0.35, 0x3d3730);
          }

          // Rubber fenders along the quay
          for (let z = 2; z <= 22; z += 3) {
            b.add(2.8, 2.7, z, 0.3, 0.8, 0.25, 0x232323);
          }

          // Warehouse
          for (let x = -14; x <= -7; x++) {
            for (let z = 0; z <= 20; z++) {
              b.add(x, 3.3, z, 1, 1, 1, pick(brick));
              b.add(x, 4.3, z, 1, 1, 1, pick(brick));
              b.add(x, 5.3, z, 1, 1, 1, pick(brick));
            }
          }

          // Stepped voxel roof
          for (let x = -14; x <= -7; x++) {
            for (let z = 0; z <= 20; z++) {
              b.add(x, 6.6, z, 1, 0.8, 1, pick(roof));
            }
          }
          for (let x = -13; x <= -8; x++) {
            for (let z = 0; z <= 20; z++) {
              b.add(x, 7.2, z, 1, 0.8, 1, pick(roof));
            }
          }
          for (let x = -12; x <= -9; x++) {
            for (let z = 0; z <= 20; z++) {
              b.add(x, 7.8, z, 1, 0.8, 1, pick(roof));
            }
          }

          // Warehouse windows and door
          for (let z = 2; z <= 18; z += 3) {
            b.add(-6.6, 3.8, z, 0.5, 1.1, 0.9, windowColor);
            b.add(-6.6, 4.8, z, 0.5, 1.1, 0.9, windowColor);
          }
          b.add(-6.65, 3.2, 10, 0.7, 1.4, 1, 0x2e241c);

          // Harbor crane
          b.addRod(-1, 3, 14, -1, 7.1, 14, 0.24, craneWood);
          b.addRod(-1, 3, 16, -1, 7.1, 14, 0.20, craneWood);
          b.addRod(-1, 3, 12, -1, 7.1, 14, 0.20, craneWood);
          b.addRod(-1, 7.1, 14, 2, 7.2, 14, 0.22, craneWood);
          b.addRod(2, 7.2, 14, 2, 3.2, 14, 0.05, rope);
          b.add(2, 3.2, 14, 1, 1, 1, pick(crate));

          // Crates on the quay
          const cratePositions = [
            [-0.5, 4],
            [0.5, 7],
            [-0.5, 10],
            [0.5, 16],
            [-0.5, 18],
            [1, 20]
          ];
          for (const [x, z] of cratePositions) {
            b.add(x, 3.2, z, 1, 1, 1, pick(crate));
            if (Math.random() < 0.65) {
              b.add(x - 0.25, 3.8, z, 0.7, 0.7, 0.7, pick(crate));
            }
          }

          // Barrels
          const barrelPositions = [
            [-1.5, 5],
            [1.5, 9],
            [-1, 13],
            [0.8, 17]
          ];
          for (const [x, z] of barrelPositions) {
            b.add(x, 3.25, z, 0.8, 0.9, 0.8, pick(barrel));
            b.add(x, 3.95, z, 0.5, 0.2, 0.5, 0x533521);
          }

          // Lighthouse at the end of the pier
          const white = 0xf4ead5;
          const red = 0xd24032;
          const light = 0xffd869;

          for (let x = -1; x <= 0; x++) {
            for (let z = 24; z <= 25; z++) {
              b.add(x, 3.1, z, 1, 1, 1, white);
              b.add(x, 4.1, z, 1, 1, 1, red);
              b.add(x, 5.1, z, 1, 1, 1, white);
              b.add(x, 6.1, z, 1, 1, 1, red);
            }
          }

          b.add(-0.5, 6.8, 24.5, 1.3, 1.0, 1.3, white);
          b.add(-0.5, 6.8, 24.6, 0.6, 0.7, 0.6, light);
          b.add(-0.5, 7.4, 24.5, 0.8, 0.6, 0.8, pick(roof));

          // Trees behind the warehouse
          for (let i = 0; i < 7; i++) {
            const x = -21 + i * 2 + Math.random() * 0.6;
            const z = 4 + i * 2.5 + Math.random() * 1.2;

            b.add(x, 3.4, z, 0.5, 1.2, 0.5, pick(treeTrunk));
            b.add(x, 4.6, z, 1.4, 1.2, 1.4, pick(leaf));
            b.add(x + 0.5, 5.2, z - 0.5, 0.8, 0.8, 0.8, pick(leaf));
            b.add(x - 0.5, 5.0, z + 0.5, 0.9, 0.9, 0.9, pick(leaf));
          }

          // Small boats in the harbor basin
          function addBoat(x, z, len) {
            b.add(x, 0.6, z, 1, 0.6, len, pick(dockWood));
            b.add(x, 1.05, z + 0.6, 0.7, 0.45, 1.2, pick(dockWood));
            b.add(x, 0.8, z, 0.25, 0.25, 0.25, 0x2b2b2b);
            b.addRod(x, 1.1, z, x, 2.2, z, 0.08, 0x6b4f2a);
          }

          addBoat(16, 7, 3);
          addBoat(16, 18, 2.5);
          addBoat(14, 22, 2.2);
        }

        buildHarbor(harborBuilder);
        harborBuilder.finish();
        harborBuilder.mesh.frustumCulled = false;
        scene.add(harborBuilder.mesh);

        // Blocky animated water
        const waterBuilder = new VoxelBuilder(1200, {
          roughness: 0.65,
          metalness: 0.05,
          cast: false,
          receive: true
        });

        const waterSpacing = 3;
        const blues = [0x29618b, 0x32749e, 0x1f5877, 0x3985ab];
        const waterData = [];

        for (let x = -45; x <= 45; x += waterSpacing) {
          for (let z = -35; z <= 55; z += waterSpacing) {
            waterData.push({
              x,
              z,
              phase: x * 0.12 + z * 0.17
            });
            waterBuilder.add(x, 0, z, waterSpacing, 0.6, waterSpacing, pick(blues));
          }
        }

        waterBuilder.finish();
        waterBuilder.mesh.frustumCulled = false;
        scene.add(waterBuilder.mesh);
        const waterMesh = waterBuilder.mesh;
        const waterDummy = new THREE.Object3D();

        // Ship
        const shipBuilder = new VoxelBuilder(1600, {
          roughness: 0.75,
          metalness: 0.02
        });

        const shipGroup = new THREE.Group();
        shipGroup.position.set(8, -0.1, 12);
        scene.add(shipGroup);

        function buildShip(b) {
          const hullDark = 0x41281a;
          const hullMid = 0x624228;
          const deckWood = 0x8b623b;
          const railWood = 0x8b623b;
          const mastWood = 0x664833;
          const sailColor = 0xf5ecd6;
          const rigging = 0x2b2218;
          const flagColor = 0xd34532;

          // Hull made from tapered voxel slices
          for (let i = 0; i < 22; i++) {
            const z = -10.5 + i;
            const width = Math.max(2, Math.round(2 + 5 * Math.sin(Math.PI * (i + 0.5) / 22)));

            for (let k = 0; k < width; k++) {
              const x = -width / 2 + k + 0.5;

              b.add(x, 0.5, z, 1, 1, 1, hullDark);
              b.add(x, 1.5, z, 1, 1, 1, hullMid);
              b.add(x, 2.5, z, 1, 1, 1, deckWood);
            }
          }

          // Stern castle / poop deck
          for (let z = -8; z <= -6; z++) {
            for (let x = -1; x <= 1; x++) {
              b.add(x, 3.2, z, 1, 0.8, 1, 0x936a43);
            }
          }

          // Simple deck rails
          b.addRod(-3.2, 3.1, -6, -3.2, 3.1, 6, 0.12, railWood);
          b.addRod(3.2, 3.1, -6, 3.2, 3.1, 6, 0.12, railWood);
          b.addRod(-2, 3.1, -9.5, 2, 3.1, -9.5, 0.12, railWood);
          b.addRod(-1.6, 3.1, 10, 1.6, 3.1, 10, 0.12, railWood);

          // Masts
          b.addRod(0, 3, 0, 0, 11, 0, 0.24, mastWood);
          b.addRod(0, 3, 3.5, 0, 9.5, 3.5, 0.20, mastWood);
          b.addRod(0, 3, -5.5, 0, 8.6, -5.5, 0.20, mastWood);

          // Flag pole and flag
          b.addRod(0, 8.6, -5.5, 0, 10.2, -5.5, 0.06, mastWood);
          b.add(0.4, 10.0, -5.5, 0.7, 0.45, 0.1, flagColor);

          // Yard arms
          b.addRod(-3.4, 6.8, 0, 3.4, 6.8, 0, 0.22, mastWood);
          b.addRod(-2.6, 8.3, 0, 2.6, 8.3, 0, 0.20, mastWood);

          b.addRod(-2.4, 5.8, 3.5, 2.4, 5.8, 3.5, 0.20, mastWood);
          b.addRod(-1.8, 7.2, 3.5, 1.8, 7.2, 3.5, 0.18, mastWood);

          b.addRod(-1.7, 5.2, -5.5, 1.7, 5.2, -5.5, 0.18, mastWood);
          b.addRod(-1.2, 6.6, -5.5, 1.2, 6.6, -5.5, 0.16, mastWood);

          // Sails
          b.add(0, 5.7, 0, 6.2, 2.4, 0.2, sailColor, 0.06, 0, 0);
          b.add(0, 7.5, 0, 4.6, 1.6, 0.18, sailColor, 0.04, 0, 0);

          b.add(0, 4.5, 3.5, 4.2, 2.2, 0.18, sailColor, 0.07, 0, 0);
          b.add(0, 6.6, 3.5, 3.2, 1.2, 0.16, sailColor, 0.04, 0, 0);

          b.add(0, 4.2, -5.5, 3.0, 2.0, 0.16, sailColor, 0.07, 0, 0);
          b.add(0, 5.9, -5.5, 2.3, 1.1, 0.14, sailColor, 0.04, 0, 0);

          // Rigging
          b.addRod(0, 10.9, 0, -2.8, 3.2, -3, 0.06, rigging);
          b.addRod(0, 10.9, 0, 2.8, 3.2, -3, 0.06, rigging);
          b.addRod(0, 10.9, 0, -2.8, 3.2, 3, 0.06, rigging);
          b.addRod(0, 10.9, 0, 2.8, 3.2, 3, 0.06, rigging);

          b.addRod(0, 9.5, 3.5, 2.2, 3.2, 5.5, 0.05, rigging);
          b.addRod(0, 9.5, 3.5, -2.2, 3.2, 5.5, 0.05, rigging);

          b.addRod(0, 8.6, -5.5, 2.2, 3.2, -4.0, 0.05, rigging);
          b.addRod(0, 8.6, -5.5, -2.2, 3.2, -4.0, 0.05, rigging);

          // Bowsprit
          b.addRod(0, 3.2, 10.5, 0, 3.6, 14.5, 0.22, mastWood);
          b.addRod(0, 3.6, 14.5, 0, 9.5, 3.5, 0.05, rigging);
          b.addRod(0, 3.2, 10.5, 0, 10.9, 0, 0.05, rigging);
        }

        buildShip(shipBuilder);
        shipBuilder.finish();
        shipBuilder.mesh.frustumCulled = false;
        shipBuilder.mesh.castShadow = true;
        shipBuilder.mesh.receiveShadow = true;
        shipGroup.add(shipBuilder.mesh);

        // Clouds
        const cloudBuilder = new VoxelBuilder(160, {
          roughness: 1,
          metalness: 0,
          cast: false,
          receive: false
        });

        for (let i = 0; i < 20; i++) {
          const cx = -50 + Math.random() * 90;
          const cy = 26 + Math.random() * 18;
          const cz = -30 + Math.random() * 80;

          const w = 4 + Math.floor(Math.random() * 6);
          const h = 1 + Math.floor(Math.random() * 2);
          const d = 3 + Math.floor(Math.random() * 5);

          cloudBuilder.add(cx, cy, cz, w, h, d, 0xf3f6fa);
          cloudBuilder.add(cx + 1.5, cy + 0.6, cz + 1.5, 2, 1, 2, 0xf3f6fa);
          cloudBuilder.add(cx - 1.2, cy + 0.2, cz - 1.2, 2.5, 1, 2, 0xf3f6fa);
        }

        cloudBuilder.finish();
        cloudBuilder.mesh.frustumCulled = false;
        const cloudMesh = cloudBuilder.mesh;
        scene.add(cloudMesh);

        // Animation
        const shipBaseY = -0.1;

        renderer.setAnimationLoop((time) => {
          const t = time * 0.001;

          controls.update();

          shipGroup.position.y = shipBaseY + Math.sin(t * 1.1) * 0.08;
          shipGroup.rotation.z = Math.sin(t * 0.75) * 0.02;
          shipGroup.rotation.y = Math.sin(t * 0.2) * 0.004;

          for (let i = 0; i < waterData.length; i++) {
            const d = waterData[i];

            waterDummy.position.set(
              d.x,
              Math.sin(t * 1.2 + d.phase) * 0.10,
              d.z
            );
            waterDummy.scale.set(waterSpacing, 0.6, waterSpacing);
            waterDummy.quaternion.set(0, 0, 0, 1);
            waterDummy.updateMatrix();

            waterMesh.setMatrixAt(i, waterDummy.matrix);
          }

          waterMesh.instanceMatrix.needsUpdate = true;

          cloudMesh.position.x = Math.sin(t * 0.03) * 6;

          renderer.render(scene, camera);
        });

      } catch (err) {
        fallback.style.display = "block";
        console.error(err);
      }
    })();
  </script>
</body>
</html>
```