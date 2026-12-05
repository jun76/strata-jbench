Here's the complete scene — save it as an `.html` file and open it in Chrome (it loads Three.js from a CDN, so it needs an internet connection). Everything is procedural voxels: animated water, a bobbing three-masted ship, stone quay, warehouses, a striped lighthouse, pier, crates, gulls, drifting clouds, and an island.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>A Sailing Ship Calling at a Harbor — Voxel Art</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#87CEEB;}
  #ui{position:fixed;top:14px;left:14px;z-index:2;font-family:system-ui,sans-serif;
      color:#fff;background:rgba(20,40,60,.55);padding:10px 14px;border-radius:10px;
      font-size:13px;line-height:1.55;pointer-events:none;backdrop-filter:blur(4px);}
  #ui b{font-size:16px;}
</style>
</head>
<body>
<div id="ui"><b>⛵ A Sailing Ship Calling at a Harbor</b><br>
Drag to orbit &nbsp;·&nbsp; scroll to zoom &nbsp;·&nbsp; right-drag to pan</div>

<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
}}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------------- scene / renderer / camera ---------------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9BD4EC);
scene.fog = new THREE.Fog(0x9BD4EC, 90, 230);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 600);
camera.position.set(28, 19, -34);

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 10;
controls.maxDistance = 160;

scene.add(new THREE.HemisphereLight(0xCFEBFA, 0x2E6E8E, 0.85));
const sun = new THREE.DirectionalLight(0xFFEFD4, 2.1);
sun.position.set(-45, 85, -55);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left:-85, right:85, top:85, bottom:-85, near:10, far:260 });
sun.shadow.bias = -0.0005;
scene.add(sun);

/* ---------------- palette + voxel helpers ---------------- */
const S = [];   // static harbor voxels
const SH = [];  // ship voxels (local coords, ship group)
const W = [];   // water voxels

const HULL=0x5C3A21, RED=0x9E2B25, DECK=0xC9A063, MAST=0x7A5230, DWOOD=0x4F351F,
      SAIL=0xF3EBDA, SAIL_SH=0xDDD2BC, GOLD=0xE8B84B,
      STONE1=0x9C9C96, STONE2=0x8A8A82, STONE3=0x77776F, TOPC=0xA9A9A1,
      BRICK=0xA3503C, ROOF=0x4E5468, WHITE2=0xEDE4D3, ROOF2=0xC05B3E,
      DOOR=0x5A3A20, GLASS=0x7FB2D9, WOOD=0x8A5A2B, WOOD2=0x7A4E24,
      LH_WHITE=0xF2EFE4, LH_RED=0xD23B2E, LAMP=0xFFD34D, DARK=0x3A3A3A,
      CRATE=0xC49A5A, BARREL=0x7A4A26, BARREL_BAND=0x4A2C14,
      SAND=0xD9C68F, LEAF=0x3E7C40, LEAF_D=0x2F6234,
      W1=0x1B6B93, W2=0x2E86AB, W3=0x3FA7D6, FOAM=0x8FD1E3;

function fill(list,x0,x1,y0,y1,z0,z1,c){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)
    list.push([x,y,z,c]);
}
function disc(list,cx,cz,y,r,c){
  const R=Math.ceil(r);
  for(let dx=-R;dx<=R;dx++)for(let dz=-R;dz<=R;dz++)
    if(dx*dx+dz*dz<=r*r) list.push([cx+dx,y,cz+dz,c]);
}
const pick = a => a[Math.floor(Math.random()*a.length)];

/* ---------------- the ship (local coords, y=0 = waterline) ---------------- */
function hw(x){ if(x<=-11)return 2; if(x<=8)return 3; if(x===9)return 2; if(x===10)return 1; return 0; }
for(let x=-11;x<=10;x++){
  const w=hw(x); if(w<=0)continue;
  fill(SH,x,x,1,1,-w,w,RED);                       // red underbelly
  fill(SH,x,x,2,2,-w,w,HULL);                      // hull sides
  fill(SH,x,x,3,3,-w,-w,HULL);
  fill(SH,x,x,3,3, w, w,HULL);
  fill(SH,x,x,3,3,-(w-1),w-1,DECK);                // deck
}
for(let x=-10;x<=10;x++){                          // bulwarks
  const w=hw(x); if(w<=0)continue;
  fill(SH,x,x,4,4,-w,-w,HULL);
  fill(SH,x,x,4,4, w, w,HULL);
}
fill(SH,11,11,1,5,0,0,HULL); SH.push([11,6,0,GOLD]);        // stem post
fill(SH,12,13,4,4,0,0,MAST); fill(SH,14,17,5,5,0,0,MAST);   // bowsprit
SH.push([18,5,0,GOLD]);
for(let z=-2;z<=2;z++)for(let y=4;y<=6;y){}
for(let z=-2;z<=2;z++)for(let y=4;y<=6;y++)                  // sterncastle + windows
  SH.push([-11,y,z,(y===5&&Math.abs(z)<=1)?GOLD:HULL]);
fill(SH,-10,-9,4,6,-2,2,HULL);
SH.push([-12,5,0,GOLD]); SH.push([-12,6,0,DARK]);            // stern lantern

fill(SH,5,5,4,15,0,0,MAST);                               // foremast
fill(SH,-1,-1,4,17,0,0,MAST);                             // mainmast
fill(SH,-8,-8,4,12,0,0,MAST);                             // mizzen
SH.push([5,16,0,RED]);                                   // fore pennant

function rig(mx,yardY,half,h){                           // yards + hanging sails
  fill(SH,mx,mx,yardY,yardY,-(half+1),-1,DWOOD);
  fill(SH,mx,mx,yardY,yardY, 1,half+1,DWOOD);
  const sx=mx-1;
  for(let r=1;r<=h;r++){
    const w=Math.max(1,half-Math.floor((r-1)/2));
    fill(SH,sx,sx,yardY-r,yardY-r,-w,w, r===h?SAIL_SH:SAIL);
  }
}
rig(5,13,4,4);  rig(5,8,3,3);
rig(-1,15,4,4); rig(-1,10,4,4);
rig(-8,11,3,3);

fill(SH,7,7,4,5,0,0,DWOOD); SH.push([7,6,0,MAST]);       // capstan
fill(SH,-6,-6,4,5,-1,-1,BARREL); fill(SH,-6,-6,4,5,1,1,BARREL);
fill(SH,3,3,4,4,-1,-1,CRATE); fill(SH,8,8,4,4,0,0,CRATE);

/* ---------------- harbor (world coords) ---------------- */
fill(S,-28,28,0,2,6,19,STONE2);                          // quay mass
for(let x=-28;x<=28;x++)for(let y=0;y<=2;y++)            // stone face
  S.push([x,y,5,pick([STONE1,STONE2,STONE3])]);
fill(S,-28,28,3,3,5,19,TOPC);                            // quay top
for(const bx of [-24,-16,-8,0,8,16,24]){                 // bollards
  S.push([bx,4,6,DARK]); S.push([bx,5,6,DARK]);
}

for(let x=-8;x<=6;x++)for(let y=4;y<=10;y++)for(let z=9;z<=17;z++){   // warehouse 1
  if(!(x===-8||x===6||z===9||z===17||y===4)) continue;
  let c=BRICK;
  if(y===4)c=STONE3;
  if(z===9){
    if(x>=-1&&x<=1&&y>=4&&y<=7)c=DOOR;
    else if((x===-6||x===-5||x===3||x===4)&&y>=6&&y<=8)c=GLASS;
  }else if((x===-8||x===6)&&(z===11||z===15)&&y>=6&&y<=7)c=GLASS;
  S.push([x,y,z,c]);
}
for(let z=9;z<=17;z++) fill(S,-8,6,11,11+(3-Math.abs(z-13)),z,z,ROOF); // gable roof
fill(S,4,4,13,15,15,15,0x6E6E66);                                       // chimney

for(let x=12;x<=20;x++)for(let y=4;y<=8;y++)for(let z=10;z<=16;z++){    // warehouse 2
  if(!(x===12||x===20||z===10||z===16||y===4)) continue;
  let c=WHITE2;
  if(y===4)c=STONE3;
  if(z===10&&x>=15&&x<=17&&y>=4&&y<=6)c=DOOR;
  if((x===12||x===20)&&z===13&&y>=6&&y<=7)c=GLASS;
  S.push([x,y,z,c]);
}
for(let z=10;z<=16;z++) fill(S,12,20,9,9+(3-Math.abs(z-13)),z,z,ROOF2);

disc(S,-22,13,4,3.2,STONE2); disc(S,-22,13,5,3.2,STONE2);               // lighthouse
for(let y=6;y<=16;y++)
  disc(S,-22,13,y,1.7,(Math.floor((y-6)/2)%2===0)?LH_WHITE:LH_RED);
disc(S,-22,13,17,2.4,DARK);
for(let y=18;y<=20;y++) disc(S,-22,13,y,1.3,LAMP);
disc(S,-22,13,21,2.2,LH_RED);
S.push([-22,22,13,DARK]);
const lamp=new THREE.PointLight(0xFFC46B,60,45);
lamp.position.set(-22,19,13);
scene.add(lamp);

for(let x=-17;x<=-15;x++)for(let z=-7;z<=4;z++)                          // pier
  S.push([x,3,z,pick([WOOD,WOOD2])]);
fill(S,-17,-15,2,2,-7,4,DWOOD);
for(const px of [-17,-15])for(const pz of [-7,-3,0,4])
  fill(S,px,px,0,1,pz,pz,DWOOD);

fill(S,9,10,4,4,7,8,CRATE); S.push([10,5,8,CRATE]);                      // cargo
for(const bx of [13,14]){ S.push([bx,4,6,BARREL]); S.push([bx,5,6,BARREL_BAND]); }
S.push([3,4,7,CRATE]); S.push([3,5,7,CRATE]); S.push([-12,4,7,CRATE]);

disc(S,34,-24,1,3.4,SAND); disc(S,34,-24,2,2.9,SAND); disc(S,34,-24,3,2.2,SAND); // island
fill(S,34,34,4,6,-24,-24,DWOOD);
disc(S,34,-24,7,2.4,LEAF); disc(S,34,-24,8,2.0,LEAF_D); disc(S,34,-24,9,1.2,LEAF);
S.push([34,10,-24,LEAF_D]);

/* ---------------- instanced meshes ---------------- */
const boxGeo = new THREE.BoxGeometry(1,1,1);
function makeMesh(list,parent,cast=true,recv=true){
  const mesh=new THREE.InstancedMesh(boxGeo,new THREE.MeshLambertMaterial(),list.length);
  const d=new THREE.Object3D(), c=new THREE.Color();
  for(let i=0;i<list.length;i++){
    const v=list[i];
    d.position.set(v[0],v[1],v[2]); d.updateMatrix();
    mesh.setMatrixAt(i,d.matrix);
    c.set(v[3]).multiplyScalar(0.93+Math.random()*0.14);
    mesh.setColorAt(i,c);
  }
  mesh.castShadow=cast; mesh.receiveShadow=recv;
  parent.add(mesh);
  return mesh;
}
makeMesh(S,scene);

const shipGroup=new THREE.Group();
scene.add(shipGroup);
makeMesh(SH,shipGroup);

const flagG=new THREE.Group();                       // waving pennant
flagG.position.set(-1,18,0);
const flagMat=new THREE.MeshLambertMaterial({color:0xD23B2E});
[[0.7,0,0],[1.6,0.08,0],[2.5,0,0]].forEach(p=>{
  const b=new THREE.Mesh(new THREE.BoxGeometry(1,0.55,0.14),flagMat);
  b.position.set(p[0],p[1],p[2]); b.castShadow=true; flagG.add(b);
});
const tip=new THREE.Mesh(new THREE.BoxGeometry(0.5,0.4,0.12),
                         new THREE.MeshLambertMaterial({color:GOLD}));
tip.position.set(3.2,0,0); tip.castShadow=true; flagG.add(tip);
shipGroup.add(flagG);

for(let x=-45;x<=45;x++)for(let z=-40;z<=4;z++){     // water
  const n=Math.random();
  W.push({x,z,c:n<0.03?FOAM:n<0.45?W2:n<0.85?W1:W3});
}
const waterMesh=new THREE.InstancedMesh(boxGeo,new THREE.MeshLambertMaterial(),W.length);
{
  const d=new THREE.Object3D(), c=new THREE.Color();
  for(let i=0;i<W.length;i++){
    d.position.set(W[i].x,0,W[i].z); d.updateMatrix();
    waterMesh.setMatrixAt(i,d.matrix);
    c.set(W[i].c); waterMesh.setColorAt(i,c);
  }
}
waterMesh.receiveShadow=true;
scene.add(waterMesh);

/* ---------------- extras: gulls, clouds, buoy ---------------- */
const gulls=[];
function addGull(x,y,z,ph){
  const g=new THREE.Group();
  g.add(new THREE.Mesh(new THREE.BoxGeometry(0.9,0.35,0.45),
        new THREE.MeshLambertMaterial({color:0xF7F7F7})));
  const beak=new THREE.Mesh(new THREE.BoxGeometry(0.28,0.16,0.16),
        new THREE.MeshLambertMaterial({color:0xF5A623}));
  beak.position.set(0.55,0.02,0); g.add(beak);
  g.position.set(x,y,z); scene.add(g);
  gulls.push({g,x,y,z,ph});
}
addGull(-6,7,-16,0); addGull(14,9,-8,2.1); addGull(-20,8,-22,4.2);

const clouds=[];
const cloudMat=new THREE.MeshLambertMaterial({color:0xFFFFFF});
function addCloud(x,y,z,s){
  const g=new THREE.Group();
  [[0,0,0,6,2,3],[3,0.5,1,3,1.6,2.2],[-3,0.4,-0.6,3.4,1.6,2.4],[1,1.1,-0.4,3,1.4,2]]
  .forEach(p=>{
    const b=new THREE.Mesh(new THREE.BoxGeometry(p[3],p[4],p[5]),cloudMat);
    b.position.set(p[0],p[1],p[2]); b.castShadow=true; g.add(b);
  });
  g.position.set(x,y,z); g.scale.setScalar(s); scene.add(g);
  clouds.push({g,speed:0.6+Math.random()*0.5});
}
addCloud(-35,27,-18,1.5); addCloud(12,31,-32,1.9); addCloud(42,25,-2,1.2);

const buoy=new THREE.Group();
{
  buoy.add(new THREE.Mesh(new THREE.BoxGeometry(0.9,0.9,0.9),
           new THREE.MeshLambertMaterial({color:0xD23B2E})));
  const m=new THREE.Mesh(new THREE.BoxGeometry(0.5,0.5,0.5),
           new THREE.MeshLambertMaterial({color:0xF7F7F7}));
  m.position.y=0.7; buoy.add(m);
  buoy.position.set(15,0.5,-5); scene.add(buoy);
}

/* ---------------- animation loop ---------------- */
const clock=new THREE.Clock();
const dummy=new THREE.Object3D();

function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime();

  for(let i=0;i<W.length;i++){                          // waves
    const wv=W[i];
    const y=0.05+Math.sin(t*1.5+wv.x*0.32+wv.z*0.18)*0.12
               +Math.cos(t*1.1+wv.z*0.4+wv.x*0.1)*0.08;
    dummy.position.set(wv.x,y,wv.z);
    dummy.rotation.set(0,0,0);
    dummy.updateMatrix();
    waterMesh.setMatrixAt(i,dummy.matrix);
  }
  waterMesh.instanceMatrix.needsUpdate=true;

  shipGroup.position.y=Math.sin(t*0.9)*0.15;            // ship bob & roll
  shipGroup.rotation.z=Math.sin(t*0.7+1.2)*0.022;
  shipGroup.rotation.x=Math.sin(t*0.8+0.5)*0.012;
  flagG.rotation.y=Math.sin(t*2.3)*0.18;

  buoy.position.y=0.5+Math.sin(t*1.6+1)*0.15;
  buoy.rotation.z=Math.sin(t*1.3)*0.15;

  for(const g of gulls){
    g.g.position.y=g.y+Math.sin(t*1.2+g.ph)*0.6;
    g.g.position.x=g.x+Math.sin(t*0.25+g.ph)*3;
    g.g.rotation.y=Math.sin(t*0.25+g.ph+1.57)*0.35;
  }
  for(const c of clouds){
    c.g.position.x+=c.speed*0.016;
    if(c.g.position.x>90)c.g.position.x=-90;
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

A few notes on what you get:

- **The ship**: hull with red waterline stripe, bulwarks, deck cargo, three masts with yards and hanging sails, bowsprit, sterncastle with golden transom windows, a capstan, and a red pennant waving at the masthead. It bobs and rolls on the swell.
- **The harbor**: stone quay with mooring bollards, two warehouses (brick + whitewashed with gable roofs), a red/white striped lighthouse with a lit lamp room, a wooden pier with posts, crates and barrels, and a small island with a palm-like tree on the horizon.
- **Motion**: ~4,000 animated water voxels with layered sine waves, drifting clouds that cast moving shadows, bobbing gulls and buoy.
- **Performance**: everything is rendered via `InstancedMesh`, so the whole scene is just a handful of draw calls.

Requires internet on load for the Three.js CDN. If you'd like changes — night scene with the lighthouse sweeping, stormier seas, or a different ship design — just ask.