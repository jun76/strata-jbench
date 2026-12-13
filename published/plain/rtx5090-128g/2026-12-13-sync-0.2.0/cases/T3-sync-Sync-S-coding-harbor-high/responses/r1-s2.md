```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; height: 100%; overflow: hidden; background: #101318; }
  canvas { display: block; width: 100vw; height: 100vh; cursor: grab; }
  canvas.dragging { cursor: grabbing; }
  .hud {
    position: fixed; left: 12px; top: 12px;
    font: 600 13px/1.25 system-ui, sans-serif;
    color: rgba(255,255,255,.76);
    background: rgba(15,18,22,.38);
    border: 1px solid rgba(255,255,255,.12);
    padding: 8px 10px;
    border-radius: 10px;
    pointer-events: none;
    text-shadow: 0 1px 2px rgba(0,0,0,.45);
  }
  .hud small { display:block; margin-top:4px; font-size:11px; opacity:.8; }
</style>
</head>
<body>
<canvas id="scene"></canvas>
<div class="hud">
  drag to orbit<br>
  scroll to zoom<br>
  <small>double-click to reset view</small>
</div>
<script>
(() => {
  "use strict";

  const canvas = document.getElementById("scene");
  const ctx = canvas.getContext("2d");

  let W = 0, H = 0;
  let focal = 900;

  function resize() {
    const cssW = Math.max(1, innerWidth | 0);
    const cssH = Math.max(1, innerHeight | 0);
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);

    // Keep pixel count modest so large displays still render smoothly.
    const targetPixels = 1_100_000;
    const rawPixels = cssW * cssH * dpr;
    let ratio = dpr;
    if (rawPixels > targetPixels) ratio = Math.max(0.62, targetPixels / rawPixels);

    W = Math.max(1, Math.round(cssW * ratio));
    H = Math.max(1, Math.round(cssH * ratio));

    canvas.width = W;
    canvas.height = H;
    canvas.style.width = cssW + "px";
    canvas.style.height = cssH + "px";

    focal = Math.max(430, Math.min(W * 0.86, H * 1.14));
  }

  addEventListener("resize", resize, { passive: true });
  resize();

  // ---------------------------------------------------------------------------
  // Math / color helpers
  // ---------------------------------------------------------------------------

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  function normalize(v) {
    const len = Math.hypot(v[0], v[1], v[2]) || 1;
    return [v[0] / len, v[1] / len, v[2] / len];
  }

  function dot(a, b) {
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  }

  function cross(a, b) {
    return [
      a[1] * b[2] - a[2] * b[1],
      a[2] * b[0] - a[0] * b[2],
      a[0] * b[1] - a[1] * b[0]
    ];
  }

  const light = normalize([0.50, 0.78, 0.22]);

  function parseHex(hex) {
    if (hex.length === 4) {
      return [
        parseInt(hex[1] + hex[1], 16),
        parseInt(hex[2] + hex[2], 16),
        parseInt(hex[3] + hex[3], 16)
      ];
    }
    return [
      parseInt(hex.slice(1, 3), 16),
      parseInt(hex.slice(3, 5), 16),
      parseInt(hex.slice(5, 7), 16)
    ];
  }

  const colorCache = Object.create(null);

  function shadedFill(hex, factor, alpha = 1) {
    let rgb = colorCache[hex];
    if (!rgb) {
      rgb = colorCache[hex] = parseHex(hex);
    }

    factor = clamp(factor, 0, 1.22);
    const r = clamp(Math.round(rgb[0] * factor), 0, 255);
    const g = clamp(Math.round(rgb[1] * factor), 0, 255);
    const b = clamp(Math.round(rgb[2] * factor), 0, 255);

    if (alpha >= 1) return `rgb(${r},${g},${b})`;
    return `rgba(${r},${g},${b},${alpha})`;
  }

  function shadeForNormal(n, override) {
    if (override !== undefined && override !== null) return override;
    if (!n) return 1;

    if (n[1] > 0.5) return 1.10;
    if (n[1] < -0.5) return 0.56;

    const d = Math.max(0, dot(n, light));
    return clamp(0.76 + 0.22 * d, 0.58, 1.12);
  }

  // ---------------------------------------------------------------------------
  // Occupancy grid for hidden interior faces
  // ---------------------------------------------------------------------------

  class Occupancy {
    constructor(w, h, d) {
      this.w = w; this.h = h; this.d = d;
      this.bits = new Uint8Array(w * h * d);
    }
    index(x, y, z) {
      return x + y * this.w + z * this.w * this.h;
    }
    has(x, y, z) {
      if (x < 0 || y < 0 || z < 0 || x >= this.w || y >= this.h || z >= this.d) return false;
      return this.bits[this.index(x, y, z)] !== 0;
    }
    mark(x, y, z) {
      if (x >= 0 && y >= 0 && z >= 0 && x < this.w && y < this.h && z < this.d) {
        this.bits[this.index(x, y, z)] = 1;
      }
    }
    markBox(x, y, z, w, h, d) {
      if (w <= 0 || h <= 0 || d <= 0) return;
      for (let zz = 0; zz < d; zz++) {
        for (let yy = 0; yy < h; yy++) {
          for (let xx = 0; xx < w; xx++) {
            this.mark(x + xx, y + yy, z + zz);
          }
        }
      }
    }
  }

  const GX = 124, GY = 36, GZ = 124;
  const staticOcc = new Occupancy(GX, GY, GZ);

  const SX = 24, SY = 30, SZ = 30;
  const shipOcc = new Occupancy(SX, SY, SZ);

  // ---------------------------------------------------------------------------
  // Faces
  // ---------------------------------------------------------------------------

  const faces = [];

  const KIND_STATIC = 0;
  const KIND_SHIP   = 1;
  const KIND_WATER  = 2;
  const KIND_SAIL   = 3;
  const KIND_FOAM   = 4;

  function addFace(group, coords, hex, opts = {}) {
    if (coords.length !== 12) throw new Error("Face needs 4 vertices as [x,y,z] x 4.");

    const n = opts.normal || null;
    const shade = shadeForNormal(n, opts.shade);
    const alpha = opts.alpha ?? 1;

    const cx = (coords[0] + coords[3] + coords[6] + coords[9]) / 4;
    const cy = (coords[1] + coords[4] + coords[7] + coords[10]) / 4;
    const cz = (coords[2] + coords[5] + coords[8] + coords[11]) / 4;

    faces.push({
      group,
      v: coords,
      fill: shadedFill(hex, shade, alpha),
      alpha,
      n,
      noCull: !!opts.noCull,
      kind: opts.kind ?? (group === KIND_SHIP ? KIND_SHIP : KIND_STATIC),

      cx, cy, cz,

      phase: opts.phase ?? (Math.random() * Math.PI * 2),
      baseY: opts.baseY ?? 0,

      ox: 0, oy: 0, oz: 0,

      sx0: 0, sy0: 0,
      sx1: 0, sy1: 0,
      sx2: 0, sy2: 0,
      sx3: 0, sy3: 0,
      alphaNow: 1
    });
  }

  function makeStaticFace(n, verts, hex, opts = {}) {
    addFace(0, [
      verts[0][0], verts[0][1], verts[0][2],
      verts[1][0], verts[1][1], verts[1][2],
      verts[2][0], verts[2][1], verts[2][2],
      verts[3][0], verts[3][1], verts[3][2]
    ], hex, Object.assign({ normal: n, kind: KIND_STATIC }, opts));
  }

  function makeShipFace(n, verts, hex, opts = {}) {
    addFace(1, [
      verts[0][0], verts[0][1], verts[0][2],
      verts[1][0], verts[1][1], verts[1][2],
      verts[2][0], verts[2][1], verts[2][2],
      verts[3][0], verts[3][1], verts[3][2]
    ], hex, Object.assign({ normal: n, kind: KIND_SHIP }, opts));
  }

  function makeQuadFace(group, x, y, z, w, h, n, hex, opts = {}) {
    // Vertical / horizontal flat voxel plane.
    addFace(group, [
      x, y, z,
      x + w, y, z,
      x + w, y + h, z,
      x, y + h, z
    ], hex, Object.assign({ normal: n, kind: KIND_SHIP }, opts));
  }

  function makeWaterQuad(x, z, w, d, y, hex, opts = {}) {
    addFace(0, [
      x, 0, z,
      x + w, 0, z,
      x + w, 0, z + d,
      x, 0, z + d
    ], hex, Object.assign({
      normal: [0, 1, 0],
      shade: opts.shade ?? 0.84,
      kind: KIND_WATER,
      baseY: y
    }, opts));
  }

  // ---------------------------------------------------------------------------
  // Static boxes
  // ---------------------------------------------------------------------------

  const staticBoxes = [];

  function addStaticBox(x, y, z, w, h, d, hex, opts = {}) {
    staticBoxes.push(Object.assign({ x, y, z, w, h, d, hex }, opts));
  }

  function sideExposed(occ, x, y, z, w, h, d, axis, side) {
    // True if at least one adjacent cell is empty.
    // If every adjacent cell is occupied, skip this interior plane.
    if (axis === "x") {
      const ax = side === "+" ? x + w : x - 1;
      let count = 0, full = 0;
      for (let yy = 0; yy < h; yy++) {
        for (let zz = 0; zz < d; zz++) {
          count++;
          if (occ.has(ax, y + yy, z + zz)) full++;
        }
      }
      return full < count;
    }
    if (axis === "z") {
      const az = side === "+" ? z + d : z - 1;
      let count = 0, full = 0;
      for (let xx = 0; xx < w; xx++) {
        for (let yy = 0; yy < h; yy++) {
          count++;
          if (occ.has(x + xx, y + yy, az)) full++;
        }
      }
      return full < count;
    }
    return false;
  }

  function topExposed(occ, x, y, z, w, h, d) {
    const ty = y + h;
    let count = 0, full = 0;
    for (let xx = 0; xx < w; xx++) {
      for (let zz = 0; zz < d; zz++) {
        count++;
        if (occ.has(x + xx, ty, z + zz)) full++;
      }
    }
    return full < count;
  }

  function generateStaticBoxFaces(box) {
    const { x, y, z, w, h, d, hex } = box;
    const opts = box;

    if (w <= 0 || h <= 0 || d <= 0) return;

    if (opts.side !== false) {
      if (sideExposed(staticOcc, x, y, z, w, h, d, "x", "+")) {
        makeStaticFace([1, 0, 0], [
          [x + w, y, z],
          [x + w, y, z + d],
          [x + w, y + h, z + d],
          [x + w, y + h, z]
        ], hex, { shade: opts.shade });
      }

      if (sideExposed(staticOcc, x, y, z, w, h, d, "x", "-")) {
        makeStaticFace([-1, 0, 0], [
          [x, y, z],
          [x, y, z + d],
          [x, y + h, z + d],
          [x, y + h, z]
        ], hex, { shade: opts.shade });
      }

      if (sideExposed(staticOcc, x, y, z, w, h, d, "z", "+")) {
        makeStaticFace([0, 0, 1], [
          [x, y, z + d],
          [x + w, y, z + d],
          [x + w, y + h, z + d],
          [x, y + h, z + d]
        ], hex, { shade: opts.shade });
      }

      if (sideExposed(staticOcc, x, y, z, w, h, d, "z", "-")) {
        makeStaticFace([0, 0, -1], [
          [x, y, z],
          [x + w, y, z],
          [x + w, y + h, z],
          [x, y + h, z]
        ], hex, { shade: opts.shade });
      }
    }

    if (opts.top !== false && topExposed(staticOcc, x, y, z, w, h, d)) {
      makeStaticFace([0, 1, 0], [
        [x, y + h, z],
        [x + w, y + h, z],
        [x + w, y + h, z + d],
        [x, y + h, z + d]
      ], hex, { shade: opts.shade ?? 1.12 });
    }

    if (opts.bottom === true) {
      const by = y - 1;
      let count = 0, full = 0;
      for (let xx = 0; xx < w; xx++) {
        for (let zz = 0; zz < d; zz++) {
          count++;
          if (staticOcc.has(x + xx, by, z + zz)) full++;
        }
      }
      if (full < count) {
        makeStaticFace([0, -1, 0], [
          [x, y, z],
          [x + w, y, z],
          [x + w, y, z + d],
          [x, y, z + d]
        ], hex, { shade: 0.52 });
      }
    }
  }

  function buildStaticScene() {
    // --- Grass / land tiles --------------------------------------------------
    const grassColors = ["#3d7041", "#38633a", "#477b47", "#305932", "#4a814d"];
    let gc = 0;

    for (let x = 2; x < 36; x += 2) {
      for (let z = 2; z < 24; z += 2) {
        const h = ((x + z) % 4 === 0) ? 3 : 2;
        addStaticBox(x, 4, z, 2, h, 2, grassColors[(gc++ + x + z) % grassColors.length]);
      }
    }

    // --- Beach ---------------------------------------------------------------
    const sandColors = ["#e4c99c", "#d8b886", "#efd4a8"];
    let sc = 0;
    for (let x = 24; x < 36; x += 2) {
      for (let z = 24; z < 28; z += 2) {
        addStaticBox(x, 4, z, 2, 1, 2, sandColors[(sc++ + x) % sandColors.length], { shade: 1.02 });
      }
    }

    // --- Stone quay / pier ---------------------------------------------------
    const stoneColors = ["#898f98", "#6b7280", "#9aa3ad", "#5b616c"];
    let st = 0;

    for (let x = 36; x < 66; x += 2) {
      for (let z = 24; z < 28; z += 2) {
        addStaticBox(x, 4, z, 2, 1, 2, stoneColors[(st++ + x) % stoneColors.length], { shade: 0.98 });
      }
    }

    // Wooden pilings along pier edge: sides only, no top.
    const wood = "#5f3b24";
    for (let x = 38; x < 66; x += 4) {
      addStaticBox(x, 4, 27, 2, 1, 2, wood, { side: true, top: false, shade: 0.72 });
      addStaticBox(x, 4, 24, 2, 1, 2, "#694227", { side: true, top: false, shade: 0.74 });
    }

    // --- Warehouses on / near quay -----------------------------------------
    const whWall = ["#9a6f45", "#b27354", "#8a633b", "#b78158"];
    const whRoof = ["#6d432a", "#7c4a2f", "#5b3520", "#653f26"];

    addStaticBox(32, 6, 13, 8, 3, 5, whWall[0]);
    addStaticBox(32, 9, 13, 8, 2, 5, whRoof[0], { shade: 1.02 });

    addStaticBox(42, 6, 17, 7, 3, 5, whWall[1]);
    addStaticBox(42, 9, 17, 7, 2, 5, whRoof[1], { shade: 1.02 });

    addStaticBox(44, 6, 22, 6, 3, 4, "#a86b42");
    addStaticBox(44, 9, 22, 6, 2, 4, "#714128", { shade: 1.04 });

    // Chimneys.
    addStaticBox(34, 11, 14, 1, 2, 1, "#55575f");
    addStaticBox(46, 11, 23, 1, 2, 1, "#5a5f69");

    // --- Small town houses -------------------------------------------------
    const houseWalls = ["#d4896a", "#bf7455", "#e4b07f", "#9a7155"];
    const houseRoofs = ["#7c3f2b", "#9b4a33", "#623021", "#86422d"];

    const houses = [
      [7, 10, 6, 4, 2],
      [13, 12, 8, 3, 2],
      [18, 15, 10, 4, 2],
      [23, 8, 13, 4, 2],
      [10, 18, 14, 3, 2]
    ];

    houses.forEach((h, i) => {
      const [x, z, yw, wall, roof] = [h[0], h[1], 6, houseWalls[(i + h[0]) % houseWalls.length], houseRoofs[(i + h[2]) % houseRoofs.length]];
      addStaticBox(x, yw, z, 3, 3, 4, houseWalls[(i + x) % houseWalls.length]);
      addStaticBox(x, 9, z, 3, 1, 4, houseRoofs[(i + z) % houseRoofs.length], { shade: 1.03 });
      if ((i + x + z) % 2) addStaticBox(x + 1, 10, z + 1, 1, 2, 1, "#525763");
    });

    // --- Trees -------------------------------------------------------------
    const trees = [
      [4, 17], [10, 6], [17, 22], [24, 7], [28, 20], [3, 22]
    ];

    for (const [x, z] of trees) {
      addStaticBox(x, 6, z, 1, 3, 1, "#453020", { shade: 0.72 });
      addStaticBox(x - 1, 8, z - 1, 3, 2, 3, (x + z) % 2 ? "#2f7043" : "#286238", { shade: 1.04 });
      addStaticBox(x, 9, z, 1, 2, 1, "#34764b", { shade: 1.08 });
    }

    // --- Cargo / barrels / bollards on quay --------------------------------
    const crateColors = ["#8c6542", "#a37b4f", "#795434", "#976a3f"];

    addStaticBox(40, 5, 25, 2, 1, 2, crateColors[0], { shade: 1.02 });
    addStaticBox(46, 5, 25, 2, 1, 2, crateColors[1], { shade: 1.02 });
    addStaticBox(52, 5, 25, 2, 1, 2, crateColors[2], { shade: 1.02 });

    addStaticBox(43, 5, 26, 1, 2, 1, "#6b4b30", { shade: 0.9 });
    addStaticBox(58, 5, 26, 1, 2, 1, "#735232", { shade: 0.9 });

    // Bollards.
    addStaticBox(37, 5, 26, 1, 1, 1, "#333741");
    addStaticBox(49, 5, 26, 1, 1, 1, "#363b47");
    addStaticBox(61, 5, 26, 1, 1, 1, "#313540");

    // --- Breakwater and lighthouse -----------------------------------------
    const bwColors = ["#737b88", "#5e6672", "#818a96", "#4f5561"];
    let bw = 0;

    for (let x = 76; x < 92; x += 4) {
      for (let z = 42; z < 54; z += 4) {
        addStaticBox(x, 4, z, 4, 3, 4, bwColors[(bw++ + x) % bwColors.length], { shade: 0.92 });
      }
    }

    // Lighthouse stack.
    const white = "#eef4f7";
    const red   = "#cf423b";

    addStaticBox(82, 7, 46, 4, 3, 4, white, { shade: 1.02 });
    addStaticBox(82, 10, 46, 4, 2, 4, red,   { shade: 1.02 });
    addStaticBox(82, 12, 46, 4, 3, 4, white, { shade: 1.02 });
    addStaticBox(82, 15, 46, 4, 1, 4, red,   { shade: 1.05 });

    addStaticBox(82, 16, 46, 3, 2, 3, "#323742", { shade: 0.74 });
    addStaticBox(83, 17, 47, 1, 1, 1, "#f5d97a", { shade: 1.12, side: false });

    // Lantern glow.
    addFace(0, [
      83, 17.15, 47,
      84, 17.15, 47,
      84, 18.15, 48,
      83, 18.15, 48
    ], "#ffe696", {
      normal: [0, 1, 0],
      shade: 1.02,
      alpha: 0.26,
      kind: KIND_STATIC
    });

    // --- Distant hills -------------------------------------------------------
    const hillColors = ["#405a49", "#364a3c", "#4b6653", "#2e3f33"];
    for (let i = 0; i < 18; i++) {
      const x = 14 + i * 6 + ((i * 7) % 3);
      const z = 98 + ((i * 11) % 10);
      const h = 4 + ((i * 5) % 5);
      addStaticBox(x, 4, z, 4, h, 4, hillColors[i % hillColors.length], { shade: 0.94 });
    }

    // --- Small harbor boat -------------------------------------------------
    // Hull occupies water skip cells.
    addStaticBox(34, 4, 29, 4, 1, 4, "#7a4b27");
    addStaticBox(34, 5, 29, 4, 1, 4, "#a06f3c");

    addStaticBox(36, 5, 31, 1, 5, 1, "#634024", { shade: 0.72 });

    // Small furled sail.
    makeStaticFace([0, 1, 0], [
      [33, 11, 31],
      [39, 11, 31],
      [39, 12, 31],
      [33, 12, 31]
    ], "#e9f2f7", { shade: 1.04 });

    // Fill occupancy.
    for (const b of staticBoxes) {
      if (b.solid !== false) staticOcc.markBox(b.x, b.y, b.z, b.w, b.h, b.d);
    }

    // Generate static faces.
    for (const b of staticBoxes) generateStaticBoxFaces(b);
  }

  // ---------------------------------------------------------------------------
  // Sailing ship
  // ---------------------------------------------------------------------------

  const shipGroup = [0, 0, 0];
  const shipBaseY = 3;

  const shipHullBoxes = [
    { x: 2, y: 1, z: 2, w: 10, h: 1, d: 20, hex: "#943829", shade: 0.92 },
    { x: 2, y: 2, z: 2, w: 10, h: 1, d: 20, hex: "#6a4324", shade: 0.96 },
    { x: 2, y: 3, z: 2, w: 10, h: 1, d: 20, hex: "#b7834f", shade: 1.05 },

    // Aft cabin sits on deck.
    { x: 5, y: 3, z: 2, w: 4, h: 2, d: 4, hex: "#8d5d32", shade: 0.98 },

    // Masts.
    { x: 5, y: 3, z: 10, w: 1, h: 19, d: 1, hex: "#6a4224", shade: 0.78 },
    { x: 5, y: 3, z: 18, w: 1, h: 23, d: 1, hex: "#653f22", shade: 0.82 },

    // Yards.
    { x: 1, y: 12, z: 10, w: 10, h: 1, d: 1, hex: "#5b3a20", shade: 0.88 },
    { x: 1, y: 18, z: 18, w: 12, h: 1, d: 1, hex: "#553820", shade: 0.88 },

    // Bowsprit toward open sea.
    { x: 6, y: 2, z: 22, w: 1, h: 1, d: 6, hex: "#6c4326", shade: 0.76 }
  ];

  function buildShip() {
    // Occupancy for culling hidden interior faces.
    for (const b of shipHullBoxes) {
      shipOcc.markBox(b.x, b.y, b.z, b.w, b.h, b.d);
    }

    for (const b of shipHullBoxes) {
      const { x, y, z, w, h, d, hex } = b;
      const opts = b;

      if (opts.side !== false) {
        if (sideExposed(shipOcc, x, y, z, w, h, d, "x", "+")) {
          makeShipFace([1, 0, 0], [
            [x + w, y, z],
            [x + w, y, z + d],
            [x + w, y + h, z + d],
            [x + w, y + h, z]
          ], hex, { shade: opts.shade });
        }

        if (sideExposed(shipOcc, x, y, z, w, h, d, "x", "-")) {
          makeShipFace([-1, 0, 0], [
            [x, y, z],
            [x, y, z + d],
            [x, y + h, z + d],
            [x, y + h, z]
          ], hex, { shade: opts.shade });
        }

        if (sideExposed(shipOcc, x, y, z, w, h, d, "z", "+")) {
          makeShipFace([0, 0, 1], [
            [x, y, z + d],
            [x + w, y, z + d],
            [x + w, y + h, z + d],
            [x, y + h, z + d]
          ], hex, { shade: opts.shade });
        }

        if (sideExposed(shipOcc, x, y, z, w, h, d, "z", "-")) {
          makeShipFace([0, 0, -1], [
            [x, y, z],
            [x + w, y, z],
            [x + w, y + h, z],
            [x, y + h, z]
          ], hex, { shade: opts.shade });
        }
      }

      if (opts.top !== false && topExposed(shipOcc, x, y, z, w, h, d)) {
        makeShipFace([0, 1, 0], [
          [x, y + h, z],
          [x + w, y + h, z],
          [x + w, y + h, z + d],
          [x, y + h, z + d]
        ], hex, { shade: opts.shade ?? 1.12 });
      }
    }

    // Double-sided sails as voxel planes. They are not occupancy solids.
    const sailWhite = "#eef6fb";

    // Fore square sail.
    makeQuadFace(1, 2, 8, 10, 8, 6, [0, 0, 1], sailWhite, {
      noCull: true, shade: 1.02, alpha: 0.95, kind: KIND_SAIL
    });

    // Main square sail.
    makeQuadFace(1, 1, 12, 18, 11, 8, [0, 0, 1], sailWhite, {
      noCull: true, shade: 1.03, alpha: 0.94, kind: KIND_SAIL
    });

    // Topgallant-ish smaller sail on mainmast.
    makeQuadFace(1, 3, 20, 18, 6, 4, [0, 0, 1], "#f6fbff", {
      noCull: true, shade: 1.06, alpha: 0.88, kind: KIND_SAIL
    });

    // Small aft flag.
    makeQuadFace(1, 6, 22, 2, 3, 2, [0, 0, 1], "#d3443a", {
      noCull: true, shade: 1.0, alpha: 0.92, kind: KIND_SAIL
    });

    // Simple rigging hints: two thin dark faces, double-sided.
    const rigColor = "#7b623f";

    makeQuadFace(1, 4, 4, 12, 2, 12, [0, 1, 0], rigColor, {
      noCull: true, shade: 0.72, alpha: 0.30, kind: KIND_SAIL
    });

    makeQuadFace(1, 4, 18, 20, 2, 6, [0, 1, 0], rigColor, {
      noCull: true, shade: 0.74, alpha: 0.28, kind: KIND_SAIL
    });

    // Reserve a little water skip under the ship's hull footprint.
    // This prevents sea surface from popping through the floating hull.
    const lower = shipHullBoxes[0];
    staticOcc.markBox(
      50 + lower.x,
      4,
      28 + lower.z,
      lower.w,
      1,
      lower.d + 1
    );
  }

  // ---------------------------------------------------------------------------
  // Sea surface
  // ---------------------------------------------------------------------------

  const waterColors = [
    "#0b3a66", "#145f92", "#1c79ab", "#228fc7",
    "#2d9ed5", "#35aee0", "#104a7a", "#17699f"
  ];

  function buildWater() {
    const step = 2;

    for (let x = 16; x <= 116; x += step) {
      for (let z = 24; z <= 114; z += step) {
        if (staticOcc.has(x, 4, z)) continue;
        if (staticOcc.has(x + 1, 4, z)) continue;
        if (staticOcc.has(x, 4, z + 1)) continue;
        if (staticOcc.has(x + 1, 4, z + 1)) continue;

        const depthish =
          (z >= 78 ? 0 : 1) +
          (x >= 66 ? 1 : 0) +
          (((x + z) >> 2) & 1);

        const c = waterColors[(depthish + (x >> 2) + (z >> 2) + Math.floor((x + z) / 6)) % waterColors.length];

        makeWaterQuad(x, z, step, step, 4, c, {
          shade: 0.72 + ((x + z) % 4) * 0.045
        });
      }
    }

    // Foam strips near quay / shore.
    const foam = "#dff2ff";

    for (let x = 36; x < 66; x += 2) {
      makeWaterQuad(x, 28, 2, 1, 4.15, foam, {
        shade: 1.05,
        alpha: 0.42,
        kind: KIND_FOAM
      });
    }

    for (let x = 24; x < 36; x += 2) {
      makeWaterQuad(x, 27, 2, 1, 4.1, foam, {
        shade: 1.04,
        alpha: 0.35,
        kind: KIND_FOAM
      });
    }

    for (let z = 42; z < 54; z += 2) {
      makeWaterQuad(74, z, 1, 2, 4.12, foam, {
        shade: 1.03,
        alpha: 0.32,
        kind: KIND_FOAM
      });
    }
  }

  // ---------------------------------------------------------------------------
  // Camera / interaction
  // ---------------------------------------------------------------------------

  const DEFAULT = {
    yaw: -0.34,
    pitch: 0.46,
    dist: 172,
    target: [52, 9, 36]
  };

  let yaw = DEFAULT.yaw;
  let pitch = DEFAULT.pitch;
  let dist = DEFAULT.dist;
  let target = DEFAULT.target.slice();

  let dragging = false;
  let lastX = 0, lastY = 0;

  const pitchMin = 0.16;
  const pitchMax = 1.06;
  const distMin = 90;
  const distMax = 260;

  canvas.addEventListener("pointerdown", e => {
    dragging = true;
    lastX = e.clientX;
    lastY = e.clientY;
    canvas.classList.add("dragging");
    canvas.setPointerCapture(e.pointerId);
    e.preventDefault();
  });

  canvas.addEventListener("pointermove", e => {
    if (!dragging) return;

    const dx = e.clientX - lastX;
    const dy = e.clientY - lastY;

    lastX = e.clientX;
    lastY = e.clientY;

    yaw += dx * 0.0062;
    pitch = clamp(pitch + dy * 0.0052, pitchMin, pitchMax);

    e.preventDefault();
  });

  canvas.addEventListener("pointerup", e => {
    dragging = false;
    canvas.classList.remove("dragging");
  });

  canvas.addEventListener("pointercancel", () => {
    dragging = false;
    canvas.classList.remove("dragging");
  });

  canvas.addEventListener("wheel", e => {
    e.preventDefault();
    dist = clamp(dist * Math.exp(e.deltaY * 0.0011), distMin, distMax);
  }, { passive: false });

  canvas.addEventListener("dblclick", () => {
    yaw = DEFAULT.yaw;
    pitch = DEFAULT.pitch;
    dist = DEFAULT.dist;
    target = DEFAULT.target.slice();
  });

  // ---------------------------------------------------------------------------
  // Background
  // ---------------------------------------------------------------------------

  function drawBackground() {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0.00, "#284066");
    g.addColorStop(0.34, "#5d80ac");
    g.addColorStop(0.62, "#a2c3de");
    g.addColorStop(0.86, "#c8e4f4");
    g.addColorStop(1.00, "#e1f0ff");

    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    const sx = W * 0.78;
    const sy = H * 0.18;
    const sr = Math.min(W, H) * 0.055;

    const sun = ctx.createRadialGradient(sx, sy, 0, sx, sy, sr);
    sun.addColorStop(0, "rgba(255,247,210,0.70)");
    sun.addColorStop(0.55, "rgba(255,224,145,0.25)");
    sun.addColorStop(1, "rgba(255,220,130,0.00)");

    ctx.fillStyle = sun;
    ctx.beginPath();
    ctx.arc(sx, sy, sr, 0, Math.PI * 2);
    ctx.fill();

    // Soft horizon haze.
    const haze = ctx.createLinearGradient(0, H * 0.62, 0, H);
    haze.addColorStop(0, "rgba(190,220,245,0)");
    haze.addColorStop(0.55, "rgba(200,230,255,0.18)");
    haze.addColorStop(1, "rgba(220,245,255,0.32)");

    ctx.fillStyle = haze;
    ctx.fillRect(0, H * 0.62, W, H);
  }

  // ---------------------------------------------------------------------------
  // Rendering pipeline
  // ---------------------------------------------------------------------------

  const buckets = [];
  const BUCKET_COUNT = 1024;

  for (let i = 0; i < BUCKET_COUNT; i++) buckets.push([]);

  let camPos = [0, 0, 0];
  let camForward = [0, 0, -1];
  let camRight = [1, 0, 0];
  let camUp = [0, 1, 0];

  function updateCamera() {
    const cp = Math.cos(pitch);
    const sp = Math.sin(pitch);

    let orbit = normalize([
      Math.sin(yaw) * cp,
      sp,
      Math.cos(yaw) * cp
    ]);

    camPos = [
      target[0] + orbit[0] * dist,
      target[1] + orbit[1] * dist,
      target[2] + orbit[2] * dist
    ];

    camForward = normalize([
      target[0] - camPos[0],
      target[1] - camPos[1],
      target[2] - camPos[2]
    ]);

    camRight = cross(camForward, [0, 1, 0]);

    if (Math.hypot(camRight[0], camRight[1], camRight[2]) < 0.0001) {
      camRight = [1, 0, 0];
    } else {
      camRight = normalize(camRight);
    }

    camUp = normalize(cross(camRight, camForward));
  }

  function updateShip(t) {
    shipGroup[0] = 50;
    shipGroup[1] = shipBaseY + Math.sin(t * 0.9) * 0.22;
    shipGroup[2] = 28;

    // Tiny bobbing sway in x/z, not enough to disturb the static water skip.
    shipGroup[0] += Math.sin(t * 0.55) * 0.12;
    shipGroup[2] += Math.cos(t * 0.48) * 0.10;
  }

  function projectVertex(wx, wy, wz) {
    const rx = wx - camPos[0];
    const ry = wy - camPos[1];
    const rz = wz - camPos[2];

    const d = rx * camForward[0] + ry * camForward[1] + rz * camForward[2];

    if (d <= 8 || !Number.isFinite(d)) return null;

    const s = focal / d;

    const x = (rx * camRight[0] + ry * camRight[1] + rz * camRight[2]) * s;
    const y = (rx * camUp[0] + ry * camUp[1] + rz * camUp[2]) * s;

    const sx = W * 0.5 + x;
    const sy = H * 0.5 - y;

    if (!Number.isFinite(sx) || !Number.isFinite(sy)) return null;

    return [sx, sy, d];
  }

  function updateFaceDynamic(face, t) {
    if (face.kind === KIND_WATER) {
      const wave = Math.sin(t * 0.82 + face.phase) * 0.22;
      const slow = Math.sin(t * 0.28 + face.phase) * 0.08;
      face.ox = slow;
      face.oy = face.baseY + wave;
      face.oz = Math.sin(t * 0.31 + face.phase) * 0.08;
      return;
    }

    if (face.kind === KIND_FOAM) {
      const wave = Math.sin(t * 1.15 + face.phase) * 0.17;
      face.oy = face.baseY + wave;
      face.ox = Math.sin(t * 0.42 + face.phase) * 0.10;
      face.oz = Math.cos(t * 0.37 + face.phase) * 0.08;
      return;
    }

    if (face.kind === KIND_SAIL) {
      face.ox = Math.sin(t * 0.27 + face.phase) * 0.22;
      face.oy = Math.sin(t * 0.31 + face.phase) * 0.12;
      face.oz = 0;
      return;
    }

    face.ox = face.oy = face.oz = 0;
  }

  function prepareFrame(t) {
    updateCamera();
    updateShip(t);

    for (let i = 0; i < BUCKET_COUNT; i++) buckets[i].length = 0;

    const maxDepth = dist + 240;
    const fogStart = dist + 88;
    const fogEnd = dist + 215;

    for (const face of faces) {
      updateFaceDynamic(face, t);

      const gx = face.group ? shipGroup[0] : 0;
      const gy = face.group ? shipGroup[1] : 0;
      const gz = face.group ? shipGroup[2] : 0;

      const wx = gx + face.ox + face.cx;
      const wy = gy + face.oy + face.cy;
      const wz = gz + face.oz + face.cz;

      const centerDepth =
        (wx - camPos[0]) * camForward[0] +
        (wy - camPos[1]) * camForward[1] +
        (wz - camPos[2]) * camForward[2];

      if (centerDepth <= 8 || centerDepth > maxDepth) {
        face.alphaNow = 0;
        continue;
      }

      if (face.n && !face.noCull) {
        // View direction from face toward camera.
        const vx = camPos[0] - wx;
        const vy = camPos[1] - wy;
        const vz = camPos[2] - wz;

        const facing = face.n[0] * vx + face.n[1] * vy + face.n[2] * vz;
        if (facing <= 0.015) {
          face.alphaNow = 0;
          continue;
        }
      }

      const p0 = projectVertex(gx + face.ox + face.v[0],  gy + face.oy + face.v[1],  gz + face.oz + face.v[2]);
      const p1 = projectVertex(gx + face.ox + face.v[3],  gy + face.oy + face.v[4],  gz + face.oz + face.v[5]);
      const p2 = projectVertex(gx + face.ox + face.v[6],  gy + face.oy + face.v[7],  gz + face.oz + face.v[8]);
      const p3 = projectVertex(gx + face.ox + face.v[9],  gy + face.oy + face.v[10], gz + face.oz + face.v[11]);

      if (!p0 || !p1 || !p2 || !p3) {
        face.alphaNow = 0;
        continue;
      }

      const avgD = (p0[2] + p1[2] + p2[2] + p3[2]) * 0.25;

      if (avgD <= 8 || avgD > maxDepth) {
        face.alphaNow = 0;
        continue;
      }

      const fogAlpha = 1 - (avgD - fogStart) / (fogEnd - fogStart);
      const a = face.alpha * clamp(fogAlpha, 0, 1);

      if (a <= 0.025) {
        face.alphaNow = 0;
        continue;
      }

      face.alphaNow = a;

      face.sx0 = p0[0]; face.sy0 = p0[1];
      face.sx1 = p1[0]; face.sy1 = p1[1];
      face.sx2 = p2[0]; face.sy2 = p2[1];
      face.sx3 = p3[0]; face.sy3 = p3[1];

      let bucket = Math.floor(((avgD - 8) / (maxDepth - 8)) * (BUCKET_COUNT - 1));
      bucket = clamp(bucket, 0, BUCKET_COUNT - 1);

      buckets[bucket].push(face);
    }
  }

  function drawFrame() {
    drawBackground();

    // Painter's algorithm: far buckets first.
    for (let b = BUCKET_COUNT - 1; b >= 0; b--) {
      const list = buckets[b];

      for (const face of list) {
        if (face.alphaNow <= 0.025) continue;

        ctx.globalAlpha = face.alphaNow;
        ctx.fillStyle = face.fill;

        ctx.beginPath();
        ctx.moveTo(face.sx0, face.sy0);
        ctx.lineTo(face.sx1, face.sy1);
        ctx.lineTo(face.sx2, face.sy2);
        ctx.lineTo(face.sx3, face.sy3);
        ctx.closePath();
        ctx.fill();

        // Very subtle voxel edge hint, only for large-ish faces.
        // Skips expensive strokes on tiny foam/water faces.
        if (face.alphaNow > 0.55 && face.kind !== KIND_FOAM && face.kind !== KIND_WATER) {
          ctx.strokeStyle = "rgba(0,0,0,0.10)";
          ctx.lineWidth = Math.max(0.55, Math.min(1.25, W / 1400));
          ctx.stroke();
        }
      }
    }

    ctx.globalAlpha = 1;
  }

  let start = performance.now();

  function tick(now) {
    const t = (now - start) * 0.001;

    prepareFrame(t);
    drawFrame();

    requestAnimationFrame(tick);
  }

  // ---------------------------------------------------------------------------
  // Build and go
  // ---------------------------------------------------------------------------

  buildStaticScene();
  buildShip();
  buildWater();

  // A few extra floating foam cubes for harbor feel.
  for (let i = 0; i < 28; i++) {
    const x = 54 + ((i * 7) % 12) * 0.7;
    const z = 36 + ((i * 11) % 14) * 0.7;
    addFace(0, [
      x, 0, z,
      x + 0.7, 0, z,
      x + 0.7, 0.22, z,
      x, 0.22, z
    ], "#e7f5ff", {
      normal: [0, 1, 0],
      shade: 1.04,
      alpha: 0.28,
      kind: KIND_FOAM,
      baseY: 4.1
    });
  }

  requestAnimationFrame(tick);
})();
</script>
</body>
</html>
```