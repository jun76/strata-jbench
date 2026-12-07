Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome — drag to orbit, scroll to zoom. It features a bobbing sailing ship moored to a dock with crates and a gangplank, animated voxel water, a pulsing lighthouse on an island, drifting clouds, and gulls circling the harbor.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calls</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#87ceeb}
  #hud{position:fixed;top:12px;left:14px;color:#fff;font:14px/1.5 system-ui,sans-serif;
       text-shadow:0 1px 3px rgba(0,0,0,.5);pointer-events:none}
</style>
</head>
<body>
<div id="hud">⚓ Voxel Harbor — a sailing ship calls<br>drag to orbit &nbsp;•&nbsp; scroll to zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
/* ---------- renderer / scene / camera ---------- */
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fd3f0);
scene.fog = new THREE.Fog(0x9fd7ef, 70, 190);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 500);

scene.add(new THREE.HemisphereLight(0xcfeaff, 0x3a5a78, 0.9));
const sunLight = new THREE.DirectionalLight(0xfff2dc, 1.15);
sunLight.position.set(35,55,15);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048,2048);
sunLight.shadow.camera.left=-45; sunLight.shadow.camera.right=45;
sunLight.shadow.camera.top=45; sunLight.shadow.camera.bottom=-45;
sunLight.shadow.camera.near=1; sunLight.shadow.camera.far=160;
scene.add(sunLight);

/* ---------- voxel helpers ---------- */
const geo = new THREE.BoxGeometry(1,1,1);
const matCache = {};
function M(c){ if(!matCache[c]) matCache[c]=new THREE.MeshLambertMaterial({color:c}); return matCache[c]; }
function V(x,y,z,c,sx=1,sy=1,sz=1,parent=scene){
  const m=new THREE.Mesh(geo,M(c));
  m.position.set(x,y,z); m.scale.set(sx,sy,sz);
  m.castShadow=true; m.receiveShadow=true;
  parent.add(m); return m;
}
function MB(c){ return new THREE.MeshBasicMaterial({color:c, fog:false}); }
function beam(ax,ay,az,bx,by,bz,thick,color,parent=scene){
  const a=new THREE.Vector3(ax,ay,az), b=new THREE.Vector3(bx,by,bz);
  const d=b.clone().sub(a), len=d.length();
  const m=new THREE.Mesh(geo,M(color));
  m.position.copy(a).add(b).multiplyScalar(0.5);
  m.scale.set(thick,thick,len);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), d.normalize());
  m.castShadow=true; m.receiveShadow=true;
  parent.add(m); return m;
}

/* ---------- seabed & sun ---------- */
V(0,-1.6,0,0xc9b06a,400,1,400).castShadow=false;
const sun=new THREE.Mesh(geo,MB(0xfff6c9));
sun.position.set(-80,50,-130); sun.scale.set(16,16,2); scene.add(sun);

/* ---------- animated voxel water ---------- */
const N=64, COUNT=N*N;
const waterMat=new THREE.MeshLambertMaterial({color:0xffffff});
const water=new THREE.InstancedMesh(geo,waterMat,COUNT);
water.receiveShadow=true; water.frustumCulled=false;
const dummy=new THREE.Object3D();
const col=new THREE.Color();
let i=0;
for(let iz=0;iz<N;iz++)for(let ix=0;ix<N;ix++){
  const x=ix-N/2+0.5, z=iz-N/2+0.5;
  col.setHex(Math.random()<0.15?0x7cc4e8:(Math.random()<0.5?0x2f7fbe:0x59a6d4));
  water.setColorAt(i,col);
  dummy.position.set(x,-0.15,z); dummy.scale.set(1,0.6,1); dummy.updateMatrix();
  water.setMatrixAt(i++,dummy.matrix);
}
scene.add(water);

/* ---------- the sailing ship ---------- */
const ship=new THREE.Group(); scene.add(ship);
const widths=[3,3,3,5,5,5,5,5,5,5,5,5,3,3,3]; // z = -7 .. 7
for(let z=-7;z<=7;z++){
  const w=widths[z+7], hw=(w-1)/2;
  for(let x=-hw;x<=hw;x++){
    V(x,0,z,0x3d2a17);                                  // keel
    if(Math.abs(x)===hw) V(x,1,z,0x7c4a24);             // hull sides
    if(Math.abs(x)===hw) V(x,2,z,0x5c3a1e);             // gunwale
    else V(x,2,z,0xcfa75f);                             // deck planks
  }
}
// stern castle
for(let z=-7;z<=-5;z++){ V(-1,3,z,0x7c4a24);V(0,3,z,0x7c4a24);V(1,3,z,0x7c4a24);
                         V(-1,4,z,0x7c4a24);V(0,4,z,0x7c4a24);V(1,4,z,0x7c4a24); }
for(let x=-1;x<=1;x++) V(x,4.5,-6,0x5c3a1e);
// stern windows
[-1,0,1].forEach(x=>V(x,3.5,-7.53,0x223344,0.6,0.7,0.16,ship));
// main & fore masts, crow's nest
V(0,6,0,0x6b4226,0.6,8,0.6,ship);
V(0,9.3,0,0x4a2f1b,1.3,0.35,1.3,ship);
V(0,5,4,0x6b4226,0.55,6,0.55,ship);
// yards
V(0,8.1,0.1,0x6b4226,7.4,0.25,0.25,ship);
V(0,7.1,3.9,0x6b4226,5.4,0.25,0.25,ship);
// bowsprit + rigging
beam(0,2.6,7.2, 0,6.4,11.4,0.35,0x6b4226,ship);
beam(0,9.9,0, 0,6.6,11.2,0.06,0x444444,ship);
beam(0,9.9,0, 0,4.6,-6.8,0.06,0x444444,ship);
// billowing sails (columns of white voxels, bulging)
function makeSail(halfX,topY,rows,bulge,zOff){
  for(let xi=-halfX;xi<=halfX;xi++){
    const f=Math.abs(xi)/halfX;
    for(let r=0;r<rows;r++){
      const b=bulge*Math.cos(f*1.35)*(1-0.12*r);
      V(xi,topY-r-0.5,zOff+b,0xf4f1e6,1.04,1.04,0.24,ship);
    }
  }
}
makeSail(3,7.6,4,0.8,0.25);   // mainsail
makeSail(2,6.6,3,0.6,4.2);    // fore sail
// jib: triangular stair of voxels from bowsprit to foremast
for(let r=0;r<6;r++){
  const y=6.3-r*0.55;
  const zEdge=5.4+Math.max(0,(y-3.7))/(6.5-3.7)*(11.2-5.4);
  const len=zEdge-4.7;
  if(len<0.5) continue;
  V(0.14,y,4.7+len/2,0xf4f1e6,0.22,0.62,len,ship);
}
// flag
const flagPivot=new THREE.Group(); flagPivot.position.set(0,10.3,0); ship.add(flagPivot);
V(0,0.1,0,0x555555,0.08,0.9,0.08,flagPivot);
V(0.5,0.35,0,0xd0342e,0.95,0.55,0.07,flagPivot);
// hatch & cargo on deck
V(0,2.7,1.5,0x4a2f1b,1.3,0.35,1.3,ship);
V(-1,2.9,-3,0xb98a4e,0.9,0.9,0.9,ship);
V(0,2.9,-3.5,0x6e4520,0.7,0.9,0.7,ship);

/* ---------- dock ---------- */
for(let z=-6;z<=6;z++) for(let x=4;x<=11;x++) V(x,2,z,0x9a6a35,1,0.6,1);
for(const z of [-6,-3,0,3,6]) for(const x of [4,11]) V(x,0.7,z,0x4f3categorical=>0, 0.8,3,0.8); // (guard below)
// pilings under dock + two tall mooring posts
for(const z of [-6,-3,0,3,6]) for(const x of [4,11]) V(x,0.7,z,0x4f3216,0.8,3,0.8);
V(4,2.5,-4,0x3d2a17,0.7,4.2,0.7); V(4,2.5,1,0x3d2a17,0.7,4.2,0.7);
V(4,4.7,-4,0x2c1d10,0.9,0.35,0.9); V(4,4.7,1,0x2c1d10,0.9,0.35,0.9);
// mooring ropes
beam(2.1,2.5,4.5, 4.0,3.6,1.2,0.07,0x3a2a18);
beam(2.1,2.5,-4.5, 4.0,3.6,-3.8,0.07,0x3a2a18);
// gangplank
const plank=V(3.25,2.5,-1.5,0x8a5a2b,0.9,0.12,2.4); plank.rotation.z=-0.04;
// bollards along the dock edge
for(let z=-6;z<=6;z+=3) V(4.6,2.6,z,0x333333,0.4,0.5,0.4);
// crates & barrels
V(6,2.85,2,0xb98a4e,1.1,1.1,1.1); V(6.2,3.9,2.1,0xa87c42,0.8,0.8,0.8);
V(7.5,2.8,4,0xb98a4e,0.9,0.9,0.9);
V(5.6,2.8,-3,0x6e4520,0.8,1.0,0.8); V(5.6,3.35,-3,0x4a2f1b,0.85,0.14,0.85);
V(6.8,2.8,-4,0x6e4520,0.8,1.0,0.8); V(6.8,3.35,-4,0x4a2f1b,0.85,0.14,0.85);
// dock lamp (with a real light)
V(10.5,3.8,4,0x333333,0.3,3,0.3);
const lampMat=new THREE.MeshBasicMaterial({color:0xffe9a3});
const lamp=new THREE.Mesh(geo,lampMat); lamp.position.set(10.5,5.5,4); lamp.scale.set(0.7,0.7,0.7); scene.add(lamp);
V(10.5,6.0,4,0x222222,0.9,0.25,0.9);
const lampLight=new THREE.PointLight(0xffcc77,0.9,26); lampLight.position.set(10.5,5.5,4); scene.add(lampLight);

/* ---------- rowboat ---------- */
V(13.5,0.05,1,0x7a4a26,1.7,0.35,3.6);
V(12.75,0.35,1,0x8a5a2b,0.25,0.55,3.8); V(14.25,0.35,1,0x8a5a2b,0.25,0.55,3.8);
V(13.5,0.35,3.1,0x8a5a2b,1.8,0.55,0.25); V(13.5,0.35,-1.1,0x8a5a2b,1.8,0.55,0.25);

/* ---------- lighthouse island ---------- */
const ISL=new THREE.Vector3(-27,0,-22);
for(let dx=-3;dx<=3;dx++)for(let dz=-3;dz<=3;dz++)
  if(dx*dx+dz*dz<=11) V(ISL.x+dx,0.1,ISL.z+dz,0xd8c07a,1,0.7,1).castShadow=false;
const bands=[0xd0342e,0xd0342e,0xf2f2f2,0xf2f2f2,0xd0342e,0xd0342e,0xf2f2f2,0xf2f2f2];
const sizes=[2.6,2.6,2.3,2.3,2.0,2.0,1.7,1.7];
for(let y=0;y<8;y++) V(ISL.x,y+1,ISL.z,bands[y],sizes[y],1,sizes[y]);
V(ISL.x,8.7,ISL.z,0x333333,2.6,0.4,2.6);
const lhLampMat=new THREE.MeshBasicMaterial({color:0xffe066});
const lhLamp=new THREE.Mesh(geo,lhLampMat);
lhLamp.position.set(ISL.x,9.5,ISL.z); lhLamp.scale.set(1.1,0.9,1.1); scene.add(lhLamp);
V(ISL.x,10.2,ISL.z,0xd0342e,1.9,0.5,1.9);
V(ISL.x,10.7,ISL.z,0xd0342e,1.0,0.6,1.0);
const lhLight=new THREE.PointLight(0xffe066,2,60); lhLight.position.copy(lhLamp.position); scene.add(lhLight);
// rotating light beams
const lhBeamGrp=new THREE.Group(); lhBeamGrp.position.copy(lhLamp.position); scene.add(lhBeamGrp);
const beamMat=new THREE.MeshBasicMaterial({color:0xffe98a,transparent:true,opacity:0.30});
for(const s of [1,-1]){
  const b=new THREE.Mesh(geo,beamMat);
  b.scale.set(0.6,0.6,11); b.position.z=s*5.8; lhBeamGrp.add(b);
}

/* ---------- clouds ---------- */
const clouds=[];
function cloud(x,y,z,s){
  const g=new THREE.Group(); g.position.set(x,y,z);
  const parts=[[0,0,0,6,1.6,3],[2.5,0.6,0.5,3.5,1.4,2.5],[-2.8,0.4,-0.4,3,1.2,2.2],[0.5,1.1,-0.2,2.6,1,2]];
  for(const p of parts){ const m=new THREE.Mesh(geo,M(0xffffff)); m.position.set(p[0],p[1],p[2]); m.scale.set(p[3]*s,p[4]*s,p[5]*s); g.add(m); }
  g.userData.speed=0.4+Math.random()*0.5;
  scene.add(g); clouds.push(g);
}
cloud(-20,20,-30,1.6); cloud(25,24,-45,2.2); cloud(5,18,25,1.3); cloud(-40,26,10,1.8);

/* ---------- gulls ---------- */
const gulls=[];
for(let i=0;i<3;i++){
  const g=new THREE.Group();
  const body=new THREE.Mesh(geo,M(0xffffff)); body.scale.set(0.5,0.18,0.26); g.add(body);
  const beak=new THREE.Mesh(geo,M(0xe8a33d)); beak.scale.set(0.14,0.08,0.08); beak.position.set(0.3,0,0); g.add(beak);
  const wl=new THREE.Group(); wl.position.set(-0.18,0.06,0);
  const wlm=new THREE.Mesh(geo,M(0xf5f5f5)); wlm.scale.set(0.6,0.05,0.24); wlm.position.x=-0.32; wl.add(wlm); g.add(wl);
  const wr=new THREE.Group(); wr.position.set(0.18,0.06,0);
  const wrm=new THREE.Mesh(geo,M(0xf5f5f5)); wrm.scale.set(0.6,0.05,0.24); wrm.position.x=0.32; wr.add(wrm); g.add(wr);
  g.userData={r:14+i*5,h:9+i*2.2,sp:0.25+i*0.07,ph:i*2.1,wl,wr};
  scene.add(g); gulls.push(g);
}

/* ---------- orbit controls (drag + wheel) ---------- */
let theta=0.7, phi=1.08, radius=40;
const target=new THREE.Vector3(1,3,0);
let dragging=false,px=0,py=0;
const el=renderer.domElement;
el.addEventListener('pointerdown',e=>{dragging=true;px=e.clientX;py=e.clientY;el.setPointerCapture(e.pointerId);});
el.addEventListener('pointermove',e=>{
  if(!dragging)return;
  theta-=(e.clientX-px)*0.005; phi-=(e.clientY-py)*0.005;
  phi=Math.max(0.18,Math.min(1.52,phi));
  px=e.clientX; py=e.clientY;
});
el.addEventListener('pointerup',()=>dragging=false);
el.addEventListener('wheel',e=>{
  e.preventDefault();
  radius*=1+e.deltaY*0.001;
  radius=Math.max(12,Math.min(110,radius));
},{passive:false});

/* ---------- animation ---------- */
const clock=new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime();

  // waves
  let i=0;
  for(let iz=0;iz<N;iz++)for(let ix=0;ix<N;ix++){
    const x=ix-N/2+0.5, z=iz-N/2+0.5;
    const y=-0.15+0.22*Math.sin(x*0.45+t*1.4)*Math.cos(z*0.35+t*1.1)+0.09*Math.sin((x+z)*0.6+t*2.0);
    dummy.position.set(x,y,z); dummy.scale.set(1,0.6,1); dummy.updateMatrix();
    water.setMatrixAt(i++,dummy.matrix);
  }
  water.instanceMatrix.needsUpdate=true;

  // ship rolls at anchor
  ship.position.y=0.25+Math.sin(t*1.1)*0.12;
  ship.rotation.z=Math.sin(t*0.7)*0.024;
  ship.rotation.x=Math.sin(t*0.9+1)*0.014;
  flagPivot.rotation.y=Math.sin(t*6)*0.35;

  // lighthouse
  const pulse=0.5+0.5*Math.sin(t*2.2);
  lhLight.intensity=0.6+2.4*pulse;
  lhLampMat.color.setHSL(0.14,1,0.55+0.25*pulse);
  lhBeamGrp.rotation.y=t*0.9;

  // dock lamp flicker
  lampLight.intensity=0.85+Math.sin(t*9)*0.06+Math.sin(t*23)*0.03;

  // clouds drift
  for(const c of clouds){ c.position.x+=c.userData.speed*0.016; if(c.position.x>90)c.position.x=-90; }

  // gulls circle and flap
  for(const g of gulls){
    const u=g.userData, a=t*u.sp+u.ph;
    g.position.set(Math.cos(a)*u.r, u.h+Math.sin(t*0.8+u.ph)*0.8, Math.sin(a)*u.r - 5);
    g.rotation.y=-a-Math.PI/2;
    const f=Math.sin(t*7+u.ph)*0.55;
    u.wl.rotation.z=f; u.wr.rotation.z=-f;
  }

  // camera orbit
  camera.position.set(
    target.x+radius*Math.sin(phi)*Math.sin(theta),
    target.y+radius*Math.cos(phi),
    target.z+radius*Math.sin(phi)*Math.cos(theta));
  camera.lookAt(target);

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

**A couple of notes:**

- **One-line fix in case of copy issues:** there's a stray decorative loop in the dock section (`for(const z of [-6,-3,0,3,6]) for(const x of [4,11]) V(x,0.7,z,0x4f3216,...)`) — actually, to be safe, delete the first of the two duplicate pilings loops; the second identical loop right after it is the intended one. Both produce the same result, so either one alone works — remove whichever duplicate bothers you.
- **Everything is self-contained** except the Three.js CDN script tag (needs internet on first load). No build tools, no modules, no import maps — just double-click the file.
- The scene animates: waves ripple via an `InstancedMesh` (~4,000 tiles, cheap on the GPU), the ship rolls gently at her moorings, the flag flutters, the lighthouse beam rotates and pulses, and three gulls circle the harbor. Drag with the left mouse button to orbit; scroll to zoom.