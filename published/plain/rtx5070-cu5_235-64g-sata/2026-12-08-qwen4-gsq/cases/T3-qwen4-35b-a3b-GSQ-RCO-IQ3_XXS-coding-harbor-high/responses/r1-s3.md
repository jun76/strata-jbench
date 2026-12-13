Here's a complete, single-file voxel harbor scene. Save it as `harbor.html` and open in Chrome (it pulls Three.js from a CDN, so you need internet on first load). Mouse-drag orbits the camera, scroll zooms.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ec9ec}
  #info{position:fixed;top:12px;left:14px;color:#fff;font:14px/1.5 system-ui,sans-serif;
        text-shadow:0 1px 3px rgba(0,0,0,.55);pointer-events:none;z-index:2}
  #info b{font-size:17px}
  canvas{display:block;cursor:grab}
  canvas:active{cursor:grabbing}
</style>
</head>
<body>
<div id="info"><b>&#9968; Voxel Harbor — a sailing ship calling at a harbor</b><br>Drag to orbit &middot; Scroll to zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
if (typeof THREE === 'undefined') {
  document.body.innerHTML = '<p style="color:#fff;font-family:sans-serif;padding:20px">Could not load Three.js — check your internet connection.</p>';
  throw new Error('THREE missing');
}

/* ---------- setup ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ec9ec);
scene.fog = new THREE.Fog(0x8ec9ec, 70, 170);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xcfe6ff, 0x39627f, 0.75));
const sun = new THREE.DirectionalLight(0xfff1d6, 0.95);
sun.position.set(26, 38, 18);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, {left:-45, right:45, top:45, bottom:-45, near:5, far:120});
sun.shadow.bias = -0.0004;
scene.add(sun);

/* ---------- voxel helpers ---------- */
const GEO = new THREE.BoxGeometry(1,1,1);
const MATS = {};
function mat(c){ return MATS[c] || (MATS[c] = new THREE.MeshLambertMaterial({color:c})); }

function box(x,y,z,sx,sy,sz,color,parent,noShadow){
  const m = new THREE.Mesh(GEO, mat(color));
  m.scale.set(sx,sy,sz); m.position.set(x,y,z);
  m.castShadow = !noShadow; m.receiveShadow = true;
  (parent||scene).add(m);
  return m;
}
// thin beam connecting two points (rigging, ropes)
function beam(ax,ay,az,bx,by,bz,t,color,parent){
  const m = box((ax+bx)/2,(ay+by)/2,(az+bz)/2, t,t,1, color, parent);
  const d = new THREE.Vector3(bx-ax, by-ay, bz-az);
  m.scale.z = d.length();
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1), d.normalize());
  return m;
}
// stepped gable roof
function roof(cx, baseY, cz, w, d, color){
  let y = baseY, ww = w, dd = d;
  while (dd > 0.5){ box(cx, y+0.3, cz, ww, 0.6, dd, color); y += 0.6; dd -= 0.85; }
}
function tree(x,z,s){
  box(x, 2+s, z, 0.6*s, 2*s, 0.6*s, 0x6b4a2a);
  box(x, 2+2.7*s, z, 2.5*s, 1.5*s, 2.5*s, 0x3e7d3c);
  box(x, 2+3.8*s, z, 1.5*s, 1.0*s, 1.5*s, 0x4a9147);
}

/* ---------- sea ---------- */
box(0,-0.5,0, 96,1,96, 0x2e6da4, null, true);
const rnd = (()=>{ let s=42; return ()=> (s = (s*16807)%2147483647)/2147483647; })();
for (let i=0;i<70;i++){
  const x=(rnd()-0.5)*80, z=(rnd()-0.5)*80;
  if (x>11) continue;
  box(x,0.03,z, 1.2+rnd()*1.6, 0.06, 0.35+rnd()*0.4,
      rnd()>0.5 ? 0x5aa0d4 : 0x27619a, null, true);
}

/* ---------- land & quay ---------- */
box(24, 0.5, 0, 24, 3, 48, 0x74a058);            // grassy shore, top y=2
box(12.5, 0.7, 0, 1.6, 3.4, 48, 0x9a9aa2);       // stone quay wall

/* ---------- the dock ---------- */
box(5, 1.1, 0, 14, 0.4, 8, 0x9a7b4f);            // pier deck x:-2..12
for (const px of [-1.6, 1.8, 5.4, 9, 11.6])
  for (const pz of [-3.5, 3.5]) box(px, -0.35, pz, 0.65, 3.3, 0.65, 0x5a4326);
box(11.4, 1.7, 0, 1.6, 0.35, 5, 0x8d8d94);       // step up to shore
for (const bx of [-1, 3, 7]) box(bx, 1.58, 3.2, 0.4, 0.55, 0.4, 0x333338); // bollards
// cargo
box(10.4, 1.85, -1.6, 1.1, 1.1, 1.1, 0xb58b4a);
box(10.4, 2.95, -1.6, 1.1, 1.1, 1.1, 0x8f6b39);
box(9.1, 1.85, -0.9, 1.1, 1.1, 1.1, 0xa07b40);
box(9.1, 1.85,  0.4, 1.1, 1.1, 1.1, 0xb58b4a);
function barrel(x,z){
  box(x,1.85,z, 0.8,1.1,0.8, 0x7a4a26);
  box(x,2.05,z, 0.85,0.12,0.85, 0x4a2f18);
  box(x,1.65,z, 0.85,0.12,0.85, 0x4a2f18);
}
barrel(6.3,2.3); barrel(7.1,2.7); barrel(6.7,1.3);

/* ---------- waterfront buildings ---------- */
// warehouse (facing the dock)
box(20, 4, -10, 6, 4, 5.5, 0x8a5a33);
roof(20, 6, -10, 6.6, 5.6, 0xb03a2e);
box(16.98, 3.3, -10, 0.12, 2.6, 2.2, 0x3d2a16);
box(16.98, 4.8, -8.2, 0.1, 0.8, 0.8, 0x2c3a4a);
box(16.98, 4.8, -11.8, 0.1, 0.8, 0.8, 0x2c3a4a);
// harbor house
box(21, 3.7, 7, 5, 3.4, 4.5, 0xefe6d4);
roof(21, 5.4, 7, 5.6, 4.6, 0xc0392b);
box(22.3, 8.0, 5.9, 0.7, 1.4, 0.7, 0x6d6d6d);
box(22.3, 8.78, 5.9, 0.95, 0.18, 0.95, 0x555555);
box(18.48, 3.1, 7, 0.12, 2.2, 1.6, 0x5a3a1e);
box(18.48, 4.4, 8.6, 0.1, 0.7, 0.7, 0x2c3a4a);
box(18.48, 4.4, 5.4, 0.1, 0.7, 0.7, 0x2c3a4a);
// striped lighthouse with a lamp
for (let i=0;i<6;i++){
  const w = 2.6 - 0.24*i;
  box(14.5, 2+1.15*i+0.575, -19, w, 1.15, w, i%2 ? 0xc0392b : 0xf4f4ee);
}
box(14.5, 9.0, -19, 2.1, 0.3, 2.1, 0x333338);
const lamp = box(14.5, 9.65, -19, 1.3, 1.0, 1.3);
lamp.material = new THREE.MeshBasicMaterial({color:0xffe28f});
box(14.5, 10.3, -19, 1.7, 0.25, 1.7, 0x333338);
box(14.5, 10.6, -19, 0.4, 0.45, 0.4, 0xc0392b);
const glow = new THREE.PointLight(0xffdf8a, 0.8, 26);
glow.position.set(14.5, 9.65, -19); scene.add(glow);

tree(27,0,1); tree(29.5,-9,0.8); tree(26,14,1.15); tree(31,6,0.9);

/* ---------- the sailing ship ---------- */
const HULL=0x6b4423, HULL_M=0x5b3a21, HULL_D=0x4a2f18, WOOD=0x3d2a16, SAIL=0xf3edd8;
const ship = new THREE.Group();
ship.position.set(-2, 0, 8);
scene.add(ship);

// hull rows (tapered) + red stripe + deck
box(0, 0.5, 0, 10, 1, 2.8, HULL_D, ship);
box(0, 1.5, 0, 13, 1, 3.6, HULL_M, ship);
box(0, 2.5, 0, 15, 1, 4.4, HULL, ship);
box(0, 2.95, 0, 15.1, 0.25, 4.5, 0x8f2f2f, ship);
box(0, 3.05, 0, 14.8, 0.15, 4.2, 0x9c7a4d, ship);
// gunwales + gunports
box(0, 3.55,  2.05, 15, 0.5, 0.35, HULL_M, ship);
box(0, 3.55, -2.05, 15, 0.5, 0.35, HULL_M, ship);
box(-7.35, 3.55, 0, 0.35, 0.5, 4.4, HULL_M, ship);
for (const gx of [-1.5, 0.5, 2.5]){
  box(gx, 2.5,  2.21, 0.7, 0.7, 0.08, 0x20140a, ship);
  box(gx, 2.5, -2.21, 0.7, 0.7, 0.08, 0x20140a, ship);
}
// stern castle, cabin, windows, lantern
box(-6.1, 3.9, 0, 3.4, 1.2, 4.4, HULL_M, ship);
box(-6.4, 4.8, 0, 2.2, 0.8, 3.2, HULL, ship);
box(-7.82, 4.0, 0, 0.1, 0.5, 1.6, 0x22303f, ship);
box(-6.5, 4.0,  2.22, 1.0, 0.5, 0.06, 0x22303f, ship);
box(-6.5, 4.0, -2.22, 1.0, 0.5, 0.06, 0x22303f, ship);
const lantern = box(-6.4, 5.5, 0, 0.5, 0.6, 0.5);
lantern.material = new THREE.MeshBasicMaterial({color:0xffe28f});
// bowsprit & prow
const bp = box(8.6, 3.5, 0, 5, 0.35, 0.35, HULL_M, ship); bp.rotation.z = 0.3;
box(7.4, 3.3, 0, 0.5, 0.5, 0.6, 0xd4af37, ship);

// three masts
box(5.5, 7.1,  0, 0.5,  8,  0.5,  HULL_D, ship);   // fore
box(0.5, 9.1,  0, 0.55, 12, 0.55, HULL_D, ship);   // main
box(-4.3, 6.1, 0, 0.45, 6,  0.45, HULL_D, ship);   // mizzen
box(0.5, 14.3, 0, 1.1, 0.6, 1.1, HULL_D, ship);    // crow's nest

// yards + billowing sails (stepped voxels) + flags
box(5.5,10.2,0, 0.25,0.25,7.0, WOOD, ship);  box(5.25,9.2,0, 0.2,1.6,6.2, SAIL, ship);
box(5.5, 7.6,0, 0.25,0.25,8.0, WOOD, ship);  box(5.2, 6.3,0, 0.2,1.6,7.0, SAIL, ship);
box(0.5,14.0,0, 0.25,0.25,8.0, WOOD, ship);  box(0.3,12.9,0, 0.2,1.5,6.8, SAIL, ship);
box(0.5,11.2,0, 0.25,0.25,9.5, WOOD, ship);  box(0.25,10.1,0, 0.22,1.6,8.6, SAIL, ship);
box(0.05, 8.4,0, 0.22,1.6,8.0, SAIL, ship);  box(0.5, 7.0,0, 0.25,0.25,8.4, WOOD, ship);
box(-4.3, 8.3,0, 0.22,0.22,5.5, WOOD, ship); box(-4.55,7.4,0, 0.2,1.5,4.8, SAIL, ship);
box( 6.1,11.35,0, 1.2,0.45,0.08, 0xc0392b, ship);
box( 1.2,15.35,0, 1.4,0.5, 0.08, 0xf1c40f, ship);
box(-3.7, 9.35,0, 1.0,0.4, 0.08, 0xc0392b, ship);

// standing rigging
beam(10.9,4.8,0, 5.6,10.6,0, 0.05, WOOD, ship);   // bowsprit stay
beam(5.6,10.9,0, 0.6,14.6,0, 0.05, WOOD, ship);
beam(0.6,14.6,0, -4.2,8.8,0, 0.05, WOOD, ship);
beam(0.6,14.6,0, -7.6,4.6,0, 0.05, WOOD, ship);   // backstay

// mooring ropes to the bollards
beam(4.6, 3.05, 5.7,  3.0, 1.85, 3.2, 0.07, 0x8a7a55);
beam(-8.2, 3.05, 5.7, -1.0, 1.85, 3.2, 0.07, 0x8a7a55);

// little rowboat off the dock
const boat = new THREE.Group(); boat.position.set(9, 0, -7.5); scene.add(boat);
box(0, 0.3, 0, 3, 0.6, 1.4, 0x6b4423, boat);
box(0, 0.52, 0, 2.5, 0.35, 0.95, 0x3a2917, boat);

/* ---------- clouds & gulls ---------- */
const clouds = [];
function cloud(x,y,z,s){
  const g = new THREE.Group(); g.position.set(x,y,z); scene.add(g);
  box(0,0,0, 4*s,1.1*s,2.2*s, 0xffffff, g);
  box( 1.4*s,0.5*s, 0.4*s, 2.4*s,1.0*s,1.6*s, 0xffffff, g);
  box(-1.6*s,0.3*s,-0.3*s, 2.0*s,0.9*s,1.4*s, 0xf4f8fb, g);
  clouds.push({g, sp:0.3+Math.random()*0.4});
}
cloud(-18,16,-12,1.2); cloud(8,18,14,1.5); cloud(24,15,-20,1); cloud(-30,17,6,0.9);

const birds = [];
for (let i=0;i<4;i++){
  const g = new THREE.Group(); scene.add(g);
  box(0,0,0, 0.7,0.16,0.26, 0xffffff, g);
  box(0.05, 0.05,  0.42, 0.3,0.06,0.62, 0xf2f6f8, g);
  box(0.05, 0.05, -0.42, 0.3,0.06,0.62, 0xf2f6f8, g);
  box(0.4,0,0, 0.18,0.1,0.12, 0xf0a500, g);
  birds.push({g, r:9+i*1.6, sp:0.35+i*0.07, ph:i*1.7, y:6.5+i*0.8, cx:-2, cz:5});
}

/* ---------- orbit controls (drag + wheel + touch) ---------- */
let theta=2.0, phi=1.12, radius=42;
const target = new THREE.Vector3(0, 3.5, 2);
function updateCamera(){
  camera.position.set(
    target.x + radius*Math.sin(phi)*Math.cos(theta),
    target.y + radius*Math.cos(phi),
    target.z + radius*Math.sin(phi)*Math.sin(theta));
  camera.lookAt(target);
}
updateCamera();

const cv = renderer.domElement;
let dragging=false, lx=0, ly=0;
cv.addEventListener('mousedown', e=>{ dragging=true; lx=e.clientX; ly=e.clientY; });
addEventListener('mousemove', e=>{
  if(!dragging) return;
  theta -= (e.clientX-lx)*0.0055;
  phi   -= (e.clientY-ly)*0.0055;
  phi = Math.max(0.18, Math.min(1.5, phi));
  lx=e.clientX; ly=e.clientY;
  updateCamera();
});
addEventListener('mouseup', ()=> dragging=false);
cv.addEventListener('wheel', e=>{
  e.preventDefault();
  radius = Math.max(14, Math.min(100, radius*(1+Math.sign(e.deltaY)*0.08)));
  updateCamera();
}, {passive:false});

let pinch = 0;
cv.addEventListener('touchstart', e=>{
  if (e.touches.length===1){ dragging=true; lx=e.touches[0].clientX; ly=e.touches[0].clientY; }
  else if (e.touches.length===2){
    pinch = Math.hypot(e.touches[0].clientX-e.touches[1].clientX,
                       e.touches[0].clientY-e.touches[1].clientY);
  }
}, {passive:true});
cv.addEventListener('touchmove', e=>{
  e.preventDefault();
  if (e.touches.length===1 && dragging){
    theta -= (e.touches[0].clientX-lx)*0.006;
    phi   -= (e.touches[0].clientY-ly)*0.006;
    phi = Math.max(0.18, Math.min(1.5, phi));
    lx=e.touches[0].clientX; ly=e.touches[0].clientY;
    updateCamera();
  } else if (e.touches.length===2){
    const d = Math.hypot(e.touches[0].clientX-e.touches[1].clientX,
                         e.touches[0].clientY-e.touches[1].clientY);
    radius = Math.max(14, Math.min(100, radius*pinch/d));
    pinch = d; updateCamera();
  }
}, {passive:false});
addEventListener('touchend', ()=> dragging=false);

/* ---------- animate ---------- */
const clock = new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  ship.position.y = Math.sin(t*1.1)*0.07;
  ship.rotation.x = Math.sin(t*0.9)*0.025;        // roll
  ship.rotation.z = Math.sin(t*0.7+1)*0.015;      // pitch
  boat.position.y = Math.sin(t*1.6+2)*0.08;
  boat.rotation.z = Math.sin(t*1.3)*0.05;
  for (const c of clouds){
    c.g.position.x += c.sp*0.016;
    if (c.g.position.x > 55) c.g.position.x = -55;
  }
  for (const b of birds){
    const a = t*b.sp + b.ph;
    b.g.position.set(b.cx + b.r*Math.cos(a), b.y + Math.sin(t*1.4+b.ph)*0.5,
                     b.cz + b.r*Math.sin(a));
    b.g.rotation.y = -a - Math.PI/2;
  }
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:**
- A three-masted voxel sailing ship (tapered hull with a red stripe, gunports, bowsprit, stern castle with lantern, stepped billowing sails, rigging stays, pennants) moored by ropes to the dock — gently bobbing and rolling.
- A wooden pier with pilings, bollards, crates, and barrels; a red-roofed warehouse, a harbormaster's house, trees, and a red/white striped lighthouse with a glowing lamp.
- Ambient life: drifting voxel clouds, circling seagulls, a bobbing rowboat, wave sparkles, and soft shadows.

**Customization tips:** ship position/heading is `ship.position.set(-2, 0, 8)`; camera starting view is `theta/phi/radius`; colors are named constants (`HULL`, `SAIL`, etc.) near the ship section.