Here's a complete single-file voxel harbor scene. It uses Three.js from a CDN (so you just need internet the first time), builds everything from instanced voxels for speed, and has custom mouse/touch orbit controls. Save it as `harbor.html` and open in Chrome.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#9fd3ef}
  #c{display:block;width:100%;height:100%;touch-action:none;user-select:none}
  #hud{position:fixed;top:12px;left:12px;z-index:2;font:13px/1.5 system-ui,'Segoe UI',sans-serif;
       color:#0b3550;background:rgba(255,255,255,.72);padding:8px 12px;border-radius:10px;
       pointer-events:none;box-shadow:0 2px 8px rgba(0,0,0,.15)}
  #hud b{font-size:14px}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="hud"><b>⛵ A Sailing Ship Calling at a Harbor</b><br>
drag — orbit &nbsp;·&nbsp; wheel / pinch — zoom &nbsp;·&nbsp; right-drag — pan</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
'use strict';
const hud=document.getElementById('hud');
if(!window.THREE){hud.textContent='⚠ Could not load Three.js from the CDN — check your connection and reload.';return;}

/* ---------------- renderer / scene ---------------- */
const canvas=document.getElementById('c');
const renderer=new THREE.WebGLRenderer({canvas,antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;

const SKY=0x9fd3ef;
const scene=new THREE.Scene();
scene.background=new THREE.Color(SKY);
scene.fog=new THREE.Fog(SKY,70,180);
const camera=new THREE.PerspectiveCamera(55,innerWidth/innerHeight,0.1,600);

scene.add(new THREE.HemisphereLight(0xcfe8ff,0x33506e,0.8));
const sunLight=new THREE.DirectionalLight(0xfff0d4,0.95);
sunLight.position.set(38,62,30);
sunLight.castShadow=true;
sunLight.shadow.mapSize.set(2048,2048);
const sc=sunLight.shadow.camera;
sc.left=-80;sc.right=80;sc.top=80;sc.bottom=-80;sc.near=5;sc.far=250;
sc.updateProjectionMatrix();
sunLight.shadow.bias=-0.0004;
sunLight.shadow.normalBias=0.06;
scene.add(sunLight);

/* ---------------- voxel helpers ---------------- */
const _M=new THREE.Matrix4(),_P=new THREE.Vector3(),_Q=new THREE.Quaternion(),
      _S=new THREE.Vector3(),_C=new THREE.Color();
const jit=(hex,a)=>{_C.setHex(hex);_C.offsetHSL(0,0,(Math.random()-0.5)*a);return _C.getHex();};
const vox=(L,x,y,z,c,s)=>L.push({x,y,z,c,s:s||null});
function fill(L,x0,x1,y0,y1,z0,z1,c,j){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)
    vox(L,x,y,z,j?jit(c,j):c);}
function shell(L,x0,x1,z0,z1,y0,y1,colFn,j){
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++){
    if(!(x===x0||x===x1||z===z0||z===z1))continue;
    const c=colFn(x,y,z); if(c==null)continue;
    vox(L,x,y,z,j?jit(c,j):c);}}
function buildMesh(L,mat,cast,recv){
  const m=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),mat,L.length);
  for(let i=0;i<L.length;i++){const v=L[i];
    _P.set(v.x,v.y,v.z);_Q.identity();
    v.s?_S.set(v.s[0],v.s[1],v.s[2]):_S.set(1,1,1);
    _M.compose(_P,_Q,_S);m.setMatrixAt(i,_M);
    _C.setHex(v.c);m.setColorAt(i,_C);}
  m.instanceMatrix.needsUpdate=true;
  if(m.instanceColor)m.instanceColor.needsUpdate=true;
  m.castShadow=!!cast;m.receiveShadow=!!recv;
  return m;}
function windows(arr,c,list){
  list=list||glow;
  for(const w of arr)list.push({x:w[0],y:w[1],z:w[2],c:c});
  return new Set(arr.map(w=>w[0]+','+w[1]+','+w[2]));}

const solidMat=new THREE.MeshLambertMaterial();
const glowMat =new THREE.MeshBasicMaterial();
const water=[],solid=[],glow=[],ship=[],shipGlow=[],flag=[];
const lampLights=[];
function addLight(x,y,z,c,inten,dist,parent){
  const L=new THREE.PointLight(c,inten,dist);
  L.position.set(x,y,z);L.userData.base=inten;
  (parent||scene).add(L);lampLights.push(L);return L;}

/* ---------------- water ---------------- */
for(let x=-50;x<=50;x++)for(let z=-50;z<=50;z++){
  let c=0x2f6fae; const r=Math.random();
  if(r<0.05)c=0x275e97; else if(r>0.97)c=0x3f82c4;
  vox(water,x,0,z,jit(c,0.07));}

/* ---------------- quay ---------------- */
fill(solid,-46,30,0,1,-24,-14,0x7d828c,0.05);
fill(solid,-46,30,2,2,-24,-14,0x99a0aa,0.06);
for(const bx of [-40,-30,-10,0,10,20]){vox(solid,bx,3,-14,0x2f3540);vox(solid,bx,4,-14,0x3d4552);}

/* ---------------- pier (west, into the water) ---------------- */
fill(solid,-24,-18,2,2,-13,-1,0x8a6a3f,0.08);
for(const pz of [-12,-7,-2])for(const px of [-24,-18])vox(solid,px,1,pz,0x4a3524,0.8);
vox(solid,-20,3,-2,0x3d4552,[0.7,0.5,0.7]);           // cleat
// mooring rope from ship's stern to the cleat (with sag)
{const A=[-8,5.3,-6],B=[-20,3.3,-2];
 for(let i=0;i<=26;i++){const t=i/26;
  vox(solid, A[0]+(B[0]-A[0])*t,
             A[1]+(B[1]-A[1])*t-1.3*Math.sin(Math.PI*t),
             A[2]+(B[2]-A[2])*t, 0x3a2f22,[0.3,0.3,0.3]);}}

/* ---------------- warehouses & house ---------------- */
// Warehouse A (red brick, slate roof)
{const w=[];
 for(const x of [-42,-40,-34,-32])for(let y=6;y<=7;y++)w.push([x,y,-18]);
 for(const x of [-44,-30])for(const z of [-22,-20])for(let y=6;y<=7;y++)w.push([x,y,z]);
 const set=windows(w,0xffd27f);
 shell(solid,-44,-30,-24,-18,3,8,(x,y,z)=>{
   if(set.has(x+','+y+','+z))return null;
   if(z===-18&&x>=-38&&x<=-36&&y<=5)return 0x3b2a1a;
   return 0xa34a38;},0.05);
 fill(solid,-44,-30,9,9,-24,-18,0x565e6b,0.05);
 fill(solid,-44,-30,10,10,-23,-19,0x59616e,0.05);
 fill(solid,-44,-30,11,11,-22,-20,0x565e6b,0.05);
 fill(solid,-44,-30,12,12,-21,-21,0x4a515c,0.05);}
// Warehouse B (tan, red tile roof)
{const w=[];
 for(const x of [-10,-2])for(let y=5;y<=6;y++)w.push([x,y,-18]);
 for(const x of [-12,2])for(const z of [-22,-20])for(let y=5;y<=6;y++)w.push([x,y,z]);
 const set=windows(w,0xffd27f);
 shell(solid,-12,2,-24,-18,3,7,(x,y,z)=>{
   if(set.has(x+','+y+','+z))return null;
   if(z===-18&&x>=-6&&x<=-4&&y<=5)return 0x3b2a1a;
   return 0xc9a95c;},0.05);
 fill(solid,-12,2,8,8,-24,-18,0x7a4030,0.05);
 fill(solid,-12,2,9,9,-23,-19,0x834636,0.05);
 fill(solid,-12,2,10,10,-22,-20,0x7a4030,0.05);
 fill(solid,-12,2,11,11,-21,-21,0x6b382a,0.05);}
// House C near the lighthouse
{const w=[];
 w.push([9,5,-18],[15,5,-18]);
 for(const z of [-21,-20])for(let y=4;y<=5;y++)w.push([16,y,z]);
 const set=windows(w,0xffd27f);
 shell(solid,8,16,-23,-18,3,6,(x,y,z)=>{
   if(set.has(x+','+y+','+z))return null;
   if(z===-18&&x>=11&&x<=12&&y<=4)return 0x3b2a1a;
   return 0x9fb4c4;},0.05);
 fill(solid,8,16,7,7,-23,-18,0x6b4038,0.05);
 fill(solid,8,16,8,8,-22,-19,0x74483c,0.05);
 fill(solid,8,16,9,9,-21,-20,0x6b4038,0.05);
 for(let y=9;y<=13;y++)vox(solid,15,y,-22,0x5f5650);}

/* ---------------- lighthouse ---------------- */
shell(solid,24,28,-22,-18,3,12,(x,y,z)=>{
  if(z===-18&&x===26&&y<=4)return 0x3b2a1a;
  return (y===6||y===7||y===10)?0xc23b2e:0xeceff2;},0.03);
fill(solid,23,29,13,13,-23,-17,0x2f3540);                       // gallery
for(const cx of [24,28])for(const cz of [-22,-18])for(let y=14;y<=15;y++)vox(solid,cx,y,cz,0x2f3540);
for(const cz of [-22,-18])for(let y=14;y<=15;y++)vox(solid,26,y,cz,0x2f3540);
for(const cx of [24,28])for(let y=14;y<=15;y++)vox(solid,cx,y,-20,0x2f3540);
{const lamp=[];for(let x=25;x<=27;x++)for(let z=-21;z<=-19;z++)for(let y=14;y<=15;y++)lamp.push([x,y,z]);
 windows(lamp,0xffe08a);}
fill(solid,24,28,16,16,-22,-18,0xc23b2e,0.03);
vox(solid,26,17,-20,0x2f3540);
addLight(26,14.5,-20,0xffe0a8,0.7,34);

/* ---------------- quay lamp posts ---------------- */
for(const lx of [-16,14]){
  fill(solid,lx,lx,3,7,-16,-16,0x2f3540);
  vox(solid,lx,9,-16,0x2f3540,[0.6,0.4,0.6]);
  addLight(lx,8.6,-16,0xffc873,0.5,22);}
windows([[-16,8,-16],[14,8,-16]],0xffd9a0);

/* ---------------- buoys ---------------- */
vox(solid,10,1,8,0xd04030);vox(solid,10,2,8,0xf2f2f2,[0.7,0.7,0.7]);
vox(solid,-34,1,14,0xf2f2f2);vox(solid,-34,2,14,0xd04030,[0.7,0.7,0.7]);

/* ---------------- the sailing ship (local coords) ---------------- */
const SH={hullD:0x462c15,hull:0x6b4522,hull2:0x7d5230,deck:0xb9894d,rim:0x573a1d,
          stripe:0xe6d3a3,roof:0xb03a2e,mast:0x46331f,sail:0xf4efe3,sail2:0xe4ddcb,metal:0x2f3540};
// hull
fill(ship,-11,11,1,1,-3,3,SH.hullD,0.04);
fill(ship,-13,13,2,2,-4,4,SH.hull,0.04);
fill(ship,-14,14,3,3,-3,3,SH.hull2,0.04);
for(let x=-14;x<=14;x++){vox(ship,x,3,-4,jit(SH.stripe,0.03));vox(ship,x,3,4,jit(SH.stripe,0.03));}
for(let z=-3;z<=3;z++){vox(ship,14,3,z,jit(SH.stripe,0.03));vox(ship,-14,3,z,jit(SH.stripe,0.03));}
// deck & gunwales
fill(ship,-9,12,4,4,-3,3,SH.deck,0.05);
for(let x=-8;x<=13;x++){vox(ship,x,4,-4,jit(SH.rim,0.04));vox(ship,x,4,4,jit(SH.rim,0.04));}
for(let z=-3;z<=3;z++)vox(ship,13,4,z,jit(SH.rim,0.04));
// bowsprit
fill(ship,14,20,4,4,0,0,SH.mast,0.04);
vox(ship,21,4,0,SH.metal,[0.55,0.55,0.55]);
// stern castle (with lit windows)
{const cw=[];
 for(let z=-1;z<=1;z++)cw.push([-14,6,z]);
 for(const x of [-12,-10]){cw.push([x,6,4]);cw.push([x,6,-4]);}
 cw.push([-14,10,0]);
 const cset=windows(cw,0xffd98a,shipGlow);
 for(let y=4;y<=7;y++)for(let x=-14;x<=-9;x++)for(let z=-4;z<=4;z++){
   if(cset.has(x+','+y+','+z))continue;
   vox(ship,x,y,z,jit(0x74482a,0.04));}}
fill(ship,-14,-9,8,8,-4,4,SH.roof,0.04);
// stern lantern
vox(ship,-14,9,0,SH.metal);
vox(ship,-14,11,0,SH.metal,[0.5,0.5,0.5]);
// masts, yards, sails
function sailFill(x0,x1,y0,y1,z,mx,c){for(let x=x0;x<=x1;x++){if(x===mx)continue;
  for(let y=y0;y<=y1;y++)vox(ship,x,y,z,jit(c,0.02));}}
function yard(x0,x1,y,mx){for(let x=x0;x<=x1;x++){if(x===mx)continue;
  vox(ship,x,y,0,jit(SH.mast,0.04));}}
for(let y=5;y<=18;y++)vox(ship,0,y,0,SH.mast);                       // mainmast
yard(-5,5,14,0);  sailFill(-4,4,10,13,0,0,SH.sail);
for(let x=-2;x<=2;x++)for(let y=10;y<=13;y++)vox(ship,x,y,1,jit(SH.sail2,0.02)); // billow
yard(-3,3,17,0);  sailFill(-2,2,15,16,0,0,SH.sail);
for(let y=5;y<=13;y++)vox(ship,8,y,0,SH.mast);                       // foremast
yard(5,11,12,8);  sailFill(5,11,8,11,0,8,SH.sail);
for(let x=7;x<=9;x++)for(let y=9;y<=10;y++)vox(ship,x,y,1,jit(SH.sail2,0.02));
for(let y=9;y<=14;y++)vox(ship,-11,y,0,SH.mast);                     // mizzen
yard(-13,-9,13,-11); sailFill(-13,-9,10,12,0,-11,SH.sail);
// rigging stays (thin voxels)
function stay(ax,ay,az,bx,by,bz,n){for(let i=0;i<=n;i++){const t=i/n;
  vox(ship,ax+(bx-ax)*t,ay+(by-ay)*t,az+(bz-az)*t,0x3a3226,[0.26,0.26,0.26]);}}
stay(0,17.5,0,20,4.4,0,30);
stay(8,12.6,0,17,4.4,0,20);
// deck props
fill(ship,1,2,5,5,-1,1,0x8a5f30,0.05);                               // hatch
for(const b of [[5,-2],[5,2]]){vox(ship,b[0],5,b[1],0x7a4e2b);vox(ship,b[0],6,b[1],0x8a5f30);}
vox(ship,-3,5,-2,0xb08c4f);vox(ship,-4,5,-2,0x9a7a40);vox(ship,-3,6,-2,0xb08c4f);
vox(ship,-6,5,0,SH.rim);vox(ship,-6,6,-1,SH.rim);vox(ship,-6,6,0,SH.metal);vox(ship,-6,6,1,SH.rim);
vox(ship,-8,5,-2,SH.metal,[0.6,0.45,0.6]);                           // rope cleat
// flag (separate, pivots at masthead)
for(let i=1;i<=4;i++)for(let j=0;j<=1;j++)vox(flag,i,j,0,i===4?0xa8241e:0xd0342c);

const shipGroup=new THREE.Group();
shipGroup.add(buildMesh(ship,solidMat,true,true));
shipGroup.add(buildMesh(shipGlow,glowMat,false,false));
const flagMesh=buildMesh(flag,solidMat,true,false);
flagMesh.position.set(0,18,0);
shipGroup.add(flagMesh);
shipGroup.position.set(0,0,-4);
scene.add(shipGroup);
addLight(-14,10.5,0,0xffcf7d,0.55,16,shipGroup);

/* ---------------- assemble world meshes ---------------- */
scene.add(buildMesh(water,solidMat,false,true));
scene.add(buildMesh(solid,solidMat,true,true));
scene.add(buildMesh(glow,glowMat,false,false));

/* ---------------- sun, clouds, birds, sparkles ---------------- */
const sunMesh=new THREE.Mesh(new THREE.BoxGeometry(6,6,6),
  new THREE.MeshBasicMaterial({color:0xffdf70,fog:false}));
sunMesh.position.set(-38,44,-58);
scene.add(sunMesh);

const clouds=[];
for(const cc of [[-38,24,-26,0.55],[6,27,-40,0.38],[28,22,6,0.7]]){
  const [x,y,z]=cc,L=[];
  fill(L,x,x+9,y,y,z,z+4,0xffffff,0.03);
  fill(L,x+2,x+6,y+1,y+1,z+1,z+3,0xfbfdff,0.02);
  fill(L,x+7,x+8,y+1,y+1,z+2,z+3,0xf1f6fa,0.02);
  fill(L,x+3,x+4,y+2,y+2,z+2,z+2,0xf1f6fa,0.02);
  const m=buildMesh(L,solidMat,true,false);
  m.userData.speed=cc[3];scene.add(m);clouds.push(m);}

const birds=[];
for(const cfg of [{a0:0.3,w:0.13,R:27,y:20},{a0:3.4,w:0.10,R:33,y:23}]){
  const L=[{x:0,y:0,z:0,c:0xffffff},{x:1,y:0,z:0,c:0xeef3f6},{x:-1,y:0,z:0,c:0xeef3f6},
           {x:0,y:0,z:1,c:0xdde5ea},{x:0,y:0,z:-1,c:0xdde5ea}];
  const m=buildMesh(L,solidMat,false,false);
  m.userData=cfg;scene.add(m);birds.push(m);}

const SPK=140,spk=[];
const sparkleMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),
  new THREE.MeshBasicMaterial({color:0xd9f0ff,transparent:true,opacity:0.8}),SPK);
sparkleMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
for(let i=0;i<SPK;i++)spk.push({x:-48+Math.random()*96,z:-48+Math.random()*96,
  ph:Math.random()*6.28,base:0.6+Math.random()*0.7});
scene.add(sparkleMesh);

/* ---------------- mouse / touch controls ---------------- */
let tTheta=0.65,tPhi=1.12,tRadius=58;
const tTarget=new THREE.Vector3(0,4,-4);
let theta=tTheta,phi=tPhi,radius=tRadius;
const target=tTarget.clone();
let interacted=false,mode=null,lastPinch=0;
const pts=new Map();
const clampT=()=>{tTarget.x=Math.max(-60,Math.min(60,tTarget.x));
  tTarget.y=Math.max(0,Math.min(40,tTarget.y));
  tTarget.z=Math.max(-60,Math.min(60,tTarget.z));};

canvas.addEventListener('pointerdown',e=>{
  canvas.setPointerCapture(e.pointerId);
  pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(pts.size===1)mode=(e.button===2||e.shiftKey)?'pan':'rot';
  else if(pts.size===2){mode='pinch';
    const a=[...pts.values()];lastPinch=Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y);}
  interacted=true;});
canvas.addEventListener('pointermove',e=>{
  const p=pts.get(e.pointerId);if(!p)return;
  const dx=e.clientX-p.x,dy=e.clientY-p.y;p.x=e.clientX;p.y=e.clientY;
  if(mode==='rot'){tTheta-=dx*0.0052;tPhi=Math.max(0.12,Math.min(1.52,tPhi-dy*0.0052));}
  else if(mode==='pan'){const k=radius*0.0014;
    const right=new THREE.Vector3().setFromMatrixColumn(camera.matrix,0);
    const up=new THREE.Vector3().setFromMatrixColumn(camera.matrix,1);
    tTarget.addScaledVector(right,-dx*k).addScaledVector(up,dy*k);clampT();}
  else if(mode==='pinch'&&pts.size===2){
    const a=[...pts.values()];const d=Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y);
    if(lastPinch>0)tRadius=Math.max(14,Math.min(150,tRadius*lastPinch/d));
    lastPinch=d;}});
const endPtr=e=>{pts.delete(e.pointerId);
  mode=pts.size===1?'rot':(pts.size===0?null:mode);lastPinch=0;};
canvas.addEventListener('pointerup',endPtr);
canvas.addEventListener('pointercancel',endPtr);
canvas.addEventListener('wheel',e=>{e.preventDefault();interacted=true;
  tRadius=Math.max(14,Math.min(150,tRadius*Math.exp(e.deltaY*0.0012)));},{passive:false});
canvas.addEventListener('contextmenu',e=>e.preventDefault());

addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);});

/* ---------------- animation ---------------- */
const clock=new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const dt=Math.min(clock.getDelta(),0.05),t=clock.elapsedTime;
  if(!interacted)tTheta+=dt*0.05;
  const s=Math.min(1,dt*7);
  theta+=(tTheta-theta)*s;phi+=(tPhi-phi)*s;radius+=(tRadius-radius)*s;
  target.lerp(tTarget,s);
  camera.position.set(
    target.x+radius*Math.sin(phi)*Math.sin(theta),
    target.y+radius*Math.cos(phi),
    target.z+radius*Math.sin(phi)*Math.cos(theta));
  camera.lookAt(target);

  // ship: gentle roll, yaw and bob
  shipGroup.rotation.x=0.035*Math.sin(t*0.8);
  shipGroup.rotation.y=0.05*Math.sin(t*0.45+1.3);
  shipGroup.position.y=0.12*Math.sin(t*0.7+0.5);
  flagMesh.rotation.y=0.3*Math.sin(t*2.7)+0.12*Math.sin(t*5.3);

  // clouds drift
  for(const c of clouds){c.position.x+=c.userData.speed*dt;
    if(c.position.x>85)c.position.x=-85;}

  // gulls circling
  for(const b of birds){const u=b.userData,a=u.a0+t*u.w;
    b.position.set(u.R*Math.cos(a),u.y,-6+u.R*Math.sin(a));
    b.rotation.y=-a-Math.PI/2;}

  // twinkling water sparkles
  for(let i=0;i<SPK;i++){const d=spk[i];
    const k=d.base*(0.55+0.45*Math.sin(t*1.9+d.ph));
    _M.compose(_P.set(d.x,0.62,d.z),_Q.identity(),_S.set(k,0.14,k));
    sparkleMesh.setMatrixAt(i,_M);}
  sparkleMesh.instanceMatrix.needsUpdate=true;

  // lamp flicker
  lampLights.forEach((L,i)=>{L.intensity=L.userData.base*
    (1+0.07*Math.sin(t*11+i*2.3)+0.05*Math.sin(t*23+i*5.1));});

  renderer.render(scene,camera);
}
animate();
})();
</script>
</body>
</html>
```

**What you get:**
- **The ship** — a three-masted voxel sailing ship with billowing sails, rigging stays, stern castle with lit windows, stern lantern, barrels, crates, helm, and a waving flag. It rolls and bobs gently on the water, moored by a sagging rope to the pier.
- **The harbor** — a stone quay with bollards and flickering lamp posts, a wooden pier, two warehouses with glowing windows, a house with a chimney, a red-banded lighthouse with a lit lamp room, and floating buoys.
- **Atmosphere** — twinkling water sparkles, drifting voxel clouds, circling gulls, a voxel sun, soft shadows, and distance fog.
- **Controls** — gentle auto-rotate until you interact; then drag to orbit, wheel/pinch to zoom, right-drag (or Shift-drag) to pan. Touch works too.

Everything is built from ~15k voxels packed into a handful of `InstancedMesh` objects, so it renders instantly and stays smooth. If the CDN is unreachable, the page shows a friendly message instead of a blank screen.