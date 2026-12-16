Here's a complete, self-contained voxel harbor scene. Save it as e.g. `harbor.html` and open in Chrome — it loads Three.js from a CDN (so it needs internet), renders instantly, and supports orbit/zoom/pan with the mouse.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ecff2}
  canvas{display:block}
  #hud{position:fixed;left:14px;bottom:12px;z-index:2;color:#fff;
       font:14px/1.45 system-ui,'Segoe UI',sans-serif;
       text-shadow:0 1px 3px rgba(0,0,0,.55);pointer-events:none}
  #hud b{font-size:16px}
</style>
</head>
<body>
<div id="hud"><b>⛵ A Sailing Ship Calling at a Harbor</b><br>
drag to orbit · scroll to zoom · right-drag to pan</div>

<script>
setTimeout(function(){ if(!window.__voxelReady){
  document.getElementById('hud').innerHTML =
  '<b>⛵ Voxel Harbor</b><br>Still loading… this page needs internet access (three.js loads from a CDN).';
}},5000);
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

/* ================= voxel storage ================= */
const mapWater=new Map(), mapSolid=new Map(), mapGlow=new Map(),
      mapCloud=new Map(), mapShip=new Map();
const key=(x,y,z)=>x+','+y+','+z;
const put=(m,x,y,z,c)=>m.set(key(x,y,z),[x,y,z,c]);
function fill(m,x1,y1,z1,x2,y2,z2,c){
  for(let x=Math.min(x1,x2);x<=Math.max(x1,x2);x++)
  for(let y=Math.min(y1,y2);y<=Math.max(y1,y2);y++)
  for(let z=Math.min(z1,z2);z<=Math.max(z1,z2);z++) put(m,x,y,z,c);
}
const pick=a=>a[(Math.random()*a.length)|0];

const C={
  water:[0x2e6cb5,0x3273bd,0x2a62a8], foam:0x4b8bd2,
  cobble:[0x8f9096,0x86878d,0x95969c], quayEdge:0x6e6f76,
  plankA:0xa9743f, plankB:0x9a6836, plankC:0x8a5c2e, pile:0x5e4326,
  hullRed:0x8a3d2a, hullDark:0x46301c, deck:0xc59a5f, rim:0x33210f, gold:0xd9a441,
  mast:0x6a4526, yard:0x5a3a20, sail:0xf4efe2, sail2:0xe7dfcc, flag:0xc8352b,
  brick:0xa34d3a, brickDark:0x7c3527, slate:0x3d4854, plaster:0xece4d0,
  timber:0x5a4632, roofB:0x7c3230, glass:0x7fb2d9, door:0x3a2a1a,
  white:0xf2f2f2, red:0xd64541, dark:0x24262b, lampGlow:0xffd97a, lhGlow:0xffd75e,
  iron:0x3c4148, iron2:0x2f3138, crate:0xa97c46, crateDark:0x96693a, barrel:0x7a4a26,
  cloud:0xffffff, cloud2:0xf7fafc, gull:0xf5f5f5, smoke:0xdcdcdc,
  sunA:0xffe98a, sunB:0xfff7cf
};

/* ================= sea ================= */
for(let x=-48;x<=48;x++)for(let z=-48;z<=48;z++)
  put(mapWater,x,0,z, Math.random()<0.03? C.foam : pick(C.water));

/* ================= quay ================= */
for(let x=-40;x<=40;x++)for(let z=-40;z<=-14;z++)
  put(mapSolid,x,1,z, z===-14? C.quayEdge : pick(C.cobble));

/* ================= pier ================= */
for(let x=-10;x<=-2;x++)for(let z=-14;z<=6;z++)
  put(mapSolid,x,1,z,(x+z)%7===0? C.plankC : (x%2? C.plankB : C.plankA));
for(const z of [-12,-8,-4,0,4]) put(mapSolid,-10,2,z,C.pile);
for(const x of [-9,-6,-3])      put(mapSolid,x,2,6,C.pile);
put(mapSolid,-3,2,-11,C.iron2);
for(const x of [-36,-28,-20,-12,4,12,20,28,36]) put(mapSolid,x,2,-14,C.iron2);

/* ================= warehouse A (brick) ================= */
fill(mapSolid,-20,2,-28,-10,7,-20,C.brick);
for(const [a,b] of [[-20,-28],[-10,-28],[-20,-20],[-10,-20]]) fill(mapSolid,a,2,b,a,7,b,C.brickDark);
fill(mapSolid,-16,2,-20,-14,5,-20,C.door);
fill(mapSolid,-19,5,-20,-18,6,-20,C.glass);
fill(mapSolid,-12,5,-20,-11,6,-20,C.glass);
fill(mapSolid,-10,2,-25,-10,5,-24,C.door);
fill(mapSolid,-10,5,-22,-10,6,-21,C.glass);
for(let i=0;i<=4;i++) fill(mapSolid,-21,8+i,-28+i,-8,8+i,-20-i,C.slate);
fill(mapSolid,-18,8,-26,-18,12,-26,C.brickDark);
fill(mapSolid,-18,13,-26,-18,13,-26,0x55565c);
put(mapSolid,-18,14,-26,C.smoke); put(mapSolid,-17,15,-25,C.smoke); put(mapSolid,-18,16,-25,C.smoke);

/* ================= warehouse B (plaster) ================= */
fill(mapSolid,8,2,-28,18,7,-21,C.plaster);
for(const [a,b] of [[8,-28],[18,-28],[8,-21],[18,-21]]) fill(mapSolid,a,2,b,a,7,b,C.timber);
fill(mapSolid,8,4,-21,18,4,-21,C.timber);
fill(mapSolid,12,2,-21,14,5,-21,C.door);
fill(mapSolid,9,5,-21,10,6,-21,C.glass);
fill(mapSolid,16,5,-21,17,6,-21,C.glass);
for(let i=0;i<=5;i++) fill(mapSolid,8+i,8+i,-29,18-i,8+i,-20,C.roofB);

/* ================= lighthouse ================= */
for(let y=2;y<=12;y++)
  fill(mapSolid,-9,y,-13,-7,y,-11, Math.floor((y-2)/3)%2===0? C.white : C.red);
for(let x=-9;x<=-7;x++)for(let z=-13;z<=-11;z++){
  if(x===-8&&z===-12) continue;
  put(mapSolid,x,13,z,C.dark);
}
put(mapGlow,-8,13,-12,C.lhGlow);
fill(mapSolid,-9,14,-13,-7,14,-11,C.dark);
put(mapSolid,-8,15,-12,C.dark);

/* ================= market stall ================= */
for(const [px,pz] of [[-7,-2],[-4,-2],[-7,1],[-4,1]]) fill(mapSolid,px,2,pz,px,3,pz,C.timber);
for(let x=-7;x<=-4;x++) fill(mapSolid,x,4,-2,x,4,1, x%2? C.flag : C.white);
fill(mapSolid,-6,2,-1,-5,3,0,C.crate);
put(mapSolid,-7,3,-1,0xc94f3d); put(mapSolid,-7,3,0,0xe0b23c); put(mapSolid,-4,3,0,0x7fae4e);

/* ================= cargo ================= */
fill(mapSolid,-8,2,3,-7,3,4,C.crate); put(mapSolid,-8,4,3,C.crateDark);
fill(mapSolid,20,2,-17,21,3,-16,C.crate);
for(const [bx,bz] of [[-13,-19],[-12,-19],[-14,-19],[10,-20]]) put(mapSolid,bx,2,bz,C.barrel);

/* ================= dock crane ================= */
fill(mapSolid,-5,2,-7,-5,6,-7,C.iron);
fill(mapSolid,-4,6,-7,0,6,-7,C.iron);
put(mapSolid,-4,5,-7,C.iron);
fill(mapSolid,-1,2,-8,0,3,-7,C.crate);

/* ================= lamps ================= */
function lamp(x,z){ fill(mapSolid,x,2,z,x,5,z,0x23262b); put(mapGlow,x,6,z,C.lampGlow); put(mapSolid,x,7,z,0x23262b); }
lamp(-9,-4); lamp(-9,2); lamp(-24,-15); lamp(10,-15);

/* ================= rowboat ================= */
fill(mapSolid,13,1,-12,15,1,-10,C.hullRed);
fill(mapSolid,12,2,-12,16,2,-10,C.hullDark);

/* ================= clouds & gulls ================= */
function cloud(cx,cy,cz,w,d){
  fill(mapCloud,cx,cy,cz,cx+w-1,cy,cz+d-1,C.cloud);
  fill(mapCloud,cx+1,cy+1,cz+1,cx+w-2,cy+1,cz+d-2,C.cloud2);
  if(w>7) fill(mapCloud,cx+2,cy+2,cz+1,cx+w-3,cy+2,cz+d-2,C.cloud);
}
cloud(-24,20,8,10,5); cloud(6,24,-22,8,4); cloud(22,19,16,9,5);
cloud(-34,23,-4,7,4); cloud(-2,27,26,6,3); cloud(34,22,-8,6,3);
function gull(x,y,z){ put(mapSolid,x,y,z,C.gull); put(mapSolid,x-1,y+1,z,C.gull); put(mapSolid,x+1,y+1,z,C.gull); }
gull(12,15,-6); gull(16,17,2); gull(-14,16,6); gull(2,19,-16);

/* sun (decorative, in the sky) */
fill(mapGlow,-47,68,30,-43,72,34,C.sunA);
fill(mapGlow,-46,69,31,-44,71,33,C.sunB);

/* ================= the sailing ship ================= */
const cx=4;
const S=(x,y,z,c)=>put(mapShip,x,y,z,c);
// keel + hull layers with gold stripe
fill(mapShip,cx-1,1,-9,cx+1,1,6,C.hullRed);
fill(mapShip,cx-2,2,-10,cx+2,2,7,C.hullDark);
for(let x=cx-2;x<=cx+2;x++){ S(x,2,-10,C.gold); S(x,2,7,C.gold); }
for(let z=-10;z<=7;z++){ S(cx-2,2,z,C.gold); S(cx+2,2,z,C.gold); }
fill(mapShip,cx-1,2,-11,cx+1,2,-11,C.hullDark);   // bow step
fill(mapShip,cx-1,2,8,cx+1,2,8,C.hullDark);       // stern step
fill(mapShip,cx-1,2,9,cx+1,2,9,C.hullDark);       // transom
// deck
fill(mapShip,cx-3,3,-11,cx+3,3,8,C.rim);
fill(mapShip,cx-2,3,-10,cx+2,3,7,C.deck);
fill(mapShip,cx-1,3,9,cx+1,3,9,C.rim);
S(cx,2,-12,C.hullDark); S(cx,3,-12,C.hullDark);   // prow tip
// gunwales + raised bow bulwark
for(let x=cx-3;x<=cx+3;x++){ S(x,4,-11,C.rim); S(x,4,8,C.rim); }
for(let z=-11;z<=8;z++){ S(cx-3,4,z,C.rim); S(cx+3,4,z,C.rim); }
for(let z=-11;z<=-9;z++){ S(cx-3,5,z,C.rim); S(cx+3,5,z,C.rim); }
for(let x=cx-2;x<=cx+2;x++) S(x,5,-11,C.rim);
// quarterdeck + railing
fill(mapShip,2,4,4,6,4,7,C.deck);
for(let x=2;x<=6;x++){ S(x,5,4,C.rim); S(x,5,7,C.rim); }
for(let z=4;z<=7;z++){ S(2,5,z,C.rim); S(6,5,z,C.rim); }
// hatch, stern lantern, bowsprit
fill(mapShip,3,4,-4,5,4,-2,C.yard);
S(cx,5,8,0x2b2b30); S(cx,6,8,0xffe08a);
S(cx,4,-13,C.mast); S(cx,4,-14,C.mast); S(cx,5,-15,C.mast); S(cx,5,-16,C.mast);
// masts, yards, sails
function mast(zb,y0,y1){ for(let y=y0;y<=y1;y++) S(cx,y,zb,C.mast); }
function sailRows(zb,rows){
  rows.forEach(([y,hw,b],i)=> fill(mapShip,cx-hw,y,zb-b,cx+hw,y,zb-b, i%2? C.sail2 : C.sail));
}
mast(-7,4,13); fill(mapShip,cx-2,12,-7,cx+2,12,-7,C.yard); fill(mapShip,cx-2,7,-7,cx+2,7,-7,C.yard);
sailRows(-7,[[11,2,1],[10,2,1],[9,2,0],[8,1,0]]);                       // fore
mast(-1,4,16); fill(mapShip,cx-4,15,-1,cx+4,15,-1,C.yard); fill(mapShip,cx-3,7,-1,cx+3,7,-1,C.yard);
sailRows(-1,[[14,3,0],[13,4,1],[12,4,1],[11,4,2],[10,4,2],[9,3,1],[8,3,1]]); // main
fill(mapShip,cx-1,11,-2,cx+1,11,0,C.yard);                              // crow's nest
mast(6,5,11); fill(mapShip,cx-2,10,6,cx+2,10,6,C.yard); fill(mapShip,cx-1,6,6,cx+1,6,6,C.yard);
sailRows(6,[[9,2,1],[8,2,1],[7,1,0]]);                                  // mizzen
// flag
S(cx,17,-1,C.mast);
S(cx,16,0,C.flag); S(cx,16,1,C.flag);
S(cx,17,0,C.flag); S(cx,17,1,0xf4efe2); S(cx,17,2,C.flag);
// jib (triangular headsail)
for(let z=-15;z<=-9;z++){
  const top=4+Math.round((z+16)*0.8), hw=z<=-13?0:1, col=(z%2)? C.sail : C.sail2;
  fill(mapShip,cx-hw,4,z,cx+hw,top,z,col);
}

/* ================= scene / camera / lights ================= */
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x8ecff2);
scene.fog=new THREE.Fog(0x8ecff2,130,340);

const camera=new THREE.PerspectiveCamera(50,innerWidth/innerHeight,0.1,600);
camera.position.set(29,21,37);

const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth,innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls=new OrbitControls(camera,renderer.domElement);
controls.target.set(0,5,-4);
controls.enableDamping=true; controls.dampingFactor=0.06;
controls.minDistance=10; controls.maxDistance=170;
controls.maxPolarAngle=Math.PI*0.495;

scene.add(new THREE.HemisphereLight(0xd8ecff,0x889096,0.95));
const sunLight=new THREE.DirectionalLight(0xfff1d6,1.8);
sunLight.position.set(-35,55,25);
sunLight.castShadow=true;
sunLight.shadow.mapSize.set(2048,2048);
Object.assign(sunLight.shadow.camera,{left:-75,right:75,top:75,bottom:-75,near:10,far:220});
sunLight.shadow.camera.updateProjectionMatrix();
sunLight.shadow.bias=-0.0004;
scene.add(sunLight, sunLight.target);

/* ================= meshes (instanced) ================= */
const matVox=new THREE.MeshLambertMaterial();
const matGlow=new THREE.MeshBasicMaterial();
function buildMesh(store,material,cast=true,receive=true){
  const mesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),material,store.size);
  const M=new THREE.Matrix4(), col=new THREE.Color(); let i=0;
  for(const v of store.values()){
    M.setPosition(v[0],v[1],v[2]);
    mesh.setMatrixAt(i,M); mesh.setColorAt(i,col.setHex(v[3])); i++;
  }
  mesh.castShadow=cast; mesh.receiveShadow=receive;
  return mesh;
}
scene.add(buildMesh(mapWater,matVox,false,true));
scene.add(buildMesh(mapSolid,matVox));
scene.add(buildMesh(mapGlow,matGlow,false,false));
const cloudGroup=new THREE.Group(); cloudGroup.add(buildMesh(mapCloud,matVox,false,false));
scene.add(cloudGroup);
const shipGroup=new THREE.Group(); shipGroup.add(buildMesh(mapShip,matVox));
scene.add(shipGroup);

/* ================= ropes ================= */
const ropes=[], SEGS=10;
const ropeTan=new THREE.LineBasicMaterial({color:0xcbb98e});
const ropeDark=new THREE.LineBasicMaterial({color:0x4a4234});
function addRope(a,b,sag,mat){
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(SEGS*3),3));
  const line=new THREE.Line(g,mat); line.frustumCulled=false; scene.add(line);
  ropes.push({a,b,sag,line});
}
addRope({ship:1,x:1,y:4,z:-10},{x:-3,y:2.5,z:-11},0.8,ropeTan);   // bow mooring
addRope({ship:1,x:1,y:4,z:7},  {x:-3,y:2.5,z:6},  0.8,ropeTan);   // stern mooring
addRope({x:14,y:2.4,z:-12},    {x:16,y:2.5,z:-14},0.5,ropeTan);   // rowboat
addRope({x:0,y:6,z:-7},        {x:-0.5,y:3.7,z:-7.5},0.06,ropeDark); // crane hook
addRope({ship:1,x:4,y:5.2,z:-16},{ship:1,x:4,y:3.4,z:-9},0.2,ropeDark); // forestay
addRope({ship:1,x:4,y:16,z:-1},  {ship:1,x:4,y:4.4,z:8},  0.35,ropeDark); // backstay
const _pa=new THREE.Vector3(),_pb=new THREE.Vector3(),_p=new THREE.Vector3();
function updateRopes(){
  for(const r of ropes){
    _pa.set(r.a.x,r.a.y,r.a.z); if(r.a.ship) shipGroup.localToWorld(_pa);
    _pb.set(r.b.x,r.b.y,r.b.z); if(r.b.ship) shipGroup.localToWorld(_pb);
    const arr=r.line.geometry.attributes.position.array;
    for(let i=0;i<SEGS;i++){
      const t=i/(SEGS-1);
      _p.lerpVectors(_pa,_pb,t);
      _p.y-=r.sag*Math.sin(Math.PI*t);
      arr[i*3]=_p.x; arr[i*3+1]=_p.y; arr[i*3+2]=_p.z;
    }
    r.line.geometry.attributes.position.needsUpdate=true;
  }
}

/* ================= animate ================= */
const clock=new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime();
  shipGroup.position.y=-0.06-0.06*Math.sin(t*1.1);      // gentle bobbing
  shipGroup.rotation.z=0.010*Math.sin(t*0.8);
  shipGroup.rotation.x=0.006*Math.sin(t*0.6+1.7);
  cloudGroup.position.x=Math.sin(t*0.05)*4;             // slow cloud drift
  shipGroup.updateMatrixWorld();
  updateRopes();
  controls.update();
  renderer.render(scene,camera);
  window.__voxelReady=true;
}
animate();

addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene**

- **The ship**: three-masted voxel sailing ship with curved bowsprit, jib sail, bulging square sails, crows' nest, quarterdeck, gold waterline stripe, stern lantern, and a flag — moored alongside the pier with sagging mooring ropes, gently bobbing on the water.
- **The harbor**: stone quay with two warehouses (brick + plaster/Tudor), a wooden pier with pilings and bollards, a red-and-white lighthouse, a dock crane lowering a crate, a striped market stall, crates, barrels, lamp posts, and a little rowboat.
- **Atmosphere**: textured water, drifting voxel clouds, gulls, sun, fog, and real-time shadows.

**Technical notes**

- ~14,000 voxels rendered as 5 `InstancedMesh` objects (4 draw calls), so it runs smoothly.
- Mouse controls via `OrbitControls` (left-drag orbit, wheel zoom, right-drag pan).
- The only external dependency is Three.js from the jsDelivr CDN, so you'll need an internet connection the first time you open it.