Here’s a complete single-file 3D voxel scene. Save it as `ship-harbor-voxel.html` and open it in Chrome. It uses Three.js from a CDN and loads immediately. Drag to orbit, scroll to zoom.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Voxel Scene — A Sailing Ship Calling at a Harbor</title>
  <style>
    html, body {
      margin: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: #9fd4f0;
      font-family: system-ui, Segoe UI, Roboto, Arial, sans-serif;
    }
    canvas {
      display: block;
      cursor: grab;
    }
    #hint {
      position: absolute;
      top: 10px;
      left: 10px;
      padding: 8px 12px;
      border-radius: 8px;
      background: rgba(255, 255, 255, 0.72);
      color: #123;
      font-size: 14px;
      line-height: 1.3;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
      user-select: none;
      pointer-events: none;
    }
  </style>
</head>
<body>
  <div id="hint">Drag to orbit • Scroll to zoom</div>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>

  <script>
  (function () {
    const hint = document.getElementById("hint");

    if (typeof THREE === "undefined") {
      hint.textContent = "Could not load three.js from the CDN. Please check your internet connection.";
      return;
    }

    // Scene
    const skyColor = new THREE.Color(0x9fd4f0);
    const scene = new THREE.Scene();
    scene.background = skyColor;
    scene.fog = new THREE.Fog(skyColor, 85, 240);

    // Camera
    const camera = new THREE.PerspectiveCamera(
      55,
      window.innerWidth / window.innerHeight,
      0.1,
      1000
    );

    // Renderer
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true });
    } catch (err) {
      hint.textContent = "WebGL could not be initialized: " + err.message;
      return;
    }

    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    if (THREE.sRGBEncoding !== undefined) {
      renderer.outputEncoding = THREE.sRGBEncoding;
    }

    document.body.appendChild(renderer.domElement);
    renderer.domElement.style.touchAction = "none";

    // Lights
    const hemi = new THREE.HemisphereLight(0xffffff, 0x456b78, 0.70);
    scene.add(hemi);

    const sunLight = new THREE.DirectionalLight(0xfff2c0, 0.85);
    sunLight.position.set(-50, 75, 65);
    scene.add(sunLight);

    const fillLight = new THREE.AmbientLight(0x88bbdd, 0.22);
    scene.add(fillLight);

    // Palette
    const C = {
      hullDark: 0x2f1d12,
      hullWood: 0x6b4426,
      hullLight: 0x8a5b32,
      deck: 0xa9773f,
      deckDark: 0x7a4a23,
      mast: 0x49301a,
      rope: 0x2f2b24,
      sail: 0xf4f1df,
      sailShade: 0xd9d2bb,
      cannon: 0x131313,
      window: 0x1d3b52,

      dock: 0x73492e,
      dockDark: 0x53311f,
      pile: 0x3b2718,

      sand: 0xd7c089,
      dirt: 0x6b462a,
      rock: 0x5e6d72,
      grass: 0x6da85a,
      grassDark: 0x4f7b3d,

      wall: 0xb9a88b,
      roof: 0x8a3227,
      roofDark: 0x5b2018,

      crate: 0xa9763f,
      crateDark: 0x7a5330,
      barrel: 0x7c532b,
      barrelDark: 0x503419,

      lighthouseWhite: 0xf5f2e4,
      lighthouseRed: 0xc2382c,
      lamp: 0xffe37a,

      flagRed: 0xd23a31,
      flagBlue: 0x2c6faa,

      waterDark: 0x174a66,
      waterMid: 0x256e8a,
      waterLight: 0x4899ad,
      foam: 0xdff3f5,
      cloud: 0xf8fbff
    };

    // Voxel storage
    const shipVoxels = [];
    const harborVoxels = [];
    const cloudVoxels = [];

    const shipSeen = new Set();
    const harborSeen = new Set();
    const cloudSeen = new Set();

    function ps(x, y, z, color) {
      const key = x + "," + y + "," + z;
      if (shipSeen.has(key)) return;
      shipSeen.add(key);
      shipVoxels.push({ x, y, z, color });
    }

    function ph(x, y, z, color) {
      const key = x + "," + y + "," + z;
      if (harborSeen.has(key)) return;
      harborSeen.add(key);
      harborVoxels.push({ x, y, z, color });
    }

    function pc(x, y, z, color) {
      const key = x + "," + y + "," + z;
      if (cloudSeen.has(key)) return;
      cloudSeen.add(key);
      cloudVoxels.push({ x, y, z, color });
    }

    function addShipLine(x0, y0, z0, x1, y1, z1, color) {
      const dx = x1 - x0;
      const dy = y1 - y0;
      const dz = z1 - z0;
      const steps = Math.max(Math.abs(dx), Math.abs(dy), Math.abs(dz), 1);

      for (let i = 0; i <= steps; i++) {
        const t = i / steps;
        ps(
          Math.round(x0 + dx * t),
          Math.round(y0 + dy * t),
          Math.round(z0 + dz * t),
          color
        );
      }
    }

    // Ship hull profile: bow at +z, stern at -z
    function shipHullHalf(z) {
      const t = (z + 0.5) / 11;
      const r2 = Math.max(0, 1 - t * t);
      const h = Math.round(5 * Math.sqrt(r2));
      return Math.max(1, h);
    }

    function buildShip() {
      function addMast(z, height) {
        for (let y = 4; y <= height; y++) {
          ps(0, y, z, C.mast);
        }
      }

      function addYard(z, y, halfWidth) {
        for (let x = -halfWidth; x <= halfWidth; x++) {
          ps(x, y, z, C.mast);
        }
      }

      function addSquareSail(zBase, halfWidth, y1, y2, color = C.sail) {
        if (halfWidth <= 0) {
          for (let y = y1; y <= y2; y++) {
            ps(0, y, zBase, color);
          }
          return;
        }

        for (let x = -halfWidth; x <= halfWidth; x++) {
          // Slight billow: center voxels sit one block farther forward.
          const off = Math.round(
            Math.sin(((x + halfWidth) / (2 * halfWidth)) * Math.PI) * 0.8
          );

          for (let y = y1; y <= y2; y++) {
            const col = ((x + y) & 1) ? color : C.sailShade;
            ps(x, y, zBase + off, col);
          }
        }
      }

      function addFlag(y, z, color) {
        for (let k = 1; k <= 3; k++) {
          ps(k, y, z, color);
          ps(k, y - 1, z, color);
        }
      }

      // Hull
      for (let z = -11; z <= 10; z++) {
        const half = shipHullHalf(z);

        for (let x = -half; x <= half; x++) {
          for (let y = 0; y <= 2; y++) {
            const col =
              y === 0
                ? C.hullDark
                : y === 1
                ? C.hullWood
                : C.hullLight;

            ps(x, y, z, col);
          }

          const perimeter =
            x === -half || x === half || z === -11 || z === 10;

          const topCol =
            perimeter
              ? C.hullDark
              : ((x + z) & 1)
              ? C.deck
              : C.deckDark;

          ps(x, 3, z, topCol);
        }
      }

      // Cannon ports
      for (let z = -7; z <= 7; z += 2) {
        const half = shipHullHalf(z);
        if (half >= 3) {
          ps(half + 1, 2, z, C.cannon);
          ps(-half - 1, 2, z, C.cannon);
        }
      }

      // Stern castle
      for (let z = -9; z <= -6; z++) {
        for (let x = -3; x <= 3; x++) {
          for (let y = 4; y <= 6; y++) {
            const perim = x === -3 || x === 3 || z === -9 || z === -6;
            let col;

            if (y === 6) {
              col = ((x + z) & 1) ? C.hullLight : C.deckDark;
            } else {
              col = perim ? C.hullDark : C.deckDark;
            }

            if (
              y === 5 &&
              perim &&
              ((x === 3 && (z === -8 || z === -7)) ||
                (x === -3 && (z === -8 || z === -7)))
            ) {
              col = C.window;
            }

            ps(x, y, z, col);
          }
        }
      }

      // Forecastle
      for (let z = 8; z <= 9; z++) {
        for (let x = -2; x <= 2; x++) {
          const col =
            x === -2 || x === 2 || z === 8 || z === 9
              ? C.hullDark
              : ((x + z) & 1)
              ? C.deck
              : C.deckDark;

          ps(x, 4, z, col);
        }
      }

      // Bowsprit
      addShipLine(0, 3, 11, 0, 6, 14, C.mast);

      // Masts
      addMast(-6, 14); // mizzen
      addMast(0, 22);  // main
      addMast(6, 17);  // fore

      // Foremast yards and sails
      addYard(6, 8, 4);
      addSquareSail(7, 4, 6, 8);

      addYard(6, 12, 4);
      addSquareSail(7, 4, 10, 12);

      addYard(6, 16, 3);
      addSquareSail(7, 3, 13, 16);

      // Main mast yards and sails
      addYard(0, 10, 6);
      addSquareSail(1, 6, 7, 10);

      addYard(0, 14, 5);
      addSquareSail(1, 5, 11, 14);

      addYard(0, 18, 4);
      addSquareSail(1, 4, 15, 18);

      addYard(0, 21, 3);
      addSquareSail(1, 3, 19, 21);

      // Mizzen mast yards and sails
      addYard(-6, 9, 4);
      addSquareSail(-5, 4, 7, 9);

      addYard(-6, 13, 3);
      addSquareSail(-5, 3, 10, 13);

      // Flags
      addFlag(22, 0, C.flagRed);
      addFlag(17, 6, C.flagBlue);
      addFlag(14, -6, C.flagRed);

      // Deck barrels
      ps(-1, 4, -2, C.barrelDark);
      ps(1, 4, -2, C.barrelDark);
      ps(-1, 4, 3, C.barrelDark);
      ps(1, 4, 3, C.barrelDark);
    }

    function buildWarehouse() {
      const x0 = 20;
      const x1 = 24;
      const z0 = -7;
      const z1 = -2;

      for (let y = 4; y <= 6; y++) {
        for (let x = x0; x <= x1; x++) {
          for (let z = z0; z <= z1; z++) {
            const isWall = x === x0 || x === x1 || z === z0 || z === z1;

            let col = isWall ? C.wall : C.deckDark;

            if (isWall && y === 5) {
              if (
                (x === x0 && (z === -6 || z === -4)) ||
                (x === x1 && (z === -6 || z === -4)) ||
                (z === z0 && x === 22) ||
                (z === z1 && x === 22)
              ) {
                col = C.window;
              }
            }

            if (x === x0 && y === 4 && z === -4) {
              col = C.barrelDark; // door
            }

            ph(x, y, z, col);
          }
        }
      }

      // Roof with small overhang
      for (let x = x0 - 1; x <= x1 + 1; x++) {
        for (let z = z0 - 1; z <= z1 + 1; z++) {
          ph(x, 7, z, ((x + z) & 1) ? C.roof : C.roofDark);
        }
      }

      // Ridge layer
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          ph(x, 8, z, ((x + z) & 1) ? C.roofDark : C.roof);
        }
      }
    }

    function buildLighthouse() {
      // Striped tower
      for (let y = 4; y <= 13; y++) {
        for (let x = 21; x <= 23; x++) {
          for (let z = 7; z <= 9; z++) {
            if (x === 21 || x === 23 || z === 7 || z === 9) {
              const col =
                Math.floor((y - 4) / 2) % 2 === 0
                  ? C.lighthouseWhite
                  : C.lighthouseRed;

              ph(x, y, z, col);
            }
          }
        }
      }

      // Gallery deck
      for (let x = 20; x <= 24; x++) {
        for (let z = 6; z <= 10; z++) {
          ph(x, 14, z, C.lighthouseWhite);
        }
      }

      // Lamp corner posts
      const corners = [
        [21, 7],
        [21, 9],
        [23, 7],
        [23, 9]
      ];

      for (let i = 0; i < corners.length; i++) {
        ph(corners[i][0], 15, corners[i][1], C.lighthouseWhite);
      }

      // Red cap
      for (let x = 21; x <= 23; x++) {
        for (let z = 7; z <= 9; z++) {
          ph(x, 16, z, C.lighthouseRed);
        }
      }

      // Tip
      ph(22, 17, 8, C.roof);
    }

    function addTree(x, z) {
      for (let y = 4; y <= 5; y++) {
        ph(x, y, z, C.mast);
      }

      for (let dx = -2; dx <= 2; dx++) {
        for (let dz = -2; dz <= 2; dz++) {
          for (let dy = 0; dy <= 1; dy++) {
            if (Math.abs(dx) + Math.abs(dz) <= 3) {
              const col =
                ((dx + dz + dy) & 1) ? C.grass : C.grassDark;

              ph(x + dx, 6 + dy, z + dz, col);
            }
          }
        }
      }
    }

    function buildTrees() {
      addTree(23, 4);
      addTree(20, 10);
    }

    function addCrate(x, z) {
      for (let dx = 0; dx < 2; dx++) {
        for (let dy = 0; dy < 2; dy++) {
          for (let dz = 0; dz < 2; dz++) {
            ph(
              x + dx,
              4 + dy,
              z + dz,
              ((dx + dy + dz) & 1) ? C.crate : C.crateDark
            );
          }
        }
      }
    }

    function addBarrel(x, z) {
      ph(x, 4, z, C.barrel);
      ph(x, 5, z, C.barrelDark);
    }

    function buildCrates() {
      addCrate(14, -6);
      addCrate(16, -3);
      addCrate(15, 3);
      addCrate(14, 10);

      addBarrel(13, 13);
      addBarrel(13, 15);
      addBarrel(16, 14);
    }

    function buildBoat(x, z) {
      // Hull
      for (let dx = 0; dx < 3; dx++) {
        for (let dz = 0; dz < 4; dz++) {
          ph(x + dx, 0, z + dz, C.deckDark);
        }
      }

      // Rim
      for (let dx = 0; dx < 3; dx++) {
        for (let dz = 0; dz < 4; dz++) {
          if (dx === 0 || dx === 2 || dz === 0 || dz === 3) {
            ph(x + dx, 1, z + dz, C.deck);
          }
        }
      }

      // Seat beams
      ph(x + 1, 1, z + 1, C.crateDark);
      ph(x + 1, 1, z + 2, C.crateDark);
    }

    function buildHarbor() {
      // Solid dock/quay
      for (let x = 12; x <= 17; x++) {
        for (let z = -18; z <= 18; z++) {
          for (let y = 0; y <= 2; y++) {
            let col;

            if (x === 12) {
              col = (y & 1) ? C.pile : C.dockDark;
            } else {
              col = ((x + y + z) & 1) ? C.dockDark : C.pile;
            }

            ph(x, y, z, col);
          }

          const deckCol =
            x === 12 || x === 17
              ? C.dockDark
              : ((x + z) & 1)
              ? C.dock
              : C.dockDark;

          ph(x, 3, z, deckCol);
        }
      }

      // Mooring bollards
      for (let z = -15; z <= 15; z += 6) {
        ph(12, 4, z, C.pile);
        ph(12, 5, z, C.barrelDark);
      }

      // Land block
      for (let x = 18; x <= 25; x++) {
        for (let z = -12; z <= 12; z++) {
          for (let y = 0; y <= 3; y++) {
            let col;

            if (y === 3) {
              col = ((x + z) & 1) ? C.grass : C.grassDark;
            } else if (y === 2) {
              col = C.sand;
            } else {
              col = ((x + y + z) & 1) ? C.dirt : C.rock;
            }

            if (x === 18 || x === 25 || z === -12 || z === 12) {
              if (y < 3) {
                col = ((x + y + z) & 1) ? C.rock : C.dirt;
              }
            }

            ph(x, y, z, col);
          }
        }
      }

      buildWarehouse();
      buildLighthouse();
      buildTrees();
      buildCrates();
      buildBoat(7, -4);
    }

    function buildClouds() {
      for (let c = 0; c < 14; c++) {
        const cx = Math.floor(Math.random() * 66) - 33;
        const cy = 27 + Math.floor(Math.random() * 8);
        const cz = Math.floor(Math.random() * 66) - 33;
        const size = 1 + Math.floor(Math.random() * 3);

        for (let dx = -size; dx <= size; dx++) {
          for (let dz = -size; dz <= size; dz++) {
            if (Math.abs(dx) + Math.abs(dz) <= size) {
              const yOff =
                Math.abs(dx) + Math.abs(dz) < size ? 1 : 0;

              pc(cx + dx, cy + yOff, cz + dz, C.cloud);
            }

            if (Math.random() < 0.25) {
              pc(cx + dx, cy + 1, cz + dz, C.cloud);
            }
          }
        }
      }
    }

    buildShip();
    buildHarbor();
    buildClouds();

    // Instanced voxel meshes
    function makeInstancedMesh(voxels, geometry, material) {
      const mesh = new THREE.InstancedMesh(geometry, material, voxels.length);

      const dummy = new THREE.Object3D();
      const color = new THREE.Color();

      for (let i = 0; i < voxels.length; i++) {
        const v = voxels[i];

        dummy.position.set(v.x, v.y, v.z);
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();

        mesh.setMatrixAt(i, dummy.matrix);

        color.setHex(v.color);
        mesh.setColorAt(i, color);
      }

      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) {
        mesh.instanceColor.needsUpdate = true;
      }

      return mesh;
    }

    const boxGeo = new THREE.BoxGeometry(1, 1, 1);

    const solidMaterial = new THREE.MeshLambertMaterial({
      color: 0xffffff
    });

    const cloudMaterial = new THREE.MeshLambertMaterial({
      color: 0xffffff
    });

    const shipMesh = makeInstancedMesh(shipVoxels, boxGeo, solidMaterial);
    const harborMesh = makeInstancedMesh(harborVoxels, boxGeo, solidMaterial);
    const cloudMesh = makeInstancedMesh(cloudVoxels, boxGeo, cloudMaterial);

    scene.add(shipMesh);
    scene.add(harborMesh);
    scene.add(cloudMesh);

    // Sea grid. Skip voxels occupied by ship, boat, dock, and land.
    function shouldSkipSea(x, z) {
      // Ship hull footprint
      if (z >= -11 && z <= 10 && Math.abs(x) <= shipHullHalf(z)) {
        return true;
      }

      // Boat footprint
      if (x >= 7 && x <= 9 && z >= -4 && z <= -1) {
        return true;
      }

      // Dock footprint
      if (x >= 12 && x <= 17 && z >= -18 && z <= 18) {
        return true;
      }

      // Land footprint
      if (x >= 18 && x <= 25 && z >= -12 && z <= 12) {
        return true;
      }

      return false;
    }

    const sea = [];
    const SEA_HALF = 30;

    for (let x = -SEA_HALF; x < SEA_HALF; x++) {
      for (let z = -SEA_HALF; z < SEA_HALF; z++) {
        if (shouldSkipSea(x, z)) continue;

        const r = Math.random();

        let col;
        if (r < 0.18) {
          col = C.waterDark;
        } else if (r < 0.72) {
          col = C.waterMid;
        } else {
          col = C.waterLight;
        }

        sea.push({
          x,
          z,
          phase: Math.random() * Math.PI * 2,
          color: col
        });
      }
    }

    const seaGeo = new THREE.BoxGeometry(1, 0.32, 1);
    const seaMaterial = new THREE.MeshLambertMaterial({ color: 0xffffff });
    const seaMesh = makeInstancedMesh(sea, seaGeo, seaMaterial);
    scene.add(seaMesh);

    // Distant ocean plane, hidden mostly by fog
    const farSea = new THREE.Mesh(
      new THREE.PlaneGeometry(500, 500),
      new THREE.MeshLambertMaterial({ color: C.waterMid })
    );

    farSea.rotation.x = -Math.PI / 2;
    farSea.position.y = -0.48;
    scene.add(farSea);

    // Decorative sun
    const sunMesh = new THREE.Mesh(
      new THREE.SphereGeometry(7, 14, 14),
      new THREE.MeshBasicMaterial({ color: 0xfff2b0, fog: false })
    );

    sunMesh.position.set(-75, 110, 120);
    scene.add(sunMesh);

    // Beacon in the lighthouse
    const beacon = new THREE.Mesh(
      new THREE.BoxGeometry(0.6, 0.6, 0.6),
      new THREE.MeshBasicMaterial({ color: C.lamp, fog: false })
    );

    beacon.position.set(22, 15, 8);
    scene.add(beacon);

    const lampLight = new THREE.PointLight(0xffe080, 0.7, 70);
    lampLight.position.copy(beacon.position);
    scene.add(lampLight);

    // Simple orbit controls
    let theta = 1.0;
    let phi = 1.12;
    let radius = 82;

    const target = new THREE.Vector3(4, 8, 0);

    let dragging = false;
    let lastX = 0;
    let lastY = 0;

    const canvas = renderer.domElement;

    canvas.addEventListener("pointerdown", function (e) {
      dragging = true;
      lastX = e.clientX;
      lastY = e.clientY;
      canvas.style.cursor = "grabbing";
      e.preventDefault();
    });

    window.addEventListener("pointerup", function () {
      dragging = false;
      canvas.style.cursor = "grab";
    });

    window.addEventListener("pointermove", function (e) {
      if (!dragging) return;

      const dx = e.clientX - lastX;
      const dy = e.clientY - lastY;

      lastX = e.clientX;
      lastY = e.clientY;

      theta -= dx * 0.005;
      phi = Math.max(0.18, Math.min(1.45, phi - dy * 0.005));
    });

    canvas.addEventListener(
      "wheel",
      function (e) {
        radius = Math.max(28, Math.min(160, radius + e.deltaY * 0.03));
        e.preventDefault();
      },
      { passive: false }
    );

    function updateCamera() {
      const sp = Math.sin(phi);

      camera.position.set(
        target.x + radius * sp * Math.sin(theta),
        target.y + radius * Math.cos(phi),
        target.z + radius * sp * Math.cos(theta)
      );

      camera.lookAt(target);
    }

    updateCamera();

    // Animation loop
    const dummy = new THREE.Object3D();
    const clock = new THREE.Clock();

    function animate() {
      const t = clock.getElapsedTime();

      // Water waves
      for (let i = 0; i < seaMesh.count; i++) {
        const v = sea[i];

        const wave =
          Math.sin(t * 0.85 + v.x * 0.22 + v.z * 0.14 + v.phase) * 0.20 +
          Math.sin(t * 1.45 + v.x * 0.08 - v.z * 0.11) * 0.10;

        dummy.position.set(v.x, wave, v.z);
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();

        seaMesh.setMatrixAt(i, dummy.matrix);
      }

      seaMesh.instanceMatrix.needsUpdate = true;

      // Gentle ship float
      shipMesh.position.y = Math.sin(t * 0.7) * 0.18;

      // Slow drifting clouds
      cloudMesh.rotation.y = t * 0.018;

      // Beacon pulse
      const pulse = 0.72 + 0.28 * Math.abs(Math.sin(t * 3.0));
      beacon.material.color.setRGB(1, pulse, 0.25);

      const lightIntensity = 0.6 + Math.sin(t * 3.1) * 0.35;
      lampLight.intensity = Math.max(0.15, lightIntensity);

      updateCamera();
      renderer.render(scene, camera);

      requestAnimationFrame(animate);
    }

    animate();

    // Resize
    window.addEventListener("resize", function () {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  })();
  </script>
</body>
</html>
```