Here's a complete, self-contained voxel harbor scene. Save it as `voxel-harbor.html` and open it in Chrome — it loads Three.js from a CDN (so it needs internet on first open), then runs fully offline-capable after that. Everything else is inline.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Voxel Harbor — a sailing ship calling at port</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#7fb7e6}
  canvas{display:block}
  #hud{position:fixed;top:12px;left:14px;z-index:9;color:#fff;pointer-events:none;
       font:600 14px/1.5 system-ui,"Segoe UI",sans-serif;background:rgba(8,28,48,.55);
       padding:10px 14px;border-radius:10px}
  #hud small{display:block;font-weight:400;opacity:.85}
</style>
<script type="importmap">
{ "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
} }
</script>
</head>
<body>
<div id="hud">⛵ Voxel Harbor — a sailing ship calling at port
  <small>drag to orbit · scroll to zoom · right-drag to pan</small>
</div>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ================= renderer / scene / camera ================= */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xd7eaf7, 60, 160);
{ // sky gradient
  const cv = document.createElement('canvas'); cv.width = 1; cv.height = 256;
  const ctx = cv.getContext('2d');
  const gr = ctx.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, '#4a8fd4'); gr.addColorStop(0.55, '#9fcdec'); gr.addColorStop(1, '#d7eaf7');
  ctx.fillStyle = gr; ctx.fillRect(0, 0, 1, 256);
  scene.background = new THREE.CanvasTexture(cv);
}

const camera = new THREE.PerspectiveCamera(45, innerWidth/innerHeight, 0.1, 500);
camera.position.set(31, 22, -34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(2, 5, 0);
controls.enableDamping = true; controls.dampingFactor = 0.06;
controls.minDistance = 10; controls.maxDistance = 130;
controls.maxPolarAngle = Math.PI * 0.49;

/* ================= lights ================= */
scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x3d5a73, 1.0));
const sun = new THREE.DirectionalLight(0xfff1d6, 1.9);
sun.position.set(-45, 55, -30);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
const sc = sun.shadow.camera;
sc.left = -60; sc.right = 60; sc.top = 60; sc.bottom = -60; sc.near = 10; sc.far = 220;
sc.updateProjectionMatrix();
sun.shadow.bias = -0.0003;
scene.add(sun, sun.target);

const sunBall = new THREE.Mesh(new THREE.SphereGeometry(6, 20, 20),
  new THREE.MeshBasicMaterial({ color: 0xffe066, fog: false }));
sunBall.position.set(-80, 58, -52); scene.add(sunBall);

/* ================= palette + voxel helpers ================= */
const C = {
  water:0x2e6f9e, foam:0xd9eff9,
  stone:0x90909a, stoneDark:0x6e6e78, earth:0x7c6a52, grass:0x76a85a, leaf:0x5f934a,
  plankA:0x9c6b3a, plankB:0x8a5a2e, piling:0x5c4025,
  hull:0x5e3a1f, stripe:0xa83226, deck:0xc9a15e, rail:0x7a5230, hatch:0x4a2f18,
  mast:0x7a5230, sail:0xf3ecd8, flagRed:0xd23b2e, flagBlack:0x2c2c2c,
  brick:0x9c4a2f, roof:0x54617a, roofRed:0xb5443a, door:0x4a3222, cream:0xe6d3a8,
  lhWhite:0xf4f4f4, dark:0x33333a, crate:0xb08046, barrel:0x7a4a22,
  bollard:0x3a3a40, cloud:0xffffff
};
const world = [], shipV = [], glowV = [];

function box(list, x1, y1, z1, x2, y2, z2, c){
  for(let x=Math.min(x1,x2); x<=Math.max(x1,x2); x++)
  for(let y=Math.min(y1,y2); y<=Math.max(y1,y2); y++)
  for(let z=Math.min(z1,z2); z<=Math.max(z1,z2); z++)
    list.push({x, y, z, c});
}

const boxGeo = new THREE.BoxGeometry(1,1,1);
const voxelMat = new THREE.MeshLambertMaterial();
function buildVoxels(list){
  if(!list.length) return new THREE.Group();
  const mesh = new THREE.InstancedMesh(boxGeo, voxelMat, list.length);
  const m4 = new THREE.Matrix4(), col = new THREE.Color();
  list.forEach((v,i)=>{
    m4.makeTranslation(v.x, v.y, v.z);
    mesh.setMatrixAt(i, m4);
    col.setHex(v.c).multiplyScalar(1 + (Math.random()-0.5)*0.09); // subtle texture
    mesh.setColorAt(i, col);
  });
  mesh.castShadow = true; mesh.receiveShadow = true; mesh.frustumCulled = false;
  return mesh;
}

const lineMat = new THREE.LineBasicMaterial({ color: 0x46351f });
function addLine(parent, pts){
  const g = new THREE.BufferGeometry().setFromPoints(pts.map(p => new THREE.Vector3(...p)));
  parent.add(new THREE.Line(g, lineMat));
}
function addRope(x1,y1,z1, x2,y2,z2, sag){
  const mid = new THREE.Vector3((x1+x2)/2, Math.min(y1,y2)-sag, (z1+z2)/2);
  const curve = new THREE.QuadraticBezierCurve3(
    new THREE.Vector3(x1,y1,z1), mid, new THREE.Vector3(x2,y2,z2));
  addLine(scene, curve.getPoints(14));
}

/* ================= quay, pier, buildings ================= */
for(let x=-28; x<=28; x++) for(let z=14; z<=30; z++){
  world.push({x, y:0, z, c:C.earth});
  world.push({x, y:1, z, c:C.stoneDark});
  world.push({x, y:2, z, c: z>=27 ? C.grass : C.stone});
}

for(let z=-8; z<=13; z++) for(let x=-2; x<=2; x++)
  world.push({x, y:2, z, c:(z & 1) ? C.plankA : C.plankB});
const pilingZs = [];
for(let z=-8; z<=13; z+=3){
  pilingZs.push(z);
  world.push({x:-2, y:1, z, c:C.piling});
  world.push({x: 2, y:1, z, c:C.piling});
}
for(const z of [-8,-6,0,6,12]) world.push({x:2, y:3, z, c:C.bollard});
world.push({x:-2, y:3, z:-8, c:C.bollard});
for(const x of [-16,-8,8,16,24]) world.push({x, y:3, z:14, c:C.bollard});
// gangway from pier to ship
world.push({x:2, y:3, z:2, c:C.plankB});
box(world, 3,4,2, 7,4,2, C.plankA);

// warehouse A (brick)
box(world, -16,3,16, -8,8,23, C.brick);
box(world, -17,9,15, -7,9,24, C.roof);
box(world, -16,10,17, -8,10,22, C.roof);
box(world, -15,11,19, -9,11,20, C.roof);
box(world, -14,11,17, -13,14,18, C.brick);            // chimney
box(world, -13,3,15, -11,6,15, C.door);               // door panel
box(world, -13,7,15, -11,7,15, C.plankA);             // sign
for(const p of [[-15,7,15],[-9,7,15],[-17,6,18],[-17,6,21],[-7,6,18],[-7,6,21]])
  glowV.push({x:p[0], y:p[1], z:p[2], c:0xbfe6ff});
// warehouse B (cream)
box(world, 10,3,18, 16,7,23, C.cream);
box(world, 9,8,17, 17,8,24, C.roofRed);
box(world, 11,9,19, 15,9,22, C.roofRed);
box(world, 12,3,17, 13,5,17, C.door);
for(const p of [[11,6,17],[15,6,17],[17,6,20],[17,6,22],[9,6,20]])
  glowV.push({x:p[0], y:p[1], z:p[2], c:0xbfe6ff});

// lighthouse
box(world, -25,3,14, -21,4,18, C.stone);
for(let y=5; y<=11; y++) for(let x=-24; x<=-22; x++) for(let z=15; z<=17; z++)
  world.push({x, y, z, c:(y>=8 && y<=9) ? C.flagRed : C.lhWhite});
for(const [dx,dz] of [[-1,-1],[1,-1],[-1,1],[1,1]])
  world.push({x:-23+dx, y:12, z:16+dz, c:C.dark});
glowV.push({x:-23, y:12, z:16, c:0xffd75e});
box(world, -24,13,15, -22,13,17, C.dark);
const lhLight = new THREE.PointLight(0xffd75e, 6, 16, 2);
lhLight.position.set(-23, 13, 16); scene.add(lhLight);

// street lamps, crane, cargo, trees
for(const x of [-19,-4,6]){
  box(world, x,3,15, x,5,15, C.dark);
  glowV.push({x, y:6, z:15, c:0xffe08a});
}
box(world, -6,3,17, -6,7,17, C.piling);               // crane post
box(world, -6,7,13, -6,7,16, C.piling);               // crane arm
world.push({x:-6, y:3, z:13, c:C.crate});             // hanging crate
addLine(scene, [[-6,6.5,13],[-6,3.5,13]]);
for(const p of [[1,3,-5],[-1,3,4],[1,3,10]])
  world.push({x:p[0], y:p[1], z:p[2], c:C.crate});
for(const p of [[-1,3,0],[-1,4,0],[-9,3,15],[-9,4,15],[-15,3,15],[-14,3,15],[-14,4,15],[10,3,17],[11,3,17],[11,4,17]])
  world.push({x:p[0], y:p[1], z:p[2], c:C.barrel});
function tree(x,z){
  box(world, x,3,z, x,4,z, C.piling);
  box(world, x-1,5,z-1, x+1,6,z+1, C.leaf);
  world.push({x, y:7, z, c:C.leaf});
}
tree(-22,27); tree(22,26);
// chimney smoke puffs
const puffMat = new THREE.MeshLambertMaterial({ color: 0xe9e9e6 });
[[-13,15.4,17.5,0.5],[-13.6,16.8,17,0.66],[-13,18.2,17.6,0.52]].forEach(p=>{
  const m = new THREE.Mesh(boxGeo, puffMat);
  m.position.set(p[0],p[1],p[2]); m.scale.setScalar(p[3]); scene.add(m);
});

/* ================= the sailing ship (local coords) ================= */
const hwOf = z => z < -4 ? Math.max(1, Math.round(1 + 2*(z+12)/8)) : (z >= 10 ? 2 : 3);
for(let z=-12; z<=12; z++){
  const w = hwOf(z);
  for(let x=-w; x<=w; x++){
    shipV.push({x, y:1, z, c:C.stripe});
    shipV.push({x, y:2, z, c:C.hull});
    shipV.push({x, y:3, z, c: Math.abs(x)===w ? C.rail : C.deck});
  }
}
shipV.push({x:0, y:2, z:-13, c:C.hull});              // prow
shipV.push({x:0, y:3, z:-13, c:C.mast});              // bowsprit
shipV.push({x:0, y:4, z:-14, c:C.mast});
shipV.push({x:0, y:5, z:-15, c:C.mast});
for(let z=-12; z<=12; z++){                           // bulwarks (gangway opening to port)
  const w = hwOf(z);
  for(const x of [-w, w]){
    if(x === -3 && z >= 1 && z <= 3) continue;
    shipV.push({x, y:4, z, c:C.hull});
  }
}
for(let x=-1; x<=1; x++) shipV.push({x, y:4, z:12, c:C.hull});   // transom
for(let z=8; z<=12; z++){                             // quarterdeck + rails
  const w = hwOf(z);
  for(let x=-(w-1); x<=w-1; x++) shipV.push({x, y:4, z, c:C.deck});
  shipV.push({x:-w, y:5, z, c:C.rail});
  shipV.push({x: w, y:5, z, c:C.rail});
}
for(let x=-1; x<=1; x++) shipV.push({x, y:5, z:12, c:C.rail});
for(let z=-12; z<=-10; z++){                          // forecastle
  const w = hwOf(z);
  for(let x=-(w-1); x<=w-1; x++) shipV.push({x, y:4, z, c:C.deck});
  shipV.push({x:-w, y:5, z, c:C.rail});
  shipV.push({x: w, y:5, z, c:C.rail});
}
box(shipV, -1,4,-2, 1,4,0, C.hatch);
shipV.push({x:0, y:4, z:-4, c:C.hatch});              // capstan
box(shipV, 0,5,9, 0,5,10, C.hatch);                   // cargo hatch

function mast(z, top){ for(let y=4; y<=top; y++) shipV.push({x:0, y, z, c:C.mast}); }
function sail(z, yardY, halfW, rows){
  for(let i=-halfW-1; i<=halfW+1; i++) if(i) shipV.push({x:i, y:yardY, z, c:C.mast});
  for(let i=-halfW; i<=halfW; i++){
    const b = Math.round(1.5 * Math.sin(Math.PI * (i+halfW) / (2*halfW)));  // billow
    for(let r=1; r<=rows; r++) shipV.push({x:i, y:yardY-r, z:z+b, c:C.sail});
  }
}
mast(-6,16); mast(1,18); mast(9,12);
sail(-6,10,4,4); sail(-6,14,2,2);
sail( 1,11,5,5); sail( 1,15,3,3);
sail( 9,10,3,3);
for(let i=1;i<=3;i++) shipV.push({x:i, y:16, z:-6, c:C.flagRed});
for(let i=1;i<=3;i++) shipV.push({x:i, y:18, z: 1, c:C.flagBlack});
for(let i=1;i<=2;i++) shipV.push({x:i, y:12, z: 9, c:C.flagRed});

const shipGroup = new THREE.Group();
shipGroup.position.set(9, 0, 0);
shipGroup.add(buildVoxels(shipV));
addLine(shipGroup, [[0,16,-6],[0,5,-15]]);            // rigging
addLine(shipGroup, [[0,18, 1],[0,4,-12]]);
addLine(shipGroup, [[0,12, 9],[0,5,12]]);
addLine(shipGroup, [[0,16,-6],[ 3,4,-5]]);
addLine(shipGroup, [[0,16,-6],[-3,4,-5]]);
addLine(shipGroup, [[0,18, 1],[ 3,4, 2]]);
addLine(shipGroup, [[0,18, 1],[-3,4, 2]]);
scene.add(shipGroup);

// mooring lines
addRope( 2,3.6,-6,  6,4.6,-6, 0.9);
addRope( 2,3.6, 8,  6,4.6, 8, 0.9);
addRope( 2,3.5,-8, 6.5,4.5,-11, 1.2);                 // bow line
addRope( 8,3.5,14, 11,4.5,12, 1.0);                   // stern line

/* ================= water (animated) ================= */
const waterV = [];
for(let x=-36; x<=36; x++) for(let z=-36; z<=13; z++){
  let c = C.water;
  if(Math.random() < 0.07) c = 0x4a86b8;
  if(z === 13) c = C.foam;                                          // quay edge
  else if(x>=5 && x<=13 && z>=-14 && z<=13) c = C.foam;             // around ship
  else if(Math.abs(Math.abs(x)-2)<=1 && pilingZs.some(p=>Math.abs(z-p)<=1) && z>=-9) c = C.foam;
  else if(z === -9 && Math.abs(x) <= 3) c = C.foam;                 // pier tip
  waterV.push({x, y:0, z, c});
}
const waterMesh = buildVoxels(waterV);
waterMesh.castShadow = false;
scene.add(waterMesh);

/* ================= glow voxels, world mesh ================= */
for(const v of glowV){
  const m = new THREE.Mesh(boxGeo, new THREE.MeshBasicMaterial({ color: v.c }));
  m.position.set(v.x, v.y, v.z); scene.add(m);
}
scene.add(buildVoxels(world));

/* ================= clouds ================= */
function makeCloud(x, y, z){
  const cells = new Map();
  const n = 12 + Math.floor(Math.random()*8);
  for(let i=0; i<n; i++){
    const cx = Math.round((Math.random()-0.5)*10);
    const cy = Math.round((Math.random()-0.5)*2.4);
    const cz = Math.round((Math.random()-0.5)*5);
    cells.set(cx+'|'+cy+'|'+cz, {x:cx, y:cy, z:cz, c:C.cloud});
  }
  const grp = new THREE.Group();
  grp.position.set(x, y, z);
  grp.add(buildVoxels([...cells.values()]));
  grp.userData = { x0:x, speed: 0.6 + Math.random()*0.7 };
  scene.add(grp);
  return grp;
}
const clouds = [ makeCloud(-28,22,-12), makeCloud(8,25,-28), makeCloud(30,21,8),
                 makeCloud(-12,24,18), makeCloud(45,23,-5) ];

/* ================= seagulls ================= */
function makeGull({r, h, phase, speed}){
  const matG = new THREE.MeshLambertMaterial({ color: 0xf7f7f7 });
  const grp = new THREE.Group();
  grp.add(new THREE.Mesh(new THREE.BoxGeometry(0.32,0.3,0.9), matG));
  const beak = new THREE.Mesh(new THREE.BoxGeometry(0.12,0.1,0.2),
    new THREE.MeshLambertMaterial({ color: 0xe8a33d }));
  beak.position.set(0,-0.02,0.55); grp.add(beak);
  const mkWing = side => {
    const g = new THREE.BoxGeometry(1.25,0.09,0.42);
    g.translate(side*0.72, 0, 0);
    const w = new THREE.Mesh(g, matG);
    w.position.set(side*0.15, 0.08, 0); grp.add(w);
    return w;
  };
  const wl = mkWing(-1), wr = mkWing(1);
  grp.traverse(o => { if(o.isMesh) o.castShadow = true; });
  scene.add(grp);
  return { grp, wl, wr, r, h, phase, speed };
}
const gulls = [
  makeGull({r:13, h:10,   phase:0,   speed: 0.35}),
  makeGull({r:17, h:12.5, phase:2.1, speed:-0.26}),
  makeGull({r:10, h:8.5,  phase:4.2, speed: 0.45}),
];

/* ================= animation loop ================= */
const clock = new THREE.Clock();
const m4 = new THREE.Matrix4();
renderer.setAnimationLoop(() => {
  const t = clock.getElapsedTime();

  for(let i=0; i<waterV.length; i++){          // rolling waves
    const v = waterV[i];
    const y = Math.sin(v.x*0.32 + t*1.3)*0.16 + Math.cos(v.z*0.27 + t*0.9)*0.16;
    m4.makeTranslation(v.x, y, v.z);
    waterMesh.setMatrixAt(i, m4);
  }
  waterMesh.instanceMatrix.needsUpdate = true;

  shipGroup.position.y = Math.sin(t*0.9) * 0.12;          // ship bobbing
  shipGroup.rotation.z = Math.sin(t*0.7) * 0.02;
  shipGroup.rotation.x = Math.sin(t*0.53 + 1.7) * 0.012;

  for(const c of clouds)                                  // drifting clouds
    c.position.x = ((c.userData.x0 + c.userData.speed*t) % 140 + 140) % 140 - 70;

  for(const g of gulls){                                  // circling, flapping gulls
    const a = g.phase + t*g.speed;
    g.grp.position.set(2 + Math.cos(a)*g.r, g.h + Math.sin(t*1.4 + g.phase)*0.7, -4 + Math.sin(a)*g.r);
    g.grp.rotation.y = -a;
    const f = Math.sin(t*8 + g.phase*3) * 0.55;
    g.wl.rotation.z = f; g.wr.rotation.z = -f;
  }

  controls.update();
  renderer.render(scene, camera);
});

addEventListener('resize', () => {
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene**

- **The ship**: three-masted voxel sailing ship with tapered hull, red waterline stripe, bulwarks, quarterdeck/forecastle with rails, billowing square sails, bowsprit, rigging lines, pennants, and a gangway + mooring lines connecting it to the pier. It bobs gently on the waves.
- **The harbor**: stone quay with two warehouses (brick + cream), a red-banded lighthouse with a glowing lamp, a wooden pier on pilings with bollards, crates, barrels, a loading crane with a suspended crate, street lamps, trees, and animated foam at the waterlines.
- **Atmosphere**: animated waves, drifting clouds (that cast shadows), circling seagulls, sun, soft shadows, and fog.

**Notes**

- Rendering is done with `InstancedMesh` (~9k voxels in a couple of draw calls), so it runs smoothly.
- If you want to tweak things: colors are all in the `C` palette object, ship size is controlled by `hwOf()` (half-width by length), and wave motion is in the animation loop.