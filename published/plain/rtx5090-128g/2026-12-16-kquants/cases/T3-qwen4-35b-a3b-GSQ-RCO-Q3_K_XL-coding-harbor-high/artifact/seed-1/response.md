Here's a complete single-file voxel harbor scene. It uses Three.js from a CDN (the only dependency), builds the whole scene from ~15k colored voxels via instanced meshes, and includes animated water, a gently rocking ship, gulls, and full mouse orbit/zoom/pan controls. Save as `harbor.html` and open in Chrome (internet needed for the CDN).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ecdf0}
  canvas{display:block;cursor:grab}
  canvas:active{cursor:grabbing}
  #hud{position:fixed;left:14px;bottom:12px;color:#fff;font:13px/1.5 system-ui,sans-serif;
       background:rgba(15,35,55,.55);padding:8px 14px;border-radius:10px;user-select:none;pointer-events:none}
  #hud b{font-size:15px}
</style>
</head>
<body>
<div id="hud"><b>⛵ A Sailing Ship Calling at a Harbor</b><br>Drag to orbit &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Right-drag / Shift-drag to pan</div>

<script type="module">
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';

/* ================= renderer / scene / lights ================= */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecdf0);
scene.fog = new THREE.Fog(0x8ecdf0, 90, 220);

const camera = new THREE.PerspectiveCamera(46, innerWidth/innerHeight, 0.1, 700);

scene.add(new THREE.HemisphereLight(0xcfe4f7, 0x8a7a5c, 0.95));
const sun = new THREE.DirectionalLight(0xfff1d6, 1.8);
sun.position.set(38, 62, 26);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left:-65, right:65, top:65, bottom:-65, near:10, far:200 });
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias = -0.0004;
scene.add(sun);

/* ================= voxel helpers ================= */
const S  = new Map();  // static world
const Sh = new Map();  // ship (own group so it can rock)
const Wt = new Map();  // water (animated surface)
const K = (x,y,z) => x+','+y+','+z;
const hash = (x,y,z) => { const s = Math.sin(x*127.1 + y*311.7 + z*74.7)*43758.5453; return s - Math.floor(s); };
function put(map,x,y,z,c){ map.set(K(Math.round(x),Math.round(y),Math.round(z)), c); }
function box(map,x0,y0,z0,x1,y1,z1,c){
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++) put(map,x,y,z,c);
}
function line(map,x0,y0,z0,x1,y1,z1,c,sag=0){
  const n = Math.max(6, Math.ceil(Math.hypot(x1-x0,y1-y0,z1-z0)*2));
  for(let i=0;i<=n;i++){ const t=i/n;
    put(map, x0+(x1-x0)*t, y0+(y1-y0)*t - sag*Math.sin(Math.PI*t), z0+(z1-z0)*t, c);
  }
}
const C = {
  water:0x2a72b8, waterLite:0x3b87c9, waterDeep:0x1d5c9c, foam:0xd9edf7, seaFar:0x2f6ea6,
  stone:0x8d8d95, stoneDark:0x74747d, stoneLite:0x9a9aa2,
  cobble:0x9b958a, cobbleDark:0x8b857b, earth:0x6b5137, bed:0x51402c,
  plank:0x96662f, plankDark:0x7a5226, plankLite:0xa8783c, post:0x5c3d1e,
  hull:0x6e4423, hullDark:0x4a2c14, bottom:0x33200e, deck:0xb9894d, rail:0x54341a, gold:0xd9a441,
  mast:0x6b4a26, spar:0x4a3218, sail:0xf1e8d2, sailShade:0xe0d4b8, rope:0x2c241a, hemp:0xc9b27c,
  win:0x243447, door:0x3f2814, brick:0x7c4430,
  crate:0xa5763c, barrel:0x7a4a2a, leaf:0x3e7d3a, leaf2:0x4c8f42, trunk:0x5e4022,
  iron:0x3a3a42, lamp:0xffd977, lampPost:0x2f2f36,
  lhWhite:0xf3f1ea, lhRed:0xd84334,
  flagR:0xd84334, flagY:0xf2c14e, flagW:0xf2f2ec,
};

/* ================= water ================= */
for(let x=-30;x<=34;x++) for(let z=1;z<=30;z++){
  const h=hash(x,7,z);
  put(Wt,x,0,z, h<0.10?C.waterLite:(h>0.92?C.waterDeep:C.water));
  put(Wt,x,-1,z,C.waterDeep); put(Wt,x,-2,z,C.waterDeep);
}
for(let x=-30;x<=34;x++) if(hash(x,3,9)<0.45) put(Wt,x,0,1,C.foam);                    // foam at quay wall
for(let x=-12;x<=9;x++){ if(hash(x,5,3)<0.5) put(Wt,x,0,3,C.foam);                     // foam around ship
                         if(hash(x,6,9)<0.5) put(Wt,x,0,9,C.foam); }
for(const z of [2,5,8,11,14]) for(const x of [13,19]) if(hash(x,1,z)<0.6) put(Wt,x,0,z,C.foam);
for(let x=14;x<=18;x++) if(hash(x,8,15)<0.4) put(Wt,x,0,15,C.foam);                    // pier end
for(let x=21;x<=27;x++) for(let z=20;z<=24;z++) if(hash(x,4,z)<0.22) put(Wt,x,0,z,C.foam);

/* ================= land, quay, base ================= */
box(S,-30,-3,-16,34,-3,30,C.bed);
for(let x=-30;x<=34;x++) for(let z=-16;z<=-1;z++){
  box(S,x,-2,z,x,1,z, hash(x,9,z)<0.5?C.earth:0x74593c);
  put(S,x,2,z, hash(x,2,z)<0.5?C.cobble:C.cobbleDark);
}
for(let x=-30;x<=34;x++) for(let y=-1;y<=2;y++){
  const h=hash(x,y,0);
  put(S,x,y,0, h<0.33?C.stoneDark:(h<0.7?C.stone:C.stoneLite));
}

/* ================= pier ================= */
for(let x=14;x<=18;x++) for(let z=2;z<=14;z++){
  const h=hash(x,1,z);
  put(S,x,2,z, h<0.33?C.plank:(h<0.66?C.plankDark:C.plankLite));
  put(S,x,1,z,C.plankDark);
}
put(S,14,3,3,C.post); put(S,18,3,11,C.post);
box(S,15,3,8,16,4,9,C.crate);
put(S,17,3,5,C.barrel); put(S,17,3,10,C.barrel);

/* ================= lighthouse (pier head) ================= */
for(let y=3;y<=9;y++) for(let x=15;x<=17;x++) for(let z=12;z<=14;z++)
  put(S,x,y,z,(y===6||y===7)?C.lhRed:C.lhWhite);
box(S,14,10,11,18,10,15,C.stoneDark);
for(let x=14;x<=18;x++) for(let z=11;z<=15;z++)
  if(x===14||x===18||z===11||z===15) put(S,x,11,z,C.stoneDark);
box(S,15,11,12,17,12,14,C.lamp);
for(const x of [15,17]) for(const z of [12,14]){ put(S,x,11,z,C.stoneDark); put(S,x,12,z,C.stoneDark); }
box(S,15,13,12,17,13,14,C.lhRed);
put(S,16,14,13,C.stoneDark);

/* ================= waterfront buildings ================= */
function house(x0,x1,zB,zF,h,facade,roofC,doorX){
  box(S,x0,3,zB,x1,2+h,zF,facade);
  let a=x0,b=x1;
  for(let y=3+h;;y++){ if(a>b) break; box(S,a,y,zB,b,y,zF,roofC); a++; b--; }
  box(S,x0+2,3+h+3,zB+1,x0+2,3+h+4,zB+1,C.brick);
  for(let x=x0+1;x<=x1-1;x+=2) for(let y=4;y<=1+h;y+=3) put(S,x,y,zF,C.win);
  put(S,doorX,3,zF,C.door); put(S,doorX,4,zF,C.door);
}
house(-21,-14,-11,-6,5,0xc9503c,0xb05a3c,-17);
house(-11, -5,-11,-6,6,0xe8d7a8,0x5c6470, -8);
house( -3,  6,-11,-6,4,0x47787a,0x7a4a2c,  1);
box(S,0,3,-6,2,4,-6,C.door);                       // warehouse big door
house( 8, 15,-11,-6,5,0xe0a83c,0x7c4430, 12);

/* ================= street furniture & props ================= */
function tree(x,z){
  box(S,x,3,z,x,4,z,C.trunk);
  box(S,x-1,5,z-1,x+1,6,z+1,C.leaf);
  put(S,x,7,z,C.leaf2);
  put(S,x-1,7,z,C.leaf); put(S,x+1,7,z,C.leaf); put(S,x,7,z-1,C.leaf); put(S,x,7,z+1,C.leaf);
}
tree(-18,-3); tree(20,-3);
function lamp(x){ put(S,x,3,0,C.lampPost); box(S,x,4,0,x,6,0,C.lampPost); put(S,x,7,0,C.lamp); }
lamp(-6); lamp(10);
function bollard(x){ box(S,x,3,0,x,4,0,C.iron); put(S,x,4,0,0x4a4a52); }
[-10,-1,7].forEach(bollard);
box(S,-14,3,-2,-13,4,-1,C.crate);
put(S,12,3,-1,C.barrel); put(S,12,4,-1,C.barrel);

/* mooring ropes: ship -> bollards */
line(S,-9,5,3,-10,4,1,C.hemp,0.7);
line(S,-1,5,3, -1,4,1,C.hemp,0.5);
line(S, 7,5,3,  7,4,1,C.hemp,0.5);

/* distant sailing ship on the horizon */
box(S,22,1,21,26,2,23,C.hullDark);
box(S,24,3,22,24,7,22,C.mast);
box(S,24,4,21,24,6,23,C.sail);

/* ================= the ship ================= */
const zw = x => x<=-9 ? 0 : (x===-8 ? 1 : 2);       // half-width profile
box(Sh,-6,1,-1,6,1,1,C.bottom);
for(let x=-8;x<=8;x++){ const w=zw(x); for(let z=-w;z<=w;z++) put(Sh,x,2,z,C.hullDark); }
for(let y=3;y<=4;y++) for(let x=-9;x<=8;x++){ const w=zw(x); for(let z=-w;z<=w;z++) put(Sh,x,y,z,C.hull); }
for(let x=-9;x<=8;x++){ const w=zw(x); put(Sh,x,4,w,C.gold); put(Sh,x,4,-w,C.gold); }  // gold stripe
box(Sh,-7,4,-1,7,4,1,C.deck);
for(let x=-8;x<=8;x++){ put(Sh,x,5,2,C.rail); put(Sh,x,5,-2,C.rail); }
for(let z=-2;z<=2;z++){ put(Sh,-8,5,z,C.rail); put(Sh,8,5,z,C.rail); }
put(Sh,-9,5,0,C.rail);
/* stern cabin */
box(Sh,5,5,-1,7,6,1,C.hull);
put(Sh,7,6,-1,C.win); put(Sh,7,6,0,C.win); put(Sh,7,6,1,C.win);
put(Sh,6,6,-1,C.win); put(Sh,6,6,1,C.win);
box(Sh,5,7,-1,7,7,1,C.rail);
/* three masts */
function mast(x,top){ for(let y=5;y<=top;y++) put(Sh,x,y,0,C.mast); }
mast(-5,13); mast(-1,15); mast(3,11);
/* yards + bellied sails */
function course(x,yardY,h,L){
  for(let z=-L-1;z<=L+1;z++) put(Sh,x,yardY,z,C.spar);
  for(let d=1;d<=h;d++){
    const y=yardY-d;
    for(let z=-L;z<=L;z++){
      let b=Math.min(2,d); if(Math.abs(z)===L) b--;
      put(Sh,x-b,y,z, d===h?C.sailShade:C.sail);
    }
  }
}
course(-5,12,3,3); course(-5,8,3,3);
course(-1,14,3,4); course(-1,9,3,4);
course( 3,10,2,2); course( 3,7,1,2);
/* crow's nest */
for(const dx of [-1,0,1]) for(const dz of [-1,0,1]) if(dx||dz) put(Sh,-1+dx,14,dz,C.spar);
/* bowsprit + pennant + flags */
for(let i=0;i<4;i++) put(Sh,-10-i,5+Math.round(i*0.8),0,C.mast);
put(Sh,-14,7,0,C.flagR);
put(Sh,-4,13,0,C.flagY); put(Sh,-3,13,0,C.flagY);
put(Sh, 0,15,0,C.flagR); put(Sh, 1,15,0,C.flagR);
put(Sh, 4,11,0,C.flagW); put(Sh, 5,11,0,C.flagW);
/* standing rigging */
const R=C.rope;
line(Sh,-13,7,0,-5,13,0,R);   // forestay
line(Sh,-5,13,0,-1,15,0,R);
line(Sh,-1,15,0,3,11,0,R);
line(Sh, 3,11,0,8,5,0,R);
for(const [mx,top] of [[-5,13],[-1,15],[3,11]]){
  line(Sh,mx,top,0,mx-2,5,-2,R); line(Sh,mx,top,0,mx+2,5,-2,R);
  line(Sh,mx,top,0,mx-2,5, 2,R); line(Sh,mx,top,0,mx+2,5, 2,R);
}
/* deck cargo */
put(Sh,-7,5,1,C.barrel);
box(Sh,1,5,-1,2,5,0,C.crate);
put(Sh,-7,3,2,0x26262c);      // anchor

/* ================= build meshes ================= */
function buildVoxelMesh(map){
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1), new THREE.MeshLambertMaterial(), map.size);
  const m=new THREE.Matrix4(), c=new THREE.Color();
  let i=0;
  for(const [k,hex] of map){
    const [x,y,z]=k.split(',').map(Number);
    m.makeTranslation(x,y,z); mesh.setMatrixAt(i,m);
    c.setHex(hex).multiplyScalar(0.93+0.14*hash(x,y,z));   // per-voxel shade variation
    mesh.setColorAt(i,c);
    i++;
  }
  mesh.castShadow=true; mesh.receiveShadow=true;
  return mesh;
}
scene.add(buildVoxelMesh(S));

const WTOP=[];
const waterMesh=(()=>{
  const mesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshLambertMaterial(),Wt.size);
  const m=new THREE.Matrix4(), c=new THREE.Color();
  let i=0;
  for(const [k,hex] of Wt){
    const [x,y,z]=k.split(',').map(Number);
    m.makeTranslation(x,y,z); mesh.setMatrixAt(i,m);
    c.setHex(hex).multiplyScalar(0.95+0.1*hash(x,y,z));
    mesh.setColorAt(i,c);
    if(y===0) WTOP.push({x,z,i});
    i++;
  }
  mesh.receiveShadow=true;
  return mesh;
})();
scene.add(waterMesh);

const shipGroup=new THREE.Group();
shipGroup.add(buildVoxelMesh(Sh));
shipGroup.position.set(-1,0,6);
scene.add(shipGroup);

/* far sea plane (fades into fog = horizon) */
const farSea=new THREE.Mesh(new THREE.PlaneGeometry(700,700),new THREE.MeshLambertMaterial({color:C.seaFar}));
farSea.rotation.x=-Math.PI/2; farSea.position.y=0.42;
scene.add(farSea);

/* ================= buoy & gulls ================= */
const buoy=new THREE.Group();
const bm=new THREE.Mesh(new THREE.BoxGeometry(1,1.1,1),new THREE.MeshLambertMaterial({color:C.flagR}));
const bp=new THREE.Mesh(new THREE.BoxGeometry(0.18,1.2,0.18),new THREE.MeshLambertMaterial({color:C.lampPost}));
const bt=new THREE.Mesh(new THREE.BoxGeometry(0.3,0.3,0.3),new THREE.MeshLambertMaterial({color:C.flagW}));
bm.position.y=0.2; bp.position.y=1.2; bt.position.y=1.9;
buoy.add(bm,bp,bt); buoy.position.set(11,0,18);
buoy.traverse(o=>{ if(o.isMesh) o.castShadow=true; });
scene.add(buoy);

function makeGull(){
  const g=new THREE.Group();
  const body=new THREE.Mesh(new THREE.BoxGeometry(0.9,0.22,0.3),new THREE.MeshLambertMaterial({color:0xfafaf5}));
  const wing=new THREE.Mesh(new THREE.BoxGeometry(0.4,0.08,2.0),new THREE.MeshLambertMaterial({color:0xe8e8e2}));
  wing.position.y=0.1; g.add(body,wing); g.userData.wing=wing;
  return g;
}
const gulls=[makeGull(),makeGull(),makeGull()];
scene.add(...gulls);
const gullData=[
  {cx:0,cz:10,r:11,h:13.0,s:0.32,p:0.0},
  {cx:2,cz:12,r:14,h:15.5,s:0.24,p:2.4},
  {cx:-2,cz:8,r:8, h:11.0,s:0.40,p:4.6},
];

/* ================= controls (orbit / zoom / pan) ================= */
const ctrl={theta:0.95,phi:1.08,radius:52,target:new THREE.Vector3(2,5,7)};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function applyCam(){
  camera.position.set(
    ctrl.target.x + ctrl.radius*Math.sin(ctrl.phi)*Math.cos(ctrl.theta),
    ctrl.target.y + ctrl.radius*Math.cos(ctrl.phi),
    ctrl.target.z + ctrl.radius*Math.sin(ctrl.phi)*Math.sin(ctrl.theta));
  camera.lookAt(ctrl.target);
}
let autoRotate=true;
const el=renderer.domElement;
el.style.touchAction='none';
const pointers=new Map();
let pinchDist=0;
el.addEventListener('contextmenu',e=>e.preventDefault());
el.addEventListener('pointerdown',e=>{
  autoRotate=false;
  el.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY,btn:e.button});
});
el.addEventListener('pointermove',e=>{
  const p=pointers.get(e.pointerId); if(!p) return;
  const dx=e.clientX-p.x, dy=e.clientY-p.y;
  p.x=e.clientX; p.y=e.clientY;
  if(pointers.size===1){
    if(p.btn===2 || e.shiftKey){
      const k=ctrl.radius*0.0012;
      const right=new THREE.Vector3().setFromMatrixColumn(camera.matrix,0);
      const up   =new THREE.Vector3().setFromMatrixColumn(camera.matrix,1);
      ctrl.target.addScaledVector(right,-dx*k).addScaledVector(up,dy*k);
      ctrl.target.y=clamp(ctrl.target.y,0,32);
    }else{
      ctrl.theta-=dx*0.005;
      ctrl.phi=clamp(ctrl.phi-dy*0.005,0.22,1.45);
    }
  }else if(pointers.size===2){
    const pts=[...pointers.values()];
    const d=Math.hypot(pts[0].x-pts[1].x,pts[0].y-pts[1].y);
    if(pinchDist>0) ctrl.radius=clamp(ctrl.radius*pinchDist/d,14,150);
    pinchDist=d;
  }
  applyCam();
});
const drop=e=>{ pointers.delete(e.pointerId); pinchDist=0; };
el.addEventListener('pointerup',drop);
el.addEventListener('pointercancel',drop);
el.addEventListener('wheel',e=>{
  e.preventDefault(); autoRotate=false;
  ctrl.radius=clamp(ctrl.radius*(1+e.deltaY*0.001),14,150);
  applyCam();
},{passive:false});
applyCam();

addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

/* ================= animation loop ================= */
const clock=new THREE.Clock();
const m4=new THREE.Matrix4();
function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime();

  // rolling water surface
  for(const w of WTOP){
    const y=0.12*Math.sin(t*1.4 + w.x*0.33 + w.z*0.5)
          + 0.05*Math.sin(t*2.6 - w.x*0.21 + w.z*0.83);
    m4.makeTranslation(w.x,y,w.z);
    waterMesh.setMatrixAt(w.i,m4);
  }
  waterMesh.instanceMatrix.needsUpdate=true;

  // ship at anchor: gentle bob and roll
  shipGroup.position.y = 0.15*Math.sin(t*0.8);
  shipGroup.rotation.x = 0.020*Math.sin(t*0.6+1.2);
  shipGroup.rotation.z = 0.012*Math.sin(t*0.9+2.0);

  // buoy
  buoy.position.y = 0.10*Math.sin(t*1.2+2);
  buoy.rotation.z = 0.10*Math.sin(t*1.1+0.7);

  // gulls circling the harbor
  gullData.forEach((d,i)=>{
    const g=gulls[i], a=t*d.s+d.p;
    g.position.set(d.cx+Math.cos(a)*d.r, d.h+Math.sin(t*1.6+d.p)*0.7, d.cz+Math.sin(a)*d.r);
    g.rotation.y=Math.atan2(-Math.cos(a),-Math.sin(a));
    g.userData.wing.rotation.x=Math.sin(t*9+d.p*3)*0.55;
  });

  if(autoRotate){ ctrl.theta+=0.0012; applyCam(); }
  renderer.render(scene,camera);
}
animate();
</script>
</body>
</html>
```

**What you'll see:** a three-masted voxel tall ship moored by hemp ropes to bollards on a stone quay, with bellied sails, rigging, bowsprit, flags, deck cargo, and a stern cabin. Around it: a wooden pier with crates and a red-banded lighthouse, four colorful waterfront houses with stepped roofs, street lamps, trees, foam lines, a bobbing buoy, circling gulls, and a second ship on the hazy horizon. The water ripples, the ship rolls gently at anchor, and the scene slowly auto-orbits until you grab it with the mouse (drag to orbit, scroll to zoom, right-drag to pan).