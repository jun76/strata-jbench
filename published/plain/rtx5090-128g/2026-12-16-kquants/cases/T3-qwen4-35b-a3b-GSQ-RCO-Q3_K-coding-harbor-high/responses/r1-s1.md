Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome (it loads Three.js from a CDN, so it needs an internet connection).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin:0; height:100%; overflow:hidden; background:#8ec9e8; }
  #info {
    position:fixed; top:12px; left:12px; z-index:5;
    color:#fff; font:13px/1.5 system-ui, sans-serif;
    background:rgba(20,40,60,.45); padding:8px 12px; border-radius:8px;
    pointer-events:none; user-select:none;
  }
</style>
</head>
<body>
<div id="info">⚓ <b>Voxel Harbor</b> — a sailing ship calling at a harbor<br>
drag: orbit · wheel: zoom · right-drag: pan</div>

<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- seeded random (stable decorations) ---------- */
let seed = 42;
function rnd(){ seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; }

/* ---------- scene / renderer / camera / controls ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ec9e8);
scene.fog = new THREE.Fog(0x8ec9e8, 70, 170);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, .1, 400);
camera.position.set(20, 12, -22);

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 1);
controls.enableDamping = true;
controls.dampingFactor = .08;
controls.maxPolarAngle = 1.45;
controls.minDistance = 7;
controls.maxDistance = 100;

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xd8ecff, 0x8f7f5f, 1.0));
const sun = new THREE.DirectionalLight(0xfff0d0, 2.2);
sun.position.set(26, 38, -16);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left:-32, right:32, top:32, bottom:-32, near:1, far:120 });
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias = -0.0005;
scene.add(sun);

/* ---------- voxel helper (shared unit cube) ---------- */
const unit = new THREE.BoxGeometry(1, 1, 1);
const mats = {};
function mat(c){ return mats[c] ?? (mats[c] = new THREE.MeshLambertMaterial({ color:c })); }
function vox(w, h, d, c, x, y, z, parent = scene, cast = true){
  const m = new THREE.Mesh(unit, mat(c));
  m.scale.set(w, h, d);
  m.position.set(x, y, z);
  m.castShadow = cast;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}

/* ---------- animated instanced water ---------- */
const GW = 46;
const water = new THREE.InstancedMesh(unit, new THREE.MeshLambertMaterial(), GW * GW);
const tiles = [];
const dummy = new THREE.Object3D();
const shades = [0x2e7cb5, 0x3a8fc6, 0x2a6da0];
{
  let i = 0;
  for (let gx = 0; gx < GW; gx++) for (let gz = 0; gz < GW; gz++){
    const x = gx - GW/2 + .5, z = gz - GW/2 + .5;
    tiles.push({ x, z, p: rnd() * Math.PI * 2 });
    dummy.position.set(x, -.5, z); dummy.updateMatrix();
    water.setMatrixAt(i, dummy.matrix);
    water.setColorAt(i, new THREE.Color(shades[(rnd()*3)|0]));
    i++;
  }
}
water.receiveShadow = true;
scene.add(water);

/* ---------- shore / quay ---------- */
vox(44, 2.4, 14, 0x9b8f7a, 0, 1.0, 17);                       // quay slab (top y=2.2)
for (let k = 0; k < 46; k++)                                   // stone face detail
  vox(1.1 + rnd()*1.2, .7 + rnd()*.5, .16,
      [0x8d8270, 0xa79a83, 0x7c7365][(rnd()*3)|0],
      -21 + rnd()*42, .3 + rnd()*1.7, 9.93);

/* ---------- dock ---------- */
for (const pz of [-2.5, 1, 4.5, 8]) for (const px of [6, 9])
  vox(.9, 3.8, .9, 0x53402e, px, .2, pz);                      // pilings
for (let z = -3, n = 0; z <= 10.5; z += 1, n++)
  vox(4, .4, .94, n % 2 ? 0x8a6a45 : 0x7d5e3b, 7.5, 1.5, z);   // plank deck (top 1.7)
for (const [bx, bz] of [[6.3,-1.5],[8.7,1.5],[6.3,5],[8.7,8.5]])
  vox(.45, .7, .45, 0x2f3138, bx, 2.05, bz);                   // bollards

/* ---------- mooring ropes ---------- */
function rope(x1, y1, z1, x2, y2, z2, sag = .5){
  const n = 12;
  for (let i = 0; i <= n; i++){
    const f = i / n;
    vox(.13, .13, .13, 0x9a8a68,
        x1 + (x2-x1)*f,
        y1 + (y2-y1)*f - Math.sin(Math.PI*f)*sag,
        z1 + (z2-z1)*f);
  }
}
rope(1.4, 2.35, -8.0, 6.3, 2.35, -1.5, .6);   // bow line
rope(3.9, 2.35, -1.0, 6.3, 2.35,  1.5, .3);   // spring line

/* ---------- cargo ---------- */
function crate(x, yBase, z, s = 1.1){
  vox(s, s, s, 0x9c7848, x, yBase + s/2, z);
  vox(s*1.02, .14, s*1.02, 0x6f5330, x, yBase + s*.25, z);
  vox(s*1.02, .14, s*1.02, 0x6f5330, x, yBase + s*.75, z);
}
function barrel(x, yBase, z){
  vox(.85, 1.15, .85, 0x6e4f2f, x, yBase + .575, z);
  vox(.95, .12, .95, 0x3d2c1a, x, yBase + .3, z);
  vox(.95, .12, .95, 0x3d2c1a, x, yBase + .85, z);
}
crate(8.3, 1.7, 6.5, 1.1);  crate(8.3, 2.8, 6.5, .9);
crate(7.0, 1.7, 9.0, 1.0);  barrel(6.5, 1.7, 8.2);  barrel(6.6, 1.7, 3.0);
crate(-11.0, 2.2, 11.5, 1.3); crate(-9.6, 2.2, 11.8, 1.1); crate(-10.3, 3.5, 11.6, .9);
barrel(11.0, 2.2, 10.8); barrel(12.0, 2.2, 11.2);

/* ---------- waterfront warehouses ---------- */
function warehouse(cx, cz, w, d, wall, roof){
  const g = new THREE.Group(); g.position.set(cx, 2.2, cz); scene.add(g);
  const h = 3.4;
  vox(w, h, d, wall, 0, h/2, 0, g);
  for (let s = 0; s < 3; s++)
    vox(w + .5 - s*1.4, .55, d + .5, roof, 0, h + .27 + s*.55, 0, g);
  vox(1.5, 2.1, .16, 0x4a3524, 0, 1.05, -d/2 - .05, g);            // door
  vox(1.0, 1.0, .14, 0x2e4054, -w/4, 2.3, -d/2 - .05, g);          // windows
  vox(1.0, 1.0, .14, 0x2e4054,  w/4, 2.3, -d/2 - .05, g);
  vox(.16, 1.0, 1.0, 0x2e4054, -w/2 - .05, 2.3, 0, g);
  vox(.16, 1.0, 1.0, 0x2e4054,  w/2 + .05, 2.3, 0, g);
}
warehouse(-10, 15, 6, 5,   0xb0573b, 0x7c3a27);
warehouse( 13, 14.5, 5, 4.5, 0x93a1ad, 0x5b6771);

/* ---------- lighthouse with rotating beam ---------- */
const lh = new THREE.Group(); lh.position.set(-18, 2.2, 13); scene.add(lh);
let ly = 0, lw = 2.7;
const bandC = [0xd64545, 0xf4f1ea];
for (let i = 0; i < 6; i++){ vox(lw, 1.2, lw, bandC[i%2], 0, ly + .6, 0, lh); ly += 1.2; lw -= .2; }
vox(2.1, .28, 2.1, 0x3a4046, 0, ly + .14, 0, lh); ly += .28;
const lamp = new THREE.Mesh(unit, new THREE.MeshBasicMaterial({ color: 0xffd76a }));
lamp.scale.set(1.15, 1, 1.15); lamp.position.set(0, ly + .5, 0); lh.add(lamp);
for (const sx of [-.5, .5]) for (const sz of [-.5, .5])
  vox(.16, 1, .16, 0x3a4046, sx, ly + .5, sz, lh);
vox(1.5, .45, 1.5, 0xd64545, 0, ly + 1.2, 0, lh);
vox(.5, .55, .5, 0xd64545, 0, ly + 1.6, 0, lh);
const beamPivot = new THREE.Group(); beamPivot.position.set(0, ly + .5, 0); lh.add(beamPivot);
const beam = new THREE.Mesh(
  new THREE.ConeGeometry(1.7, 15, 14, 1, true),
  new THREE.MeshBasicMaterial({ color: 0xffeaa6, transparent: true, opacity: .16,
    side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending })
);
beam.rotation.z = Math.PI / 2;
beam.position.x = 7.5;
beamPivot.add(beam);

/* ---------- the sailing ship ---------- */
const ship = new THREE.Group();
ship.position.set(1.2, 0, -2);
ship.rotation.y = .06;
scene.add(ship);

const hullW = [.7,1.3,1.9,2.3,2.5,2.5,2.55,2.55,2.5,2.45,2.35,2.2,1.95,1.7,1.5]; // z=-7..7
for (let z = -7; z <= 7; z++){
  const w = hullW[z + 7] * 2;
  vox(w - .9, .8, 1, 0x4a3524, 0, .1, z, ship);            // lower hull (in water)
  vox(w, 1.45, 1, 0x6b4a2f, 0, 1.225, z, ship);            // hull
  vox(.34, .55, 1.02, 0x4a3524,  (w/2 - .17), 2.2, z, ship);  // rails
  vox(.34, .55, 1.02, 0x4a3524, -(w/2 - .17), 2.2, z, ship);
}
for (let z = -5; z <= 6; z++)
  vox(hullW[z+7]*2 - .6, .18, 1, 0xb5915f, 0, 2.02, z, ship);   // deck

vox(3.6, 1.1, 2.8, 0x6b4a2f, 0, 2.9, 5.7, ship);           // stern castle
vox(3.9, .3, 3.1, 0x4a3524, 0, 3.6, 5.7, ship);
vox(.55, .55, .14, 0x2b2b2b, -.8, 2.95, 7.13, ship);       // stern windows
vox(.55, .55, .14, 0x2b2b2b,  .8, 2.95, 7.13, ship);
vox(3.0, .8, 2.2, 0x6b4a2f, 0, 2.75, -5.1, ship);          // forecastle
vox(3.3, .25, 2.5, 0x4a3524, 0, 3.28, -5.1, ship);
const bowsprit = vox(.32, .32, 5, 0x4a3524, 0, 2.7, -9.3, ship);
bowsprit.rotation.x = .18;
vox(.3, 1.7, .7, 0x4a3524, 0, .6, 7.5, ship);              // rudder
vox(1.5, .22, 1.5, 0x5b4632, 0, 2.22, -.5, ship);          // hatch

function mast(z, h){ vox(.4, h, .4, 0x53402e, 0, 2.2 + h/2, z, ship); return 2.2 + h; }
const foreTop = mast(-3, 9.5);
const mainTop = mast(1, 11.5);
const mizTop  = mast(5, 6.5);
vox(1.3, .4, 1.3, 0x53402e, 0, mainTop - 2.6, 1, ship);    // crow's nest

function sail(yardY, len, h, z){
  vox(len + .7, .22, .22, 0x4a3524, 0, yardY, z, ship);    // yard
  const s = h / 3;
  vox(len*.9,  s+.12, .26, 0xf6f2e7, 0, yardY - s*.62, z + .03, ship);
  vox(len*.95, s+.12, .3,  0xefe8d8, 0, yardY - s*1.62, z - .45, ship); // bulge
  vox(len*.85, s+.12, .26, 0xf6f2e7, 0, yardY - s*2.62, z + .03, ship);
}
sail(foreTop - 1.4, 5.5, 3.4, -3);
sail(foreTop - 5.6, 6.5, 3.4, -3);
sail(mainTop - 1.6, 6.5, 4.0, 1);
sail(mainTop - 6.4, 7.5, 4.0, 1);
sail(mizTop - 1.3, 4.2, 3.0, 5);

for (let i = 0; i < 4; i++){                                // jib (staysail)
  const f = i / 3;
  vox(.16, 2.4*(1-f) + .5, 1.5, 0xf1ecdd, 0, 10.2 - 7.0*f, -3.6 - 6.2*f, ship);
}

/* flags */
const flagPivot = new THREE.Group(); flagPivot.position.set(0, mainTop + .15, 1); ship.add(flagPivot);
vox(1.7, .85, .1, 0xd64545, .85, .28, 0, flagPivot);
const sternFlag = new THREE.Group(); sternFlag.position.set(0, 4.1, 7.1); ship.add(sternFlag);
vox(.14, 1.1, .14, 0x53402e, 0, .55, 0, sternFlag);
vox(1.2, .7, .08, 0x2e6db5, .6, .95, 0, sternFlag);

/* ---------- little dinghy ---------- */
const dinghy = new THREE.Group();
dinghy.position.set(-4.5, 0, -5); dinghy.rotation.y = .6; scene.add(dinghy);
vox(2.4, .5, 1.3, 0x7a5a38, 0, .15, 0, dinghy);
vox(2.4, .45, .18, 0x66492e, 0, .5,  .6, dinghy);
vox(2.4, .45, .18, 0x66492e, 0, .5, -.6, dinghy);
vox(.18, .45, 1.3, 0x66492e,  1.2, .5, 0, dinghy);
vox(.18, .45, 1.3, 0x66492e, -1.2, .5, 0, dinghy);
const oar = vox(.12, .12, 2.6, 0x8a6a45, .6, .75, .4, dinghy); oar.rotation.y = .5;

/* ---------- seagulls ---------- */
function makeGull(){
  const g = new THREE.Group(); scene.add(g);
  vox(.8, .2, .24, 0xffffff, 0, 0, 0, g, false);
  vox(.24, .16, .18, 0xf5a13d, .5, 0, 0, g, false);
  const wl = new THREE.Group(); wl.position.set(0, .06, .09); g.add(wl);
  vox(.13, .05, .8, 0xf3f3f3, 0, 0, .4, wl, false);
  const wr = new THREE.Group(); wr.position.set(0, .06, -.09); g.add(wr);
  vox(.13, .05, .8, 0xf3f3f3, 0, 0, -.4, wr, false);
  return { g, wl, wr };
}
const gulls = [
  { ...makeGull(), r: 14, h: 9,   sp:  .25, ph: 0   },
  { ...makeGull(), r: 17, h: 11,  sp: -.2,  ph: 2.1 },
  { ...makeGull(), r: 11, h: 7.5, sp:  .3,  ph: 4.2 },
];

/* ---------- clouds ---------- */
const clouds = [];
function makeCloud(x, y, z, s){
  const g = new THREE.Group(); g.position.set(x, y, z); scene.add(g);
  vox(6*s, 1.3*s, 2.6*s, 0xffffff, 0, 0, 0, g, false);
  vox(3.4*s, 1.5*s, 2*s, 0xffffff, -1.6*s, .9*s, .3*s, g, false);
  vox(3*s, 1.1*s, 1.8*s, 0xffffff, 2.1*s, .6*s, -.2*s, g, false);
  clouds.push(g);
}
makeCloud(-18, 16, -14, 1.2);
makeCloud(  8, 18, -20,  .9);
makeCloud( 22, 15,   4, 1.1);
makeCloud( -6, 17,  14, 1.4);

/* ---------- animation loop ---------- */
const clock = new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // waves
  for (let i = 0; i < tiles.length; i++){
    const p = tiles[i];
    const y = -.5
      + .13 * Math.sin(t*1.7 + p.x*.55 + p.z*.3 + p.p*.15)
      + .09 * Math.sin(t*1.1 - p.z*.6 + p.x*.25);
    dummy.position.set(p.x, y, p.z);
    dummy.rotation.set(0, 0, 0);
    dummy.updateMatrix();
    water.setMatrixAt(i, dummy.matrix);
  }
  water.instanceMatrix.needsUpdate = true;

  // ship & dinghy bobbing
  ship.position.y  = .18 * Math.sin(t * .9);
  ship.rotation.z  = .04 * Math.sin(t * .7 + .6);
  ship.rotation.x  = .025 * Math.sin(t * .55 + 1.2);
  dinghy.position.y = .14 * Math.sin(t * 1.1 + 2);
  dinghy.rotation.z = .05 * Math.sin(t * .8 + .3);

  // flags
  flagPivot.rotation.y = Math.sin(t * 2.6) * .5;
  sternFlag.rotation.y = Math.sin(t * 3.1 + 1) * .4;

  // lighthouse beam
  beamPivot.rotation.y = t * .9;

  // seagulls circling & flapping
  for (const b of gulls){
    const a = t * b.sp + b.ph;
    b.g.position.set(Math.cos(a)*b.r, b.h + Math.sin(t*.8 + b.ph)*.6, Math.sin(a)*b.r);
    b.g.rotation.y = Math.atan2(-Math.cos(a), -Math.sin(a));
    const f = Math.sin(t*7 + b.ph) * .55;
    b.wl.rotation.x = f;  b.wr.rotation.x = -f;
  }

  // drifting clouds
  for (const c of clouds){
    c.position.x += .008;
    if (c.position.x > 45) c.position.x = -45;
  }

  controls.update();
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:**
- 🚢 **Three-masted voxel ship** — tapered hull with rails, deck, stern/forecastle, bowsprit, billowing square sails, crow's nest, jib sail, rudder, and waving flags; it bobs and rolls gently on the waves
- 🌊 **Animated water** — ~2,100 instanced tiles with layered sine waves and three blue shades
- ⚓ **Working harbor** — plank dock on pilings, bollards with sagging mooring ropes, stacked crates and barrels, two waterfront warehouses, a stone quay
- 🗼 **Striped lighthouse** with a glowing lamp and a rotating light beam
- 🐦 Circling seagulls, drifting voxel clouds, and a little rowboat dinghy
- ☀️ Soft shadows, hemisphere lighting, and fog for depth

**Controls:** left-drag to orbit, scroll wheel to zoom, right-drag to pan. The only external dependency is Three.js from the unpkg CDN, so just make sure you're online when opening the file.