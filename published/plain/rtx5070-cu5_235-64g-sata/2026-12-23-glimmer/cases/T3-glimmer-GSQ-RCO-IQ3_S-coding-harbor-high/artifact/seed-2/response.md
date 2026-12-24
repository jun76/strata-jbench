Here's a complete, self-contained voxel scene — paste it into one HTML file and open it in Chrome:```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Voxel Harbor — Sailing Ship</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#9fd8ef;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
  #ui{position:fixed;top:16px;left:16px;z-index:10;padding:14px 18px;border-radius:14px;
      background:rgba(255,255,255,.88);backdrop-filter:blur(6px);box-shadow:0 8px 30px rgba(0,0,0,.18)}
  #ui h1{margin:0;font-size:22px;letter-spacing:.3px}
  #ui p{margin:6px 0 0;font-size:13px;color:#405060;line-height:1.45}
  #hint{position:fixed;left:16px;bottom:16px;z-index:10;padding:9px 12px;border-radius:10px;
        background:rgba(15,45,70,.72);color:#fff;font-size:13px}
  #reset{position:fixed;right:16px;bottom:16px;z-index:10;padding:10px 14px;border:0;border-radius:10px;
         background:#17365d;color:#fff;font-weight:600;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.25)}
  #reset:hover{background:#24507f}
  canvas{display:block}
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="ui">
  <h1>⛵ A Sailing Ship Calling at a Harbor</h1>
  <p>Voxel art in 3D — ship, sails, pier, lighthouse,<br/>houses, crane and harbor town.</p>
</div>
<div id="hint">Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>
<button id="reset">Reset View</button>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- seeded random ----------
let seed = 1234567;
function rnd(){ seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
function pick(a){ return a[Math.floor(rnd() * a.length)]; }

// ---------- voxel builder ----------
class VoxelBuilder {
  constructor(){ this.map = new Map(); }
  add(x,y,z,color){
    this.map.set(`${x},${y},${z}`, {x,y,z,color});
  }
  box(x0,y0,z0,x1,y1,z1,color){
    for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++) this.add(x,y,z,color);
  }
  line(x1,y1,z1,x2,y2,z2,color){
    const steps = Math.max(Math.abs(x2-x1), Math.abs(y2-y1), Math.abs(z2-z1), 1);
    for(let i=0;i<=steps;i++){
      const t=i/steps;
      this.add(Math.round(x1+(x2-x1)*t), Math.round(y1+(y2-y1)*t), Math.round(z1+(z2-z1)*t), color);
    }
  }
}

// ---------- scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd8ef);
scene.fog = new THREE.Fog(0xaed6e8, 70, 145);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 300);
camera.position.set(32, 22, 32);

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 14;
controls.maxDistance = 85;
controls.maxPolarAngle = 1.45;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.55;

scene.add(new THREE.HemisphereLight(0xbfe8ff, 0x6a7a5a, 0.9));
const sun = new THREE.DirectionalLight(0xfff2cc, 1.9);
sun.position.set(30, 42, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45; sun.shadow.camera.bottom = -45;
sun.shadow.camera.far = 120; sun.shadow.bias = -0.0005;
scene.add(sun);

const seaPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(320, 320),
  new THREE.MeshStandardMaterial({ color:0x1a6fa8, roughness:1 })
);
seaPlane.rotation.x = -Math.PI/2;
seaPlane.position.y = -0.55;
seaPlane.receiveShadow = true;
scene.add(seaPlane);

// ---------- helpers ----------
function barrel(w,x,z,yBase){
  w.box(x, yBase, z, x+1, yBase+1, z+1, '#9a6a35');
  w.add(x, yBase+1, z, '#5e3d1e'); w.add(x+1, yBase+1, z, '#5e3d1e');
  w.add(x, yBase+1, z+1, '#5e3d1e'); w.add(x+1, yBase+1, z+1, '#5e3d1e');
}
function crate(w,x,z,yBase,size=2){
  w.box(x, yBase, z, x+size-1, yBase+size-1, z+size-1, '#c49a5e');
  for(let dx=0;dx<size;dx++) for(let dz=0;dz<size;dz++)
    w.add(x+dx, yBase+size-1, z+dz, '#8a6535');
}
function tree(w,x,z){
  w.add(x,1,z,'#6b4325'); w.add(x,2,z,'#6b4325'); w.add(x,3,z,'#6b4325');
  for(let dx=-2;dx<=2;dx++) for(let dz=-2;dz<=2;dz++)
    if(dx*dx+dz*dz<=5 && rnd()>0.15) w.add(x+dx,4,z+dz, pick(['#4e9c3a','#5aa843','#64b84f']));
  for(let dx=-1;dx<=1;dx++) for(let dz=-1;dz<=1;dz++)
    if(rnd()>0.2) w.add(x+dx,5,z+dz, pick(['#5aa843','#64b84f','#4e9c3a']));
  w.add(x,6,z,'#64b84f');
}
function house(w,x0,z0,x1,z1,wall,roof,h=3){
  w.box(x0,1,z0,x1,h,z1,wall);
  const doorX = Math.floor((x0+x1)/2);
  w.add(doorX,1,z1,'#4a2e1a'); w.add(doorX,2,z1,'#4a2e1a');
  for(let x=x0+1;x<=x1-1;x+=2){ w.add(x,2,z1,'#ffdf7a'); w.add(x,2,z0,'#ffdf7a'); }
  w.box(x0,h+1,z0,x1,h+1,z1,roof);
  w.box(x0,h+2,z0+1,x1,h+2,z1-1,roof);
  const zmid = Math.round((z0+z1)/2);
  w.box(x0,h+3,zmid,x1,h+3,zmid,roof);
  w.add(x0+1,h+3,z0+1,'#8a8a8a'); w.add(x0+1,h+4,z0+1,'#8a8a8a');
}
function gull(w,x,y,z){
  w.add(x,y,z,'#ffffff');
  w.add(x+1,y+1,z,'#ffffff'); w.add(x-1,y+1,z,'#ffffff');
  w.add(x+2,y+1,z,'#222222'); w.add(x-2,y+1,z,'#222222');
}

// ---------- world ----------
function buildWorld(w){
  // water
  for(let x=-32;x<=14;x++) for(let z=-20;z<=20;z++)
    w.add(x,0,z, rnd()<0.02 ? '#ffffff' : pick(['#2178b0','#2178b0','#2f96cc','#1a5f92']));

  // land (east)
  for(let x=15;x<=32;x++) for(let z=-20;z<=20;z++){
    if(x<=16) w.add(x,0,z, pick(['#e2c07a','#d9b06c','#e8cf90']));
    else w.add(x,0,z, pick(['#5aa843','#64b84f','#4e9c3a']));
  }
  // cobble path to pier
  w.box(15,0,-2,32,0,2,'#9a9aa0');
  w.box(15,0,-1,32,0,1,'#a8a8a8');

  // foam around ship
  for(let x=-13;x<=9;x++) for(let z=-3;z<=3;z++)
    if((z===-3||z===3||x===-13||x===9) && rnd()<0.45) w.add(x,0,z,'#ffffff');

  // west island + lighthouse
  for(let x=-27;x<= -19;x++) for(let z=-16;z<= -9;z++){
    const d = ((x+23)/5)**2 + ((z+12.5)/4)**2;
    if(d<=1.25){
      w.add(x,0,z, pick(['#e2c07a','#c9a86a','#8a8a7a']));
      if(!(x>=-24&&x<=-22&&z>=-13&&z<=-11)) w.add(x,1,z, pick(['#5aa843','#64b84f']));
    }
  }
  for(let y=2;y<=7;y++){
    const c = (y%2===0) ? '#f5f0e6' : '#d94a3a';
    w.box(-24,y,-13,-22,y,-11,c);
  }
  w.box(-23,8,-12,-22,8,-11,'#333333');
  w.box(-23,9,-12,-22,9,-11,'#ffdf7a');
  w.add(-23,10,-12,'#222222');

  // pier
  for(let x=4;x<=15;x++) for(let z=-3;z<=3;z++)
    w.add(x,1,z, pick(['#a67c46','#8f6535','#b58a52']));
  w.box(4,1,-3,15,1,-3,'#6b4325'); w.box(4,1,3,15,1,3,'#6b4325');
  for(const px of [4,7,10,13]) for(const pz of [-3,0,3]) w.add(px,0,pz,'#4a2e1a');

  // pier lamps
  for(const px of [5,11]) for(const pz of [-3,3]){
    w.add(px,2,pz,'#333333'); w.add(px,3,pz,'#333333'); w.add(px,4,pz,'#ffdf7a');
  }
  // crane
  w.box(14,2,2,14,6,2,'#5d4630');
  w.box(8,6,2,14,6,2,'#5d4630');
  w.line(14,6,2, 11,4,2,'#5d4630');
  w.add(8,5,2,'#333333'); w.add(8,4,2,'#333333');
  crate(w,7,1,3,2);
  // cargo on pier
  barrel(w,6,-2,2); barrel(w,6,2,2); barrel(w,9,3,2);
  crate(w,12,-2,2,2); crate(w,12,-2,4,2); crate(w,13,1,2,2);

  // market stall
  w.box(10,2,-1,12,2,-1,'#6b4325'); w.box(10,3,-1,12,3,-1,'#6b4325');
  for(let x=10;x<=12;x++) w.add(x,4,-1, x%2 ? '#d93a2b' : '#f5f0e6');

  // buildings
  house(w, 18,-13, 22,-9, '#f2e8d5', '#b8452e', 3);
  house(w, 25,-14, 29,-10, '#7fb0d0', '#3f6a8a', 3);
  house(w, 19,-7, 23,-3, '#e8e0c8', '#8c3b2e', 3);
  house(w, 18, 5, 26,10, '#b07a45', '#5d4630', 4);
  house(w, 27, 2, 31, 6, '#f6d9a0', '#8c3b2e', 3);

  // trees & hills
  tree(w,17,-6); tree(w,23,13); tree(w,30,-6); tree(w,18,13); tree(w,31,12);
  w.box(31,1,-18,32,2,-16,'#4e9c3a'); w.box(31,1,16,32,2,18,'#4e9c3a');

  // buoys
  w.add(-18,1,8,'#d93a2b'); w.add(-18,2,8,'#f5f0e6');
  w.add(10,1,-11,'#d93a2b'); w.add(10,2,-11,'#f5f0e6');

  // small boat
  w.box(8,1,7,11,1,8,'#7a4a22'); w.box(8,2,7,11,2,8,'#c49a5e');
  w.add(10,3,7,'#4a2e1a'); w.add(10,4,7,'#4a2e1a');
  w.add(9,3,7,'#f5eed8'); w.add(9,4,7,'#f5eed8');

  // seagulls
  gull(w,-15,12,-8); gull(w,10,13,10); gull(w,-5,14,-12); gull(w,14,12,-6);
}

// ---------- ship ----------
function sailRect(s,x0,x1,y0,y1){
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++){
    let c = (y%2===0) ? '#e9dcb8' : '#f5eed8';
    if(x===x0||x===x1) c='#d9c89e';
    if(rnd()<0.07) c='#e2d5ae';
    s.add(x,y,0,c);
  }
}
function buildShip(s){
  // hull
  const widths = {};
  widths[-12]=[0]; widths[-11]=[-1,0,1];
  for(let x=-10;x<=5;x++) widths[x]=[-2,-1,0,1,2];
  widths[6]=[-1,0,1]; widths[7]=[-1,0]; widths[8]=[0];
  for(let x=-12;x<=8;x++) for(const z of widths[x]){
    s.add(x,1,z,'#8b3a22'); s.add(x,2,z,'#7a4a22');
  }
  // deck + bulwark
  for(let x=-10;x<=5;x++) for(let z=-2;z<=2;z++) s.add(x,3,z,'#c49a5e');
  for(let x=-10;x<=5;x++){ s.add(x,4,-2,'#6b4325'); s.add(x,4,2,'#6b4325'); }
  // bow figurehead
  s.add(-12,3,0,'#e8b84a'); s.add(-12,4,0,'#e8b84a'); s.add(-12,5,0,'#e8b84a'); s.add(-12,6,0,'#ffffff');
  // stern cabin
  s.box(4,3,-1,7,5,1,'#e8e0c8');
  s.box(4,6,-1,7,6,1,'#4a2e1a');
  s.add(5,4,1,'#ffdf7a'); s.add(6,4,1,'#ffdf7a');
  s.add(5,4,-1,'#ffdf7a'); s.add(6,4,-1,'#ffdf7a'); s.add(7,4,0,'#ffdf7a');
  // sails (before masts so masts show through)
  sailRect(s, -1, 5, 9, 14);   // main
  sailRect(s, -10,-4, 6,11);   // fore
  sailRect(s, 4, 8, 6,10);     // mizzen
  // jib triangle (bow -> foremast)
  for(let y=5;y<=13;y++){
    const xmin = Math.round(-12 + (y-4)*0.55);
    for(let x=xmin;x<=-7;x++) s.add(x,y,0,'#f5eed8');
  }
  // masts & yards
  const MAST='#4a2f1a';
  s.box(-7,4,0,-7,15,0,MAST); s.box(2,4,0,2,17,0,MAST); s.box(6,4,0,6,12,0,MAST);
  s.box(-10,12,0,-4,12,0,'#333333'); s.box(-1,15,0,5,15,0,'#333333'); s.box(4,11,0,8,11,0,'#333333');
  s.add(2,18,0,MAST);
  // flags
  s.box(3,17,0,4,18,0,'#d93a2b');
  s.box(-6,15,0,-5,15,0,'#2f6fb0');
  // rigging
  const R='#222222';
  s.line(-7,15,0,-12,4,0,R); s.line(2,17,0,-12,4,0,R); s.line(2,17,0,8,5,0,R);
  s.line(-7,15,0,2,17,0,R);  s.line(2,17,0,6,12,0,R);
  s.line(-7,15,0,-7,4,-2,R); s.line(-7,15,0,-7,4,2,R);
  s.line(2,17,0,2,4,-2,R);   s.line(2,17,0,2,4,2,R);
  s.line(6,12,0,6,4,-1,R);   s.line(6,12,0,6,4,1,R);
  s.line(-12,4,0,-16,7,0,'#4a2f1a'); s.add(-16,7,0,'#e8b84a'); // bowsprit
  // deck cargo, cannons, lanterns
  crate(s,-4,1,4,2); barrel(s,-1,-1,4);
  for(const x of [-5,-2,1]){ s.add(x,4,-2,'#333333'); s.add(x,4,2,'#333333'); }
  s.add(-10,5,2,'#ffdf7a'); s.add(8,4,0,'#ffdf7a');
}

// ---------- clouds ----------
function buildClouds(c){
  const centers = [[-20,24,-10],[-5,25,8],[12,23,-12],[22,25,10],[-14,26,14],[5,24,16]];
  for(const [cx,cy,cz] of centers){
    for(let dx=-4;dx<=4;dx++) for(let dy=-1;dy<=1;dy++) for(let dz=-2;dz<=3;dz++){
      const d = (dx*dx)/16 + (dz*dz)/6 + (dy*dy)/1.2;
      if(d<1.15 && rnd()>0.25) c.add(cx+dx, cy+dy, cz+dz, pick(['#ffffff','#eef6ff','#dfeef7']));
    }
  }
}

// ---------- instancing ----------
function buildInstanced(builder){
  const arr = [...builder.map.values()];
  const geo = new THREE.BoxGeometry(0.94, 0.94, 0.94);
  const mat = new THREE.MeshStandardMaterial({ roughness:0.95, metalness:0 });
  const mesh = new THREE.InstancedMesh(geo, mat, arr.length);
  const dummy = new THREE.Object3D(), col = new THREE.Color();
  arr.forEach((v,i)=>{
    dummy.position.set(v.x, v.y, v.z); dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
    mesh.setColorAt(i, col.set(v.color));
  });
  mesh.castShadow = true; mesh.receiveShadow = true;
  mesh.instanceMatrix.needsUpdate = true;
  if(mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  return mesh;
}

const worldB = new VoxelBuilder(); buildWorld(worldB);
const shipB  = new VoxelBuilder(); buildShip(shipB);
const cloudB = new VoxelBuilder(); buildClouds(cloudB);

scene.add(buildInstanced(worldB));
const shipGroup = new THREE.Group(); shipGroup.add(buildInstanced(shipB)); scene.add(shipGroup);
const cloudsGroup = new THREE.Group(); cloudsGroup.add(buildInstanced(cloudB)); scene.add(cloudsGroup);

document.getElementById('reset').addEventListener('click', ()=>{
  camera.position.set(32, 22, 32); controls.target.set(0, 3, 0);
});

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

const clock = new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y = Math.sin(t*1.1)*0.12;
  shipGroup.rotation.z = Math.sin(t*1.1)*0.008;
  shipGroup.rotation.x = Math.sin(t*1.1+1)*0.008;
  cloudsGroup.position.x = Math.sin(t*0.07)*3;
  cloudsGroup.position.y = Math.sin(t*0.4)*0.15;
  controls.update();
  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```

