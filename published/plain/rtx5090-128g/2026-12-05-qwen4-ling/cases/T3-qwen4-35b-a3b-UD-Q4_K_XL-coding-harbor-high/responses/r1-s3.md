Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome (it pulls Three.js from a CDN, so it needs internet). Drag to orbit, scroll to zoom, right-drag to pan. The ship gently bobs at anchor alongside the pier.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#9fd7f0}
  canvas{display:block}
  #hud{position:fixed;top:12px;left:14px;font:13px/1.4 system-ui,sans-serif;
       color:#0e3a55;background:rgba(255,255,255,.55);padding:6px 10px;
       border-radius:8px;pointer-events:none;user-select:none}
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="hud">⚓ Voxel Harbor — drag to orbit · scroll to zoom · right-drag to pan</div>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- renderer / scene / camera ---------- */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd7f0);
scene.fog = new THREE.Fog(0x9fd7f0, 70, 175);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);
camera.position.set(38, 26, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(8, 5, -8);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = 1.48;
controls.minDistance = 10;
controls.maxDistance = 130;

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xcfeaff, 0x3c6f8f, 0.9));
const sun = new THREE.DirectionalLight(0xfff1d6, 1.6);
sun.position.set(45, 70, 30);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left:-55, right:55, top:55, bottom:-55, near:20, far:200 });
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.normalBias = 0.4;
scene.add(sun);

/* ---------- voxel helpers ---------- */
const geo = new THREE.BoxGeometry(1,1,1);
const mat = new THREE.MeshLambertMaterial();

const world = new Map(), shipMap = new Map(), cloudMap = new Map();
const put = (map,x,y,z,c) => map.set(x+'|'+y+'|'+z, [x,y,z,c]);
const box = (map,x0,x1,y0,y1,z0,z1,c) => {
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++) put(map,x,y,z,c);
};
const rnd = (a,b) => { const n = Math.sin(a*127.1 + b*311.7) * 43758.5453; return n - Math.floor(n); };

/* ---------- water ---------- */
const WC = [0x2e6db3, 0x3579c2, 0x2a62a5, 0x3a82c8];
for(let x=-30;x<=30;x++) for(let z=-19;z<=18;z++){
  let c = WC[Math.floor(rnd(x,z)*WC.length)];
  if(rnd(x*3+7, z*3-3) > 0.96) c = 0x9fd4ec;           // sun glints
  put(world, x, 0, z, c);
}
/* foam ring around the hull (ship sits at world x 5..25, z -16..-10) */
for(let x=3;x<=27;x++) for(let z=-18;z<=-8;z++){
  const inHull = x>=5 && x<=25 && z>=-16 && z<=-10;
  const ring   = !inHull && x>=4 && x<=26 && z>=-17 && z<=-9;
  if(ring && rnd(x*2, z*5) > 0.4) put(world, x, 0, z, 0x8ec6e4);
}
/* buoys */
for(const [bx,bz] of [[26,8],[-6,10]]){ put(world,bx,1,bz,0xd0453a); put(world,bx,2,bz,0xf2f2ec); }

/* ---------- stone quay / land ---------- */
const LW = [0x74767e, 0x6c6e76, 0x7c7e86], LT = [0x99a0a8, 0x8f969e, 0xa3a9b1];
for(let x=-30;x<=30;x++) for(let z=-28;z<=-20;z++){
  put(world, x, 0, z, LW[Math.floor(rnd(x,z)*3)]);
  put(world, x, 1, z, LW[Math.floor(rnd(x+50,z)*3)]);
  put(world, x, 2, z, z===-20 ? 0x5c5e66 : LT[Math.floor(rnd(x,z+99)*3)]);
}
/* bollards along the quay */
for(const bx of [-16,-4,8,20]) put(world, bx, 3, -20, 0x3a3f47);

/* ---------- wooden pier ---------- */
for(let z=-19;z<=-8;z++){
  const pc = (z%2===0) ? 0x8a6a45 : 0x7d5f3c;
  for(let x=-3;x<=3;x++) put(world, x, 2, z, pc);
}
for(const z of [-18,-13,-8]) for(const x of [-3,0,3]) put(world, x, 1, z, 0x4a3826); // posts
/* cargo on the pier */
box(world, 1,2, 3,4, -18,-17, 0xa3763f);           // big crate
put(world, -1,3,-17, 0x96703c); put(world, -1,4,-17, 0x8a6534); // stacked crate
put(world, 0,3,-18, 0x7a5230); put(world, 0,4,-18, 0x6e4a2a);   // barrel
/* lamp posts */
for(const [lx,lz] of [[-3,-9],[8,-20]]){
  for(let y=3;y<=5;y++) put(world, lx, y, lz, 0x2f3238);
  put(world, lx, 6, lz, 0xffd75e);
}

/* ---------- waterfront warehouses ---------- */
function warehouse(x0, x1, h, wallC, roofC, ridgeC){
  const z0 = -27, z1 = -21;
  box(world, x0, x1, 3, 2+h, z0, z1, wallC);
  for(let k=0; z0+k <= z1-k; k++){                        // stepped gable roof
    const y = 3 + h + k;
    const xa = x0 - (k===0?1:0), xb = x1 + (k===0?1:0);
    const c  = (k===3) ? ridgeC : roofC;
    for(let x=xa;x<=xb;x++) for(let z=z0+k;z<=z1-k;z++) put(world, x, y, z, c);
  }
  const dm = Math.round((x0+x1)/2);                       // door on water-facing wall
  for(let x=dm;x<=dm+1;x++) for(let y=3;y<=5;y++) put(world, x, y, z1, 0x4a2f1b);
  for(let x=x0+1;x<=x1-1;x+=3) put(world, x, 6, z1, 0x2e4a66); // windows
}
warehouse(-20, -12, 5, 0xc2544a, 0x8a4030, 0x6e3325);     // brick red
warehouse( -8,   2, 6, 0xd9a441, 0x7a4a2e, 0x5f3a24);     // ochre
warehouse(  6,  16, 5, 0x5b8fc9, 0x40608c, 0x33507a);     // harbor blue
for(let y=13;y<=15;y++) put(world, -6, y, -24, 0x6e4a3a); // chimney

/* ---------- lighthouse ---------- */
box(world, -27,-25, 3,3, -24,-22, 0x8d8d94);
for(let y=4;y<=11;y++) put(world, -26, y, -23, (y>=8&&y<=9) ? 0xd0453a : 0xf2f2ec);
put(world, -26, 12, -23, 0xffd75e);
put(world, -26, 13, -23, 0x2f3238);

/* ---------- seagulls & clouds ---------- */
for(const [gx,gy,gz] of [[12,14,4],[1,16,0],[22,12,-4]]){
  put(world, gx, gy, gz, 0xffffff); put(world, gx+1, gy, gz, 0xe8e8e8);
}
function cloud(cx,cy,cz){
  box(cloudMap, cx-3, cx+3, cy,   cy,   cz-1, cz+1, 0xeef5fb);
  box(cloudMap, cx-2, cx+1, cy+1, cy+1, cz,   cz,   0xffffff);
}
cloud(-18,20,-4); cloud(6,23,-20); cloud(24,20,4); cloud(-4,21,12); cloud(14,24,-6);

/* ---------- the sailing ship (local coords, built into its own mesh) ---------- */
const HULL=0x5a3a22, HULLDK=0x3f2a18, RED=0x8c3b2a, DECK=0xb08d57, TRIM=0x3a2716,
      MAST=0x6f4b2e, SAIL=0xf4f1e6, SAIL2=0xe2ded0, ROPE=0x33363d, FLAG=0xd0453a, GOLD=0xd7a93a;

function hw(x){ if(x<=-10)return 2; if(x<=-9)return 3; if(x<=5)return 3; if(x<=7)return 2; if(x<=9)return 1; return 0; }

for(let x=-10;x<=10;x++){                       // bottom + hull sides
  const w = hw(x);
  for(let z=-w;z<=w;z++){ put(shipMap,x,1,z,RED); if(w>0) put(shipMap,x,2,z,HULL); }
}
for(let y=1;y<=5;y++) put(shipMap, 10, y, 0, HULLDK);   // raised stem / prow
for(let x=-10;x<=10;x++){                       // deck
  const w = hw(x); if(w===0) continue;
  for(let z=-w;z<=w;z++) put(shipMap,x,3,z, Math.abs(z)===w ? HULL : DECK);
}
for(let x=-6;x<=10;x++){                        // bulwarks (fore of the poop castle)
  const w = hw(x); if(w===0) continue;
  for(let z=-w;z<=w;z++) if(Math.abs(z)===w) put(shipMap,x,4,z,HULL);
}
for(let x=-10;x<=-7;x++){                       // stern cabin
  const w = hw(x);
  for(let y=4;y<=5;y++) for(let z=-w;z<=w;z++){
    const wall = Math.abs(z)===w || x===-10 || x===-7;
    if(!wall) continue;
    put(shipMap,x,y,z, (x===-7 && z===0 && y===4) ? 0x2a1a0e : HULL); // door
  }
  for(let z=-w;z<=w;z++) put(shipMap,x,6,z,TRIM);
}
put(shipMap,-11,1,0,HULLDK); put(shipMap,-11,2,0,HULLDK); put(shipMap,-11,3,0,HULLDK); // rudder
put(shipMap, 11,5,0,MAST); put(shipMap, 12,5,0,MAST); put(shipMap, 13,5,0,MAST);       // bowsprit
put(shipMap, 11,4,0,GOLD);                                                                 // figurehead

/* masts, yards and billowing sails */
function sail(mx, yTop, yBot, zs){
  for(let z=-zs-1;z<=zs+1;z++) put(shipMap, mx, yTop+1, z, MAST);       // yardarm
  for(let y=yBot;y<=yTop;y++) for(let z=-zs;z<=zs;z++){
    put(shipMap, mx, y, z, y===yBot ? SAIL2 : SAIL);
    if(Math.abs(z)<=1) put(shipMap, mx+1, y, z, SAIL2);                  // belly of the sail
  }
}
for(let y=4;y<=17;y++) put(shipMap,-2,y,0,MAST);   // mainmast
sail(-2, 9, 6, 3);
sail(-2,14,11, 2);
for(let y=4;y<=13;y++) put(shipMap,5,y,0,MAST);    // foremast
sail(5, 10, 7, 2);
for(let i=1;i<=8;i++) put(shipMap, 5+Math.round(i*5/8), 13-i, 0, ROPE); // forestay

/* pennants + deck props */
put(shipMap,-1,17,0,FLAG); put(shipMap,0,17,0,FLAG); put(shipMap,-1,18,0,FLAG);
put(shipMap, 6,13,0,FLAG);
box(shipMap, 1,2, 4,4, -1,1, 0x4a3220);            // hatch
put(shipMap, 0,4, 2, 0x7a5230); put(shipMap,-5,4,-2, 0x7a5230); // barrels
put(shipMap, 3,4, 0, TRIM);                        // capstan

/* ---------- build instanced meshes ---------- */
function makeMesh(map){
  const list = [...map.values()];
  const m = new THREE.InstancedMesh(geo, mat, list.length);
  const M = new THREE.Matrix4(), C = new THREE.Color();
  list.forEach((v,i)=>{ M.setPosition(v[0],v[1],v[2]); m.setMatrixAt(i,M); m.setColorAt(i, C.setHex(v[3])); });
  m.castShadow = m.receiveShadow = true;
  return m;
}
scene.add(makeMesh(world));
const shipMesh = makeMesh(shipMap);
shipMesh.position.set(15, 0, -13);          // moored alongside the pier
scene.add(shipMesh);
const cloudMesh = makeMesh(cloudMap);
cloudMesh.castShadow = false;
scene.add(cloudMesh);

/* ---------- animate & render ---------- */
const clock = new THREE.Clock();
(function tick(){
  requestAnimationFrame(tick);
  const t = clock.getElapsedTime();
  shipMesh.position.y  = Math.sin(t*1.1) * 0.14;        // gentle bob
  shipMesh.rotation.x  = Math.sin(t*0.8) * 0.018;       // roll
  shipMesh.rotation.z  = Math.sin(t*0.6 + 1.3) * 0.012; // slight pitch
  cloudMesh.position.x = Math.sin(t*0.04) * 3;
  controls.update();
  renderer.render(scene, camera);
})();

addEventListener('resize', () => {
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:**
- **The ship** — a two-masted voxel galleon with a tapered hull, red waterline, raised prow with a gold figurehead, bowsprit, stern cabin, billowing sails (each with a voxel "belly"), rigging stay, red pennants, hatches, barrels, and a rudder. It bobs and rolls gently on the water.
- **The harbor** — a stone quay with bollards, a wooden pier with posts, crates, barrels and lamp posts, three colorful waterfront warehouses with stepped gable roofs, a striped lighthouse, buoys, and a foam ring around the hull.
- **Atmosphere** — sun glints on the water, drifting clouds, seagulls, soft shadows, and distance fog.

Everything renders as three `InstancedMesh` objects (~7k cubes total), so it's fast, and OrbitControls gives you full mouse navigation. Note it needs an internet connection on first load to fetch Three.js from the CDN.