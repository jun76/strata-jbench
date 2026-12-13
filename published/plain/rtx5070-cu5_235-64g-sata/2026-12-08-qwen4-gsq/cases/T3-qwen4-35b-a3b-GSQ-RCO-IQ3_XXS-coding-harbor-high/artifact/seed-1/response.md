Here's a complete single-file voxel scene. Save it as `harbor.html` and open in Chrome (it pulls Three.js from a CDN, so you need internet). Drag to orbit, scroll to zoom, right-drag to pan.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>A Sailing Ship Calling at a Harbor — Voxel Scene</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#9fc7e8;}
  #hud{position:fixed;left:12px;bottom:10px;font-family:system-ui,sans-serif;color:#fff;
       background:rgba(15,25,35,.55);padding:8px 12px;border-radius:8px;font-size:13px;
       pointer-events:none;}
</style>
<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
}}
</script>
</head>
<body>
<div id="hud">⛵ A sailing ship calling at a harbor — drag to orbit · scroll to zoom · right-drag to pan</div>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- renderer / scene / camera ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fc7e8);
scene.fog = new THREE.Fog(0x9fc7e8, 70, 160);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 500);
camera.position.set(27, 16, 25);

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = 1.52;
controls.minDistance = 6;
controls.maxDistance = 120;

// ---------- lights ----------
scene.add(new THREE.HemisphereLight(0xbfd9ff, 0x3a5a7a, 1.0));
const sun = new THREE.DirectionalLight(0xfff1d6, 1.7);
sun.position.set(35, 45, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left:-45, right:45, top:45, bottom:-45, near:1, far:150 });
scene.add(sun);

const sunDisc = new THREE.Mesh(new THREE.SphereGeometry(5, 16, 16),
  new THREE.MeshBasicMaterial({ color:0xffe9a8, fog:false }));
sunDisc.position.set(77, 99, 48);
scene.add(sunDisc);

// ---------- voxel helpers ----------
const world  = [];  // static scene voxels
const shipVox= [];  // ship voxels (own group so it can bob)
const V = (arr,x,y,z,color,s=1) => arr.push({x,y,z,color,s});

function buildMesh(voxels, cast=true, receive=true){
  const geo  = new THREE.BoxGeometry(1,1,1);
  const mat  = new THREE.MeshLambertMaterial();
  const mesh = new THREE.InstancedMesh(geo, mat, voxels.length);
  const M=new THREE.Matrix4(), P=new THREE.Vector3(), Q=new THREE.Quaternion(),
        S=new THREE.Vector3(), C=new THREE.Color();
  voxels.forEach((v,i)=>{
    P.set(v.x,v.y,v.z); S.setScalar(v.s);
    M.compose(P,Q,S); mesh.setMatrixAt(i,M);
    C.set(v.color); C.offsetHSL(0, 0, (Math.random()-0.5)*0.05); // hand-painted jitter
    mesh.setColorAt(i,C);
  });
  mesh.castShadow = cast; mesh.receiveShadow = receive;
  scene.add(mesh);
  return mesh;
}
function rope(arr, a, b, sag, col=0x4a3b28, s=0.15, n=14){
  for(let i=0;i<=n;i++){
    const t=i/n;
    V(arr, a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t - Math.sin(Math.PI*t)*sag,
           a[2]+(b[2]-a[2])*t, col, s);
  }
}
function crate(arr,x,y,z,w=1,h=1,d=1,col=0xa87b3f){
  for(let i=0;i<w;i++)for(let j=0;j<h;j++)for(let k=0;k<d;k++) V(arr,x+i,y+j,z+k,col);
}

// ---------- sea (animated) ----------
const skipSea = new Set();
for(let x=0;x<=6;x++) for(let z=-10;z<=8;z++) skipSea.add(x+','+z);       // hull footprint
const pilings=[];
for(const pz of [-10,-7,-4,-1,2]) for(const px of [8,13]){
  pilings.push([px,pz]); skipSea.add(px+','+pz);
}
const seaCells=[];
for(let x=-28;x<=28;x++) for(let z=-10;z<=28;z++){
  if(skipSea.has(x+','+z)) continue;
  let col = 0x2e6fa3;
  if(Math.random()<0.08) col = 0x2a6394;
  if(z<=-9 && x%3===0)   col = 0x9fc9dd;            // foam along the quay
  else if(x>=7 && x<=14 && z<=3) col = 0x3d7cb4;    // lighter water by the pier
  seaCells.push({x, z, color:col});
}
const seaMesh = buildMesh(seaCells, false, true);

// ---------- land & quay ----------
for(let x=-28;x<=28;x++) for(let z=-28;z<=-11;z++){
  const stone = (z===-11);
  V(world, x, 1, z, stone?0x8b8f98 : ((x===-5&&z>=-14&&z<=-12)?0x9aa0a8:0x69a24c));
  V(world, x, 0, z, stone?0x7d818a:0x8a6b45);
  V(world, x,-1, z, stone?0x6f737c:0x6f5638);
}

// ---------- pier ----------
for(let x=8;x<=13;x++) for(let z=-10;z<=2;z++) V(world, x, 1, z, 0x8a5a33);
for(const [px,pz] of pilings) for(let y=-2;y<=0;y++) V(world, px, y, pz, 0x5d4226);
V(world, 8, 2, -9, 0x333a44);  V(world, 8, 2, 1, 0x333a44);   // bollards
crate(world, 12,2,-8); crate(world,12,3,-8); crate(world,11,2,-7);
V(world, 12,2,-2, 0x7a4a26); V(world, 12,3,-2, 0x8a5a33);      // barrel
crate(world, 10,2,-3, 2,1,1);

// ---------- warehouses ----------
for(let x=-8;x<=-2;x++) for(let z=-20;z<=-15;z++) for(let y=2;y<=5;y++)
  V(world, x,y,z, 0xa04a3a);
for(let x=-8;x<=-2;x++){                                       // roof, ridge along x
  V(world,x,6,z===undefined?0:0,0); // (noop guard)
}
for(let x=-8;x<=-2;x++) for(let z=-20;z<=-15;z++) V(world,x,6,z,0x5a5f6b);
for(let x=-8;x<=-2;x++) for(let z=-19;z<=-16;z++) V(world,x,7,z,0x5a5f6b);
for(let x=-8;x<=-2;x++) for(let z=-18;z<=-17;z++) V(world,x,8,z,0x5a5f6b);
V(world,-5,2,-15,0x5a3a20); V(world,-5,3,-15,0x5a3a20);        // door
V(world,-7,4,-15,0xffd977); V(world,-3,4,-15,0xffd977);        // windows
crate(world,-10,2,-14); V(world,0,2,-13,0x7a4a26); V(world,1,2,-13,0x7a4a26);

for(let x=17;x<=22;x++) for(let z=-19;z<=-14;z++) for(let y=2;y<=4;y++)
  V(world, x,y,z, 0xd8c9a3);
for(let x=17;x<=22;x++) for(let z=-19;z<=-14;z++) V(world,x,5,z,0x7a4a2a);
for(let x=17;x<=22;x++) for(let z=-18;z<=-15;z++) V(world,x,6,z,0x7a4a2a);
for(let x=17;x<=22;x++) for(let z=-17;z<=-16;z++) V(world,x,7,z,0x7a4a2a);
V(world,19,2,-14,0x5a3a20); V(world,19,3,-14,0x5a3a20);
V(world,18,3,-14,0xffd977); V(world,21,3,-14,0xffd977);

// ---------- lighthouse ----------
for(let x=-19;x<=-17;x++) for(let z=-19;z<=-17;z++) for(let y=2;y<=12;y++){
  const stripe = Math.floor((y-2)/2)%2===0;
  V(world, x,y,z, stripe?0xc0392b:0xf0ece2);
}
for(let x=-19;x<=-17;x++) for(let z=-19;z<=-17;z++) V(world,x,13,z,0x3a3f4a);
const lamp = new THREE.Mesh(new THREE.BoxGeometry(1.2,1.6,1.2),
  new THREE.MeshStandardMaterial({ color:0xffd27a, emissive:0xffc85a, emissiveIntensity:2 }));
lamp.position.set(-18, 14.6, -18); scene.add(lamp);
V(world,-18,16,-18,0xc0392b);
const lampLight = new THREE.PointLight(0xffd27a, 60, 45, 2);
lampLight.position.copy(lamp.position); scene.add(lampLight);
const beam = new THREE.Group(); beam.position.copy(lamp.position);
const beamMat = new THREE.MeshBasicMaterial({ color:0xfff2b0, transparent:true, opacity:0.25, depthWrite:false });
const bg1 = new THREE.BoxGeometry(16,0.9,0.9); bg1.translate(8,0,0);
const bg2 = new THREE.BoxGeometry(16,0.9,0.9); bg2.translate(-8,0,0);
beam.add(new THREE.Mesh(bg1,beamMat), new THREE.Mesh(bg2,beamMat));
scene.add(beam);

// ---------- the sailing ship ----------
// hull
for(let z=-8;z<=5;z++) for(let x=0;x<=6;x++){
  const side = (x===0||x===6);
  V(shipVox,x,0,z, side?0x3a2413:0x4a2f1b);
  V(shipVox,x,1,z, side?0x3a2413:0x4a2f1b);
  V(shipVox,x,2,z, 0xa8763e);                       // deck planks
  if(side) V(shipVox,x,3,z, 0x3a2413);              // gunwales
}
for(let z=-7;z<=4;z++) for(let x=1;x<=5;x++) V(shipVox,x,-1,z,0x2d1a0e); // keel
// stern
for(let z=-10;z<=-9;z++) for(let x=1;x<=5;x++){
  V(shipVox,x,0,z,0x3a2413); V(shipVox,x,1,z,0x3a2413); V(shipVox,x,2,z,0x8a5c30);
}
for(let z=-10;z<=-8;z++) for(let x=1;x<=5;x++) V(shipVox,x,3,z,0x6b4a2a); // quarterdeck cabin
for(let x=2;x<=4;x++) V(shipVox,x,4,-9,0x3a2413);
V(shipVox,2,3,-10,0xffd977); V(shipVox,3,3,-10,0xffd977); V(shipVox,4,3,-10,0xffd977);
// bow taper
for(let z=6;z<=8;z++){
  const lo = z===6?1:(z===7?2:3), hi = z===6?5:(z===7?4:3);
  for(let x=lo;x<=hi;x++){
    V(shipVox,x,0,z,0x3a2413); V(shipVox,x,1,z,0x3a2413); V(shipVox,x,2,z,0x8a5c30);
  }
}
V(shipVox,3,3,8,0x3a2413);                                   // stem head
V(shipVox,3,3.5,9.5,0x5d4226,0.4); V(shipVox,3,4,10,0x5d4226,0.4); // bowsprit
// deck cargo
crate(shipVox,2,3,-1,3,1,3,0x8a5c30);                          // hatch
V(shipVox,1,3,-6,0x7a4a26); V(shipVox,5,3,-6,0x7a4a26);
crate(shipVox,5,3,4,1,1,1);
const shipLantern = new THREE.Mesh(new THREE.BoxGeometry(0.6,0.9,0.6),
  new THREE.MeshStandardMaterial({ color:0xffd27a, emissive:0xffc85a, emissiveIntensity:2 }));
shipLantern.position.set(3, 5.2, -9); shipVox.length && scene.add(shipLantern); // attached below
// masts, yards & sails
function mast(z, topY){ for(let y=3;y<=topY;y++) V(shipVox,3,y,z,0x6b4a2a,0.5);
  V(shipVox,3,topY+1,z,0xc0392b,0.6); }
function sail(mz, topY, botY, half, bulge){
  for(let dx=-half-1;dx<=half+1;dx++) V(shipVox,3+dx,topY,mz,0x5d4226,0.5); // yard
  for(let y=botY;y<=topY-1;y++){
    const t=(topY-y)/Math.max(1,topY-botY);
    const w=Math.max(1, Math.round(half*(1-0.3*t)));
    for(let dx=-w;dx<=w;dx++)
      V(shipVox,3+dx,y,mz+Math.round(bulge*(1-(dx/half)**2)),0xf2ead8);
  }
}
mast(-3,14); mast(2,12); mast(-7,10);
V(shipVox,3,14.2,-3,0x5d4226,1.2);                             // crow's nest block
sail(-3,13,8,4,2); sail(2,11,7,3,2); sail(-7,9,6,2,1);
// standing rigging
rope(shipVox,[3,4,10],[3,12,2],0,0x2b2b2b,0.1,16);
rope(shipVox,[3,12,2],[3,14,-3],0,0x2b2b2b,0.1,14);
rope(shipVox,[3,14,-3],[3,10,-7],0,0x2b2b2b,0.1,12);

const shipGroup = new THREE.Group();
scene.remove(shipLantern); shipLantern && null; // (re-add below)
{
  const shipMesh = buildMesh(shipVox, true, true);
  shipGroup.add(shipMesh);
  shipGroup.add(shipLantern);
  scene.add(shipGroup);
}
// mooring lines (bow & stern to the pier)
rope(world,[3,3.5,8.5],[8,2.6,1], 0.8);
rope(world,[4,3.5,-9.5],[8,2.6,-9], 0.4);

// ---------- seagulls ----------
const birds=[];
for(let i=0;i<4;i++){
  const g=new THREE.Group();
  const white=new THREE.MeshLambertMaterial({color:0xffffff});
  g.add(new THREE.Mesh(new THREE.BoxGeometry(0.35,0.25,0.7), white));
  const wg=new THREE.BoxGeometry(1,0.06,0.45); wg.translate(0.5,0,0);
  const right=new THREE.Mesh(wg,white);
  const left =new THREE.Mesh(wg,white);
  g.add(right,left); scene.add(g);
  birds.push({g, right, left, phase:i*1.7, r:6+i*0.8});
}

// ---------- clouds ----------
const clouds=[];
for(let i=0;i<6;i++){
  const g=new THREE.Group();
  const m=new THREE.MeshLambertMaterial({color:0xffffff});
  const n=3+Math.floor(Math.random()*4);
  for(let j=0;j<n;j++){
    const b=new THREE.Mesh(new THREE.BoxGeometry(2+Math.random()*4, 1+Math.random(), 2+Math.random()*3), m);
    b.position.set((Math.random()-0.5)*6,(Math.random()-0.5)*1,(Math.random()-0.5)*4);
    g.add(b);
  }
  g.position.set((Math.random()-0.5)*90, 18+Math.random()*8, -30+Math.random()*50);
  scene.add(g); clouds.push(g);
}

// ---------- animation ----------
const clock=new THREE.Clock();
const M4=new THREE.Matrix4();
function animate(){
  requestAnimationFrame(animate);
  const dt=clock.getDelta(), t=clock.elapsedTime;

  // waves
  for(let i=0;i<seaCells.length;i++){
    const c=seaCells[i];
    M4.makeTranslation(c.x, 0.14*Math.sin(t*1.6 + c.x*0.55 + c.z*0.35), c.z);
    seaMesh.setMatrixAt(i,M4);
  }
  seaMesh.instanceMatrix.needsUpdate=true;

  // ship bobbing at moorings
  shipGroup.position.y = 0.12*Math.sin(t*0.9);
  shipGroup.rotation.z = 0.020*Math.sin(t*0.7);
  shipGroup.rotation.x = 0.012*Math.sin(t*1.1+1.3);

  // lighthouse beam
  beam.rotation.y += dt*0.8;
  lampLight.intensity = 55 + Math.sin(t*3)*8;

  // gulls
  for(const b of birds){
    const a = t*0.4 + b.phase;
    b.g.position.set(4 + Math.cos(a)*b.r, 11 + Math.sin(t*2+b.phase)*0.8, 8 + Math.sin(a)*b.r);
    b.g.rotation.y = -a;
    const f = Math.sin(t*8 + b.phase)*0.6;
    b.right.rotation.z = f;
    b.left.rotation.z  = Math.PI + f;
  }

  // drifting clouds
  for(const c of clouds){
    c.position.x += dt*0.6;
    if(c.position.x > 55) c.position.x = -55;
  }

  controls.update();
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', ()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:** a three-masted square-rigged ship (hull with tapered bow, quarterdeck cabin, bowsprit, crow's nest, billowing sails, rigging, cargo) moored alongside a wooden pier with pilings, bollards, sagging mooring lines, crates and barrels; a stone quay with two warehouses, a striped lighthouse with a rotating beam, animated waves with foam near the shore, circling seagulls, and drifting clouds. The ship gently bobs at its moorings and everything is lit with soft shadows.