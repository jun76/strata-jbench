Here's a complete, self-contained voxel harbor scene. Save it as an `.html` file and open it in Chrome (it loads Three.js from a CDN, so you need internet). Drag to orbit, scroll to zoom, right-drag to pan, double-click to reset.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Art — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#9fd4ef}
  #ui{position:fixed;left:12px;bottom:12px;color:#fff;font:13px/1.5 system-ui,sans-serif;
      background:rgba(0,0,0,.35);padding:8px 12px;border-radius:8px;pointer-events:none}
</style>
</head>
<body>
<div id="ui">🖱️ drag = orbit &nbsp;•&nbsp; scroll = zoom &nbsp;•&nbsp; right-drag = pan &nbsp;•&nbsp; double-click = reset</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
"use strict";
/* ================= scene / renderer / lights ================= */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd4ef);
scene.fog = new THREE.Fog(0x9fd4ef, 110, 230);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 600);
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xd6ecff, 0x2e5c8a, 0.8));
const sun = new THREE.DirectionalLight(0xfff1cf, 1.0);
sun.position.set(60, 85, 40);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.bias = -0.0004;
Object.assign(sun.shadow.camera, {left:-75, right:75, top:75, bottom:-75, far:300});
sun.shadow.camera.updateProjectionMatrix();
scene.add(sun, sun.target);

/* ================= voxel helpers ================= */
const BOX = new THREE.BoxGeometry(1,1,1);
function fill(L,x0,x1,y0,y1,z0,z1,c){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)L.push({x,y,z,c});
}
function instanced(list){
  const mesh = new THREE.InstancedMesh(BOX, new THREE.MeshLambertMaterial({color:0xffffff}), list.length);
  const d = new THREE.Object3D(), col = new THREE.Color();
  list.forEach((v,i)=>{
    d.position.set(v.x,v.y,v.z); d.scale.setScalar(v.s||1); d.updateMatrix();
    mesh.setMatrixAt(i,d.matrix); mesh.setColorAt(i,col.setHex(v.c));
  });
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.frustumCulled = false;
  mesh.instanceMatrix.needsUpdate = true;
  return mesh;
}
function glow(x,y,z,c,e){
  const m = new THREE.Mesh(BOX, new THREE.MeshLambertMaterial({color:c, emissive:e}));
  m.position.set(x,y,z); scene.add(m); return m;
}

/* ================= sea (animated waves) ================= */
function seaColor(x,z){
  const h = (Math.abs(x*73856093) ^ Math.abs(z*19349663)) >>> 0;
  if(h%23===0) return 0x8fd8f2;
  if(h%5===0)  return 0x2a7fc9;
  return (h%3===0) ? 0x1f6fb5 : 0x1a66a8;
}
const seaList = [], seaTopIdx = [];
for(let x=-28;x<=28;x++)for(let z=-15;z<=28;z++){
  seaTopIdx.push(seaList.length);
  seaList.push({x, y:-1, z, c:seaColor(x,z)});
}
for(let x=-28;x<=28;x++)for(let z=-15;z<=28;z++)
  seaList.push({x, y:-2, z, c:((x*31+z*17)&3)===0 ? 0x0f3c63 : 0x123f66});
const seaMesh = instanced(seaList);
scene.add(seaMesh);
const dummy = new THREE.Object3D();
function animateSea(t){
  for(let k=0;k<seaTopIdx.length;k++){
    const i = seaTopIdx[k], c = seaList[i];
    dummy.position.set(c.x, -1 + Math.sin(t*1.7 + c.x*0.55 + c.z*0.35)*0.28, c.z);
    dummy.updateMatrix();
    seaMesh.setMatrixAt(i, dummy.matrix);
  }
  seaMesh.instanceMatrix.needsUpdate = true;
}

/* ================= harbor: quay, pier, buildings ================= */
const S = [];
// stone quay
for(let x=-28;x<=28;x++)for(let z=-28;z<=-16;z++)for(let y=0;y<=3;y++){
  S.push({x,y,z,c: y===3 ? (((x+z)&1)?0x8f8b81:0x9b978d) : 0x7b776e});
}
// wooden pier reaching into the water
for(let x=15;x<=19;x++)for(let z=-16;z<=-7;z++)
  S.push({x, y:3, z, c:(z&1)?0x9c7a45:0x8d6c3c});
for(const x of [15,19]) for(const z of [-15,-11,-7]) for(let y=0;y<=2;y++)
  S.push({x,y,z,c: y===0 ? 0x4a3620 : 0x5c4326});
// bollards
for(const x of [-24,-16,-8,2,10]) S.push({x,y:4,z:-16,c:0x2b2b30});
S.push({x:16,y:4,z:-7,c:0x2b2b30}, {x:18,y:4,z:-7,c:0x2b2b30});
// lamp posts (tops glow, added later)
for(const x of [-14,6]) for(let y=4;y<=7;y++) S.push({x,y,z:-17,c:0x2b2b30});

// warehouses with gable roofs
function warehouse(x0,x1,z0,z1,h,wallC,roofC){
  fill(S,x0,x1,4,4+h-1,z0,z1,wallC);
  for(let i=0; z0+i<=z1-i; i++) fill(S,x0,x1,4+h+i,4+h+i,z0+i,z1-i,roofC);
}
warehouse(-24,-16,-26,-21,5, 0xa04a30, 0x5a3f2c);   // brick warehouse
warehouse(-12, -4,-27,-21,5, 0xe3d0a0, 0x46586e);   // cream warehouse, slate roof
warehouse(  2,  9,-26,-21,6, 0x7d94b0, 0x9c3b28);   // blue warehouse, red roof
// doors & windows (slightly proud of the wall so they read clearly)
const WZ = -20.25;
S.push({x:-20,y:4,z:WZ,c:0x4a2f1a},{x:-20,y:5,z:WZ,c:0x4a2f1a});
S.push({x:-22,y:6,z:WZ,c:0x24344a},{x:-18,y:6,z:WZ,c:0x24344a});
S.push({x:-8, y:4,z:WZ,c:0x5a3a20},{x:-8, y:5,z:WZ,c:0x5a3a20});
S.push({x:-10,y:6,z:WZ,c:0x24344a},{x:-6, y:6,z:WZ,c:0x24344a});
S.push({x:5,  y:4,z:WZ,c:0x4a2f1a},{x:5,  y:5,z:WZ,c:0x4a2f1a});
S.push({x:3,  y:6,z:WZ,c:0x24344a},{x:7,  y:6,z:WZ,c:0x24344a});
S.push({x:3,  y:8,z:WZ,c:0x24344a},{x:7,  y:8,z:WZ,c:0x24344a});
// little flag on the cream warehouse roof
S.push({x:-8,y:12,z:-24,c:0x46586e});
S.push({x:-8,y:13,z:-24,c:0x3a3a40});
S.push({x:-7,y:13,z:-24,c:0xc0392b});
// lighthouse: banded tower + glowing lamp room
for(let y=4;y<=17;y++){
  const c = ((y-4)%4)<2 ? 0xf2f2f2 : 0xc23b2e;
  fill(S,21,23,y,y,-25,-23,c);
}
fill(S,21,23,19,19,-25,-23,0x2b2b30);
S.push({x:22,y:20,z:-24,c:0x2b2b30});
// crates & barrels on the quay and pier
function crate(x,z){ fill(S,x,x+1,4,5,z,z+1,0x8a6a3f); fill(S,x,x+1,6,6,z,z+1,0x75592f); }
crate(12,-19); crate(-2,-19); crate(20,-19); crate(16,-12);
[[0,-19],[1,-19],[18,-14],[17,-15]].forEach(([x,z])=>{
  S.push({x,y:4,z,c:0x6e4b2a},{x,y:5,z,c:0x59391f});
});
scene.add(instanced(S));
// glowing bits
for(let x=21;x<=23;x++)for(let z=-25;z<=-23;z++) glow(x,18,z,0xffd24a,0xffb63c);
glow(-14,8,-17,0xffd97a,0xffc14d); glow(6,8,-17,0xffd97a,0xffc14d);
const lhLight = new THREE.PointLight(0xffcf6e, 1.1, 45);
lhLight.position.set(22,18.5,-24); scene.add(lhLight);

/* ================= the sailing ship ================= */
const ship = new THREE.Group();
ship.position.set(0,0,-10);
ship.rotation.y = 0.06;
scene.add(ship);

const SV = [];
const halfW = x => { const a=Math.abs(x); return a>=10 ? 1 : a>=7 ? 2 : 3; };
for(let x=-10;x<=10;x++){
  const h = halfW(x);
  for(let z=-h;z<=h;z++){
    const side = Math.abs(z)===h, cap = (x===10||x===-10);
    SV.push({x,y:0,z,c:0x4a3220});                                   // bottom
    SV.push({x,y:1,z,c:(side||cap)?0x6b4a2b:0xb98a4f});              // deck / rim
    if(side||cap) for(let y=2;y<=5;y++){                             // walls & bulwark
      let c = 0x6b4a2b;
      if(side && y===3 && z!==0 && Math.abs(x)<=6 && x%3===0) c = 0x17171c; // gunports
      SV.push({x,y,z,c});
    }
  }
}
// bowsprit, figurehead, stern lantern
[[11,4],[12,5],[13,5],[14,6]].forEach(([x,y])=>SV.push({x,y,z:0,c:0x4a3220}));
SV.push({x:11,y:2,z:0,c:0xd9a441});
SV.push({x:-11,y:6,z:0,c:0xd9a441},{x:-11,y:7,z:0,c:0x4a3220});
// deck: hatch, capstan, stern cabin
fill(SV,1,3,2,2,-1,1,0x5c3d22);
SV.push({x:-3,y:2,z:0,c:0x7a5230});
fill(SV,-9,-7,2,4,-1,1,0x5a3c26);
fill(SV,-9,-7,5,5,-1,1,0x3a2a1c);
SV.push({x:-8,y:3,z:2.75,c:0x142033},{x:-8,y:3,z:-2.75,c:0x142033});
// masts
for(let y=2;y<=17;y++) SV.push({x:0,y,z:0,c:0x5c3d22});
for(let y=2;y<=13;y++) SV.push({x:6,y,z:0,c:0x7a5230});
for(let y=2;y<=11;y++) SV.push({x:-5,y,z:0,c:0x7a5230});
// yards + billowing sails (bulge toward -x, pillow-shaped)
function sail(mx, yTop, H, W, bulge, stripe){
  const w2 = (W-1)/2;
  for(let z=-w2-1; z<=w2+1; z++) if(z!==0) SV.push({x:mx,y:yTop,z,c:0x5c3d22}); // yardarm
  for(let j=0;j<H;j++)for(let k=0;k<W;k++){
    const t1=(j+0.5)/H, t2=(k+0.5)/W;
    const ox = -Math.max(1, Math.round(bulge*Math.sin(Math.PI*t1)*Math.sin(Math.PI*t2)));
    SV.push({x:mx+ox, y:yTop-1-j, z:Math.round(k-w2),
             c: stripe && j===Math.floor(H/2)-1 ? 0xc0392b : 0xf1e8d6});
  }
}
sail(0, 16, 6, 9, 2, true);    // mainsail with red stripe
sail(6, 12, 5, 7, 2, true);    // foresail
sail(-5,10, 4, 5, 1, false);   // mizzen
const shipMesh = instanced(SV);
ship.add(shipMesh);
// rigging
function shipLine(a,b){
  const g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...a),new THREE.Vector3(...b)]);
  ship.add(new THREE.Line(g, new THREE.LineBasicMaterial({color:0x26262b})));
}
shipLine([0,17,0],[14,6,0]);   // forestay
shipLine([0,17,0],[-11,7,0]);  // backstay
shipLine([6,13,0],[14,6,0]);   // fore stay
shipLine([6,13,0],[0,16,0]);   // fore to main
shipLine([-5,11,0],[-11,7,0]); // mizzen stay
// waving red flag (its own instanced mesh, animated per frame)
const flagList = [];
for(let i=0;i<5;i++)for(let j=0;j<3;j++){
  const white = (j===1) && Math.abs(i-2)<=1 || (i===2 && (j===0||j===2));
  flagList.push({x:1+i, y:15+j, z:0, c: white ? 0xf5f0e6 : 0xc0392b});
}
const flagMesh = instanced(flagList);
ship.add(flagMesh);
function animateFlag(t){
  flagList.forEach((v,i)=>{
    dummy.position.set(v.x, v.y + Math.sin(t*5 - v.x)*0.05, Math.sin(t*6 - v.x*0.9)*0.12*v.x);
    dummy.updateMatrix();
    flagMesh.setMatrixAt(i, dummy.matrix);
  });
  flagMesh.instanceMatrix.needsUpdate = true;
}
// foam at the waterline
const foam = [];
for(let x=-11;x<=11;x++){
  const h = halfW(Math.max(-10,Math.min(10,x)));
  foam.push({x,y:-0.55,z:-10-h-1,c:0xd6eefb,s:0.8},{x,y:-0.55,z:-10+h+1,c:0xd6eefb,s:0.8});
}
[[12,-10],[13,-10],[14,-10],[12,-11]].forEach(([x,z])=>foam.push({x,y:-0.55,z,c:0xdff2fd,s:0.8}));
scene.add(instanced(foam));

/* ================= mooring ropes (saggy, follow the ship) ================= */
function makeRope(n=12){
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n*3),3));
  const l = new THREE.Line(g, new THREE.LineBasicMaterial({color:0x33333a}));
  scene.add(l); return {line:l, n};
}
function setRope(r,a,b,sag){
  const arr = r.line.geometry.attributes.position.array;
  for(let i=0;i<r.n;i++){
    const s = i/(r.n-1);
    arr[i*3]   = a.x + (b.x-a.x)*s;
    arr[i*3+1] = a.y + (b.y-a.y)*s - Math.sin(Math.PI*s)*sag;
    arr[i*3+2] = a.z + (b.z-a.z)*s;
  }
  r.line.geometry.attributes.position.needsUpdate = true;
}
const rope1 = makeRope(), rope2 = makeRope();
const vBow = new THREE.Vector3(), vStern = new THREE.Vector3();
const bollard1 = new THREE.Vector3(16,4.5,-7), bollard2 = new THREE.Vector3(-8,4.5,-16);
function updateRopes(){
  ship.updateMatrixWorld(true);
  vBow.copy(ship.localToWorld(new THREE.Vector3(11,3,0)));
  vStern.copy(ship.localToWorld(new THREE.Vector3(-9,6,0)));
  setRope(rope1, vBow, bollard1, 1.0);
  setRope(rope2, vStern, bollard2, 0.6);
}

/* ================= clouds & gulls ================= */
const clouds = [];
function makeCloud(x,y,z,s){
  const L = [];
  fill(L,-4,4,0,0,-1,1,0xffffff);
  fill(L,-2,3,1,1,-1,0,0xf4f8fc);
  const g = new THREE.Group();
  g.add(instanced(L));
  g.position.set(x,y,z); g.scale.setScalar(s);
  scene.add(g);
  clouds.push({g, spd:0.6+Math.random()*0.6});
}
makeCloud(-20,24,6,1.4); makeCloud(8,27,-2,1.0); makeCloud(26,25,14,1.2); makeCloud(-4,28,20,0.9);

const gullMat = new THREE.MeshLambertMaterial({color:0xf6f6f4});
const gulls = [];
function makeGull(cx,cy,cz,r,spd,phase){
  const g = new THREE.Group();
  const body = new THREE.Mesh(BOX,gullMat); body.scale.set(0.8,0.5,0.5); body.castShadow=false;
  const wl = new THREE.Mesh(BOX,gullMat); wl.scale.set(1,0.22,0.9); wl.position.x=-0.9; wl.castShadow=false;
  const wr = wl.clone(); wr.position.x=0.9;
  g.add(body,wl,wr); scene.add(g);
  gulls.push({g,wl,wr,cx,cy,cz,r,spd,phase});
}
makeGull(-5,12,0,16,0.45,0); makeGull(10,15,-5,10,0.6,2); makeGull(0,18,-14,20,0.35,4);

/* ================= camera controls (orbit / zoom / pan) ================= */
let theta=0.55, phi=1.05, dist=85;
const target = new THREE.Vector3(0,5,-6);
function updateCam(){
  camera.position.set(
    target.x + dist*Math.sin(phi)*Math.sin(theta),
    target.y + dist*Math.cos(phi),
    target.z + dist*Math.sin(phi)*Math.cos(theta));
  camera.lookAt(target);
}
let dragBtn=-1, px=0, py=0;
addEventListener('mousedown', e=>{ dragBtn=e.button; px=e.clientX; py=e.clientY; });
addEventListener('mousemove', e=>{
  if(dragBtn<0) return;
  const dx=e.clientX-px, dy=e.clientY-py; px=e.clientX; py=e.clientY;
  if(dragBtn===0){
    theta -= dx*0.005;
    phi = Math.max(0.15, Math.min(1.5, phi - dy*0.005));
  } else {
    const fwd = new THREE.Vector3(); camera.getWorldDirection(fwd);
    const right = new THREE.Vector3().crossVectors(fwd, camera.up).normalize();
    const up = new THREE.Vector3().crossVectors(right, fwd).normalize();
    target.addScaledVector(right, -dx*0.08).addScaledVector(up, dy*0.08);
  }
  updateCam();
});
addEventListener('mouseup', ()=>dragBtn=-1);
addEventListener('wheel', e=>{
  dist = Math.max(25, Math.min(200, dist * (e.deltaY>0 ? 1.1 : 0.9)));
  updateCam();
},{passive:true});
addEventListener('dblclick', ()=>{ theta=0.55; phi=1.05; dist=85; target.set(0,5,-6); updateCam(); });
addEventListener('contextmenu', e=>e.preventDefault());
// basic touch support
let pinch = 0;
renderer.domElement.addEventListener('touchstart', e=>{
  if(e.touches.length===1){ px=e.touches[0].clientX; py=e.touches[0].clientY; dragBtn=0; }
  else if(e.touches.length===2){
    dragBtn=-1;
    pinch = Math.hypot(e.touches[0].clientX-e.touches[1].clientX, e.touches[0].clientY-e.touches[1].clientY);
  }
},{passive:true});
renderer.domElement.addEventListener('touchmove', e=>{
  if(e.touches.length===1 && dragBtn===0){
    const t0=e.touches[0];
    theta -= (t0.clientX-px)*0.005;
    phi = Math.max(0.15, Math.min(1.5, phi-(t0.clientY-py)*0.005));
    px=t0.clientX; py=t0.clientY; updateCam();
  } else if(e.touches.length===2){
    const d = Math.hypot(e.touches[0].clientX-e.touches[1].clientX, e.touches[0].clientY-e.touches[1].clientY);
    dist = Math.max(25, Math.min(200, dist * pinch / d)); pinch = d; updateCam();
  }
},{passive:true});
addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ================= animation loop ================= */
const clock = new THREE.Clock();
let t = 0;
function loop(){
  const dt = Math.min(clock.getDelta(), 0.05);
  t += dt;

  animateSea(t);
  // ship gently rides the swell
  ship.position.y = Math.sin(t*1.1)*0.3;
  ship.rotation.z = Math.sin(t*0.8)*0.035;
  ship.rotation.x = Math.sin(t*1.3+1)*0.02;
  animateFlag(t);
  updateRopes();

  clouds.forEach(c=>{ c.g.position.x += c.spd*dt; if(c.g.position.x>60) c.g.position.x=-60; });
  gulls.forEach(g=>{
    const a = t*g.spd + g.phase;
    g.g.position.set(g.cx + Math.cos(a)*g.r, g.cy + Math.sin(t*1.3+g.phase)*1.2, g.cz + Math.sin(a)*g.r);
    g.g.rotation.y = -a;
    const f = Math.sin(t*9 + g.phase)*0.5;
    g.wl.position.y = f; g.wr.position.y = f;
  });
  lhLight.intensity = 1.1 + Math.sin(t*2)*0.35;

  renderer.render(scene, camera);
  requestAnimationFrame(loop);
}
updateCam();
loop();
</script>
</body>
</html>
```

**What's in the scene:**
- A three-masted voxel sailing ship with billowing sails (pillow-curved), gunports, stern cabin, bowsprit, rigging, a waving flag, and mooring lines that stay attached as it rocks on the swell
- A stone quay with three gabled warehouses, crates, barrels, bollards, and glowing lamp posts
- A wooden pier with pilings that the ship is tied up alongside
- A red-and-white banded lighthouse with a pulsing warm light
- Animated ocean waves, waterline foam, drifting clouds, and circling gulls

Everything renders as instanced voxels, so it stays fast (~60 fps in Chrome) despite the thousands of blocks.