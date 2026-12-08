Here's a complete single-file scene. It uses Three.js from a CDN (so it needs internet access), builds everything out of voxels — hull, sails, masts, pier, warehouse, lighthouse, crates, waves, gulls, clouds — and lets you orbit/zoom with the mouse. Save it as `harbor.html` and open in Chrome.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ec9ee}
  #hud{position:fixed;top:12px;left:14px;color:#fff;font-family:system-ui,sans-serif;
       font-size:13px;text-shadow:0 1px 3px rgba(0,0,0,.45);pointer-events:none}
  #hud b{font-size:18px}
</style>
</head>
<body>
<div id="hud"><b>&#9973; A Sailing Ship Calling at a Harbor</b><br>drag = orbit &middot; wheel = zoom &middot; right-drag = pan</div>

<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
// ---------- basic setup ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ec9ee);
scene.fog = new THREE.Fog(0x8ec9ee, 70, 170);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);
camera.position.set(24, 15, 26);

const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(0, 4, -2);
controls.enableDamping = true;
controls.maxPolarAngle = Math.PI * 0.49;
controls.minDistance = 8;
controls.maxDistance = 90;

scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3a5a7a, 0.75));
const sun = new THREE.DirectionalLight(0xfff2d8, 1.05);
sun.position.set(25, 35, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
const d = 40;
sun.shadow.camera.left = -d; sun.shadow.camera.right = d;
sun.shadow.camera.top = d;   sun.shadow.camera.bottom = -d;
sun.shadow.camera.near = 1;  sun.shadow.camera.far = 120;
scene.add(sun);

// ---------- voxel builder (instanced per color, so it's fast) ----------
const BOX = new THREE.BoxGeometry(1, 1, 1);
const matCache = {};
function mat(c){ return matCache[c] || (matCache[c] = new THREE.MeshLambertMaterial({color:c})); }

function baker(){
  const b = {};
  return {
    add(x,y,z,c,sx=1,sy=1,sz=1){ (b[c]||(b[c]=[])).push([x,y,z,sx,sy,sz]); },
    fill(x1,x2,y1,y2,z1,z2,c){
      for(let x=x1;x<=x2;x++) for(let y=y1;y<=y2;y++) for(let z=z1;z<=z2;z++) this.add(x,y,z,c);
    },
    bake(parent){
      const M=new THREE.Matrix4(), P=new THREE.Vector3(), S=new THREE.Vector3(), Q=new THREE.Quaternion();
      for(const c in b){
        const list = b[c];
        const im = new THREE.InstancedMesh(BOX, mat(c), list.length);
        list.forEach((e,i)=>{ P.set(e[0],e[1],e[2]); S.set(e[3],e[4],e[5]); M.compose(P,Q,S); im.setMatrixAt(i,M); });
        im.castShadow = im.receiveShadow = true;
        parent.add(im);
      }
    }
  };
}

const C = {
  hull:0x8a5527, keel:0x4a2c12, stripe:0xe9dcc3, dark:0x2b2b2b,
  deck:0xc89b5a, wood:0x9a6a33, mast:0x5b3a1a, sail:0xf4efe3,
  red:0xc23b2e, gold:0xffc94d, white:0xf2f2f2,
  stone:0x8f8f8f, rock:0x6f6f6f, brick:0xa84b3a, roof:0x6b4226,
  pier:0x8a5a2b, pile:0x5c3a1a, crate:0xa5763c, rope:0xd8c9a3,
  glass:0x26343f
};

// ---------- water ----------
const water = new THREE.Mesh(new THREE.PlaneGeometry(240, 240),
  new THREE.MeshLambertMaterial({color:0x1d6fae}));
water.rotation.x = -Math.PI/2;
water.receiveShadow = true;
scene.add(water);

// ---------- the sailing ship (local coords, bow toward +x) ----------
const shipGroup = new THREE.Group();
shipGroup.position.set(0, 0, -1.5);
scene.add(shipGroup);
const sb = baker();

// hull with tapered bow & stern
for(let x=-6; x<=6; x++){
  let hw = 2;
  if(x===-6 || x===6) hw = 1;
  for(let z=-hw; z<=hw; z++){
    for(let y=-1; y<=1; y++) sb.add(x, y, z, y < 0 ? C.keel : C.hull);
    sb.add(x, 2, z, C.stripe);                          // pale stripe band
    if(z===-hw || z===hw) sb.add(x, 3, z, C.dark);      // gunwale sides
    else                  sb.add(x, 3, z, C.deck);      // deck
  }
}
sb.add(7, 1, 0, C.hull, 1, 1, 1);                       // bow tip
sb.add(7, 2, 0, C.stripe, 1, 1, 1);
sb.add(8.5, 3.5, 0, C.mast, 3.2, 0.35, 0.35);           // bowsprit

// stern cabin + windows + roof
sb.fill(-6, -4, 4, 5, -1, 1, C.wood);
sb.add(-3.55, 4.5, 0, C.glass, 0.15, 0.8, 1.2);
sb.add(-5, 4.5,  1.55, C.glass, 0.8, 0.8, 0.15);
sb.add(-5, 4.5, -1.55, C.glass, 0.8, 0.8, 0.15);
sb.add(-5, 5.7, 0, C.wood, 3.4, 0.4, 2.6);

// masts
for(let y=3; y<=13; y++) sb.add(0, y, 0, C.mast, 0.55, 1, 0.55);   // main
for(let y=3; y<=10; y++) sb.add(4, y, 0, C.mast, 0.5,  1, 0.5);    // fore
for(let y=3; y<=9;  y++) sb.add(-3, y, 0, C.mast, 0.45, 1, 0.45);  // mizzen

// yards + sails
sb.add(0,  7.0, 0, C.mast, 0.3, 0.3, 7.5);  sb.add(0, 5.2, 0, C.sail, 0.5, 3.2, 6.2);
sb.add(0, 12.0, 0, C.mast, 0.28,0.28,5.5);  sb.add(0, 10.3,0, C.sail, 0.45,2.8,4.6);
sb.add(4,  6.5, 0, C.mast, 0.28,0.28,6.5);  sb.add(4, 4.9, 0, C.sail, 0.5, 2.8,5.4);
sb.add(-3, 8.6, 0, C.mast, 0.25,0.25,4.2);  sb.add(-3, 6.9, 0, C.sail, 0.4, 2.8,3.6);

// deck hatch, lantern, flag
sb.add(1, 3.7, 0, C.wood, 1.6, 0.4, 1.6);
sb.add(-6.4, 6.2, 0, C.gold, 0.5, 0.7, 0.5);
sb.add(0, 13.6, -0.6, C.red, 0.2, 0.6, 1.1);

sb.bake(shipGroup);

// ---------- harbor: quay, pier, warehouse, lighthouse, cargo ----------
const wb = baker();

// stone quay (shore)
wb.add(0, 1.5, -15.5, C.stone, 44, 3, 14);

// warehouse
wb.fill(-11, -5, 3, 6, -13, -9, C.brick);
wb.fill(-12, -4, 7, 7, -14, -8, C.roof);
wb.fill(-11, -5, 8, 8, -12, -10, C.roof);
wb.fill(-10, -6, 9, 9, -11, -9, C.roof);
wb.add(-8, 4.3, -8.4, C.dark, 1.6, 2.6, 0.3);            // door
wb.add(-10.5, 4.8, -8.4, C.glass, 1, 1, 0.3);            // windows
wb.add(-5.5, 4.8, -8.4, C.glass, 1, 1, 0.3);

// pier deck + pilings
for(let x=-14; x<=12; x++) for(let z=-8; z<=-5; z++) wb.add(x, 2.5, z, C.pier, 1, 0.5, 1);
for(let x=-14; x<=12; x+=4){ wb.add(x, 0.5, -8, C.pile, 0.6, 4.4, 0.6); wb.add(x, 0.5, -5, C.pile, 0.6, 4.4, 0.6); }
wb.add(12, 0.5, -8, C.pile, 0.6, 4.4, 0.6); wb.add(12, 0.5, -5, C.pile, 0.6, 4.4, 0.6);

// bollards + mooring ropes to the ship
[-3, 1, 5, 9].forEach(x=>{
  wb.add(x, 3.05, -5.2, C.dark, 0.45, 0.6, 0.45);
  wb.add(x, 3.2, -4.4, C.rope, 0.1, 0.1, 1.2);
});

// crates & barrels on the pier
[[-2,-6.5],[1,-7],[2,-6],[-6,-6.5],[7,-6.5],[-12,-6]].forEach(p=>
  wb.add(p[0], 3.25, p[1], C.crate, 1, 1, 1));
wb.add(-2, 4.25, -6.5, C.crate, 0.8, 0.8, 0.8);          // stacked crate
[[0,-6.2],[4,-6.8],[8,-6]].forEach(p=> wb.add(p[0], 3.35, p[1], C.wood, 0.9, 1.2, 0.9));

// lighthouse on rocks at the pier's end
wb.fill(14, 16, 0, 1, -6, -4, C.rock);
wb.add(15, 2, -5, C.white, 2, 2, 2);
for(let y=3; y<=8; y++) wb.add(15, y, -5, (y%2 ? C.red : C.white), 1.4, 1, 1.4);
wb.add(15, 9,   -5, C.gold, 1.6, 1, 1.6);                // lamp room
wb.add(15, 9.7, -5, C.red, 1.8, 0.4, 1.8);
wb.add(15, 10.1,-5, C.red, 1, 0.5, 1);

wb.bake(scene);

// ---------- waves ----------
const wmat = new THREE.MeshLambertMaterial({color:0x5aa7dd});
const waves = [];
for(let i=0; i<60; i++){
  const m = new THREE.Mesh(BOX, wmat);
  m.position.set(-30 + Math.random()*60, 0.15, 2 + Math.random()*28);
  m.scale.set(1.6 + Math.random()*2, 0.25, 0.7 + Math.random()*0.6);
  m.receiveShadow = true;
  m.userData.ph = Math.random()*Math.PI*2;
  scene.add(m); waves.push(m);
}

// ---------- seagulls ----------
const wm = new THREE.MeshLambertMaterial({color:0xffffff});
const bm = new THREE.MeshLambertMaterial({color:0xf0f0f0});
const gulls = [];
for(let i=0; i<4; i++){
  const g = new THREE.Group();
  const body = new THREE.Mesh(BOX, bm); body.scale.set(0.9, 0.25, 0.3);
  const wl = new THREE.Mesh(BOX, wm); wl.scale.set(0.5, 0.08, 0.7); wl.position.x = -0.55;
  const wr = new THREE.Mesh(BOX, wm); wr.scale.set(0.5, 0.08, 0.7); wr.position.x =  0.55;
  g.add(body, wl, wr); scene.add(g);
  gulls.push({g, wl, wr, r: 7 + i*2, h: 8 + i*1.5, sp: 0.25 + i*0.07, ph: i*1.7});
}

// ---------- clouds & sun ----------
const cm = new THREE.MeshLambertMaterial({color:0xffffff});
const clouds = [];
for(let i=0; i<5; i++){
  const g = new THREE.Group();
  const n = 3 + (i%3);
  for(let j=0; j<n; j++){
    const m = new THREE.Mesh(BOX, cm);
    m.position.set(j*2.2 - n, Math.random()*0.6, Math.random()*1.5);
    m.scale.set(2 + Math.random()*2, 1 + Math.random(), 1.5 + Math.random());
    g.add(m);
  }
  g.position.set(-40 + i*18, 17 + (i%3)*3, -12 - (i%2)*12);
  scene.add(g); clouds.push(g);
}
const sunDisc = new THREE.Mesh(BOX, new THREE.MeshBasicMaterial({color:0xffd75e}));
sunDisc.scale.set(6, 6, 0.5);
sunDisc.position.set(-45, 32, -60);
scene.add(sunDisc);

// ---------- animate ----------
const clock = new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  shipGroup.rotation.x = 0.03 * Math.sin(t * 0.9);        // gentle roll
  shipGroup.position.y = 0.12 * Math.sin(t * 0.7);        // gentle bob

  waves.forEach(w => { w.position.y = 0.15 + 0.12 * Math.sin(t * 1.4 + w.userData.ph); });

  gulls.forEach(o => {
    const a = t * o.sp + o.ph;
    o.g.position.set(Math.cos(a)*o.r, o.h + 0.5*Math.sin(t + o.ph), 4 + Math.sin(a)*o.r);
    o.g.rotation.y = -a - Math.PI/2;
    const f = 0.7 * Math.sin(t * 7 + o.ph);
    o.wl.rotation.z = f; o.wr.rotation.z = -f;
  });

  clouds.forEach(c => { c.position.x += 0.01; if(c.position.x > 60) c.position.x = -60; });

  controls.update();
  renderer.render(scene, camera);
}
animate();

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What you'll see:** a three-masted voxel sailing ship with billowing blocky sails, moored by ropes at a wooden pier next to a brick warehouse, a red-and-white striped lighthouse, crates and barrels, bobbing waves, circling seagulls, drifting clouds, and soft shadows — the ship gently rocks on the water. Drag with the left mouse button to orbit, scroll to zoom, right-drag to pan. (One note: since Three.js loads from a CDN, you'll need an internet connection the first time you open it.)