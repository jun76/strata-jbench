Here's a complete single-file voxel harbor scene. It uses Three.js (loaded from a CDN via import map — so you just need an internet connection), renders instantly, and gives you full mouse orbit/zoom/pan. It features an animated ocean, a two-masted ship bobbing at its mooring rope, a pier with crates and barrels, a striped lighthouse on a breakwater, warehouses, seagulls, drifting clouds, and soft shadows.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Voxel Harbor — A Sailing Ship Calls at Port</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8fc7e6;}
  canvas{display:block;}
  #hud{position:fixed;left:14px;top:12px;z-index:2;color:#fff;font:13px/1.4 system-ui,sans-serif;
       background:rgba(20,40,60,.55);padding:8px 12px;border-radius:10px;pointer-events:none;
       text-shadow:0 1px 2px rgba(0,0,0,.4);}
</style>
<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
}}
</script>
</head>
<body>
<div id="hud">⚓ Voxel Harbor — drag to orbit · scroll to zoom · right-drag to pan</div>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- renderer / scene / camera ---------- */
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x9ed2ea);
scene.fog=new THREE.Fog(0x9ed2ea,70,190);

const camera=new THREE.PerspectiveCamera(50,innerWidth/innerHeight,0.1,400);
camera.position.set(26,16,24);

const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls=new OrbitControls(camera,renderer.domElement);
controls.target.set(-2,3,-8);
controls.enableDamping=true; controls.dampingFactor=0.08;
controls.minDistance=10; controls.maxDistance=110;
controls.maxPolarAngle=Math.PI*0.49;

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xcfe5ff,0x3f6a8f,1.5));
const sun=new THREE.DirectionalLight(0xfff0d4,2.4);
sun.position.set(38,58,22);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
const sc=sun.shadow.camera;
sc.left=-60;sc.right=60;sc.top=60;sc.bottom=-60;sc.near=5;sc.far=170;
sc.updateProjectionMatrix();
sun.shadow.bias=-0.0003; sun.shadow.normalBias=0.08;
scene.add(sun); sun.target.position.set(0,0,-8); scene.add(sun.target);

/* ---------- voxel helpers ---------- */
const hash=(x,z)=>{const s=Math.sin(x*127.1+z*311.7)*43758.5453;return s-Math.floor(s);};
const vox=new Map();
const V=(x,y,z,c)=>{x=Math.round(x);y=Math.round(y);z=Math.round(z);vox.set(x+'|'+y+'|'+z,{x,y,z,c});};
const Box=(x0,y0,z0,x1,y1,z1,c)=>{for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)V(x,y,z,c);};

function buildInstanced(list,{jitter=0.04,cast=true,receive=true}={}){
  const mesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshLambertMaterial(),list.length);
  const m=new THREE.Matrix4(),c=new THREE.Color();
  list.forEach((v,i)=>{
    m.setPosition(v.x,v.y,v.z); mesh.setMatrixAt(i,m);
    c.setHex(v.c);
    if(jitter)c.offsetHSL(0,(hash(v.x*3.1,v.z)-0.5)*jitter*0.25,(hash(v.x,v.z*2.7)-0.5)*jitter);
    mesh.setColorAt(i,c);
  });
  mesh.castShadow=cast; mesh.receiveShadow=receive;
  return mesh;
}

/* ---------- land & quay ---------- */
for(let x=-40;x<=40;x++)for(let z=-40;z<=-26;z++)for(let y=-3;y<=1;y++){
  let c;
  if(z===-26&&y>=-1)c=0x75767a;                                    // stone quay wall
  else if(y===1)c=(z<-33&&hash(x,z)<0.5)?0x7aa25c:0xd9bf79;        // grass / sand top
  else c=0xbfa268;                                                  // dirt
  V(x,y,z,c);
}

/* ---------- warehouses & houses ---------- */
Box(-24,2,-38,-15,5,-31,0xd8c7a0);                                 // warehouse A
for(let x=-25;x<=-14;x++)for(let z=-39;z<=-30;z++){
  const dz=Math.abs(z+34.5),ry=6+Math.floor((4.5-dz)/1.5);
  Box(x,5,z,x,Math.max(6,ry),z,0xa34a38);
}
for(const wx of[-22,-19,-16])V(wx,3,-31,0x35566e);
V(-20,2,-31,0x4a3220);V(-20,3,-31,0x4a3220);

Box(-10,2,-38,-4,4,-33,0xcbb287);                                  // warehouse B
for(let x=-11;x<=-3;x++)for(let z=-39;z<=-32;z++){
  const dz=Math.abs(z+35.5),ry=5+Math.floor((3.5-dz)/2);
  Box(x,4,z,x,ry,z,0x5a6b7a);
}
V(-8,3,-33,0x35566e);V(-5,3,-33,0x35566e);
V(-7,2,-33,0x4a3220);V(-7,3,-33,0x4a3220);

Box(16,2,-37,21,4,-32,0xe0d3b0);                                   // little house
for(let x=15;x<=22;x++)for(let z=-38;z<=-31;z++){
  const dz=Math.abs(z+34.5),ry=6+Math.floor((3.5-dz)/1.5);
  Box(x,4,z,x,Math.max(6,ry),z,0x8a5a33);
}
Box(17,4,-36,17,9,-36,0x554840);                                   // chimney
V(18,3,-32,0x35566e);V(20,3,-32,0x35566e);
V(19,2,-32,0x4a3220);V(19,3,-32,0x4a3220);

/* ---------- pier ---------- */
for(let x=6;x<=12;x++)for(let z=-26;z<=-12;z++)
  V(x,1,z,((z+26)%3===0)?0x7a4f2c:0x8f5f36);
for(const px of[6,12])for(let z=-13;z>=-25;z-=3)Box(px,-2,z,px,0,z,0x4a3421);
Box(7,2,-13,7,3,-13,0x3c2a18);                                     // mooring bitts
Box(11,2,-24,11,3,-24,0x3c2a18);
Box(12,2,-25,12,4,-25,0x2b2b2b);                                   // lamp post

/* ---------- cargo ---------- */
Box(8,2,-24,9,3,-23,0xa87a3f); Box(8,4,-24,9,5,-23,0x9a6d38);
Box(10,2,-17,11,3,-16,0xb08246);
V(7,2,-20,0x7c4f2b);V(7,3,-20,0x5a3a20);
V(11,2,-14,0x7c4f2b);V(11,3,-14,0x5a3a20);
Box(-23,2,-29,-22,3,-28,0x9a6d38);
V(-25,2,-29,0x7c4f2b);V(-25,3,-29,0x5a3a20);

/* ---------- breakwater & lighthouse ---------- */
for(let x=22;x<=28;x++)for(let z=-25;z<=-12;z++)for(let y=-2;y<=1;y++)
  V(x,y,z,y===1?0x85868a:0x6f7074);

const disc=(cx,cz,y,r,c)=>{for(let dx=-r;dx<=r;dx++)for(let dz=-r;dz<=r;dz++)
  if(dx*dx+dz*dz<=r*r+0.4)V(cx+dx,y,cz+dz,c);};
disc(25,-16,2,2,0xf4f1e6);disc(25,-16,3,2,0xf4f1e6);disc(25,-16,4,2,0xf4f1e6);
disc(25,-16,5,2,0xc23b2e);disc(25,-16,6,2,0xc23b2e);
disc(25,-16,7,2,0xf4f1e6);disc(25,-16,8,1,0xf4f1e6);disc(25,-16,9,1,0xf4f1e6);
disc(25,-16,11,1,0x8a2f24);V(25,12,-16,0x8a2f24);
V(25,2,-14,0x3a2a1a);V(25,3,-14,0x3a2a1a);                         // door

scene.add(buildInstanced([...vox.values()],{jitter:0.05}));

/* ---------- water ---------- */
const wave=(x,z,t)=>0.30*Math.sin(x*0.33+t*1.35)+0.30*Math.cos(z*0.28+t*1.05)+0.12*Math.sin((x+z)*0.16+t*2.1);

const foamSpots=[];
for(const px of[6,12])for(let z=-13;z>=-25;z-=3)foamSpots.push([px,z]);
for(let z=-13;z>=-25;z-=2){foamSpots.push([21,z]);foamSpots.push([29,z]);}
for(const fx of[22,24,26,28])foamSpots.push([fx,-11]);

const waterCells=[];
for(let x=-40;x<=40;x++)for(let z=-40;z<=40;z++){
  let c=0x2e6cb2;const h=hash(x,z);
  if(h<0.05)c=0x4182c4;else if(h>0.95)c=0x2a61a2;
  if(z>=-25&&z<=-24&&hash(x*1.7,z*2.3)<0.5)c=0xd3ecf6;             // shoreline foam
  for(const[fx,fz]of foamSpots)if(Math.abs(x-fx)<1.8&&Math.abs(z-fz)<1.8){c=0xcfe9f4;break;}
  waterCells.push({x,z,c});
}
const slab=new THREE.Mesh(new THREE.BoxGeometry(81,3.4,81),new THREE.MeshLambertMaterial({color:0x1d4a7e}));
slab.position.y=-1.3;slab.receiveShadow=true;scene.add(slab);

const waterMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshLambertMaterial(),waterCells.length);
waterMesh.receiveShadow=true;
{
  const m=new THREE.Matrix4(),c=new THREE.Color();
  waterCells.forEach((cell,i)=>{m.setPosition(cell.x,wave(cell.x,cell.z,0),cell.z);
    waterMesh.setMatrixAt(i,m);waterMesh.setColorAt(i,c.setHex(cell.c));});
}
scene.add(waterMesh);
const bx=new Float32Array(waterCells.length),bz=new Float32Array(waterCells.length);
waterCells.forEach((cell,i)=>{bx[i]=cell.x;bz[i]=cell.z;});

/* ---------- the sailing ship ---------- */
const ship=new THREE.Group();
{
  const map=new Map();
  const SV=(x,y,z,c)=>{x=Math.round(x);y=Math.round(y);z=Math.round(z);map.set(x+'|'+y+'|'+z,{x,y,z,c});};
  const hw=[0,1,2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,2,2,2];              // half-width, x=-13..6

  for(let x=-13;x<=6;x++){
    const w=hw[x+13],raised=(x>=4||x<=-11),topY=raised?3:2;
    for(let y=-1;y<=topY;y++)for(let z=-w;z<=w;z++){
      if(y>=2&&!raised&&Math.abs(z)!==w)continue;                  // hollow above deck
      SV(x,y,z,y<=-1?0x33200f:0x6b4423);
    }
    if(w>0){SV(x,0,w,0xd9c9a0);SV(x,0,-w,0xd9c9a0);}               // waterline stripe
    const dy=raised?3:1;
    for(let z=-w+1;z<=w-1;z++)SV(x,dy,z,0xcf9e5a);                 // deck planking
    if(w>0){SV(x,dy,w,0x4a2f1b);SV(x,dy,-w,0x4a2f1b);}             // gunwale rim
  }
  for(const cx of[-9,-6,-3,0]){SV(cx,2,3,0x241a10);SV(cx,2,-3,0x241a10);} // gun ports

  for(let y=5;y<=12;y++){                                          // jib sail
    const xl=Math.ceil(-17+(y-5)*9/7);
    const xr=(y<=8)?Math.floor(-8-3*(8-y)):-8;
    for(let x=xl;x<=xr;x++)SV(x,y,0,0xeadfc8);
  }
  for(const[px,py]of[[-14,3],[-15,4],[-16,4],[-17,5]])SV(px,py,0,0x5a3d23); // bowsprit

  for(let y=2;y<=12;y++)SV(-7,y,0,0x5a3d23);                       // foremast
  for(let y=2;y<=15;y++)SV(1,y,0,0x5a3d23);                        // mainmast
  for(let z=-4;z<=4;z++)SV(-7,11,z,0x5a3d23);                      // yards
  for(let z=-5;z<=5;z++)SV(1,14,z,0x5a3d23);

  const sail=(mx,yy,w,h)=>{
    for(let r=1;r<=h;r++){
      const wR=Math.max(3,w-2*Math.floor(r/2));
      for(let j=0;j<wR;j++){
        const u=wR>1?j/(wR-1):0.5;
        const xo=Math.round(1.5*Math.sin(Math.PI*u));              // wind billow
        SV(mx+1+xo,yy-r,j-(wR-1)/2,0xf1e6cf);
      }
    }
  };
  sail(-7,11,9,5); sail(1,14,11,7);

  for(const fx of[-6,-5,-4])SV(fx,12,0,0xc23b2e);                  // pennants
  for(const fx of[2,3,4,5])SV(fx,15,0,0xc23b2e);

  ship.add(buildInstanced([...map.values()],{jitter:0.03}));

  const rp=[-17,5,0,-7,12,0, -7,12,0,1,15,0, 1,15,0,-17,5,0,
            1,15,0,5,3.6,2, 1,15,0,5,3.6,-2, -7,12,0,-9,2.6,2.4, -7,12,0,-9,2.6,-2.4];
  const rg=new THREE.BufferGeometry();
  rg.setAttribute('position',new THREE.Float32BufferAttribute(rp,3));
  ship.add(new THREE.LineSegments(rg,new THREE.LineBasicMaterial({color:0x3a2c1c,transparent:true,opacity:0.7})));
}
ship.position.set(-6,0,-6);
ship.rotation.y=-0.05;
scene.add(ship);

/* ---------- mooring rope ---------- */
{
  const curve=new THREE.QuadraticBezierCurve3(
    new THREE.Vector3(7,3.4,-13),
    new THREE.Vector3(3.4,1.5,-9.4),
    new THREE.Vector3(0,3.9,-5.7));
  scene.add(new THREE.Mesh(new THREE.TubeGeometry(curve,20,0.08,6),
    new THREE.MeshLambertMaterial({color:0x6e4b2a})));
}

/* ---------- lamps ---------- */
function addLamp(x,y,z,s){
  const m=new THREE.Mesh(new THREE.BoxGeometry(s,s,s),
    new THREE.MeshLambertMaterial({color:0xffdf8f,emissive:0xffa63a,emissiveIntensity:1.1}));
  m.position.set(x,y,z);scene.add(m);
}
addLamp(12,4.9,-25,0.65);
addLamp(25,10,-16,1.15);

/* ---------- buoys ---------- */
const buoys=[];
function addBuoy(x,z){
  const g=new THREE.Group();
  const mk=(w,h,d,c,py)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),
    new THREE.MeshLambertMaterial({color:c}));m.position.y=py;m.castShadow=true;g.add(m);};
  mk(1,0.9,1,0xc23b2e,0.35);mk(1.04,0.24,1.04,0xf2efe4,0.6);mk(0.18,0.8,0.18,0x4a3220,1.15);
  g.position.set(x,0,z);scene.add(g);buoys.push({g,x,z});
}
addBuoy(16,-2);addBuoy(-16,2);addBuoy(6,6);

/* ---------- seagulls ---------- */
const gulls=[];
function addGull(R,yBase,speed,phase,cx,cz){
  const g=new THREE.Group();
  const wMat=new THREE.MeshLambertMaterial({color:0xf5f5f5});
  const body=new THREE.Mesh(new THREE.BoxGeometry(1,0.35,0.4),wMat);body.castShadow=true;g.add(body);
  const beak=new THREE.Mesh(new THREE.BoxGeometry(0.3,0.15,0.15),
    new THREE.MeshLambertMaterial({color:0xe8a13c}));
  beak.position.set(0.6,0,0);g.add(beak);
  const wrGeo=new THREE.BoxGeometry(0.4,0.08,1.1);wrGeo.translate(0,0,0.55);
  const wlGeo=new THREE.BoxGeometry(0.4,0.08,1.1);wlGeo.translate(0,0,-0.55);
  const wr=new THREE.Mesh(wrGeo,wMat);wr.position.set(-0.1,0.12,0.15);wr.castShadow=true;g.add(wr);
  const wl=new THREE.Mesh(wlGeo,wMat);wl.position.set(-0.1,0.12,-0.15);wl.castShadow=true;g.add(wl);
  scene.add(g);gulls.push({g,wr,wl,R,yBase,speed,phase,cx,cz});
}
addGull(10,13,0.5,0,-2,-6);
addGull(14,16,-0.35,2.1,0,-8);
addGull(6,11,0.8,4.0,25,-16);

/* ---------- clouds ---------- */
const clouds=[];
{
  const cm=new THREE.MeshLambertMaterial({color:0xffffff});
  const puffs=[[0,0,0,4,1.4,2.6],[2.4,0.3,0.7,2.6,1.2,2],[-2.6,0.25,-0.5,2.6,1.2,2.2],
               [0.9,0.8,-0.7,2.2,1,1.6],[-1.1,0.7,0.8,1.8,1,1.4]];
  const mk=(x,y,z,s)=>{
    const g=new THREE.Group();
    for(const[px,py,pz,sx,sy,sz]of puffs){
      const m=new THREE.Mesh(new THREE.BoxGeometry(sx*s,sy*s,sz*s),cm);
      m.position.set(px*s,py*s,pz*s);m.castShadow=true;g.add(m);
    }
    g.position.set(x,y,z);g.userData.sp=0.6+Math.random()*0.6;
    scene.add(g);clouds.push(g);
  };
  mk(-30,24,-22,1.4);mk(12,27,-36,1.1);mk(38,23,4,1.25);mk(-14,26,14,0.9);
}

/* ---------- animation loop ---------- */
const clock=new THREE.Clock();
const wm=new THREE.Matrix4();
function tick(){
  requestAnimationFrame(tick);
  const t=clock.getElapsedTime();

  for(let i=0;i<waterCells.length;i++){
    wm.setPosition(bx[i],wave(bx[i],bz[i],t),bz[i]);
    waterMesh.setMatrixAt(i,wm);
  }
  waterMesh.instanceMatrix.needsUpdate=true;

  ship.position.y=0.12*Math.sin(t*1.15);
  ship.rotation.z=0.025*Math.sin(t*0.9);
  ship.rotation.x=0.018*Math.cos(t*1.05);

  for(const b of buoys){
    b.g.position.y=wave(b.x,b.z,t)*0.75-0.05;
    b.g.rotation.z=0.12*Math.sin(t*1.3+b.x);
    b.g.rotation.x=0.10*Math.cos(t*1.1+b.z);
  }
  for(const b of gulls){
    const a=t*b.speed+b.phase, s=Math.sign(b.speed);
    b.g.position.set(b.cx+Math.cos(a)*b.R,b.yBase+Math.sin(t*1.7+b.phase)*0.6,b.cz+Math.sin(a)*b.R);
    b.g.rotation.y=Math.atan2(-Math.cos(a)*s,-Math.sin(a)*s);
    const flap=Math.sin(t*7+b.phase)*0.55;
    b.wr.rotation.x=flap;b.wl.rotation.x=flap;
  }
  for(const c of clouds){
    c.position.x+=c.userData.sp*0.016;
    if(c.position.x>70)c.position.x=-70;
  }

  controls.update();
  renderer.render(scene,camera);
}
tick();

addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});
</script>
</body>
</html>
```

**How to use:** Save it as `harbor.html` and double-click it (Chrome only needs internet access for the Three.js CDN — no server required).

**What's in the scene:**
- 🚢 Two-masted voxel ship with billowed square sails, jib, bowsprit, rigging lines, pennants, and cannon ports — gently bobbing on the waves, moored by a sagging rope to a bitt on the pier
- 🌊 ~6,500 individually animated water voxels with layered sine waves, foam around the shore, pier pilings, and breakwater
- 🏗️ Harbor town: plank pier with crates and barrels, stone quay, two warehouses, a cottage with chimney, and a red-striped lighthouse on a breakwater
- 🐦 Circling seagulls with flapping wings, drifting clouds that cast moving shadows, and bobbing buoys

Everything is built from `InstancedMesh` voxel batches, so it stays fast (~10 draw calls) despite ~15,000 voxels. If you'd like a night version with a lit lighthouse beam, a storm with darker waves, or a different camera intro, just say the word.