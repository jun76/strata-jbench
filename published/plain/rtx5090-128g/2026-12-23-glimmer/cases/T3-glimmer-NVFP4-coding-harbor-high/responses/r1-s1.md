Here is a complete, single-file voxel harbor scene. Paste it into one HTML file and open it in Chrome — drag to orbit, scroll to zoom.```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;overflow:hidden;background:#87CEEB;
    font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;color:#fff}
  #scene-container{position:fixed;inset:0}
  canvas{display:block}
  .glass{background:rgba(10,25,40,.58);border:1px solid rgba(255,255,255,.18);
    backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);
    box-shadow:0 10px 30px rgba(0,0,0,.28);border-radius:16px}
  .panel{position:fixed;top:18px;left:18px;padding:16px 18px;max-width:360px;pointer-events:none;z-index:5}
  .badge{display:inline-block;font-size:11px;letter-spacing:.14em;font-weight:700;
    padding:5px 9px;border-radius:999px;background:#FFC94D;color:#17324A;margin-bottom:10px}
  h1{margin:0 0 6px;font-size:26px;line-height:1.1;letter-spacing:-.02em}
  p{margin:0;font-size:14px;line-height:1.45;color:rgba(255,255,255,.85)}
  .meta{margin-top:12px;font-size:12px;color:rgba(255,255,255,.75)}
  .toolbar{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);
    display:flex;gap:8px;flex-wrap:wrap;justify-content:center;padding:8px;z-index:5}
  button{border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.10);
    color:#fff;padding:10px 14px;border-radius:999px;font-weight:650;cursor:pointer;
    transition:all .15s ease;font-size:13px}
  button:hover{background:rgba(255,255,255,.24);transform:translateY(-1px)}
  button.active{background:#FFC94D;color:#17324A;border-color:#FFC94D}
  .hint{position:fixed;right:18px;bottom:18px;padding:10px 12px;font-size:12px;
    color:rgba(255,255,255,.9);z-index:5;pointer-events:none}
  .hint b{color:#FFC94D}
  @media(max-width:640px){
    .panel{max-width:calc(100vw - 36px);padding:13px 15px}
    h1{font-size:21px}
    .hint{display:none}
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="scene-container"></div>

<div class="panel glass">
  <span class="badge">VOXEL ART • THREE.JS</span>
  <h1>A sailing ship<br>calling at a harbor</h1>
  <p>Three masts, full sails and a busy stone harbor — lighthouse, docks, cottages, cranes and animated water.</p>
  <div class="meta"><span id="voxel-count">Building voxels…</span> &nbsp;•&nbsp; Drag to orbit • Scroll to zoom</div>
</div>

<div class="toolbar glass">
  <button class="view-btn active" data-view="overview">Overview</button>
  <button class="view-btn" data-view="ship">Ship</button>
  <button class="view-btn" data-view="harbor">Harbor</button>
  <button class="view-btn" data-view="lighthouse">Lighthouse</button>
  <button id="rotateBtn" class="active">Auto-rotate</button>
</div>

<div class="hint glass">Drag <b>orbit</b> &nbsp;•&nbsp; Right-drag <b>pan</b> &nbsp;•&nbsp; Scroll <b>zoom</b> &nbsp;•&nbsp; Keys <b>1–4</b> views</div>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- helpers ---------- */
function put(map,x,y,z,c){ map.set(x+','+y+','+z,{x,y,z,c}); }
function box(map,x1,y1,z1,x2,y2,z2,c){
  for(let x=x1;x<=x2;x++) for(let y=y1;y<=y2;y++) for(let z=z1;z<=z2;z++) put(map,x,y,z,c);
}
function rand2(x,z){ const s=Math.sin(x*127.1+z*311.7)*43758.5453; return s-Math.floor(s); }

const S=new Map();   // static harbor / land
const SH=new Map();  // ship (animated separately)
const W=new Map();   // animated water
const G=new Map();   // glowing windows / lamps
const CL=new Map();  // clouds

/* ---------- scene ---------- */
const container=document.getElementById('scene-container');
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x87CEEB);
scene.fog=new THREE.Fog(0x87CEEB,80,150);

const camera=new THREE.PerspectiveCamera(45,innerWidth/innerHeight,0.1,220);
camera.position.set(30,21,34);

const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth,innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.08;
renderer.outputColorSpace=THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

const controls=new OrbitControls(camera,renderer.domElement);
controls.target.set(0,4,2);
controls.enableDamping=true;
controls.dampingFactor=0.06;
controls.minDistance=8;
controls.maxDistance=90;
controls.maxPolarAngle=Math.PI*0.49;
controls.autoRotate=true;
controls.autoRotateSpeed=0.7;

scene.add(new THREE.HemisphereLight(0xCDEFFF,0x8A6B4A,0.95));
const sun=new THREE.DirectionalLight(0xFFF1C4,2.2);
sun.position.set(25,35,20);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-42; sun.shadow.camera.right=42;
sun.shadow.camera.top=42;  sun.shadow.camera.bottom=-42;
sun.shadow.camera.far=110; sun.shadow.bias=-0.0005;
scene.add(sun);

/* ---------- land & beach ---------- */
for(let x=-32;x<=32;x++) for(let z=-28;z<=-5;z++){
  put(S,x,0,z,0x7A5C3E);
  let top;
  if(z>=-11){ top=((x+z)%2===0)?0xA9B2B8:0x9AA5AC; if(rand2(x,z)>0.92) top=0x8F9AA1; }
  else{ top=rand2(x,z)>0.5?0x62B04D:0x56A344; if(rand2(x+10,z)>0.92) top=0x7EC86B; }
  put(S,x,1,z,top);
}
for(let x=-32;x<=32;x++){ put(S,x,0,-4,0xB89B5E); put(S,x,1,-4,0xE9D48F); }

/* ---------- piers ---------- */
function pier(x1,x2,z1,z2){
  for(let x=x1;x<=x2;x++) for(let z=z1;z<=z2;z++)
    put(S,x,1,z,((x+z)%2===0)?0x9C6B3A:0x8A5E33);
  // rails on outer edges
  for(let z=z1+1;z<=z2;z++){ put(S,x1,2,z,0x6B4423); put(S,x2,2,z,0x6B4423); }
  // posts down into the water
  for(let x=x1;x<=x2;x+=2) for(let z=z1+1;z<=z2;z+=2) put(S,x,0,z,0x4A2E18);
}
pier(-14,-9,-4,8);    // main pier
pier(12,15,-4,2);     // small pier

/* ---------- water ---------- */
const blues=[0x1E86C8,0x227FB8,0x2A9AD6,0x1B74AD];
for(let x=-32;x<=32;x++) for(let z=-3;z<=32;z++){
  if(x>=-14&&x<=-9&&z<=8) continue;   // under main pier
  if(x>=12&&x<=15&&z<=2) continue;    // under small pier
  put(W,x,0,z, rand2(x,z)>0.96 ? 0xEAF6FF : blues[Math.floor(rand2(x+3,z)*4)]);
}

/* ---------- builders ---------- */
function house(cx,cz,w,d,h,wall,roofC){
  const x1=cx-Math.floor(w/2), x2=x1+w-1;
  const z1=cz-Math.floor(d/2), z2=z1+d-1;
  for(let x=x1;x<=x2;x++) for(let z=z1;z<=z2;z++) for(let y=2;y<=1+h;y++)
    put(S,x,y,z, y===2?0x8A8F94:wall);
  // stepped roof
  let rx1=x1,rx2=x2,rz1=z1,rz2=z2;
  for(let level=0;level<6;level++){
    if(rx1>rx2||rz1>rz2) break;
    for(let x=rx1;x<=rx2;x++) for(let z=rz1;z<=rz2;z++) put(S,x,2+h+level,z,roofC);
    rx1++;rx2--;rz1++;rz2--;
  }
  // door + windows (windows glow)
  put(S,cx,2,z2,0x4A2E18); put(S,cx,3,z2,0x4A2E18);
  put(G,cx-1,3,z2,0xFFD94D); put(G,cx+1,3,z2,0xFFD94D);
  if(h>3){ put(G,cx-1,1+h,z2,0xFFD94D); put(G,cx+1,1+h,z2,0xFFD94D); }
  put(G,x1,3,cz,0xFFD94D); put(G,x2,3,cz,0xFFD94D);
  // chimney
  for(let y=2+h;y<=4+h;y++) put(S,x1+1,y,z1,0x9B3A2E);
  put(S,x1+1,5+h,z1,0x5A2E28);
}
function tree(x,z){
  put(S,x,2,z,0x6B4423); put(S,x,3,z,0x6B4423);
  const greens=[0x3E8E3A,0x4FA64A,0x357A32];
  for(let dx=-1;dx<=1;dx++) for(let dz=-1;dz<=1;dz++){
    put(S,x+dx,4,z+dz,greens[Math.floor(rand2(x+dx,z+dz)*3)]);
    put(S,x+dx,5,z+dz,greens[Math.floor(rand2(x+dx+9,z+dz)*3)]);
  }
  put(S,x,6,z,0x4FA64A); put(S,x+1,6,z,0x3E8E3A);
  put(S,x,7,z,0x62C45A);
}
function lamp(x,z){
  for(let y=2;y<=4;y++) put(S,x,y,z,0x2B2B2B);
  put(G,x,5,z,0xFFD94D);
}
function crate(x,z){
  for(let dx=0;dx<2;dx++) for(let dz=0;dz<2;dz++) for(let dy=0;dy<2;dy++)
    put(S,x+dx,2+dy,z+dz, dy===1?0xC09A5A:0xA67C44);
}
function barrel(x,z){
  const off=[[0,0],[1,0],[-1,0],[0,1],[0,-1]];
  for(let dy=0;dy<2;dy++) for(const [dx,dz] of off)
    put(S,x+dx,2+dy,z+dz, dy===0?0x8B5A2B:0x9C6B35);
}
function stall(x,z){
  box(S,x-1,2,z-1,x+1,2,z+1,0xA67C44);
  for(let y=3;y<=3;y++) for(const dx of [-1,0,1]) put(S,x+dx,y,z-1,0x6B4423), put(S,x+dx,y,z+1,0x6B4423);
  for(let dx=-2;dx<=2;dx++) for(let dz=-1;dz<=1;dz++)
    put(S,x+dx,4,z+dz, (dx+dz)%2===0?0xC0392B:0xF2EFE6);
}
function crane(x,z){ // on main pier
  for(let y=2;y<=8;y++) put(S,x,y,z,0x7A4E26);
  for(let ax=x;ax<=x+6;ax++) put(S,ax,8,z,0x8B5E2E);
  for(let i=0;i<=6;i++) put(S,x+Math.round(i*3/6),2+i,z,0x6B4423);
  put(S,x+5,7,z,0x222222); put(S,x+5,6,z,0x222222);
  put(S,x+5,5,z,0xC09A5A); put(S,x+5,5,z+1,0xC09A5A); put(S,x+5,5,z-1,0xC09A5A);
}
function flagPole(x,z,color){
  for(let y=2;y<=6;y++) put(S,x,y,z,0x2B2B2B);
  put(S,x+1,6,z,color); put(S,x+2,6,z,color); put(S,x+1,5,z,color);
}

/* ---------- harbor population ---------- */
house(-22,-20,6,5,3,0xF2E8D5,0xC0392B);
house(-12,-21,5,5,4,0xE8DCC0,0x2E5A8A);
house(  2,-20,6,5,3,0xF6E3C5,0xD97706);
house( 12,-21,5,5,4,0xE6D9E8,0x3A7D44);
house(-27,-13,6,4,3,0xC9BBA8,0x7A4A2B);

tree(-18,-12); tree(-6,-13); tree(8,-12); tree(-27,-8); tree(17,-9); tree(24,-19);
lamp(-8,-6); lamp(0,-6); lamp(8,-6); lamp(-9,0); lamp(12,-2);
crate(-13,5); crate(-11,7); crate(3,-7); crate(14,-7);
barrel(-12,3); barrel(-10,6); barrel(13,1); barrel(-6,-7); barrel(5,-7);
stall(-4,-8); stall(6,-8);
crane(-11,-2);
flagPole(-20,-8,0xC0392B); flagPole(16,-8,0x2E5A8A);
put(S,10,1,14,0xD64545); put(S,-20,1,10,0x2E5A8A); put(S,14,1,20,0xD64545);

/* lighthouse */
(function lighthouse(){
  const cx=20, cz=-14;
  for(let y=2;y<=4;y++) box(S,cx-1,y,cz-1,cx+1,y,cz+1, y%2===0?0xD64545:0xF2EFE6);
  for(let y=5;y<=9;y++) box(S,cx-1,y,cz-1,cx+1,y,cz+1, y%2===0?0xF2EFE6:0xD64545);
  for(let y=10;y<=12;y++) box(S,cx,y,cz,cx+1,y,cz+1, y%2===0?0xF2EFE6:0xD64545);
  box(G,cx,13,cz,cx+1,13,cz+1,0xFFE27A);          // lamp room
  put(S,cx,14,cz,0xC0392B); put(S,cx+1,14,cz,0xC0392B);
  put(S,cx,14,cz+1,0xC0392B); put(S,cx+1,14,cz+1,0xC0392B);
  put(S,cx,15,cz,0xD9A441);
  put(S,cx,2,cz+1,0x4A2E18); put(S,cx,3,cz+1,0x4A2E18);
})();

/* clouds */
function cloud(cx,cy,cz){
  for(let dx=-3;dx<=3;dx++) for(let dz=-1;dz<=1;dz++){
    if(Math.abs(dx)===3&&Math.abs(dz)===1) continue;
    put(CL,cx+dx,cy,cz+dz,0xFFFFFF);
  }
  for(let dx=-2;dx<=2;dx++) for(let dz=-1;dz<=1;dz++) put(CL,cx+dx,cy+1,cz+dz,0xF7FAFF);
}
cloud(-15,27,-10); cloud(5,29,5); cloud(18,27,-5); cloud(-5,28,18); cloud(10,30,-18);

/* ---------- the ship ---------- */
const halfW={2:0,3:1,4:1,5:2,6:2,7:3,8:3,9:3,10:3,11:3,12:3,13:3,14:3,15:3,16:2,17:2,18:2};
for(let z=2;z<=18;z++){
  const hw=halfW[z];
  if(hw>=1) for(let x=-hw+1;x<=hw-1;x++) put(SH,x,1,z,0x3E2716); else put(SH,0,1,z,0x3E2716);
  for(let x=-hw;x<=hw;x++){ put(SH,x,2,z,0x8A3B2A); put(SH,x,3,z,0x5D3A1E); put(SH,x,4,z,0x4A2E18); }
  if(hw>0){ put(SH,-hw,4,z,0xD9A441); put(SH,hw,4,z,0xD9A441); }
  for(let x=-hw;x<=hw;x++) put(SH,x,5,z, ((x+z)%2===0)?0xD9B07A:0xC69A5E);
  if(hw>0){ put(SH,-hw,6,z,0x3E2716); put(SH,hw,6,z,0x3E2716); } else put(SH,0,6,z,0xD9A441);
}
/* stern castle */
for(let x=-2;x<=2;x++) for(let z=16;z<=18;z++){ put(SH,x,6,z,0xEDE6D6); put(SH,x,7,z,0xF2EFE6); put(SH,x,8,z,0xD9A441); }
put(SH,-1,7,16,0xFFD94D); put(SH,1,7,16,0xFFD94D);
for(let x=-1;x<=1;x++) for(let z=17;z<=18;z++) put(SH,x,9,z,0x8A3B2A);
put(SH,0,10,17,0xD9A441);
/* bowsprit */
put(SH,0,6,1,0x4A2E18); put(SH,0,7,0,0x4A2E18); put(SH,0,8,-1,0x4A2E18); put(SH,0,9,-2,0x4A2E18); put(SH,0,9,-3,0xD9A441);
/* masts */
for(let y=6;y<=19;y++) put(SH,0,y,5,0x4A2E18);
for(let y=6;y<=21;y++) put(SH,0,y,11,0x4A2E18);
for(let y=8;y<=18;y++) put(SH,0,y,17,0x4A2E18);

function yard(z,y,half){ for(let x=-half;x<=half;x++) put(SH,x,y,z,0x4A2E18); }
function sail(z,topY,bottomY,maxHalf){
  for(let y=bottomY;y<=topY;y++){
    let half=maxHalf - (y<=bottomY+1?1:0);
    for(let x=-half;x<=half;x++){
      if(x===0) continue;
      put(SH,x,y,z, Math.abs(x)===half?0xDCCFA6:(y%2===0?0xFFFDF0:0xEFE8C9));
    }
  }
}
// fore
yard(5,17,4); sail(5,16,13,4); yard(5,12,3); sail(5,11,9,3); yard(5,8,2);
// main
yard(11,19,5); sail(11,18,15,5); yard(11,14,4); sail(11,13,10,4); yard(11,9,3);
// mizzen
yard(17,16,3); sail(17,15,12,3); yard(17,11,2); sail(17,10,8,2); yard(17,8,2);
// flags
put(SH,1,19,5,0xC0392B); put(SH,2,19,5,0xC0392B); put(SH,3,19,5,0xC0392B); put(SH,2,18,5,0xC0392B);
put(SH,1,21,11,0x2E5A8A); put(SH,2,21,11,0x2E5A8A); put(SH,3,21,11,0x2E5A8A);
put(SH,1,18,17,0xFFC94D); put(SH,2,18,17,0xFFC94D);
/* deck details: cannons, cargo, anchor */
for(const z of [7,9,11,13]) for(const s of [-1,1]){ put(SH,s*3,6,z,0x222222); put(SH,s*4,6,z,0x111111); }
put(SH,1,6,8,0x8B5A2B); put(SH,2,6,8,0x9C6B35); put(SH,-1,6,14,0xC09A5A); put(SH,0,6,14,0xC09A5A); put(SH,-1,6,15,0xC09A5A);
put(SH,2,2,3,0x7A7A7A); put(SH,2,3,3,0x7A7A7A); put(SH,1,4,3,0x7A7A7A); put(SH,2,4,3,0x7A7A7A); put(SH,3,4,3,0x7A7A7A);

/* ---------- instanced meshes ---------- */
function makeMesh(map,material,cast=true){
  const arr=[...map.values()];
  const mesh=new THREE.InstancedMesh(new THREE.BoxGeometry(0.96,0.96,0.96),material,arr.length);
  const d=new THREE.Object3D();
  arr.forEach((v,i)=>{ d.position.set(v.x,v.y,v.z); d.updateMatrix(); mesh.setMatrixAt(i,d.matrix); mesh.setColorAt(i,new THREE.Color(v.c)); });
  mesh.instanceMatrix.needsUpdate=true; if(mesh.instanceColor) mesh.instanceColor.needsUpdate=true;
  mesh.castShadow=cast; mesh.receiveShadow=cast;
  return mesh;
}
const staticMesh=makeMesh(S,new THREE.MeshStandardMaterial({roughness:0.82,metalness:0.04}));
scene.add(staticMesh);
const glowMesh=makeMesh(G,new THREE.MeshBasicMaterial({}),false);
scene.add(glowMesh);

const shipGroup=new THREE.Group(); scene.add(shipGroup);
shipGroup.add(makeMesh(SH,new THREE.MeshStandardMaterial({roughness:0.8,metalness:0.04})));

/* rigging */
const rigPts=[];
function rig(a,b){ rigPts.push(...a,...b); }
rig([0,19,5],[0,9,-2]); rig([0,19,5],[0,9,18]); rig([0,19,5],[0,21,11]);
rig([0,21,11],[0,9,-2]); rig([0,21,11],[0,9,18]); rig([0,21,11],[0,18,17]);
rig([-4,17,5],[0,9,-2]); rig([4,17,5],[0,9,-2]); rig([-5,19,11],[0,9,-2]); rig([5,19,11],[0,9,18]);
rig([-3,12,5],[0,6,18]); rig([3,12,5],[0,6,18]);
const rigGeo=new THREE.BufferGeometry();
rigGeo.setAttribute('position',new THREE.Float32BufferAttribute(rigPts,3));
shipGroup.add(new THREE.LineSegments(rigGeo,new THREE.LineBasicMaterial({color:0x1A1A1A,transparent:true,opacity:0.65})));

/* water (animated) */
const waterArr=[...W.values()];
const waterMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(0.96,0.96,0.96),
  new THREE.MeshStandardMaterial({roughness:0.45,metalness:0.1}),waterArr.length);
waterArr.forEach((v,i)=>{ waterMesh.setColorAt(i,new THREE.Color(v.c)); });
if(waterMesh.instanceColor) waterMesh.instanceColor.needsUpdate=true;
scene.add(waterMesh);

/* clouds (drift) */
const cloudGroup=new THREE.Group(); scene.add(cloudGroup);
cloudGroup.add(makeMesh(CL,new THREE.MeshStandardMaterial({roughness:1}),false));

/* lighthouse light + beam */
const lampLight=new THREE.PointLight(0xFFE27A,18,22,1.6); lampLight.position.set(20,13.5,-14); scene.add(lampLight);
const beamGroup=new THREE.Group(); beamGroup.position.set(20,13.5,-14); scene.add(beamGroup);
const beam=new THREE.Mesh(new THREE.ConeGeometry(2.2,12,20,1,true),
  new THREE.MeshBasicMaterial({color:0xFFE9A0,transparent:true,opacity:0.14,side:THREE.DoubleSide,depthWrite:false}));
beam.rotation.x=-Math.PI/2; beam.position.set(0,0,6); beamGroup.add(beam);

/* seagulls */
const gulls=[];
function makeGull(radius,height,speed,phase){
  const g=new THREE.Group();
  const white=new THREE.MeshStandardMaterial({color:0xFFFFFF,roughness:0.8});
  g.add(new THREE.Mesh(new THREE.BoxGeometry(0.7,0.25,0.35),white));
  const head=new THREE.Mesh(new THREE.BoxGeometry(0.3,0.25,0.3),white); head.position.set(0.5,0.1,0); g.add(head);
  const wlGeo=new THREE.BoxGeometry(1.4,0.08,0.35); wlGeo.translate(-0.7,0,0);
  const wrGeo=new THREE.BoxGeometry(1.4,0.08,0.35); wrGeo.translate(0.7,0,0);
  const wl=new THREE.Mesh(wlGeo,white), wr=new THREE.Mesh(wrGeo,white);
  g.add(wl,wr); scene.add(g); gulls.push({g,wl,wr,radius,height,speed,phase});
}
makeGull(15,17,0.22,0); makeGull(19,19,0.17,2.1); makeGull(12,15,0.28,4.2);

document.getElementById('voxel-count').textContent =
  (S.size+SH.size+W.size+G.size+CL.size).toLocaleString()+' voxels';

/* ---------- views & UI ---------- */
const views={
  overview:{pos:[30,21,34], tgt:[0,4,2]},
  ship:{pos:[13,9,22], tgt:[0,7,11]},
  harbor:{pos:[16,9,16], tgt:[-4,3,-14]},
  lighthouse:{pos:[30,11,0], tgt:[20,8,-14]}
};
function goTo(name){
  camera.position.set(...views[name].pos);
  controls.target.set(...views[name].tgt);
  document.querySelectorAll('.view-btn').forEach(b=>b.classList.toggle('active',b.dataset.view===name));
}
document.querySelectorAll('.view-btn').forEach(b=>b.addEventListener('click',()=>goTo(b.dataset.view)));
const rotateBtn=document.getElementById('rotateBtn');
rotateBtn.addEventListener('click',()=>{
  controls.autoRotate=!controls.autoRotate;
  rotateBtn.classList.toggle('active',controls.autoRotate);
});
addEventListener('keydown',e=>{
  const map={'1':'overview','2':'ship','3':'harbor','4':'lighthouse'};
  if(map[e.key]) goTo(map[e.key]);
});

/* ---------- animate ---------- */
const clock=new THREE.Clock();
const d2=new THREE.Object3D();
function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime();
  // water bobbing
  waterArr.forEach((v,i)=>{
    d2.position.set(v.x, Math.sin(t*1.4+v.x*0.45+v.z*0.35)*0.12 + Math.cos(t*0.9+v.z*0.2)*0.05, v.z);
    d2.updateMatrix(); waterMesh.setMatrixAt(i,d2.matrix);
  });
  waterMesh.instanceMatrix.needsUpdate=true;
  // ship gently rides the waves
  shipGroup.position.y=Math.sin(t*0.9)*0.07;
  shipGroup.rotation.z=Math.sin(t*0.7)*0.012;
  shipGroup.rotation.x=Math.cos(t*0.6)*0.008;
  cloudGroup.position.x=Math.sin(t*0.05)*3;
  cloudGroup.position.z=Math.cos(t*0.04)*1.5;
  beamGroup.rotation.y=t*0.45;
  lampLight.intensity=16+Math.sin(t*2.2)*3;
  for(const gu of gulls){
    const a=t*gu.speed+gu.phase;
    gu.g.position.set(Math.cos(a)*gu.radius, gu.height+Math.sin(t*1.2+gu.phase)*0.5, Math.sin(a)*gu.radius);
    gu.g.rotation.y=-a;
    const flap=Math.sin(t*8+gu.phase)*0.5;
    gu.wl.rotation.z=flap; gu.wr.rotation.z=-flap;
  }
  controls.update();
  renderer.render(scene,camera);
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

