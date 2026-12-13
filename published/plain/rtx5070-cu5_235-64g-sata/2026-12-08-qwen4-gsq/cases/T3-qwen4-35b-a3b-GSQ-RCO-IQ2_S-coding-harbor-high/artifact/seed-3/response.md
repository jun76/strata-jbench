Here's a complete single-file voxel harbor scene. It uses Three.js (from a CDN — the only external dependency), builds everything from colored voxel cubes, and has its own mouse/touch orbit controls baked in, so there are no extra files to manage.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voxel Harbor — a sailing ship calling at a harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;user-select:none;
    background:linear-gradient(180deg,#7db4e4 0%,#bcd9ef 55%,#dcebf5 100%);
    font-family:system-ui,"Segoe UI",sans-serif}
  canvas{display:block;touch-action:none}
  #ui{position:fixed;top:14px;left:16px;color:#1e3a55;pointer-events:none}
  #ui h1{font-size:17px;margin:0 0 4px}
  #ui p{font-size:12px;margin:0;opacity:.7}
</style>
</head>
<body>
<div id="ui">
  <h1>⛵ Voxel Harbor</h1>
  <p>drag to orbit &nbsp;·&nbsp; scroll to zoom &nbsp;·&nbsp; right-drag to pan</p>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
if(!window.THREE){
  document.getElementById('ui').innerHTML='<h1>⚠ Could not load three.js — check your internet connection and reload.</h1>';
  return;
}
"use strict";

/* ================= renderer / scene / camera ================= */
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xcfe4f2, 60, 150);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 400);

const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.setClearColor(0x000000, 0);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xbdd7f2, 0x8fa8bf, 0.85));
const sunLight = new THREE.DirectionalLight(0xfff1d6, 1.05);
sunLight.position.set(-32, 38, -24);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -40; sunLight.shadow.camera.right = 40;
sunLight.shadow.camera.top = 40;   sunLight.shadow.camera.bottom = -40;
sunLight.shadow.camera.near = 5;   sunLight.shadow.camera.far = 130;
sunLight.shadow.bias = -0.0004;
scene.add(sunLight);

/* ================= palette ================= */
const C = {
  sand:0xd9c48e, stone:0x8a97a5, plank:0xa8703f, darkwood:0x4a2f1c,
  hull:0x6b4326, hull2:0x7d4e2c, gold:0xd9a13f, deck:0xc9a15e,
  mast:0x5b3a20, sail:0xf3efe2, flagred:0xd43c2f, rig:0x3a3a44,
  brick:0xb4574b, roof:0x4e5a68, cream:0xe0d2ae, slate:0x6b7686,
  glass:0xa7d3e8, rock:0x8794a0, white:0xf2f4f6, lamp:0xffd75e,
  crate:0xb58a4f, barrel:0x8a5a33, gray:0x55606e
};

/* ================= voxel geometry builder =================
   Merges a list of {x,y,z,c} voxels into ONE BufferGeometry
   with vertex colors -> very few draw calls.               */
const FACES = [
  {n:[ 1,0,0], q:[[1,0,1],[1,0,0],[1,1,0],[1,1,1]]},
  {n:[-1,0,0], q:[[0,0,0],[0,0,1],[0,1,1],[0,1,0]]},
  {n:[0, 1,0], q:[[0,1,1],[1,1,1],[1,1,0],[0,1,0]]},
  {n:[0,-1,0], q:[[0,0,0],[1,0,0],[1,0,1],[0,0,1]]},
  {n:[0,0, 1], q:[[0,0,1],[1,0,1],[1,1,1],[0,1,1]]},
  {n:[0,0,-1], q:[[0,0,0],[0,1,0],[1,1,0],[1,0,0]]}
];
const TRI = [0,1,2, 0,2,3];

function voxelsToMesh(voxels, jitter){
  const pos=[], nor=[], col=[];
  const c = new THREE.Color();
  for(const v of voxels){
    c.setHex(v.c);
    const j = 1 - jitter + Math.random()*jitter*2;   // subtle per-cube variation
    const r=c.r*j, g=c.g*j, b=c.b*j;
    for(const f of FACES){
      for(const ti of TRI){
        const p = f.q[ti];
        pos.push(v.x+p[0], v.y+p[1], v.z+p[2]);
        nor.push(f.n[0], f.n[1], f.n[2]);
        col.push(r, g, b);
      }
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos,3));
  geo.setAttribute('normal',   new THREE.Float32BufferAttribute(nor,3));
  geo.setAttribute('color',    new THREE.Float32BufferAttribute(col,3));
  const mesh = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({vertexColors:true}));
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}

/* ================= static scenery ================= */
const S = [];
const P = (x,y,z,c)=>S.push({x,y,z,c});
const fill=(x0,x1,y0,y1,z0,z1,c)=>{
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)P(x,y,z,c);
};

/* shore & quay */
for(let x=-21;x<=21;x++)for(let z=-24;z<=-14;z++){
  P(x,0,z,C.sand); P(x,-1,z,C.stone); P(x,-2,z,C.stone);
}
for(const bx of [-19,-12,-5,2,16]) P(bx,1,-14,C.darkwood);   // mooring bollards

/* warehouse (brick + stepped roof, door & windows on the facade) */
for(let x=-15;x<=-7;x++)for(let y=1;y<=4;y++)for(let z=-18;z<=-15;z++){
  let c=C.brick;
  if(z===-15){
    if((x===-11||x===-10)&&y<=3) c=C.darkwood;
    else if((x===-14||x===-8)&&(y===2||y===3)) c=C.glass;
  }
  P(x,y,z,c);
}
fill(-15,-7,5,5,-18,-15,C.roof);
fill(-14,-8,6,6,-17,-16,C.roof);

/* sail loft (cream walls, flat overhanging roof, chimney) */
for(let x=-2;x<=4;x++)for(let y=1;y<=3;y++)for(let z=-18;z<=-15;z++){
  let c=C.cream;
  if(z===-15){
    if((x===1||x===2)&&y<=2) c=C.darkwood;
    else if((x===0||x===3)&&(y===2||y===3)) c=C.glass;
  }
  P(x,y,z,c);
}
fill(-3,5,4,4,-19,-14,C.slate);
P(2,5,-16,C.stone); P(2,6,-16,C.stone);

/* pier */
fill(9,12,0,0,-13,4,C.plank);
for(const pz of [0,-4]){ P(9,1,pz,C.darkwood); P(9,2,pz,C.darkwood); }
P(8,3,0,C.rig); P(8,3,-4,C.rig);                              // mooring ropes

/* cargo, barrels, lamp post, dock crane */
fill(11,12,1,2,2,3,C.crate);
P(10,1,-9,C.crate);
P(11,1,-11,C.barrel); P(12,1,-12,C.barrel);
fill(10,10,1,4,3,3,C.gray); P(10,5,3,C.lamp);
fill(12,12,1,6,-6,-6,C.darkwood);                             // crane post
P(11,6,-6,C.gray);                                           // counterweight
P(13,6,-6,C.darkwood); P(14,6,-6,C.darkwood); P(15,6,-6,C.darkwood); // arm
P(15,5,-6,C.rig); P(15,4,-6,C.crate);                         // crate hoisted over water

/* lighthouse on a rock */
fill(-19,-13,0,0,6,10,C.rock);
for(let y=1;y<=6;y++){
  const band=(y%4===1||y%4===2)?C.white:C.flagred;
  for(let x=-17;x<=-15;x++)for(let z=7;z<=9;z++){
    let c=band;
    if(z===9&&x===-16&&y<=2) c=C.darkwood;                    // door
    P(x,y,z,c);
  }
}
for(let x=-17;x<=-15;x++)for(let z=7;z<=9;z++)
  P(x,7,z,(x===-16&&z===8)?C.lamp:C.gray);                    // lamp room
fill(-17,-15,8,8,7,9,C.roof);
P(-16,9,8,C.gray);

scene.add(voxelsToMesh(S, 0.05));

/* ================= water (animated instanced mesh) ================= */
const cols=[];
for(let x=-21;x<=21;x++)for(let z=-13;z<=15;z++)cols.push([x,z]);
const water = new THREE.InstancedMesh(new THREE.BoxGeometry(1,2,1),
                                      new THREE.MeshLambertMaterial({color:0xffffff}),
                                      cols.length);
water.frustumCulled=false;
water.receiveShadow=true;
water.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
const tmpC=new THREE.Color();
for(let k=0;k<cols.length;k++){
  if(Math.random()<0.07) tmpC.setHex(0x7db9ec); else tmpC.setHex(0x2f7fd2);
  tmpC.multiplyScalar(0.93+Math.random()*0.14);
  water.setColorAt(k,tmpC);
}
scene.add(water);
const _m=new THREE.Matrix4();
function updateWater(t){
  for(let k=0;k<cols.length;k++){
    const x=cols[k][0], z=cols[k][1];
    const w=(Math.sin(t*1.7+x*0.55+z*0.42)+1)*0.5;   // 0..1, surface only dips
    _m.makeTranslation(x+0.5, -1-w*0.12, z+0.5);
    water.setMatrixAt(k,_m);
  }
  water.instanceMatrix.needsUpdate=true;
}

/* ================= the sailing ship ================= */
const V=[], SV=(x,y,z,c)=>V.push({x,y,z,c});
const sfill=(x0,x1,y0,y1,z0,z1,c)=>{
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)SV(x,y,z,c);
};
sfill(-5,5,0,0,-1,1,C.darkwood);                 // keel
sfill(-6,6,1,2,-2,2,C.hull);                     // hull sides
for(let x=-6;x<=6;x++)for(let z=-2;z<=2;z++){
  const rim=(x===-6||x===6||z===-2||z===2);
  SV(x,3,z, rim?C.gold:C.deck);                  // gunwale + deck
}
sfill(7,7,1,2,-1,1,C.hull);                      // bow
SV(8,3,0,C.darkwood); SV(9,3,0,C.darkwood); SV(10,3,0,C.darkwood); // bowsprit
for(let x=-6;x<=-4;x++)for(let z=-2;z<=2;z++){   // stern castle
  let c=C.hull2;
  if(x===-4&&(z===1||z===-1)) c=C.rig;
  if(x===-6&&z===0) c=C.rig;
  SV(x,4,z,c);
}
for(let x=-6;x<=-4;x++)for(let z=-2;z<=2;z++){
  const rim=(x===-6||x===-4||z===-2||z===2);
  SV(x,5,z, rim?C.gold:C.deck);
}
SV(1,4,0,C.darkwood); SV(2,4,0,C.darkwood);      // deck hatch
for(let y=4;y<=13;y++)SV(0,y,0,C.mast);          // main mast
for(let y=4;y<=10;y++)SV(3,y,0,C.mast);          // fore mast
for(let z=-5;z<=5;z++) if(z!==0){SV(0,12,z,C.mast); SV(0,8,z,C.mast);}   // yards
for(let z=-3;z<=3;z++) if(z!==0){SV(3,9,z,C.mast); SV(3,6,z,C.mast);}
for(let y=9;y<=11;y++)for(let z=-4;z<=4;z++)SV(1,y,z,C.sail);            // mainsails
for(let y=5;y<=7;y++) for(let z=-4;z<=4;z++)SV(1,y,z,C.sail);
for(let y=7;y<=8;y++) for(let z=-2;z<=2;z++)SV(4,y,z,C.sail);            // foresails
for(let y=4;y<=5;y++) for(let z=-2;z<=2;z++)SV(4,y,z,C.sail);
SV(-1,11,0,C.rig);SV(-2,10,0,C.rig);SV(-3,8,0,C.rig);SV(-4,7,0,C.rig);SV(-5,6,0,C.rig); // backstay
SV(4,9,0,C.rig);SV(5,8,0,C.rig);SV(6,7,0,C.rig);SV(7,5,0,C.rig);SV(8,4,0,C.rig);        // forestay
SV(-6,6,0,C.mast); SV(-6,7,0,C.mast);                                       // flagstaff
SV(-5,7,0,C.flagred); SV(-4,7,0,C.flagred);                                 // stern ensign
SV(1,13,0,C.flagred); SV(2,13,0,C.flagred);                                 // masthead pennant

const shipBob=new THREE.Group();          // animated bobbing / rocking
const ship=new THREE.Group();             // fixed heading (moored alongside the pier)
ship.rotation.y=-Math.PI/2;               // bow points toward the open water
ship.add(voxelsToMesh(V,0.04));
shipBob.add(ship);
shipBob.position.set(5,0,-2);
scene.add(shipBob);

/* ================= buoy ================= */
const buoy=new THREE.Group();
const bb=(w,h,d,c,y)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),
  new THREE.MeshLambertMaterial({color:c})); m.position.y=y; m.castShadow=true; return m;};
buoy.add(bb(1,1,1,C.flagred,0.5), bb(1,1,1,C.white,1.5), bb(0.45,0.6,0.45,C.rig,2.3));
buoy.position.set(14.5,0,9.5);
scene.add(buoy);

/* ================= sun ================= */
const sunMesh=new THREE.Mesh(new THREE.BoxGeometry(2.6,2.6,2.6),
  new THREE.MeshBasicMaterial({color:0xffd95e}));
sunMesh.position.set(-16,19,-12);
const glow=new THREE.Mesh(new THREE.BoxGeometry(4.4,4.4,4.4),
  new THREE.MeshBasicMaterial({color:0xffe9a0, transparent:true, opacity:0.22}));
glow.position.copy(sunMesh.position);
scene.add(sunMesh, glow);

/* ================= clouds ================= */
const CLOUD=[[0,0,0],[1,0,0],[2,0,0],[3,0,0],[0,0,1],[1,0,1],[2,0,1],[3,0,1],
             [1,1,0],[2,1,0],[1,1,1],[2,1,1],[2,2,1]]
             .map(a=>({x:a[0],y:a[1],z:a[2],c:0xf7fafc}));
const clouds=[];
[[-8,15,-8,1.4,0.5],[8,17,-13,1.1,0.35],[17,14,1,0.9,0.45]].forEach(d=>{
  const m=voxelsToMesh(CLOUD,0.02);
  m.scale.setScalar(d[3]);
  m.position.set(d[0],d[1],d[2]);
  m.receiveShadow=false;
  scene.add(m);
  clouds.push({mesh:m,speed:d[4]});
});

/* ================= gulls ================= */
const gullMat=new THREE.MeshLambertMaterial({color:0xf5f7fa});
function makeGull(){
  const g=new THREE.Group();
  const body=new THREE.Mesh(new THREE.BoxGeometry(0.95,0.4,0.4),gullMat);
  const beak=new THREE.Mesh(new THREE.BoxGeometry(0.24,0.14,0.18),
    new THREE.MeshLambertMaterial({color:0xf0a030}));
  beak.position.set(0.58,0.04,0);
  const wgR=new THREE.BoxGeometry(0.5,0.1,1.15); wgR.translate(0,0,0.575);
  const wgL=new THREE.BoxGeometry(0.5,0.1,1.15); wgL.translate(0,0,-0.575);
  const wR=new THREE.Mesh(wgR,gullMat); wR.position.set(-0.05,0.16,0.18);
  const wL=new THREE.Mesh(wgL,gullMat); wL.position.set(-0.05,0.16,-0.18);
  g.add(body,beak,wR,wL);
  g.traverse(o=>{if(o.isMesh)o.castShadow=true;});
  scene.add(g);
  return {g,wR,wL};
}
const gulls=[
  Object.assign(makeGull(),{cx:3,cz:-2,r:9, y:10.5,s:0.35,ph:0}),
  Object.assign(makeGull(),{cx:3,cz:-2,r:12,y:12.5,s:0.26,ph:2.4}),
  Object.assign(makeGull(),{cx:3,cz:-2,r:6, y:8.5, s:0.5, ph:4.4})
];

/* ================= mouse / touch controls ================= */
const target=new THREE.Vector3(0,3.5,-2);
let yaw=0.55, pitch=0.42, dist=52, userInteracted=false;
const pointers=new Map();
let pinch=0;

function applyCamera(){
  const cp=Math.cos(pitch), sp=Math.sin(pitch);
  camera.position.set(
    target.x+dist*cp*Math.sin(yaw),
    target.y+dist*sp,
    target.z+dist*cp*Math.cos(yaw));
  camera.lookAt(target);
}
function panBy(dx,dy){
  const s=dist*0.0011;
  const right=new THREE.Vector3(1,0,0).applyQuaternion(camera.quaternion);
  const up   =new THREE.Vector3(0,1,0).applyQuaternion(camera.quaternion);
  target.addScaledVector(right,-dx*s);
  target.addScaledVector(up, dy*s);
  target.x=THREE.MathUtils.clamp(target.x,-45,45);
  target.y=THREE.MathUtils.clamp(target.y,-4,30);
  target.z=THREE.MathUtils.clamp(target.z,-50,35);
}

const el=renderer.domElement;
el.addEventListener('pointerdown',e=>{
  userInteracted=true;
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY,btn:e.button});
  if(pointers.size===2){
    const p=[...pointers.values()];
    pinch=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y);
  }
  el.setPointerCapture(e.pointerId);
});
el.addEventListener('pointermove',e=>{
  const p=pointers.get(e.pointerId);
  if(!p) return;
  const dx=e.clientX-p.x, dy=e.clientY-p.y;
  if(pointers.size===1){
    if(p.btn===2) panBy(dx,dy);
    else{
      yaw-=dx*0.005;
      pitch=THREE.MathUtils.clamp(pitch+dy*0.005,0.06,1.45);
    }
  }else if(pointers.size===2){
    p.x=e.clientX; p.y=e.clientY;
    const a=[...pointers.values()];
    const d=Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y);
    if(pinch>0) dist=THREE.MathUtils.clamp(dist*pinch/d,16,110);
    pinch=d;
    return;
  }
  p.x=e.clientX; p.y=e.clientY;
});
el.addEventListener('pointerup',   e=>{pointers.delete(e.pointerId); pinch=0;});
el.addEventListener('pointercancel',e=>{pointers.delete(e.pointerId); pinch=0;});
el.addEventListener('wheel',e=>{
  userInteracted=true;
  dist=THREE.MathUtils.clamp(dist*(1+Math.sign(e.deltaY)*0.08),16,110);
},{passive:true});
el.addEventListener('contextmenu',e=>e.preventDefault());

addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

/* ================= animation loop ================= */
const clock=new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const dt=clock.getDelta(), t=clock.elapsedTime;

  if(!userInteracted) yaw-=dt*0.1;          // gentle auto-orbit until first input
  applyCamera();

  updateWater(t);

  shipBob.position.y=Math.sin(t*1.1)*0.09;  // buoyant bobbing
  shipBob.rotation.z=Math.sin(t*0.8)*0.03;  // roll
  shipBob.rotation.x=Math.sin(t*0.65+1.3)*0.02;

  buoy.position.y=0.06+Math.sin(t*1.5+0.7)*0.06;
  buoy.rotation.z=Math.sin(t*1.2)*0.08;

  for(const c of clouds){
    c.mesh.position.x+=c.speed*dt;
    if(c.mesh.position.x>34) c.mesh.position.x=-34;
  }

  for(const g of gulls){
    const th=g.s*t+g.ph;
    g.g.position.set(g.cx+g.r*Math.cos(th), g.y+Math.sin(t*2+g.ph)*0.4, g.cz+g.r*Math.sin(th));
    g.g.rotation.y=Math.atan2(-Math.cos(th),-Math.sin(th));
    const flap=Math.sin(t*9+g.ph)*0.55;
    g.wR.rotation.x=-flap; g.wL.rotation.x=flap;
  }

  renderer.render(scene,camera);
}
animate();
})();
</script>
</body>
</html>
```

**What you get**

- **The scene:** a two-masted square-rigged voxel ship (hull with gold gunwale, stern castle, bowsprit, rigging, pennants) moored by ropes alongside a pier, with a brick warehouse, sail loft, dock crane hoisting a crate over the water, crates/barrels, a striped lighthouse on a rock, mooring bollards, a bobbing buoy, drifting clouds, flapping gulls, and animated water.
- **Controls:** left-drag orbits, scroll zooms, right-drag pans; pinch-zoom works on touch. It gently auto-rotates until you first interact, so it "renders immediately" and is viewable right away.
- **Performance:** all static voxels are merged into a handful of BufferGeometries (~10 draw calls total), with the water as one InstancedMesh.

Just save it as `harbor.html` and open in Chrome. The only requirement is an internet connection on first load (Three.js comes from the cdnjs CDN); everything else is inline.