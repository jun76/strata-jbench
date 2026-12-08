Here's a complete, self-contained voxel harbor scene. Paste it into a single `.html` file and open it in Chrome (it pulls Three.js from a CDN, so you need internet).

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ec9ee;font-family:system-ui,'Segoe UI',Arial,sans-serif}
  #ui{position:fixed;left:14px;bottom:12px;z-index:10;color:#fff;background:rgba(10,25,40,.6);
      padding:10px 14px;border-radius:10px;font-size:13px;line-height:1.5;pointer-events:none}
  #ui b{font-size:14px}
  #err{position:fixed;inset:0;display:none;place-items:center;color:#fff;background:#20304a;
       font-size:16px;text-align:center;padding:20px;z-index:20}
</style>
</head>
<body>
<div id="ui"><b>⛵ Voxel Harbor — A Sailing Ship Calling at a Harbor</b><br>
Drag to orbit · Scroll to zoom · Right-drag (or Shift+drag) to pan · Press R to reset the view</div>
<div id="err">Could not load Three.js from the CDN.<br>Please check your internet connection and reload.</div>

<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
<script>
(function(){
'use strict';
if(!window.THREE){document.getElementById('err').style.display='grid';return;}

/* ---------- renderer / scene / camera ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ec9ee);
scene.fog = new THREE.Fog(0x8ec9ee, 90, 220);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 600);

const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio||1, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.touchAction = 'none';
document.body.appendChild(renderer.domElement);

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xcfe6ff, 0x33506e, 0.85));
const sunLight = new THREE.DirectionalLight(0xfff0cd, 1.1);
sunLight.position.set(55, 75, 30);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
const sc = sunLight.shadow.camera;
sc.left=-60; sc.right=60; sc.top=60; sc.bottom=-60; sc.near=10; sc.far=240;
sc.updateProjectionMatrix();
sunLight.shadow.bias = -0.0004;
scene.add(sunLight);

const lampLight = new THREE.PointLight(0xffd98a, 0.9, 34, 2);
lampLight.position.set(26, 10.5, 11);
scene.add(lampLight);

const sunBall = new THREE.Mesh(
  new THREE.SphereGeometry(7, 24, 24),
  new THREE.MeshBasicMaterial({color:0xffdf6b, fog:false}));
sunBall.position.set(70, 95, 38);
scene.add(sunBall);

/* ---------- voxel data ---------- */
const worldMap = new Map();   // "x,y,z" -> color
const glowMap  = new Map();
const shipMap  = new Map();
const key = (x,y,z)=>x+','+y+','+z;

function wv(x,y,z,c){ worldMap.set(key(x,y,z), c); }
function wbox(x0,x1,y0,y1,z0,z1,c){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++) wv(x,y,z,c);
}
function wglow(x,y,z,c){ worldMap.delete(key(x,y,z)); glowMap.set(key(x,y,z), c); }
function sv(x,y,z,c){ shipMap.set(key(x,y,z), c); }
function sbox(x0,x1,y0,y1,z0,z1,c){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++) sv(x,y,z,c);
}
function jit(c, amt){
  const col = new THREE.Color(c);
  const f = 1 + (Math.random()*2-1)*amt;
  col.r=Math.min(1,col.r*f); col.g=Math.min(1,col.g*f); col.b=Math.min(1,col.b*f);
  return '#'+col.getHexString();
}

/* ---------- the sailing ship ---------- */
const hullHw = x => { const a=Math.abs(x); return a<=9?4 : a<=11?3 : 2; };

for(let x=-8;x<=8;x++){ const hw=Math.abs(x)<=6?2:1; for(let z=-hw;z<=hw;z++) sv(x,1,z,'#3b2717'); }
for(let x=-10;x<=10;x++){ const a=Math.abs(x), hw=a<=7?3:a<=9?2:1; for(let z=-hw;z<=hw;z++) sv(x,2,z,'#46301c'); }
for(let x=-11;x<=11;x++){ const a=Math.abs(x), hw=a<=8?3:a<=10?2:1; for(let z=-hw;z<=hw;z++) sv(x,3,z,'#523722'); }
for(let x=-12;x<=12;x++){ const hw=hullHw(x); for(let z=-hw;z<=hw;z++) sv(x,4,z,'#c9a35c'); }
[-6,-3,0,3,6].forEach(x=>{ sv(x,3,3,'#1d1d24'); sv(x,3,-3,'#1d1d24'); });   // gunports

for(let x=-7;x<=11;x++){ const hw=hullHw(x); sv(x,5,hw,'#7c4a24'); sv(x,5,-hw,'#7c4a24'); }
for(let z=-2;z<=2;z++) sv(12,5,z,'#7c4a24');                                // bow rail
for(let z=-2;z<=2;z++) sv(-12,5,z,'#7c4a24');                              // stern rail
sv(-12,5,-1,'#ffd76a'); sv(-12,5,0,'#ffd76a'); sv(-12,5,1,'#ffd76a');      // stern gallery windows

sbox(-11,-9,5,5,-3,3,'#c9a35c');                                           // quarterdeck
for(let x=-11;x<=-9;x++){ sv(x,6,3,'#7c4a24'); sv(x,6,-3,'#7c4a24'); }
for(let z=-3;z<=3;z++) sv(-11,6,z,'#7c4a24');

sbox(3,5,5,6,-2,2,'#8a5a30');                                              // cabin
sbox(3,5,7,7,-2,2,'#c9a35c');
sv(4,5,2,'#3a2715'); sv(3,6,2,'#ffd76a'); sv(5,6,2,'#ffd76a');

sbox(-4,-2,5,5,-1,1,'#4e3018');                                            // hatch cover

function mast(x,y0,y1){ for(let y=y0;y<=y1;y++) sv(x,y,0,'#6d4b26'); }
function yard(x,y,hw){ for(let z=-hw;z<=hw;z++) sv(x,y,z,'#5a3d1f'); }
function sail(x,yardY,hw,h){
  for(let r=1;r<=h;r++){
    const y=yardY-r;
    for(let z=-hw;z<=hw;z++){
      if(r===1 && Math.abs(z)===hw) continue;          // rounded top corners
      sv(x,y,z,'#f2efe4');
    }
  }
}
mast(7,5,15);  yard(7,14,2); yard(7,11,3); yard(7,8,4);
sail(7,14,2,2); sail(7,11,3,2); sail(7,8,4,2);         // fore mast + sails
mast(0,5,19);  yard(0,18,3); yard(0,14,4); yard(0,10,5);
sail(0,18,3,3); sail(0,14,4,3); sail(0,10,5,3);        // main mast + sails
mast(-8,5,13); yard(-8,12,3); sail(-8,12,3,3);         // mizzen mast + sail

sv(1,19,0,'#d0342b'); sv(8,15,0,'#2f6fa8'); sv(-7,13,0,'#d0342b');          // flags
for(let x=13;x<=15;x++) sv(x,4,0,'#6d4b26');                                // bowsprit
sv(-12,6,0,'#6d4b26'); sv(-12,7,0,'#6d4b26'); sv(-12,8,0,'#6d4b26'); sv(-12,9,0,'#d0342b'); // stern staff
sv(2,5,2,'#b98d52');                                                      // crate being loaded onto deck

/* ---------- water ---------- */
const foam = new Set();
for(let x=-11;x<=11;x++){ foam.add(x+',5'); foam.add(x+',-5'); }
for(let z=-2;z<=2;z++){ foam.add('-13,'+z); foam.add('13,'+z); }
for(let x=-28;x<=28;x++) for(let z=-22;z<=7;z++){
  let top;
  if(foam.has(x+','+z)) top = jit('#d9edf6', 0.04);
  else if(((x*7+z*13)%11+11)%11===0) top = jit('#3f83bd', 0.05);
  else top = jit('#2f6ca4', 0.06);
  wv(x,0,z,top);
  wv(x,-1,z,jit('#214f7d',0.05));
}

/* ---------- quay / pier ---------- */
for(let x=-28;x<=28;x++) for(let z=8;z<=20;z++){
  wv(x,1,z,jit('#5f4123',0.06));
  const top = (z===8) ? '#7c5128' : (z%4===1 ? '#9a6c3a' : '#b08048');
  wv(x,2,z,jit(top,0.05));
}
wv(-10,3,8,'#26262c'); wv(10,3,8,'#26262c');                                // bollards
[[-10,4,4],[-10,4,5],[-10,3,6],[-10,3,7]].forEach(p=>wv(p[0],p[1],p[2],'#26262c')); // mooring lines
[[10,4,4],[10,3,5],[10,3,6],[10,3,7]].forEach(p=>wv(p[0],p[1],p[2],'#26262c'));

/* ---------- warehouse ---------- */
const WX0=-22, WX1=-13, WZ0=10, WZ1=18;
for(let y=3;y<=8;y++) for(let x=WX0;x<=WX1;x++) for(let z=WZ0;z<=WZ1;z++){
  if(!(x===WX0||x===WX1||z===WZ0||z===WZ1)) continue;
  if((x===WX0||x===WX1)&&(z===WZ0||z===WZ1)){ wv(x,y,z,'#6d4520'); continue; }
  if(z===WZ0 && x>=-19 && x<=-15 && y>=3 && y<=6){ wv(x,y,z,'#4a3018'); continue; } // big doors
  if(y===6){
    if(z===WZ0 && (x===-21||x===-14)){ wglow(x,y,z,'#ffd76a'); continue; }
    if((x===WX0||x===WX1) && (z===12||z===16)){ wglow(x,y,z,'#ffd76a'); continue; }
  }
  wv(x,y,z,jit('#e8d8ac',0.03));
}
for(let y=9;y<=13;y++){                                     // stepped roof
  const h=y-9;
  for(let x=WX0;x<=WX1;x++) for(let z=WZ0+h;z<=WZ1-h;z++)
    wv(x,y,z, jit((y===13&&z===14)?'#8f3325':'#b5432e', 0.05));
}
for(let y=9;y<=13;y++){                                     // gable ends
  const h=y-9;
  for(let z=WZ0+h;z<=WZ1-h;z++){ wv(WX0,y,z,'#e8d8ac'); wv(WX1,y,z,'#e8d8ac'); }
}

/* ---------- harbour crane (loading a crate onto the ship) ---------- */
wbox(1,3,3,3,8,8,'#3f4650');
for(let y=4;y<=9;y++) wv(2,y,8,'#3f4650');
for(let z=2;z<=10;z++) wv(2,9,z,'#4a545f');
wv(2,8,2,'#23262b'); wv(2,7,2,'#23262b'); wv(2,6,2,'#23262b');

/* ---------- containers, barrels, crates ---------- */
wbox(8,11,3,4,12,13,'#c0392b');   wbox(8,10,5,6,12,13,'#2f6fa8');
wbox(14,17,3,4,12,13,'#e0b32a');  wbox(15,17,5,6,12,13,'#2e9e5b');
wbox(-27,-24,3,4,11,12,'#2e9e8f');
wv(-20,3,9,'#8a5a2e'); wv(-19,3,9,'#8a5a2e'); wv(-18,3,9,'#8a5a2e');
wv(-16,3,9,'#b98d52'); wv(-16,4,9,'#b98d52'); wv(-12,3,9,'#b98d52');

/* ---------- lighthouse ---------- */
for(let y=3;y<=9;y++) for(let x=25;x<=27;x++) for(let z=10;z<=12;z++)
  wv(x,y,z, jit((y>=5&&y<=6)?'#d0342b':'#f2f2ea', 0.03));
for(let x=25;x<=27;x++) for(let z=10;z<=12;z++){
  if(x===26&&z===11) wglow(26,10,11,'#ffd76a'); else wv(x,10,z,'#3f4650');
}
wbox(25,27,11,11,10,12,'#d0342b');
wv(26,12,11,'#3f4650');

/* ---------- lamps, rocks, buoys, dinghy ---------- */
function lamp(x){ for(let y=3;y<=6;y++) wv(x,y,9,'#2b2b31'); wglow(x,7,9,'#ffd76a'); }
lamp(-6); lamp(16);
[[24,1,-14],[25,1,-14],[25,1,-13],[24,2,-14],[26,1,-13],
 [-24,1,2],[-23,1,2],[-24,1,3],[-23,2,3]].forEach(p=>wv(p[0],p[1],p[2],jit('#7d818a',0.08)));
wv(-16,1,-6,'#d0342b'); wv(-16,2,-6,'#f2f2ea');
wv(16,1,-12,'#2e9e5b'); wv(16,2,-12,'#f2f2ea');
wbox(-24,-20,1,1,-9,-7,'#7a4a24');
for(let x=-24;x<=-20;x++){ wv(x,2,-9,'#8f6136'); wv(x,2,-7,'#8f6136'); }
for(let z=-9;z<=-7;z++){ wv(-24,2,z,'#8f6136'); wv(-20,2,z,'#8f6136'); }

/* ---------- build instanced meshes ---------- */
const boxGeo = new THREE.BoxGeometry(1,1,1);
function buildInstanced(list, material){
  const mesh = new THREE.InstancedMesh(boxGeo, material, list.length);
  const m4 = new THREE.Matrix4(), col = new THREE.Color();
  list.forEach((v,i)=>{
    m4.makeTranslation(v.x, v.y, v.z);
    mesh.setMatrixAt(i, m4);
    mesh.setColorAt(i, col.set(v.color));
  });
  if(mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = true; mesh.receiveShadow = true;
  mesh.frustumCulled = false;
  scene.add(mesh);
  return mesh;
}
const fromMap = m => Array.from(m, ([k,c])=>{
  const [x,y,z]=k.split(',').map(Number); return {x,y,z,color:c};
});
buildInstanced(fromMap(worldMap), new THREE.MeshLambertMaterial({color:0xffffff}));
buildInstanced(fromMap(glowMap),  new THREE.MeshBasicMaterial({color:0xffffff}));
const shipMesh = buildInstanced(fromMap(shipMap), new THREE.MeshLambertMaterial({color:0xffffff}));

/* ---------- gulls ---------- */
const gullGroup = new THREE.Group();
const gullMesh = new THREE.InstancedMesh(boxGeo, new THREE.MeshLambertMaterial({color:0xffffff}), 4);
const gm = new THREE.Matrix4(), gc = new THREE.Color();
for(let i=0;i<4;i++){
  const a=i*Math.PI/2+0.4, r=15+(i%2)*4;
  gm.compose(new THREE.Vector3(r*Math.cos(a),(i%2)*2,r*Math.sin(a)),
             new THREE.Quaternion(), new THREE.Vector3(0.9,0.9,0.9));
  gullMesh.setMatrixAt(i,gm);
  gullMesh.setColorAt(i, gc.set(i%2?'#e8e8ec':'#ffffff'));
}
gullMesh.frustumCulled=false; gullMesh.castShadow=false;
gullGroup.position.set(0,21,-4);
gullGroup.add(gullMesh);
scene.add(gullGroup);

/* ---------- clouds ---------- */
function makeCloud(cells,x,y,z){
  const mesh = new THREE.InstancedMesh(boxGeo, new THREE.MeshLambertMaterial({color:0xffffff}), cells.length);
  const m4=new THREE.Matrix4(), col=new THREE.Color();
  cells.forEach((c,i)=>{
    m4.makeTranslation(c[0],c[1],c[2]);
    mesh.setMatrixAt(i,m4);
    mesh.setColorAt(i, col.set(jit('#f4f6f8',0.03)));
  });
  mesh.castShadow=true; mesh.receiveShadow=false; mesh.frustumCulled=false;
  mesh.position.set(x,y,z);
  scene.add(mesh);
  return mesh;
}
const clouds = [
  makeCloud([[0,0,0],[1,0,0],[2,0,0],[3,0,0],[1,1,0],[2,1,0],[1,0,1],[2,0,1],[0,0,1]], -28,26,-18),
  makeCloud([[0,0,0],[1,0,0],[2,0,0],[0,1,0],[1,1,0],[2,1,0],[3,1,0],[1,0,1]],           4,30,-30),
  makeCloud([[0,0,0],[1,0,0],[2,0,0],[1,1,0],[0,1,0],[2,0,1]],                          18,25,  6),
];

/* ---------- mouse / touch controls (orbit, zoom, pan) ---------- */
let sph = {r:58, phi:1.02, theta:2.55};
const target = new THREE.Vector3(0,5,0);
function updateCamera(){
  const sp=Math.sin(sph.phi), cp=Math.cos(sph.phi);
  camera.position.set(
    target.x + sph.r*sp*Math.sin(sph.theta),
    target.y + sph.r*cp,
    target.z + sph.r*sp*Math.cos(sph.theta));
  camera.lookAt(target);
}
function rotate(dx,dy){
  sph.theta -= dx*0.005;
  sph.phi = Math.max(0.12, Math.min(1.5, sph.phi + dy*0.005));
}
function pan(dx,dy){
  const k = sph.r*0.0011;
  const right = new THREE.Vector3().setFromMatrixColumn(camera.matrix,0);
  const up    = new THREE.Vector3().setFromMatrixColumn(camera.matrix,1);
  target.addScaledVector(right,-dx*k);
  target.addScaledVector(up, dy*k);
}
const canvas = renderer.domElement;
const ptrs = new Map();
let pinch = null;
function pinchInfo(){
  const a=[...ptrs.values()];
  return {d:Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y), mx:(a[0].x+a[1].x)/2, my:(a[0].y+a[1].y)/2};
}
canvas.addEventListener('pointerdown', e=>{
  try{canvas.setPointerCapture(e.pointerId);}catch(_){}
  ptrs.set(e.pointerId,{x:e.clientX,y:e.clientY,button:e.button});
  if(ptrs.size===2) pinch = pinchInfo();
});
canvas.addEventListener('pointermove', e=>{
  const p = ptrs.get(e.pointerId); if(!p) return;
  const dx=e.clientX-p.x, dy=e.clientY-p.y;
  p.x=e.clientX; p.y=e.clientY;
  if(ptrs.size===1){
    if(p.button===2 || e.shiftKey) pan(dx,dy); else rotate(dx,dy);
  }else if(ptrs.size===2 && pinch){
    const cur = pinchInfo();
    sph.r = Math.max(15, Math.min(160, sph.r*(1-(cur.d-pinch.d)*0.004)));
    pan(cur.mx-pinch.mx, cur.my-pinch.my);
    pinch = cur;
  }
});
const dropPtr = e=>{ ptrs.delete(e.pointerId); if(ptrs.size<2) pinch=null; };
canvas.addEventListener('pointerup', dropPtr);
canvas.addEventListener('pointercancel', dropPtr);
canvas.addEventListener('wheel', e=>{
  e.preventDefault();
  sph.r = Math.max(15, Math.min(160, sph.r*(1+e.deltaY*0.0012)));
},{passive:false});
canvas.addEventListener('contextmenu', e=>e.preventDefault());
addEventListener('keydown', e=>{
  if(e.key==='r'||e.key==='R'){ sph={r:58,phi:1.02,theta:2.55}; target.set(0,5,0); }
});
addEventListener('resize', ()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

/* ---------- animate: ship bobbing, gulls circling, clouds drifting ---------- */
let prev = performance.now();
function animate(){
  requestAnimationFrame(animate);
  const now = performance.now();
  const dt = Math.min((now-prev)/1000, 0.05); prev = now;
  const t = now/1000;
  shipMesh.position.y = Math.sin(t*0.9)*0.22;
  shipMesh.rotation.z = Math.sin(t*0.7)*0.012;
  shipMesh.rotation.x = Math.sin(t*0.5+1.3)*0.015;
  gullGroup.rotation.y = t*0.25;
  clouds.forEach((c,i)=>{
    c.position.x += (0.5+i*0.25)*dt;
    if(c.position.x > 46) c.position.x = -46;
  });
  updateCamera();
  renderer.render(scene, camera);
}
updateCamera();
animate();
</script>
</body>
</html>
```

**What you get:**
- A three-masted voxel sailing ship (hull with gunports, quarterdeck, cabin, bulwarks, bowsprit, stern gallery windows, flags) moored alongside a wooden quay.
- The harbor side: a brick warehouse with lit windows and big loading doors, a dockside crane lowering a crate onto the ship's deck, colored cargo containers, barrels, lampposts, bollards with mooring lines, a striped lighthouse with a glowing lantern, rocky islets, buoys, and a small dinghy.
- Ambient life: the ship gently bobs and rolls, gulls circle overhead, clouds drift, and soft shadows update live.
- Controls: **drag** to orbit, **scroll** to zoom, **right-drag or Shift-drag** to pan (touch: one finger orbits, two fingers pinch/pan), **R** resets the view.

Everything is built with a handful of `InstancedMesh` objects (~6,000 voxels total), so it renders instantly and stays smooth in Chrome.