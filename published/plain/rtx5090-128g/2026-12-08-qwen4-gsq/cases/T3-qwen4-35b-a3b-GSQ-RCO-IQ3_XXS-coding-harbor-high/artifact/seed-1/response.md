Here's a complete, self-contained voxel harbor scene. It uses Three.js from a CDN, with hand-rolled mouse/touch orbit controls (so no extra module files needed). Just save it as `harbor.html` and open in Chrome.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calls at the Port</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#a8d8f0}
  canvas{display:block}
  #hud{position:fixed;top:12px;left:14px;color:#fff;font-family:'Segoe UI',system-ui,sans-serif;
       text-shadow:0 1px 3px rgba(0,0,0,.45);user-select:none;pointer-events:none}
  #hud h1{font-size:15px;margin:0 0 4px;font-weight:600;letter-spacing:.5px}
  #hud p{font-size:12px;margin:0;opacity:.85}
</style>
</head>
<body>
<div id="hud">
  <h1>⚓ A Sailing Ship Calls at the Harbour</h1>
  <p>Drag to orbit &nbsp;·&nbsp; Scroll to zoom</p>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
if (typeof THREE === 'undefined') {
  document.body.innerHTML = '<p style="color:#fff;font-family:sans-serif;padding:2em">' +
    'Could not load three.js from the CDN — check your internet connection and reload.</p>';
} else {

/* ---------------- basics ---------------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xa8d8f0);
scene.fog = new THREE.Fog(0xa8d8f0, 60, 130);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 500);
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3d5a78, 0.85));
const sun = new THREE.DirectionalLight(0xfff3d8, 0.95);
sun.position.set(-45, 70, 35);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50; sun.shadow.camera.right = 50;
sun.shadow.camera.top = 50;   sun.shadow.camera.bottom = -50;
sun.shadow.camera.near = 10;  sun.shadow.camera.far = 220;
scene.add(sun);

/* sun disc (fog disabled so it stays visible) */
const sunBall = new THREE.Mesh(new THREE.BoxGeometry(1,1,1),
  new THREE.MeshBasicMaterial({ color:0xfff4c0, fog:false }));
sunBall.scale.set(14,14,14);
sunBall.position.set(-150, 230, 115);
scene.add(sunBall);

/* ---------------- voxel helper ---------------- */
const GEO = new THREE.BoxGeometry(1,1,1);
const matCache = {};
function mat(c){
  if (!matCache[c]) matCache[c] = new THREE.MeshLambertMaterial({ color:c });
  return matCache[c];
}
function vox(x,y,z,c, sx=1, sy=1, sz=1, cast=true, parent=scene){
  const m = new THREE.Mesh(GEO, mat(c));
  m.position.set(x,y,z);
  m.scale.set(sx,sy,sz);
  m.castShadow = cast;
  m.receiveShadow = true;
  parent.add(m);
  return m;
}
function line3(a,b,parent,color){
  const g = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(a[0],a[1],a[2]),
    new THREE.Vector3(b[0],b[1],b[2])]);
  const l = new THREE.Line(g, new THREE.LineBasicMaterial({ color }));
  (parent || scene).add(l);
}

/* ---------------- palette ---------------- */
const C = {
  water:[0x1d6fb0,0x2179bd,0x1a64a3,0x2685c7,0x1e71b4], foam:0x9fd7ef,
  quay:0x8d8d95, quay2:0x7c7c85, sand:0xcbb88a, grass:0x69a24c,
  hull:0x3b2a19, hullRed:0x8a2418, trim:0x4a331e, deck:0xb98a55, cabin:0x6e4b2a,
  mast:0x3d2b17, wood:0x5b4028, plank:0x8a6a47, plank2:0x7b5d3d,
  sail:0xf3eddd, sailShade:0xe4dcc4,
  brick:0xa5533c, roof:0x7a4630, plaster:0xcfc6b4, slate:0x5f6e7e,
  dark:0x23303d, crate:0xa8763e, barrel:0x6e4b2a,
  flag:0xd03028, lamp:0xffd75e, white:0xf2f2f2, black:0x2b2b2b
};

/* ---------------- water ---------------- */
for (let x=-28; x<=27; x++)
  for (let z=-9; z<=34; z++){
    if (Math.random() < 0.05) vox(x, 0.18, z, C.foam, 1, 0.64, 1, false);
    else vox(x, 0, z, C.water[(Math.random()*C.water.length)|0], 1, 1, 1, false);
  }

/* ---------------- land / quay ---------------- */
for (let x=-28; x<=27; x++)
  for (let z=-34; z<=-10; z++){
    const c = (z === -10) ? (x%3===0 ? C.quay2 : C.quay)
            : (z <= -20 ? C.grass : C.sand);
    vox(x, 1, z, c, 1, 1, 1, false);
  }

/* ---------------- buildings ---------------- */
function building(x0,x1,z0,z1,y0,y1, wall, roofCol){
  for (let y=y0; y<=y1; y++)
    for (let x=x0; x<=x1; x++)
      for (let z=z0; z<=z1; z++)
        if (x===x0||x===x1||z===z0||z===z1) vox(x,y,z,wall);
  let ry = y1+1;
  for (let i=0; z0+i <= z1-i; i++){
    for (let x=x0; x<=x1; x++)
      for (let z=z0+i; z<=z1-i; z++) vox(x, ry, z, roofCol);
    ry++;
  }
}
building(-20,-8,-30,-22, 2,7, C.brick, C.roof);        // big warehouse
building(  8,16,-28,-22, 2,5, C.plaster, C.slate);     // smaller store

/* doors + windows (slightly proud of the front wall) */
vox(-14, 2.7, -21.6, C.wood, 1.8, 2.4, 0.4);
[-18,-15,-11].forEach(x => vox(x, 5.2, -21.6, C.dark, 1.1, 1.3, 0.35));
vox(12, 2.7, -21.6, C.wood, 1.6, 2.2, 0.4);
vox(9, 4.2, -21.6, C.dark, 1, 1, 0.35);
vox(15, 4.2, -21.6, C.dark, 1, 1, 0.35);

/* lamp posts on the quay */
[-2, 6].forEach(x => {
  vox(x, 3.2, -11, C.black, 0.25, 3, 0.25);
  vox(x, 4.9, -11, C.lamp, 0.5, 0.5, 0.5);
});

/* ---------------- pier ---------------- */
for (let x=14; x<=20; x++)
  for (let z=-10; z<=8; z++)
    vox(x, 2, z, (z%2 ? C.plank : C.plank2));
[14,20].forEach(px => { for (let z=-9; z<=7; z+=4) vox(px, 0.4, z, C.wood, 0.8, 2.6, 0.8); });

/* bollards */
[[15,-8],[15,3],[19,-4],[19,6],[-6,-10],[8,-10]].forEach(([x,z]) =>
  vox(x, 2.1, z, C.black, 0.6, 1.2, 0.6));

/* cargo on the pier */
vox(15,3,-2,C.crate); vox(16,3,-3,C.crate);
vox(15,4,-2,C.crate, 0.8,0.8,0.8);
vox(19,3.05,-6,C.barrel, 0.8,1.1,0.8);
vox(18.1,3.05,-7,C.barrel, 0.8,1.1,0.8);

/* lighthouse at the pier head */
[[3,C.white],[4,C.white],[5,C.flag],[6,C.white],[7,C.white]].forEach(([y,c]) =>
  vox(17, y, 6, c, 1.5, 1, 1.5));
const lampMesh = new THREE.Mesh(GEO, new THREE.MeshBasicMaterial({ color:0xffe08a }));
lampMesh.scale.set(1.1,1,1.1); lampMesh.position.set(17,8,6); scene.add(lampMesh);
vox(17, 9, 6, C.black, 1.7, 0.4, 1.7);

/* buoy */
vox(24, 0.6, 14, C.flag, 0.8,0.8,0.8);
vox(24, 1.2, 14, C.white, 0.5,0.5,0.5);

/* ---------------- the sailing ship ---------------- */
const ship = new THREE.Group();
const hw = x => (x >= 9 ? 11-x : (x <= -10 ? -x-8 : 3));

for (let x=-11; x<=11; x++){
  const w = hw(x);
  for (let z=-w; z<=w; z++){
    vox(x, 1, z, C.hullRed, 1,1,1, true, ship);          // waterline
    vox(x, 2, z, C.hull,   1,1,1, true, ship);
    vox(x, 3, z, C.hull,   1,1,1, true, ship);
    vox(x, 4, z, (Math.abs(z)===w ? C.trim : C.deck), 1,1,1, true, ship);
  }
}
/* raised stern cabin */
for (let x=-11; x<=-8; x++)
  for (let z=-hw(x); z<=hw(x); z++){
    vox(x, 5, z, C.cabin, 1,1,1, true, ship);
    vox(x, 6, z, C.trim,  1,1,1, true, ship);
  }
vox(-11.5, 6.9, 0, C.lamp, 0.5,0.7,0.5, true, ship);    // stern lantern

/* cargo & barrel on deck */
vox(-6,5,0,C.crate,1,1,1,true,ship);
vox(-7,5,2,C.crate,1,1,1,true,ship);
vox(-6,5.05,-2,C.barrel,0.8,1.1,0.8,true,ship);

/* masts */
vox(-3, 10.5, 0, C.mast, 0.8, 13, 0.8, true, ship);     // main
vox( 5,  9.5, 0, C.mast, 0.7, 11, 0.7, true, ship);     // fore

/* bowsprit */
const spar = new THREE.Mesh(GEO, mat(C.mast));
spar.scale.set(4,0.35,0.35);
spar.position.set(13,5.2,0);
spar.rotation.z = 0.28;
spar.castShadow = true;
ship.add(spar);

/* yards + billowing square sails */
function yard(mx,y,hwY){ vox(mx,y,0,C.wood, 0.35,0.35,hwY*2+1, true, ship); }
function sail(mx,topY,rows,hwS){
  for (let j=0; j<rows; j++){
    const t = (j+0.5)/rows;
    const b = 1.5 * Math.sin(Math.PI*t);                // billow toward the bow
    for (let z=-hwS; z<=hwS; z++){
      const c = (z%3===1 && j===1) ? C.sailShade : C.sail;
      vox(mx+b, topY-j-1, z, c, 1,1,1, true, ship);
    }
  }
}
yard(-3,16,2); sail(-3,15,2,2);   // main topsail
yard(-3,11,4); sail(-3,10,3,4);   // main course
yard( 5,13,3); sail( 5,12,3,3);   // fore topsail
yard( 5, 8,2); sail( 5, 7,2,2);   // fore course

/* flag */
vox(-2.2, 17.4, 0, C.flag, 1.6,0.9,0.12, true, ship);

/* rigging */
line3([-3,17,0],  [14.8,5.7,0], ship, 0x2a2a2a);
line3([-3,17,0],  [-11,6.5,0],  ship, 0x2a2a2a);
line3([ 5,15,0],  [-3,16.5,0],  ship, 0x2a2a2a);
line3([ 5,15,0],  [13,4.8,0],   ship, 0x2a2a2a);

ship.position.set(0, 0, 1);
scene.add(ship);

/* mooring ropes (world space) */
line3([10, 5, 1], [15, 3.6, 3], scene, 0x5a4a30);       // bow → pier bollard
line3([-11, 5.5, 2], [-6, 2.6, -10], scene, 0x5a4a30);  // stern → quay bollard

/* ---------------- seagulls ---------------- */
const gulls = [];
for (let i=0; i<4; i++){
  const g = new THREE.Group();
  const body = new THREE.Mesh(GEO, mat(0xffffff)); body.scale.set(0.5,0.18,0.7); g.add(body);
  const head = new THREE.Mesh(GEO, mat(0xffffff)); head.scale.set(0.25,0.25,0.3);
  head.position.set(0,0.1,0.4); g.add(head);
  const wings = [];
  [1,-1].forEach(s => {
    const p = new THREE.Group(); p.position.set(0.25*s, 0.05, 0);
    const w = new THREE.Mesh(GEO, mat(0xf4f4f4)); w.scale.set(1.1,0.08,0.4); w.position.x = 0.55*s; p.add(w);
    const tip = new THREE.Mesh(GEO, mat(0x3a3a3a)); tip.scale.set(0.25,0.08,0.4); tip.position.x = 1.05*s; p.add(tip);
    g.add(p); wings.push(p);
  });
  g.userData = { wings,
    r: 10 + i*3, h: 9 + i*1.2, speed: 0.18 + i*0.05, phase: i*1.9 };
  gulls.push(g); scene.add(g);
}

/* ---------------- clouds ---------------- */
function cloud(cx,cy,cz){
  const add = (x,y,z,sx,sy,sz) => {
    const q = new THREE.Mesh(GEO, mat(0xffffff));
    q.position.set(x,y,z); q.scale.set(sx,sy,sz); scene.add(q);
  };
  add(cx,cy,cz,6,1.6,3); add(cx+3,cy+0.6,cz+0.8,3,1.2,2);
  add(cx-3,cy+0.4,cz-0.6,3,1.2,2); add(cx+1,cy+1,cz-1,2.5,1,1.8);
}
cloud(18,24,-18); cloud(-22,27,10); cloud(2,30,24);

/* ---------------- orbit controls ---------------- */
const target = new THREE.Vector3(2, 4, 2);
let theta = 0.45, phi = 1.18, radius = 50;
const clamp = (v,a,b) => Math.max(a, Math.min(b, v));
let dragging = false, px = 0, py = 0;

const dom = renderer.domElement;
dom.addEventListener('mousedown', e => { dragging = true; px = e.clientX; py = e.clientY; });
addEventListener('mousemove', e => {
  if (!dragging) return;
  theta -= (e.clientX - px) * 0.005;
  phi = clamp(phi - (e.clientY - py) * 0.005, 0.15, 1.5);
  px = e.clientX; py = e.clientY;
});
addEventListener('mouseup', () => dragging = false);
dom.addEventListener('wheel', e => {
  radius = clamp(radius + e.deltaY * 0.05, 12, 110);
}, { passive:true });

let lastTouch = null;
dom.addEventListener('touchstart', e => {
  if (e.touches.length === 1) lastTouch = { x:e.touches[0].clientX, y:e.touches[0].clientY };
}, { passive:true });
dom.addEventListener('touchmove', e => {
  if (lastTouch && e.touches.length === 1){
    e.preventDefault();
    const t = e.touches[0];
    theta -= (t.clientX - lastTouch.x) * 0.006;
    phi = clamp(phi - (t.clientY - lastTouch.y) * 0.006, 0.15, 1.5);
    lastTouch = { x:t.clientX, y:t.clientY };
  }
}, { passive:false });
dom.addEventListener('touchend', () => lastTouch = null);

addEventListener('resize', () => {
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ---------------- animate & render ---------------- */
const clock = new THREE.Clock();
function animate(){
  const t = clock.getElapsedTime();

  ship.position.y = Math.sin(t * 0.9) * 0.12;            // gentle bob
  ship.rotation.x = Math.sin(t * 0.7) * 0.025;           // roll
  ship.rotation.z = Math.sin(t * 0.5 + 1) * 0.015;       // pitch

  for (const g of gulls){
    const u = g.userData, a = t * u.speed + u.phase;
    g.position.set(4 + Math.cos(a)*u.r, u.h + Math.sin(t*2 + u.phase)*0.5, 6 + Math.sin(a)*u.r);
    g.rotation.y = -a;
    const flap = Math.sin(t*9 + u.phase) * 0.6;
    u.wings[0].rotation.z = flap;
    u.wings[1].rotation.z = -flap;
  }

  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.sin(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.cos(theta));
  camera.lookAt(target);

  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}
animate();
}
</script>
</body>
</html>
```

**What's in the scene:**
- A two-masted square-rigged sailing ship (tapered hull, red waterline, stern cabin, bowsprit, billowing voxel sails, rigging lines, red flag) gently bobbing at anchor, moored with ropes to a pier bollard and the quay
- A stone quay with a brick warehouse, a plaster store, lamp posts, a wooden pier with crates, barrels, a lighthouse, buoys, and a rippling voxel sea
- Circling seagulls, drifting clouds, sun disc, soft shadows and distance fog

**Controls:** drag to orbit, scroll to zoom (touch drag also works). It only needs an internet connection the first time to fetch Three.js from the CDN — everything else is inline.