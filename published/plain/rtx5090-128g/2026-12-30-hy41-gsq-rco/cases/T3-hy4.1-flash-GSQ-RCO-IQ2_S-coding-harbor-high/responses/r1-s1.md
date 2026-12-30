Paste this into a single file like `voxel-harbor.html` and open it in Chrome:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Voxel Harbor - Sailing Ship Calling at a Harbor</title>
  <style>
    html, body {
      margin: 0;
      height: 100%;
      overflow: hidden;
      background: #9bd9f2;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    canvas { display: block; }
    #hud {
      position: fixed;
      left: 14px;
      bottom: 14px;
      padding: 10px 13px;
      color: #183447;
      background: rgba(238, 250, 255, 0.78);
      border: 1px solid rgba(255, 255, 255, 0.75);
      border-radius: 10px;
      box-shadow: 0 6px 20px rgba(15, 50, 70, 0.12);
      pointer-events: none;
      backdrop-filter: blur(4px);
    }
    #hud strong { display: block; font-size: 14px; letter-spacing: 0.02em; }
    #hud span { display: block; margin-top: 3px; font-size: 12px; opacity: 0.78; }
  </style>
</head>
<body>
<div id="hud">
  <strong>Voxel Harbor</strong>
  <span>Drag to orbit · Scroll to zoom · Right-drag to pan</span>
</div>

<script type="module">
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
import { OrbitControls } from 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js';

function mulberry32(a) {
  return function () {
    a |= 0;
    a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

const rand = mulberry32(4452475955);
const UP = new THREE.Vector3(0, 1, 0);

const C = {
  water1: '#167fb0', water2: '#1a8fbd', water3: '#209cc8', water4: '#12729f', water5: '#2ba9d2',
  foam: '#e7fbff', foam2: '#bfeef8',

  stone1: '#7d8792', stone2: '#8b949e', stone3: '#6d7681', stoneLight: '#a8b1ba',
  stones: ['#7d8792', '#8b949e', '#6d7681', '#96a0aa'],

  woodDark: '#5b3a20', woodMid: '#85562c', woodLight: '#b17a44',
  deck: '#c99a61', rail: '#d9b47b', pierWood1: '#9b6838', pierWood2: '#ad7844',

  hullDark: '#3d2415', hullMid: '#6b3f21', hullRed: '#9f3f31',
  cream: '#f1e4c9', roofRed: '#b8443a', roofTerra: '#c96b42', roofSlate: '#3b596e',
  wallBlue: '#d9e4df', brick: '#b7654f', window: '#213948', door: '#4a2c20',

  iron: '#2b3036', ironLight: '#4b535b', rope: '#d2b78a', ropeDark: '#4a3524',
  mast: '#5d3b22', sail: '#f8f3df', sailShade: '#e2d7bd',
  flagRed: '#c93b3b', flagWhite: '#f7f1e4',

  crate: '#bd8146', crateDark: '#8b582d', barrel: '#6e4326',
  lampGlow: '#ffe083', cloud: '#f4fbff', cloudShade: '#d7eef9',
  red: '#c9443b', white: '#f4eee0', orange: '#e69b39',
  craneRed: '#c5483b', clock: '#fff7d6', brass: '#e5b94b'
};

const GLOW_MAT = new THREE.MeshStandardMaterial({
  color: C.lampGlow,
  emissive: C.lampGlow,
  emissiveIntensity: 0.85,
  roughness: 0.3
});

class VoxelBuilder {
  constructor() {
    this.items = [];
  }

  add(x, y, z, sx = 1, sy = 1, sz = 1, color = '#ffffff', ry = 0) {
    this.items.push({ x, y, z, sx, sy, sz, color, ry });
  }

  build(opts = {}) {
    const geometry = new THREE.BoxGeometry(1, 1, 1);
    const material = new THREE.MeshStandardMaterial({
      roughness: 0.85,
      metalness: 0.0,
      ...opts
    });

    const mesh = new THREE.InstancedMesh(geometry, material, this.items.length);
    const dummy = new THREE.Object3D();
    const color = new THREE.Color();

    for (let i = 0; i < this.items.length; i++) {
      const it = this.items[i];
      dummy.position.set(it.x, it.y, it.z);
      dummy.rotation.set(0, it.ry, 0);
      dummy.scale.set(it.sx, it.sy, it.sz);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      color.set(it.color);
      mesh.setColorAt(i, color);
    }

    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }
}

function pick(arr) {
  return arr[Math.floor(rand() * arr.length)];
}

function shadeColor(hex, delta) {
  const c = new THREE.Color(hex);
  c.offsetHSL(0, 0, delta);
  return '#' + c.getHexString();
}

function createSkyTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 8;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  const g = ctx.createLinearGradient(0, 0, 0, 512);
  g.addColorStop(0.0, '#4ea9e6');
  g.addColorStop(0.55, '#8fd2f2');
  g.addColorStop(0.82, '#cbeaf8');
  g.addColorStop(1.0, '#e3f4fb');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 8, 512);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const scene = new THREE.Scene();
scene.background = createSkyTexture();
scene.fog = new THREE.Fog(0xccecf8, 70, 165);

const camera = new THREE.PerspectiveCamera(
  window.innerWidth < 700 ? 60 : 45,
  window.innerWidth / window.innerHeight,
  0.1,
  250
);
camera.position.set(34, 23, 38);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 16;
controls.maxDistance = 100;
controls.maxPolarAngle = Math.PI * 0.49;
controls.update();

scene.add(new THREE.HemisphereLight(0xdff5ff, 0x5a6a55, 0.85));
scene.add(new THREE.AmbientLight(0xffffff, 0.18));

const sun = new THREE.DirectionalLight(0xfff2d5, 2.1);
sun.position.set(-28, 48, 28);
sun.target.position.set(0, 2, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -58;
sun.shadow.camera.right = 58;
sun.shadow.camera.top = 58;
sun.shadow.camera.bottom = -58;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 150;
sun.shadow.bias = -0.0005;
sun.shadow.normalBias = 0.02;
scene.add(sun);
scene.add(sun.target);

const SHIP_POS = { x: -1, y: 0, z: -6 };
const SHIP_YAW = -0.22;
let lighthouseBeam = null;

const waterB = new VoxelBuilder();
const foamB = new VoxelBuilder();
const landB = new VoxelBuilder();
const cloudB = new VoxelBuilder();

buildWater(waterB, foamB);
buildQuay(landB, foamB);
buildBreakwaterAndLighthouse(landB, foamB);
buildPier(landB, foamB);
buildWarehouses(landB);
buildCraneAndCargo(landB);
buildLamps(landB);
buildClouds(cloudB);
buildShipWake(foamB);

const waterMesh = waterB.build({ roughness: 0.35, metalness: 0.08 });
waterMesh.castShadow = false;
waterMesh.receiveShadow = true;
scene.add(waterMesh);

const foamMesh = foamB.build({ roughness: 0.7 });
foamMesh.castShadow = false;
foamMesh.receiveShadow = false;
scene.add(foamMesh);

const landMesh = landB.build({ roughness: 0.88 });
scene.add(landMesh);

const cloudMesh = cloudB.build({ roughness: 1.0 });
cloudMesh.castShadow = false;
cloudMesh.receiveShadow = false;
scene.add(cloudMesh);

buildLighthouseGlow();

const shipGroup = new THREE.Group();
shipGroup.position.set(SHIP_POS.x, SHIP_POS.y, SHIP_POS.z);
shipGroup.rotation.y = SHIP_YAW;
scene.add(shipGroup);

const shipB = new VoxelBuilder();
buildShip(shipB);
const shipMesh = shipB.build({ roughness: 0.82 });
shipGroup.add(shipMesh);

buildShipRigging(shipGroup);
const flag = buildFlag(shipGroup);
const moorings = buildMooringLines();
const gulls = buildGulls();

const clock = new THREE.Clock();

function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  shipGroup.position.y = Math.sin(t * 1.15) * 0.10;
  shipGroup.rotation.z = Math.sin(t * 0.8) * 0.018;
  shipGroup.rotation.x = Math.sin(t * 1.35 + 0.6) * 0.012;
  shipGroup.updateMatrixWorld(true);

  updateMoorings();

  if (flag) flag.rotation.y = Math.sin(t * 2.1) * 0.16;
  if (lighthouseBeam) lighthouseBeam.rotation.y = t * 0.45;

  for (const g of gulls) {
    g.group.position.set(
      g.baseX + Math.sin(t * 0.35 + g.phase) * 1.3,
      g.baseY + Math.sin(t * 1.0 + g.phase) * 0.35,
      g.baseZ + Math.cos(t * 0.28 + g.phase) * 0.7
    );
    const flap = Math.sin(t * 5.5 + g.phase) * 0.28;
    g.leftPivot.rotation.z = 0.28 + flap;
    g.rightPivot.rotation.z = -0.28 - flap;
  }

  controls.update();
  renderer.render(scene, camera);
}

animate();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.fov = window.innerWidth < 700 ? 60 : 45;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

function buildWater(water, foam) {
  const waterCols = [C.water1, C.water2, C.water3, C.water4, C.water5];

  for (let x = -42; x < 42; x++) {
    for (let z = -32; z < 25; z++) {
      const wave = Math.sin(x * 0.35 + z * 0.22) * 0.045
                 + Math.sin(z * 0.72 - x * 0.11) * 0.025;
      const idx = (Math.floor(rand() * waterCols.length) + (wave > 0 ? 1 : 0)) % waterCols.length;
      water.add(x + 0.5, -0.25 + wave, z + 0.5, 1, 0.5, 1, waterCols[idx]);
    }
  }

  for (let i = 0; i < 90; i++) {
    foam.add(
      -38 + rand() * 74,
      0.025,
      -28 + rand() * 34,
      0.35 + rand() * 0.4,
      0.04,
      0.18,
      pick([C.foam, C.foam2])
    );
  }
}

function buildQuay(land, foam) {
  for (let x = -28; x < 30; x++) {
    for (let y = 0; y < 2; y++) {
      land.add(x + 0.5, y + 0.5, 7.5, 1, 1, 1, pick(C.stones));
    }

    if ((x + 28) % 6 === 0) {
      land.add(x + 0.5, 0.75, 6.8, 0.8, 1.5, 0.7, pick(C.stones));
      land.add(x + 0.5, 2.25, 6.8, 0.9, 0.5, 0.7, C.stoneLight);
    }

    foam.add(x + 0.5, 0.03, 6.62, 0.98, 0.05, 0.34, pick([C.foam, C.foam2]));
  }

  for (let x = -28; x < 30; x++) {
    for (let z = 7; z < 23; z++) {
      land.add(
        x + 0.5,
        2.5,
        z + 0.5,
        1,
        1,
        1,
        ((x + z) % 5 === 0) ? C.stoneLight : pick(C.stones)
      );
    }
    land.add(x + 0.5, 3.08, 7.15, 1, 0.16, 0.45, C.stoneLight);
  }

  for (let x = -26; x <= 28; x += 6) {
    addBollard(land, x + 0.5, 3.0, 7.35);
  }

  // Stone steps down to the water.
  for (let z = 5; z < 7; z++) {
    const h = z - 4;
    land.add(-14.5, h / 2, z + 0.5, 2, h, 1, pick(C.stones));
  }
}

function buildBreakwaterAndLighthouse(land, foam) {
  for (let x = -36; x < -26; x++) {
    for (let z = 0; z < 9; z++) {
      for (let y = 0; y < 3; y++) {
        land.add(x + 0.5, y + 0.5, z + 0.5, 1, 1, 1, pick(C.stones));
      }
    }
    foam.add(x + 0.5, 0.03, -0.35, 0.9, 0.05, 0.35, C.foam2);
  }

  for (let z = 0; z < 9; z++) {
    foam.add(-36.35, 0.03, z + 0.5, 0.35, 0.05, 0.9, C.foam2);
    if (z < 7) foam.add(-25.65, 0.03, z + 0.5, 0.35, 0.05, 0.9, C.foam2);
  }

  // Lower lighthouse tower.
  for (let ly = 0; ly < 8; ly++) {
    const color = Math.floor(ly / 2) % 2 === 0 ? C.white : C.red;
    for (let x = -31; x <= -29; x++) {
      for (let z = 3; z <= 5; z++) {
        land.add(x, 3.5 + ly, z, 1, 1, 1, color);
      }
    }
  }

  // Upper lighthouse tower.
  for (let ly = 0; ly < 4; ly++) {
    const color = Math.floor((ly + 2) / 2) % 2 === 0 ? C.white : C.red;
    for (const x of [-30.5, -29.5]) {
      for (const z of [3.5, 4.5]) {
        land.add(x, 11.5 + ly, z, 1, 1, 1, color);
      }
    }
  }

  land.add(-30, 7.5, 2.45, 0.5, 0.8, 0.12, C.window);
  land.add(-30, 13.0, 2.94, 0.45, 0.7, 0.12, C.window);

  land.add(-30, 17.05, 4, 3.0, 0.5, 3.0, C.red);
  land.add(-30, 17.55, 4, 2.0, 0.55, 2.0, C.red);
  land.add(-30, 18.1, 4, 0.6, 0.7, 0.6, C.brass);
}

function buildLighthouseGlow() {
  const glowMat = new THREE.MeshStandardMaterial({
    color: C.lampGlow,
    emissive: C.lampGlow,
    emissiveIntensity: 1.2,
    roughness: 0.25
  });

  const lantern = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.8, 1.7), glowMat);
  lantern.position.set(-30, 15.9, 4);
  scene.add(lantern);

  const frameMat = new THREE.MeshStandardMaterial({ color: C.iron, roughness: 0.7 });
  for (const dx of [-0.85, 0.85]) {
    for (const dz of [-0.85, 0.85]) {
      const bar = new THREE.Mesh(new THREE.BoxGeometry(0.18, 1.85, 0.18), frameMat);
      bar.position.set(-30 + dx, 15.9, 4 + dz);
      scene.add(bar);
    }
  }

  const light = new THREE.PointLight(0xffd87a, 2.5, 42, 1.5);
  light.position.set(-30, 16, 4);
  scene.add(light);

  const pivot = new THREE.Group();
  pivot.position.set(-30, 15.9, 4);

  const beamMat = new THREE.MeshBasicMaterial({
    color: 0xffe6a3,
    transparent: true,
    opacity: 0.075,
    blending: THREE.AdditiveBlending,
    depthWrite: false
  });
  const beam = new THREE.Mesh(new THREE.BoxGeometry(28, 2.2, 2.2), beamMat);
  beam.position.set(14, 0, 0);
  pivot.add(beam);
  scene.add(pivot);

  lighthouseBeam = pivot;
}

function buildPier(land, foam) {
  for (const x of [14.5, 18.5, 22.5]) {
    for (const z of [-3.5, 0.5, 4.5]) {
      land.add(x, 0.5, z, 0.7, 4.0, 0.7, C.woodDark);
    }
  }

  for (let x = 14; x < 23; x++) {
    for (let z = -4; z < 7; z++) {
      land.add(
        x + 0.5,
        2.8,
        z + 0.5,
        1,
        0.4,
        1,
        (x + z) % 2 === 0 ? C.pierWood1 : C.pierWood2
      );
    }
  }

  for (const x of [14.35, 22.65]) {
    land.add(x, 2.55, 1.5, 0.35, 0.4, 11, C.woodDark);
  }

  for (const z of [-3.5, 0.5, 4.5]) {
    addBollard(land, 14.4, 3.0, z);
    addBollard(land, 22.5, 3.0, z);
  }

  for (let z = -4; z < 7; z++) {
    foam.add(13.7, 0.03, z + 0.5, 0.35, 0.05, 0.95, C.foam2);
    foam.add(23.3, 0.03, z + 0.5, 0.35, 0.05, 0.95, C.foam2);
  }
  for (let x = 14; x < 23; x++) {
    foam.add(x + 0.5, 0.03, -4.35, 0.95, 0.05, 0.35, C.foam);
  }
}

function addBollard(land, x, baseY, z) {
  land.add(x, baseY + 0.45, z, 0.55, 0.9, 0.55, C.iron);
  land.add(x, baseY + 0.98, z, 0.75, 0.25, 0.75, C.ironLight);
}

function buildWarehouses(land) {
  addBuilding(land, -25, 11, 12, 8, 5, C.cream, C.roofRed, C.woodMid);
  addBuilding(land, -10, 12, 11, 8, 4, C.wallBlue, C.roofSlate, C.cream);
  addBuilding(land, 3, 13, 9, 8, 6, C.cream, C.roofTerra, C.woodDark);
  addBuilding(land, 23, 12, 7, 8, 4, C.brick, C.roofSlate, C.cream);

  // Harbor-master clock on the front of the taller building.
  land.add(7.5, 8.0, 12.85, 1.4, 1.4, 0.25, C.cream);
  land.add(7.5, 8.0, 12.68, 0.85, 0.85, 0.12, C.clock);
  land.add(7.5, 8.0, 12.60, 0.1, 0.55, 0.08, C.iron);
  land.add(7.5, 8.0, 12.60, 0.42, 0.1, 0.08, C.iron);
}

function addBuilding(land, x0, z0, w, d, h, wallColor, roofColor, trimColor) {
  const doorX = x0 + Math.floor(w / 2);

  for (let ly = 0; ly < h; ly++) {
    const y = 3.5 + ly;
    for (let x = x0; x < x0 + w; x++) {
      for (let z = z0; z < z0 + d; z++) {
        const boundary = x === x0 || x === x0 + w - 1 || z === z0 || z === z0 + d - 1;
        if (!boundary) continue;

        const isFront = z === z0;
        const isWindow = isFront && (ly === 2 || ly === 3) && ((x - x0) % 3 === 1) && x !== doorX;
        const isDoor = isFront && ly <= 1 && x === doorX;

        let col = rand() < 0.16 ? shadeColor(wallColor, (rand() - 0.5) * 0.08) : wallColor;
        if (isWindow) col = C.window;
        if (isDoor) col = C.door;

        land.add(x + 0.5, y, z + 0.5, 1, 1, 1, col);
      }
    }
  }

  for (let x = x0; x < x0 + w; x++) {
    land.add(x + 0.5, 3 + h - 0.05, z0 - 0.05, 1, 0.16, 0.25, trimColor);
  }

  const maxStep = Math.min(3, Math.floor(d / 2));
  for (let s = 0; s <= maxStep; s++) {
    const y = 3 + h + s + 0.5;
    for (let x = x0 - s; x < x0 + w + s; x++) {
      for (let z = z0 + s; z < z0 + d - s; z++) {
        const roofCol = rand() < 0.18 ? shadeColor(roofColor, (rand() - 0.5) * 0.08) : roofColor;
        land.add(x + 0.5, y, z + 0.5, 1, 1, 1, roofCol);
      }
    }
  }

  const roofTop = 3 + h + maxStep + 1;
  const cx = x0 + w - 2;
  const cz = z0 + d - 2;
  land.add(cx + 0.5, roofTop + 0.9, cz + 0.5, 1.1, 1.8, 1.1, pick(C.stones));
  land.add(cx + 0.5, roofTop + 1.9, cz + 0.5, 1.45, 0.25, 1.45, C.stoneLight);
}

function buildCraneAndCargo(land) {
  // Blocky harbor crane.
  for (let ly = 0; ly < 10; ly++) {
    for (const x of [17.5, 18.5]) {
      for (const z of [9.5, 10.5]) {
        land.add(x, 3.5 + ly, z, 1, 1, 1, ly % 2 === 0 ? C.craneRed : C.white);
      }
    }
  }

  for (let z = -3; z <= 12; z++) {
    land.add(18, 13.2, z + 0.5, 1.4, 0.7, 1, C.craneRed);
  }

  land.add(18, 12.5, 13.0, 2.0, 1.3, 2.5, C.iron);
  land.add(18, 12.7, -2.5, 0.7, 0.7, 0.7, C.iron);

  for (let i = 0; i < 6; i++) {
    land.add(18, 12.4 - i * 0.65, 9.5 - i, 0.65, 0.65, 0.65, C.craneRed);
  }

  addRod(scene, [18, 12.4, -2.5], [18, 5.9, -2.5], 0.05, C.ropeDark);
  land.add(18, 5.85, -2.5, 0.35, 0.35, 0.35, C.iron);
  addCrate(land, 18, 4.2, -2.5, 1.6, C.crate);

  // Cargo stacks on the quay and pier.
  addCrate(land, -12.5, 3.0, 8.5, 1.2, C.crate);
  addCrate(land, -11.2, 3.0, 8.5, 1.1, C.crateDark);
  addCrate(land, -12.5, 4.2, 8.5, 1.0, C.crate);

  addCrate(land, -6.0, 3.0, 9.2, 1.3, C.crate);
  addBarrel(land, -4.4, 3.0, 9.2);
  addBarrel(land, -3.3, 3.0, 9.2);

  addCrate(land, 12.5, 3.0, 8.7, 1.2, C.crate);
  addCrate(land, 12.5, 4.2, 8.7, 1.0, C.crateDark);

  addCrate(land, 15.5, 3.0, 2.0, 1.2, C.crate);
  addCrate(land, 17.0, 3.0, 2.0, 1.0, C.crateDark);
  addCrate(land, 16.2, 4.2, 2.0, 0.95, C.crate);
  addBarrel(land, 20.3, 3.0, 4.3);
  addBarrel(land, 21.4, 3.0, 4.3);
}

function addCrate(land, x, bottomY, z, size = 1, color = C.crate) {
  const cy = bottomY + size / 2;
  const dark = shadeColor(color, -0.08);
  const light = shadeColor(color, 0.08);

  land.add(x, cy, z, size, size, size, color);
  land.add(x, cy, z - size / 2 - 0.03, size * 0.92, 0.14, 0.06, dark);
  land.add(x, cy, z + size / 2 + 0.03, size * 0.92, 0.14, 0.06, dark);
  land.add(x - size / 2 - 0.03, cy, z, 0.06, size * 0.92, 0.14, dark);
  land.add(x + size / 2 + 0.03, cy, z, 0.06, size * 0.92, 0.14, dark);
  land.add(x, bottomY + size + 0.03, z, size * 0.92, 0.06, size * 0.92, light);
}

function addBarrel(land, x, bottomY, z) {
  land.add(x, bottomY + 0.6, z, 0.85, 1.2, 0.85, C.barrel);
  land.add(x, bottomY + 0.28, z, 0.92, 0.13, 0.92, C.iron);
  land.add(x, bottomY + 0.92, z, 0.92, 0.13, 0.92, C.iron);
  land.add(x, bottomY + 1.23, z, 0.72, 0.06, 0.72, C.woodLight);
}

function buildLamps(land) {
  const positions = [
    [-22, 3.0, 8.2], [-5, 3.0, 8.2], [10, 3.0, 8.2], [25, 3.0, 8.2],
    [15, 3.0, -3.5], [21, 3.0, -3.5], [15, 3.0, 4.5]
  ];

  for (const [x, baseY, z] of positions) {
    addLamp(land, x, baseY, z);
  }

  const pierLight = new THREE.PointLight(0xffd27a, 0.55, 16, 2);
  pierLight.position.set(15, 6.5, -3.5);
  scene.add(pierLight);
}

function addLamp(land, x, baseY, z) {
  land.add(x, baseY + 1.4, z, 0.22, 2.8, 0.22, C.iron);
  land.add(x, baseY + 2.85, z, 0.75, 0.18, 0.75, C.iron);
  land.add(x, baseY + 3.55, z, 0.75, 0.18, 0.75, C.iron);
  addGlowBox(scene, x, baseY + 3.2, z, 0.55, 0.6, 0.55, GLOW_MAT);
}

function addGlowBox(parent, x, y, z, sx, sy, sz, mat = GLOW_MAT) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat);
  mesh.position.set(x, y, z);
  parent.add(mesh);
  return mesh;
}

function buildClouds(clouds) {
  const clusters = [
    { x: -26, y: 23, z: -18, s: 1.2 },
    { x: 14, y: 25, z: -22, s: 1.5 },
    { x: 34, y: 22, z: 6, s: 1.0 },
    { x: -8, y: 27, z: 16, s: 1.1 },
    { x: 30, y: 26, z: -16, s: 0.9 }
  ];

  for (const c of clusters) {
    clouds.add(c.x, c.y, c.z, 7 * c.s, 1.2 * c.s, 3 * c.s, C.cloud);
    clouds.add(c.x - 1.5 * c.s, c.y + 0.8 * c.s, c.z, 4 * c.s, 1.2 * c.s, 2.5 * c.s, C.cloud);
    clouds.add(c.x + 2 * c.s, c.y + 0.7 * c.s, c.z + 0.4 * c.s, 3 * c.s, 1.1 * c.s, 2.2 * c.s, C.cloudShade);
    clouds.add(c.x, c.y - 0.45 * c.s, c.z, 5.5 * c.s, 0.5 * c.s, 2.6 * c.s, C.cloudShade);
  }
}

function shipLocalToWorld(x, z) {
  const c = Math.cos(SHIP_YAW);
  const s = Math.sin(SHIP_YAW);
  return {
    x: SHIP_POS.x + c * x + s * z,
    z: SHIP_POS.z - s * x + c * z
  };
}

function buildShipWake(foam) {
  for (let x = -9; x <= 9; x++) {
    for (const side of [-1, 1]) {
      const p = shipLocalToWorld(x, side * 3.55);
      foam.add(p.x, 0.04, p.z, 0.9, 0.05, 0.28, C.foam2, SHIP_YAW);
    }
  }

  for (let i = 1; i <= 6; i++) {
    for (const side of [-1, 1]) {
      const p = shipLocalToWorld(9 + i * 1.1, side * (0.4 + i * 0.55));
      foam.add(p.x, 0.045, p.z, 0.7, 0.05, 0.22, C.foam, SHIP_YAW + side * 0.5);
    }
  }

  for (let i = 1; i <= 7; i++) {
    for (const side of [-1, 1]) {
      const p = shipLocalToWorld(-10 - i * 1.2, side * (0.3 + i * 0.22));
      foam.add(p.x, 0.03, p.z, 0.9, 0.04, 0.2, C.foam2, SHIP_YAW - side * 0.15);
    }
  }
}

function buildShip(b) {
  function hullHalfWidth(x) {
    if (x <= -9) return 2;
    if (x <= 6) return 3;
    if (x === 7) return 2;
    if (x === 8) return 2;
    if (x === 9) return 1;
    return 0;
  }

  // Hull.
  for (let x = -10; x <= 10; x++) {
    const topW = hullHalfWidth(x);
    const bottomW = Math.max(0, topW - 1);

    for (let y = -1; y <= 2; y++) {
      const w = y < 1 ? bottomW : topW;
      for (let z = -w; z <= w; z++) {
        let col;
        if (y === -1) col = C.hullDark;
        else if (y === 0) col = (Math.abs(z) === w) ? C.hullDark : C.hullMid;
        else if (y === 1) col = (Math.abs(z) === w) ? C.hullRed : C.hullMid;
        else col = (Math.abs(z) === w) ? C.rail : C.deck;
        b.add(x, y, z, 1, 1, 1, col);
      }
    }

    if (topW > 0 && (x + 10) % 2 === 0) {
      b.add(x, 3, -topW, 0.65, 0.75, 0.65, C.rail);
      b.add(x, 3, topW, 0.65, 0.75, 0.65, C.rail);
    }

    if (topW >= 2 && x >= -7 && x <= 6 && (x + 7) % 3 === 0) {
      b.add(x, 1.15, -topW - 0.52, 0.45, 0.45, 0.08, C.iron);
      b.add(x, 1.15, topW + 0.52, 0.45, 0.45, 0.08, C.iron);
    }
  }

  // Stern cabin.
  for (let y = 3; y <= 4; y++) {
    for (let x = -9; x <= -6; x++) {
      for (let z = -2; z <= 2; z++) {
        const boundary = x === -9 || x === -6 || z === -2 || z === 2;
        if (boundary) b.add(x, y, z, 1, 1, 1, C.cream);
      }
    }
  }
  b.add(-5.45, 4, -1, 0.12, 0.55, 0.55, C.window);
  b.add(-5.45, 4, 1, 0.12, 0.55, 0.55, C.window);
  b.add(-9.55, 4, -1, 0.12, 0.55, 0.55, C.window);
  b.add(-9.55, 4, 1, 0.12, 0.55, 0.55, C.window);

  for (let x = -10; x <= -5; x++) {
    for (let z = -3; z <= 3; z++) {
      b.add(x, 5, z, 1, 1, 1, C.roofRed);
    }
  }

  // Ship wheel.
  b.add(-5, 3, 0, 0.4, 0.8, 0.4, C.woodDark);
  b.add(-5, 3.8, 0, 0.22, 0.22, 0.9, C.brass);
  b.add(-5, 3.8, 0, 0.22, 0.9, 0.22, C.brass);

  // Bowsprit steps.
  b.add(10, 3.5, 0, 1, 0.5, 0.6, C.deck);
  b.add(11, 3.8, 0, 1, 0.45, 0.5, C.deck);
  b.add(12, 4.1, 0, 1, 0.4, 0.45, C.deck);
  b.add(13, 4.4, 0, 1, 0.35, 0.35, C.rail);

  // Masts.
  for (let i = 0; i < 15; i++) b.add(-2, 3 + i, 0, 0.55, 1, 0.55, C.mast);
  for (let i = 0; i < 13; i++) b.add(5, 3 + i, 0, 0.5, 1, 0.5, C.mast);

  // Yards and square sails.
  addYard(b, -2, 6, 5);
  addYard(b, -2, 11, 5);
  addYard(b, -2, 15, 4);
  addYard(b, -2, 17, 3);

  addSquareSail(b, -2, 6, 11, 4);
  addSquareSail(b, -2, 11, 15, 3);
  addSquareSail(b, -2, 15, 17, 2);

  addYard(b, 5, 6, 4);
  addYard(b, 5, 10, 4);
  addYard(b, 5, 14, 3);

  addSquareSail(b, 5, 6, 10, 3);
  addSquareSail(b, 5, 10, 14, 2);

  // Triangular jib sail.
  for (let y = 5; y <= 14; y++) {
    const xMax = 13 - (y - 4) * (8 / 11);
    for (let x = 5; x <= Math.floor(xMax); x++) {
      const col = (y % 3 === 0 || x === 5) ? C.sailShade : C.sail;
      b.add(x, y, 0.35, 0.92, 0.92, 0.25, col);
    }
  }
}

function addYard(b, x, y, span) {
  for (let z = -span; z <= span; z++) {
    b.add(x + 0.2, y, z, 0.5, 0.35, 0.9, C.mast);
  }
}

function addSquareSail(b, mastX, lowerY, upperY, span) {
  for (let y = lowerY + 1; y < upperY; y++) {
    for (let z = -span; z <= span; z++) {
      const ty = (y - lowerY) / (upperY - lowerY);
      const tz = (z + span) / (2 * span);
      const bulge = 0.35 + 0.7 * Math.sin(Math.PI * ty) * Math.sin(Math.PI * tz);
      const x = mastX + 0.55 + bulge;
      const col = (y % 3 === 0 || z === -span || z === span) ? C.sailShade : C.sail;
      b.add(x, y, z, 0.34, 0.92, 0.92, col);
    }
  }
}

function buildShipRigging(group) {
  addRod(group, [9, 3.5, 0], [13.5, 4.5, 0], 0.12, C.mast);

  addRod(group, [-2, 17.5, 0], [13.5, 4.5, 0], 0.04, C.ropeDark);
  addRod(group, [-2, 17.5, 0], [-10.5, 3.5, 0], 0.04, C.ropeDark);
  addRod(group, [5, 15.5, 0], [13.5, 4.5, 0], 0.04, C.ropeDark);
  addRod(group, [-2, 17.5, 0], [5, 15.5, 0], 0.035, C.ropeDark);

  for (const side of [-1, 1]) {
    addRod(group, [-2, 16.2, 0], [-3, 3, side * 3], 0.03, C.ropeDark);
    addRod(group, [-2, 16.2, 0], [-1, 3, side * 3], 0.03, C.ropeDark);
    addRod(group, [5, 14.5, 0], [4, 3, side * 3], 0.03, C.ropeDark);
    addRod(group, [5, 14.5, 0], [6, 3, side * 3], 0.03, C.ropeDark);
  }
}

function buildFlag(parent) {
  const flagB = new VoxelBuilder();
  for (let i = 0; i < 4; i++) {
    for (let j = 0; j < 2; j++) {
      flagB.add(
        0.5 + i,
        0.35 + j,
        0,
        0.9,
        0.85,
        0.16,
        (i + j) % 2 === 0 ? C.flagRed : C.flagWhite
      );
    }
  }

  const group = new THREE.Group();
  group.position.set(-2, 17.6, 0);
  group.add(flagB.build({ roughness: 0.9 }));
  parent.add(group);
  return group;
}

function buildMooringLines() {
  const defs = [
    {
      local: new THREE.Vector3(8.5, 3.4, 1.5),
      fixed: new THREE.Vector3(14.4, 3.9, -3.5)
    },
    {
      local: new THREE.Vector3(7.5, 3.4, 2.8),
      fixed: new THREE.Vector3(14.4, 3.9, 0.5)
    }
  ];

  return defs.map(d => ({
    ...d,
    mesh: createDynamicRod(scene, 0.06, C.rope)
  }));
}

function updateMoorings() {
  for (const m of moorings) {
    const a = m.local.clone().applyMatrix4(shipGroup.matrixWorld);
    setDynamicRod(m.mesh, a, m.fixed);
  }
}

function buildGulls() {
  const specs = [
    [-18, 18, -12, 1.0, 0.4, 0.0],
    [-10, 20, -18, 0.85, -0.3, 1.3],
    [8, 19, -16, 1.1, 0.8, 2.2],
    [20, 21, -6, 0.9, -0.6, 3.5],
    [-25, 19, -4, 0.8, 0.2, 4.7]
  ];

  return specs.map(([x, y, z, s, heading, phase]) => makeSeagull(x, y, z, s, heading, phase));
}

function makeSeagull(x, y, z, s, heading, phase) {
  const group = new THREE.Group();
  group.position.set(x, y, z);
  group.rotation.y = heading;

  const whiteMat = new THREE.MeshStandardMaterial({ color: C.cloud, roughness: 0.8 });
  const beakMat = new THREE.MeshStandardMaterial({ color: C.orange, roughness: 0.8 });

  const body = new THREE.Mesh(new THREE.BoxGeometry(0.7 * s, 0.25 * s, 0.28 * s), whiteMat);
  body.castShadow = true;
  group.add(body);

  const beak = new THREE.Mesh(new THREE.BoxGeometry(0.2 * s, 0.12 * s, 0.12 * s), beakMat);
  beak.position.set(0.45 * s, 0, 0);
  group.add(beak);

  const leftPivot = new THREE.Group();
  const leftWing = new THREE.Mesh(new THREE.BoxGeometry(0.85 * s, 0.12 * s, 0.3 * s), whiteMat);
  leftWing.position.set(-0.5 * s, 0, 0);
  leftWing.castShadow = true;
  leftPivot.add(leftWing);
  group.add(leftPivot);

  const rightPivot = new THREE.Group();
  const rightWing = new THREE.Mesh(new THREE.BoxGeometry(0.85 * s, 0.12 * s, 0.3 * s), whiteMat);
  rightWing.position.set(0.5 * s, 0, 0);
  rightWing.castShadow = true;
  rightPivot.add(rightWing);
  group.add(rightPivot);

  scene.add(group);
  return { group, leftPivot, rightPivot, baseX: x, baseY: y, baseZ: z, phase };
}

function addRod(parent, a, b, radius, color) {
  const va = new THREE.Vector3(...a);
  const vb = new THREE.Vector3(...b);
  const dir = new THREE.Vector3().subVectors(vb, va);
  const len = dir.length();

  const mesh = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius, len, 6),
    new THREE.MeshStandardMaterial({ color, roughness: 0.85 })
  );
  mesh.position.copy(va).add(vb).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(UP, dir.normalize());
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

function createDynamicRod(parent, radius, color) {
  const mesh = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius, 1, 6),
    new THREE.MeshStandardMaterial({ color, roughness: 0.85 })
  );
  mesh.castShadow = true;
  parent.add(mesh);
  return mesh;
}

function setDynamicRod(mesh, a, b) {
  const dir = new THREE.Vector3().subVectors(b, a);
  const len = dir.length();
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.scale.set(1, len, 1);
  mesh.quaternion.setFromUnitVectors(UP, dir.normalize());
}
</script>
</body>
</html>
```