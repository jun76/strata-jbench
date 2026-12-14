Save this as `harbor.html` and open it in Chrome. It loads Three.js from a CDN, so it needs an internet connection, but everything else is in the single file. Drag to rotate, scroll to zoom.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Sailing Ship Calling at a Harbor</title>

  <style>
    html, body {
      margin: 0;
      height: 100%;
      overflow: hidden;
      background: #9cd4ea;
    }
    canvas {
      display: block;
      touch-action: none;
    }
    #ui {
      position: fixed;
      top: 12px;
      left: 12px;
      padding: 9px 13px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.68);
      color: #163549;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif;
      font-size: 14px;
      line-height: 1.35;
      user-select: none;
      pointer-events: none;
      box-shadow: 0 2px 12px rgba(0, 0, 0, 0.12);
    }
  </style>

  <script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>
</head>
<body>
  <div id="ui">
    A sailing ship calling at a harbor<br />
    Drag to rotate · Scroll to zoom
  </div>

  <script>
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    document.body.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x9cd4ea);
    scene.fog = new THREE.Fog(0x9cd4ea, 55, 250);

    const camera = new THREE.PerspectiveCamera(
      45,
      window.innerWidth / window.innerHeight,
      0.1,
      800
    );

    const target = new THREE.Vector3(8, 4, 0);
    camera.position.set(-24, 22, -40);
    camera.lookAt(target);

    const hemi = new THREE.HemisphereLight(0xd8f0ff, 0x6f5b46, 0.58);
    scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xffe6b8, 1.15);
    sun.position.set(40, 70, -30);
    sun.target.position.set(5, 3, 0);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -70;
    sun.shadow.camera.right = 70;
    sun.shadow.camera.top = 70;
    sun.shadow.camera.bottom = -70;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 240;
    scene.add(sun);
    scene.add(sun.target);

    const fill = new THREE.DirectionalLight(0xffffff, 0.25);
    fill.position.set(-30, 24, 35);
    scene.add(fill);

    const unitBox = new THREE.BoxGeometry(1, 1, 1);

    function makePainter(parent, castShadow = true, receiveShadow = true) {
      return {
        parent,
        buckets: new Map(),
        dummy: new THREE.Object3D(),
        castShadow,
        receiveShadow
      };
    }

    function addVoxel(p, color, x, y, z, sx = 1, sy = 1, sz = 1, ry = 0) {
      const list = p.buckets.get(color);
      if (!list) {
        list = [];
        p.buckets.set(color, list);
      }

      const d = p.dummy;
      d.position.set(x, y, z);
      d.scale.set(sx, sy, sz);
      d.rotation.set(0, ry, 0);
      d.updateMatrix();
      list.push(d.matrix.clone());
    }

    function buildPainter(p) {
      p.buckets.forEach((mats, color) => {
        const material = new THREE.MeshLambertMaterial({ color });
        const mesh = new THREE.InstancedMesh(unitBox, material, mats.length);

        mats.forEach((m, i) => mesh.setMatrixAt(i, m));
        mesh.instanceMatrix.needsUpdate = true;

        mesh.castShadow = p.castShadow;
        mesh.receiveShadow = p.receiveShadow;

        p.parent.add(mesh);
      });
    }

    function addLineSegments(points, parent, color = 0x372b21) {
      if (points.length < 2) return;

      const geometry = new THREE.BufferGeometry().setFromPoints(points);
      const material = new THREE.LineBasicMaterial({ color });
      parent.add(new THREE.LineSegments(geometry, material));
    }

    const groundPainter = makePainter(scene, false, true);
    const harborPainter = makePainter(scene, true, true);

    const shipGroup = new THREE.Group();
    scene.add(shipGroup);
    const shipPainter = makePainter(shipGroup, true, true);

    const cloudGroup = new THREE.Group();
    scene.add(cloudGroup);
    const cloudPainter = makePainter(cloudGroup, false, false);

    const dockPostZ = [-6, 0, 6];

    function buildSea(p) {
      const seaLow = 0x25699b;
      const seaMid = 0x2e83b6;
      const seaHigh = 0x3a99c8;

      for (let x = -60; x <= 80; x++) {
        for (let z = -70; z <= 70; z++) {
          // Skip harbor land and dock footprint; the water surface is not visible under them.
          if (x >= 22 && x <= 40 && z >= -17 && z <= 17) continue;
          if (x >= 9 && x <= 21 && z >= -7 && z <= 7) continue;

          const n = Math.sin(x * 0.17 + z * 0.13) * Math.cos(z * 0.16 + x * 0.08);
          const color = n > 0.42 ? seaHigh : n < -0.30 ? seaLow : seaMid;
          addVoxel(p, color, x, 0, z);
        }
      }
    }

    function buildLand(p) {
      const stone = 0xb7a182;
      const stone2 = 0x9f8b70;

      for (let x = 22; x <= 40; x++) {
        for (let z = -17; z <= 17; z++) {
          const col = ((x + z) % 6 === 0) ? stone2 : stone;
          addVoxel(p, col, x, 1, z);
        }
      }
    }

    function buildDock(p) {
      const woodA = 0x9b7756;
      const woodB = 0x886547;
      const woodDark = 0x493525;
      const woodCap = 0x352519;
      const craneWood = 0x65442e;

      for (let x = 9; x <= 21; x++) {
        for (let z = -7; z <= 7; z++) {
          const col = ((x + z) % 2 === 0) ? woodA : woodB;
          addVoxel(p, col, x, 1, z);
        }
      }

      // Dock pilings / mooring posts.
      for (const z of dockPostZ) {
        for (let y = 0; y <= 2; y++) {
          addVoxel(p, woodDark, 8, y, z);
        }
        addVoxel(p, woodCap, 8, 2.25, z, 0.9, 0.6, 0.9);
      }

      // Crane.
      for (let y = 1; y <= 4; y++) {
        addVoxel(p, craneWood, 17, y, 3);
      }
      addVoxel(p, craneWood, 15.5, 4, 3, 3.5, 0.35, 0.35);
      addVoxel(p, craneWood, 18.5, 4, 3, 1.5, 0.35, 0.35);
      addVoxel(p, 0x2f2219, 17, 4, 3, 0.5, 0.5, 0.5);

      // Cargo on the dock.
      addVoxel(p, 0x9f7b58, 12, 2.1, 5, 1.4, 1.0, 1.4);
      addVoxel(p, 0x826140, 13, 2.1, 7, 1.2, 1.0, 1.2);
      addVoxel(p, 0x9f7b58, 13, 2.1, 0, 1.6, 1.2, 1.6);
      addVoxel(p, 0xa8815a, 15, 2.1, -4, 1.3, 1.1, 1.3);
      addVoxel(p, 0x6d4d33, 11, 2.1, -2, 1.1, 1.2, 1.1);
      addVoxel(p, 0x6d4d33, 11, 2.1, -4, 1.1, 1.2, 1.1);
    }

    function addBuilding(p, x0, z0, w, d, h, wall, roof) {
      const wallEnd = 1 + h;

      for (let y = 2; y <= wallEnd; y++) {
        for (let x = 0; x <= w; x++) {
          for (let z = 0; z <= d; z++) {
            if (x === 0 || x === w || z === 0 || z === d || y === wallEnd) {
              addVoxel(p, wall, x0 + x, y, z0 + z);
            }
          }
        }
      }

      const roofY = wallEnd + 1;
      for (let x = -1; x <= w + 1; x++) {
        for (let z = -1; z <= d + 1; z++) {
          addVoxel(p, roof, x0 + x, roofY, z0 + z);
        }
      }

      // Windows on the harbor-facing side.
      for (let z = 1; z < d; z += 2) {
        addVoxel(p, 0xfff7d0, x0 - 0.35, 3, z0 + z, 0.7, 0.7, 0.7);
      }
    }

    function buildLighthouse(p) {
      const x = 39;
      const z = -15;
      const stone = 0xf2f0ea;
      const red = 0xc2483f;

      for (let y = 2; y <= 9; y++) {
        for (let xx = 0; xx < 2; xx++) {
          for (let zz = 0; zz < 2; zz++) {
            const col = (y % 2 === 0) ? red : stone;
            addVoxel(p, col, x + xx, y, z + zz);
          }
        }
      }

      addVoxel(p, 0xffe6a0, x + 0.5, 9.8, z + 0.5, 1.3, 0.9, 1.3);
      addVoxel(p, 0xc2483f, x + 0.5, 10.7, z + 0.5, 1.1, 0.6, 1.1);
    }

    function buildShip(p) {
      const hullLow = 0x523628;
      const hullMid = 0x714f38;
      const deck = 0xb88f66;
      const trim = 0x34231b;
      const mast = 0x3f2c1e;
      const yard = 0x2a1d12;
      const sail = 0xf5eed9;
      const flag = 0xc83b2b;
      const cabin = 0x755438;
      const cabinLight = 0x8c6b4f;

      function block(x0, x1, z0, z1, y, color) {
        for (let x = x0; x <= x1; x++) {
          for (let z = z0; z <= z1; z++) {
            addVoxel(p, color, x, y, z);
          }
        }
      }

      // Hull.
      block(-2, 2, -10, 8, 1, hullLow);
      block(-2, 2, -11, -11, 1, hullLow);
      block(-1, 1, 9, 10, 1, hullLow);
      block(0, 0, 11, 11, 1, hullLow);

      block(-3, 3, -11, 8, 2, hullMid);
      block(-2, 2, 9, 10, 2, hullMid);
      block(-1, 1, 11, 11, 2, hullMid);

      block(-3, 3, -11, 8, 3, deck);
      block(-2, 2, 9, 10, 3, deck);
      block(-1, 1, 11, 11, 3, deck);

      // Bulwarks / rails.
      for (let z = -11; z <= 8; z++) {
        addVoxel(p, trim, -3, 4, z);
        addVoxel(p, trim, 3, 4, z);
      }
      block(-3, 3, -11, -11, 4, trim);
      block(-2, 2, 9, 10, 4, trim);
      block(-1, 1, 11, 11, 4, trim);

      // Raised stern cabin.
      block(-2, 2, -13, -11, 5, cabin);
      block(-2, 2, -13, -11, 6, cabinLight);
      block(-3, 3, -14, -10, 7, trim);

      // Bowsprit.
      addVoxel(p, trim, 0, 4.0, 13.5, 0.35, 0.3, 4.0);

      // Masts.
      function addMast(z, top) {
        for (let y = 4; y <= top; y++) {
          addVoxel(p, mast, 0, y, z, 0.34, 0.34, 0.34);
        }
      }
      addMast(6, 11);
      addMast(0, 13);
      addMast(-6, 9);

      // Yards and sails.
      function addYard(z, y, len) {
        addVoxel(p, yard, 0, y, z, len, 0.35, 0.35);
      }

      function addSail(z, y, width, height) {
        addVoxel(p, sail, 0, y, z, width, height, 0.22);
      }

      addYard(0, 7.8, 7.3);
      addSail(0, 6.6, 6.4, 2.1);

      addYard(0, 10.4, 4.6);
      addSail(0, 9.3, 4.2, 1.7);

      addYard(6, 7.1, 5.2);
      addSail(6, 5.9, 4.8, 1.9);

      addYard(6, 9.4, 3.4);
      addSail(6, 8.5, 3.2, 1.5);

      addYard(-6, 7.1, 4.2);
      addSail(-6, 5.9, 3.9, 1.8);

      addYard(-6, 9.3, 2.4);
      addSail(-6, 8.5, 2.3, 1.4);

      // Flags.
      addVoxel(p, flag, 0.18, 13.2, 0, 0.7, 0.35, 0.35);
      addVoxel(p, flag, 0.16, 11.8, 6, 0.6, 0.3, 0.3);
      addVoxel(p, flag, 0.15, 9.8, -6, 0.55, 0.28, 0.28);

      // Simple rigging.
      const rigPts = [];
      function line(a, b) {
        rigPts.push(new THREE.Vector3(a[0], a[1], a[2]));
        rigPts.push(new THREE.Vector3(b[0], b[1], b[2]));
      }

      const foreTop = [0, 11, 6];
      const mainTop = [0, 13, 0];
      const mizTop = [0, 9, -6];
      const bow = [0, 3.8, 14.5];
      const stern = [0, 4.5, -12];

      line(mainTop, foreTop);
      line(mainTop, mizTop);
      line(foreTop, bow);
      line(mizTop, stern);

      const shrouds = [
        [foreTop, 8], [foreTop, 4],
        [mainTop, 3], [mainTop, -3],
        [mizTop, -9], [mizTop, -3]
      ];

      for (const [top, z] of shrouds) {
        line(top, [3, 3, z]);
        line(top, [-3, 3, z]);
      }

      addLineSegments(rigPts, shipGroup, 0x36291d);
    }

    function buildFoam(p) {
      const foam = 0xbde8ef;

      for (let z = -14; z <= 14; z++) {
        addVoxel(p, foam, -4, 0.55, z, 1.0, 0.35, 1.0);
        addVoxel(p, foam, 4, 0.55, z, 1.0, 0.35, 1.0);
      }
      for (let x = -4; x <= 4; x++) {
        addVoxel(p, foam, x, 0.55, -14, 1.0, 0.35, 1.0);
        addVoxel(p, foam, x, 0.55, 14, 1.0, 0.35, 1.0);
      }

      for (const z of dockPostZ) {
        addVoxel(p, foam, 7.4, 0.55, z, 1.2, 0.3, 0.9);
      }
    }

    function buildClouds(p) {
      const cloud = 0xffffff;

      for (let i = 0; i < 8; i++) {
        const x = -70 + i * 24;
        const y = 40 + ((i * 7) % 10);
        const z = -60 + ((i * 17) % 120);

        addVoxel(p, cloud, x, y, z, 4.0, 1.4, 2.6);
        addVoxel(p, cloud, x + 1.8, y + 0.8, z + 0.8, 2.6, 1.1, 1.8);
        addVoxel(p, cloud, x - 1.9, y + 0.5, z + 1.7, 2.4, 0.9, 1.4);
        addVoxel(p, cloud, x + 0.5, y + 1.3, z - 0.6, 1.8, 0.8, 1.2);
      }
    }

    buildSea(groundPainter);
    buildLand(groundPainter);

    buildDock(harborPainter);
    buildBuildings();
    buildLighthouse(harborPainter);

    function buildBuildings() {
      addBuilding(harborPainter, 24, -7, 8, 7, 3, 0xb28960, 0x5d4b40);
      addBuilding(harborPainter, 26, 5, 6, 4, 3, 0xc59a74, 0x6b4b37);
      addBuilding(harborPainter, 35, 9, 3, 3, 3, 0xa87559, 0x664433);
    }

    buildShip(shipPainter);
    buildFoam(groundPainter);
    buildClouds(cloudPainter);

    buildPainter(groundPainter);
    buildPainter(harborPainter);
    buildPainter(shipPainter);
    buildPainter(cloudPainter);

    // Mooring ropes from ship to dock posts.
    const ropePts = [];
    function ropePair(a, b) {
      ropePts.push(new THREE.Vector3(a[0], a[1], a[2]));
      ropePts.push(new THREE.Vector3(b[0], b[1], b[2]));
    }

    for (const z of dockPostZ) {
      ropePair([3.5, 2.0, z], [5.7, 1.35, z]);
      ropePair([5.7, 1.35, z], [8.5, 2.0, z]);
    }

    addLineSegments(ropePts, scene, 0xc9b89a);

    // Simple mouse controls.
    const sph = new THREE.Spherical();
    sph.setFromVector3(new THREE.Vector3().subVectors(camera.position, target));

    let dragging = false;
    let lastX = 0;
    let lastY = 0;

    function updateCamera() {
      camera.position.setFromSpherical(sph).add(target);
      camera.lookAt(target);
    }

    updateCamera();

    const canvas = renderer.domElement;

    canvas.addEventListener("pointerdown", (e) => {
      if (e.button === 0) {
        dragging = true;
        lastX = e.clientX;
        lastY = e.clientY;
        canvas.setPointerCapture(e.pointerId);
      }
    });

    canvas.addEventListener("pointermove", (e) => {
      if (!dragging) return;

      const dx = e.clientX - lastX;
      const dy = e.clientY - lastY;
      lastX = e.clientX;
      lastY = e.clientY;

      sph.theta -= dx * 0.0055;
      sph.phi += dy * 0.0055;
      sph.phi = Math.max(0.15, Math.min(1.52, sph.phi));

      updateCamera();
    });

    window.addEventListener("pointerup", () => {
      dragging = false;
    });

    canvas.addEventListener("wheel", (e) => {
      e.preventDefault();

      const factor = e.deltaY > 0 ? 1.09 : 0.915;
      sph.radius *= factor;
      sph.radius = Math.max(12, Math.min(180, sph.radius));

      updateCamera();
    }, { passive: false });

    canvas.addEventListener("contextmenu", (e) => e.preventDefault());

    const clock = new THREE.Clock();
    let time = 0;

    function animate() {
      requestAnimationFrame(animate);

      const dt = clock.getDelta();
      time += dt;

      // Gentle floating ship.
      shipGroup.position.y = -0.06 + Math.sin(time * 0.9) * 0.03;

      // Slow drifting clouds.
      cloudGroup.position.x = Math.sin(time * 0.05) * 6;

      renderer.render(scene, camera);
    }

    animate();

    window.addEventListener("resize", () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>
```