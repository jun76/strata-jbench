Here’s a complete single-file HTML scene. Paste it into a `.html` file and open it in Chrome. It loads Three.js from a CDN, builds a voxel harbor with a docked sailing ship, animated water, lighthouse, warehouses, crates, and simple mouse orbit/zoom/pan.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>A Sailing Ship Calling at a Harbor — Voxel Scene</title>
<style>
  html, body {
    margin: 0;
    height: 100%;
    overflow: hidden;
    background: #101b28;
  }

  canvas { display: block; }

  #ui {
    position: fixed;
    left: 12px;
    top: 12px;
    font-family: "Trebuchet MS", system-ui, sans-serif;
    color: #f5f8ff;
    font-size: 13px;
    opacity: 0.78;
    text-shadow: 0 2px 8px rgba(0,0,0,0.55);
    pointer-events: none;
  }

  #title {
    position: fixed;
    left: 12px;
    top: 32px;
    font-family: Georgia, serif;
    color: #fff;
    font-size: 22px;
    font-weight: 700;
    text-shadow: 0 3px 14px rgba(0,0,0,0.6);
    pointer-events: none;
  }

  #error {
    position: fixed;
    inset: 0;
    display: none;
    place-items: center;
    color: #fff;
    font-family: system-ui, sans-serif;
    background: rgba(10, 20, 30, 0.92);
    padding: 20px;
  }

  #error div {
    max-width: 640px;
    line-height: 1.45;
  }
</style>
</head>
<body>

<div id="ui">Drag to orbit · Scroll to zoom · Right-drag to pan</div>
<div id="title">A Sailing Ship Calling at a Harbor</div>

<div id="error">
  <div>
    <strong>Could not load Three.js.</strong><br>
    This file uses an external Three.js CDN so you need an internet connection.<br>
    Try reloading, or use a local Three.js copy if offline rendering is required.
  </div>
</div>

<script>
  function showError(message) {
    const err = document.getElementById("error");
    err.querySelector("div").innerHTML =
      "<strong>Could not load Three.js.</strong><br>" +
      "This file uses an external Three.js CDN.<br>" +
      (message ? "Details: " + message : "");
    err.style.display = "grid";
  }

  /* Main scene is created after Three.js loads. */
  function initScene() {
    if (typeof THREE === "undefined") {
      showError("THREE global not found.");
      return;
    }

    try {
      const renderer = new THREE.WebGLRenderer({ antialias: true });
      renderer.setClearColor(0x8bb8dc);
      renderer.setSize(window.innerWidth, window.innerHeight);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      document.body.appendChild(renderer.domElement);

      const scene = new THREE.Scene();
      scene.fog = new THREE.Fog(0x8bb8dc, 95, 230);

      const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 600);

      /* Simple custom orbit controls, no external controls script. */
      const target = new THREE.Vector3(14, 2.2, -2);
      let radius = 34;
      let phi = 1.02;
      let theta = 0.34;

      function updateCamera() {
        const horiz = radius * Math.sin(phi);
        const x = horiz * Math.sin(theta);
        const y = radius * Math.cos(phi);
        const z = horiz * Math.cos(theta);

        camera.position.set(target.x + x, target.y + y, target.z + z);
        camera.lookAt(target);
      }

      /* Lights */
      const hemi = new THREE.HemisphereLight(0xa9d6ff, 0x5b4730, 0.55);
      scene.add(hemi);

      const sun = new THREE.DirectionalLight(0xfff2c6, 1.15);
      sun.position.set(18, 66, 34);
      sun.castShadow = true;
      sun.shadow.mapSize.set(2048, 2048);
      sun.shadow.camera.left = -60;
      sun.shadow.camera.right = 60;
      sun.shadow.camera.top = 50;
      sun.shadow.camera.bottom = -40;
      sun.shadow.camera.near = 1;
      sun.shadow.camera.far = 250;
      sun.shadow.bias = -0.0016;

      const lightTarget = new THREE.Object3D();
      lightTarget.position.copy(target);
      scene.add(lightTarget);
      sun.target = lightTarget;
      scene.add(sun);

      const cubeGeometry = new THREE.BoxGeometry(1, 1, 1);

      const staticMat = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
      const shipMat = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
      const skyMat = new THREE.MeshBasicMaterial({ vertexColors: true, flatShading: true });

      const waterMat = new THREE.MeshPhongMaterial({
        vertexColors: true,
        flatShading: true,
        transparent: true,
        opacity: 0.86,
        depthWrite: false,
        shininess: 26,
        specular: new THREE.Color(0x5aa7bd)
      });

      const staticCubes = [];
      const shipCubes = [];
      const waterCubes = [];
      const skyCubes = [];

      function addCube(arr, x, y, z, color, sx = 1, sy = 1, sz = 1) {
        arr.push({ x, y, z, color, sx, sy, sz });
      }

      function createInstancedMesh(arr, material, castShadow = true, receiveShadow = true) {
        if (!arr.length) return null;

        const mesh = new THREE.InstancedMesh(cubeGeometry, material, arr.length);
        const dummy = new THREE.Object3D();
        const color = new THREE.Color();

        for (let i = 0; i < arr.length; i++) {
          const c = arr[i];
          dummy.position.set(c.x, c.y, c.z);
          dummy.scale.set(c.sx, c.sy, c.sz);
          dummy.rotation.set(0, 0, 0);
          dummy.updateMatrix();

          mesh.setMatrixAt(i, dummy.matrix);
          color.set(c.color);
          mesh.setColorAt(i, color);
        }

        mesh.instanceMatrix.needsUpdate = true;
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;

        mesh.castShadow = castShadow;
        mesh.receiveShadow = receiveShadow;
        return mesh;
      }

      /* Deterministic pseudo-random for stable voxel coloring */
      function hashRand(x, z) {
        let h = (x + 53) * 374761393 + (z + 61) * 668265263;
        h ^= (h >>> 13);
        h = Math.imul(h, 1274126177);
        h ^= (h >>> 16);
        return (h >>> 0) / 4294967295;
      }

      /* ======================================================
         Harbor land, quay, breakwater, buildings, details
      ====================================================== */

      // Land behind the quay.
      for (let x = 2; x <= 32; x++) {
        for (let z = -22; z <= -8; z++) {
          const r = hashRand(x, z);

          let color;
          if (z >= -10) color = "#cfbc8b";          // shoreline
          else if (r < 0.22) color = "#7fb05a";
          else if (r < 0.45) color = "#6ba350";
          else if (r < 0.68) color = "#88b262";
          else if (r < 0.82) color = "#8d7948";
          else color = "#8b8071";

          addCube(staticCubes, x, 2, z, color);
        }
      }

      // Quay / dock surface.
      for (let x = 6; x <= 26; x++) {
        for (let z = -7; z <= -4; z++) {
          const r = hashRand(x, z);
          const color =
            r < 0.12 ? "#7d786b" :
            r < 0.34 ? "#9aa194" :
            r < 0.62 ? "#a8a999" :
            r < 0.78 ? "#969a8a" :
                       "#b0b0a2";

          addCube(staticCubes, x, 2, z, color);
        }
      }

      // Quay wall dropping toward the water.
      for (let x = 6; x <= 26; x++) {
        for (let y = 0; y <= 1; y++) {
          const r = hashRand(x, y + 71);
          const color =
            r < 0.2 ? "#575e67" :
            r < 0.5 ? "#6f6a62" :
            r < 0.75 ? "#7b7369" :
                       "#8c8578";

          addCube(staticCubes, x, y, -4, color);
        }
      }

      // Bollards on the dock.
      for (let x = 8; x <= 24; x += 4) {
        addCube(staticCubes, x, 3, -5, "#5d4231", 0.55, 1, 0.55);
      }

      // Crates and barrels on the quay.
      const crateSpots = [
        [9, -6], [11, -6], [13, -6],
        [22, -6], [24, -5], [18, -5]
      ];

      for (let i = 0; i < crateSpots.length; i++) {
        const [x, z] = crateSpots[i];
        const r = hashRand(x, z);

        if (r < 0.5) {
          addCube(staticCubes, x, 2.9, z, "#916a42", 0.8, 0.8, 0.8);
          addCube(staticCubes, x + 0.2, 3.3, z + 0.2, "#c79a67", 0.4, 0.4, 0.4);
        } else {
          addCube(staticCubes, x, 2.85, z, "#6b4731", 0.75, 0.7, 0.75);
        }
      }

      // Warehouses along the harbor.
      function addBuilding(xMin, xMax, zMin, zMax, wallCubes, roofY, wallColor, roofColor) {
        for (let y = 0; y < wallCubes; y++) {
          const yy = 3 + y;

          for (let x = xMin; x <= xMax; x++) {
            for (let z = zMin; z <= zMax; z++) {
              const r = hashRand(x, z + y);
              const color =
                r < 0.18 ? "#b09067" :
                r < 0.55 ? wallColor :
                r < 0.82 ? "#c9af80" :
                           "#e0d5b9";

              addCube(staticCubes, x, yy, z, color);
            }
          }
        }

        for (let x = xMin; x <= xMax; x++) {
          for (let z = zMin; z <= zMax; z++) {
            const r = hashRand(x, z + roofY);
            const color =
              r < 0.18 ? "#843226" :
              r < 0.45 ? roofColor :
              r < 0.72 ? "#b64534" :
                         "#a23b2c";

            addCube(staticCubes, x, roofY, z, color);
          }
        }

        // Small front windows on the harbor-facing side.
        if (wallCubes >= 2) {
          const frontZ = zMax + 0.22;

          for (let x = xMin + 1; x <= xMax - 1; x += 2) {
            for (let y = 3; y <= 3 + Math.max(0, wallCubes - 1); y++) {
              const r = hashRand(x, y);
              if (r < 0.55) {
                addCube(staticCubes, x, y, frontZ, r < 0.25 ? "#dff6ff" : "#f6e9c5", 0.62, 0.55, 0.22);
              }
            }
          }
        }
      }

      addBuilding(10, 16, -14, -12, 2, 5, "#c2a775", "#bc4a34");
      addBuilding(18, 24, -13, -11, 2, 5, "#c0a472", "#a8402f");

      // Small village houses.
      addBuilding(24, 27, -20, -18, 1, 4, "#b8a57f", "#b94c36");
      addBuilding(29, 32, -19, -17, 1, 4, "#90a084", "#6f523c");

      // Chimneys.
      addCube(staticCubes, 25, 4.5, -19, "#73737a", 0.55, 0.7, 0.55);
      addCube(staticCubes, 30, 4.5, -18, "#707078", 0.55, 0.7, 0.55);

      // Trees.
      function addTree(x, z) {
        addCube(staticCubes, x, 3, z, "#5b4229", 0.45, 1, 0.45);

        const leafColors = ["#3e7e46", "#4b8c52", "#39703e", "#569861"];

        for (let i = 0; i < 4; i++) {
          const dx = (i % 2 === 0 ? -1 : 1) * (i > 1 ? 0 : 1);
          const dz = (Math.floor(i / 2) === 0 ? -1 : 1) * (i > 2 ? 0 : 1);

          addCube(
            staticCubes,
            x + dx,
            4 + (i > 1 ? 1 : 0),
            z + dz,
            leafColors[i % leafColors.length],
            1.15,
            1,
            1.15
          );
        }
      }

      addTree(5, -12);
      addTree(31, -14);
      addTree(27, -21);

      // Breakwater + lighthouse near the harbor entrance.
      for (let x = -14; x <= -6; x++) {
        for (let z = -3; z <= -1; z++) {
          const r = hashRand(x, z);

          const lowerColor =
            r < 0.2 ? "#5d646d" :
            r < 0.5 ? "#726c62" :
            r < 0.75 ? "#82796a" :
                       "#979083";

          addCube(staticCubes, x, 2, z, lowerColor);
          addCube(staticCubes, x, 3, z, "#756f62", 1, 0.9, 1);
        }
      }

      for (let y = 4; y <= 8; y++) {
        const color = (y % 2 === 0) ? "#f1f4ef" : "#cf4b3d";
        addCube(staticCubes, -10, y, -2, color, 1, 1, 1);
      }

      addCube(staticCubes, -10, 9, -2, "#ffe8a5", 1.1, 0.9, 1.1);
      const lampIndex = skyCubes.length;
      addCube(skyCubes, -10, 9.2, -2, "#ffe6a0", 1.4, 1.0, 1.4);

      /* Gangplank / bridge toward the moored ship */
      for (let z = -3; z <= -2.5; z += 0.5) {
        addCube(staticCubes, 14, 2.6, z, "#8a5a39", 0.8, 0.22, 0.72);
      }

      /* ======================================================
         Voxel sailing ship
      ====================================================== */
      const shipGroup = new THREE.Group();
      scene.add(shipGroup);

      const shipX = 14;
      const shipYBase = 0.3;
      const shipZ = -0.2;

      const hullDark = "#54331f";
      const hullUpper = "#6b442b";
      const deckTan = "#886a43";
      const cabinBrown = "#704d34";
      const mastBrown = "#5c3f2a";
      const rigDark = "#30261f";
      const sailWhite = "#eef5ea";

      // Lower hull.
      for (let x = -6; x <= 5; x++) {
        for (let z = -1; z <= 1; z++) {
          addCube(shipCubes, x, 0, z, hullDark);
        }
      }

      // Bow lower taper.
      addCube(shipCubes, 6, 0, -1, hullDark);
      addCube(shipCubes, 6, 0, 0, hullDark);
      addCube(shipCubes, 7, 0, 0, hullDark);

      // Stern lower taper.
      addCube(shipCubes, -7, 0, 0, hullDark);

      // Upper hull sides.
      for (let x = -6; x <= 7; x++) {
        for (let z = -2; z <= 2; z++) {
          addCube(shipCubes, x, 1, z, hullUpper);
        }
      }

      addCube(shipCubes, 8, 1, 0, hullUpper);
      addCube(shipCubes, 8, 1, -1, hullUpper);
      addCube(shipCubes, -8, 1, 0, hullUpper);

      // Bulwark / deck perimeter.
      for (let x = -6; x <= 7; x++) {
        addCube(shipCubes, x, 2, -2, hullDark);
        addCube(shipCubes, x, 2, 2, hullDark);
      }

      for (let z = -1; z <= 1; z++) {
        addCube(shipCubes, -6, 2, z, hullDark);
        addCube(shipCubes, 7, 2, z, hullDark);
      }

      // Deck interior.
      for (let x = -5; x <= 6; x++) {
        for (let z = -1; z <= 1; z++) {
          addCube(shipCubes, x, 2, z, deckTan);
        }
      }

      // Stern castle and bow cabin.
      for (let x = -4; x <= -3; x++) {
        for (let z = -1; z <= 1; z++) {
          addCube(shipCubes, x, 3, z, cabinBrown);
        }
      }

      for (let x = 4; x <= 5; x++) {
        for (let z = -1; z <= 1; z++) {
          addCube(shipCubes, x, 3, z, cabinBrown);
        }
      }

      // Figurehead.
      addCube(shipCubes, 8.2, 1.2, 0, "#d9e4df", 0.45, 0.7, 0.3);

      // Bowsprit.
      addCube(shipCubes, 9, 3.2, 0, mastBrown, 2.2, 0.25, 0.25);

      // Mast helpers.
      function addMast(x, topY) {
        for (let y = 3; y < topY; y += 0.8) {
          addCube(shipCubes, x, y, 0, mastBrown, 0.3, 0.8, 0.3);
        }
      }

      function addSquareSail(mastX, yardY, yardW, sailW) {
        for (let z = -yardW; z <= yardW; z++) {
          addCube(shipCubes, mastX, yardY, z, mastBrown, 0.22, 0.2, 0.95);
        }

        for (let z = -sailW; z <= sailW; z++) {
          addCube(shipCubes, mastX, yardY - 0.5, z, sailWhite, 0.2, 0.8, 0.95);
          addCube(shipCubes, mastX, yardY - 1.3, z, sailWhite, 0.2, 0.8, 0.95);
        }
      }

      function addForeAftSail(mastX, gaffY, sailY) {
        addCube(shipCubes, mastX, gaffY, 0, mastBrown, 2.8, 0.22, 0.22);

        for (let x = mastX - 2; x <= mastX + 1; x++) {
          addCube(shipCubes, x, sailY, 0, sailWhite, 1, 0.8, 0.28);
          addCube(shipCubes, x, sailY - 0.8, 0, sailWhite, 1, 0.8, 0.28);
        }
      }

      function addLine(arr, x1, y1, z1, x2, y2, z2, color, steps, sx = 0.18, sy = 0.18, sz = 0.18) {
        for (let i = 0; i <= steps; i++) {
          const t = i / steps;

          addCube(
            arr,
            x1 + (x2 - x1) * t,
            y1 + (y2 - y1) * t,
            z1 + (z2 - z1) * t,
            color,
            sx,
            sy,
            sz
          );
        }
      }

      addMast(0, 12.2);   // mainmast
      addMast(3, 10.2);   // foremast
      addMast(-3, 9.2);   // mizzen

      addCube(shipCubes, 0, 12.25, 0, "#d53a2e", 0.45, 0.45, 0.45);
      addCube(shipCubes, 3, 10.25, 0, "#f2f6ef", 0.42, 0.42, 0.42);
      addCube(shipCubes, -3, 9.25, 0, "#3a65a1", 0.42, 0.42, 0.42);

      // Square sails.
      addSquareSail(0, 10, 3, 3);
      addSquareSail(0, 7, 3, 3);
      addSquareSail(0, 4.6, 2, 2);

      addSquareSail(3, 8, 2, 2);
      addSquareSail(3, 5.8, 2, 2);

      addForeAftSail(-3, 7, 6);

      // Rigging.
      addLine(shipCubes, 10.1, 3.2, 0, 0, 10.4, 0, rigDark, 6, 0.16, 0.16, 0.16);
      addLine(shipCubes, 10.1, 3.2, 0, 3, 8.2, 0, rigDark, 5, 0.16, 0.16, 0.16);
      addLine(shipCubes, 0, 10.4, 0, 3, 8.2, 0, rigDark, 4, 0.16, 0.16, 0.16);
      addLine(shipCubes, 0, 10.4, 0, -3, 7.3, 0, rigDark, 4, 0.16, 0.16, 0.16);

      addLine(shipCubes, 0, 9, 0, -2, 3, -2, rigDark, 4, 0.15, 0.15, 0.15);
      addLine(shipCubes, 0, 9, 0, 2, 3, 2, rigDark, 4, 0.15, 0.15, 0.15);

      addLine(shipCubes, 3, 8, 0, -2, 3, -2, rigDark, 3, 0.15, 0.15, 0.15);
      addLine(shipCubes, 3, 8, 0, 2, 3, 2, rigDark, 3, 0.15, 0.15, 0.15);

      addLine(shipCubes, -3, 7.4, 0, -2, 3, -2, rigDark, 3, 0.15, 0.15, 0.15);
      addLine(shipCubes, -3, 7.4, 0, 2, 3, 2, rigDark, 3, 0.15, 0.15, 0.15);

      // A few deck crates.
      addCube(shipCubes, 2, 2.7, 0, "#9c6f47", 0.6, 0.5, 0.6);
      addCube(shipCubes, -2, 2.7, 0, "#8d6040", 0.55, 0.5, 0.55);

      const shipMesh = createInstancedMesh(shipCubes, shipMat, true, true);
      if (shipMesh) {
        shipMesh.renderOrder = 1;
        shipGroup.add(shipMesh);
      }

      shipGroup.position.set(shipX, shipYBase, shipZ);

      /* ======================================================
         Animated water
      ====================================================== */
      const waterXMin = -34;
      const waterXMax = 34;
      const waterZMin = -3;
      const waterZMax = 24;
      const waterStep = 2;

      for (let x = waterXMin; x <= waterXMax; x += waterStep) {
        for (let z = waterZMin; z <= waterZMax; z += waterStep) {
          const r = hashRand(x, z);

          const shoreness = Math.max(0, Math.min(1, (z + 4) / 8));
          const lightness = 0.32 + shoreness * 0.11 + r * 0.07;
          const hue = 0.59;
          const sat = 0.27 + r * 0.08;

          const color = new THREE.Color();
          color.setHSL(hue, sat, lightness);

          const baseY = -0.32 + (r - 0.5) * 0.12;
          const phase = r * Math.PI * 2;

          waterCubes.push({
            x,
            z,
            baseY,
            phase,
            sx: 2.05,
            sy: 0.68,
            sz: 2.05,
            color: color.getHexString()
          });
        }
      }

      const waterMesh = createInstancedMesh(
        waterCubes.map(c => ({
          x: c.x,
          y: c.baseY,
          z: c.z,
          color: c.color,
          sx: c.sx,
          sy: c.sy,
          sz: c.sz
        })),
        waterMat,
        false,
        false
      );

      if (waterMesh) {
        waterMesh.renderOrder = 2;
        scene.add(waterMesh);
      }

      const skyMesh = createInstancedMesh(skyCubes, skyMat, false, false);
      if (skyMesh) {
        scene.add(skyMesh);
      }

      const staticMesh = createInstancedMesh(staticCubes, staticMat, true, true);
      if (staticMesh) {
        staticMesh.renderOrder = 0;
        scene.add(staticMesh);
      }

      updateCamera();

      /* ======================================================
         Mouse / touch controls
      ====================================================== */
      const dom = renderer.domElement;

      dom.addEventListener("contextmenu", (e) => e.preventDefault());

      let dragging = false;
      let dragButton = 0;
      let lastX = 0;
      let lastY = 0;

      const pointers = new Map();
      let pinchLastDist = 0;

      function distance2(p1, p2) {
        const dx = p1.x - p2.x;
        const dy = p1.y - p2.y;
        return dx * dx + dy * dy;
      }

      dom.addEventListener("pointerdown", (e) => {
        pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });

        if (pointers.size === 2) {
          const pts = [...pointers.values()];
          pinchLastDist = distance2(pts[0], pts[1]);
        }

        dragging = true;
        dragButton = e.button;
        lastX = e.clientX;
        lastY = e.clientY;

        try {
          dom.setPointerCapture(e.pointerId);
        } catch (err) {}
      });

      dom.addEventListener("pointermove", (e) => {
        const p = pointers.get(e.pointerId);

        if (pointers.size === 2 && p) {
          p.x = e.clientX;
          p.y = e.clientY;

          const pts = [...pointers.values()];
          const dist = distance2(pts[0], pts[1]);

          if (pinchLastDist > 0) {
            const ratio = dist / pinchLastDist;
            radius = Math.max(8, Math.min(130, radius * ratio));
          }

          pinchLastDist = dist;
          return;
        }

        if (!dragging || !p) return;

        const dx = e.clientX - lastX;
        const dy = e.clientY - lastY;

        lastX = e.clientX;
        lastY = e.clientY;

        if (dragButton === 2) {
          const right = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion);
          const up = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion);

          const panSpeed = radius * 0.0018;

          target.addScaledVector(right, dx * panSpeed);
          target.addScaledVector(up, dy * panSpeed);

          target.x = Math.max(-50, Math.min(70, target.x));
          target.z = Math.max(-35, Math.min(45, target.z));
          target.y = Math.max(-4, Math.min(22, target.y));
        } else {
          theta += dx * 0.0055;
          phi += dy * 0.0045;

          phi = Math.max(0.22, Math.min(1.38, phi));
        }

        updateCamera();
      });

      function releasePointer(e) {
        pointers.delete(e.pointerId);

        if (pointers.size === 0) {
          dragging = false;
          pinchLastDist = 0;
        }

        try {
          dom.releasePointerCapture(e.pointerId);
        } catch (err) {}
      }

      dom.addEventListener("pointerup", releasePointer);
      dom.addEventListener("pointercancel", releasePointer);

      dom.addEventListener("wheel", (e) => {
        e.preventDefault();

        if (e.deltaY > 0) {
          radius *= 1.08;
        } else {
          radius *= 0.92;
        }

        radius = Math.max(8, Math.min(130, radius));
        updateCamera();
      }, { passive: false });

      /* Resize */
      window.addEventListener("resize", () => {
        renderer.setSize(window.innerWidth, window.innerHeight);
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
      });

      /* ======================================================
         Animation loop
      ====================================================== */
      const waterDummy = new THREE.Object3D();
      const waveColor = new THREE.Color();

      function animate(timeMs) {
        const t = timeMs * 0.001;

        // Ship gently bobbing and rocking.
        shipGroup.position.y = shipYBase + Math.sin(t * 0.85) * 0.16;
        shipGroup.rotation.z = Math.sin(t * 0.32) * 0.022;
        shipGroup.rotation.x = Math.sin(t * 0.21) * 0.012;

        // Water waves.
        if (waterMesh) {
          for (let i = 0; i < waterCubes.length; i++) {
            const c = waterCubes[i];

            const wave =
              Math.sin(t * 1.15 + c.phase) * 0.22 +
              Math.cos(t * 0.72 + c.phase * 1.35) * 0.11;

            waterDummy.position.set(c.x, c.baseY + wave, c.z);
            waterDummy.scale.set(c.sx, c.sy, c.sz);
            waterDummy.rotation.set(0, 0, 0);
            waterDummy.updateMatrix();

            waterMesh.setMatrixAt(i, waterDummy.matrix);

            const brightness = 0.40 + 0.10 * Math.sin(t * 1.7 + c.phase * 2);
            waveColor.setHSL(0.59, 0.29, Math.max(0.22, Math.min(0.56, brightness)));
            waterMesh.setColorAt(i, waveColor);
          }

          waterMesh.instanceMatrix.needsUpdate = true;
          if (waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate = true;
        }

        // Lighthouse lamp pulse.
        if (skyMesh && lampIndex !== undefined) {
          const pulse = 0.62 + 0.18 * Math.sin(t * 2.6);
          const lampColor = new THREE.Color();
          lampColor.setHSL(0.13, 0.82, Math.max(0.35, Math.min(0.78, pulse)));
          skyMesh.setColorAt(lampIndex, lampColor);

          if (skyMesh.instanceColor) skyMesh.instanceColor.needsUpdate = true;
        }

        updateCamera();
        renderer.render(scene, camera);
      }

      renderer.setAnimationLoop(animate);
    } catch (err) {
      showError(err && err.message ? err.message : String(err));
    }
  }

  /* Load Three.js from fallback CDNs. */
  (function loadThree() {
    const sources = [
      "https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js",
      "https://unpkg.com/three@0.128.0/build/three.min.js",
      "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"
    ];

    let index = 0;

    function tryNext() {
      if (index >= sources.length) {
        showError("All CDN sources failed.");
        return;
      }

      const script = document.createElement("script");
      script.src = sources[index];

      script.onload = () => {
        if (typeof THREE !== "undefined") {
          initScene();
        } else {
          index++;
          tryNext();
        }
      };

      script.onerror = () => {
        index++;
        tryNext();
      };

      document.head.appendChild(script);
    }

    tryNext();
  })();
</script>

</body>
</html>
```