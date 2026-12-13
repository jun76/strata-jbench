Here's a complete, self-contained voxel harbor scene. Everything is procedurally generated (no assets to load), rendered with Three.js from a CDN, and controllable with the mouse (drag to orbit, scroll to zoom). Save it as `harbor.html` and open it in Chrome — it renders instantly.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Voxel Harbor — A Sailing Ship Calls In</title>
<style>
  html,body{margin:0;padding:0;height:100%;overflow:hidden;background:#8ecdf2}
  canvas{display:block}
  #hud{position:fixed;top:14px;left:16px;font:13px/1.5 "Courier New",monospace;color:#fff;
       background:rgba(20,40,60,.45);padding:8px 14px;border-radius:10px;
       text-shadow:0 1px 2px rgba(0,0,0,.4);pointer-events:none;user-select:none}
  #hud b{font-size:15px}
</style>
</head>
<body>
<div id="hud"><b>⚓ Voxel Harbor</b><br>A sailing ship calls at the harbor<br>drag&nbsp;=&nbsp;orbit&nbsp;&nbsp;·&nbsp;&nbsp;scroll&nbsp;=&nbsp;zoom</div>

<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
"use strict";
if(typeof THREE==="undefined"){
  document.getElementById("hud").innerHTML="Failed to load three.js — check your internet connection.";
  throw new Error("THREE missing");
}

/* ---------------- basics ---------------- */
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x8ecdf2);
scene.fog=new THREE.Fog(0x8ecdf2,85,210);

const camera=new THREE.PerspectiveCamera(55,innerWidth/innerHeight,0.1,600);
camera.position.set(26,17,40);

const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls=new THREE.OrbitControls(camera,renderer.domElement);
controls.target.set(0,5,0);
controls.enableDamping=true; controls.dampingFactor=0.08;
controls.minDistance=10; controls.maxDistance=130;
controls.maxPolarAngle=Math.PI/2-0.04;

/* lights + sun */
scene.add(new THREE.HemisphereLight(0xbfe0ff,0x3d6b8f,0.55));
const sun=new THREE.DirectionalLight(0xfff2d8,1.05);
sun.position.set(35,55,15);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-60; sun.shadow.camera.right=60;
sun.shadow.camera.top=60;  sun.shadow.camera.bottom=-60;
sun.shadow.camera.near=1;  sun.shadow.camera.far=200;
sun.shadow.bias=-0.0004;
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun);
const sunBall=new THREE.Mesh(new THREE.SphereGeometry(6,20,20),
  new THREE.MeshBasicMaterial({color:0xffd873,fog:false}));
sunBall.position.set(57,90,24); scene.add(sunBall);

/* ---------------- voxel batch helper ---------------- */
const unitBox=new THREE.BoxGeometry(1,1,1);
const rnd=(a,b)=>a+Math.random()*(b-a);
const pick=a=>a[(Math.random()*a.length)|0];

class Batch{
  constructor(){this.items=[];}
  add(x,y,z,c,sx=1,sy=1,sz=1,rx=0){this.items.push({x,y,z,c,sx,sy,sz,rx});return this;}
  build(cast=true,receive=true,parent=scene){
    const groups=new Map();
    for(const it of this.items){
      if(!groups.has(it.c))groups.set(it.c,[]);
      groups.get(it.c).push(it);
    }
    const M=new THREE.Matrix4(),P=new THREE.Vector3(),Q=new THREE.Quaternion(),
          S=new THREE.Vector3(),E=new THREE.Euler();
    groups.forEach((list,c)=>{
      const mesh=new THREE.InstancedMesh(unitBox,new THREE.MeshLambertMaterial({color:c}),list.length);
      list.forEach((it,i)=>{
        E.set(it.rx,0,0);Q.setFromEuler(E);
        P.set(it.x,it.y,it.z);S.set(it.sx,it.sy,it.sz);
        M.compose(P,Q,S);mesh.setMatrixAt(i,M);
      });
      mesh.castShadow=cast;mesh.receiveShadow=receive;mesh.frustumCulled=false;
      parent.add(mesh);
    });
  }
}

/* ---------------- water ---------------- */
const water=new Batch();
const waterCols=[0x2e7cd1,0x2a70c2,0x3c8fe2,0x357fce,0x2a70c2];
for(let x=-36;x<=36;x++)for(let z=-36;z<=36;z++){
  if(x<=-12)continue;                                   // land
  if(x>=-2&&x<=4&&z>=-12&&z<=12)continue;               // under the ship
  if(x>=23&&x<=29&&z>=-31&&z<=-25)continue;             // island 1
  if(x>=29&&x<=33&&z>=15&&z<=19)continue;               // island 2
  water.add(x,-0.5,z,pick(waterCols));
}
water.build(false,true);

/* ---------------- land + paths ---------------- */
const world=new Batch();
const pathSet=new Set();
for(let z=-22;z<=22;z++)pathSet.add("-13,"+z);
for(let x=-14;x<=-19;x++)pathSet.add(x+",-15");
for(let x=-14;x<=-22;x++)pathSet.add(x+",1");
for(let x=-14;x<=-18;x++)pathSet.add(x+",15");
for(let x=-14;x<=-16;x++)pathSet.add(x+",-6");

for(let x=-36;x<=-12;x++)for(let z=-36;z<=36;z++){
  world.add(x,0,z, x===-12?0x8b919b:0x8a6b45);
  if(pathSet.has(x+","+z))world.add(x,1,z,0x9aa0a8);
  else world.add(x,1,z,pick([0x6fae4e,0x63a247,0x79b85a]));
}

/* ---------------- pier ---------------- */
for(let x=-11;x<=-4;x++)for(let z=-24;z<=24;z++){
  world.add(x,1,z,(x===-4||z===24||z===-24)?0x8a6234
    :pick([0xa97c42,0x9c7138,0xb08449,0x9c7138]));
}
for(let z=-24;z<=24;z+=6){
  world.add(-4,0,z,0x4a3520,0.9,1,0.9);
  world.add(-11,0,z,0x4a3520,0.9,1,0.9);
}
[-16,-2,14].forEach(z=>{                       // bollards + rope coils
  world.add(-5,2,z,0x33261a,0.8,1,0.8);
  world.add(-6,1.75,z+1,0xcbb27a,0.85,0.4,0.85);
});
[-10,8].forEach(z=>{                           // lamp posts
  world.add(-6,2,z,0x2c2c34,0.4,1,0.4);
  world.add(-6,3,z,0x2c2c34,0.4,1,0.4);
  world.add(-6,3.85,z,0xffd54a,0.8,0.7,0.8);
});
[[-9,-20],[-8,-20],[-9,-19]].forEach(p=>world.add(p[0],2,p[1],pick([0xb78948,0xa3783c,0xc29355])));
world.add(-9,3,-20,pick([0xb78948,0xa3783c]));
[[-6,-17],[-7,-17],[-6,-16]].forEach(p=>world.add(p[0],2.2,p[1],0x7c5a2e,0.9,1.4,0.9));

/* ---------------- lighthouse ---------------- */
for(let y=2;y<=9;y++)
  for(let x=-9;x<=-7;x++)for(let z=20;z<=22;z++){
    let c=(y<=4||y>7)?0xf2f0ea:0xd8442e;
    if(y===3&&x===-7&&z===21)c=0x3a2a1a;               // door
    world.add(x,y,z,c);
  }
for(let x=-10;x<=-6;x++)for(let z=19;z<=23;z++)world.add(x,10,z,0x2e2e35);
[[-10,19],[-6,19],[-10,23],[-6,23]].forEach(p=>world.add(p[0],11,p[1],0x2e2e35));
for(let x=-9;x<=-7;x++)for(let z=20;z<=22;z++)world.add(x,12,z,0x2e2e35);
world.add(-8,13,21,0x2e2e35);
world.add(-8,13.8,21,0xd8442e,0.5,0.5,0.5);

const lantern=new THREE.Mesh(unitBox,new THREE.MeshBasicMaterial({color:0xffd873,fog:false}));
lantern.scale.set(1.1,1.0,1.1); lantern.position.set(-8,11,21); scene.add(lantern);

const beamGroup=new THREE.Group();
const beamMat=new THREE.MeshBasicMaterial({color:0xffe98a,transparent:true,opacity:0.32,depthWrite:false});
const b1=new THREE.Mesh(unitBox,beamMat); b1.scale.set(6.5,0.4,0.4); b1.position.x=3.9;
const b2=new THREE.Mesh(unitBox,beamMat); b2.scale.set(6.5,0.4,0.4); b2.position.x=-3.9;
beamGroup.add(b1,b2); beamGroup.position.set(-8,11,21); scene.add(beamGroup);

/* ---------------- houses ---------------- */
function house(x0,z0,w,d,h,wall,roof,ridge,chimney){
  for(let x=x0;x<x0+w;x++)for(let z=z0;z<z0+d;z++)world.add(x,2,z,0x9c7a48); // floor
  for(let y=3;y<3+h;y++)
    for(let x=x0;x<x0+w;x++)for(let z=z0;z<z0+d;z++){
      if(!(x===x0||x===x0+w-1||z===z0||z===z0+d-1))continue;
      let c=wall;
      if(x===x0+w-1&&z===z0+((d/2)|0)&&y<5)c=0x5b3a1e;                                  // door
      else if(y===5&&x===x0+w-1&&(z===z0+1||z===z0+d-2))c=0xa8d8f0;                     // windows
      else if(y===4&&z===z0&&x===x0+2)c=0xa8d8f0;
      world.add(x,y,z,c);
    }
  let ey=3+h;
  for(let x=x0-1;x<x0+w+1;x++)for(let z=z0-1;z<z0+d+1;z++)world.add(x,ey,z,roof);      // eaves
  for(let k=1;k<=10;k++){
    const xA=x0-1+k,xB=x0+w-k,zA=z0-1+k,zB=z0+d-k;
    const last=(xB-xA)<=1; ey=3+h+k;
    for(let x=xA;x<=xB;x++)for(let z=zA;z<=zB;z++)world.add(x,ey,z,last?ridge:roof);
    if(last)break;
  }
  if(chimney)for(let y=3+h+1;y<=3+h+3;y++)world.add(x0+1,y,z0+1,0x8b919b);
}
house(-24,-18,6,6,4,0xe6d7b4,0xb0493a,0x8f3a2e,false);
house(-27,-2,6,6,4,0xc9714d,0x4f6f9e,0x3e587e,false);
house(-23,12,6,6,4,0xdcd6c8,0x8a5a3a,0x6f472c,true);   // chimney + smoke
house(-17,-8,4,4,3,0x9c7a4e,0x6e7680,0x565d66,false); // dockside hut

/* trees */
function tree(x,z){
  world.add(x,2,z,0x6e4a26); world.add(x,3,z,0x6e4a26);
  for(let dx=-1;dx<=1;dx++)for(let dz=-1;dz<=1;dz++){
    world.add(x+dx,4,z+dz,pick([0x4e8f3c,0x5aa045,0x66ab4f]));
    if(dx===0||dz===0)world.add(x+dx,5,z+dz,pick([0x55a044,0x4e8f3c,0x61a84b]));
  }
  world.add(x,6,z,0x6cb855);
}
tree(-16,-27); tree(-31,22); tree(-15,29); tree(-29,-11);

/* small islands */
for(let x=24;x<=28;x++)for(let z=-30;z<=-26;z++)world.add(x,0,z,0xe2cf9a);
for(let x=25;x<=27;x++)for(let z=-29;z<=-27;z++)world.add(x,1,z,pick([0x6fae4e,0x63a247]));
world.add(26,2,-28,0x8b919b,1.1,1.1,1.2);
for(let x=30;x<=32;x++)for(let z=16;z<=18;z++)world.add(x,0,z,0xe2cf9a);
world.add(31,1.1,17,0x8b919b,1.2,1.2,1.2);

world.build(true,true);

/* ---------------- the sailing ship ---------------- */
const ship=new Batch();
const hullD=0x6e4423,hullL=0x7a4d28,stripe=0x23262d,deckC=0xc9a05a,gun=0x8a5a2e;
for(let x=-1;x<=3;x++)for(let z=-9;z<=9;z++)ship.add(x,0,z,0xa5342a);          // red waterline
for(let x=-2;x<=4;x++)for(let z=-10;z<=10;z++)ship.add(x,1,z,hullD);
for(let x=-2;x<=4;x++)for(let z=-11;z<=11;z++)ship.add(x,2,z,hullL);
for(let x=-2;x<=4;x++)for(let z=-11;z<=11;z++){
  const edge=(x===-2||x===4||z===-11||z===11);
  ship.add(x,3,z,edge?stripe:deckC);                                            // stripe + deck
  if(edge)ship.add(x,4,z,gun);                                                  // gunwale
}
for(let x=0;x<=2;x++){ship.add(x,2,12,hullL);ship.add(x,3,12,hullL);}           // prow
ship.add(1,4,12,gun);
ship.add(1,4.6,12.6,0xe0b23c,0.45,0.45,0.45);                                   // figurehead
ship.add(1,4.3,14.2,0x4a3520,0.4,0.4,3.2);                                      // bowsprit
ship.add(1,4.85,16.2,0x4a3520,0.32,0.32,2.6,-0.18);
ship.add(1,2.6,-11.75,0x3a2a1a,0.35,3.2,0.5);                                   // rudder
for(let x=-1;x<=3;x++)for(let z=-10;z<=-9;z++)ship.add(x,4,z,deckC);            // quarterdeck
for(let x=-1;x<=3;x++)for(let z=-10;z<=-9;z++){
  let c=0x8a6534;
  if(z===-9&&(x===0||x===2))c=0xa8d8f0;
  if(z===-9&&x===1)c=0x5b3a1e;
  ship.add(x,5,z,c);                                                            // stern cabin
}
for(let x=-2;x<=4;x++)for(let z=-11;z<=-8;z++)ship.add(x,6,z,0x553819);         // cabin roof
ship.add(1,3.8,3,0x8a6534,1.8,0.6,1.8);                                         // hatches
ship.add(1,3.8,-4,0x8a6534,1.6,0.6,1.6);
ship.add(1,3.9,1,0x4a3520,0.8,0.8,0.8);                                         // capstan
const mastC=0x6b4a2a,yardC=0x4a3520,sailC=0xf4f1e6;
ship.add(1,7.75,6,mastC,0.55,8.5,0.55);                                         // fore mast
ship.add(1,8.75,0,mastC,0.6,10.5,0.6);                                          // main mast
ship.add(1,7.25,-9,mastC,0.5,5.5,0.5);                                          // mizzen
ship.add(1,11.9,6,yardC,9,0.45,0.45);
ship.add(1,13.6,0,yardC,9.5,0.45,0.45);
ship.add(1,9.2,0,yardC,9.5,0.45,0.45);
ship.add(1,9.8,-9,yardC,6,0.4,0.4);
ship.add(1,10.9,6,sailC,6.8,1.9,0.32);                                          // sails
ship.add(1,8.55,6,sailC,7.8,2.5,0.32);
ship.add(1,12.25,0,sailC,7.4,2.2,0.32);
ship.add(1,7.35,0,sailC,8.2,3.3,0.32);
ship.add(1,7.75,-9,sailC,5.4,3.5,0.32);
ship.add(1,5.6,12.6,sailC,1.6,1.1,0.28);                                        // jib
ship.add(1,6.8,11.2,sailC,2.4,1.3,0.28);
ship.add(1,8.0,9.8,sailC,3.2,1.3,0.28);
ship.add(1,9.2,8.4,sailC,3.6,1.3,0.28);
ship.add(1,10.4,7.2,sailC,2.6,1.1,0.28);
ship.add(1,14.35,0,0x3a2a1a,1.7,0.55,1.7);                                      // crow's nest

const shipGroup=new THREE.Group();
ship.build(true,true,shipGroup);
scene.add(shipGroup);

/* flag */
const flagMat=new THREE.MeshLambertMaterial({color:0xd8442e});
const flagGroup=new THREE.Group();
[[-0.6,0.55,0.9],[-1.4,0.44,0.8],[-2.05,0.34,0.7]].forEach(p=>{
  const m=new THREE.Mesh(unitBox,flagMat);
  m.scale.set(p[2],p[1],0.08); m.position.x=p[0]; m.castShadow=true; flagGroup.add(m);
});
flagGroup.position.set(1,15.0,0); scene.add(flagGroup);

/* chimney smoke */
const smokeMat=new THREE.MeshLambertMaterial({color:0xd7dde2,transparent:true,opacity:0.8});
const smokeGroup=new THREE.Group(); smokeGroup.position.set(-22,10.8,13);
const smokeParts=[];
for(let i=0;i<6;i++){const m=new THREE.Mesh(unitBox,smokeMat);m.scale.setScalar(0.5);smokeGroup.add(m);smokeParts.push(m);}
scene.add(smokeGroup);

/* water sparkles */
const spkData=[];
for(let tries=0;spkData.length<60&&tries<500;tries++){
  const x=rnd(7,34),z=rnd(-32,32);
  if(x>=23&&x<=29&&z>=-31&&z<=-25)continue;
  spkData.push({x,z,ph:rnd(0,6.28)});
}
const spk=new THREE.InstancedMesh(unitBox,new THREE.MeshBasicMaterial({color:0xcfeeff}),spkData.length);
spk.frustumCulled=false; scene.add(spk);

/* buoys */
const buoyRed=new THREE.MeshLambertMaterial({color:0xd8442e});
const buoyW=new THREE.MeshLambertMaterial({color:0xf2f0ea});
const buoyD=new THREE.MeshLambertMaterial({color:0x2e2e35});
const buoys=[];
function buoy(x,z,ph){
  const g=new THREE.Group();
  const b=new THREE.Mesh(unitBox,buoyRed);b.scale.set(0.8,0.55,0.8);b.position.y=0.28;g.add(b);
  const band=new THREE.Mesh(unitBox,buoyW);band.scale.set(0.86,0.16,0.86);band.position.y=0.6;g.add(band);
  const pole=new THREE.Mesh(unitBox,buoyD);pole.scale.set(0.14,0.7,0.14);pole.position.y=1.0;g.add(pole);
  const tip=new THREE.Mesh(unitBox,new THREE.MeshBasicMaterial({color:0xffd873}));tip.scale.set(0.22,0.22,0.22);tip.position.y=1.4;g.add(tip);
  g.position.set(x,0,z); g.userData={ph};
  g.traverse(o=>{if(o.isMesh)o.castShadow=true;});
  scene.add(g); buoys.push(g);
}
buoy(13,-9,0); buoy(19,8,2.1); buoy(9,17,4.2);

/* seagulls */
const gullMat=new THREE.MeshLambertMaterial({color:0xf5f5f0});
const beakMat=new THREE.MeshLambertMaterial({color:0xe8a33d});
const gulls=[];
function gull(cx,cz,r,sp,y,ph){
  const g=new THREE.Group();
  const body=new THREE.Mesh(unitBox,gullMat);body.scale.set(0.24,0.2,0.85);g.add(body);
  const head=new THREE.Mesh(unitBox,gullMat);head.scale.set(0.18,0.18,0.22);head.position.set(0,0.12,0.45);g.add(head);
  const beak=new THREE.Mesh(unitBox,beakMat);beak.scale.set(0.1,0.08,0.22);beak.position.set(0,0.1,0.62);g.add(beak);
  const pl=new THREE.Group(),pr=new THREE.Group();
  const wl=new THREE.Mesh(unitBox,gullMat);wl.scale.set(0.75,0.08,0.34);wl.position.set(-0.42,0.03,0);pl.add(wl);
  const wr=new THREE.Mesh(unitBox,gullMat);wr.scale.set(0.75,0.08,0.34);wr.position.set(0.42,0.03,0);pr.add(wr);
  g.add(pl);g.add(pr);
  g.userData={pl,pr,cx,cz,r,sp,y,ph};
  g.traverse(o=>{if(o.isMesh)o.castShadow=true;});
  scene.add(g); gulls.push(g);
}
gull(3,3,11,0.5,14,0); gull(3,3,15,0.38,16,2.1); gull(3,3,19,0.3,12.5,4);

/* clouds */
const cloudMat=new THREE.MeshLambertMaterial({color:0xffffff});
const clouds=[];
function cloud(x,y,z,s,v){
  const g=new THREE.Group();
  [[0,0,0,3.2,1.1,2],[1.6,0.5,0.3,1.8,0.9,1.5],[-1.7,0.4,-0.2,1.6,0.8,1.4],
   [0.4,1.0,-0.3,1.9,0.8,1.3],[-0.8,0.9,0.4,1.2,0.7,1.0]].forEach(p=>{
    const m=new THREE.Mesh(unitBox,cloudMat);
    m.position.set(p[0]*s,p[1]*s,p[2]*s);
    m.scale.set(p[3]*s,p[4]*s,p[5]*s);
    m.castShadow=true; g.add(m);
  });
  g.position.set(x,y,z); g.userData={v}; scene.add(g); clouds.push(g);
}
cloud(-40,26,-20,1.4,0.9); cloud(10,30,-30,1.1,1.2);
cloud(-10,24,25,1.6,0.7); cloud(35,28,10,1.0,1.0); cloud(-45,32,5,0.9,0.8);

/* ---------------- animation ---------------- */
const clock=new THREE.Clock();
const M4=new THREE.Matrix4(),P3=new THREE.Vector3(),Q0=new THREE.Quaternion(),S3=new THREE.Vector3();

function animate(){
  requestAnimationFrame(animate);
  const dt=clock.getDelta(),t=clock.elapsedTime;

  shipGroup.position.y=Math.sin(t*0.9)*0.15;                    // ship at rest, gently rolling
  shipGroup.rotation.z=Math.sin(t*0.7+1.2)*0.018;
  shipGroup.rotation.x=Math.sin(t*0.55)*0.012;

  flagGroup.rotation.y=Math.sin(t*2.4)*0.45;                    // pennant flutter
  flagGroup.rotation.z=Math.sin(t*3.3)*0.1;

  beamGroup.rotation.y+=dt*0.9;                                  // lighthouse beam sweep

  for(const c of clouds){c.position.x+=c.userData.v*dt;if(c.position.x>65)c.position.x=-65;}

  for(const g of gulls){                                         // circling, flapping gulls
    const u=g.userData,a=t*u.sp+u.ph;
    g.position.set(u.cx+Math.cos(a)*u.r,u.y+Math.sin(t*1.7+u.ph)*0.8,u.cz+Math.sin(a)*u.r);
    g.rotation.y=-a;
    const f=Math.sin(t*9+u.ph)*0.55;
    u.pl.rotation.z=-f; u.pr.rotation.z=f;
  }

  for(const b of buoys){                                         // bobbing buoys
    b.position.y=Math.sin(t*1.3+b.userData.ph)*0.12;
    b.rotation.z=Math.sin(t*1.1+b.userData.ph)*0.07;
  }

  smokeParts.forEach((m,i)=>{                                    // rising chimney smoke
    const cyc=(t*0.55+i*0.62)%3.2;
    m.position.set(-cyc*0.35,cyc,0);
    m.scale.setScalar(0.45+cyc*0.3);
  });

  spkData.forEach((s,i)=>{                                       // twinkling water
    P3.set(s.x,0.05+Math.sin(t*1.8+s.ph)*0.06,s.z);
    S3.set(0.7,0.1,0.7);
    M4.compose(P3,Q0,S3);
    spk.setMatrixAt(i,M4);
  });
  spk.instanceMatrix.needsUpdate=true;

  controls.update();
  renderer.render(scene,camera);
}
animate();

addEventListener("resize",()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:**
- **The ship** — full-rigged voxel sailing vessel with red waterline, black stripe, three masts with square sails and a jib, bowsprit, figurehead, stern cabin, quarterdeck, crow's nest, and a fluttering pennant. It rolls gently at anchor alongside the pier.
- **The harbor** — wooden pier with mooring posts, bollards, rope coils, lamp posts, crates and barrels; a red-and-white striped lighthouse with a glowing lantern and sweeping beam; four houses with a smoking chimney; trees; cobblestone paths.
- **Life** — circling seagulls, drifting clouds casting moving shadows, bobbing buoys, twinkling water, and two small sandy islands offshore.

**Notes:**
- Everything runs off two CDN scripts (Three.js + OrbitControls), so it needs an internet connection the first time you open it — after that Chrome may cache it.
- All geometry is generated in code (~10k voxels via `InstancedMesh`, so it stays fast). No models or textures to load, which is why it appears immediately.