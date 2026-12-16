Here's a complete single-file voxel harbor scene. Save it as `harbor.html` and open it in Chrome (it pulls Three.js from a CDN, so it needs an internet connection).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Voxel Harbor — a sailing ship calling at a harbor</title>
<style>
  html, body { margin:0; height:100%; overflow:hidden;
    background: linear-gradient(#5aa7e6 0%, #8fd0f4 45%, #dff4ff 78%, #eefaff 100%); }
  #hud { position:fixed; top:14px; left:14px; z-index:5; pointer-events:none;
    font-family:system-ui, sans-serif; color:#fff;
    background:rgba(10,35,60,.55); padding:10px 14px; border-radius:10px; }
  #hud h1 { margin:0 0 2px; font-size:16px; }
  #hud p { margin:0; font-size:12px; opacity:.85; }
  #hud .hint { margin-top:6px; opacity:.65; }
</style>
</head>
<body>
<div id="hud">
  <h1>⚓ Voxel Harbor</h1>
  <p>“A sailing ship calling at a harbor”</p>
  <p class="hint">Left-drag: orbit · wheel: zoom · right-drag: pan</p>
</div>

<script type="importmap">
{ "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
} }
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------------- renderer / scene / camera ---------------- */
const renderer = new THREE.WebGLRenderer({ antialias:true, alpha:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xd8eefb, 90, 240);

const camera = new THREE.PerspectiveCamera(45, innerWidth/innerHeight, 0.1, 600);
camera.position.set(26, 15, -27);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 10;
controls.maxDistance = 150;
controls.maxPolarAngle = Math.PI * 0.495;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.5;
controls.addEventListener('start', () => controls.autoRotate = false);

/* ---------------- lights ---------------- */
scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x2e5f7d, 0.9));
const sun = new THREE.DirectionalLight(0xfff2d8, 1.7);
sun.position.set(40, 60, -20);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left:-60, right:60, top:60, bottom:-60, near:10, far:200 });
sun.shadow.bias = -0.0003;
sun.shadow.normalBias = 0.03;
scene.add(sun);

/* ---------------- voxel helpers ---------------- */
const VOX = new THREE.BoxGeometry(1, 1, 1);
const matVox  = new THREE.MeshLambertMaterial();
const matGlow = new THREE.MeshBasicMaterial();

let seed = 20240607;
function srand(){ seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }

class VoxelBatch {
  constructor(){ this.items = []; this.seen = new Set(); }
  add(x, y, z, c){
    const k = x + ',' + y + ',' + z;
    if (this.seen.has(k)) return this;      // no overlapping voxels
    this.seen.add(k);
    this.items.push(x, y, z, c);
    return this;
  }
  line(x1, y1, z1, x2, y2, z2, c){
    const n = Math.max(Math.abs(x2-x1), Math.abs(y2-y1), Math.abs(z2-z1));
    for (let i = 0; i <= n; i++){
      const t = n ? i / n : 0;
      this.add(Math.round(x1+(x2-x1)*t), Math.round(y1+(y2-y1)*t), Math.round(z1+(z2-z1)*t), c);
    }
    return this;
  }
  build(mat, cast = true, receive = true){
    const n = this.items.length / 4;
    const im = new THREE.InstancedMesh(VOX, mat, n);
    const d = new THREE.Object3D(), col = new THREE.Color();
    for (let i = 0; i < n; i++){
      d.position.set(this.items[i*4], this.items[i*4+1], this.items[i*4+2]);
      d.updateMatrix();
      im.setMatrixAt(i, d.matrix);
      im.setColorAt(i, col.setHex(this.items[i*4+3]));
    }
    im.castShadow = cast; im.receiveShadow = receive;
    im.frustumCulled = false;
    return im;
  }
}

const C = {
  woodDark:0x4a2f18, woodMid:0x6b4423, woodLight:0x8a5a30, deck:0xc8a066,
  stripe:0xcf9f3f, black:0x23262b, mast:0x3a2716, sail:0xf6efdc, sail2:0xe9dfc6,
  stone:0x9aa0a8, stone2:0x8b9199, stoneDark:0x70767e, plank:0x8a6237,
  iron:0x33383e, crate:0xa87c4f, barrel:0x7a5230, glass:0x24313f, warm:0xffc857
};

/* ---------------- water (animated) ---------------- */
const waveY = (x, z, t) => Math.sin(t*1.3 + x*0.45 + z*0.55) * 0.13;

const waterPos = [];
for (let x = -46; x <= 46; x++) for (let z = -40; z <= 50; z++) waterPos.push(x, z);
const water = new THREE.InstancedMesh(VOX, new THREE.MeshLambertMaterial(), waterPos.length/2);
water.receiveShadow = true;
water.frustumCulled = false;
water.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
{
  const d = new THREE.Object3D(), col = new THREE.Color();
  const pal = [0x1d6cab, 0x2277b6, 0x2a84c4, 0x1b6299];
  for (let i = 0; i < waterPos.length/2; i++){
    d.position.set(waterPos[i*2], 0, waterPos[i*2+1]);
    d.updateMatrix();
    water.setMatrixAt(i, d.matrix);
    let c = pal[(srand()*pal.length)|0];
    if (srand() < 0.05) c = 0x6fc4e0;
    water.setColorAt(i, col.setHex(c));
  }
}
scene.add(water);

/* ---------------- the sailing ship ---------------- */
const shipB = new VoxelBatch(), shipGlow = new VoxelBatch();
const halfW = x => x <= -9 ? 2 : x <= -7 ? 3 : x <= 7 ? 4 : x <= 9 ? 3 : x <= 10 ? 2 : 1;

for (let x = -11; x <= 11; x++){
  const w = halfW(x), wk = Math.max(1, w - 2);
  for (let z = -wk; z <= wk; z++) shipB.add(x, -1, z, C.woodDark);           // keel
  for (let z = -(w-1); z <= w-1; z++) shipB.add(x, 0, z, C.woodDark);
  for (let z = -w; z <= w; z++) shipB.add(x, 1, z, C.woodMid);
  for (let z = -w; z <= w; z++){                                              // stripe + gunports
    let c = C.stripe;
    if (Math.abs(z) === w && x >= -6 && x <= 6 && (x+6) % 3 === 0) c = C.black;
    shipB.add(x, 2, z, c);
  }
  for (let z = -w; z <= w; z++)
    shipB.add(x, 3, z, Math.abs(z) === w ? C.woodDark : C.deck);              // gunwale + deck
}
for (let y = 0; y <= 4; y++) shipB.add(12, y, 0, C.woodDark);                 // stem
shipB.line(13, 4, 0, 17, 7, 0, C.woodDark);                                   // bowsprit

for (let x = -11; x <= -7; x++) for (let z = -2; z <= 2; z++)                 // stern castle floor
  shipB.add(x, 4, z, Math.abs(z) === 2 ? C.woodMid : C.deck);
for (let x = -11; x <= -7; x++) for (let z = -2; z <= 2; z++)                 // walls + railing
  if (Math.abs(z) === 2 || x === -11){
    let c = C.woodMid;
    if (Math.abs(z) === 2 && (x === -10 || x === -9)) c = C.glass;            // stern windows
    shipB.add(x, 5, z, c);
    shipB.add(x, 6, z, C.woodDark);
  }
shipGlow.add(-11, 7, 2, C.warm).add(-11, 7, -2, C.warm);                      // stern lanterns

for (let x = -4; x <= -2; x++) for (let z = -1; z <= 1; z++)                  // hatch + cargo
  shipB.add(x, 4, z, 0x5a3a20);
shipB.add(9, 4, 1, C.crate).add(10, 4, 0, C.crate)
     .add(5, 4, 2, C.barrel).add(4, 4, -2, C.barrel);

const masts = [
  { x:-8, top:12, hw:3, yards:[11],       rows:2 },                           // mizzen
  { x: 0, top:17, hw:5, yards:[16,12,7],  rows:3 },                           // main
  { x: 7, top:14, hw:4, yards:[13,9],     rows:2 },                           // fore
];
for (const m of masts){
  for (let y = 4; y <= m.top; y++) shipB.add(m.x, y, 0, C.mast);
  for (const yd of m.yards){
    for (let z = -m.hw-1; z <= m.hw+1; z++) shipB.add(m.x, yd, z, C.mast);    // yard
    for (let r = 1; r <= m.rows; r++){                                        // billowing sail
      const bulge = 2 * Math.sin(Math.PI * r / (m.rows + 1));
      for (let z = -m.hw; z <= m.hw; z++){
        const off = Math.max(0, Math.round(bulge * (1 - 0.6*(z/m.hw)**2)));
        shipB.add(m.x + off, yd - r, z, r % 2 ? C.sail : C.sail2);
      }
    }
  }
}
shipB.line(7, 14, 0, 18, 7, 0, C.black);      // forestay
shipB.line(0, 17, 0, -11, 7, 0, C.black);     // main backstay
shipB.line(-8, 13, 0, -1, 16, 0, C.black);    // mizzen stay

const shipGroup = new THREE.Group();
shipGroup.position.set(0, 0, -3);
shipGroup.add(shipB.build(matVox));
shipGroup.add(shipGlow.build(matGlow, false, false));
const shipLamp = new THREE.PointLight(0xffab5e, 25, 14, 2);
shipLamp.position.set(-11, 8, 0);
shipGroup.add(shipLamp);
scene.add(shipGroup);

/* waving flag at main truck */
const flagGeo = new THREE.BoxGeometry(0.62, 0.42, 0.12);
const flagMatA = new THREE.MeshLambertMaterial({ color:0xd0342c });
const flagMatB = new THREE.MeshLambertMaterial({ color:0x8f231c });
const flagParts = [];
for (let i = 0; i < 5; i++) for (let j = 0; j < 2; j++){
  const m = new THREE.Mesh(flagGeo, i === 4 ? flagMatB : flagMatA);
  m.castShadow = true;
  shipGroup.add(m);
  flagParts.push({ m, i, j });
}

/* ---------------- harbor ---------------- */
const harB = new VoxelBatch(), harGlow = new VoxelBatch();

for (let x = -30; x <= 30; x++) for (let z = 12; z <= 34; z++)                // stone quay
  harB.add(x, 1, z, z === 12 ? C.stoneDark : (srand() < 0.5 ? C.stone : C.stone2));
for (let x = -27; x <= 27; x += 6) harB.add(x, 2, 12, C.iron);                // bollards

function gableRoof(b, x1, z1, x2, z2, y0, roofC, wallC){
  for (let z = z1; z <= z2; z++){
    const d = Math.min(z - z1, z2 - z);
    for (let x = x1; x <= x2; x++) b.add(x, y0 + d, z, roofC);
  }
  for (let z = z1; z <= z2; z++){
    const d = Math.min(z - z1, z2 - z);
    for (let y = y0; y < y0 + d; y++){ b.add(x1, y, z, wallC); b.add(x2, y, z, wallC); }
  }
}
function warehouse({ x1, z1, x2, z2, h, wall, roof, doorX }){
  for (let x = x1; x <= x2; x++) for (let z = z1; z <= z2; z++) for (let y = 2; y <= 1 + h; y++){
    if (!(x === x1 || x === x2 || z === z1 || z === z2)) continue;
    let c = wall;
    if (z === z1 && x === doorX && y <= 3) c = 0x4a331d;
    else if (z === z1 && x > x1 && x < x2 && (x-x1) % 3 === 1 && (y === 4 || (y === 6 && h >= 6))) c = C.glass;
    harB.add(x, y, z, c);
  }
  gableRoof(harB, x1, z1, x2, z2, 2 + h, roof, wall);
}
warehouse({ x1:-27, z1:17, x2:-17, z2:26, h:6, wall:0xe6d9bd, roof:0xa23b2a, doorX:-22 });
warehouse({ x1:-12, z1:18, x2:-4,  z2:25, h:5, wall:0xd6c39a, roof:0x44586c, doorX:-9  });
warehouse({ x1:1,   z1:18, x2:11,  z2:27, h:7, wall:0x9c4a36, roof:0x37424e, doorX:6   });
warehouse({ x1:16,  z1:14, x2:20,  z2:18, h:3, wall:0xe0d2b4, roof:0x3f6f8f, doorX:18  });
harB.add(-25, 13, 21, 0x8a4632).add(-25, 14, 21, 0x8a4632);                   // chimneys
harB.add(3, 14, 22, 0x8a4632).add(3, 15, 22, 0x8a4632);

for (let x = -29; x <= -27; x++) for (let z = 12; z <= 14; z++)               // lighthouse
  harB.add(x, 2, z, C.stone2);
const band = [0xf2f2ef,0xf2f2ef,0xc23b30,0xc23b30,0xf2f2ef,0xf2f2ef,0xc23b30,0xc23b30];
for (let y = 3; y <= 10; y++) for (let x = -29; x <= -27; x++) for (let z = 12; z <= 14; z++)
  harB.add(x, y, z, band[y - 3]);
for (let x = -29; x <= -27; x++) for (let z = 12; z <= 14; z++){
  if (x === -28 && z === 13) harB.add(x, 11, z, C.iron);
  else harGlow.add(x, 11, z, 0xffd76a);                                       // lamp room
}
harB.add(-28, 12, 13, C.iron);
const lhLight = new THREE.PointLight(0xffc46a, 60, 40, 2);
lhLight.position.set(-28, 11.6, 13);
scene.add(lhLight);

for (const lx of [-16, 6]){                                                   // street lamps
  for (let y = 2; y <= 5; y++) harB.add(lx, y, 13, C.iron);
  harGlow.add(lx, 6, 13, 0xffd27a);
}

for (let x = 13; x <= 14; x++) for (let z = 13; z <= 14; z++)                 // dock crane
  for (let y = 2; y <= 6; y++) harB.add(x, y, z, C.iron);
for (let z = 9; z <= 15; z++) harB.add(13, 7, z, C.plank);
harB.add(13, 8, 14, C.iron);
for (let y = 3; y <= 6; y++) harB.add(13, y, 9, C.black);                     // rope + cargo
harB.add(13, 2, 9, C.crate);

harB.line(10, 4, 1, 9, 2, 11, C.black);                                       // mooring lines
harB.line(-10, 4, 1, -9, 2, 11, C.black);
harB.line(-2, 2, 12, -2, 4, 2, C.plank);                                      // gangway to ship

function clearSpot(x, z){
  if (x >= 12 && x <= 16 && z <= 17) return false;
  if (x >= 15 && x <= 21 && z <= 19) return false;
  if (x >= -18 && x <= -14 && z <= 15) return false;
  if (x >= 4 && x <= 8 && z <= 15) return false;
  if (x <= -25) return false;
  return true;
}
let placed = 0, guard = 0;
while (placed < 14 && guard++ < 300){                                         // crates & barrels
  const x = Math.round(-28 + srand()*56), z = 13 + Math.round(srand()*3);
  if (!clearSpot(x, z)) continue;
  const c = srand() < 0.5 ? C.crate : C.barrel;
  harB.add(x, 2, z, c);
  if (srand() < 0.35) harB.add(x, 3, z, c);
  placed++;
}
scene.add(harB.build(matVox));
scene.add(harGlow.build(matGlow, false, false));

/* ---------------- clouds, birds, buoys ---------------- */
function cloud(cx, cy, cz){
  const b = new VoxelBatch();
  const n = 7 + ((srand()*7)|0);
  for (let i = 0; i < n; i++)
    b.add(Math.round((srand()-0.5)*9), Math.round((srand()-0.5)*2.4), Math.round((srand()-0.5)*5),
          srand() < 0.5 ? 0xffffff : 0xe8f1f7);
  const m = b.build(matVox, false, false);
  m.position.set(cx, cy, cz);
  scene.add(m);
  return m;
}
const clouds = [cloud(-24,22,-16), cloud(8,26,-26), cloud(30,21,4), cloud(-40,24,18)];

const birdMat = new THREE.MeshLambertMaterial({ color:0xf8f8f8 });
const bodyGeo = new THREE.BoxGeometry(0.5, 0.32, 0.95);
const wingR = new THREE.BoxGeometry(1.3, 0.1, 0.5); wingR.translate(0.65, 0, 0);
const wingL = new THREE.BoxGeometry(1.3, 0.1, 0.5); wingL.translate(-0.65, 0, 0);
const birds = [];
for (let i = 0; i < 3; i++){
  const g = new THREE.Group();
  g.add(new THREE.Mesh(bodyGeo, birdMat));
  const wr = new THREE.Mesh(wingR, birdMat), wl = new THREE.Mesh(wingL, birdMat);
  g.add(wr, wl);
  scene.add(g);
  birds.push({ g, wr, wl, ph:i*2.1, r:12+i*2.5, h:11+i*1.5 });
}

const buoys = [];
function buoy(x, z){
  const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.8, 0.9), new THREE.MeshLambertMaterial({ color:0xd0342c }));
  b.castShadow = true;
  const s = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.45, 0.5), new THREE.MeshLambertMaterial({ color:0xf2f2ef }));
  s.position.y = 0.6;
  g.add(b, s);
  g.position.set(x, 0.4, z);
  scene.add(g);
  buoys.push({ g, x, z });
}
buoy(-15, -12); buoy(16, 7); buoy(-7, -17);

/* ---------------- animation ---------------- */
const dummy = new THREE.Object3D();
const clock = new THREE.Clock();
let last = 0;

function tick(){
  requestAnimationFrame(tick);
  const t = clock.getElapsedTime();
  const dt = Math.min(t - last, 0.05); last = t;

  for (let i = 0; i < waterPos.length/2; i++){                                // rolling sea
    const x = waterPos[i*2], z = waterPos[i*2+1];
    dummy.position.set(x, waveY(x, z, t), z);
    dummy.updateMatrix();
    water.setMatrixAt(i, dummy.matrix);
  }
  water.instanceMatrix.needsUpdate = true;

  shipGroup.position.y = waveY(0, -3, t) * 0.9;                               // ship bobbing
  shipGroup.rotation.z = Math.sin(t * 0.7) * 0.02;
  shipGroup.rotation.x = Math.sin(t * 0.5 + 1.3) * 0.012;

  for (const f of flagParts){                                                 // flag waving
    const w = Math.sin(t*6 - f.i*0.9);
    f.m.position.set(-0.55 - f.i*0.58, 17.15 - f.j*0.44 + w*0.06, w*0.35);
    f.m.rotation.y = Math.cos(t*6 - f.i*0.9) * 0.25;
  }

  for (const c of clouds){                                                    // drifting clouds
    c.position.x += dt * 1.1;
    if (c.position.x > 62) c.position.x = -62;
  }

  for (const b of birds){                                                     // circling gulls
    const a = t*0.4 + b.ph;
    b.g.position.set(Math.cos(a)*b.r, b.h + Math.sin(t*0.8 + b.ph)*1.2, Math.sin(a)*b.r);
    b.g.rotation.y = -a;
    const flap = Math.sin(t*9 + b.ph) * 0.55;
    b.wl.rotation.z = -flap; b.wr.rotation.z = flap;
  }

  for (const b of buoys){
    b.g.position.y = 0.4 + waveY(b.x, b.z, t) * 1.4;
    b.g.rotation.z = Math.sin(t*1.1 + b.x) * 0.1;
  }

  lhLight.intensity = 55 + Math.sin(t * 2.2) * 15;                            // lighthouse pulse

  controls.update();
  renderer.render(scene, camera);
}
tick();

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:** a three-masted voxel ship (hull with yellow stripe and gunports, billowing sails, bowsprit, rigging, stern castle with glowing lanterns) moored by ropes and a gangway to a stone quay — with warehouses, a dock crane lowering a crate, a striped lighthouse, street lamps, scattered crates/barrels, buoys, gulls, and drifting clouds.

**Live animation:** rolling water, ship bobbing/rolling, a waving red flag, pulsing lighthouse, flapping birds. The camera slowly auto-orbits until you touch it, then it's fully mouse-controlled (OrbitControls: left-drag orbits, wheel zooms, right-drag pans).

Everything renders in ~30 draw calls via `InstancedMesh`, so it stays smooth. The only external dependency is Three.js from the jsDelivr CDN, so an internet connection is needed the first time you open it.