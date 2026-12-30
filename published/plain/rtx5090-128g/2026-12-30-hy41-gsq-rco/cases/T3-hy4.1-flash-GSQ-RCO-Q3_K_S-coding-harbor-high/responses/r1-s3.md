Paste this into a single file like `harbor.html` and open it in Chrome. Drag to orbit, scroll to zoom, double-click to reset.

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
    background: #9fd8ee;
    font-family: system-ui, -apple-system, Segoe UI, sans-serif;
  }
  canvas {
    display: block;
    cursor: grab;
  }
  canvas:active {
    cursor: grabbing;
  }
  #hint {
    position: fixed;
    left: 16px;
    bottom: 16px;
    padding: 10px 14px;
    border-radius: 10px;
    color: #173442;
    background: rgba(255, 255, 255, 0.72);
    box-shadow: 0 4px 16px rgba(20, 55, 70, 0.18);
    font-size: 13px;
    pointer-events: none;
    user-select: none;
  }
</style>
</head>
<body>
<div id="hint">Drag to rotate · Scroll to zoom · Double-click to reset</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function () {
  if (!window.THREE) {
    document.body.innerHTML =
      '<p style="padding:24px;font:16px system-ui">Could not load Three.js from the CDN. Check your internet connection.</p>';
    return;
  }

  // ---------- Scene setup ----------
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x9fd8ee);
  scene.fog = new THREE.Fog(0xbde6f2, 65, 140);

  const camera = new THREE.PerspectiveCamera(
    45,
    window.innerWidth / window.innerHeight,
    0.1,
    300
  );

  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);

  const hemi = new THREE.HemisphereLight(0xe4f5ff, 0x64745d, 0.82);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xfff2d4, 0.95);
  sun.position.set(38, 58, 26);
  sun.castShadow = true;
  sun.shadow.mapSize.width = 2048;
  sun.shadow.mapSize.height = 2048;
  sun.shadow.camera.left = -58;
  sun.shadow.camera.right = 58;
  sun.shadow.camera.top = 58;
  sun.shadow.camera.bottom = -58;
  sun.shadow.camera.near = 1;
  sun.shadow.camera.far = 160;
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.03;
  scene.add(sun);

  const fillLight = new THREE.DirectionalLight(0xa8d9ff, 0.22);
  fillLight.position.set(-30, 20, -35);
  scene.add(fillLight);

  // ---------- Helpers ----------
  const boxGeo = new THREE.BoxGeometry(1, 1, 1);

  const colorCache = new Map();
  function getColor(hex) {
    let c = colorCache.get(hex);
    if (!c) {
      c = new THREE.Color(hex);
      colorCache.set(hex, c);
    }
    return c;
  }

  let seed = 5219564259;
  function rand() {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  function pick(arr) {
    return arr[Math.floor(rand() * arr.length)];
  }
  function clamp(v, a, b) {
    return Math.max(a, Math.min(b, v));
  }

  class VoxelList {
    constructor() {
      this.items = [];
    }
    add(x, y, z, c, sx = 1, sy = 1, sz = 1) {
      this.items.push({ x, y, z, c, sx, sy, sz });
    }
  }

  function makeInstanced(list, parent, opts = {}) {
    const material =
      opts.material ||
      (opts.phong
        ? new THREE.MeshPhongMaterial({
            color: 0xffffff,
            shininess: opts.shininess === undefined ? 65 : opts.shininess,
            specular: opts.specular === undefined ? 0x557788 : opts.specular
          })
        : new THREE.MeshLambertMaterial({ color: 0xffffff }));

    const mesh = new THREE.InstancedMesh(boxGeo, material, list.items.length);
    const dummy = new THREE.Object3D();

    for (let i = 0; i < list.items.length; i++) {
      const it = list.items[i];
      dummy.position.set(it.x, it.y, it.z);
      dummy.scale.set(it.sx, it.sy, it.sz);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      mesh.setColorAt(i, getColor(it.c));
    }

    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = opts.castShadow !== false;
    mesh.receiveShadow = opts.receiveShadow !== false;
    mesh.frustumCulled = false;
    parent.add(mesh);
    return mesh;
  }

  function fill(v, x0, x1, y0, y1, z0, z1, colorFn) {
    for (let x = x0; x <= x1; x++) {
      for (let y = y0; y <= y1; y++) {
        for (let z = z0; z <= z1; z++) {
          const c = typeof colorFn === "function" ? colorFn(x, y, z) : colorFn;
          if (c) v.add(x, y, z, c);
        }
      }
    }
  }

  function shell(v, x0, x1, y0, y1, z0, z1, colorFn, opts = {}) {
    const top = opts.top !== false;
    const bottom = !!opts.bottom;
    for (let x = x0; x <= x1; x++) {
      for (let y = y0; y <= y1; y++) {
        for (let z = z0; z <= z1; z++) {
          const boundary =
            x === x0 || x === x1 || z === z0 || z === z1 ||
            (top && y === y1) || (bottom && y === y0);
          if (boundary) {
            const c = typeof colorFn === "function" ? colorFn(x, y, z) : colorFn;
            if (c) v.add(x, y, z, c);
          }
        }
      }
    }
  }

  function line(v, x0, y0, z0, x1, y1, z1, c, size = 0.16) {
    const steps = Math.max(
      1,
      Math.ceil(
        Math.max(
          Math.abs(x1 - x0),
          Math.abs(y1 - y0),
          Math.abs(z1 - z0)
        ) * 2
      )
    );
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      v.add(
        x0 + (x1 - x0) * t,
        y0 + (y1 - y0) * t,
        z0 + (z1 - z0) * t,
        c,
        size, size, size
      );
    }
  }

  function gableRoof(v, x0, x1, z0, z1, baseY, ridgeExtra, colorFn) {
    const mid = (z0 + z1) / 2;
    for (let z = z0; z <= z1; z++) {
      const topY = baseY + ridgeExtra - Math.floor(Math.abs(z - mid));
      for (let y = baseY; y <= topY; y++) {
        for (let x = x0; x <= x1; x++) {
          const c = typeof colorFn === "function" ? colorFn(x, y, z) : colorFn;
          if (c) v.add(x, y, z, c);
        }
      }
    }
  }

  function distToRect(x, z, x0, x1, z0, z1) {
    const dx = Math.max(x0 - x, 0, x - x1);
    const dz = Math.max(z0 - z, 0, z - z1);
    return Math.hypot(dx, dz);
  }

  function addCrate(v, x, y, z, c = "#c18d58") {
    v.add(x, y, z, c);
    v.add(x, y + 0.42, z, "#7b4f31", 1.04, 0.14, 1.04);
    v.add(x, y - 0.42, z, "#7b4f31", 1.04, 0.14, 1.04);
  }

  function addBarrel(v, x, y, z) {
    v.add(x, y, z, "#8a5937", 0.82, 1.2, 0.82);
    v.add(x, y + 0.42, z, "#493328", 0.88, 0.16, 0.88);
    v.add(x, y - 0.42, z, "#493328", 0.88, 0.16, 0.88);
    v.add(x, y + 0.62, z, "#b58454", 0.7, 0.1, 0.7);
  }

  function addPerson(v, x, surfaceY, z, shirt) {
    v.add(x - 0.14, surfaceY + 0.25, z, "#2f3e4a", 0.22, 0.5, 0.25);
    v.add(x + 0.14, surfaceY + 0.25, z, "#2f3e4a", 0.22, 0.5, 0.25);
    v.add(x, surfaceY + 0.85, z, shirt, 0.55, 0.7, 0.35);
    v.add(x, surfaceY + 1.45, z, "#e0b089", 0.42, 0.42, 0.42);
    v.add(x, surfaceY + 1.72, z, "#33404a", 0.55, 0.18, 0.55);
  }

  // ---------- Static harbor ----------
  const harbor = new VoxelList();

  function addLamp(v, x, z) {
    v.add(x, 5.0, z, "#333a40", 0.24, 5.0, 0.24);
    v.add(x, 7.75, z, "#ffd987", 0.65, 0.75, 0.65);
    v.add(x, 8.18, z, "#333a40", 0.85, 0.2, 0.85);
  }

  function buildQuay(v) {
    fill(v, -30, 24, -1, 2, 9, 14, (x, y, z) => {
      if (y === 2) {
        return z === 9
          ? pick(["#b9b8aa", "#c1beb0", "#aeb0a5"])
          : pick(["#99978b", "#a5a195", "#8d8d84", "#aba89b"]);
      }
      if (z === 9) return y === 1 ? "#777a72" : "#646862";
      return pick(["#777a73", "#82847c", "#6d716a"]);
    });

    fill(v, -30, 24, 0, 2, 15, 30, (x, y, z) => {
      if (y < 2) return "#777a72";
      const road = z <= 19 || (x >= -5 && x <= 2 && z <= 26);
      if (road) return pick(["#918c81", "#9d978b", "#86837a", "#a59d90"]);
      return pick(["#7c9b68", "#87a672", "#729062", "#91ad7a"]);
    });

    for (let x = -30; x <= 24; x++) {
      v.add(x, 2.52, 15, "#bab5a6", 1, 0.16, 0.45);
    }
    for (let x = -30; x <= 24; x += 3) {
      v.add(x, 1.1, 8.45, "#8d9087", 2.7, 0.8, 0.25);
    }
    for (const x of [-26, -19, -12, -6, 5, 13, 21]) {
      v.add(x, 2.85, 9.4, "#33373a", 0.55, 0.75, 0.55);
      v.add(x, 3.25, 9.4, "#50565b", 0.75, 0.25, 0.75);
    }
    for (const x of [-23, -12, 2, 16]) addLamp(v, x, 13.2);
  }

  function buildPier(v) {
    for (const z of [-6, -3, 0, 3, 6, 9]) {
      for (const x of [-4, 0]) {
        for (let y = -2; y <= 1; y++) {
          v.add(x, y, z, pick(["#4c3324", "#593c29", "#3f2a1e"]), 0.75, 1, 0.75);
        }
      }
      for (let x = -4; x <= 0; x++) {
        v.add(x, 1, z, "#5c3c28", 1, 0.45, 0.55);
      }
    }

    for (let z = -6; z <= 10; z++) {
      for (let x = -4; x <= 0; x++) {
        v.add(
          x, 2, z,
          pick(["#9c6741", "#8d5a38", "#aa7249", "#7e5234"]),
          1, 1, 1
        );
      }
    }

    for (const z of [-6, -3, 0, 3, 6, 9]) {
      v.add(-4, 3.2, z, "#4f3524", 0.42, 1.4, 0.42);
      v.add(0, 3.2, z, "#4f3524", 0.42, 1.4, 0.42);
    }

    for (const [a, b] of [[-6, -3], [-3, 0], [0, 3], [3, 6], [6, 9]]) {
      line(v, -4, 3.6, a, -4, 3.6, b, "#c2a06c", 0.12);
      if (!(a === 0 || a === 3)) {
        line(v, 0, 3.6, a, 0, 3.6, b, "#c2a06c", 0.12);
      }
    }

    for (const z of [-6, 6]) {
      v.add(-3.5, 2.9, z, "#33373a", 0.45, 0.8, 0.45);
    }
  }

  function buildBreakwater(v) {
    fill(v, 15, 28, -1, 2, 8, 10, (x, y, z) =>
      y === 2
        ? pick(["#9fa29a", "#aeb0a6", "#8f938b"])
        : pick(["#72766f", "#666b65", "#7d8179"])
    );

    for (let x = 15; x <= 28; x += 3) {
      v.add(x, 2.9, 8, "#7b8079", 0.4, 0.8, 0.4);
      v.add(x, 2.9, 10, "#7b8079", 0.4, 0.8, 0.4);
    }

    // Lighthouse
    fill(v, 24, 28, 3, 3, 7, 11, "#b9b7aa");
    for (let y = 4; y <= 12; y++) {
      const red = y === 5 || y === 8 || y === 11;
      fill(v, 25, 27, y, y, 8, 10, red ? "#c64b3c" : "#eee8d8");
    }
    v.add(24, 4.1, 9, "#4b382e", 0.25, 1.4, 0.9);

    for (let x = 24; x <= 28; x++) {
      v.add(x, 12.7, 7, "#343a40", 1, 0.35, 0.35);
      v.add(x, 12.7, 11, "#343a40", 1, 0.35, 0.35);
    }
    for (let z = 8; z <= 10; z++) {
      v.add(24, 12.7, z, "#343a40", 0.35, 0.35, 1);
      v.add(28, 12.7, z, "#343a40", 0.35, 0.35, 1);
    }

    fill(v, 25, 27, 13, 15, 8, 10, (x, y, z) =>
      x === 26 || z === 9 ? "#ffe49b" : "#d9f0f2"
    );
    fill(v, 25, 27, 16, 16, 8, 10, "#b84337");
    v.add(26, 16.8, 9, "#d8a64b", 0.4, 0.8, 0.4);
  }

  function buildWarehouseA(v) {
    const x0 = -18, x1 = -7, z0 = 16, z1 = 23;
    shell(v, x0, x1, 3, 9, z0, z1, (x, y, z) => {
      if (z === z0 && x >= -13 && x <= -11 && y <= 6) return "#5b3a27";
      if (z === z0 && (x === -16 || x === -9) && (y === 6 || y === 7)) return "#3f6e82";
      if (z === z1 && (x === -15 || x === -10) && y === 6) return "#3f6e82";
      if ((x === x0 || x === x1) && (z === 18 || z === 21) && (y === 6 || y === 7)) return "#3f6e82";
      if (y === 3) return "#7d756c";
      return pick(["#a85d49", "#b36550", "#9b5341", "#ae5f4b"]);
    }, { top: false });

    for (let x = x0; x <= x1; x++) {
      v.add(x, 6.0, z0 - 0.55, "#6b422d", 1, 0.22, 0.12);
      v.add(x, 9.0, z0 - 0.55, "#6b422d", 1, 0.22, 0.12);
    }

    gableRoof(v, x0 - 1, x1 + 1, z0, z1, 10, 3, () =>
      pick(["#70483c", "#7d5144", "#653e35"])
    );
    for (let x = x0 - 1; x <= x1 + 1; x++) {
      v.add(x, 13.5, 19.5, "#8c5d4d", 1, 0.3, 0.6);
    }
    fill(v, -16, -15, 13, 17, 20, 21, (x, y, z) =>
      y === 17 ? "#6c6a63" : pick(["#984d3d", "#a95745"])
    );
  }

  function buildWarehouseB(v) {
    const x0 = 4, x1 = 14, z0 = 17, z1 = 24;
    shell(v, x0, x1, 3, 8, z0, z1, (x, y, z) => {
      if (z === z0 && x >= 8 && x <= 10 && y <= 6) return "#5d4030";
      if (z === z0 && (x === 6 || x === 12) && (y === 5 || y === 6)) return "#4d778c";
      if ((x === x0 || x === x1) && z === 20 && (y === 5 || y === 6)) return "#4d778c";
      if (y === 3) return "#8a877d";
      return pick(["#e0d3b8", "#e6dbc3", "#d7c8ac"]);
    }, { top: false });

    for (let x = x0; x <= x1; x++) {
      v.add(x, 6.9, z0 - 0.55, "#5e4938", 1, 0.25, 0.12);
    }

    gableRoof(v, x0 - 1, x1 + 1, z0, z1, 9, 3, () =>
      pick(["#58636c", "#626e77", "#4e5962"])
    );
    for (let x = x0 - 1; x <= x1 + 1; x++) {
      v.add(x, 12.5, 20.5, "#77838b", 1, 0.3, 0.6);
    }
    v.add(10, 7.0, 16.35, "#c88a46", 2.0, 0.8, 0.2);
  }

  function buildHouse(v) {
    const x0 = -27, x1 = -21, z0 = 16, z1 = 21;
    shell(v, x0, x1, 3, 7, z0, z1, (x, y, z) => {
      if (z === z0 && x === -24 && y <= 5) return "#5b3a27";
      if (z === z0 && (x === -26 || x === -22) && y === 6) return "#47758b";
      if ((x === x0 || x === x1) && z === 18 && y === 6) return "#47758b";
      if (y === 3) return "#918b7f";
      return pick(["#efe3ca", "#e7d9be", "#f3e8d2"]);
    }, { top: false });

    gableRoof(v, x0 - 1, x1 + 1, z0, z1, 8, 2, () =>
      pick(["#b94b3c", "#c95645", "#a94437"])
    );
    fill(v, -25, -24, 10, 12, 18, 19, (x, y, z) =>
      y === 12 ? "#6d6a62" : "#a94b3d"
    );
  }

  function addCrane(v, bx, bz, ex, ez) {
    fill(v, bx, bx, 3, 12, bz, bz, "#5a3b28");
    fill(v, bx - 1, bx + 1, 3, 3, bz - 1, bz + 1, "#6b4930");
    line(v, bx, 12, bz, ex, 10, ez, "#6b422d", 0.55);
    line(v, bx, 9, bz, ex, 10, ez, "#4d3222", 0.28);
    line(v, bx, 12, bz, bx - 2, 10, bz + 1, "#6b422d", 0.45);
    v.add(bx - 2, 9.5, bz + 1, "#3c4247", 1, 1, 1);
    line(v, ex, 10, ez, ex, 5.7, ez, "#34383c", 0.12);
    addCrate(v, ex, 5, ez);
  }

  function buildCargo(v) {
    addCrate(v, -10, 3, 11);
    addCrate(v, -9, 3, 11);
    addCrate(v, -8, 3, 11);
    addCrate(v, -9, 4, 11);
    addCrate(v, -8, 4, 12);
    addBarrel(v, -8, 3.1, 13);
    addBarrel(v, -7, 3.1, 13);

    addCrate(v, -3, 3, 5);
    addCrate(v, -2, 3, 5);
    addCrate(v, -3, 4, 5);
    addBarrel(v, -1, 3.1, 7);
    addBarrel(v, -2, 3.1, 8);

    addCrate(v, 17, 3, 11);
    addCrate(v, 18, 3, 11);
    addCrate(v, 18, 4, 11);
    addBarrel(v, 19, 3.1, 12);
    addBarrel(v, 20, 3.1, 12);

    addPerson(v, -2, 2.5, 3, "#c95c4a");
    addPerson(v, -8, 2.5, 12, "#3e7f9c");
    addPerson(v, 12, 2.5, 13, "#d6a03e");
    addPerson(v, 18, 2.5, 11, "#557b4a");

    addCrane(v, -6, 11, 2, 5);
  }

  function buildMooringLines(v) {
    line(v, 0, 3.3, -6, 7, 5.1, -16, "#b89a69", 0.14);
    line(v, 0, 3.3, 6, 3.2, 5.2, 8, "#b89a69", 0.14);
    line(v, 13, 3.3, 9.4, 10.5, 5.2, 4, "#b89a69", 0.14);
  }

  buildQuay(harbor);
  buildPier(harbor);
  buildBreakwater(harbor);
  buildWarehouseA(harbor);
  buildWarehouseB(harbor);
  buildHouse(harbor);
  buildCargo(harbor);
  buildMooringLines(harbor);

  makeInstanced(harbor, scene, { castShadow: true, receiveShadow: true });

  // ---------- Animated voxel water ----------
  function buildWater() {
    const v = new VoxelList();
    const anim = [];

    for (let x = -39; x <= 39; x += 1.5) {
      for (let z = -37; z <= 10.5; z += 1.5) {
        if (z >= 8.5 && x >= -31 && x <= 25) continue;

        const nearShip = distToRect(x, z, 3.2, 10.8, -16, 8) < 1.6;
        const nearPier = distToRect(x, z, -4, 0, -6, 10) < 1.2;
        const nearQuay = distToRect(x, z, -30, 24, 9, 9) < 1.3;
        const wake = z < -13 && x > 2 && x < 12 && rand() < 0.18;
        const foam = nearShip || nearPier || nearQuay || wake;

        const c = foam
          ? pick(["#d7f4f0", "#bde8e5", "#e7faf7"])
          : pick(["#1d6f8b", "#247f9a", "#2b8ea8", "#19647d", "#319bb2"]);

        const baseY = -0.28;
        v.add(x, baseY, z, c, 1.55, 0.55, 1.55);
        anim.push({ x, baseY, z, phase: x * 0.32 + z * 0.27, sx: 1.55, sy: 0.55, sz: 1.55 });
      }
    }

    const mesh = makeInstanced(v, scene, {
      phong: true,
      shininess: 75,
      specular: 0x77bccc,
      castShadow: false,
      receiveShadow: true
    });

    return { mesh, anim };
  }

  const water = buildWater();
  const waterDummy = new THREE.Object3D();

  function updateWater(t) {
    for (let i = 0; i < water.anim.length; i++) {
      const it = water.anim[i];
      const wave =
        Math.sin(t * 1.45 + it.phase) * 0.10 +
        Math.sin(t * 0.85 - it.x * 0.18 + it.z * 0.11) * 0.05;
      waterDummy.position.set(it.x, it.baseY + wave, it.z);
      waterDummy.scale.set(it.sx, it.sy, it.sz);
      waterDummy.updateMatrix();
      water.mesh.setMatrixAt(i, waterDummy.matrix);
    }
    water.mesh.instanceMatrix.needsUpdate = true;
  }

  // ---------- Ship ----------
  const shipGroup = new THREE.Group();
  shipGroup.position.set(7, 0, -4);
  scene.add(shipGroup);

  const ship = new VoxelList();

  function halfWidth(z) {
    if (z <= -12) return 0;
    if (z === -11) return 1;
    if (z === -10) return 2;
    if (z === -9) return 3;
    return 4;
  }

  function deckY(z) {
    if (z <= -10) return 5;
    if (z >= 11) return 6;
    if (z >= 8) return 5;
    return 4;
  }

  function bottomY(z) {
    if (z === -12) return 1;
    if (z === -11) return 0;
    return -1;
  }

  function addMast(v, z, base, top) {
    for (let y = base; y <= top; y++) {
      v.add(0, y, z, "#5d3b26", 0.85, 1, 0.85);
    }
    const nestY = top - 2;
    for (let x = -1; x <= 1; x++) {
      for (let dz = -1; dz <= 1; dz++) {
        if (Math.abs(x) === 1 || Math.abs(dz) === 1) {
          v.add(x, nestY, z + dz, "#4a2f20", 1, 0.55, 1);
        }
      }
    }
    v.add(0, top + 0.5, z, "#d8a64b", 0.45, 0.6, 0.45);
  }

  function addSquareSail(v, z, yardY, half, height, variant) {
    for (let x = -half + 1; x <= half - 1; x++) {
      for (let y = yardY - height; y <= yardY - 1; y++) {
        const nx = x / half;
        const ny = (yardY - y) / height;
        if (ny > 0.85 && Math.abs(nx) > 0.78) continue;

        const billow = -Math.round(1.1 * (1 - nx * nx) * Math.sin(Math.PI * ny));
        let c = "#f5ead2";
        if ((x + y + variant * 2) % 7 === 0) c = "#eadcc0";
        if (Math.abs(x) <= 1 && ny < 0.35) c = "#fff6e5";

        v.add(x, y, z + billow, c, 1, 1, 1.15);
      }
    }

    for (let x = -half; x <= half; x++) {
      v.add(x, yardY, z, "#5a3a26", 1, 0.55, 0.65);
    }
    v.add(-half - 0.6, yardY, z, "#d8a64b", 0.45, 0.35, 0.45);
    v.add(half + 0.6, yardY, z, "#d8a64b", 0.45, 0.35, 0.45);
  }

  function buildShip(v) {
    const gunZ = [-6, -2, 2, 6];

    for (let z = -12; z <= 12; z++) {
      const h = halfWidth(z);
      const deck = deckY(z);
      const bottom = bottomY(z);

      for (let x = -h; x <= h; x++) {
        for (let y = bottom; y <= deck; y++) {
          let c;
          const side = Math.abs(x) === h;
          if (y === deck) c = pick(["#caa16d", "#c19460", "#d2aa77"]);
          else if (side && y === 2 && gunZ.includes(z)) c = "#25292c";
          else if (side && y === 3) c = "#d8a64b";
          else if (y <= 0) c = "#9b3d31";
          else if (side && y === 1) c = "#7d342a";
          else c = pick(["#5b3b28", "#68432d", "#4f3322"]);
          v.add(x, y, z, c);
        }
      }

      // Gunwale, leaving a port-side gangplank opening near local z = 5..7.
      if (h === 0) {
        v.add(0, deck + 1, z, "#4a2f20", 0.7, 0.85, 1);
      } else {
        for (const side of [-1, 1]) {
          if (side === -1 && z >= 5 && z <= 7) continue;
          v.add(side * h, deck + 1, z, "#4a2f20", 0.7, 0.85, 1);
          if (z % 3 === 0) {
            v.add(side * h, deck + 1.6, z, "#6b442d", 0.45, 0.8, 0.45);
          }
        }
      }

      if (h === 4 && gunZ.includes(z)) {
        for (const side of [-1, 1]) {
          v.add(side * 4.7, 2, z, "#3c4348", 0.8, 0.35, 0.35);
        }
      }
    }

    // Forecastle
    fill(v, -2, 2, 6, 6, -11, -9, (x, y, z) => pick(["#caa16d", "#c19460"]));
    for (let z = -11; z <= -9; z++) {
      v.add(-2, 7, z, "#4a2f20", 0.6, 0.7, 1);
      v.add(2, 7, z, "#4a2f20", 0.6, 0.7, 1);
    }

    // Quarterdeck + aft cabin
    fill(v, -3, 3, 6, 6, 8, 10, (x, y, z) => pick(["#caa16d", "#c19460"]));
    shell(v, -3, 3, 7, 8, 9, 11, (x, y, z) => {
      if (y === 7 && (
        (z === 11 && (x === -1 || x === 1)) ||
        ((x === -3 || x === 3) && z === 10)
      )) return "#4c7d90";
      return pick(["#5d3b27", "#69442e"]);
    }, { top: false });
    fill(v, -3, 3, 9, 9, 9, 11, "#704a33");

    // Stern gallery
    for (let x = -3; x <= 3; x++) {
      v.add(x, 5, 12.6, "#d8a64b", 1, 0.3, 0.25);
      v.add(x, 8, 12.6, "#d8a64b", 1, 0.3, 0.25);
      if (x === -2 || x === 0 || x === 2) {
        v.add(x, 6.5, 12.6, "#4c7d90", 0.8, 1.1, 0.25);
      }
    }
    for (const x of [-3, 3]) {
      v.add(x, 7.5, 12.8, "#ffd782", 0.55, 0.8, 0.55);
      v.add(x, 8.1, 12.8, "#493223", 0.75, 0.2, 0.75);
    }

    // Bowsprit
    for (let i = 1; i <= 7; i++) {
      v.add(0, 5 + i * 0.35, -12 - i, "#5d3b26", 0.65, 0.65, 1.05);
    }
    v.add(0, 7.45, -19, "#d8a64b", 0.5, 0.5, 0.5);

    // Deck details
    fill(v, -1, 1, 5, 5, -4, -2, "#6b442d");
    v.add(0, 5.25, -3, "#3b2c23", 0.15, 0.4, 3);
    v.add(0, 5.25, -3, "#3b2c23", 3, 0.4, 0.15);
    addBarrel(v, -2.4, 5.1, 2.0);
    addBarrel(v, 2.3, 5.1, -1.5);

    v.add(0, 5.0, 4.5, "#6b442d", 0.8, 1.0, 0.8);
    v.add(0, 5.6, 4.5, "#9d7045", 1.3, 0.25, 1.3);
    v.add(0, 7.0, 10.2, "#8b5a3c", 0.25, 0.9, 0.25);
    v.add(0, 7.2, 10.4, "#c79a64", 1.0, 1.0, 0.25);

    // Masts
    addMast(v, -6, 5, 19);
    addMast(v, 0, 5, 23);
    addMast(v, 8, 6, 17);

    // Square sails
    addSquareSail(v, -6, 16, 5, 3, 0);
    addSquareSail(v, -6, 12, 5, 4, 1);
    addSquareSail(v, 0, 21, 4, 3, 2);
    addSquareSail(v, 0, 17, 6, 4, 0);
    addSquareSail(v, 0, 12, 6, 4, 1);
    addSquareSail(v, 8, 15, 4, 3, 1);
    addSquareSail(v, 8, 11, 4, 3, 2);

    // Jib sail
    for (let z = -18; z <= -6; z++) {
      const t = (z + 18) / 12;
      const top = 7 + t * 11;
      const bottom = z <= -10 ? 7 + (z + 18) / 8 * (6 - 7) : 6;
      for (let y = Math.ceil(bottom); y <= Math.floor(top); y++) {
        const c = (z + y) % 6 === 0 ? "#e8d9bd" : "#f5ead2";
        v.add(0, y, z, c, 0.35, 1, 1.05);
      }
    }

    // Spanker sail
    for (let z = 8; z <= 13; z++) {
      const top = 15 - (z - 8) * 1.25;
      const bottom = 6.5 + (z - 8) * 0.25;
      for (let y = Math.ceil(bottom); y <= Math.floor(top); y++) {
        const c = (z + y) % 5 === 0 ? "#e8d9bd" : "#f5ead2";
        v.add(0.35, y, z, c, 0.35, 1, 1.05);
      }
    }
    line(v, 0.35, 15, 8, 0.35, 9, 13, "#5a3a26", 0.35);
    line(v, 0.35, 6.5, 8, 0.35, 7.75, 13, "#5a3a26", 0.3);

    // Rigging
    line(v, 0, 18, -6, 0, 7, -19, "#3f332a", 0.14);
    line(v, 0, 23, 0, 0, 18, -6, "#3f332a", 0.14);
    line(v, 0, 23, 0, 0, 17, 8, "#3f332a", 0.14);
    for (const side of [-1, 1]) {
      line(v, 0, 18, -6, side * 4, 5, -3, "#3f332a", 0.12);
      line(v, 0, 23, 0, side * 4, 5, 5, "#3f332a", 0.12);
      line(v, 0, 17, 8, side * 4, 6, 12, "#3f332a", 0.12);
    }
  }

  buildShip(ship);
  makeInstanced(ship, shipGroup, { castShadow: true, receiveShadow: true });

  // Gangplank from pier to ship
  const gangplank = new VoxelList();
  for (let x = 0; x <= 3; x++) {
    const y = 3.0 + x * 0.16;
    for (let z = 1; z <= 3; z++) {
      gangplank.add(x, y, z, pick(["#9c6741", "#aa7249"]), 1, 0.35, 1);
    }
    gangplank.add(x, y + 0.45, 1, "#5a3a26", 1, 0.55, 0.18);
    gangplank.add(x, y + 0.45, 3, "#5a3a26", 1, 0.55, 0.18);
  }
  makeInstanced(gangplank, scene, { castShadow: true, receiveShadow: true });

  // ---------- Clouds ----------
  function buildClouds() {
    const v = new VoxelList();
    const clusters = [
      { x: -28, y: 30, z: -22, s: 1.0 },
      { x: 16, y: 33, z: -30, s: 1.2 },
      { x: 30, y: 29, z: 18, s: 0.9 },
      { x: -34, y: 28, z: 22, s: 1.1 }
    ];

    for (const c of clusters) {
      for (let dx = -3; dx <= 3; dx++) {
        for (let dy = 0; dy <= 1; dy++) {
          for (let dz = -2; dz <= 2; dz++) {
            if (Math.abs(dx) + Math.abs(dz) + (dy ? 1 : 0) > 5) continue;
            v.add(
              c.x + dx * 1.8 * c.s,
              c.y + dy * 1.6 * c.s,
              c.z + dz * 1.8 * c.s,
              pick(["#ffffff", "#f2fbff", "#e8f5ff"]),
              1.9 * c.s, 1.7 * c.s, 1.9 * c.s
            );
          }
        }
      }
    }
    return makeInstanced(v, scene, { castShadow: false, receiveShadow: false });
  }

  const cloudMesh = buildClouds();

  // ---------- Mouse orbit controls ----------
  const target = new THREE.Vector3(2, 6.5, 1);
  let radius = 56;
  let theta = 2.18;
  let phi = 1.15;

  function updateCamera() {
    camera.position.set(
      target.x + radius * Math.sin(phi) * Math.sin(theta),
      target.y + radius * Math.cos(phi),
      target.z + radius * Math.sin(phi) * Math.cos(theta)
    );
    camera.lookAt(target);
  }
  updateCamera();

  function resetView() {
    radius = 56;
    theta = 2.18;
    phi = 1.15;
    target.set(2, 6.5, 1);
    updateCamera();
  }

  const dom = renderer.domElement;
  let dragging = false;
  let lastX = 0;
  let lastY = 0;

  dom.addEventListener("contextmenu", e => e.preventDefault());

  dom.addEventListener("pointerdown", e => {
    dragging = true;
    lastX = e.clientX;
    lastY = e.clientY;
    try { dom.setPointerCapture(e.pointerId); } catch (_) {}
  });

  dom.addEventListener("pointermove", e => {
    if (!dragging) return;
    const dx = e.clientX - lastX;
    const dy = e.clientY - lastY;
    lastX = e.clientX;
    lastY = e.clientY;
    theta -= dx * 0.006;
    phi = clamp(phi - dy * 0.006, 0.25, 1.48);
    updateCamera();
  });

  dom.addEventListener("pointerup", e => {
    dragging = false;
    try { dom.releasePointerCapture(e.pointerId); } catch (_) {}
  });

  dom.addEventListener("pointercancel", () => {
    dragging = false;
  });

  dom.addEventListener("wheel", e => {
    e.preventDefault();
    radius = clamp(radius + e.deltaY * 0.045, 20, 105);
    updateCamera();
  }, { passive: false });

  dom.addEventListener("dblclick", resetView);

  window.addEventListener("resize", () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  // ---------- Animation ----------
  const clock = new THREE.Clock();

  function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime();

    shipGroup.position.y = Math.sin(t * 1.1) * 0.14;
    shipGroup.rotation.z = Math.sin(t * 0.85 + 0.6) * 0.015;
    shipGroup.rotation.x = Math.sin(t * 0.72) * 0.008;

    updateWater(t);
    cloudMesh.position.x = Math.sin(t * 0.06) * 2.5;

    renderer.render(scene, camera);
  }

  animate();
})();
</script>
</body>
</html>
```