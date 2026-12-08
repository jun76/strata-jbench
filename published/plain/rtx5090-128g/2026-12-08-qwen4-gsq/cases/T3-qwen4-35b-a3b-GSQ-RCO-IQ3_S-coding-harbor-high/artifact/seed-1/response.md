Here's a complete, single-file voxel harbor scene. Save it as `harbor.html` and open it in Chrome (it pulls Three.js from a CDN, so you need internet). Drag to orbit, scroll to zoom, right-drag to pan.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#87ceeb}
  #hud{position:fixed;top:12px;left:12px;z-index:2;color:#fff;
       font:13px/1.5 system-ui,sans-serif;background:rgba(20,30,45,.55);
       padding:10px 14px;border-radius:10px;pointer-events:none}
</style>
</head>
<body>
<div id="hud">⚓ <b>Voxel Harbor</b> — left-drag: orbit &nbsp;·&nbsp; wheel: zoom &nbsp;·&nbsp; right-drag: pan</div>

<script>
  setTimeout(()=>{ if(!window.__ok)
    document.getElementById('hud').innerHTML='⚠️ Still loading Three.js from CDN — check your internet connection.';
  },5000);
</script>

<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
}}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
window.__ok = true;

/* ---------------- palette ---------------- */
const C = {
  waterA:0x2f74b5, waterB:0x2a67a4, waterC:0x3b83c4, foam:0x8fc4e8,
  sand:0xd9c48d, grass:0x7dab52, stone:0x8f8f96,
  hull:0x6b4423, hullDark:0x462c15, trim:0xece4d4, deck:0xc59d5f,
  red:0xb03a2e, gold:0xd9a441, window:0x27374f, door:0x4a3120,
  mast:0x5a3d20, sail:0xf4efe4, sailShade:0xe2d9c6, rope:0x3f2f1d,
  dock:0x8a6a3f, dockDark:0x6f5330, barrel:0x7a4f28, barrel2:0x8a5a2e,
  crate:0xb98d4f, coil:0x9a9a8f, dark:0x2f2f33, lamp:0xffd75e,
  wall:0xe9dcc2, wall2:0x9fb3c8, roofRed:0xa84032, roofGray:0x5b6770,
  gull:0xf5f5f0, gullWing:0xb9bec4
};

const env = [], ship = [];
const V = (a,x,y,z,c) => a.push({x,y,z,c});
const B = (a,x0,x1,y0,y1,z0,z1,c) => {
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++) V(a,x,y,z,c);
};

/* ---------------- water & land ---------------- */
for(let x=-46;x<=46;x++) for(let z=-34;z<=12;z++){
  const r = ((x*37 + z*17) % 53 + 53) % 53;
  const c = r===3 ? C.foam : r<24 ? C.waterA : r<44 ? C.waterB : C.waterC;
  V(env,x,0,z,c);
}
for(let x=-46;x<=46;x++) for(let z=13;z<=38;z++){
  const r = ((x*91 + z*57) % 71 + 71) % 71;
  V(env,x,0,z, r<9 ? C.grass : r>=64 ? C.stone : C.sand);
}

/* ---------------- the sailing ship ---------------- */
// hull
B(ship,-8,8,   0,0, 7,9,  C.hullDark);            // underwater hull
B(ship,-9,9,   1,1, 6,10, C.hull);                // waterline strake
B(ship,-10,10, 2,2, 6,10, C.hull);                // level 2 core
for(let x=-10;x<=10;x++){ V(ship,x,2,5,C.trim); V(ship,x,2,11,C.trim); } // white stripe
B(ship,-12,-11,2,2, 6,10, C.hull); V(ship,-11,2,5,C.trim); V(ship,-11,2,11,C.trim);
B(ship,-13,-13,2,2, 5,11, C.hull);                // stern base
B(ship, 11, 11,2,2, 6,10, C.hull); V(ship,11,2,5,C.trim); V(ship,11,2,11,C.trim);
B(ship, 12, 13,2,2, 7, 9, C.hull); V(ship,14,2,8,C.gold); // bow wedge + figurehead
// level 3: bulwark walls + deck
B(ship,-11,11, 3,3, 5, 5, C.hull);
B(ship,-11,11, 3,3,11,11, C.hull);
B(ship,-11,-11,3,3, 6,10, C.hull);
B(ship, 11, 11,3,3, 6,10, C.hull);
B(ship,-10,10, 3,3, 6,10, C.deck);
B(ship, 12, 12,3,3, 7, 9, C.hull); V(ship,13,3,8,C.hull);
// bulwark level 4
B(ship,-10,11, 4,4, 5, 5, C.hull);
B(ship,-10,11, 4,4,11,11, C.hull);
B(ship, 11, 11,4,4, 6,10, C.hull);
V(ship,12,4,8,C.hull);
for(let x=13;x<=18;x++) V(ship,x,4,8,C.mast);     // bowsprit
B(ship, 0, 1, 4,4, 7, 8, C.hullDark);             // deck hatch
// stern castle
for(let z=5;z<=11;z++) for(let y=3;y<=6;y++){
  let c = C.hull;
  if(y===5 && z>=6 && z<=10) c = C.window;        // stern windows
  V(ship,-13,y,z,c);
}
B(ship,-12,-12, 3,3, 5,11, C.hull);
B(ship,-12,-12, 4,4, 5,11, C.hull);
B(ship,-12,-12, 5,5, 5,11, C.deck);               // quarterdeck
// masts, yards, sails, flags
const mast = (x,y0,y1) => { for(let y=y0;y<=y1;y++) V(ship,x,y,8,C.mast); };
mast(-2,4,17); mast(7,4,14);
function sail(mx, yTop, len){
  for(let x=mx-len-1;x<=mx-1;x++) V(ship,x,yTop,8,C.mast);   // yard (excl. mast col)
  for(let i=0;i<len;i++){
    const x = mx-len+i, s = i/(len-1);
    const dz = Math.round(1.7*Math.sin(Math.PI*s));          // wind bulge
    V(ship,x,yTop-1,8-dz,C.sail);
    V(ship,x,yTop-2,8-dz,C.sail);
    V(ship,x,yTop-3,8-dz,C.sailShade);
  }
}
sail(-2,16,7); sail(-2,12,8); sail(-2,8,6);   // main mast
sail( 7,14,6); sail( 7,10,7); sail( 7,7,4);   // fore mast
for(const [mx,top] of [[-2,17],[7,14]]){
  V(ship,mx,top+1,8,C.red); V(ship,mx,top+1,9,C.red); V(ship,mx,top+1,10,C.red);
}
// rigging
function stay(x0,y0,x1,y1){
  const n = Math.ceil(Math.hypot(x1-x0,y1-y0)*1.2);
  for(let i=1;i<n;i++){
    const t=i/n;
    V(ship,Math.round(x0+(x1-x0)*t),Math.round(y0+(y1-y0)*t),8,C.rope);
  }
}
stay(17,4,7,14); stay(8,13,12,4);

/* ---------------- quay / harbor ---------------- */
for(let x=-30;x<=30;x++) for(let z=13;z<=15;z++)
  V(env,x,1,z, ((x%2)+2)%2===0 ? C.dock : C.dockDark);      // plank stripes
for(const bx of [-6,8,20]) V(env,bx,2,13,C.dark);           // bollards
function mooring(x){ for(let i=1;i<=4;i++){ const t=i/4; V(env,x,4-1.5*t,11+2*t,C.rope); } }
mooring(-6); mooring(8);
// barrels, crates, rope coils, fish box
for(const bx of [14,15]){ V(env,bx,2,14,C.barrel); V(env,bx,3,14,C.barrel2); }
V(env,14,4,14,C.barrel); V(env,15,3,15,C.barrel);
B(env,18,19,2,3,14,15,C.crate);
V(env,-16,2,14,C.coil); V(env,-17,2,14,C.coil); V(env,-2,2,14,C.crate);
// dock lamp
for(let y=2;y<=5;y++) V(env,-24,y,14,C.dark);
V(env,-24,6,14,C.lamp);
// rocks & buoy in the water
V(env,24,1,-12,C.stone); V(env,25,1,-12,C.stone); V(env,-20,1,-20,C.stone);
V(env,18,1,-6,C.red); V(env,18,2,-6,C.trim);

/* ---------------- buildings ---------------- */
function house(x0,x1,z0,z1,h,wall,roof){
  const mid = Math.round((x0+x1)/2);
  for(let y=1;y<=h;y++) for(let x=x0;x<=x1;x++) for(let z=z0;z<=z1;z++){
    let c = wall;
    if(z===z0){
      const win = (x-x0)%3===1 && y>=2 && y<=3;
      const door = x===mid && y<=2;
      if(door) c = C.door; else if(win) c = C.window;
    }
    V(env,x,y,z,c);
  }
  B(env,x0,x1,h+1,h+1,z0,z1,roof);
  B(env,x0+1,x1-1,h+2,h+2,z0,z1,roof);
  if(x1-x0>=4) B(env,x0+2,x1-2,h+3,h+3,z0,z1,roof);
}
house(16,24,18,24,5,C.wall,C.roofRed);
house(-26,-19,17,23,4,C.wall2,C.roofGray);

/* ---------------- lighthouse ---------------- */
B(env,-37,-34,1,1,22,25,C.stone);
for(let y=2;y<=13;y++){
  const red = (y%6===4 || y%6===5);
  for(let x=-36;x<=-35;x++) for(let z=23;z<=24;z++) V(env,x,y,z, red?C.red:C.trim);
}
V(env,-35.5,14,23.5,C.lamp);
V(env,-35.5,15,23.5,C.dark);

/* ---------------- seagulls ---------------- */
for(const [x,y,z] of [[4,12,-8],[10,13,-3],[-9,11,2],[16,10,6],[-1,15,-14]]){
  V(env,x,y,z,C.gull); V(env,x-1,y,z,C.gullWing); V(env,x+1,y,z,C.gullWing);
}

/* ---------------- scene setup ---------------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9ad2f0);
scene.fog = new THREE.Fog(0x9ad2f0, 90, 220);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 500);
camera.position.set(34, 22, 42);

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x2e4d68, 0.85));
const sun = new THREE.DirectionalLight(0xfff1d6, 1.5);
sun.position.set(40, 60, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left:-70, right:70, top:70, bottom:-70, far:200 });
scene.add(sun);

const lhLight = new THREE.PointLight(0xffd27a, 30, 25);
lhLight.position.set(-35.5, 14.5, 23.5);
scene.add(lhLight);
const dockLight = new THREE.PointLight(0xffd27a, 10, 14);
dockLight.position.set(-24, 6.5, 14);
scene.add(dockLight);

/* ---------------- voxel mesh builder ---------------- */
const geo = new THREE.BoxGeometry(1,1,1);
function build(voxels){
  const m = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial(), voxels.length);
  const d = new THREE.Object3D(), col = new THREE.Color();
  voxels.forEach((v,i)=>{
    d.position.set(v.x, v.y, v.z);
    d.updateMatrix();
    m.setMatrixAt(i, d.matrix);
    m.setColorAt(i, col.set(v.c));
  });
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}
const envMesh = build(env);
const shipMesh = build(ship);
scene.add(envMesh, shipMesh);

/* ---------------- controls & loop ---------------- */
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 5, 6);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 6;
controls.maxDistance = 160;
controls.maxPolarAngle = Math.PI * 0.495;

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

const clock = new THREE.Clock();
(function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipMesh.position.y = Math.sin(t*0.9) * 0.12;          // gentle bobbing
  shipMesh.rotation.z = Math.sin(t*0.6) * 0.018;         // gentle roll
  controls.update();
  renderer.render(scene, camera);
})();
</script>
</body>
</html>
```

**What you get:**
- **The ship** — a two-masted square-rigged vessel with a tapered bow, gold figurehead, bowsprit, white gunwale stripe, stern windows, quarterdeck, billowing sails (bulged by a sine curve to suggest wind), rigging stays, red pennants, and a gentle bob/roll animation.
- **The harbor** — wooden quay with plank stripes, mooring bollards with ropes tying the ship to the dock, barrels, crates, rope coils, a dock lamp, two waterfront houses with doors/windows/stepped roofs, a red-and-white striped lighthouse with a glowing lamp, rocks, a buoy, and seagulls.
- **Tech notes** — everything is drawn as ~8,000 voxels via two `InstancedMesh` objects (one per color-channel batch) with per-instance colors, so it renders instantly with soft shadows, fog, and orbit controls.

Only requirement: an internet connection on first load (Three.js r160 comes from the jsDelivr CDN via the import map). Everything else is in the one file.