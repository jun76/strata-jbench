Save this as a single `.html` file and open it in Chrome.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voxel Harbor — Sailing Ship Calling at Harbor</title>
<style>
  html, body {
    margin: 0;
    height: 100%;
    overflow: hidden;
    background: #76a0b8;
  }
  canvas {
    display: block;
    width: 100%;
    height: 100%;
    touch-action: none;
  }
  #ui {
    position: fixed;
    left: 12px;
    bottom: 10px;
    color: #fff;
    font: 12px system-ui, sans-serif;
    text-shadow: 0 1px 2px #000;
    pointer-events: none;
    opacity: 0.92;
  }
  #err {
    position: fixed;
    top: 0;
    left: 0;
    padding: 10px;
    background: #fff;
    color: #000;
    display: none;
    font: 14px system-ui, sans-serif;
  }
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="ui">drag to orbit · wheel to zoom · right-drag to pan</div>
<div id="err"></div>

<script>
(() => {
  const canvas = document.getElementById('c');
  const errEl = document.getElementById('err');

  const gl = canvas.getContext('webgl2', { antialias: true, alpha: false });
  if (!gl) {
    errEl.style.display = 'block';
    errEl.textContent = 'WebGL2 is required. Please open in a recent Chrome / Edge / Firefox with WebGL enabled.';
    return;
  }

  // ---------------------------------------------------------------------------
  // Utilities
  // ---------------------------------------------------------------------------

  function hash(x, y, z) {
    const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453123;
    return s - Math.floor(s);
  }

  function choose(arr, x, y, z) {
    return arr[Math.floor(hash(x, y, z) * arr.length) % arr.length];
  }

  function mix(a, b, t) {
    return [
      a[0] + (b[0] - a[0]) * t,
      a[1] + (b[1] - a[1]) * t,
      a[2] + (b[2] - a[2]) * t
    ];
  }

  function normalize3(v) {
    const l = Math.hypot(v[0], v[1], v[2]) || 1;
    return [v[0] / l, v[1] / l, v[2] / l];
  }

  function cross3(a, b) {
    return [
      a[1] * b[2] - a[2] * b[1],
      a[2] * b[0] - a[0] * b[2],
      a[0] * b[1] - a[1] * b[0]
    ];
  }

  function dot3(a, b) {
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  }

  function mat4Perspective(fovy, aspect, near, far) {
    const f = 1.0 / Math.tan(fovy * 0.5);
    const nf = 1 / (near - far);
    return new Float32Array([
      f / aspect, 0, 0, 0,
      0, f, 0, 0,
      0, 0, (far + near) * nf, -1,
      0, 0, 2 * far * near * nf, 0
    ]);
  }

  function mat4LookAt(eye, center, up) {
    const z = normalize3([eye[0] - center[0], eye[1] - center[1], eye[2] - center[2]]);
    const x = normalize3(cross3(up, z));
    const y = cross3(z, x);

    return new Float32Array([
      x[0], y[0], z[0], 0,
      x[1], y[1], z[1], 0,
      x[2], y[2], z[2], 0,
      -dot3(x, eye), -dot3(y, eye), -dot3(z, eye), 1
    ]);
  }

  function mat4Identity() {
    return new Float32Array([
      1, 0, 0, 0,
      0, 1, 0, 0,
      0, 0, 1, 0,
      0, 0, 0, 1
    ]);
  }

  function mat4Translate(x, y, z) {
    return new Float32Array([
      1, 0, 0, 0,
      0, 1, 0, 0,
      0, 0, 1, 0,
      x, y, z, 1
    ]);
  }

  // Column-major rotation around Y.
  function mat4RotateY(angle) {
    const c = Math.cos(angle);
    const s = Math.sin(angle);
    return new Float32Array([
      c, 0, -s, 0,
      0, 1,  0, 0,
      s, 0,  c, 0,
      0, 0,  0, 1
    ]);
  }

  function mat4Multiply(a, b) {
    const out = new Float32Array(16);
    for (let c = 0; c < 4; c++) {
      for (let r = 0; r < 4; r++) {
        out[c * 4 + r] =
          a[0 * 4 + r] * b[c * 4 + 0] +
          a[1 * 4 + r] * b[c * 4 + 1] +
          a[2 * 4 + r] * b[c * 4 + 2] +
          a[3 * 4 + r] * b[c * 4 + 3];
      }
    }
    return out;
  }

  function makeBuilder() {
    const data = [];
    const seen = new Set();

    function add(x, y, z, color) {
      // Rounded key avoids collisions for fractional sea y values.
      const ix = Math.round(x) + 128;
      const iy = Math.round(y) + 128;
      const iz = Math.round(z) + 128;
      const key = ix * 1048576 + iy * 1024 + iz;

      if (seen.has(key)) return;
      seen.add(key);

      data.push(x, y, z, color[0], color[1], color[2]);
    }

    return { add, data, seen };
  }

  function boxIn(b, x0, x1, y0, y1, z0, z1, color) {
    if (x0 > x1) [x0, x1] = [x1, x0];
    if (y0 > y1) [y0, y1] = [y1, y0];
    if (z0 > z1) [z0, z1] = [z1, z0];

    for (let x = x0; x <= x1; x++) {
      for (let y = y0; y <= y1; y++) {
        for (let z = z0; z <= z1; z++) {
          b.add(x, y, z, color);
        }
      }
    }
  }

  function lineIn(b, x0, y0, z0, x1, y1, z1, color) {
    const dx = x1 - x0;
    const dy = y1 - y0;
    const dz = z1 - z0;
    const steps = Math.max(Math.abs(dx), Math.abs(dy), Math.abs(dz));

    if (steps === 0) {
      b.add(x0, y0, z0, color);
      return;
    }

    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const x = Math.round(x0 + dx * t);
      const y = Math.round(y0 + dy * t);
      const z = Math.round(z0 + dz * t);
      b.add(x, y, z, color);
    }
  }

  // ---------------------------------------------------------------------------
  // Palettes
  // ---------------------------------------------------------------------------

  const C = {
    sea:        [0.13, 0.42, 0.70],
    seaDark:    [0.08, 0.30, 0.55],
    seaLight:   [0.32, 0.60, 0.80],

    stone:      [0.62, 0.61, 0.58],
    stoneLight: [0.76, 0.74, 0.69],
    stoneDark:  [0.43, 0.42, 0.41],

    woodDark:   [0.20, 0.13, 0.09],
    wood:       [0.40, 0.26, 0.16],
    woodLight:  [0.58, 0.42, 0.26],
    deck:       [0.66, 0.51, 0.31],

    mast:       [0.53, 0.40, 0.26],
    mastDark:   [0.30, 0.22, 0.15],

    sail:       [0.94, 0.92, 0.86],
    sailDark:   [0.78, 0.76, 0.70],
    rope:       [0.18, 0.13, 0.10],

    red:        [0.68, 0.16, 0.13],
    blue:       [0.19, 0.36, 0.60],

    cream:      [0.91, 0.88, 0.78],
    brick:      [0.60, 0.28, 0.24],
    roofRed:    [0.48, 0.19, 0.17],
    roofBlue:   [0.20, 0.34, 0.56],

    white:      [0.96, 0.96, 0.94],
    black:      [0.11, 0.11, 0.13],

    green:      [0.22, 0.48, 0.24],
    greenLight: [0.32, 0.58, 0.29],
    trunk:      [0.30, 0.20, 0.12],

    light:      [1.00, 0.92, 0.60],
    window:     [0.88, 0.92, 0.72]
  };

  // ---------------------------------------------------------------------------
  // Build voxel scene
  // ---------------------------------------------------------------------------

  const staticB = makeBuilder();
  const shipB   = makeBuilder();
  const waterB  = makeBuilder();

  const SEA_Y = -0.25;
  const SHIP_BASE_Y = 1.0;

  function buildWater(b) {
    for (let x = -46; x <= 46; x++) {
      for (let z = -34; z <= 15; z++) {
        const h = hash(x, 1, z);
        let col = C.sea;

        if (h < 0.18) col = C.seaDark;
        else if (h > 0.86) col = C.seaLight;

        b.add(x, SEA_Y, z, col);
      }
    }
  }

  function addBuilding(b, x0, x1, z0, z1, height, wallColor, roofColor) {
    const y0 = 5;

    for (let y = y0; y < y0 + height; y++) {
      for (let x = x0; x <= x1; x++) {
        for (let z = z0; z <= z1; z++) {
          let col = choose([wallColor, mix(wallColor, C.black, 0.10), mix(wallColor, C.white, 0.08)], x, y, z);

          if (z === z0) {
            const doorX = Math.floor((x0 + x1) / 2);
            if (y === y0 && x === doorX) {
              col = C.woodDark;
            } else if (y > y0 && ((x + z0 + 100) % 3 === 0)) {
              col = C.window;
            }
          }

          b.add(x, y, z, col);
        }
      }
    }

    // Flat roof.
    boxIn(b, x0, x1, y0 + height, y0 + height, z0, z1, roofColor);

    // Slightly inset roof cap for voxel detail.
    boxIn(b, x0 + 1, x1 - 1, y0 + height + 1, y0 + height + 1, z0 + 1, z1 - 1, mix(roofColor, C.black, 0.12));
  }

  function addTree(b, x, z) {
    boxIn(b, x, x, 5, 6, z, z, C.trunk);

    for (let y = 7; y <= 9; y++) {
      for (let lx = -1; lx <= 1; lx++) {
        for (let lz = -1; lz <= 1; lz++) {
          if (y === 9 && (lx !== 0 && lz !== 0)) continue;
          b.add(x + lx, y, z + lz, choose([C.green, C.greenLight], x + lx, y, z + lz));
        }
      }
    }
  }

  function addLighthouse(b) {
    // Foundation.
    for (let x = -29; x <= -27; x++) {
      for (let z = 3; z <= 5; z++) {
        b.add(x, 3, z, C.stoneLight);
        b.add(x, 4, z, C.stone);
      }
    }

    // Banded tower.
    for (let y = 5; y <= 13; y++) {
      const col = (Math.floor(y / 2) % 2 === 0) ? C.white : C.red;
      for (let x = -29; x <= -27; x++) {
        for (let z = 3; z <= 5; z++) {
          b.add(x, y, z, col);
        }
      }
    }

    // Gallery ring.
    for (let x = -30; x <= -26; x++) {
      for (let z = 2; z <= 6; z++) {
        if (x === -30 || x === -26 || z === 2 || z === 6) {
          b.add(x, 14, z, C.black);
        }
      }
    }

    // Lamp room.
    for (let x = -29; x <= -27; x++) {
      for (let z = 3; z <= 5; z++) {
        const frame = (x === -29 || x === -27 || z === 3 || z === 5);
        b.add(x, 15, z, frame ? C.black : C.light);
      }
    }

    // Roof.
    for (let x = -29; x <= -27; x++) {
      for (let z = 3; z <= 5; z++) {
        b.add(x, 16, z, C.black);
      }
    }
    b.add(-28, 17, 4, C.black);
    b.add(-28, 18, 4, C.black);
  }

  function buildHarbor(b) {
    // Dock ground: base + top layer.
    for (let x = -22; x <= 22; x++) {
      for (let z = 17; z <= 32; z++) {
        b.add(x, 3, z, choose([C.stoneDark, C.stone, C.stoneLight], x, 3, z));
        b.add(x, 4, z, choose([C.stone, C.stoneLight, C.stoneDark], x, 4, z));
      }
    }

    // Quay wall.
    for (let x = -22; x <= 22; x++) {
      for (let y = -2; y <= 3; y++) {
        b.add(x, y, 16, choose([C.stone, C.stoneDark, C.stoneLight], x, y, 16));
      }
    }

    // Pilings in water.
    for (let x = -20; x <= 20; x += 4) {
      for (let y = 1; y <= 4; y++) {
        b.add(x, y, 15, y === 4 ? C.woodDark : C.wood);
      }
    }

    // Left breakwater rocks.
    for (let x = -30; x <= -22; x++) {
      for (let z = 2; z <= 20; z++) {
        const r = hash(x, 2, z);
        if (r < 0.05) continue;

        let top = 1 + Math.floor(hash(x, 3, z) * 3);
        if (r > 0.94) top = 3;

        for (let y = 1; y <= top; y++) {
          b.add(x, y, z, choose([C.stoneDark, C.stone, C.stoneLight], x, y, z));
        }
      }
    }

    addLighthouse(b);

    // Warehouses and houses behind quay.
    addBuilding(b, -18, -6, 23, 29, 3, C.brick, C.roofRed);
    addBuilding(b,   2, 10, 23, 27, 2, C.cream, C.roofBlue);
    addBuilding(b,  12, 20, 24, 28, 2, C.brick, C.roofBlue);

    // Bollards.
    for (let x = -18; x <= 18; x += 6) {
      for (let y = 5; y <= 6; y++) {
        b.add(x, y, 18, C.black);
      }
    }

    // Crates.
    for (let x = -16; x <= 16; x += 2) {
      for (let z = 18; z <= 22; z += 3) {
        const r = hash(x, 5, z);
        if (r < 0.60) continue;

        const sx = 1 + Math.floor(hash(x, 6, z) * 2);
        const sy = 1 + Math.floor(hash(x, 7, z) * 2);
        const sz = 1 + Math.floor(hash(x, 8, z) * 2);

        const col = choose([C.woodLight, C.wood, C.cream, C.brick], x, 5, z);
        boxIn(b, x, x + sx - 1, 5, 5 + sy - 1, z, z + sz - 1, col);
      }
    }

    // Trees.
    addTree(b, -8, 31);
    addTree(b, 14, 31);

    // A few dock lamp posts.
    function addLamp(x, z) {
      for (let y = 5; y <= 9; y++) b.add(x, y, z, C.black);
      b.add(x, 10, z, C.light);
    }

    addLamp(-12, 20);
    addLamp(  8, 20);
  }

  function buildShip(b) {
    function hullHW(z) {
      // Local z from bow (-12) to stern (11).
      switch (z) {
        case -12: return 0;
        case -11: return 1;
        case -10: return 2;
        case -9:  return 3;
        case -8:  return 4;
        case -7:  return 5;
        case -6:  return 5;
        case -5:  return 5;
        case -4:  return 5;
        case -3:  return 5;
        case -2:  return 5;
        case -1:  return 5;
        case  0:  return 5;
        case  1:  return 5;
        case  2:  return 5;
        case  3:  return 5;
        case  4:  return 5;
        case  5:  return 5;
        case  6:  return 5;
        case  7:  return 5;
        case  8:  return 5;
        case  9:  return 5;
        case 10:  return 4;
        case 11:  return 3;
        default:  return 0;
      }
    }

    // Hull.
    const hullColors = [C.woodDark, C.black, C.wood, C.deck];

    for (let z = -12; z <= 11; z++) {
      const h = hullHW(z);
      if (h < 0) continue;

      const widths = [
        Math.max(0, h - 2),
        Math.max(1, h - 1),
        h,
        Math.max(1, h - 1)
      ];

      for (let y = 0; y <= 3; y++) {
        const w = widths[y];
        const col = hullColors[y];

        for (let x = -w; x <= w; x++) {
          b.add(x, y, z, col);
        }
      }

      // Deck rail.
      if (h > 0) {
        b.add(-h, 4, z, C.deck);
        b.add(h, 4, z, C.deck);
      }
    }

    // Deck hatches.
    boxIn(b, -2,  0, 4, 4, -3, -2, C.woodDark);
    boxIn(b, -2,  0, 4, 4,  0,  1, C.woodDark);
    boxIn(b, -1,  1, 4, 4,  3,  4, C.woodDark);

    // Fore castle.
    boxIn(b, -1, 1, 4, 4, -10, -8, C.wood);
    boxIn(b,  0, 0, 5, 5,  -9, -9, C.woodLight);

    // Stern castle / great cabin.
    for (let y = 4; y <= 6; y++) {
      for (let x = -3; x <= 3; x++) {
        for (let z = 7; z <= 11; z++) {
          let col = C.woodDark;

          if (y === 6) col = C.woodLight;

          if (y === 5 && z === 11 && (x === -2 || x === 0 || x === 2)) {
            col = C.window;
          }

          b.add(x, y, z, col);
        }
      }
    }

    // Bowsprit.
    lineIn(b, 0, 4, -12, 0, 5, -17, C.mastDark);

    // Masts.
    for (let y = 4; y <= 13; y++) b.add(0, y, -6, C.mast); // fore
    for (let y = 4; y <= 15; y++) b.add(0, y,   0, C.mast); // main
    for (let y = 4; y <= 11; y++) b.add(0, y,   6, C.mast); // mizzen

    // Square sails.
    function sail(z, y0, y1, width) {
      for (let y = y0; y <= y1; y++) {
        for (let x = -width; x <= width; x++) {
          for (let zz = z - 1; zz <= z; zz++) {
            let col = C.sail;

            if (x === -width || x === width || y === y1) col = C.sailDark;

            b.add(x, y, zz, col);
          }
        }
      }
    }

    sail(-6, 5, 8, 3);
    sail(-6, 9, 11, 2);

    sail(0, 5, 9, 4);
    sail(0, 10, 12, 3);

    sail(6, 5, 7, 3);
    sail(6, 8, 9, 2);

    // Yards.
    function yard(z, y, w) {
      for (let x = -w - 1; x <= w + 1; x++) {
        b.add(x, y, z, C.mastDark);
      }
    }

    yard(-6, 4, 3);
    yard(-6, 8, 3);
    yard(-6, 12, 2);

    yard(0, 4, 4);
    yard(0, 9, 4);
    yard(0, 13, 3);

    yard(6, 4, 3);
    yard(6, 7, 3);
    yard(6, 10, 2);

    // Spanker / gaff sail aft of mizzen.
    for (let y = 5; y <= 8; y++) {
      for (let z = 6; z <= 10; z++) {
        b.add(0, y, z, (z === 6 || z === 10 || y === 8) ? C.sailDark : C.sail);
      }
    }

    lineIn(b, 0, 4, 6, 0, 8, 10, C.mastDark); // gaff
    lineIn(b, 0, 4, 6, 0, 4, 10, C.mastDark); // boom

    // Rigging.
    lineIn(b, 0, 13, -6, 0, 5, -17, C.rope);
    lineIn(b, 0, 15,  0, 0, 5, -17, C.rope);

    lineIn(b, 0, 13, -6,  0, 15, 0, C.rope);
    lineIn(b, 0, 15,  0,  0, 11, 6, C.rope);

    lineIn(b, 0, 11,  6,  0,  4, 10, C.rope);

    lineIn(b, 0, 13, -6, -5, 4, -5, C.rope);
    lineIn(b, 0, 13, -6,  5, 4, -5, C.rope);

    lineIn(b, 0, 15,  0, -5, 4,  0, C.rope);
    lineIn(b, 0, 15,  0,  5, 4,  0, C.rope);

    lineIn(b, 0, 11,  6, -4, 4,  6, C.rope);
    lineIn(b, 0, 11,  6,  4, 4,  6, C.rope);

    // Flags.
    boxIn(b, 1, 3, 15, 16, 0,  C.red);
    boxIn(b, 1, 2, 13, 14, -6, C.blue);
  }

  buildWater(waterB);
  buildHarbor(staticB);
  buildShip(shipB);

  // ---------------------------------------------------------------------------
  // WebGL programs
  // ---------------------------------------------------------------------------

  function compileShader(type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);

    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(shader);
      console.error(log, source);
      throw new Error(log);
    }

    return shader;
  }

  function createProgram(vsSrc, fsSrc, uniformNames) {
    const program = gl.createProgram();
    const vs = compileShader(gl.VERTEX_SHADER, vsSrc);
    const fs = compileShader(gl.FRAGMENT_SHADER, fsSrc);

    gl.attachShader(program, vs);
    gl.attachShader(program, fs);
    gl.linkProgram(program);

    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      const log = gl.getProgramInfoLog(program);
      console.error(log);
      throw new Error(log);
    }

    const u = {};
    for (const name of uniformNames) u[name] = gl.getUniformLocation(program, name);
    return { program, u };
  }

  const sceneVS = `#version 300 es
precision highp float;

layout(location=0) in vec3 aPos;
layout(location=1) in vec3 aNormal;
layout(location=2) in vec3 aOffset;
layout(location=3) in vec3 aColor;

uniform mat4 uProj;
uniform mat4 uView;
uniform mat4 uGroup;
uniform vec3 uSun;
uniform float uTime;
uniform float uAnim; // 0 = static/ship, 1 = water

out vec3 vColor;
out float vDist;

void main() {
  vec3 off = aOffset;

  float crest = 0.0;

  if (uAnim > 0.5) {
    float w1 = sin(uTime * 1.05 + off.x * 0.28 + off.z * 0.19);
    float w2 = sin(uTime * 1.61 + off.x * 0.13 - off.z * 0.34);

    // Keep the vertical wave modest so rocks/pilings don't clip badly.
    off.y += w1 * 0.045 + w2 * 0.022;

    crest = 0.5 + 0.5 * sin(uTime * 1.73 + off.x * 0.22 - off.z * 0.31);
  }

  vec4 world = uGroup * vec4(aPos + off, 1.0);
  gl_Position = uProj * uView * world;

  vec3 n = normalize(mat3(uGroup) * aNormal);

  float diff = max(dot(n, uSun), 0.0);
  float hemi = 0.38 + 0.22 * (n.y * 0.5 + 0.5);

  vec3 base = aColor;
  if (uAnim > 0.5) {
    base = mix(base * 0.72, base * 1.22, crest);
  }

  vec3 lit = base * (hemi + diff * 0.62);
  lit += pow(diff, 12.0) * 0.08;

  vColor = lit;
  vDist = length((uView * world).xyz);
}`;

  const sceneFS = `#version 300 es
precision highp float;

in vec3 vColor;
in float vDist;

uniform vec3 uFogCol;

out vec4 fragColor;

void main() {
  float f = smoothstep(110.0, 380.0, vDist);
  fragColor = vec4(mix(vColor, uFogCol, f), 1.0);
}`;

  const bgVS = `#version 300 es
precision highp float;

uniform float uTanFovY;
uniform float uAspect;
uniform vec3 uForward;
uniform vec3 uRight;
uniform vec3 uUp;

out vec3 vDir;

void main() {
  vec2 p = vec2(float((gl_VertexID & 1) * 2), float((gl_VertexID >> 1) * 2));
  vec2 ndc = p * 2.0 - 1.0;

  vDir = normalize(
    uForward +
    ndc.x * uAspect * uTanFovY * uRight +
    ndc.y * uTanFovY * uUp
  );

  gl_Position = vec4(ndc, 0.0, 1.0);
}`;

  const bgFS = `#version 300 es
precision highp float;

in vec3 vDir;

uniform vec3 uSun;

out vec4 fragColor;

void main() {
  vec3 d = normalize(vDir);
  float y = d.y;

  vec3 col;

  if (y < 0.0) {
    float t = clamp(-y * 1.4, 0.0, 1.0);
    col = mix(vec3(0.36, 0.52, 0.68), vec3(0.10, 0.20, 0.34), t);
  } else {
    float t = clamp(pow(y, 0.7), 0.0, 1.0);
    col = mix(vec3(0.78, 0.92, 0.97), vec3(0.25, 0.52, 0.85), t);
  }

  float horizon = clamp(1.0 - abs(y) * 2.5, 0.0, 1.0);
  col += vec3(0.25, 0.18, 0.08) * horizon * horizon * 0.40;

  float sun = max(dot(d, uSun), 0.0);
  col += vec3(1.0, 0.90, 0.70) * pow(sun, 120.0) * 1.10;
  col += vec3(1.0, 0.75, 0.45) * pow(sun, 12.0) * 0.12;

  fragColor = vec4(col, 1.0);
}`;

  const scene = createProgram(
    sceneVS,
    sceneFS,
    ['uProj', 'uView', 'uGroup', 'uSun', 'uTime', 'uAnim', 'uFogCol']
  );

  const bg = createProgram(
    bgVS,
    bgFS,
    ['uTanFovY', 'uAspect', 'uForward', 'uRight', 'uUp', 'uSun']
  );

  // ---------------------------------------------------------------------------
  // Geometry buffers / VAOs
  // ---------------------------------------------------------------------------

  function createCubeData() {
    const out = [];

    function addFace(n, a, b, c, d) {
      const pts = [a, b, c, a, c, d];
      for (const p of pts) {
        out.push(p[0], p[1], p[2], n[0], n[1], n[2]);
      }
    }

    addFace([ 1, 0, 0], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [0.5, 0.5, 0.5], [0.5, -0.5, 0.5]);
    addFace([-1, 0, 0], [-0.5, -0.5, 0.5], [-0.5, 0.5, 0.5], [-0.5, 0.5, -0.5], [-0.5, -0.5, -0.5]);
    addFace([0,  1, 0], [-0.5, 0.5, -0.5], [-0.5, 0.5, 0.5], [0.5, 0.5, 0.5], [0.5, 0.5, -0.5]);
    addFace([0, -1, 0], [-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, -0.5, 0.5], [-0.5, -0.5, 0.5]);
    addFace([0, 0,  1], [-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5]);
    addFace([0, 0, -1], [-0.5, -0.5, -0.5], [-0.5, 0.5, -0.5], [0.5, 0.5, -0.5], [0.5, -0.5, -0.5]);

    return new Float32Array(out);
  }

  const keep = [];

  const cubeData = createCubeData();
  const cubeVertexCount = cubeData.length / 6;

  const cubeBuffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, cubeBuffer);
  gl.bufferData(gl.ARRAY_BUFFER, cubeData, gl.STATIC_DRAW);
  keep.push(cubeBuffer);

  function makeInstancedVAO(dataArray) {
    const arr = new Float32Array(dataArray);

    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, arr, gl.STATIC_DRAW);
    keep.push(buf);

    const vao = gl.createVertexArray();
    gl.bindVertexArray(vao);

    gl.bindBuffer(gl.ARRAY_BUFFER, cubeBuffer);

    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 24, 0);

    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 12);

    gl.bindBuffer(gl.ARRAY_BUFFER, buf);

    gl.enableVertexAttribArray(2);
    gl.vertexAttribPointer(2, 3, gl.FLOAT, false, 24, 0);

    gl.enableVertexAttribArray(3);
    gl.vertexAttribPointer(3, 3, gl.FLOAT, false, 24, 12);

    gl.vertexAttribDivisor(0, 0);
    gl.vertexAttribDivisor(1, 0);
    gl.vertexAttribDivisor(2, 1);
    gl.vertexAttribDivisor(3, 1);

    gl.bindVertexArray(null);

    keep.push(vao);

    return { vao, count: dataArray.length / 6 };
  }

  const staticVAO = makeInstancedVAO(staticB.data);
  const shipVAO   = makeInstancedVAO(shipB.data);
  const waterVAO  = makeInstancedVAO(waterB.data);

  // Free JS-side scene storage a little.
  staticB.data.length = 0;
  shipB.data.length = 0;
  waterB.data.length = 0;

  const bgVAO = gl.createVertexArray();
  keep.push(bgVAO);

  // ---------------------------------------------------------------------------
  // Camera / controls
  // ---------------------------------------------------------------------------

  const FOV = 50.0 * Math.PI / 180.0;

  let target = [0, 4.5, 3];
  let radius = 88;
  let theta = 2.25;
  let phi = 0.92;

  let camEye = [0, 0, 0];
  let camForward = [0, 0, -1];
  let camRight = [1, 0, 0];
  let camUp = [0, 1, 0];

  const pointers = new Map();
  let pinchActive = false;
  let pinchDist = 0;

  let lastInteract = performance.now();

  function clamp(v, a, b) {
    return Math.max(a, Math.min(b, v));
  }

  function pointerDistance() {
    const pts = Array.from(pointers.values());
    if (pts.length < 2) return 0;

    const dx = pts[0].x - pts[1].x;
    const dy = pts[0].y - pts[1].y;
    return Math.hypot(dx, dy);
  }

  function pan(dx, dy) {
    const scale = radius * 0.0022;
    target[0] += camRight[0] * dx * scale - camUp[0] * dy * scale;
    target[1] += camRight[1] * dx * scale - camUp[1] * dy * scale;
    target[2] += camRight[2] * dx * scale - camUp[2] * dy * scale;
  }

  canvas.addEventListener('contextmenu', e => e.preventDefault());

  canvas.addEventListener('pointerdown', e => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY, button: e.button });

    if (pointers.size === 2) {
      pinchActive = true;
      pinchDist = pointerDistance();
    }

    lastInteract = performance.now();
  });

  canvas.addEventListener('pointermove', e => {
    const p = pointers.get(e.pointerId);
    if (!p) return;

    const dx = e.clientX - p.x;
    const dy = e.clientY - p.y;

    p.x = e.clientX;
    p.y = e.clientY;

    lastInteract = performance.now();

    if (pointers.size >= 2 && pinchActive) {
      const d = pointerDistance();

      if (d > 0 && pinchDist > 0) {
        radius = clamp(radius * pinchDist / d, 20, 230);
        pinchDist = d;
      }
    } else if (pointers.size === 1) {
      if (p.button === 0) {
        theta += dx * 0.006;
        phi = clamp(phi - dy * 0.006, 0.18, 1.45);
      } else if (p.button === 2 || e.ctrlKey) {
        pan(dx, dy);
      }
    }
  });

  function endPointer(e) {
    pointers.delete(e.pointerId);
    if (pointers.size < 2) pinchActive = false;
  }

  canvas.addEventListener('pointerup', endPointer);
  canvas.addEventListener('pointercancel', endPointer);

  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    radius = clamp(radius * Math.exp(e.deltaY * 0.0012), 18, 230);
    lastInteract = performance.now();
  }, { passive: false });

  // ---------------------------------------------------------------------------
  // Rendering
  // ---------------------------------------------------------------------------

  const identity = mat4Identity();

  const sun = normalize3([0.45, 0.72, 0.32]);
  const sunF = new Float32Array(sun);

  const fogF = new Float32Array([0.68, 0.80, 0.90]);

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.floor(innerWidth * dpr));
    const h = Math.max(1, Math.floor(innerHeight * dpr));

    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }

    gl.viewport(0, 0, canvas.width, canvas.height);
  }

  window.addEventListener('resize', resize);
  resize();

  gl.enable(gl.DEPTH_TEST);
  gl.depthFunc(gl.LESS);
  gl.disable(gl.CULL_FACE);
  gl.disable(gl.BLEND);

  let last = performance.now();

  function drawInstanced(o) {
    if (o.count > 0) {
      gl.bindVertexArray(o.vao);
      gl.drawArraysInstanced(gl.TRIANGLES, 0, cubeVertexCount, o.count);
    }
  }

  function render(now) {
    const dt = Math.min(0.05, (now - last) * 0.001);
    last = now;

    if (now - lastInteract > 4000) {
      theta += dt * 0.055;
    }

    const time = now * 0.001;
    const aspect = canvas.width / Math.max(1, canvas.height);

    camEye = [
      target[0] + Math.sin(phi) * Math.sin(theta) * radius,
      target[1] + Math.cos(phi) * radius,
      target[2] + Math.sin(phi) * Math.cos(theta) * radius
    ];

    camForward = normalize3([target[0] - camEye[0], target[1] - camEye[1], target[2] - camEye[2]]);
    camRight = normalize3(cross3(camForward, [0, 1, 0]));
    camUp = cross3(camRight, camForward);

    const view = mat4LookAt(camEye, target, [0, 1, 0]);
    const proj = mat4Perspective(FOV, aspect, 0.5, 1200);

    gl.clearColor(0.68, 0.80, 0.90, 1.0);
    gl.depthMask(true);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

    // Background sky.
    gl.useProgram(bg.program);

    gl.uniform1f(bg.u.uTanFovY, Math.tan(FOV * 0.5));
    gl.uniform1f(bg.u.uAspect, aspect);
    gl.uniform3fv(bg.u.uForward, new Float32Array(camForward));
    gl.uniform3fv(bg.u.uRight, new Float32Array(camRight));
    gl.uniform3fv(bg.u.uUp, new Float32Array(camUp));
    gl.uniform3fv(bg.u.uSun, sunF);

    gl.depthMask(false);
    gl.disable(gl.DEPTH_TEST);

    gl.bindVertexArray(bgVAO);
    gl.drawArrays(gl.TRIANGLES, 0, 3);

    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(true);

    // Scene.
    gl.useProgram(scene.program);

    gl.uniformMatrix4fv(scene.u.uProj, false, proj);
    gl.uniformMatrix4fv(scene.u.uView, false, view);
    gl.uniform3fv(scene.u.uSun, sunF);
    gl.uniform1f(scene.u.uTime, time);
    gl.uniform3fv(scene.u.uFogCol, fogF);

    // Static harbor.
    gl.uniformMatrix4fv(scene.u.uGroup, false, identity);
    gl.uniform1f(scene.u.uAnim, 0.0);
    drawInstanced(staticVAO);

    // Ship: gentle bob and sway.
    const shipY = SHIP_BASE_Y + Math.sin(time * 1.10) * 0.035;
    const shipYaw = -0.32 + Math.sin(time * 0.32) * 0.025;

    const shipGroup = mat4Multiply(
      mat4Translate(0, shipY, 2),
      mat4RotateY(shipYaw)
    );

    gl.uniformMatrix4fv(scene.u.uGroup, false, shipGroup);
    gl.uniform1f(scene.u.uAnim, 0.0);
    drawInstanced(shipVAO);

    // Water with shader wave animation.
    gl.uniformMatrix4fv(scene.u.uGroup, false, identity);
    gl.uniform1f(scene.u.uAnim, 1.0);
    drawInstanced(waterVAO);

    requestAnimationFrame(render);
  }

  requestAnimationFrame(render);
})();
</script>
</body>
</html>
```