Here's a complete single-file voxel scene — a tall ship moored at a stone quay, with a wooden pier, lighthouse, warehouses, gulls, smoke, animated water, and orbit controls. Save as `harbor.html` and double-click it (needs internet once, for the three.js CDN).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ecdee}
  canvas{display:block}
  #hud{position:fixed;left:14px;bottom:14px;z-index:5;color:#fff;
       font:13px/1.5 system-ui,Segoe UI,sans-serif;background:rgba(10,30,50,.45);
       padding:9px 13px;border-radius:10px;user-select:none;pointer-events:none;
       text-shadow:0 1px 2px rgba(0,0,0,.4)}
  #hud b{font-size:14px}
</style>
</head>
<body>
<div id="hud"><b>⚓ A sailing ship calling at a harbor</b><br>
drag&nbsp;=&nbsp;orbit &nbsp;·&nbsp; wheel&nbsp;=&nbsp;zoom &nbsp;·&nbsp; right-drag&nbsp;=&nbsp;pan<br>
<small>(loads three.js from CDN — needs internet)</small></div>

<script type="importmap">
{ "imports": {
  "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
  "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
}}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ============ renderer / scene / camera / controls ============ */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const SKY = 0x8ecdee;
scene.background = new THREE.Color(SKY);
scene.fog = new THREE.Fog(SKY, 70, 170);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 500);
camera.position.set(24, 14, 30);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 3);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 8;
controls.maxDistance = 110;
controls.maxPolarAngle = 1.52;
controls.autoRotate = true;              // gentle spin until you grab it
controls.autoRotateSpeed = 0.5;
addEventListener('pointerdown', () => controls.autoRotate = false, { once:true });
addEventListener('wheel',       () => controls.autoRotate = false, { once:true });

/* ============ lights + sun disc ============ */
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3a5a66, 0.8));
const sun = new THREE.DirectionalLight(0xfff1d6, 2.4);
sun.position.set(38, 46, 18);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left:-48, right:48, top:48, bottom:-48, near:5, far:160 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.05;
scene.add(sun);

const sunDisc = new THREE.Mesh(new THREE.SphereGeometry(5.5, 20, 20),
                               new THREE.MeshBasicMaterial({ color:0xfff3c4, fog:false }));
sunDisc.position.set(88, 106, 42);
scene.add(sunDisc);

/* ============ voxel helpers ============ */
const vox = [];                                    // all static voxels → one instanced mesh
const _c = new THREE.Color();
function V(x,y,z,color,sx=1,sy=1,sz=1,j=0){ vox.push({x,y,z,c:color,sx,sy,sz,j}); }
function rect(x0,x1,z0,z1,y,c,j=0.05){
  for(let x=x0;x<=x1;x++) for(let z=z0;z<=z1;z++) V(x,y,z,c,1,1,1,j);
}
function walls(x0,x1,z0,z1,y0,y1,c){
  for(let y=y0;y<=y1;y++){
    for(let x=x0;x<=x1;x++){ V(x,y,z0,c,1,1,1,.05); V(x,y,z1,c,1,1,1,.05); }
    for(let z=z0+1;z<=z1-1;z++){ V(x0,y,z,c,1,1,1,.05); V(x1,y,z,c,1,1,1,.05); }
  }
}
function addBox(parent,x,y,z,w,h,d,color,opts={}){
  const m = new THREE.Mesh(new THREE.BoxGeometry(w,h,d),
    opts.basic ? new THREE.MeshBasicMaterial({color}) : new THREE.MeshLambertMaterial({color}));
  m.position.set(x,y,z);
  m.castShadow = opts.cast !== false;
  parent.add(m);
  return m;
}
function buildInstanced(list,{cast=true,receive=true,parent=scene}={}){
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),
                                       new THREE.MeshLambertMaterial(), list.length);
  const M=new THREE.Matrix4(), P=new THREE.Vector3(), Q=new THREE.Quaternion(),
        S=new THREE.Vector3(), hsl={h:0,s:0,l:0};
  list.forEach((v,i)=>{
    M.compose(P.set(v.x,v.y,v.z), Q, S.set(v.sx,v.sy,v.sz));
    mesh.setMatrixAt(i,M);
    _c.set(v.c);
    if(v.j){ _c.getHSL(hsl); _c.setHSL(hsl.h,hsl.s,THREE.MathUtils.clamp(hsl.l+(Math.random()-.5)*v.j,0,1)); }
    mesh.setColorAt(i,_c);
  });
  mesh.castShadow=cast; mesh.receiveShadow=receive; mesh.frustumCulled=false;
  mesh.instanceMatrix.needsUpdate=true;
  if(mesh.instanceColor) mesh.instanceColor.needsUpdate=true;
  parent.add(mesh);
  return mesh;
}

/* ============ animated water ============ */
const waterCells=[];
for(let x=-43;x<=43;x+=2)
  for(let z=-43;z<=43;z+=2){
    if(x<=-14) continue;                           // under the quay
    waterCells.push({x,z,ph:x*0.55+z*0.75+Math.random()*2});
  }
const water = new THREE.InstancedMesh(new THREE.BoxGeometry(2,0.5,2),
  new THREE.MeshPhongMaterial({shininess:90,specular:0x6699aa}), waterCells.length);
water.receiveShadow=true; water.frustumCulled=false;
scene.add(water);
{
  const deep=new THREE.Color(0x14506e), shallow=new THREE.Color(0x2f89a8), cc=new THREE.Color();
  waterCells.forEach((wv,i)=>{
    const d=THREE.MathUtils.clamp((wv.x+14)/55,0,1);
    cc.copy(shallow).lerp(deep,d);
    cc.offsetHSL(0,0,(Math.random()-.5)*0.05);
    water.setColorAt(i,cc);
  });
  water.instanceColor.needsUpdate=true;
}
const _WM=new THREE.Matrix4(), _WP=new THREE.Vector3(), _WQ=new THREE.Quaternion(),
      _WS=new THREE.Vector3(1,1,1);
function updateWater(t){
  waterCells.forEach((wv,i)=>{
    const y=-0.25+Math.sin(t*1.35+wv.ph)*0.13;
    water.setMatrixAt(i,_WM.compose(_WP.set(wv.x,y,wv.z),_WQ,_WS));
  });
  water.instanceMatrix.needsUpdate=true;
}
const seabed=new THREE.Mesh(new THREE.BoxGeometry(260,1,260),
                            new THREE.MeshLambertMaterial({color:0x0e3a52}));
seabed.position.y=-1.4;
scene.add(seabed);

/* ============ quay & ground ============ */
for(let x=-34;x<=-13;x++)
  for(let z=-34;z<=34;z++){
    V(x,0,z,0x77808a,1,1,1,0.07);                  // stone quay wall
    V(x,1,z,0xa7a290,1,1,1,0.06);                  // cobbled ground
  }

/* ============ houses & hut ============ */
// warehouse
walls(-30,-24,-4,2,2,5,0xe3d3b5);
rect(-30,-24,-5,3,6,0xb5543b);
rect(-28,-26,-5,3,7,0xb5543b);
rect(-27,-27,-5,3,8,0xa34a36);
V(-27,9,0.5,0x8f8578,0.8,1.4,0.8,0.04);            // chimney
addBox(scene,-23.44,2.7,-1,0.14,1.5,1.1,0x4c3a28); // door
addBox(scene,-23.44,3.9, 0.8,0.12,0.9,0.9,0xcfeaff,{cast:false});
addBox(scene,-23.44,3.9,-2.9,0.12,0.9,0.9,0xcfeaff,{cast:false});
addBox(scene,-27,3.9,-4.44,0.9,0.9,0.12,0xcfeaff,{cast:false});
// pale-blue house
walls(-30,-26,7,12,2,5,0xdbe4ec);
rect(-31,-25, 6,13,6,0x708090);
rect(-31,-25, 7,12,7,0x708090);
rect(-31,-25, 8,11,8,0x708090);
rect(-31,-25, 9,10,9,0x64748a);
addBox(scene,-25.44,2.7, 9.5,0.14,1.5,1.1,0x5a4630);
addBox(scene,-25.44,3.9, 7.9,0.12,0.9,0.9,0xcfeaff,{cast:false});
addBox(scene,-25.44,3.9,11.1,0.12,0.9,0.9,0xcfeaff,{cast:false});
addBox(scene,-28,3.9,6.44,0.9,0.9,0.12,0xcfeaff,{cast:false});
// peach house
walls(-32,-27,16,22,2,5,0xe9c9a2);
rect(-33,-26,15,23,6,0xa84a3a);
rect(-32,-27,16,22,7,0xa84a3a);
rect(-31,-28,17,21,8,0x9c4534);
rect(-30,-29,18,20,9,0x9c4534);
rect(-30,-29,19,19,10,0x8f3f30);
addBox(scene,-26.44,2.7,19,0.14,1.5,1.1,0x4c3a28);
// fishing hut
walls(-18,-15,-9,-5,2,4,0x8a6a45);
rect(-19,-14,-10,-4,5,0x5d4a35);
rect(-18,-15,-9,-5,6,0x55432f);
addBox(scene,-14.44,2.6,-7,0.14,1.4,1.0,0x4c3a28);

/* ============ lighthouse + rotating beam ============ */
const LX=-17, LZ=16;
for(let y=2;y<=9;y++){
  const col=(y%4<2)?0xcf4a3c:0xf1efe6;             // red / white bands
  [[0,0],[1,0],[-1,0],[0,1],[0,-1]].forEach(([dx,dz])=>V(LX+dx,y,LZ+dz,col,1,1,1,0.03));
}
rect(LX-1,LX+1,LZ-1,LZ+1,10,0x3a3a40,0.04);        // gallery
[[-0.95,-0.95],[0.95,-0.95],[-0.95,0.95],[0.95,0.95]]
  .forEach(([dx,dz])=>V(LX+dx,11,LZ+dz,0x2f2f33,0.16,1.1,0.16,0.03));
V(LX,12.2,LZ,0x3a3a40,1.5,0.35,1.5,0.03);          // roof
addBox(scene,LX,11.1,LZ,0.7,0.7,0.7,0xffd75e,{basic:true,cast:false});   // lamp
addBox(scene,LX,12.75,LZ,0.28,0.28,0.28,0xcf4a3c,{cast:false});          // finial
const beam=new THREE.Group();
beam.position.set(LX,11.1,LZ);
scene.add(beam);
const beamMat=new THREE.MeshBasicMaterial({color:0xffe98a,transparent:true,opacity:0.2,
                                           blending:THREE.AdditiveBlending,depthWrite:false});
const beamGeo=new THREE.BoxGeometry(0.55,0.55,8);
beamGeo.translate(0,0,4.6);
beam.add(new THREE.Mesh(beamGeo,beamMat));
const beam2=new THREE.Mesh(beamGeo,beamMat); beam2.rotation.y=Math.PI; beam.add(beam2);

/* ============ wooden pier + props ============ */
for(let x=-13;x<=2;x++)
  for(let z=-2;z<=2;z++)
    V(x,1,z,(x%2===0)?0xa57c48:0xb8905a,1,1,1,0.07);          // planks
for(const px of [-11,-7,-3,1])
  for(const pz of [-2,2]){
    V(px,-1,pz,0x45331f,1,1,1,0.05);
    V(px, 0,pz,0x4a3626,1,1,1,0.05);
  }
for(const bx of [-10,-4,1]) V(bx,2,1,0x3f3f46,0.7,1,0.7,0.04);// bollards
V(-12,2,-1,0xa97d4f,1,1,1,0.06);                              // crates
V(-12,3,-1,0xb98d5c,0.9,0.9,0.9,0.06);
V(-12,2,0.8,0x7a4a2b,0.85,1,0.85,0.05);                       // barrels
V(-11.1,2,1.4,0x7a4a2b,0.85,1,0.85,0.05);
V(-8,1.72,0.8,0x8a7350,1.1,0.35,1.1,0.05);                    // rope coils
V(0,1.72,-0.8,0x8a7350,1.1,0.35,1.1,0.05);
V(-14,2,-12,0xa97d4f,1,1,1,0.06);
V(-14,3,-12,0xb98d5c,0.9,0.9,0.9,0.06);
V(-12.6,2.4,-1.4,0x2f2f33,0.2,2.2,0.2,0.03);                  // lamp post
addBox(scene,-12.6,3.75,-1.4,0.4,0.4,0.4,0xffd75e,{basic:true,cast:false});
V(-9,0.1,-24,0x6f757c,1.3,0.7,1.2,0.07);                      // rocks
V(-9.8,0,-25.6,0x7b8188,0.9,0.5,0.9,0.07);
V(17,0.05,-13,0x6f757c,1.1,0.6,1.1,0.07);

/* ============ the sailing ship (local coords in a rocking group) ============ */
const shipRoot=new THREE.Group();
shipRoot.position.set(4,0,7);
scene.add(shipRoot);

const S=[];
const push=(x,y,z,c,sx=1,sy=1,sz=1,j=0.05)=>S.push({x,y,z,c,sx,sy,sz,j});
const HW=[2,2,2,3,3,3,3,3,3,3,3,3,3,2,2,1,0];         // half-width per x (-8 … 8)

for(let x=-8;x<=8;x++){
  const w=HW[x+8];
  for(let z=-w;z<=w;z++){
    push(x,0,z,0x6e2f24,1,1,1,0.04);                              // underwater hull
    push(x,1,z,0xa8392c,1,1,1,0.05);                              // waterline stripe
    const inside=Math.abs(z)<w && x>-8 && x<8;
    push(x,2,z,inside?0xb5905a:0x5d4037,1,1,1,0.05);              // deck / sides
  }
  for(let z=-w;z<=w;z++)
    if(Math.abs(z)===w||x===-8||x===8) push(x,3,z,0x3a2a1e,1,1,1,0.04); // gunwale
}
for(let x=-8;x<=-5;x++){                                           // quarterdeck
  const w=HW[x+8];
  for(let z=-(w-1);z<=w-1;z++) push(x,3,z,0xa5804e,1,1,1,0.05);
}
for(let z=-2;z<=2;z++) push(-8,4,z,0x4a3524,1,1,1,0.04);           // stern rail
push(-5,4,3,0x4a3524); push(-5,4,-3,0x4a3524);

const MAST=0x7a5230, YARD=0x6b4526;
for(let y=3;y<=12;y++) push(2,y,0,MAST,1,1,1,0.04);                // main mast
[[1,0],[3,0],[2,1],[2,-1]].forEach(([dx,dz])=>push(2+dx,12,dz,0x4a3524,1,1,1,0.04));
push(2,13,0,0x5d3d22,0.5,0.6,0.5,0.03);                            // crows' nest cap
for(let y=3;y<=10;y++) push(7,y,0,MAST,1,1,1,0.04);                // fore mast
push(7,11,0,0x5d3d22,0.45,0.55,0.45,0.03);
for(let y=4;y<=9;y++) push(-6,y,0,MAST,1,1,1,0.04);                // mizzen mast
push(-6,10,0,0x5d3d22,0.45,0.55,0.45,0.03);

const SAIL_A=0xf3ead6, SAIL_B=0xe9ddc0;
function sail(x0,yardY,halfZ,rows){
  for(let z=-halfZ;z<=halfZ;z++) if(z!==0) push(x0,yardY,z,YARD,1,1,1,0.04); // yard
  for(const [dy,ox,hz] of rows)
    for(let z=-hz;z<=hz;z++)
      push(x0+ox,yardY+dy,z,Math.random()<0.5?SAIL_A:SAIL_B,1,1,1,0.05);     // billowed sail
}
sail(2,10,4,[[-1,0.35,4],[-2,0.7,4],[-3,0.95,4],[-4,0.8,3]]);      // mainsail
sail(7, 8,3,[[-1,0.3,3],[-2,0.6,3],[-3,0.5,2]]);                   // foresail
sail(-6,8,2,[[-1,0.28,2],[-2,0.5,2]]);                             // mizzen

[[8.7,3.4,0.9],[9.6,3.8,0.75],[10.5,4.2,0.6],[11.4,4.6,0.5],[12.2,5.0,0.45]]
  .forEach(([x,y,s])=>push(x,y,0,0x5a3d22,s,s*0.55,s*0.55,0.03));  // bowsprit
push(-8.6,-0.2,0,0x4a3220,0.5,2.6,0.9,0.03);                       // rudder
push(0,2.55,0,0x6b4a2f,2,0.15,2,0.04);                             // hatch
push(5,2.9,0,0x4a3524,0.8,0.8,0.8,0.04);                           // capstan
for(const px of [-5,-2,1,4]){                                      // gun ports
  const w=HW[px+8];
  push(px,2, w+0.52,0x261a10,0.7,0.7,0.25,0.02);
  push(px,2,-(w+0.52),0x261a10,0.7,0.7,0.25,0.02);
}
addBox(shipRoot,-7,3.9,0,0.2,0.8,0.2,0x3a2a1e,{cast:false});      // wheel post
addBox(shipRoot,-7,4.45,0,0.12,0.75,0.75,0x8a5a2e);               // ship's wheel
addBox(shipRoot,-7.7,4.05,0,0.14,1.0,0.14,0x3a2a1e,{cast:false}); // lantern post
addBox(shipRoot,-7.7,4.8,0,0.36,0.4,0.36,0xffd76a,{basic:true,cast:false});

const flag=new THREE.Group(); flag.position.set(2,13.5,0);
addBox(flag,0.45,0,0,0.9,0.3,0.06,0xd84040,{cast:false});
addBox(flag,1.1,-0.05,0,0.6,0.22,0.06,0xc23636,{cast:false});
shipRoot.add(flag);
const pennant=new THREE.Group(); pennant.position.set(12.4,5.15,0);
addBox(pennant,0.4,0,0,0.8,0.18,0.05,0xd84040,{cast:false});
shipRoot.add(pennant);

buildInstanced(S,{parent:shipRoot});

/* ============ mooring ropes (rebuilt every frame) ============ */
const ROPE_SEGS=14;
const ropeMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),
                                       new THREE.MeshLambertMaterial({color:0x7d6742}),
                                       ROPE_SEGS*2);
ropeMesh.frustumCulled=false;
scene.add(ropeMesh);
const ropeDefs=[
  {a:new THREE.Vector3(-10,2.6,1), b:new THREE.Vector3(-6,3.4,-2.6), sag:1.1},
  {a:new THREE.Vector3(  1,2.6,1), b:new THREE.Vector3( 5,3.4,-2.6), sag:1.35},
];
const _A=new THREE.Vector3(),_B=new THREE.Vector3(),_C=new THREE.Vector3(),
      _P=new THREE.Vector3(),_M=new THREE.Matrix4(),_Q=new THREE.Quaternion(),
      _S=new THREE.Vector3(0.16,0.16,0.16);
function updateRopes(){
  let idx=0;
  for(const r of ropeDefs){
    _A.copy(r.a);
    _B.copy(r.b); shipRoot.localToWorld(_B);       // follows the ship's rocking
    _C.copy(_A).lerp(_B,0.5); _C.y-=r.sag;
    for(let j=0;j<ROPE_SEGS;j++){
      const t=j/(ROPE_SEGS-1), u=1-t;
      _P.set(u*u*_A.x+2*u*t*_C.x+t*t*_B.x,
             u*u*_A.y+2*u*t*_C.y+t*t*_B.y,
             u*u*_A.z+2*u*t*_C.z+t*t*_B.z);
      ropeMesh.setMatrixAt(idx++,_M.compose(_P,_Q,_S));
    }
  }
  ropeMesh.instanceMatrix.needsUpdate=true;
}

/* ============ seagulls ============ */
function makeGull(){
  const g=new THREE.Group();
  const white=new THREE.MeshLambertMaterial({color:0xfafafa});
  g.add(new THREE.Mesh(new THREE.BoxGeometry(1.0,0.3,0.35),white));
  const head=new THREE.Mesh(new THREE.BoxGeometry(0.32,0.3,0.3),white);
  head.position.set(0.58,0.14,0); g.add(head);
  const beak=new THREE.Mesh(new THREE.BoxGeometry(0.22,0.1,0.1),
                            new THREE.MeshLambertMaterial({color:0xf2a03d}));
  beak.position.set(0.82,0.12,0); g.add(beak);
  const tail=new THREE.Mesh(new THREE.BoxGeometry(0.3,0.07,0.26),
                            new THREE.MeshLambertMaterial({color:0xdfe3e6}));
  tail.position.set(-0.6,0.08,0); g.add(tail);
  const wMat=new THREE.MeshLambertMaterial({color:0xf0f0f0});
  const gr=new THREE.BoxGeometry(0.5,0.08,1.15); gr.translate(0,0, 0.62);
  const gl=new THREE.BoxGeometry(0.5,0.08,1.15); gl.translate(0,0,-0.62);
  const wr=new THREE.Mesh(gr,wMat), wl=new THREE.Mesh(gl,wMat);
  wr.position.y=wl.position.y=0.14;
  g.add(wr,wl);
  g.userData={wr,wl};
  scene.add(g);
  return g;
}
const gulls=[
  {g:makeGull(),R:13,y:11,  sp: 0.45,ph:0},
  {g:makeGull(),R:17,y:14,  sp:-0.32,ph:2.1},
  {g:makeGull(),R:10,y:9.5, sp: 0.3, ph:4.2},
];
function updateGulls(t){
  for(const b of gulls){
    const a=t*b.sp+b.ph;
    b.g.position.set(Math.cos(a)*b.R+2, b.y+Math.sin(t*1.6+b.ph)*0.6, Math.sin(a)*b.R+3);
    b.g.rotation.y=-(a+Math.PI/2)+(b.sp<0?Math.PI:0);
    const f=Math.sin(t*8+b.ph*3)*0.55;
    b.g.userData.wr.rotation.x= f;
    b.g.userData.wl.rotation.x=-f;
  }
}

/* ============ chimney smoke ============ */
const puffs=[];
for(let i=0;i<7;i++){
  const m=addBox(scene,0,0,0,0.5,0.5,0.5,0xd9d9d9,{cast:false});
  m.material.transparent=true; m.material.depthWrite=false;
  puffs.push(m);
}
function updateSmoke(t){
  for(let i=0;i<puffs.length;i++){
    const p=(t*0.32+i/puffs.length)%1, m=puffs[i];
    m.position.set(-27+p*2.4+Math.sin(t*1.3+i)*0.15, 9.9+p*4.6, 0.5+Math.cos(i*2.7)*0.4*p);
    m.scale.setScalar(0.45+p*1.5);
    m.material.opacity=0.5*(1-p)*Math.min(p*8,1);
  }
}

/* ============ clouds ============ */
const cloudMat=new THREE.MeshLambertMaterial({color:0xffffff});
function makeCloud(x,y,z,s){
  const g=new THREE.Group();
  [[0,0,0,3.2,1,2],[-1.7,0.25,0.4,2,0.9,1.4],[1.8,-0.05,-0.4,2.2,0.85,1.3],[0.4,0.75,0,1.9,0.8,1.2]]
    .forEach(p=>{
      const m=new THREE.Mesh(new THREE.BoxGeometry(p[3],p[4],p[5]),cloudMat);
      m.position.set(p[0],p[1],p[2]); m.castShadow=true; g.add(m);
    });
  g.position.set(x,y,z); g.scale.setScalar(s);
  scene.add(g);
  return {g,x0:x,sp:0.4+Math.random()*0.4};
}
const clouds=[makeCloud(-24,20,-14,1.7),makeCloud(14,23,14,2.2),makeCloud(-2,26,-30,1.4)];
function updateClouds(t){
  for(const c of clouds) c.g.position.x=((c.x0+t*c.sp+80)%160)-80;
}

/* ============ buoys ============ */
function makeBuoy(x,z){
  const g=new THREE.Group();
  const body=new THREE.Mesh(new THREE.BoxGeometry(1,0.8,1),
                            new THREE.MeshLambertMaterial({color:0xd64541}));
  body.position.y=0.25; body.castShadow=true; g.add(body);
  const top=new THREE.Mesh(new THREE.BoxGeometry(0.45,0.55,0.45),
                           new THREE.MeshLambertMaterial({color:0xf5f0e0}));
  top.position.y=0.9; top.castShadow=true; g.add(top);
  const ball=new THREE.Mesh(new THREE.BoxGeometry(0.16,0.16,0.16),
                            new THREE.MeshLambertMaterial({color:0x303030}));
  ball.position.y=1.28; g.add(ball);
  g.position.set(x,0,z);
  scene.add(g);
  return g;
}
const buoys=[makeBuoy(15,-8),makeBuoy(9,16)];

/* ============ build everything static ============ */
buildInstanced(vox);

/* ============ main loop ============ */
const clock=new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime();

  updateWater(t);

  shipRoot.position.y=Math.sin(t*0.8)*0.12;                 // heave
  shipRoot.rotation.x=Math.sin(t*0.7)*0.028;                // roll
  shipRoot.rotation.z=Math.sin(t*0.5+1.3)*0.02;             // pitch
  shipRoot.updateMatrixWorld();

  flag.rotation.y=Math.sin(t*5)*0.2;
  pennant.rotation.y=Math.sin(t*6+1)*0.25;

  updateRopes();
  updateGulls(t);
  updateSmoke(t);
  updateClouds(t);

  buoys.forEach((b,i)=>{
    b.position.y=Math.sin(t*1.2+i*1.7)*0.14;
    b.rotation.z=Math.sin(t*0.9+i)*0.09;
    b.rotation.x=Math.cos(t*0.8+i*2)*0.07;
  });

  beam.rotation.y=t*1.1;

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

**What you get:**
- **The ship** — brown hull with red waterline stripe, quarterdeck, wheel, three masts with billowed ivory sails, bowsprit, crows' nest, gun ports, stern lantern, and a waving red flag — gently rolling and bobbing on the swell, moored by sagging ropes that track its motion.
- **The harbor** — cobblestone quay with warehouses, a lighthouse (banded red/white, rotating light beam), a wooden pier with crates, barrels, rope coils and bollards, plus rocks, buoys, drifting clouds, circling seagulls, and chimney smoke.
- **Interaction** — drag to orbit, scroll to zoom, right-drag to pan. It auto-rotates slowly until you touch it.

Everything is instanced (a handful of draw calls for ~5,000 voxels), so it runs fast. If you want tweaks — different colors, a bigger town, night mode with lit windows — just ask.