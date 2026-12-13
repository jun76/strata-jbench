Here’s a complete single-file HTML voxel scene. Save it as `harbor-ship.html` and open it in Chrome.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin: 0; overflow: hidden; background: #101822; }
  canvas { display: block; width: 100vw; height: 100vh; cursor: grab; }
  #hud {
    position: fixed; top: 12px; left: 12px; font: 12px/1.4 system-ui, sans-serif;
    color: rgba(255,255,255,.72); text-shadow: 0 1px 2px rgba(0,0,0,.55);
    pointer-events: none; user-select: none;
  }
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="hud">Drag to orbit • Wheel to zoom • Right-drag to pan</div>

<script>
(() => {
const canvas = document.getElementById('c');

const gl = canvas.getContext('webgl2', { antialias: true, alpha: false, depth: true })
        || canvas.getContext('webgl',  { antialias: true, alpha: false, depth: true });

if (!gl) {
  document.body.innerHTML = '<p style="color:#fff;font-family:sans-serif">WebGL is required.</p>';
  return;
}

if (!gl.vertexAttribDivisor || !gl.drawArraysInstanced) {
  const ext = gl.getExtension('OES_instanced_arrays');
  if (!ext) {
    document.body.innerHTML = '<p style="color:#fff;font-family:sans-serif">Instanced rendering is required.</p>';
    return;
  }
  gl.vertexAttribDivisor  = ext.vertexAttribDivisorANGLE;
  gl.drawArraysInstanced  = ext.drawArraysInstancedANGLE;
  gl.drawElementsInstanced= ext.drawElementsInstancedANGLE;
}

function compile(type, src) {
  const sh = gl.createShader(type);
  gl.shaderSource(sh, src);
  gl.compileShader(sh);
  if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
  return sh;
}
function program(vs, fs) {
  const p = gl.createProgram();
  gl.attachShader(p, compile(gl.VERTEX_SHADER, vs));
  gl.attachShader(p, compile(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  return p;
}

const VS = `
precision highp float;

attribute vec3 aPos;
attribute vec3 aNormal;
attribute vec3 aOffset;
attribute vec3 aScale;
attribute vec4 aColor;

uniform mat4 uView;
uniform mat4 uProj;
uniform float uTime;

varying vec3 vNormal;
varying vec3 vWorldPos;
varying vec3 vColor;
varying float vType;

void main() {
  vec3 p = aPos * aScale + aOffset;
  float t = aColor.w;

  if (t > 0.5 && t < 1.5) {
    p.y += sin(uTime * 1.8 + aOffset.x * 0.21 + aOffset.z * 0.17) * 0.10 + 0.02;
  } else if (t > 1.5 && t < 2.5) {
    p.y += sin(uTime * 0.7 + aOffset.z * 0.12 + aOffset.x * 0.05) * 0.05;
  }

  vec4 viewPos = uView * vec4(p, 1.0);
  gl_Position = uProj * viewPos;
  vWorldPos = p;
  vColor = aColor.rgb;
  vNormal = aNormal;
  vType = t;
}
`;

const FS = `
precision highp float;

uniform vec3 uSun;
uniform vec3 uSky;
uniform vec3 uAmbSky;
uniform vec3 uAmbGround;
uniform vec3 uCam;
uniform vec2 uFog;
uniform float uTime;

varying vec3 vNormal;
varying vec3 vWorldPos;
varying vec3 vColor;
varying float vType;

void main() {
  vec3 col;

  if (vType > 3.5) {
    float pulse = 0.55 + 0.45 * sin(uTime * 2.2 + vWorldPos.x * 0.2 + vWorldPos.z * 0.3);
    col = vColor * pulse;
  } else if (vType > 2.5) {
    col = vColor;
  } else {
    vec3 n = normalize(vNormal);
    vec3 l = normalize(uSun);
    float diff = max(dot(n, l), 0.0);
    float hemi = mix(uAmbGround, uAmbSky, n.y * 0.5 + 0.5);

    vec3 v = normalize(uCam - vWorldPos);
    vec3 h = normalize(l + v);
    float spec = pow(max(dot(n, h), 0.0), vType > 0.5 ? 24.0 : 12.0) * (vType > 0.5 ? 0.32 : 0.10);

    col = vColor * (0.42 + 0.72 * diff) + hemi * 0.32 * vColor + spec;

    if (vType > 0.5 && vType < 1.5) {
      float w = sin(uTime * 1.8 + vWorldPos.x * 0.21 + vWorldPos.z * 0.17);
      col = mix(col, mix(vColor, vec3(0.74, 0.92, 1.0), 0.22 + 0.22 * max(w, 0.0)), 0.60);
    }
  }

  float dist = length(uCam - vWorldPos);
  float fog = smoothstep(uFog.x, uFog.y, dist);
  col = mix(col, uSky, fog);

  gl_FragColor = vec4(col, 1.0);
}
`;

const prog = program(VS, FS);

const cubeData = new Float32Array([
  // +X
   0.5,-0.5,-0.5,  1, 0, 0,
   0.5,-0.5, 0.5,  1, 0, 0,
   0.5, 0.5, 0.5,  1, 0, 0,
   0.5,-0.5,-0.5,  1, 0, 0,
   0.5, 0.5, 0.5,  1, 0, 0,
   0.5, 0.5,-0.5,  1, 0, 0,

  // -X
  -0.5,-0.5,-0.5, -1, 0, 0,
  -0.5, 0.5,-0.5, -1, 0, 0,
  -0.5, 0.5, 0.5, -1, 0, 0,
  -0.5,-0.5,-0.5, -1, 0, 0,
  -0.5, 0.5, 0.5, -1, 0, 0,
  -0.5,-0.5, 0.5, -1, 0, 0,

  // +Y
  -0.5, 0.5,-0.5,  0, 1, 0,
   0.5, 0.5,-0.5,  0, 1, 0,
   0.5, 0.5, 0.5,  0, 1, 0,
  -0.5, 0.5,-0.5,  0, 1, 0,
   0.5, 0.5, 0.5,  0, 1, 0,
  -0.5, 0.5, 0.5,  0, 1, 0,

  // -Y
  -0.5,-0.5,-0.5,  0,-1, 0,
  -0.5,-0.5, 0.5,  0,-1, 0,
   0.5,-0.5, 0.5,  0,-1, 0,
  -0.5,-0.5,-0.5,  0,-1, 0,
   0.5,-0.5, 0.5,  0,-1, 0,
   0.5,-0.5,-0.5,  0,-1, 0,

  // +Z
  -0.5,-0.5, 0.5,  0, 0, 1,
   0.5,-0.5, 0.5,  0, 0, 1,
   0.5, 0.5, 0.5,  0, 0, 1,
  -0.5,-0.5, 0.5,  0, 0, 1,
   0.5, 0.5, 0.5,  0, 0, 1,
  -0.5, 0.5, 0.5,  0, 0, 1,

  // -Z
  -0.5,-0.5,-0.5,  0, 0,-1,
  -0.5, 0.5,-0.5,  0, 0,-1,
   0.5, 0.5,-0.5,  0, 0,-1,
  -0.5,-0.5,-0.5,  0, 0,-1,
   0.5, 0.5,-0.5,  0, 0,-1,
   0.5,-0.5,-0.5,  0, 0,-1
]);

const cubeBuf = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, cubeBuf);
gl.bufferData(gl.ARRAY_BUFFER, cubeData, gl.STATIC_DRAW);

const offsets = [], scales = [], colors = [];

function addCube(x, y, z, sx, sy, sz, rgb, type=0) {
  offsets.push(x, y, z);
  scales.push(sx, sy, sz);
  colors.push(rgb[0], rgb[1], rgb[2], type);
}

function rgb(hex) {
  const n = parseInt(hex.slice(1), 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
}

function shade(c, f) { return [c[0] * f, c[1] * f, c[2] * f]; }

// palette
const seaDeep   = rgb('#173f6e');
const seaMid    = rgb('#295f93');
const seaLight  = rgb('#3f86bb');
const stoneDark = rgb('#596575');
const stone     = rgb('#71808f');
const land      = rgb('#6f6654');
const grass     = rgb('#689b4e');
const wood      = rgb('#a06d3f');
const woodDark  = rgb('#6f4832');
const deck      = rgb('#c08a58');
const hull      = rgb('#723a2e');
const hullDark  = rgb('#432222');
const sail      = rgb('#f2efe5');
const sailSoft  = rgb('#d9d5c8');
const flag      = rgb('#c4414b');
const crate     = rgb('#9a6a46');
const barrel    = rgb('#5d3b26');
const lamp      = rgb('#ffe49a');
const roof      = rgb('#39536f');
const towerWhite= rgb('#f0f3f8');
const towerRed  = rgb('#d05356');

// water no-go zones for structures
const blocks = [];
function block(x0, x1, z0, z1) { blocks.push([x0, x1, z0, z1]); }

function inBlock(x, z) {
  for (let i = 0; i < blocks.length; i++) {
    const b = blocks[i];
    if (x >= b[0] && x <= b[1] && z >= b[2] && z <= b[3]) return true;
  }
  return false;
}

// Ship/dock/island/boat no-water zones
block(-11, -5, -4, 9);   // ship hull
block(-4, 2, 4, 10);    // dock + gangway
block(-34, -28, -8, 4); // lighthouse island
block(-3, 2, -2, 2);    // little boat

// sea surface: cubes centered at y=-0.1, height 0.2, top y=0
const wx0 = -34, wx1 = 16, wz0 = -14, wz1 = 9;

for (let z = wz0; z <= wz1; z++) {
  for (let x = wx0; x <= wx1; x++) {
    if (inBlock(x, z)) continue;

    let base = seaMid;
    if (z < -3) base = seaDeep;
    if (z > 6 && x > -12) base = seaLight;

    const t = Math.sin((x + 3) * 0.7 + (z + 5) * 0.4 + 11.3) * 0.5 + 0.5;
    addCube(x, -0.1, z, 1, 0.2, 1, shade(base, 0.88 + 0.24 * t), 1);
  }
}

// harbor quay wall
for (let x = -20; x <= 16; x++) {
  addCube(x, 1, 10, 1, 2, 1, shade(stoneDark, 0.95 + Math.sin(x * 0.33) * 0.06));
}

// harbor land behind the wall
for (let z = 11; z <= 24; z++) {
  for (let x = -20; x <= 16; x++) {
    const c = z >= 16 ? grass : land;
    addCube(x, 1, z, 1, 2, 1, shade(c, 0.92 + Math.sin(x * 0.19 + z * 0.23) * 0.08));
  }
}

// wooden jetty from land toward ship
for (let z = 4; z <= 10; z++) {
  addCube(-0.5, 2.1, z, 6, 0.2, 1, shade(wood, 0.92 + Math.sin(z * 0.5) * 0.08));
}

// jetty supports
for (let z = 4; z <= 9; z += 2) {
  for (let x of [-3, 1]) {
    addCube(x, 1, z, 0.32, 2, 0.32, woodDark);
  }
}

// gangway between ship and jetty
addCube(-4, 2.1, 4, 1, 0.2, 1, shade(wood, 1.1));

// mooring posts on jetty
for (let z of [5, 7, 9]) {
  for (let x of [-3, 1]) addCube(x, 2.6, z, 0.28, 1, 0.28, woodDark);
}

// cargo crates/barrels near dock
addCube(-1, 2.4, 5, 0.62, 0.42, 0.62, crate);
addCube(0, 2.4, 6, 0.58, 0.42, 0.58, crate);
addCube(1, 2.4, 7, 0.60, 0.44, 0.60, crate);
addCube(-2, 2.4, 8, 0.54, 0.46, 0.54, barrel);
addCube(0, 2.45, 8.6, 0.52, 0.52, 0.52, barrel);

// warehouses
function warehouse(cx, cz, w, d, h, roofColor, wallColor) {
  const bodyY = 2 + h / 2;
  addCube(cx, bodyY, cz, w, h, d, shade(wallColor, 1.0));

  // stepped flat roof
  addCube(cx, 2 + h + 0.45, cz, w + 1.1, 0.9, d + 1.1, shade(roofColor, 1.0));
  addCube(cx, 2 + h + 1.15, cz, w * 0.62, 0.5, d * 0.75, shade(roofColor, 1.12));

  // chimney
  addCube(cx + 1.6, 2 + h + 0.7, cz - 1, 0.42, 1.2, 0.42, stone);
}

warehouse(-4, 14, 7, 6, 2.8, roof, rgb('#8a6b4d'));
warehouse(4, 15, 6, 6, 2.4, rgb('#486282'), rgb('#9b7754'));
warehouse(12, 13, 5, 4, 2.0, rgb('#334d67'), rgb('#8c7760'));

// lighthouse island
addCube(-31, 1, -2, 6, 2, 12, stoneDark);

// rocky texture on island
for (let i = 0; i < 14; i++) {
  const rx = -34 + (i % 6);
  const rz = -8 + Math.floor(i / 6) * 2;
  addCube(rx, 1.25, rz, 0.7, 0.45, 0.7, shade(stoneDark, 0.8 + (i % 3) * 0.15));
}

// striped tower
for (let i = 0; i < 8; i++) {
  const y = 2.4 + i * 0.8;
  const s = Math.max(1.2, 3.0 - i * 0.18);
  addCube(-31, y, -2, s, 0.8, s, i % 2 ? towerRed : towerWhite);
}

// lantern room and blinking light
addCube(-31, 8.4, -2, 2.0, 0.9, 2.0, rgb('#c8d4df'));
addCube(-31, 8.9, -2, 1.5, 1.0, 1.5, lamp, 3);
addCube(-31, 9.25, -2, 0.9, 0.8, 0.9, lamp, 4);
addCube(-31, 9.7, -2, 1.2, 0.35, 1.2, rgb('#556677'));

// little boat moored inside harbor
addCube(0, 0.3, 0, 3, 0.6, 4, wood);
addCube(0, 0.85, 0, 2.3, 0.22, 3.2, shade(wood, 1.2));
addCube(0, 1.45, 0, 0.22, 1.2, 0.22, woodDark);
addCube(0, 1.5, 0, 0.12, 1.0, 2, sailSoft);
addCube(-1, 0.7, -1.2, 0.25, 0.2, 0.25, barrel);

// ship hull plan: bow -> stern, broadside along -x/+x
const hullRows = [
  [-4, [-8,-7]],
  [-3, [-9,-8,-7]],
  [-2, [-10,-9,-8,-7]],
  [-1, [-11,-10,-9,-8,-7,-6]],
  [ 0, [-11,-10,-9,-8,-7,-6,-5]],
  [ 1, [-11,-10,-9,-8,-7,-6,-5]],
  [ 2, [-11,-10,-9,-8,-7,-6,-5]],
  [ 3, [-11,-10,-9,-8,-7,-6,-5]],
  [ 4, [-11,-10,-9,-8,-7,-6,-5]],
  [ 5, [-11,-10,-9,-8,-7,-6,-5]],
  [ 6, [-11,-10,-9,-8,-7,-6,-5]],
  [ 7, [-11,-10,-9,-8,-7,-6,-5]],
  [ 8, [-10,-9,-8,-7,-6]],
  [ 9, [-9,-8,-7,-6]]
];

for (const [z, xs] of hullRows) {
  for (const x of xs) {
    addCube(x, 0.6, z, 1, 1.2, 1, shade(hullDark, 0.92 + Math.sin(x * 0.31 + z * 0.2) * 0.08), 2);
    addCube(x, 1.6, z, 1, 0.9, 1, shade(hull, 1.0 + Math.sin(x * 0.23 + z * 0.4) * 0.08), 2);
    addCube(x, 2.1, z, 1, 0.3, 1, shade(deck, 0.96 + Math.sin(x * 0.27 + z * 0.33) * 0.07), 2);
  }
}

// forecastle/sterncastle
for (let z of [-2, -1]) addCube(-9, 2.45, z, 1, 0.5, 1, shade(deck, 0.9), 2);
addCube(-10, 2.45, -2, 1, 0.5, 1, shade(deck, 0.85), 2);

for (let z of [8, 9]) {
  for (let x of [-9, -8, -7]) {
    addCube(x, 2.55, z, 1, 0.6, 1, shade(deck, 0.98), 2);
  }
}

// stern lantern
addCube(-7, 2.75, 9, 0.3, 0.3, 0.3, lamp, 3);

// bowsprit
for (let i = 0; i < 4; i++) {
  const z = -5 - i * 1.2;
  const y = 2.8 + i * 0.55;
  const x = -7 + i * 0.2;
  addCube(x, y, z, 0.22, 0.24, 1.05, woodDark, 2);
}

// masts
const masts = [
  { z: 1,  h: 6.1, base: 2.3 },
  { z: 4,  h: 7.1, base: 2.3 },
  { z: 7,  h: 5.5, base: 2.3 }
];

for (const m of masts) {
  addCube(-7.5, m.base + m.h / 2, m.z, 0.30, m.h, 0.30, woodDark, 2);
}

// yards and furled/rolled sails
function yard(x, y, z, width) {
  addCube(x, y, z, width, 0.26, 0.28, woodDark, 2);
  addCube(x, y + 0.25, z, width * 0.82, 0.34, 0.34, sailSoft, 2);
}

yard(-7.5, 4.2, 1, 6.0);
yard(-7.5, 6.4, 1, 6.4);

yard(-7.5, 5.2, 4, 7.2);
yard(-7.5, 7.3, 4, 6.8);
yard(-7.5, 8.4, 4, 5.8);

yard(-7.5, 4.9, 7, 5.0);
yard(-7.5, 6.5, 7, 4.6);

// side-facing square sails visible from initial broadside view
function sideSail(x, y, z, sy, sz) {
  addCube(x, y, z, 0.12, sy, sz, sail, 2);
}

sideSail(-7.2, 5.5, 1, 2.2, 3.0);
sideSail(-7.2, 7.1, 1, 2.0, 3.2);

sideSail(-7.2, 6.25, 4, 3.1, 4.1);
sideSail(-7.2, 7.95, 4, 2.4, 3.8);

sideSail(-7.2, 5.7, 7, 2.2, 2.9);

// small flags at mast tops
addCube(-7.5, 8.9, 1, 0.22, 0.22, 0.22, flag, 2);
addCube(-7.5, 9.9, 4, 0.24, 0.24, 0.24, flag, 2);
addCube(-7.5, 8.2, 7, 0.22, 0.22, 0.22, flag, 2);

// instance buffers
const offsetBuf = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, offsetBuf);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(offsets), gl.STATIC_DRAW);

const scaleBuf = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, scaleBuf);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(scales), gl.STATIC_DRAW);

const colorBuf = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, colorBuf);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(colors), gl.STATIC_DRAW);

const aPos = gl.getAttribLocation(prog, 'aPos');
const aNormal = gl.getAttribLocation(prog, 'aNormal');
const aOffset = gl.getAttribLocation(prog, 'aOffset');
const aScale = gl.getAttribLocation(prog, 'aScale');
const aColor = gl.getAttribLocation(prog, 'aColor');

const uView = gl.getUniformLocation(prog, 'uView');
const uProj = gl.getUniformLocation(prog, 'uProj');
const uTime = gl.getUniformLocation(prog, 'uTime');
const uSun = gl.getUniformLocation(prog, 'uSun');
const uSky = gl.getUniformLocation(prog, 'uSky');
const uAmbSky = gl.getUniformLocation(prog, 'uAmbSky');
const uAmbGround = gl.getUniformLocation(prog, 'uAmbGround');
const uCam = gl.getUniformLocation(prog, 'uCam');
const uFog = gl.getUniformLocation(prog, 'uFog');

gl.useProgram(prog);

gl.bindBuffer(gl.ARRAY_BUFFER, cubeBuf);
gl.enableVertexAttribArray(aPos);
gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 24, 0);
gl.vertexAttribDivisor(aPos, 0);

gl.enableVertexAttribArray(aNormal);
gl.vertexAttribPointer(aNormal, 3, gl.FLOAT, false, 24, 12);
gl.vertexAttribDivisor(aNormal, 0);

gl.bindBuffer(gl.ARRAY_BUFFER, offsetBuf);
gl.enableVertexAttribArray(aOffset);
gl.vertexAttribPointer(aOffset, 3, gl.FLOAT, false, 0, 0);
gl.vertexAttribDivisor(aOffset, 1);

gl.bindBuffer(gl.ARRAY_BUFFER, scaleBuf);
gl.enableVertexAttribArray(aScale);
gl.vertexAttribPointer(aScale, 3, gl.FLOAT, false, 0, 0);
gl.vertexAttribDivisor(aScale, 1);

gl.bindBuffer(gl.ARRAY_BUFFER, colorBuf);
gl.enableVertexAttribArray(aColor);
gl.vertexAttribPointer(aColor, 4, gl.FLOAT, false, 0, 0);
gl.vertexAttribDivisor(aColor, 1);

const instanceCount = offsets.length / 3;

const sun = [0.42, 0.76, 0.31];
const sky = rgb('#a8c4e2');
const ambSky = rgb('#bfd9ff');
const ambGround = rgb('#3a3040');

const viewM = new Float32Array(16);
const projM = new Float32Array(16);

function norm3(a) {
  const len = Math.hypot(a[0], a[1], a[2]) || 1;
  return [a[0] / len, a[1] / len, a[2] / len];
}

function cross3(a, b) {
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
}

function dot3(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

function perspective(fovy, aspect, near, far, out) {
  const f = 1 / Math.tan(fovy / 2);
  const nf = 1 / (near - far);

  out[0] = f / aspect; out[1] = 0; out[2] = 0; out[3] = 0;
  out[4] = 0; out[5] = f; out[6] = 0; out[7] = 0;
  out[8] = 0; out[9] = 0; out[10] = (far + near) * nf; out[11] = -1;
  out[12] = 0; out[13] = 0; out[14] = 2 * far * near * nf; out[15] = 0;
}

function lookAt(eye, target, up, out) {
  const zAxis = norm3([eye[0] - target[0], eye[1] - target[1], eye[2] - target[2]]);
  let xAxis = cross3(up, zAxis);
  if (!xAxis[0] && !xAxis[1] && !xAxis[2]) xAxis = [1, 0, 0];
  xAxis = norm3(xAxis);
  const yAxis = cross3(zAxis, xAxis);

  out[0] = xAxis[0]; out[1] = yAxis[0]; out[2] = zAxis[0]; out[3] = 0;
  out[4] = xAxis[1]; out[5] = yAxis[1]; out[6] = zAxis[1]; out[7] = 0;
  out[8] = xAxis[2]; out[9] = yAxis[2]; out[10] = zAxis[2]; out[11] = 0;
  out[12] = -dot3(xAxis, eye); out[13] = -dot3(yAxis, eye); out[14] = -dot3(zAxis, eye); out[15] = 1;
}

let target = [-6, 4.0, 8];
let dist = 34;
let az = -1.05;
let el = 0.34;
let right = [1, 0, 0];
let up = [0, 1, 0];

function updateCamera() {
  const cosEl = Math.cos(el);
  const sinEl = Math.sin(el);

  const eye = [
    target[0] + dist * Math.sin(az) * cosEl,
    target[1] + dist * sinEl,
    target[2] + dist * Math.cos(az) * cosEl
  ];

  lookAt(eye, target, [0, 1, 0], viewM);

  right = [viewM[0], viewM[4], viewM[8]];
  up = [viewM[1], viewM[5], viewM[9]];

  return eye;
}

let dragging = false;
let dragButton = 0;
let lastX = 0, lastY = 0;

canvas.addEventListener('pointerdown', e => {
  dragging = true;
  dragButton = e.button;
  lastX = e.clientX; lastY = e.clientY;
  canvas.style.cursor = e.button === 2 ? 'crosshair' : 'grabbing';
});

canvas.addEventListener('pointermove', e => {
  if (!dragging) return;

  const dx = e.clientX - lastX;
  const dy = e.clientY - lastY;
  lastX = e.clientX; lastY = e.clientY;

  if (dragButton === 2 || (dragButton === 0 && e.shiftKey)) {
    const scale = dist * 0.0020;
    target[0] += right[0] * dx * scale;
    target[1] += up[0] * -dy * scale;
    target[2] += right[2] * dx * scale;
    target[1] = Math.max(1.0, Math.min(11.0, target[1]));
    target[0] = Math.max(-30, Math.min(26, target[0]));
    target[2] = Math.max(-22, Math.min(26, target[2]));
  } else {
    az -= dx * 0.0045;
    el -= dy * 0.0035;
    el = Math.max(-0.05, Math.min(1.12, el));
  }
});

window.addEventListener('pointerup', () => { dragging = false; canvas.style.cursor = 'grab'; });
canvas.addEventListener('contextmenu', e => e.preventDefault());

canvas.addEventListener('wheel', e => {
  e.preventDefault();
  dist *= Math.exp(e.deltaY * 0.0015);
  dist = Math.max(14, Math.min(80, dist));
}, { passive: false });

function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = Math.floor(canvas.clientWidth * dpr);
  const h = Math.floor(canvas.clientHeight * dpr);

  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w;
    canvas.height = h;
    gl.viewport(0, 0, canvas.width, canvas.height);
  }
}

gl.enable(gl.DEPTH_TEST);
gl.depthFunc(gl.LEQUAL);
gl.disable(gl.CULL_FACE);

const start = performance.now();

function render() {
  resize();

  const eye = updateCamera();

  perspective(0.92, canvas.width / canvas.height, 0.25, 180, projM);

  gl.clearColor(sky[0], sky[1], sky[2], 1);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

  gl.useProgram(prog);

  gl.uniformMatrix4fv(uView, false, viewM);
  gl.uniformMatrix4fv(uProj, false, projM);

  gl.uniform3f(uSun, sun[0], sun[1], sun[2]);
  gl.uniform3f(uSky, sky[0], sky[1], sky[2]);
  gl.uniform3f(uAmbSky, ambSky[0], ambSky[1], ambSky[2]);
  gl.uniform3f(uAmbGround, ambGround[0], ambGround[1], ambGround[2]);
  gl.uniform3f(uCam, eye[0], eye[1], eye[2]);
  gl.uniform2f(uFog, 18, 85);

  gl.uniform1f(uTime, (performance.now() - start) * 0.001);

  gl.drawArraysInstanced(gl.TRIANGLES, 0, 36, instanceCount);

  requestAnimationFrame(render);
}

render();
})();
</script>
</body>
</html>
```