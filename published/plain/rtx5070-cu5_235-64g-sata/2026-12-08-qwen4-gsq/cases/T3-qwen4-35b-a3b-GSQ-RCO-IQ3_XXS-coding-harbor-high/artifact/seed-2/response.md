Here's a complete single-file voxel diorama: a tall ship moored at a wooden pier, with warehouses, a striped lighthouse on a breakwater, rowboat, crates, seagulls, drifting clouds, animated waves, and a gently rocking ship. It uses Three.js from a CDN (so you just need internet), renders instantly, and has full mouse orbit/pan/zoom.

Save as `voxel-harbor.html` and open in Chrome:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#9fd8f0}
  #hud{position:fixed;top:12px;left:12px;color:#fff;background:rgba(15,28,40,.55);
       padding:10px 14px;border-radius:10px;font:13px/1.55 system-ui,sans-serif;
       pointer-events:none;user-select:none}
  #hud b{font-size:14px}
</style>
</head>
<body>
<div id="hud"><b>⛵ A Sailing Ship Calling at a Harbor</b><br>
Left-drag: orbit &nbsp;·&nbsp; Right-drag: pan &nbsp;·&nbsp; Scroll: zoom</div>

<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
"use strict";
/* ---------- scene / camera / renderer ---------- */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd8f0);
scene.fog = new THREE.Fog(0x9fd8f0, 150, 340);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 600);
camera.position.set(46, 30, 54);

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.target.set(0, 5, 8);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 12;
controls.maxDistance = 220;
controls.maxPolarAngle = 1.55;

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xd6ecf7, 0x3d5c6c, 0.65));
scene.add(new THREE.AmbientLight(0xffffff, 0.16));
const sunLight = new THREE.DirectionalLight(0xfff1d6, 0.95);
sunLight.position.set(70, 85, -60);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
Object.assign(sunLight.shadow.camera, {left:-75, right:75, top:75, bottom:-75, near:10, far:320});
sunLight.shadow.camera.updateProjectionMatrix();
sunLight.shadow.bias = -0.0004;
scene.add(sunLight);
const lampLight = new THREE.PointLight(0xffcf66, 0.5, 24);
lampLight.position.set(29, 13.5, 15);
scene.add(lampLight);

/* ---------- voxel helper (InstancedMesh per color) ---------- */
function newVoxelBuilder(){
  const map = new Map(), seen = new Set();
  return {
    add(x, y, z, c){
      const k = x + ',' + y + ',' + z;
      if (seen.has(k)) return;              // dedupe (windows over walls etc.)
      seen.add(k);
      if (!map.has(c)) map.set(c, []);
      map.get(c).push([x, y, z]);
    },
    build(){
      const g = new THREE.Group(), geo = new THREE.BoxGeometry(1, 1, 1);
      for (const [c, arr] of map){
        const im = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({color:c}), arr.length);
        const m = new THREE.Matrix4();
        arr.forEach((p, i) => { m.setPosition(p[0], p[1], p[2]); im.setMatrixAt(i, m); });
        im.castShadow = im.receiveShadow = true;
        im.frustumCulled = false;
        g.add(im);
      }
      return g;
    }
  };
}

/* ---------- the ship ---------- */
function buildShip(){
  const b = newVoxelBuilder();
  const HULL=0x5b3a1e, DARK=0x2f1f12, STRIPE=0xd9a441, DECK=0xc9a05e, TRIM=0x3a2413,
        WOOD=0x4a3120, SAIL=0xf7f2e4, SAIL2=0xece4d0, FLAG=0xc94f3f, GOLD=0xf2c14e, STAY=0x2c1c10;

  // hull
  for (let x = -13; x <= 13; x++){
    let hw = 3;
    if (x >= 9) hw = (x === 9) ? 2 : 1;                    // taper toward the bow
    for (let z = -hw; z <= hw; z++){
      const edge = Math.abs(z) === hw;
      b.add(x, -1, z, DARK);
      b.add(x,  0, z, HULL);
      b.add(x,  1, z, HULL);
      b.add(x,  2, z, STRIPE);
      b.add(x,  3, z, edge ? TRIM : DECK);
      if (edge) b.add(x, 4, z, TRIM);
    }
  }
  // stern castle (windows placed first so dedupe keeps them)
  b.add(-12,5,3,GOLD); b.add(-11,5,3,GOLD); b.add(-12,5,-3,GOLD); b.add(-11,5,-3,GOLD);
  b.add(-13,5,-1,GOLD); b.add(-13,5,0,GOLD); b.add(-13,5,1,GOLD);
  for (let x=-13;x<=-10;x++) for (let z=-3;z<=3;z++) for (let y=4;y<=6;y++) b.add(x,y,z,HULL);
  for (let x=-13;x<=-10;x++) for (let z=-3;z<=3;z++) b.add(x,7,z,TRIM);
  // forecastle
  for (let x=10;x<=13;x++) for (let z=-1;z<=1;z++){
    b.add(x,4,z,HULL);
    b.add(x,5,z, Math.abs(z)===1 ? TRIM : DECK);
  }
  // masts + crows nest
  const mast = (mx, top) => { for (let y=5;y<=top;y++) b.add(mx,y,0,WOOD); };
  mast(-9,19); mast(-1,25); mast(7,21);
  for (let x=-2;x<=0;x++) for (let z=-1;z<=1;z++) if(!(x===-1&&z===0)) b.add(x,19,z,WOOD);
  // yards + sails (tapered, checker shading)
  function sail(mx, yardY, half, rows){
    for (let z=-half-1;z<=half+1;z++) b.add(mx, yardY, z, WOOD);
    for (let r=1;r<=rows;r++){
      const w = Math.max(1, half - ((r-1)>>1));
      for (let z=-w;z<=w;z++) b.add(mx, yardY-r, z, ((z+r)&1) ? SAIL : SAIL2);
    }
  }
  sail(-1,23,2,3); sail(-1,18,3,4); sail(-1,13,4,5);
  sail( 7,19,2,3); sail( 7,11,3,4);
  sail(-9,16,2,3);
  // bowsprit, stays, pennants
  function plot(x1,y1,x2,y2,c){
    const n = Math.max(Math.abs(x2-x1), Math.abs(y2-y1)) || 1;
    for (let i=0;i<=n;i++)
      b.add(Math.round(x1+(x2-x1)*i/n), Math.round(y1+(y2-y1)*i/n), 0, c);
  }
  plot(13,4,17,6,WOOD);
  plot(17,6,7,21,STAY);
  plot(-1,25,-13,7,STAY);
  [[-9,19],[-1,25],[7,21]].forEach(([mx,top]) => {
    b.add(mx+1,top,0,FLAG); b.add(mx+2,top,0,FLAG); b.add(mx+3,top,0,FLAG);
  });
  // mooring ropes (ship-local; ship sits at z=6)
  [-10,6].forEach(rx => { b.add(rx,3,4,STAY); b.add(rx,3,5,STAY); b.add(rx,4,6,STAY); });
  return b.build();
}

/* ---------- harbor / shore / pier ---------- */
function buildWorld(){
  const b = newVoxelBuilder();

  // diorama base + land
  for (let x=-32;x<=32;x++) for (let z=-24;z<=33;z++) b.add(x,-1,z,0x143a56);
  for (let x=-32;x<=32;x++) for (let z=20;z<=33;z++)
    b.add(x,1,z, z<=21 ? 0xd9c47a : (Math.random()<0.18 ? 0x5f9c46 : 0x6fae52));

  // pier: deck, gangway to shore, pilings
  for (let x=-20;x<=20;x++) for (let z=12;z<=18;z++)
    b.add(x,2,z, Math.random()<0.3 ? 0x9c7743 : 0xb08850);
  for (let x=-20;x<=20;x++) b.add(x,2,19,0xb08850);
  for (const px of [-20,-15,-10,-5,0,5,10,15,20])
    for (const pz of [12,17])
      for (let y=-2;y<=1;y++) b.add(px,y,pz,0x4a3120);

  // pier furniture
  for (const bx of [-10,-2,6,14]) b.add(bx,3,12,0x2b2b2b);            // bollards
  b.add(-16,3,15,0xb8863f); b.add(-15,3,15,0x9c6f33); b.add(-16,3,16,0x9c6f33);
  b.add(-15,3,16,0xb8863f); b.add(-16,4,15,0xb8863f);                 // crate stack
  b.add(8,3,15,0xb8863f); b.add(9,3,15,0x9c6f33); b.add(8,3,16,0xb8863f); b.add(9,4,15,0x9c6f33);
  b.add(-5,3,16,0x7d4b24); b.add(-4,3,16,0x8a5529); b.add(-5,3,17,0x7d4b24);
  b.add(14,3,16,0x8a5529); b.add(3,3,15,0x7d4b24);                    // barrels
  for (const lx of [-20,20]) for (let y=3;y<=7;y++) b.add(lx,y,12,0x333333);
  b.add(-20,8,12,0xffd24a); b.add(20,8,12,0xffd24a);                  // lamp heads

  // rowboat
  for (let x=15;x<=19;x++) for (let z=10;z<=11;z++) b.add(x,0,z,0x8a5a2b);
  b.add(16,1,10,0x6b4a2f); b.add(18,1,10,0x6b4a2f);
  b.add(16,1,11,0x6b4a2f); b.add(18,1,11,0x6b4a2f);

  // warehouses (openings added first so dedupe preserves them)
  function warehouse(x0,x1,z0,z1,h,wall,roof,doorX,winXs){
    for (let y=2;y<=3;y++){ b.add(doorX,y,z0,0x4a3120); b.add(doorX+1,y,z0,0x4a3120); }
    for (const wx of winXs){ b.add(wx,4,z0,0xf2c14e); b.add(wx,4,z1,0xf2c14e); }
    for (let x=x0;x<=x1;x++) for (let z=z0;z<=z1;z++) for (let y=2;y<h;y++) b.add(x,y,z,wall);
    let a=x0, bb=x1, c=z0, d=z1;
    for (let y=h; a<=bb && c<=d; y++){
      for (let x=a;x<=bb;x++) for (let z=c;z<=d;z++) b.add(x,y,z,roof);
      a++; bb--; c++; d--;
    }
  }
  warehouse(-18,-8,23,29,7, 0xa84b32, 0x5f6e7e, -14, [-17,-11]);      // brick warehouse
  for (let y=8;y<=11;y++) b.add(-11,y,29,0x8a4a32);                   // chimney
  warehouse(2,10,23,28,6, 0xe7d9b9, 0x8a5a2b, 6, [3,9]);              // cream warehouse
  warehouse(-30,-26,24,27,5, 0x9aa0a8, 0x5f6e7e, -28, []);            // harbor hut

  // trees
  function tree(x,z){
    b.add(x,2,z,0x6b4a2f); b.add(x,3,z,0x6b4a2f);
    for (let dx=-1;dx<=1;dx++) for (let dz=-1;dz<=1;dz++) b.add(x+dx,4,z+dz,0x4e8f3a);
    b.add(x,5,z,0x4e8f3a); b.add(x+1,5,z,0x57a044); b.add(x-1,5,z,0x57a044);
    b.add(x,5,z+1,0x57a044); b.add(x,5,z-1,0x57a044);
  }
  tree(16,28); tree(-24,31); tree(24,25);

  // breakwater + striped lighthouse
  for (let x=20;x<=32;x++) for (let z=13;z<=19;z++)
    b.add(x,1,z, Math.random()<0.5 ? 0x8b9199 : 0x767c85);
  for (let y=2;y<=11;y++){
    const col = (Math.floor(y/2) % 2 === 0) ? 0xc94f3f : 0xf4efe6;
    for (let x=28;x<=30;x++) for (let z=14;z<=16;z++) b.add(x,y,z,col);
  }
  for (let x=27;x<=31;x++) for (let z=13;z<=17;z++)
    if (!(x>=28&&x<=30&&z>=14&&z<=16)) b.add(x,12,z,0x333740);
  b.add(29,13,15,0xffd24a);                                           // lantern room
  b.add(29,14,15,0x333740);                                           // cap

  return b.build();
}

/* ---------- animated water ---------- */
function buildWater(){
  const x0=-32, x1=32, z0=-24, z1=33;
  const n = (x1-x0+1) * (z1-z0+1);
  const im = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1,1,1), new THREE.MeshLambertMaterial({color:0xffffff}), n);
  const shades = [new THREE.Color(0x2f8fc4), new THREE.Color(0x37a3d9), new THREE.Color(0x2a7cb0)];
  const px = new Float32Array(n), pz = new Float32Array(n);
  const m = new THREE.Matrix4();
  let i = 0;
  for (let x=x0;x<=x1;x++) for (let z=z0;z<=z1;z++){
    px[i]=x; pz[i]=z;
    m.setPosition(x,0,z); im.setMatrixAt(i,m);
    im.setColorAt(i, shades[(Math.random()*3)|0]);
    i++;
  }
  im.receiveShadow = true;
  im.frustumCulled = false;
  scene.add(im);
  return { mesh: im, px, pz, n };
}

/* ---------- clouds, gulls, sun ---------- */
function makeCloud(s){
  const g = new THREE.Group();
  const mat = new THREE.MeshLambertMaterial({color:0xffffff});
  [[0,0,0,8,2,4],[3,1,1,5,2,3],[-4,0,0,4,1.6,3],[1,1.2,-1,3,1.5,2]].forEach(p => {
    const bx = new THREE.Mesh(new THREE.BoxGeometry(p[3],p[4],p[5]), mat);
    bx.position.set(p[0],p[1],p[2]); g.add(bx);
  });
  g.scale.setScalar(s);
  return g;
}
const clouds = [];
[[-45,33,-45,1.2],[20,37,-65,1],[62,31,15,0.9],[-25,36,35,1.1]].forEach(p => {
  const c = makeCloud(p[3]); c.position.set(p[0],p[1],p[2]); scene.add(c); clouds.push(c);
});

function makeGull(){
  const g = new THREE.Group();
  const mat = new THREE.MeshLambertMaterial({color:0xf5f5f5});
  g.add(new THREE.Mesh(new THREE.BoxGeometry(1.2,0.35,0.35), mat));
  const wg = new THREE.BoxGeometry(0.5,0.12,1.8);
  const wingL = new THREE.Group(), wingR = new THREE.Group();
  const wl = new THREE.Mesh(wg, mat); wl.position.z = -1.0; wingL.add(wl);
  const wr = new THREE.Mesh(wg, mat); wr.position.z =  1.0; wingR.add(wr);
  g.add(wingL); g.add(wingR);
  g.userData = { wingL, wingR };
  return g;
}
const gulls = [];
for (let i=0;i<3;i++){
  const gl = makeGull(); scene.add(gl);
  gulls.push({ g:gl, r:18+i*6, h:16+i*3, speed:0.25+0.08*i, phase:i*2.1 });
}

const sunMesh = new THREE.Mesh(new THREE.BoxGeometry(10,10,1),
  new THREE.MeshBasicMaterial({color:0xffd95a, fog:false}));
sunMesh.position.set(70,62,-90);
sunMesh.lookAt(0,10,0);
scene.add(sunMesh);

/* ---------- assemble ---------- */
const shipGroup = buildShip();
shipGroup.position.set(0,0,6);
scene.add(shipGroup);
scene.add(buildWorld());
const water = buildWater();

addEventListener('resize', () => {
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ---------- animation ---------- */
requestAnimationFrame(function loop(tms){
  requestAnimationFrame(loop);
  const t = tms * 0.001;

  shipGroup.position.y = 0.12 * Math.sin(t*1.1);
  shipGroup.rotation.x = 0.02  * Math.sin(t*0.8 + 1.3);
  shipGroup.rotation.z = 0.012 * Math.sin(t*0.6);

  const arr = water.mesh.instanceMatrix.array;
  for (let i=0;i<water.n;i++)
    arr[i*16+13] = 0.12 * Math.sin(t*1.7 + water.px[i]*0.35 + water.pz[i]*0.25);
  water.mesh.instanceMatrix.needsUpdate = true;

  for (const g of gulls){
    const a = t*g.speed + g.phase;
    g.g.position.set(5 + Math.cos(a)*g.r, g.h + Math.sin(t*1.2+g.phase)*0.8, 2 + Math.sin(a)*g.r);
    g.g.rotation.y = -(a + Math.PI/2);
    const f = Math.sin(t*7 + g.phase) * 0.5;
    g.g.userData.wingL.rotation.x =  f;
    g.g.userData.wingR.rotation.x = -f;
  }
  for (const c of clouds){
    c.position.x += 0.01;
    if (c.position.x > 95) c.position.x = -95;
  }

  controls.update();
  renderer.render(scene, camera);
});
</script>
</body>
</html>
```

**What you get:**
- **The ship** — dark wooden hull with a yellow stripe, stern castle with gold windows, three masts with tapered checkered sails, crows nest, bowsprit, rigging stays, red pennants, and mooring ropes tied to the pier bollards. It gently bobs and rolls.
- **The harbor** — plank pier on pilings, stacked crates and barrels, lamp posts, a rowboat, two warehouses + hut with stepped roofs, trees, and a red/white striped lighthouse (with a warm point light) on a stone breakwater.
- **Living details** — animated waves with three shades of blue, flapping seagulls circling the harbor, drifting blocky clouds, and a voxel sun matching the directional light.
- **Controls** — everything is rendered with `InstancedMesh` (one draw call per color), so it's fast. Drag to orbit, scroll to zoom, right-drag to pan.