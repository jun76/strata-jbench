```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling In</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#071a2b;}
  #hud{position:fixed;left:12px;top:12px;color:#cfe3ff;font:12px/1.4 monospace;pointer-events:none}
</style>
</head>
<body>
<div id="hud">drag to orbit · wheel to zoom · right-drag to pan</div>
<script src="https://cdn.jsdelivr.net/npm/three@0.126.1/build/three.min.js"></script>
<script>
/* ---------- setup ---------- */
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9ecaf2);
scene.fog = new THREE.Fog(0x9ecaf2, 60, 160);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 300);

/* simple orbit controls: left-drag rotate, wheel zoom, right-drag pan */
let orbit = { theta:0.6, phi:1.05, radius:42 };
const center = new THREE.Vector3(0, 4, 0);
function placeCam(){
  camera.position.set(
    center.x + orbit.radius*Math.sin(orbit.phi)*Math.sin(orbit.theta),
    center.y + orbit.radius*Math.cos(orbit.phi),
    center.z + orbit.radius*Math.sin(orbit.phi)*Math.cos(orbit.theta));
  camera.lookAt(center);
}
placeCam();

let dragMode=0, lx=0, ly=0;
renderer.domElement.addEventListener('pointerdown',e=>{dragMode=e.button===2?2:1;lx=e.clientX;ly=e.clientY;});
addEventListener('pointermove',e=>{
  if(!dragMode) return;
  const dx=e.clientX-lx, dy=e.clientY-ly; lx=e.clientX; ly=e.clientY;
  if(dragMode===1){ orbit.theta+=dx*0.005; orbit.phi=Math.max(0.2,Math.min(1.55,orbit.phi+dy*0.005)); }
  else { center.x-=dx*0.06; center.y+=dy*0.06; }
  placeCam();
});
addEventListener('pointerup',()=>dragMode=0);
renderer.domElement.addEventListener('wheel',e=>{
  orbit.radius=Math.max(8,Math.min(120,orbit.radius*(e.deltaY>0?1.1:0.9)));
  placeCam(); e.preventDefault();
},{passive:false});
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});

/* ---------- lighting ---------- */
scene.add(new THREE.AmbientLight(0xffffff,0.45));
const sun = new THREE.DirectionalLight(0xfff2cf,0.9);
sun.position.set(35,60,25); sun.castShadow=true;
sun.shadow.camera.left=-60; sun.shadow.camera.right=60;
sun.shadow.camera.top=60;   sun.shadow.camera.bottom=-60;
sun.shadow.camera.near=1;   sun.shadow.camera.far=150;
scene.add(sun);

/* ---------- voxel helpers ---------- */
const geo = new THREE.BoxGeometry(1,1,1);
const mats = {};
function mat(c){ return mats[c]||(mats[c]=new THREE.MeshStandardMaterial({color:c,roughness:0.85,metalness:0.05})); }
function voxel(x,y,z,c,parent){
  const m = new THREE.Mesh(geo, mat(c));
  m.position.set(x,y,z);
  m.castShadow=true; m.receiveShadow=true;
  (parent||scene).add(m);
  return m;
}
function block(x0,x1,y0,y1,z0,z1,c,parent){
  for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)voxel(x,y,z,c,parent);
}

/* ---------- sea ---------- */
const sea = new THREE.Group();
block(-24,24, -2,-1, -16,16, 0x1c5a8a, sea);          // deep water
const surfMat = new THREE.MeshStandardMaterial({color:0x3a9ad0,roughness:0.6});
const foamMat = new THREE.MeshStandardMaterial({color:0x7fd6f2,roughness:0.6});
const surf=[], foam=[];
for(let x=-24;x<=24;x++)for(let z=-16;z<=16;z++){
  const m=new THREE.Mesh(geo,surfMat); m.position.set(x,0,z);
  m.castShadow=true; m.receiveShadow=true; sea.add(m); surf.push(m);
  if((x+z)%7===0){ const f=new THREE.Mesh(geo,foamMat); f.position.set(x,0,z); sea.add(f); foam.push(f); }
}
scene.add(sea);

/* ---------- quay / town ---------- */
const town = new THREE.Group();
block(-26,-12, 0,0, -16,-6, 0x8a7a5a, town);          // stone quay
block(-26,-12, 1,1, -16,-6, 0x9a8a6a, town);          // upper deck
// warehouses
block(-24,-18, 2,5, -14,-10, 0xd8b878, town);
block(-24,-18, 6,6, -14,-10, 0xb04a2a, town);         // red roof
block(-22,-16, 2,4, -12,-9, 0xcaaa6a, town);
block(-22,-16, 5,5, -12,-9, 0x8a3a2a, town);
// windows (dark voxels on faces)
voxel(-20,3,-14,0x2a2a3a,town); voxel(-18,4,-14,0x2a2a3a,town);
voxel(-17,3,-9,0x2a2a3a,town);
scene.add(town);

/* ---------- pier ---------- */
const pier = new THREE.Group();
block(-12,8, 1,1, -8,-4, 0x7a6a4a, pier);             // planking
for(const x of [-12,-8,-4,0,4,8]){                    // posts into water
  voxel(x,0,-6,0x5a4a3a,pier); voxel(x,-1,-6,0x5a4a3a,pier);
}
// crates & barrels on the pier
voxel(-6,2,-5,0x9a7a3a,pier); voxel(-4,2,-5,0x8a6a2a,pier);
voxel(0,2,-6,0xa88a3a,pier);  voxel(2,2,-5,0x7a5a2a,pier);
voxel(-2,3,-5,0x9a7a3a,pier);
scene.add(pier);

/* ---------- lighthouse on a rocky islet ---------- */
const light = new THREE.Group();
block(14,18, 0,1, 8,12, 0x8a8a7a, light);             // rocks
block(15,17, 2,9, 9,11, 0xe8e8e8, light);             // tower
for(let y=2;y<=9;y++)voxel(15,y,9,0xd03a2a,light);    // red stripe band
voxel(16,10,10,0xffd27a,light);                       // lantern room
const lamp = new THREE.PointLight(0xffd27a,0.8,30);
lamp.position.set(16,10,10); scene.add(lamp);
scene.add(light);

/* ---------- the sailing ship ---------- */
const ship = new THREE.Group();
// hull
block(-8,6, 0,1, -3,3, 0x6a4a2a, ship);               // 14 long, 6 wide, dark wood
block(-8,6, 2,2, -3,3, 0x8a6a3a, ship);               // deck
// stern cabin
block(-8,-6, 3,5, -3,3, 0x7a5a2a, ship);
block(-8,-6, 6,6, -3,3, 0x5a3a1a, ship);              // cabin roof
voxel(-7,4,-3,0x2a2a3a,ship);                         // cabin window
// bowsprit
voxel(7,3,0,0x6a4a2a,ship); voxel(8,3,0,0x6a4a2a,ship); voxel(9,3,0,0x6a4a2a,ship);
// masts
block(2,2, 3,9, 0,0, 0x5a3a1a, ship);                 // fore mast
block(-3,-3, 3,11, 0,0, 0x5a3a1a, ship);              // main mast
// yards (horizontal spars)
block(2,2, 7,7, -3,3, 0x5a3a1a, ship);
block(-3,-3, 9,9, -3,3, 0x5a3a1a, ship);
// sails (white sheets under the yards)
block(2,2, 4,6, -2,2, 0xf2f0e0, ship);                // fore sail
block(-3,-3, 5,8, -2,2, 0xf2f0e0, ship);              // main sail
// jib on bowsprit
voxel(8,4,0,0xf2f0e0,ship); voxel(9,4,0,0xe8e6d8,ship);
// flag at mainmast head
voxel(-3,12,0,0xd03a2a,ship); voxel(-2,12,0,0xffffff,ship);
// mooring rope to the pier
voxel(6,2,-3,0x8a7a4a,ship); voxel(7,2,-4,0x8a7a4a,ship); voxel(-12,2,-4,0x8a7a4a,ship);
scene.add(ship);

/* ---------- gulls ---------- */
const gulls=[];
for(let i=0;i<4;i++){
  const g=new THREE.Group();
  voxel(0,0,0,0xf2f0e0,g); voxel(1,0,0,0xe8e6d8,g);
  g.position.set(-14+i*6, 14+i, -10+i*3);
  scene.add(g); gulls.push(g);
}

/* ---------- animate ---------- */
let t=0;
function loop(){
  t+=0.016;
  // water shimmer + gentle swell
  surfMat.color.setHSL(0.55,0.55,0.45+0.08*Math.sin(t*0.9));
  foamMat.color.setHSL(0.52,0.6,0.6+0.1*Math.sin(t*1.3));
  sea.position.y = 0.15*Math.sin(t*1.1);
  // ship rides the swell, slight roll
  ship.position.y = 0.35*Math.sin(t*1.1);
  ship.rotation.z = 0.06*Math.sin(t*1.1);
  ship.rotation.x = 0.04*Math.sin(t*0.7);
  // gulls drift
  gulls.forEach((g,i)=>{ g.position.x += 0.02; if(g.position.x>24)g.position.x=-24; g.rotation.y=t*0.4+i; });
  renderer.render(scene,camera);
  requestAnimationFrame(loop);
}
loop();
</script>
</body>
</html>
```

Open it in Chrome and it renders immediately — no build step, single file, and the mouse lets you orbit (left-drag), zoom (wheel), and pan (right-drag). The scene includes a voxel sailing ship with hull, deck, stern cabin, masts, yards, white sails, a jib, flag and a mooring rope to the pier, plus a stone quay with warehouses, a wooden pier with posts/crates/barrels, a striped lighthouse on a rocky islet, shimmering water with foam, and drifting gulls. Everything is built from shared `BoxGeometry` cubes with cached materials, so it stays lightweight and fast.