Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome — no build step needed (it just needs internet access once to pull Three.js from a CDN). Drag to orbit, scroll to zoom.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;padding:0;height:100%;overflow:hidden;background:#9fd7ef;}
  #hint{position:fixed;left:12px;bottom:10px;font:13px/1.4 sans-serif;color:#123;
        background:rgba(255,255,255,.65);padding:6px 12px;border-radius:8px;
        user-select:none;pointer-events:none;}
</style>
</head>
<body>
<div id="hint">drag to orbit &nbsp;·&nbsp; scroll to zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
"use strict";
/* ============ renderer / scene / camera ============ */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd7ef);
scene.fog = new THREE.Fog(0x9fd7ef, 70, 160);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3a5b7a, 0.9));
const sun = new THREE.DirectionalLight(0xfff2d9, 1.0);
sun.position.set(60, 70, 40);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.bias = -0.0004;
Object.assign(sun.shadow.camera, {left:-75, right:75, top:75, bottom:-75, near:1, far:220});
scene.add(sun);

const sunBall = new THREE.Mesh(
  new THREE.SphereGeometry(4, 16, 16),
  new THREE.MeshBasicMaterial({color:0xffd75e, fog:false}));
sunBall.position.set(95, 85, 62);
scene.add(sunBall);

/* ============ voxel helpers ============ */
const boxGeo = new THREE.BoxGeometry(1,1,1);
const key = (x,y,z) => x+','+y+','+z;
const put = (m,x,y,z,c) => m.set(key(x,y,z), c);
function fill(m,x1,y1,z1,x2,y2,z2,c){
  for(let x=Math.min(x1,x2);x<=Math.max(x1,x2);x++)
    for(let y=Math.min(y1,y2);y<=Math.max(y1,y2);y++)
      for(let z=Math.min(z1,z2);z<=Math.max(z1,z2);z++) put(m,x,y,z,c);
}
function buildInstanced(map, opts={}){
  const mat = new THREE.MeshLambertMaterial({color:0xffffff});
  const mesh = new THREE.InstancedMesh(boxGeo, mat, map.size);
  const M = new THREE.Matrix4(), C = new THREE.Color(), pos = [];
  let i = 0;
  for(const [k,c] of map){
    const [x,y,z] = k.split(',').map(Number);
    M.makeTranslation(x,y,z);
    mesh.setMatrixAt(i, M);
    mesh.setColorAt(i, C.set(c));
    pos.push(x,y,z);
    i++;
  }
  mesh.instanceMatrix.needsUpdate = true;
  if(mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = (opts.cast !== false);
  mesh.receiveShadow = true;
  mesh.frustumCulled = false;
  return {mesh, pos};
}

/* ============ the world (shore, quay, buildings) ============ */
const W = new Map();

// land + sandy shore
fill(W,-40,0,-40,-23,0,40,'#6b4f35');   // dirt
fill(W,-40,1,-40,-23,1,40,'#7fae57');   // grass
fill(W,-22,0,-40,-22,1,40,'#d8c582');   // sand edge

// wooden quay
for(let x=-22;x<=14;x++)
  for(let z=6;z<=8;z++)
    put(W,x,2,z, ((x+z)%2===0)?'#8a613c':'#7a5230');
for(const x of [-20,-14,-8,-2,4,10])
  for(const z of [6,8]) fill(W,x,0,z,x,1,z,'#4a331f'); // posts

// stone breakwater + lighthouse
fill(W,15,0,-14,30,0,-12,'#6f6f75');
fill(W,15,1,-14,30,1,-12,'#8d8d93');
fill(W,26,2,-14,28,12,-12,'#f2f2f2');          // tower
fill(W,26,6,-14,28,7,-12,'#c0392b');           // red band
fill(W,25,13,-15,29,13,-11,'#26262c');         // gallery
put (W,27,14,-13,'#ffd54a');                   // lamp
fill(W,26,15,-14,28,15,-12,'#c0392b');         // cap

// buildings
function gableRoof(m,x0,x1,z0,z1,y,c){
  const half = Math.floor((z1-z0)/2);
  for(let s=0;s<=half;s++) fill(m,x0,y+s,z0+s,x1,y+s,z1-s,c);
}
function house(x0,z0,x1,z1,h,wall,roofC,doorC){
  fill(W,x0,2,z0,x1,h+1,z1,wall);
  const zc = Math.round((z0+z1)/2);
  fill(W,x1,2,zc,x1,4,zc,doorC);                       // door on +x face
  put(W,x1,4,z0+1,'#22303c'); put(W,x1,4,z1-1,'#22303c');
  for(let x=x0+1;x<=x1-1;x+=3) put(W,x,4,z1,'#22303c');
  gableRoof(W,x0,x1,z0,z1,h+2,roofC);
}
house(-39,-16,-33,-11,5,'#e8dcc0','#a53f2b','#5b3a1e'); // cream house
house(-37,  8,-31, 13,4,'#8195ab','#37474f','#4a331f'); // blue house
house(-30, 13,-26, 16,3,'#b34a3a','#546e7a','#3a2a1a'); // red shack

// warehouse beside the quay
fill(W,-30,2,4,-25,7,9,'#8a5a33');
fill(W,-25,2,6,-25,5,7,'#3a2a1a');                    // big door
put(W,-25,6,5,'#22303c'); put(W,-25,6,8,'#22303c');   // windows
gableRoof(W,-30,-25,4,9,8,'#5d4037');

// quay props: crates, barrels, bollards, lamps
fill(W,1,3,7,3,4,8,'#b08948');
fill(W,5,3,6,6,4,7,'#9c7a3c');
fill(W,-2,3,7,-2,4,7,'#6e4a2a');
fill(W,-3,3,6,-3,4,6,'#7a5230');
for(const bx of [-18,-10,0,13]) put(W,bx,3,7,'#2f2f33');
function lampPost(x,z){ fill(W,x,3,z,x,7,z,'#3a3a3e'); put(W,x,8,z,'#ffd54a'); }
lampPost(-6,7); lampPost(5,7);

// mooring rope from ship to bollard
put(W,12,3,4,'#2f2a26'); put(W,12,3,5,'#2f2a26'); put(W,13,3,6,'#2f2a26');

// seagulls
function gull(x,y,z){ put(W,x,y,z,'#f4f4f4'); put(W,x-1,y+1,z,'#f4f4f4'); put(W,x+1,y+1,z,'#f4f4f4'); }
gull(-2,13,12); gull(9,15,-7); gull(20,12,6);

scene.add(buildInstanced(W).mesh);

/* ============ the sailing ship (own group, so it can rock) ============ */
const S = new Map();
// hull
for(let x=-8;x<=12;x++){
  const h = x<=-7 ? 2 : (x<=8 ? 3 : (x<=10 ? 2 : 1));
  for(let y=-1;y<=3;y++)
    for(let z=-h;z<=h;z++)
      put(S,x,y,z, y===-1 ? '#3a2314' : (y===3 ? '#c9a262' : '#6b4226'));
  put(S,x,2,h,'#d9a441'); put(S,x,2,-h,'#d9a441');  // gold stripe
  put(S,x,4,h,'#7a4a26'); put(S,x,4,-h,'#7a4a26');  // gunwale
}
for(const px of [-6,-3,0,3,6]){                     // portholes
  put(S,px,1,3,'#1c2733'); put(S,px,1,-3,'#1c2733');
}
// stern castle
fill(S,-8,4,-2,-5,7,2,'#7a4a26');
fill(S,-8,7,-2,-5,7,2,'#8a2f22');
put(S,-7,5,2,'#22303c'); put(S,-6,5,2,'#22303c');
put(S,-7,5,-2,'#22303c'); put(S,-6,5,-2,'#22303c');
put(S,-8,5,-1,'#22303c'); put(S,-8,5,1,'#22303c');
// deck fittings, bowsprit
fill(S,2,4,-1,4,4,1,'#7a4a26');
put(S,9,4,0,'#4a331f'); put(S,9,5,0,'#4a331f');
put(S,13,4,0,'#7a4a26'); put(S,14,5,0,'#7a4a26'); put(S,15,6,0,'#7a4a26');
put(S,16,6,0,'#1a1a1e'); put(S,16,5,0,'#1a1a1e');   // black pennant
// masts, yards and billowing sails
function mast(x,y0,y1){ for(let y=y0;y<=y1;y++) put(S,x,y,0,'#4a2f16'); }
function sail(mx,y0,y1,hwv,bulge){
  for(let y=y0;y<=y1;y++)
    for(let z=-hwv;z<=hwv;z++){
      const off = Math.round(bulge*(1-(z*z)/(hwv*hwv)));
      put(S,mx+1+off,y,z, y===y0 ? '#e6dfc8' : '#f5f0e0');
    }
  for(let z=-hwv-1;z<=hwv+1;z++){
    put(S,mx,y1+1,z,'#4a2f16');
    put(S,mx,y0-1,z,'#4a2f16');
  }
}
mast(1,4,16);  mast(7,4,14);  mast(-4,4,11);
sail(1,8,15,3,2);      // mainsail
sail(7,7,13,2,1);      // foremast
sail(-4,6,10,2,1);     // mizzen
fill(S,0,12,-1,2,12,1,'#6b4226');                  // crow's nest
put(S,1,17,0,'#c0392b'); put(S,2,17,0,'#c0392b');  // flag

const shipObj = buildInstanced(S);
const shipGroup = new THREE.Group();
shipGroup.add(shipObj.mesh);
shipGroup.position.set(0,0,2);
scene.add(shipGroup);

/* ============ animated water ============ */
const Water = new Map();
const wcols = ['#2f6db5','#3a7cc4','#2a63aa'];
for(let x=-21;x<=40;x++)
  for(let z=-40;z<=40;z++){
    if(x>=15&&x<=30&&z>=-14&&z<=-12) continue;       // breakwater footprint
    Water.set(key(x,0,z), wcols[((x*7+z*13)%3+3)%3]);
  }
const waterObj = buildInstanced(Water, {cast:false});
scene.add(waterObj.mesh);

/* ============ clouds ============ */
const CL = new Map();
function cloud(x,y,z){
  fill(CL,x,y,z,x+4,y,z+2,'#ffffff');
  fill(CL,x+1,y+1,z,x+3,y+1,z+1,'#ffffff');
}
cloud(-15,26,-24); cloud(8,29,10); cloud(20,26,14);
scene.add(buildInstanced(CL,{cast:false}).mesh);

/* ============ lights on posts ============ */
const lhLight = new THREE.PointLight(0xffd27a,0.9,30); lhLight.position.set(27,14,-13); scene.add(lhLight);
const lp1 = new THREE.PointLight(0xffd27a,0.6,14); lp1.position.set(-6,8,7);  scene.add(lp1);
const lp2 = new THREE.PointLight(0xffd27a,0.6,14); lp2.position.set(5,8,7);   scene.add(lp2);

/* ============ mouse orbit controls ============ */
const target = new THREE.Vector3(2,5,0);
let theta=0.95, phi=1.12, radius=58, drag=false, px=0, py=0;
function updateCamera(){
  phi = Math.min(Math.PI/2-0.02, Math.max(0.18, phi));
  radius = Math.min(140, Math.max(18, radius));
  camera.position.set(
    target.x + radius*Math.sin(phi)*Math.cos(theta),
    target.y + radius*Math.cos(phi),
    target.z + radius*Math.sin(phi)*Math.sin(theta));
  camera.lookAt(target);
}
const el = renderer.domElement;
el.addEventListener('mousedown', e=>{drag=true; px=e.clientX; py=e.clientY;});
addEventListener('mousemove', e=>{
  if(!drag) return;
  theta += (e.clientX-px)*0.005;
  phi   += (e.clientY-py)*0.005;
  px=e.clientX; py=e.clientY; updateCamera();
});
addEventListener('mouseup', ()=>drag=false);
addEventListener('wheel', e=>{ radius *= (e.deltaY>0?1.1:0.9); updateCamera(); }, {passive:true});
el.addEventListener('touchstart', e=>{ if(e.touches.length===1){drag=true; px=e.touches[0].clientX; py=e.touches[0].clientY;} }, {passive:true});
el.addEventListener('touchmove', e=>{
  if(drag && e.touches.length===1){
    const t0=e.touches[0];
    theta += (t0.clientX-px)*0.005; phi += (t0.clientY-py)*0.005;
    px=t0.clientX; py=t0.clientY; updateCamera();
  }
}, {passive:true});
addEventListener('touchend', ()=>drag=false);
addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
updateCamera();

/* ============ animation ============ */
const clock = new THREE.Clock();
const wm = new THREE.Matrix4();
const wp = waterObj.pos;
function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  // rolling waves
  for(let i=0;i<wp.length;i+=3){
    const x=wp[i], z=wp[i+2];
    wm.makeTranslation(x, Math.sin(t*1.6 + x*0.5 + z*0.33)*0.12, z);
    waterObj.mesh.setMatrixAt(i/3, wm);
  }
  waterObj.mesh.instanceMatrix.needsUpdate = true;

  // the ship at her moorings
  shipGroup.position.y = Math.sin(t*0.9)*0.1;
  shipGroup.rotation.x = Math.sin(t*1.15)*0.018;   // roll
  shipGroup.rotation.z = Math.sin(t*0.7)*0.012;    // pitch

  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

**What's in the scene:**
- A three-masted voxel sailing ship (tapered hull, gold stripe, stern castle, crows' nest, billowing square sails, red flag, mooring rope) gently rocking at her ropes
- A plank quay with posts, crates, barrels, bollards, and lamp posts
- A warehouse and three houses with stepped gable roofs on the grassy shore
- A stone breakwater with a red-banded lighthouse marking the harbor entrance
- Animated waves, drifting clouds, seagulls, soft shadows, and fog for depth

Everything is built procedurally as voxels and rendered with a single `InstancedMesh` per group, so it renders instantly with no external assets. Just drag the mouse to explore.