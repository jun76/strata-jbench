Paste this into a single file like `voxel-harbor.html` and open it in Chrome. It uses Three.js from a CDN and supports mouse orbit/zoom/pan.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Voxel Harbor — Sailing Ship Calling at Port</title>
  <style>
    html, body {
      height: 100%;
      margin: 0;
      overflow: hidden;
      background: #9fd8ff;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    #hud {
      position: fixed;
      top: 14px;
      left: 14px;
      padding: 10px 14px;
      border-radius: 10px;
      background: rgba(15, 35, 55, 0.72);
      color: #fff;
      font-size: 13px;
      line-height: 1.35;
      pointer-events: none;
      backdrop-filter: blur(4px);
      box-shadow: 0 4px 16px rgba(0,0,0,0.18);
    }
    #hud strong {
      display: block;
      font-size: 15px;
      margin-bottom: 3px;
    }
  </style>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
  <div id="hud">
    <strong>Sailing ship calling at a harbor</strong>
    Drag: orbit &nbsp;•&nbsp; Scroll: zoom &nbsp;•&nbsp; Right-drag: pan
  </div>

  <script>
  (() => {
    if (!window.THREE || !THREE.OrbitControls) {
      document.getElementById("hud").innerHTML =
        "Three.js could not load. Open this file in Chrome with an internet connection.";
      return;
    }

    const scene = new THREE.Scene();
    scene.background = new THREE.Color("#9fd8ff");
    scene.fog = new THREE.Fog("#9fd8ff", 58, 120);

    const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 200);
    camera.position.set(30, 20, 34);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(innerWidth, innerHeight);
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    document.body.appendChild(renderer.domElement);

    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 4, -1);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.minDistance = 14;
    controls.maxDistance = 82;
    controls.maxPolarAngle = Math.PI * 0.49;
    controls.update();

    const hemi = new THREE.HemisphereLight(0xd9f0ff, 0x55735e, 0.75);
    scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xfff2d6, 1.25);
    sun.position.set(28, 42, 24);
    sun.target.position.set(0, 0, -3);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -50;
    sun.shadow.camera.right = 50;
    sun.shadow.camera.top = 50;
    sun.shadow.camera.bottom = -50;
    sun.shadow.camera.near = 1;
    sun.shadow.camera.far = 120;
    sun.shadow.bias = -0.0004;
    scene.add(sun);
    scene.add(sun.target);

    const unitBox = new THREE.BoxGeometry(1, 1, 1);
    const solidMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.92,
      metalness: 0.0
    });
    const waterMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.55,
      metalness: 0.05
    });

    const dummy = new THREE.Object3D();

    let seed = 4324322231;
    function rand() {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 4294967296;
    }
    function pick(arr) {
      return arr[Math.floor(rand() * arr.length)];
    }

    class VoxelBuilder {
      constructor() {
        this.blocks = [];
      }
      add(x, y, z, w, h, d, color) {
        if (w <= 0 || h <= 0 || d <= 0) return;
        this.blocks.push({ x, y, z, w, h, d, color: new THREE.Color(color) });
      }
      cube(x, y, z, size, color) {
        this.add(x, y, z, size, size, size, color);
      }
      toMesh(material = solidMat) {
        const mesh = new THREE.InstancedMesh(unitBox, material, this.blocks.length);
        mesh.castShadow = true;
        mesh.receiveShadow = true;

        for (let i = 0; i < this.blocks.length; i++) {
          const b = this.blocks[i];
          dummy.position.set(b.x + b.w / 2, b.y + b.h / 2, b.z + b.d / 2);
          dummy.scale.set(
            Math.max(0.01, b.w * 0.996),
            Math.max(0.01, b.h * 0.996),
            Math.max(0.01, b.d * 0.996)
          );
          dummy.updateMatrix();
          mesh.setMatrixAt(i, dummy.matrix);
          mesh.setColorAt(i, b.color);
        }
        mesh.instanceMatrix.needsUpdate = true;
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
        return mesh;
      }
    }

    function addRod(b, p1, p2, color, thickness = 0.1, step = 0.35) {
      const dx = p2.x - p1.x;
      const dy = p2.y - p1.y;
      const dz = p2.z - p1.z;
      const len = Math.sqrt(dx * dx + dy * dy + dz * dz);
      const n = Math.max(1, Math.ceil(len / step));

      for (let i = 0; i <= n; i++) {
        const t = i / n;
        b.add(
          p1.x + dx * t - thickness / 2,
          p1.y + dy * t - thickness / 2,
          p1.z + dz * t - thickness / 2,
          thickness,
          thickness,
          thickness,
          color
        );
      }
    }

    const stoneColors = ["#879198", "#9aa3a8", "#78838a", "#a8b0b4"];
    const cobbleColors = ["#969994", "#8d918c", "#a5a7a1", "#828782"];
    const woodColors = ["#c38f59", "#b9824e", "#c99a66", "#ad7747"];

    function buildBollard(b, x, z) {
      b.add(x - 0.35, 1.36, z - 0.35, 0.70, 0.25, 0.70, "#575e63");
      b.add(x - 0.22, 1.61, z - 0.22, 0.44, 0.75, 0.44, "#333a3f");
      b.add(x - 0.38, 2.36, z - 0.38, 0.76, 0.22, 0.76, "#333a3f");
      b.add(x - 0.58, 2.20, z - 0.15, 1.16, 0.18, 0.30, "#333a3f");
    }

    function buildCrate(b, x, y, z, s = 1.2) {
      b.add(x, y, z, s, s, s, "#c58d4d");
      const e = 0.12;
      b.add(x, y, z, s, e, s, "#8b5a2b");
      b.add(x, y + s - e, z, s, e, s, "#8b5a2b");
      b.add(x, y, z, s, s, e, "#9b6632");
      b.add(x, y, z + s - e, s, s, e, "#9b6632");
      b.add(x, y, z, e, s, s, "#9b6632");
      b.add(x, y + s - e, z, e, s, s, "#9b6632");
      addRod(
        b,
        { x: x + 0.16, y: y + 0.16, z: z + s + 0.02 },
        { x: x + s - 0.16, y: y + s - 0.16, z: z + s + 0.02 },
        "#6e4725",
        0.09,
        0.25
      );
    }

    function buildBarrel(b, x, y, z) {
      b.add(x, y, z, 0.8, 1.15, 0.8, "#7c4d2d");
      b.add(x, y + 0.23, z, 0.84, 0.12, 0.84, "#3c3a38");
      b.add(x, y + 0.80, z, 0.84, 0.12, 0.84, "#3c3a38");
      b.add(x + 0.05, y + 1.15, z + 0.05, 0.70, 0.10, 0.70, "#5c3923");
    }

    function frontWindow(b, x, y, z) {
      b.add(x, y, z, 1.05, 1.25, 0.10, "#3b3935");
      b.add(x + 0.15, y + 0.15, z + 0.04, 0.75, 0.95, 0.08, "#8dc9ea");
      b.add(x + 0.48, y + 0.15, z + 0.10, 0.09, 0.95, 0.05, "#3b3935");
      b.add(x + 0.15, y + 0.58, z + 0.10, 0.75, 0.09, 0.05, "#3b3935");
    }

    function sideWindow(b, x, y, z) {
      b.add(x, y, z, 0.10, 1.20, 1.00, "#3b3935");
      b.add(x + 0.04, y + 0.15, z + 0.15, 0.08, 0.90, 0.70, "#8dc9ea");
      b.add(x + 0.10, y + 0.15, z + 0.46, 0.05, 0.90, 0.08, "#3b3935");
    }

    function buildBuilding(b, x, z, w, d, h, wall, roof, opts = {}) {
      const base = 1.34;
      const wallBase = base + 0.35;

      b.add(x - 0.35, base, z - 0.35, w + 0.70, 0.35, d + 0.70, "#787e82");
      b.add(x, wallBase, z, w, h - 0.35, d, wall);

      // Voxel brick texture on visible facades
      for (let yy = 0; yy < h - 0.35; yy += 0.55) {
        const hh = Math.min(0.50, h - 0.35 - yy);
        if (hh <= 0) continue;

        for (let xx = 0; xx < w; xx += 1.20) {
          const ww = Math.min(1.12, w - xx);
          b.add(x + xx + 0.04, wallBase + yy, z + d, ww, hh, 0.07, pick(["#c06b58", "#ad5a49", "#cb7862"]));
          b.add(x + xx + 0.04, wallBase + yy, z - 0.07, ww, hh, 0.07, pick(["#9c5547", "#ae6252", "#c06b58"]));
        }
        for (let zz = 0; zz < d; zz += 1.20) {
          const dd = Math.min(1.12, d - zz);
          b.add(x - 0.07, wallBase + yy, z + zz + 0.04, 0.07, hh, dd, pick(["#9c5547", "#ae6252", "#c06b58"]));
          b.add(x + w, wallBase + yy, z + zz + 0.04, 0.07, hh, dd, pick(["#c06b58", "#ad5a49", "#cb7862"]));
        }
      }

      // Corner stone trim
      b.add(x - 0.12, wallBase, z - 0.12, 0.24, h - 0.35, 0.24, "#6d7275");
      b.add(x + w - 0.12, wallBase, z - 0.12, 0.24, h - 0.35, 0.24, "#6d7275");
      b.add(x - 0.12, wallBase, z + d - 0.12, 0.24, h - 0.35, 0.24, "#6d7275");
      b.add(x + w - 0.12, wallBase, z + d - 0.12, 0.24, h - 0.35, 0.24, "#6d7275");

      // Front door
      b.add(x + w / 2 - 0.80, wallBase, z + d + 0.08, 1.60, 2.30, 0.12, "#5c3724");
      b.add(x + w / 2 - 0.65, wallBase + 0.15, z + d + 0.16, 1.30, 2.00, 0.06, "#76472d");
      b.add(x + w / 2 + 0.35, wallBase + 1.10, z + d + 0.22, 0.14, 0.14, 0.08, "#e3c26a");

      // Front windows
      const rows = Math.floor((h - 1.8) / 2.4);
      for (let r = 0; r < rows; r++) {
        const y = wallBase + 2.2 + r * 2.4;
        if (y + 1.4 > base + h) continue;
        for (let wx = x + 1.25; wx < x + w - 1.10; wx += 3.10) {
          if (r === 0 && Math.abs(wx + 0.5 - (x + w / 2)) < 1.25) continue;
          frontWindow(b, wx, y, z + d + 0.08);
        }
      }

      // Side windows
      for (let zz = z + 2; zz < z + d - 1.0; zz += 3.0) {
        for (let r = 0; r < rows; r++) {
          const y = wallBase + 2.1 + r * 2.4;
          if (y + 1.4 > base + h) continue;
          sideWindow(b, x + w + 0.02, y, zz);
        }
      }

      // Stepped gabled roof
      const roofLevels = Math.ceil(d / 2) + 1;
      for (let l = 0; l < roofLevels; l++) {
        const zz = z - 0.45 + l;
        const dd = d + 0.90 - 2 * l;
        if (dd < 0.6) break;
        b.add(x - 0.45, base + h + l, zz, w + 0.90, 0.62, dd, roof);
      }

      if (opts.chimney) {
        const cx = x + w * 0.72;
        const cz = z + d * 0.35;
        b.add(cx, base + h + roofLevels - 0.8, cz, 1.20, 2.70, 1.20, "#805346");
        b.add(cx - 0.15, base + h + roofLevels + 1.9, cz - 0.15, 1.50, 0.30, 1.50, "#5c4139");
      }
    }

    function buildLighthouse(b, cx, cz) {
      const startY = 1.76;
      const levelH = 0.90;

      b.add(cx - 2.5, 1.36, cz - 2.5, 5.0, 0.40, 5.0, "#6c757b");

      for (let level = 0; level < 11; level++) {
        const width = level < 2 ? 4 : 3;
        const stripe = level % 4 < 2 ? "#f4f0e7" : "#d44b3c";
        const y = startY + level * levelH;
        b.add(cx - width / 2, y, cz - width / 2, width, levelH, width, stripe);

        if (level >= 2 && level % 3 === 0) {
          b.add(cx - 0.45, y + 0.25, cz + width / 2, 0.90, 0.42, 0.08, "#253846");
        }
      }

      const platformY = startY + 11 * levelH;
      b.add(cx - 2.10, platformY, cz - 2.10, 4.20, 0.35, 4.20, "#3f4549");

      const lanternY = platformY + 0.35;
      b.add(cx - 1.20, lanternY, cz - 1.20, 2.40, 2.00, 2.40, "#ffe08a");

      b.add(cx - 1.25, lanternY, cz - 1.25, 0.25, 2.00, 0.25, "#30363a");
      b.add(cx + 1.00, lanternY, cz - 1.25, 0.25, 2.00, 0.25, "#30363a");
      b.add(cx - 1.25, lanternY, cz + 1.00, 0.25, 2.00, 0.25, "#30363a");
      b.add(cx + 1.00, lanternY, cz + 1.00, 0.25, 2.00, 0.25, "#30363a");

      b.add(cx - 1.60, lanternY + 2.00, cz - 1.60, 3.20, 0.45, 3.20, "#c94b3c");
      b.add(cx - 1.10, lanternY + 2.45, cz - 1.10, 2.20, 0.45, 2.20, "#c94b3c");
      b.add(cx - 0.50, lanternY + 2.90, cz - 0.50, 1.00, 0.45, 1.00, "#c94b3c");
      b.add(cx - 0.14, lanternY + 3.35, cz - 0.14, 0.28, 0.65, 0.28, "#30363a");
    }

    function buildPier(b) {
      const x0 = 22, x1 = 26, z0 = -5, z1 = 11;

      for (const z of [-4, 0, 4, 8, 10]) {
        b.add(x0 + 0.1, -0.8, z, 0.55, 2.0, 0.55, "#4d2f1e");
        b.add(x1 - 0.65, -0.8, z, 0.55, 2.0, 0.55, "#4d2f1e");
      }

      b.add(x0, 1.20, z0, x1 - x0, 0.16, z1 - z0, "#b98b5a");
      for (let z = -4.6; z < 11; z += 0.8) {
        b.add(x0, 1.36, z, x1 - x0, 0.035, 0.06, "#704c2f");
      }

      const railPosts = [-3, 2, 7, 10];
      for (const z of railPosts) {
        b.add(x1 - 0.35, 1.36, z, 0.30, 0.90, 0.30, "#5a3520");
      }
      for (let i = 0; i < railPosts.length - 1; i++) {
        addRod(
          b,
          { x: x1 - 0.20, y: 2.10, z: railPosts[i] },
          { x: x1 - 0.20, y: 2.10, z: railPosts[i + 1] },
          "#d8c69c",
          0.09,
          0.35
        );
      }
    }

    function buildRowboat(b, cx, cz) {
      for (let iz = -2; iz <= 2; iz++) {
        const hw = Math.abs(iz) === 2 ? 1 : 2;
        b.add(cx - hw, -0.25, cz + iz, hw * 2, 0.45, 0.98, "#5c3924");
        b.add(cx - hw, 0.20, cz + iz, hw * 2, 0.45, 0.98, "#9a6239");
        b.add(cx - hw + 0.20, 0.65, cz + iz, hw * 2 - 0.40, 0.12, 0.90, "#d0a36b");
      }
      b.add(cx - 1.5, 0.77, cz - 0.7, 3.0, 0.16, 0.35, "#c38b4a");
      b.add(cx - 1.5, 0.77, cz + 0.6, 3.0, 0.16, 0.35, "#c38b4a");
      addRod(b, { x: cx - 2.5, y: 0.9, z: cz }, { x: cx + 2.5, y: 0.9, z: cz - 0.5 }, "#7c4b2a", 0.12, 0.35);
    }

    function buildCrane(b, x, z) {
      b.add(x - 1.20, 1.36, z - 1.20, 2.40, 0.35, 2.40, "#7b8388");

      b.add(x - 0.25, 1.71, z - 0.25, 0.50, 6.20, 0.50, "#7c4b2a");
      addRod(b, { x, y: 2.0, z: z - 1.0 }, { x, y: 6.6, z }, "#6e4328", 0.28, 0.35);
      addRod(b, { x, y: 2.0, z: z + 1.0 }, { x, y: 6.6, z }, "#6e4328", 0.28, 0.35);

      const tip = { x, y: 8.20, z: z + 6.20 };
      addRod(b, { x, y: 6.6, z }, tip, "#8a552e", 0.36, 0.35);
      addRod(b, tip, { x, y: 4.2, z: z - 2.5 }, "#4f3724", 0.10, 0.35);

      b.add(x - 0.35, 7.90, tip.z - 0.35, 0.70, 0.70, 0.70, "#3b3d40");
      addRod(b, { x, y: 8.0, z: tip.z }, { x, y: 4.90, z: tip.z }, "#3b2c20", 0.09, 0.35);

      buildCrate(b, x - 0.70, 3.60, tip.z - 0.70, 1.40);
    }

    function buildGangplank(b) {
      const x = 3.0;
      for (let i = 0; i <= 7; i++) {
        const t = i / 7;
        const z = -5.0 + t * 3.5;
        const y = 1.36 + t * 1.65;

        b.add(x, y, z, 2.0, 0.22, 0.56, "#c49358");
        b.add(x, y + 0.22, z + 0.02, 2.0, 0.035, 0.06, "#704c2f");

        if (i % 2 === 0) {
          b.add(x + 0.05, y + 0.22, z, 0.18, 0.70, 0.18, "#5a3520");
          b.add(x + 1.77, y + 0.22, z, 0.18, 0.70, 0.18, "#5a3520");
        }
      }
      addRod(b, { x: x + 0.14, y: 2.15, z: -5.0 }, { x: x + 0.14, y: 3.85, z: -1.5 }, "#d8c69c", 0.08, 0.3);
      addRod(b, { x: x + 1.86, y: 2.15, z: -5.0 }, { x: x + 1.86, y: 3.85, z: -1.5 }, "#d8c69c", 0.08, 0.3);
    }

    function buildHarbor(b) {
      // Shore and cobbled road
      b.add(-34, -0.6, -30, 68, 1.8, 19, "#7d9673");
      b.add(-34, 1.20, -14.2, 68, 0.14, 3.2, "#9b9d97");
      for (let x = -34; x < 34; x += 2) {
        b.add(x, 1.34, -14.05, 1.85, 0.04, 0.90, pick(cobbleColors));
        b.add(x + 1, 1.34, -12.15, 1.85, 0.04, 0.90, pick(cobbleColors));
      }

      // Stone quay wall
      b.add(-34, -0.8, -11, 68, 2.0, 6, "#6c757b");
      for (let row = 0; row < 4; row++) {
        const y = -0.65 + row * 0.46;
        const off = (row % 2) * 0.35;
        for (let x = -34; x < 34; x += 1) {
          if (x + off + 0.95 > 34) continue;
          b.add(x + off, y, -4.98, 0.94, 0.42, 0.12, pick(stoneColors));
        }
      }

      // Quay wooden top
      b.add(-34, 1.20, -10.9, 68, 0.16, 5.7, "#b88b5c");
      for (let z = -10.4; z < -5.2; z += 0.8) {
        b.add(-34, 1.36, z, 68, 0.035, 0.06, "#704c2f");
      }
      for (let x = -34; x < 34; x += 4) {
        for (let z = -10.4; z < -5.2; z += 0.8) {
          b.add(x, 1.36, z + 0.05, 0.05, 0.035, 0.70, "#8c623d");
        }
      }

      // Fenders and mooring bollards
      for (let x = -32; x <= 32; x += 4) {
        b.add(x, -0.35, -4.95, 0.45, 1.55, 0.35, "#4a2e1e");
      }
      for (const x of [-24, -10, 12, 24]) buildBollard(b, x, -5.6);

      // Lighthouse
      buildLighthouse(b, -28, -8.5);

      // Harbor warehouses
      buildBuilding(b, -21, -25, 14, 11, 8, "#b85f4c", "#6d3b32", { chimney: true });
      buildBuilding(b, 0, -25, 14, 10, 7, "#d9c79e", "#3e5a73", { chimney: false });
      buildBuilding(b, 18, -24, 11, 9, 6, "#9aa7a3", "#b45a3a", { chimney: true });

      // Cargo stacks and barrels
      buildCrate(b, -16.0, 1.36, -8.5, 1.3);
      buildCrate(b, -14.5, 1.36, -8.5, 1.3);
      buildCrate(b, -15.2, 2.66, -8.5, 1.2);
      buildCrate(b, -1.0, 1.36, -9.0, 1.4);
      buildCrate(b, 0.5, 1.36, -9.0, 1.4);
      buildCrate(b, 10.5, 1.36, -8.5, 1.3);
      buildCrate(b, 10.5, 2.66, -8.5, 1.2);
      buildBarrel(b, 8.0, 1.36, -9.2);
      buildBarrel(b, 8.9, 1.36, -9.2);
      buildBarrel(b, 15.5, 1.36, -8.6);

      // Cargo crane lifting a crate aboard
      buildCrane(b, -5, -7.5);

      // Side pier and little rowboat
      buildPier(b);
      buildRowboat(b, 28.5, 10.5);

      // Gangplank to ship
      buildGangplank(b);

      // Mooring lines from quay to ship
      addRod(b, { x: -10, y: 2.35, z: -5.6 }, { x: -10, y: 2.9, z: -0.5 }, "#3b3026", 0.09, 0.4);
      addRod(b, { x: 12, y: 2.35, z: -5.6 }, { x: 13.5, y: 2.9, z: 1.2 }, "#3b3026", 0.09, 0.4);
    }

    function buildMast(b, x, y0, top, thick) {
      b.add(x - thick / 2, y0, -thick / 2, thick, top - y0, thick, "#70462a");
      b.add(x - thick / 2 - 0.05, y0 + 0.55, -thick / 2 - 0.05, thick + 0.10, 0.22, thick + 0.10, "#4c2f1d");
    }

    function buildSquareSail(b, mastX, yBottom, yTop, halfZ, desiredBlock, baseColor) {
      const rows = Math.max(2, Math.ceil((yTop - yBottom) / desiredBlock));
      const stepY = (yTop - yBottom) / rows;

      // Yards
      b.add(mastX - 0.16, yTop, -halfZ - 0.70, 0.34, 0.28, 2 * halfZ + 1.40, "#5b3722");
      b.add(mastX - 0.16, yBottom - 0.30, -halfZ - 0.60, 0.34, 0.28, 2 * halfZ + 1.20, "#5b3722");

      for (let r = 0; r < rows; r++) {
        const y = yBottom + r * stepY;
        const t = r / (rows - 1);
        const trim = (r === 0 ? 0.55 : 0) + (r === rows - 1 ? 0.35 : 0);
        const hz = Math.max(0.4, halfZ - trim);
        const cols = Math.max(2, Math.floor((2 * hz) / 0.82));
        const stepZ = (2 * hz) / cols;

        for (let c = 0; c < cols; c++) {
          const z = -hz + c * stepZ;
          const norm = z / halfZ;
          const bulge = 0.12 + 0.88 * (1 - norm * norm) + 0.12 * Math.sin(t * Math.PI);
          const seam = c % 4 === 0 || r % 3 === 0;
          b.add(
            mastX + bulge,
            y,
            z,
            0.24,
            stepY * 0.94,
            stepZ * 0.92,
            seam ? "#e8dec6" : baseColor
          );
        }
      }
    }

    function buildLateenSail(b, mastX, yBottom, yTop, halfZ) {
      const rows = 8;
      const stepY = (yTop - yBottom) / rows;

      for (let r = 0; r < rows; r++) {
        const y = yBottom + r * stepY;
        const t = r / (rows - 1);
        const hz = halfZ * (1 - 0.82 * t);
        const cols = Math.max(2, Math.floor((2 * hz) / 0.75));
        const stepZ = (2 * hz) / cols;

        for (let c = 0; c < cols; c++) {
          const z = -hz + c * stepZ;
          const norm = z / halfZ;
          const bulge = 0.14 + 0.65 * (1 - norm * norm);
          b.add(
            mastX + bulge,
            y,
            z,
            0.22,
            stepY * 0.94,
            stepZ * 0.92,
            c % 4 === 0 ? "#e6dac0" : "#f4ebd5"
          );
        }
      }

      addRod(
        b,
        { x: mastX, y: yTop, z: -halfZ },
        { x: mastX, y: yBottom, z: halfZ },
        "#5a3520",
        0.25,
        0.35
      );
    }

    function buildShip(b) {
      const half = [
        2,3,4,4, 5,5,5,5,5,5,5,5,5,5,5,5,5,5,
        4,4,3,3,2,1,1,1
      ];

      const hullColors = ["#3b2418", "#5b3121", "#8a4a2c", "#b46a38"];
      const factors = [0.45, 0.70, 0.90, 1.0];

      for (let xi = -12; xi <= 13; xi++) {
        const hw = half[xi + 12];

        // Hull layers
        for (let layer = 0; layer < 4; layer++) {
          let lh = Math.round(hw * factors[layer]);
          if (hw === 1 && layer === 0) lh = 0;
          if (lh <= 0) continue;

          const y = -1 + layer;
          for (let z = -lh; z < lh; z++) {
            b.add(xi, y, z, 1, 1, 1, hullColors[layer]);
          }
        }

        // Gold decorative hull stripe
        if (hw > 0) {
          b.add(xi, 2.35, -hw - 0.03, 1, 0.28, 0.08, "#e6bc67");
          b.add(xi, 2.35, hw, 1, 0.28, 0.08, "#e6bc67");
        }

        // Deck planks
        for (let z = -hw; z < hw; z++) {
          b.add(xi, 3.00, z, 0.98, 0.22, 0.96, pick(woodColors));
        }

        // Deck rails, leaving a gap for the gangplank
        if (hw > 0) {
          if (!(xi >= 2 && xi <= 4)) {
            b.add(xi, 3.22, -hw - 0.12, 1, 0.34, 0.22, "#4d2f1d");
          }
          b.add(xi, 3.22, hw - 0.10, 1, 0.34, 0.22, "#4d2f1d");
        }
      }

      // Gun ports
      for (let xi = -8; xi <= 8; xi += 3) {
        const hw = half[xi + 12];
        const lh = Math.round(hw * 0.90);
        if (lh >= 3) {
          b.add(xi + 0.15, 1.15, -lh - 0.06, 0.70, 0.62, 0.08, "#1a1310");
          b.add(xi + 0.15, 1.15, lh, 0.70, 0.62, 0.08, "#1a1310");
        }
      }

      // Stern transom
      b.add(-12.12, 0.40, -2.0, 0.12, 2.55, 4.0, "#6b3d26");
      b.add(-12.18, 2.35, -2.0, 0.08, 0.28, 4.0, "#e6bc67");
      b.add(-12.20, 1.55, -1.25, 0.08, 0.70, 0.80, "#9ad3ee");
      b.add(-12.20, 1.55, 0.45, 0.08, 0.70, 0.80, "#9ad3ee");

      // Quarterdeck and aft cabin
      for (let xi = -12; xi <= -8; xi++) {
        const hw = half[xi + 12];
        for (let z = -hw; z < hw; z++) {
          b.add(xi, 3.22, z, 0.98, 0.40, 0.96, "#9f6d44");
        }
      }

      b.add(-10, 3.62, -3, 3, 2.0, 6, "#e7d9bb");
      b.add(-10.35, 5.62, -3.35, 3.70, 0.35, 6.70, "#6b3d2a");
      b.add(-9.90, 5.97, -2.90, 2.80, 0.35, 5.80, "#87452f");
      b.add(-9.45, 6.32, -2.45, 1.90, 0.35, 4.90, "#87452f");

      for (let wx = -9.4; wx < -7.6; wx += 1.2) {
        b.add(wx, 4.15, 3.02, 0.90, 0.85, 0.08, "#3b3935");
        b.add(wx + 0.13, 4.28, 3.06, 0.64, 0.59, 0.08, "#9ad3ee");
        b.add(wx, 4.15, -3.10, 0.90, 0.85, 0.08, "#3b3935");
        b.add(wx + 0.13, 4.28, -3.14, 0.64, 0.59, 0.08, "#9ad3ee");
      }
      b.add(-7.02, 3.62, -0.65, 0.08, 1.60, 1.30, "#5c3724");

      // Deck details
      b.add(2.3, 3.22, -1.2, 2.4, 0.25, 2.4, "#6b4428");
      b.add(2.55, 3.47, -0.95, 1.9, 0.12, 1.9, "#9d6c42");
      buildCrate(b, 9.0, 3.22, 1.5, 1.05);
      buildCrate(b, 10.2, 3.22, -1.5, 1.05);

      // Ship's wheel
      b.add(-6.55, 3.22, -0.15, 0.30, 1.00, 0.30, "#5a3520");
      b.add(-6.72, 4.05, -0.75, 0.24, 0.24, 1.50, "#8c5a2e");
      b.add(-6.72, 3.45, -0.10, 0.24, 1.20, 0.24, "#8c5a2e");

      // Bowsprit
      addRod(b, { x: 12, y: 3.35, z: 0 }, { x: 19, y: 5.10, z: 0 }, "#6f4429", 0.35, 0.35);

      // Masts
      buildMast(b, 0, 3.22, 18.50, 0.55);
      buildMast(b, 7, 3.22, 15.00, 0.45);
      buildMast(b, -5, 3.62, 12.80, 0.40);

      // Crow's nest
      b.add(-0.80, 16.95, -0.80, 1.60, 0.30, 1.60, "#4b2e1d");
      b.add(-0.75, 17.25, -0.75, 0.16, 0.70, 0.16, "#4b2e1d");
      b.add(0.59, 17.25, -0.75, 0.16, 0.70, 0.16, "#4b2e1d");
      b.add(-0.75, 17.25, 0.59, 0.16, 0.70, 0.16, "#4b2e1d");
      b.add(0.59, 17.25, 0.59, 0.16, 0.70, 0.16, "#4b2e1d");

      // Square sails
      buildSquareSail(b, 0, 7.2, 11.8, 5.0, 0.72, "#f4ecd6");
      buildSquareSail(b, 0, 12.4, 16.0, 4.0, 0.65, "#f9f2df");
      buildSquareSail(b, 7, 6.8, 10.4, 4.0, 0.72, "#f3ead2");
      buildSquareSail(b, 7, 10.9, 13.8, 3.0, 0.65, "#f9f2df");

      // Mizzen lateen sail
      buildLateenSail(b, -5, 5.8, 11.5, 3.5);

      // Rigging
      const rope = "#4b3422";
      addRod(b, { x: 0, y: 18.5, z: 0 }, { x: 12.5, y: 3.5, z: 0 }, rope, 0.08, 0.45);
      addRod(b, { x: 0, y: 18.5, z: 0 }, { x: -11.5, y: 3.6, z: 0 }, rope, 0.08, 0.45);
      addRod(b, { x: 7, y: 15.0, z: 0 }, { x: 18.5, y: 5.0, z: 0 }, rope, 0.08, 0.45);
      addRod(b, { x: 7, y: 15.0, z: 0 }, { x: 3, y: 3.2, z: -4.8 }, rope, 0.08, 0.45);
      addRod(b, { x: 7, y: 15.0, z: 0 }, { x: 3, y: 3.2, z: 4.8 }, rope, 0.08, 0.45);
      addRod(b, { x: 0, y: 18.5, z: 0 }, { x: -3, y: 3.2, z: -5.0 }, rope, 0.08, 0.45);
      addRod(b, { x: 0, y: 18.5, z: 0 }, { x: -3, y: 3.2, z: 5.0 }, rope, 0.08, 0.45);
      addRod(b, { x: -5, y: 12.8, z: 0 }, { x: -8.5, y: 3.6, z: -3.0 }, rope, 0.08, 0.45);
      addRod(b, { x: -5, y: 12.8, z: 0 }, { x: -8.5, y: 3.6, z: 3.0 }, rope, 0.08, 0.45);

      // Masthead pennant
      for (let i = 0; i < 6; i++) {
        const y = 18.05 + Math.sin(i * 0.9) * 0.16;
        b.add(0.28 + i * 0.55, y, -0.08, 0.55, 0.50, 0.16, i < 2 ? "#d94b3a" : "#f5d36b");
      }
    }

    // Harbor
    const harborBuilder = new VoxelBuilder();
    buildHarbor(harborBuilder);
    scene.add(harborBuilder.toMesh());

    const lanternLight = new THREE.PointLight(0xffd98a, 0.75, 24);
    lanternLight.position.set(-28, 13.0, -8.5);
    scene.add(lanternLight);

    // Water tiles with animated bob
    const waterTiles = [];
    const waterColors = ["#1f6f9e", "#2279a8", "#1a648e", "#2c86b3", "#186088"];
    const shipPosX = 1;
    const shipPosZ = 3.5;

    for (let x = -34; x < 35; x++) {
      for (let z = -5; z < 28; z++) {
        const n = rand();
        let color = pick(waterColors);

        const quayFoam = z <= -4 && rand() < 0.55;
        const dx = (x - shipPosX) / 14.2;
        const dz = (z - shipPosZ) / 6.2;
        const ell = dx * dx + dz * dz;
        const shipFoam = ell > 0.78 && ell < 1.32;
        const pierFoam = x >= 21 && x <= 27 && z >= -5 && z <= 12 && rand() < 0.12;

        if (quayFoam || shipFoam || pierFoam) {
          color = rand() < 0.55 ? "#c9f4ff" : "#9ee2f7";
        }

        waterTiles.push({
          x,
          z,
          phase: x * 0.34 + z * 0.27 + n * 0.5,
          color: new THREE.Color(color)
        });
      }
    }

    const waterMesh = new THREE.InstancedMesh(unitBox, waterMat, waterTiles.length);
    waterMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    waterMesh.castShadow = false;
    waterMesh.receiveShadow = true;

    for (let i = 0; i < waterTiles.length; i++) {
      const tile = waterTiles[i];
      dummy.position.set(tile.x + 0.49, -0.15, tile.z + 0.49);
      dummy.scale.set(0.98, 0.30, 0.98);
      dummy.updateMatrix();
      waterMesh.setMatrixAt(i, dummy.matrix);
      waterMesh.setColorAt(i, tile.color);
    }
    waterMesh.instanceMatrix.needsUpdate = true;
    if (waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate = true;
    scene.add(waterMesh);

    // Ship group, gently bobbing
    const ship = new THREE.Group();
    ship.position.set(shipPosX, 0, shipPosZ);
    const shipBuilder = new VoxelBuilder();
    buildShip(shipBuilder);
    ship.add(shipBuilder.toMesh());
    scene.add(ship);

    // Voxel clouds
    const cloudBuilder = new VoxelBuilder();
    const cloudColors = ["#ffffff", "#f4f9ff", "#e9f3ff"];
    const cloudDefs = [
      [-24, 24, -20, 1.00],
      [-6, 27, -28, 0.85],
      [20, 25, -26, 1.10],
      [31, 28, 8, 0.75],
      [-29, 26, 12, 0.90]
    ];

    for (const [cx, cy, cz, s] of cloudDefs) {
      for (let dx = -3; dx <= 3; dx++) {
        for (let dz = -2; dz <= 2; dz++) {
          const dist = (dx / 3.2) ** 2 + (dz / 2.2) ** 2;
          if (dist < 0.95 && rand() > 0.18) {
            cloudBuilder.add(cx + dx * s, cy, cz + dz * s, s, s, s, pick(cloudColors));
            if (rand() > 0.35) {
              cloudBuilder.add(cx + dx * s, cy + s, cz + dz * s, s, s * 0.8, s, pick(cloudColors));
            }
          }
        }
      }
    }
    const clouds = cloudBuilder.toMesh();
    clouds.castShadow = false;
    clouds.receiveShadow = false;
    scene.add(clouds);

    const clock = new THREE.Clock();

    function animate() {
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();

      for (let i = 0; i < waterTiles.length; i++) {
        const tile = waterTiles[i];
        const wave =
          Math.sin(t * 1.35 + tile.phase) * 0.075 +
          Math.sin(t * 0.72 - tile.x * 0.20) * 0.03;

        dummy.position.set(tile.x + 0.49, -0.15 + wave, tile.z + 0.49);
        dummy.scale.set(0.98, 0.30, 0.98);
        dummy.updateMatrix();
        waterMesh.setMatrixAt(i, dummy.matrix);
      }
      waterMesh.instanceMatrix.needsUpdate = true;

      ship.position.y = Math.sin(t * 1.05) * 0.075;
      ship.rotation.x = Math.sin(t * 0.85) * 0.012;
      ship.rotation.z = Math.sin(t * 0.65 + 0.7) * 0.009;

      clouds.position.x = Math.sin(t * 0.06) * 1.4;

      controls.update();
      renderer.render(scene, camera);
    }

    animate();

    window.addEventListener("resize", () => {
      camera.aspect = innerWidth / innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(innerWidth, innerHeight);
    });
  })();
  </script>
</body>
</html>
```