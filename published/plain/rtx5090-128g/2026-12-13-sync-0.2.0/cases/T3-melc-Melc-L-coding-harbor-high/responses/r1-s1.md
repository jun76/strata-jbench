Here's a complete, self-contained voxel harbor scene — a sailing ship moored at a pier, with warehouses, a striped lighthouse with a sweeping beam, animated waves, bobbing ship, circling seagulls, and drifting clouds. Save it as `harbor.html` and open it in Chrome (it pulls Three.js from a CDN via an import map).

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ecae6}
  canvas{display:block}
  #info{position:fixed;top:10px;left:12px;font-family:monospace;font-size:13px;
        color:#123;background:rgba(255,255,255,.65);padding:6px 10px;border-radius:6px}
</style>
</head>
<body>
<div id="info">⚓ Voxel Harbor — left-drag: orbit &nbsp;|&nbsp; wheel: zoom &nbsp;|&nbsp; right-drag: pan</div>

<script type="importmap">
{ "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
}}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- renderer / camera / controls ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecae6);
scene.fog = new THREE.Fog(0x8ecae6, 70, 180);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, .1, 500);
camera.position.set(36, 24, 38);

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(2, 4, 3);
controls.enableDamping = true;
controls.maxPolarAngle = Math.PI/2 - 0.02;
controls.minDistance = 8;
controls.maxDistance = 140;

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x3f6d8e, 1.0));
const sun = new THREE.DirectionalLight(0xfff1c9, 2.0);
sun.position.set(-40, 55, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, {left:-60, right:60, top:60, bottom:-60, far:160});
scene.add(sun);

/* ---------- voxel helpers (InstancedMesh) ---------- */
const boxGeo = new THREE.BoxGeometry(1,1,1);
function buildMesh(list, parent = scene){
  const m = new THREE.InstancedMesh(boxGeo, new THREE.MeshLambertMaterial(), list.length);
  const M = new THREE.Matrix4(), C = new THREE.Color(),
        P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
  list.forEach((v,i)=>{
    M.compose(P.set(v.x,v.y,v.z), Q, v.s ? S.set(...v.s) : S.set(1,1,1));
    m.setMatrixAt(i, M);
    m.setColorAt(i, C.set(v.c));
  });
  m.castShadow = m.receiveShadow = true;
  parent.add(m);
  return m;
}
function buildGlow(list, parent = scene){
  const m = new THREE.InstancedMesh(boxGeo, new THREE.MeshBasicMaterial(), list.length);
  const M = new THREE.Matrix4(), C = new THREE.Color(),
        P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
  list.forEach((v,i)=>{
    M.compose(P.set(v.x,v.y,v.z), Q, v.s ? S.set(...v.s) : S.set(1,1,1));
    m.setMatrixAt(i, M);
    m.setColorAt(i, C.set(v.c));
  });
  parent.add(m);
  return m;
}
const pick = a => a[Math.floor(Math.random()*a.length)];

/* ---------- water (animated) ---------- */
const waterData = [];
for(let x=-40; x<=44; x++) for(let z=-32; z<=32; z++){
  waterData.push({x, z, i: waterData.length,
                  c: pick([0x2b7fbf, 0x2f8ccb, 0x2673ad, 0x3289c9])});
}
const waterMesh = buildMesh(waterData);
waterMesh.castShadow = false;

/* ---------- static scene ---------- */
const S = [], G = []; // structure + emissive parts

// stone quay
for(let x=-34; x<=-7; x++) for(let z=-24; z<=24; z++){
  const c = pick([0x9aa0a6, 0x8f979e, 0xa7adb3, 0x93999f]);
  S.push({x, y:-0.5, z, c});
  S.push({x, y:-1.5, z, c: 0x6b7076});
}
// wooden pier
for(let x=-6; x<=16; x++) for(let z=10; z<=12; z++)
  S.push({x, y:-0.15, z, c: pick([0x8a5a2b, 0x7c5024, 0x93622f])});
for(const x of [-4,0,4,8,12,16]) for(const z of [10,12]){
  S.push({x, y:-1.5, z, c:0x4a3320});
  S.push({x, y:-2.5, z, c:0x3d2a1a});
}
// bollards
for(const x of [-2,2,6,10,14])
  S.push({x, y:0.9, z:10, c:0x2f2f2f, s:[0.55,1.5,0.55]});

// warehouses
function warehouse(x0, z0, w, d, h, wall, roof){
  for(let x=x0; x<x0+w; x++) for(let z=z0; z<z0+d; z++){
    if(x===x0 || x===x0+w-1 || z===z0 || z===z0+d-1)
      for(let y=0; y<h; y++) S.push({x, y:y+0.5, z, c:wall});
  }
  for(let x=x0-1; x<x0+w+1; x++) for(let z=z0-1; z<z0+d+1; z++)
    S.push({x, y:h+0.5, z, c:roof});
  const zr = z0 + Math.floor(d/2);
  for(let x=x0-1; x<x0+w+1; x++) S.push({x, y:h+1.5, z:zr, c:roof});
  // windows + door on the water-facing wall
  for(const wz of [z0+1, z0+d-2]) G.push({x:x0+w, y:2.5, z:wz, c:0x2a4a6a, s:[0.3,1,1]});
  G.push({x:x0+w, y:4.5, z:zr, c:0x2a4a6a, s:[0.3,1,1]});
  S.push({x:x0+w, y:0.5, z:zr, c:0x3a2a1a, s:[0.3,1,1]});
  S.push({x:x0+w, y:1.5, z:zr, c:0x3a2a1a, s:[0.3,1,1]});
}
warehouse(-27, -15, 8, 6, 5, 0xa84a32, 0x5d4027);
warehouse(-21,   6, 7, 8, 6, 0xc9a06a, 0x6e6e6e);

// crates & barrels
[[-10,0],[-9,3],[-11,6],[-10,-6],[-12,10]].forEach(([x,z],i)=>{
  S.push({x, y:0.5, z, c:0x9c6b3c});
  if(i%2===0) S.push({x, y:1.5, z, c:0xb07c46});
});
for(const [x,z] of [[-9,-9],[-9,-11],[-12,4]])
  S.push({x, y:0.65, z, c:0x6e4a26, s:[0.8,1.3,0.8]});

// lamp posts
function lamp(x,z){
  for(let y=0;y<4;y++) S.push({x, y:y+0.5, z, c:0x3d3d3d});
  G.push({x, y:4.5, z, c:0xffd966, s:[0.8,0.8,0.8]});
}
lamp(-9,-4); lamp(-9,16);

// lighthouse island + striped tower
for(let x=25; x<=29; x++) for(let z=-20; z<=-16; z++)
  S.push({x, y:0.5, z, c: pick([0x8d9298, 0x7c8288])});
for(let y=0; y<10; y++) for(let dx=-1; dx<=1; dx++) for(let dz=-1; dz<=1; dz++){
  if(Math.abs(dx)===1 && Math.abs(dz)===1) continue;
  S.push({x:27+dx, y:1.5+y, z:-18+dz,
          c: Math.floor(y/2)%2===0 ? 0xf1f1f1 : 0xcf2f27});
}
S.push({x:27, y:12.6, z:-18, c:0x333333, s:[1.8,0.5,1.8]});
G.push({x:27, y:11.5, z:-18, c:0xffdf6e, s:[1.2,1.1,1.2]});
const lampLight = new THREE.PointLight(0xffdf8a, 25, 30, 2);
lampLight.position.set(27, 11.5, -18);
scene.add(lampLight);

// small rowboat by the pier
for(let x=15; x<=20; x++) S.push({x, y:0.5, z:8, c:0x6e4a26});
S.push({x:17.5, y:1.1, z:8, c:0xc79a5b, s:[3,0.3,1.6]});

buildMesh(S);
buildGlow(G);

/* ---------- the sailing ship ---------- */
const SH = [];
// hull (red waterline stripe on second layer)
for(let x=-5; x<=6; x++) for(let z=-1; z<=1; z++)
  SH.push({x, y:0.5, z, c:0x3f2a12});
for(let x=-6; x<=7; x++) for(let z=-2; z<=2; z++){
  const per = (x===-6 || x===7 || z===-2 || z===2);
  SH.push({x, y:1.5, z, c: per ? 0x9b1d1d : 0x5c3a1a});
}
// deck + bow tip
for(let x=-7; x<=8; x++) for(let z=-2; z<=2; z++)
  SH.push({x, y:2.5, z, c:0xc79a5b});
SH.push({x:9, y:2.5, z:0, c:0xc79a5b});
// gunwale ring
for(let x=-7; x<=8; x++) for(let z=-2; z<=2; z++){
  if(x===-7 || x===8 || z===-2 || z===2)
    SH.push({x, y:3.5, z, c:0x38220e});
}
// stern cabin + windows
for(let x=-6; x<=-4; x++) for(let z=-2; z<=2; z++)
  SH.push({x, y:4.5, z, c:0x6e4220});
G.push({x:-3, y:4.5, z:-1, c:0xffe9a0});
G.push({x:-3, y:4.5, z:1,  c:0xffe9a0});
// hatches
for(let x=-1; x<=2; x++) for(let z=-1; z<=1; z++){
  if(x===1 && z===0) continue; // mast base
  SH.push({x, y:3.5, z, c:0x2c5f3c});
}
// masts
for(let y=3; y<=13; y++) SH.push({x:1, y:y+0.5, z:0, c:0x3d2410});
for(let y=3; y<=10; y++) SH.push({x:6, y:y+0.5, z:0, c:0x3d2410});
// yards + sails
for(let x=-2; x<=4; x++) SH.push({x, y:10.5, z:0, c:0x3d2410, s:[1,0.4,0.4]});
for(let x=4;  x<=8; x++) SH.push({x, y:8.5,  z:0, c:0x3d2410, s:[1,0.4,0.4]});
for(let y=0; y<4; y++) for(let x=-2; x<=4; x++){
  if(x===1) continue;
  SH.push({x, y:6.5+y, z:0, c:0xf2efe4, s:[1,1,0.3]});
}
for(let y=0; y<3; y++) for(let x=4; x<=8; x++){
  if(x===6) continue;
  SH.push({x, y:5.5+y, z:0, c:0xf2efe4, s:[1,1,0.3]});
}
// bowsprit, rudder, pennant
for(let x=9; x<=12; x++) SH.push({x, y:3.3, z:0, c:0x3d2410, s:[1.2,0.35,0.35]});
SH.push({x:-7.8, y:1.2, z:0, c:0x2e1b0b, s:[0.7,3.6,0.5]});
SH.push({x:2.0,  y:14.2, z:0, c:0xd0312d, s:[1.4,0.9,0.2]});

const shipGroup = new THREE.Group();
shipGroup.position.set(2, 0, 7);
scene.add(shipGroup);
buildMesh(SH, shipGroup);
buildGlow(G.filter(v=>v.c===0xffe9a0 || v.c===0x2a4a6a ? false : v.c===0xffe9a0), shipGroup); // no-op guard
// cabin glow lights go on the quay warehouse build already; add stern windows here:
buildGlow([{x:-3,y:4.5,z:-1,c:0x2a4a6a,s:[0.3,1,1]},{x:-3,y:4.5,z:1,c:0x2a4a6a,s:[0.3,1,1]}], shipGroup);

/* ---------- lighthouse beam ---------- */
const beamGroup = new THREE.Group();
beamGroup.position.set(27, 11.5, -18);
scene.add(beamGroup);
const beamGeo = new THREE.ConeGeometry(2.4, 16, 16, 1, true);
beamGeo.rotateZ(Math.PI/2);
beamGeo.translate(8, 0, 0);
const beamMat = new THREE.MeshBasicMaterial({color:0xffe9a0, transparent:true, opacity:0.16,
  blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide});
beamGroup.add(new THREE.Mesh(beamGeo, beamMat));
const beam2 = new THREE.Mesh(beamGeo.clone(), beamMat);
beam2.rotation.y = Math.PI;
beamGroup.add(beam2);

/* ---------- seagulls ---------- */
const birdMat = new THREE.MeshLambertMaterial({color:0xfafafa});
const birds = [];
for(let i=0;i<3;i++){
  const b = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(1,0.35,0.35), birdMat);
  const wl = new THREE.Mesh(new THREE.BoxGeometry(0.3,0.12,1.0), birdMat);
  wl.position.set(0, 0.18, 0.6);
  const wr = wl.clone(); wr.position.z = -0.6;
  body.castShadow = wl.castShadow = wr.castShadow = true;
  b.add(body, wl, wr);
  scene.add(b);
  birds.push(b);
}

/* ---------- clouds ---------- */
const cloudMat = new THREE.MeshLambertMaterial({color:0xffffff});
const cloudGroups = [];
for(let i=0;i<4;i++){
  const g = new THREE.Group();
  const n = 6 + Math.floor(Math.random()*5);
  for(let j=0;j<n;j++){
    const m = new THREE.Mesh(new THREE.BoxGeometry(1,1,1), cloudMat);
    m.scale.set(1+Math.random()*2.5, 0.8+Math.random(), 1+Math.random()*1.5);
    m.position.set((Math.random()-0.5)*7, (Math.random()-0.5)*1.2, (Math.random()-0.5)*3);
    g.add(m);
  }
  g.position.set(-40 + i*30 + Math.random()*10, 22 + Math.random()*6, -20 + i*12);
  scene.add(g);
  cloudGroups.push(g);
}

/* ---------- animation ---------- */
const clock = new THREE.Clock();
const M4 = new THREE.Matrix4();

function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // rolling waves
  for(const w of waterData){
    const y = -0.9
      + Math.sin(t*1.6 + w.x*0.35 + w.z*0.55)*0.18
      + Math.sin(t*0.7 + w.z*0.20)*0.08;
    M4.makeTranslation(w.x, y, w.z);
    waterMesh.setMatrixAt(w.i, M4);
  }
  waterMesh.instanceMatrix.needsUpdate = true;

  // ship gently at anchor
  shipGroup.position.y = Math.sin(t*0.8)*0.12;
  shipGroup.rotation.z = Math.sin(t*0.9 + 1)*0.02;
  shipGroup.rotation.x = Math.sin(t*0.6)*0.015;

  // lighthouse sweep
  beamGroup.rotation.y = t*0.8;
  lampLight.intensity = 20 + Math.sin(t*3)*5;

  // gulls circling
  birds.forEach((b,i)=>{
    const a = t*0.5 + i*2.1;
    b.position.set(5 + Math.cos(a)*18, 10 + Math.sin(t*2+i)*0.7, 2 + Math.sin(a)*14);
    b.rotation.y = -a;
  });

  // clouds drift
  cloudGroups.forEach((c,i)=>{
    c.position.x += 0.008*(i+1);
    if(c.position.x > 75) c.position.x = -75;
  });

  controls.update();
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What you get:**
- 🚢 A voxel sailing ship (hull with red waterline, deck, stern cabin, two masts with square sails, bowsprit, pennant) moored alongside the pier, gently rocking on the swell
- 🌊 Animated waves across the whole harbor basin
- 🏗️ Stone quay with warehouses (lit windows/doors), crates, barrels, bollards, and lamp posts
- 🗼 A red-and-white striped lighthouse on its island with a rotating double light beam
- 🕊️ Circling seagulls and drifting clouds
- 🖱️ Full mouse control: orbit, zoom, pan (with damping)

Everything is instanced (`InstancedMesh`) so it stays fast despite thousands of voxels. It only needs internet access for the Three.js CDN — no build step required.