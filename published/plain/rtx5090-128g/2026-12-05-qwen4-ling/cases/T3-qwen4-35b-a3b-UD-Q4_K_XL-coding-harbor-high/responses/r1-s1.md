Here's a complete, self-contained voxel harbor scene. Save it as an `.html` file and open in Chrome — it loads Three.js from a CDN, uses a single instanced draw call for ~14k voxels, and has orbit/zoom controls plus animated water, a bobbing ship, drifting clouds, gulls, and a pulsing lighthouse lamp.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calls at Port</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#9fd4f2}
  #hud{position:fixed;left:16px;top:14px;z-index:2;color:#fff;
       font:14px/1.55 "Segoe UI",system-ui,sans-serif;
       text-shadow:0 1px 4px rgba(0,20,40,.55);pointer-events:none;user-select:none}
  #hud b{display:block;font-size:18px;letter-spacing:.3px}
</style>
</head>
<body>
<div id="hud"><b>⛵ A Sailing Ship Calls at the Harbor</b>drag to orbit &nbsp;·&nbsp; scroll to zoom</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
if(!window.THREE){
  document.body.insertAdjacentHTML('beforeend',
   '<p style="color:#123;font:16px sans-serif;padding:2em">Could not load Three.js from the CDN — check your internet connection and reload.</p>');
  return;
}

/* ---------------- renderer / scene / camera ---------------- */
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd4f2);
scene.fog = new THREE.Fog(0x9fd4f2, 95, 240);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 600);

/* ---------------- lights ---------------- */
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3f6f8f, 0.75));
const sun = new THREE.DirectionalLight(0xfff1d6, 0.95);
sun.position.set(-55,75,-55);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-65,right:65,top:65,bottom:-65,near:20,far:220});
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.25;
sun.target.position.set(8,0,0);
scene.add(sun, sun.target);

const sunDisc = new THREE.Mesh(
  new THREE.SphereGeometry(7,16,16),
  new THREE.MeshBasicMaterial({color:0xffd75e, fog:false}));
sunDisc.position.set(-110,120,-110);
scene.add(sunDisc);

/* deep seabed so you never see under the water */
const seabed = new THREE.Mesh(
  new THREE.PlaneGeometry(500,500),
  new THREE.MeshLambertMaterial({color:0x14405f}));
seabed.rotation.x = -Math.PI/2;
seabed.position.y = -3;
seabed.receiveShadow = true;
scene.add(seabed);

/* ---------------- voxel plumbing ---------------- */
const boxGeo = new THREE.BoxGeometry(1,1,1);
const world  = new Map();                 // static scene voxels ("x,y,z" -> color)
const set = (x,y,z,c)=>world.set(x+','+y+','+z,c);

function buildInstanced(list, opts){
  opts = opts || {};
  const mat  = new THREE.MeshLambertMaterial({color:0xffffff});
  const mesh = new THREE.InstancedMesh(boxGeo, mat, list.length);
  const m = new THREE.Matrix4(), col = new THREE.Color();
  for(let i=0;i<list.length;i++){
    const v = list[i];
    m.makeTranslation(v.x, v.y, v.z);
    mesh.setMatrixAt(i,m);
    col.setHex(v.c);
    const f = 1 + (Math.random()*2-1)*0.06;   // subtle per-voxel shade variation
    col.r = Math.min(1,col.r*f); col.g = Math.min(1,col.g*f); col.b = Math.min(1,col.b*f);
    mesh.setColorAt(i,col);
  }
  mesh.castShadow    = opts.cast    !== false;
  mesh.receiveShadow = opts.receive !== false;
  mesh.frustumCulled = false;
  return mesh;
}
function mapToList(map){
  const out=[];
  map.forEach((c,key)=>{const p=key.split(',').map(Number);out.push({x:p[0],y:p[1],z:p[2],c:c});});
  return out;
}

/* ---------------- quay / land ---------------- */
for(let z=-44; z<=44; z++){
  for(let y=0;y<=3;y++) set(29,y,z, y===3 ? 0xd9c68d : 0xb39c66);   // cliff face
  for(let x=30;x<=44;x++) set(x,3,z, Math.random()<0.18 ? 0xcbb87e : 0xd9c68d);
}
for(let x=29;x<=44;x++) for(let y=0;y<=3;y++){ set(x,y,44,0xb39c66); set(x,y,-44,0xb39c66); }
for(let x=30;x<=44;x++){ set(x,1,40,0xa8925f); set(x,2,40,0xa8925f); set(x,1,-40,0xa8925f); set(x,2,-40,0xa8925f); }

/* wooden pier */
for(let x=16;x<=28;x++) for(let z=-20;z<=20;z++){
  set(x,3,z, x%2 ? 0x9a6a35 : 0x8a5a2b);
  for(let y=0;y<=2;y++) set(x,y,z, y===0 ? 0x4a3320 : 0x5f452a);
}
/* bollards */
for(let z=-18;z<=18;z+=6){ set(17,4,z,0x3a2a18); set(17,5,z,0x55402a); }
/* lamp posts */
const lampZ=[-15,-3,9];
lampZ.forEach(z=>{ set(17,4,z,0x2f2417); set(17,5,z,0x2f2417); set(17,6,z,0x2f2417); set(17,7,z,0xffd97a); });

/* cargo: crates & barrels */
function crate(cx,cz){ for(let x=0;x<2;x++)for(let z=0;z<2;z++)for(let y=0;y<2;y++) set(cx+x,4+y,cz+z, y?0xc19a5b:0xa8834b); }
crate(19,8); crate(22,12); crate(19,-4); crate(24,2); crate(21,-11);
function barrel(cx,cz){ set(cx,4,cz,0x6e4a2a); set(cx,5,cz,0x8a5f36); }
barrel(21,10); barrel(25,-6); barrel(18,-12); barrel(26,7);

/* little cargo derrick */
for(let y=4;y<=8;y++) set(25,y,14,0x4a3220);
set(24,9,14,0x4a3220); set(23,10,14,0x4a3220); set(22,11,14,0x4a3220);
set(22,10,14,0xc19a5b);   /* suspended crate */

/* ---------------- waterfront warehouses ---------------- */
/* Warehouse A — brick */
for(let x=31;x<=38;x++)for(let z=-16;z<=-4;z++)for(let y=4;y<=9;y++) set(x,y,z,0x9c5038);
for(let i=0;i<5;i++)for(let x=30+i;x<=39-i;x++)for(let z=-16;z<=-4;z++) set(x,10+i,z, i===4?0x3c414d:0x4a505e);
for(let y=4;y<=6;y++)for(let z=-11;z<=-9;z++) set(31,y,z,0x2a1c10);           // door
[-15,-13,-7,-5].forEach(z=>{ set(31,6,z,0x24344f); set(31,7,z,0x24344f); });  // windows
[-14,-11,-8,-5].forEach(z=>set(38,7,z,0x24344f));
for(let y=14;y<=16;y++) set(36,y,-7,0x6e3b2e); set(36,17,-7,0x555555);        // chimney

/* Warehouse B — plaster & tile roof */
for(let x=33;x<=44;x++)for(let z=6;z<=18;z++)for(let y=4;y<=8;y++) set(x,y,z,0xd8b878);
for(let i=0;i<6;i++)for(let x=32+i;x<=45-i;x++)for(let z=6;z<=18;z++) set(x,9+i,z, i===5?0x7e3128:0x9c4438);
for(let y=4;y<=6;y++)for(let z=11;z<=13;z++) set(33,y,z,0x2a1c10);
[8,16].forEach(z=>{ set(33,6,z,0x24344f); set(33,7,z,0x24344f); });
set(33,7,12,0x24344f);
[9,12,15].forEach(z=>set(44,6,z,0x24344f));
for(let y=15;y<=17;y++) set(40,y,10,0x6e3b2e); set(40,18,10,0x555555);

/* ---------------- lighthouse at pier's end ---------------- */
const LX=20, LZ=-17;
for(let y=4;y<=13;y++){
  const c = (Math.floor((y-4)/2)%2) ? 0xc44536 : 0xf2efe6;
  for(let dx=-1;dx<=1;dx++)for(let dz=-1;dz<=1;dz++)
    if(Math.abs(dx)+Math.abs(dz)<=1) set(LX+dx,y,LZ+dz,c);
}
for(let dx=-1;dx<=1;dx++)for(let dz=-1;dz<=1;dz++) set(LX+dx,14,LZ+dz,0x2b2b33);
set(LX,15,LZ,0xffe08a);
set(LX,16,LZ,0x2b2b33);
const lampLight = new THREE.PointLight(0xffd27a, 0.9, 45, 2);
lampLight.position.set(LX,15.6,LZ);
scene.add(lampLight);
lampZ.forEach(z=>{ const p=new THREE.PointLight(0xffc46b,0.5,16,2); p.position.set(17,7.6,z); scene.add(p); });

/* build the static world mesh (one draw call) */
scene.add(buildInstanced(mapToList(world)));

/* ---------------- animated water ---------------- */
const waterList=[], pal=[0x2c6ba3,0x2f74ad,0x3579b3,0x2a639a];
for(let x=-40;x<=40;x++)for(let z=-40;z<=40;z++){
  let c = pal[(Math.random()*pal.length)|0];
  if(Math.random()<0.03) c = 0x69a8cf;
  if(x===15 && z>=-20 && z<=20) c = 0x9cc9df;   // foam against the pier
  if(x===8  && z>=-12 && z<=13) c = 0x9cc9df;   // foam along the hull
  waterList.push({x:0,y:0,z:0,c:c,wx:x,wz:z});
}
const waterMesh = buildInstanced(waterList,{cast:false});
waterMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(waterMesh);
const dummy = new THREE.Object3D();
function animateWater(t){
  for(let i=0;i<waterList.length;i++){
    const v = waterList[i];
    dummy.position.set(v.wx,
      Math.sin(t*1.6 + v.wx*0.55 + v.wz*0.35)*0.12 + Math.sin(t*0.9 + v.wz*0.2)*0.05,
      v.wz);
    dummy.updateMatrix();
    waterMesh.setMatrixAt(i,dummy.matrix);
  }
  waterMesh.instanceMatrix.needsUpdate = true;
}

/* ---------------- the sailing ship ---------------- */
const shipMap = new Map();
const sadd = (x,y,z,c)=>shipMap.set(x+','+y+','+z,c);
(function buildShip(){
  const hull=0x5b3a1e, hullD=0x4a2f18, deck=0x9c6b34, deck2=0x8a5a2b,
        rail=0x6e4622, red=0x7e2f26, gold=0xd9a441, mast=0x3f2d1c,
        sail=0xf4f1e6, sail2=0xe9e4d2, dark=0x2a1c10;
  const CX=11;
  const hwAt = z => z<=-12 ? 1 : z<=8 ? 2 : z<=12 ? 1 : 0;
  const topAt= z => z<=-11 ? 4 : z<=-9 ? 3 : z>=9 ? 3 : 2;

  for(let z=-12;z<=13;z++){                       // hull, bow & stern castles
    const hw=hwAt(z), top=topAt(z);
    for(let x=CX-hw;x<=CX+hw;x++)for(let y=0;y<=top;y++){
      let c;
      if(y===0) c=red;
      else if(y===2 && Math.abs(x-CX)===hw && z>=-8 && z<=8) c=gold;   // gold stripe
      else if(y===top) c = ((x+z)&1) ? deck : deck2;                    // deck planks
      else c = ((x*7+z*13)&3)===0 ? hullD : hull;
      sadd(x,y,z,c);
    }
  }
  for(let z=-8;z<=8;z++){ sadd(CX-2,3,z,rail); sadd(CX+2,3,z,rail); }   // bulwarks
  for(let z=-11;z<=-9;z++){ sadd(CX-2,4,z,rail); sadd(CX+2,4,z,rail); }
  sadd(10,3,-12,dark); sadd(12,3,-12,dark);                              // stern windows
  sadd(CX,5,-12,mast); sadd(CX,6,-12,0xffd97a);                          // stern lantern
  for(let x=10;x<=12;x++)for(let z=-2;z<=2;z++) sadd(x,2,z,0x6e4622);    // hatch
  sadd(11,3,14,mast); sadd(11,4,15,mast); sadd(11,4,16,mast); sadd(11,5,17,mast); // bowsprit
  for(let y=3;y<=17;y++) sadd(CX,y,0,mast); sadd(CX,18,0,mast);          // main mast
  for(let y=3;y<=13;y++) sadd(CX,y,7,mast);                              // fore mast
  for(let y=3;y<=12;y++) sadd(CX,y,-8,mast);                             // mizzen mast

  const sailBlock=(z,y0,y1,w)=>{
    for(let y=y0;y>=y1;y--){
      const h=w[y-y0]; if(h===undefined) continue;
      for(let x=CX-h;x<=CX+h;x++){ if(x===CX) continue; sadd(x,y,z,(y&1)?sail:sail2); }
    }
  };
  for(let x=6;x<=16;x++) sadd(x,16,0,mast);   sailBlock(0,15,12,{0:3,1:4,2:4,3:3}); // main upper
  for(let x=6;x<=16;x++) sadd(x,11,0,mast);   sailBlock(0,10,6, {0:4,1:5,2:5,3:4,4:3}); // main course
  for(let x=8;x<=14;x++) sadd(x,12,7,mast);   sailBlock(7,11,8, {0:3,1:3,2:2,3:2});   // fore
  for(let x=8;x<=14;x++) sadd(x,11,-8,mast);  sailBlock(-8,10,7,{0:3,1:3,2:2,3:2});   // mizzen

  sadd(12,17,0,0xc44536); sadd(13,17,0,0xc44536); sadd(12,16,0,0xc44536); // flag
  sadd(12,13,7,0xc44536);
})();
const shipGroup = new THREE.Group();
shipGroup.add(buildInstanced(mapToList(shipMap)));
shipGroup.position.y = 0.5;
scene.add(shipGroup);

/* ---------------- clouds & gulls ---------------- */
const clouds=[];
function makeCloud(x,y,z,s){
  const g=new THREE.Group();
  const mat=new THREE.MeshLambertMaterial({color:0xfbfdff});
  [[0,0,0],[1,0,0],[2,0,0],[3,0,0],[4,0,0],[1,0,1],[2,0,1],[3,0,1],
   [2,0,-1],[3,0,-1],[2,1,0],[3,1,0]].forEach(c=>{
    const m=new THREE.Mesh(boxGeo,mat); m.position.set(c[0],c[1],c[2]); m.castShadow=true; g.add(m);
  });
  g.scale.setScalar(s); g.position.set(x,y,z);
  g.userData={x0:x, sp:0.5+Math.random()*0.7};
  scene.add(g); clouds.push(g);
}
makeCloud(-30,24,-26,1.5); makeCloud(8,28,22,1.1); makeCloud(30,23,-6,0.9); makeCloud(-12,27,34,1.3);

const gullPivot=new THREE.Group(); scene.add(gullPivot);
const gulls=[];
function makeGull(r,h,a){
  const g=new THREE.Group();
  const wm=new THREE.MeshLambertMaterial({color:0xffffff});
  const gm=new THREE.MeshLambertMaterial({color:0x8f9aa5});
  const b=new THREE.Mesh(boxGeo,wm);  b.scale.set(0.9,0.5,0.45); g.add(b);
  const l=new THREE.Mesh(boxGeo,gm);  l.scale.set(0.8,0.12,0.3); l.position.set(-0.75,0.05,0); g.add(l);
  const r2=new THREE.Mesh(boxGeo,gm); r2.scale.set(0.8,0.12,0.3); r2.position.set(0.75,0.05,0); g.add(r2);
  g.position.set(Math.cos(a)*r,h,Math.sin(a)*r);
  g.rotation.y=-Math.PI/2-a;
  g.userData={h:h,a:a,l:l,r:r2};
  gullPivot.add(g); gulls.push(g);
}
makeGull(17,13,0.5); makeGull(22,15.5,2.5); makeGull(27,11.5,4.5);

/* ---------------- mouse controls (tiny orbit) ---------------- */
const target=new THREE.Vector3(10,4,0);
let azim=3.95, polar=0.42, radius=54;
let dragging=false, px=0, py=0, auto=true;
function updateCam(){
  const cp=Math.cos(polar);
  camera.position.set(
    target.x + radius*cp*Math.sin(azim),
    target.y + radius*Math.sin(polar),
    target.z + radius*cp*Math.cos(azim));
  camera.lookAt(target);
}
addEventListener('pointerdown',e=>{ dragging=true; auto=false; px=e.clientX; py=e.clientY; });
addEventListener('pointermove',e=>{
  if(!dragging) return;
  azim  += (e.clientX-px)*0.005;
  polar -= (e.clientY-py)*0.005;
  polar  = Math.max(0.12, Math.min(1.5, polar));
  px=e.clientX; py=e.clientY;
});
addEventListener('pointerup',()=>dragging=false);
addEventListener('wheel',e=>{
  radius*=Math.exp(e.deltaY*0.001);
  radius=Math.max(14,Math.min(150,radius));
},{passive:true});
addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

/* ---------------- animation loop ---------------- */
const clock=new THREE.Clock();
function tick(){
  requestAnimationFrame(tick);
  const t=clock.getElapsedTime();

  animateWater(t);

  shipGroup.position.y  = 0.5 + Math.sin(t*1.05)*0.13;      // ship bobbing
  shipGroup.rotation.z  = Math.sin(t*0.85)*0.016;
  shipGroup.rotation.x  = Math.sin(t*0.62+1.3)*0.012;

  for(const c of clouds)
    c.position.x = (((c.userData.x0 + t*c.userData.sp + 80) % 160)+160)%160 - 80;

  gullPivot.rotation.y = t*0.22;
  for(const g of gulls){
    g.position.y = g.userData.h + Math.sin(t*2 + g.userData.a*3)*0.9;
    const f = Math.sin(t*7 + g.userData.a*5)*0.55;
    g.userData.l.rotation.z =  f;
    g.userData.r.rotation.z = -f;
  }

  lampLight.intensity = 0.75 + 0.35*Math.sin(t*2.4);         // lighthouse pulse

  if(auto) azim += 0.0011;   // gentle idle spin until first drag
  updateCam();
  renderer.render(scene,camera);
}
updateCam();
tick();
})();
</script>
</body>
</html>
```

**What you get:**
- **The ship** — wooden hull with a gold stripe, raised bow/stern castles, stern gallery windows and lantern, bowsprit, three masts with four squared sails, railings, hatch, and a red flag. It bobs and rolls gently on the swell.
- **The harbor** — a wooden quay with bollards, lit lamp posts, crates, barrels, a working cargo derrick, two gabled waterfront warehouses, and a red-and-white striped lighthouse with a pulsing lamp at the pier's end.
- **Atmosphere** — animated sine-wave water with foam lines against the hull and pier, drifting clouds that cast moving shadows, circling gulls with flapping wings, sun disc, and fog-matched horizon.
- **Interaction** — drag to orbit, scroll to zoom; the camera slowly auto-orbits until you touch it.

Performance note: the whole static scene (quay, land, buildings, lighthouse, cargo — ~9k voxels) is packed into a **single `InstancedMesh` draw call**, with the ship and water as two more, so it runs smoothly even on modest hardware.