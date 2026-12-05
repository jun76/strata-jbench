Here's a complete, self-contained voxel harbor scene. Save it as an `.html` file and open it in Chrome (it pulls Three.js from a CDN, so you need internet on first load). Everything — ship, harbor, crane, lighthouse, animated waves, bobbing ship, drifting clouds, and circling gulls — is built from voxels in one instanced draw pass for speed.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html, body { margin:0; height:100%; overflow:hidden; background:#8fc7e8; }
  canvas { display:block; }
  #hud {
    position:fixed; left:14px; top:12px; z-index:2; pointer-events:none; user-select:none;
    color:#fff; font-family:system-ui,-apple-system,"Segoe UI",sans-serif;
    text-shadow:0 1px 4px rgba(0,0,0,.5);
  }
  #hud h1 { font-size:15px; margin:0 0 3px; font-weight:600; letter-spacing:.3px; }
  #hud p  { font-size:12px; margin:0; opacity:.85; }
</style>
</head>
<body>
<div id="hud">
  <h1>⛵ A Sailing Ship Calling at a Harbor</h1>
  <p>drag: orbit &nbsp;•&nbsp; scroll: zoom &nbsp;•&nbsp; right-drag: pan</p>
</div>

<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ================= renderer / scene / camera ================= */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();

/* sky gradient background */
const skyCv = document.createElement('canvas');
skyCv.width = 1; skyCv.height = 256;
const sctx = skyCv.getContext('2d');
const grad = sctx.createLinearGradient(0,0,0,256);
grad.addColorStop(0.00,'#4d9ddb');
grad.addColorStop(0.55,'#8fc7e8');
grad.addColorStop(1.00,'#d9edf7');
sctx.fillStyle = grad; sctx.fillRect(0,0,1,256);
const skyTex = new THREE.CanvasTexture(skyCv);
skyTex.colorSpace = THREE.SRGBColorSpace;
scene.background = skyTex;
scene.fog = new THREE.Fog(0xcfe6f2, 90, 240);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 600);
camera.position.set(-18, 17, 34);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(5, 4, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = 1.45;
controls.minDistance = 8;
controls.maxDistance = 110;

/* lights */
scene.add(new THREE.HemisphereLight(0xcfe4ff, 0x8a7f6a, 0.5));
scene.add(new THREE.AmbientLight(0xffffff, 0.18));
const sunLight = new THREE.DirectionalLight(0xfff1d6, 1.15);
sunLight.position.set(34, 48, 22);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
Object.assign(sunLight.shadow.camera, { left:-55, right:55, top:55, bottom:-55, near:5, far:160 });
sunLight.shadow.camera.updateProjectionMatrix();
sunLight.shadow.bias = -0.0002;
sunLight.shadow.normalBias = 0.05;
scene.add(sunLight, sunLight.target);
sunLight.target.position.set(0, 0, 2);

/* ================= voxel helpers ================= */
const _c = new THREE.Color();
function tint(hex, amt = 0.05){
  _c.set(hex);
  const f = 1 + (Math.random()*2 - 1) * amt;
  _c.r = Math.min(1, _c.r*f); _c.g = Math.min(1, _c.g*f); _c.b = Math.min(1, _c.b*f);
  return _c.getHex();
}
const lam = () => new THREE.MeshLambertMaterial();

function buildMesh(list, material, cast = true, receive = true){
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1), material, list.length);
  const d = new THREE.Object3D(), c = new THREE.Color();
  for(let i=0;i<list.length;i++){
    const v = list[i];
    d.position.set(v.x, v.y, v.z); d.rotation.set(0,0,0); d.updateMatrix();
    mesh.setMatrixAt(i, d.matrix);
    mesh.setColorAt(i, c.set(v.c));
  }
  mesh.instanceMatrix.needsUpdate = true;
  if(mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.castShadow = cast; mesh.receiveShadow = receive;
  mesh.frustumCulled = false;
  return mesh;
}
function put(list,x,y,z,c){ list.push({x,y,z,c}); }
function box(list,x0,x1,y0,y1,z0,z1,c,jit=0.05){
  for(let x=x0;x<=x1;x++) for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++)
    put(list,x,y,z, jit ? tint(c,jit) : c);
}
function addLine(list,x0,y0,z0,x1,y1,z1,c){
  const n = Math.max(Math.abs(x1-x0), Math.abs(y1-y0), Math.abs(z1-z0));
  for(let i=1;i<n;i++){
    const k = i/n;
    list.push({ x:Math.round(x0+(x1-x0)*k), y:Math.round(y0+(y1-y0)*k),
                z:Math.round(z0+(z1-z0)*k), c });
  }
}

/* ================= water ================= */
const waterCells = [], waterList = [];
for(let x=-34;x<=34;x++) for(let z=-8;z<=34;z++){
  const blues = [0x2f7fd6, 0x2a72c4, 0x3b8fe0, 0x2768b8];
  waterList.push({ x, y:0, z, c: tint(blues[(Math.random()*blues.length)|0], 0.07) });
  waterCells.push({ x, z });
}
const waterMesh = buildMesh(waterList, lam(), false, true);
scene.add(waterMesh);
const deepList = [];
for(let x=-34;x<=34;x++) for(let z=-8;z<=34;z++) deepList.push({ x, y:-1, z, c: tint(0x1d5aa8, 0.05) });
scene.add(buildMesh(deepList, lam(), false, false));

/* ================= static world ================= */
const S = [];

/* land & quay */
for(let x=-34;x<=34;x++) for(let z=-34;z<=-9;z++){
  for(let y=0;y<=2;y++){
    let c;
    if(y===2){
      if(z===-9) c = tint(0x6e6b63, 0.05);
      else if(Math.random() < 0.035) c = tint(0x6f8f5a, 0.08);
      else c = tint([0x9a9a94,0x8b8b85,0xa3a099][(Math.random()*3)|0], 0.08);
    } else c = tint(y===1 ? 0x7d7a72 : 0x6b6862, 0.07);
    put(S,x,y,z,c);
  }
}

/* foam patches at the waterline */
for(const [fx,fy,fz] of [[9,1,-5],[9,1,1],[9,1,7],[15,1,-4],[15,1,7],[15,1,12],
                         [11,1,-7],[13,1,-7],[20,1,9],[20,1,-3],[24,1,6]])
  put(S,fx,fy,fz,tint(0xe8f4fa,0.03));

/* finger pier */
const postZ = [-8,-4,0,4,8,12,14];
for(let x=16;x<=19;x++) for(let z=-8;z<=14;z++){
  put(S,x,2,z, tint(((x+z)&1) ? 0xa9773f : 0x9c6c38, 0.05));
  const isPost = (x===16||x===19) && postZ.includes(z);
  put(S,x,1,z, tint(isPost ? 0x54371c : 0x6e4a26, 0.05));
}

/* mooring bitts + ropes (ship -> quay) */
for(const bx of [-24,-16,-8,0,8,12,18,26]){
  put(S,bx,3,-9, tint(0x54371c, 0.04));
  put(S,bx,4,-9, tint(0x4a3018, 0.04));
}
put(S,12,3,-7, tint(0x4a3b28,0.05)); put(S,12,3,-8, tint(0x4a3b28,0.05));
put(S,9,3,-7,  tint(0x4a3b28,0.05)); put(S,8,3,-8,  tint(0x4a3b28,0.05));

/* gangway */
for(const gx of [15,16]) for(const gz of [2,3]) put(S,gx,3,gz, tint(0xb98a4e, 0.04));

/* dock crane with a suspended crate */
box(S,18,18,3,8,6,6, 0x6e4a26, 0.05);
box(S,13,17,8,8,6,6, 0x54371c, 0.05);
put(S,17,7,6, tint(0x54371c, 0.05));
box(S,13,13,5,7,6,6, 0x4a3b28, 0.04);
put(S,13,4,6, tint(0xb9854c, 0.05));

/* cargo on pier & quay */
put(S,17,3,10, tint(0xb9854c,0.05)); put(S,17,4,10, tint(0xa97843,0.05));
put(S,18,3,12, tint(0xb9854c,0.05)); put(S,16,3,9,  tint(0x7a5230,0.05));
put(S,19,3,4,  tint(0x8a6f4a,0.05));
put(S,-20,3,-11, tint(0xb9854c,0.05)); put(S,-19,3,-11, tint(0xa97843,0.05));
put(S,-20,4,-11, tint(0xb9854c,0.05)); put(S,-18,3,-11, tint(0x7a5230,0.05));
put(S,-2,3,-16, tint(0x7a5230,0.05));
put(S,23,3,-12, tint(0xb9854c,0.05)); put(S,24,3,-12, tint(0xa97843,0.05));
put(S,26,3,-12, tint(0x7a5230,0.05));

/* lamp posts */
function lampPost(x){
  for(let y=3;y<=6;y++) put(S,x,y,-11, tint(0x3f4147, 0.03));
  put(S,x,7,-11, 0xffcf7e);
}
lampPost(-12); lampPost(4); lampPost(24);

/* warehouse A (west, plaster + tile roof) */
for(let x=-25;x<=-15;x++) for(let z=-20;z<=-12;z++){
  if(!(x===-25||x===-15||z===-20||z===-12)) continue;
  for(let y=3;y<=7;y++){
    let c = 0xdcc9a4;
    const corner = (x===-25||x===-15) && (z===-20||z===-12);
    if(corner || y===3 || y===5) c = 0x6b4a2f;
    else if(y===6 && ((x+z)&3)===0) c = 0x6b4a2f;
    if(z===-12 && x>=-21 && x<=-19 && y<=5) c = 0x4a3220;
    if(z===-12 && (x===-24||x===-16) && (y===5||y===6)) c = 0x39424f;
    if((x===-25||x===-15) && z===-16 && (y===5||y===6)) c = 0x39424f;
    put(S,x,y,z, tint(c, 0.04));
  }
}
const roofA = [[8,-21,-11],[9,-20,-12],[10,-19,-13],[11,-18,-14],[12,-17,-15],[13,-16,-16]];
roofA.forEach(([y,z0,z1],i)=>{
  const c = (i===roofA.length-1) ? tint(0x8f3f2f,0.04) : tint((i&1)?0xb3543f:0xa84c39, 0.06);
  box(S,-25,-15,y,y,z0,z1,c,0);
});
box(S,-26,-26,3,10,-16,-16, 0x7a4636, 0.05);
put(S,-26,11,-16, tint(0x55504a, 0.04));

/* warehouse C (east, brick + slate roof) */
for(let x=22;x<=29;x++) for(let z=-20;z<=-13;z++){
  if(!(x===22||x===29||z===-20||z===-13)) continue;
  for(let y=3;y<=8;y++){
    let c = tint((((x*7+y*13+z*5)&1)) ? 0xa8574a : 0x99493d, 0.05);
    if(z===-13 && x>=24 && x<=26 && y<=6) c = 0x4a3220;
    if((x===22||x===29) && z===-16 && (y===6||y===7)) c = 0x39424f;
    if(z===-13 && (x===23||x===28) && (y===6||y===7)) c = 0x39424f;
    put(S,x,y,z,c);
  }
}
const roofC = [[9,-21,-12],[10,-20,-13],[11,-19,-14],[12,-18,-15],[13,-17,-16]];
roofC.forEach(([y,z0,z1],i)=>{
  const c = (i===roofC.length-1) ? tint(0x444c58,0.04) : tint((i&1)?0x5a6472:0x4e5765, 0.05);
  box(S,22,29,y,y,z0,z1,c,0);
});

/* cottage (middle back) */
for(let x=-6;x<=0;x++) for(let z=-23;z<=-18;z++){
  if(!(x===-6||x===0||z===-23||z===-18)) continue;
  for(let y=3;y<=5;y++){
    let c = 0xdcc9a4;
    if((x===-6||x===0)&&(z===-23||z===-18)) c = 0x6b4a2f;
    else if(y===5) c = 0x6b4a2f;
    if(z===-18 && x>=-4 && x<=-3 && y<=4) c = 0x4a3220;
    if(z===-18 && x===-1 && y===4) c = 0x39424f;
    if((x===-6||x===0) && z===-20 && y===4) c = 0x39424f;
    put(S,x,y,z, tint(c, 0.04));
  }
}
[[6,-24,-17],[7,-23,-18],[8,-22,-19],[9,-21,-20]].forEach(([y,z0,z1],i)=>{
  box(S,-6,0,y,y,z0,z1, tint((i&1)?0x5a6472:0x4e5765, 0.05), 0);
});

/* lighthouse */
const LHX = -28, LHZ = -13;
for(let y=3;y<=12;y++)
  for(let dx=-2;dx<=2;dx++)
    for(let dz=-2;dz<=2;dz++){
      if(dx*dx + dz*dz > 5) continue;
      let c;
      if(y===3) c = 0x6e6b63;
      else if((y>=6 && y<=7) || y>=10) c = 0xcf4436;
      else c = 0xf0eee6;
      if(dx===0 && dz===2 && y<=4) c = 0x4a3220;
      put(S, LHX+dx, y, LHZ+dz, tint(c, 0.03));
    }
for(let dx=-3;dx<=3;dx++)
  for(let dz=-3;dz<=3;dz++){
    if(dx*dx + dz*dz > 9) continue;
    put(S, LHX+dx, 13, LHZ+dz, tint(0x3c3c40, 0.03));
  }
for(let dx=-1;dx<=1;dx++)
  for(let dz=-1;dz<=1;dz++){
    if(dx*dx + dz*dz > 1) continue;
    put(S, LHX+dx, 15, LHZ+dz, tint(0xcf4436, 0.03));
  }
put(S, LHX, 16, LHZ, tint(0x3c3c40, 0.03));
scene.add(buildMesh([{x:LHX, y:14, z:LHZ, c:0xffdf7e}], new THREE.MeshBasicMaterial({fog:false}), false, false));

/* rowboat + buoys */
for(let x=22;x<=26;x++) for(let z=2;z<=4;z++){
  const perim = (x===22||x===26||z===2||z===4);
  put(S,x,1,z, tint(perim ? 0x7a4a26 : 0xc99a58, 0.04));
  if(perim) put(S,x,2,z, tint(0x7a4a26, 0.05));
}
put(S,24,2,3, tint(0xa9773f, 0.04));
put(S,20,1,3, tint(0x4a3b28, 0.04));
put(S,21,1,3, tint(0x4a3b28, 0.04));
put(S,-8,1,18, tint(0xcf4436,0.04)); put(S,-8,2,18, tint(0xf0eee6,0.04));
put(S,26,1,26, tint(0x3f7f46,0.04)); put(S,26,2,26, tint(0xf0eee6,0.04));

scene.add(buildMesh(S, lam()));

/* ================= the sailing ship ================= */
const SHIP = [];
const shipPut = (x,y,z,c,jit=0.05)=> put(SHIP,x,y,z, jit ? tint(c,jit) : c);

/* hull */
for(let x=-7;x<=7;x++) for(let z=-1;z<=1;z++) shipPut(x,0,z, 0x8e3b2f);
for(let x=-8;x<=8;x++) for(let z=-2;z<=2;z++){
  if(Math.abs(x)===8 && Math.abs(z)===2) continue;
  shipPut(x,1,z, 0x4a3220);
}
const footprint = (x,z)=>{
  if(x===8 && Math.abs(z)===2) return false;
  if(x===9 && Math.abs(z)>=1) return false;
  return true;
};
for(let x=-9;x<=9;x++) for(let z=-2;z<=2;z++){
  if(!footprint(x,z)) continue;
  const interior = x>=-8 && x<=7 && z>=-1 && z<=1;
  shipPut(x,2,z, interior ? 0xc99a58 : 0x3c2a1a);
}
for(let x=-9;x<=9;x++) for(let z=-2;z<=2;z++){
  if(!footprint(x,z)) continue;
  if(x<=-6) continue; /* stern castle area */
  const interior = x>=-8 && x<=7 && z>=-1 && z<=1;
  if(interior) continue;
  shipPut(x,3,z, 0x332417);
}

/* stern castle */
for(let x=-9;x<=-6;x++) for(let z=-2;z<=2;z++) shipPut(x,3,z, 0xc99a58, 0.04);
for(let x=-9;x<=-6;x++) for(let z=-2;z<=2;z++){
  if(!(x===-9 || z===-2 || z===2)) continue;
  shipPut(x,4,z, 0x332417);
}
shipPut(-9,5,0, 0xffd75e, 0); /* stern lantern */

/* bowsprit */
for(let x=10;x<=12;x++) shipPut(x,4,0, 0x6b4a26);
shipPut(13,4,0, 0x54371c);

/* masts */
const mast = (x,top)=>{ for(let y=3;y<=top;y++) shipPut(x,y,0, 0x6b4a26); };
mast(-1,16); mast(4,13); mast(-5,8);

/* yards & billowing square sails */
const yard = (x,y,L)=>{ for(let z=-L-1;z<=L+1;z++) shipPut(x,y,z, 0x54371c, 0.04); };
function sail(x, yardY, L, rows, stripe){
  for(let r=1;r<=rows;r++){
    const y = yardY - r;
    for(let z=-L;z<=L;z++){
      if(Math.abs(z)===L && r===rows) continue;
      const off = Math.round(Math.cos((z/L)*Math.PI/2));
      const c = (stripe && r===rows) ? 0xc94f3f : (Math.random()<0.5 ? 0xf3efe2 : 0xe7e1cf);
      shipPut(x+off, y, z, c, 0.02);
    }
  }
}
yard(-1,9,3);  sail(-1,9,3,3,true);
yard(-1,13,2); sail(-1,13,2,3,false);
yard(4,8,3);   sail(4,8,3,3,false);
yard(4,12,2);  sail(4,12,2,2,false);
yard(-5,6,2);  sail(-5,6,2,2,false);

/* rigging */
addLine(SHIP, 4,13,0, 13,4,0, 0x2b2119);
addLine(SHIP, -1,16,0, -9,6,0, 0x2b2119);
addLine(SHIP, -5,8,0, -9,5,0, 0x2b2119);

/* flags */
shipPut(0,17,0, 0xd23c3c, 0.03); shipPut(1,17,0, 0xd23c3c, 0.03);
shipPut(5,13,0, 0xd23c3c, 0.03);
shipPut(-4,8,0, 0xd23c3c, 0.03);

/* deck props */
for(let x=1;x<=2;x++) for(let z=-1;z<=1;z++) shipPut(x,3,z, 0x8a5a2b, 0.04);
shipPut(6,3,0, 0x7a5230, 0.04);
shipPut(7,3,-1, 0x7a5230, 0.04);
shipPut(-3,3,1, 0xb9854c, 0.04);
shipPut(-4,3,-1, 0xa97843, 0.04);

const shipGroup = new THREE.Group();
shipGroup.add(buildMesh(SHIP, lam()));
const shipRig = new THREE.Group();
shipRig.position.set(12, 0.6, 3);
shipRig.rotation.y = -Math.PI/2;
shipRig.add(shipGroup);
scene.add(shipRig);

/* ================= sun, clouds, gulls ================= */
const sunCells = [];
for(let dx=-2;dx<=2;dx++) for(let dy=-2;dy<=2;dy++) for(let dz=-2;dz<=2;dz++)
  if(dx*dx+dy*dy+dz*dz <= 5) sunCells.push({x:dx,y:dy,z:dz,c:0xffd95e});
const sunMesh = buildMesh(sunCells, new THREE.MeshBasicMaterial({fog:false}), false, false);
sunMesh.position.set(28,34,16);
sunMesh.scale.setScalar(1.7);
scene.add(sunMesh);

const clouds = [];
for(const [cx,cy,cz] of [[-30,25,-18],[8,28,-26],[30,24,6],[-8,27,18],[22,30,-4]]){
  const cells = [], seen = new Set();
  let x=0, z=0;
  const n = 10 + ((Math.random()*8)|0);
  for(let i=0;i<n;i++){
    const y = (i>2 && Math.random()<0.35) ? 1 : 0;
    const key = x+','+y+','+z;
    if(!seen.has(key)){
      seen.add(key);
      cells.push({x,y,z, c: Math.random()<0.7 ? 0xffffff : 0xeef3f8});
    }
    x = Math.max(-4, Math.min(4, x + (((Math.random()*3)|0) - 1)));
    z = Math.max(-2, Math.min(2, z + (((Math.random()*3)|0) - 1)));
  }
  const g = new THREE.Group();
  g.add(buildMesh(cells, lam(), true, false));
  g.position.set(cx,cy,cz);
  scene.add(g);
  clouds.push({ g, speed: 0.4 + Math.random()*0.7 });
}

const birds = [];
const birdBodyMat = new THREE.MeshLambertMaterial({ color:0xffffff });
const birdWingMat = new THREE.MeshLambertMaterial({ color:0x8f98a3 });
for(let i=0;i<3;i++){
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.5,0.4,1.1), birdBodyMat);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.3,0.3,0.3), birdBodyMat);
  head.position.set(0,0.28,0.62);
  const wl = new THREE.Mesh(new THREE.BoxGeometry(1.3,0.12,0.5), birdWingMat);
  wl.position.set(-0.9,0.15,0);
  const wr = wl.clone(); wr.position.x = 0.9;
  body.castShadow = head.castShadow = wl.castShadow = wr.castShadow = true;
  g.add(body, head, wl, wr);
  scene.add(g);
  birds.push({ g, wl, wr, r: 9+i*2.5, sp: 0.25+i*0.09, ph: i*2.1, cy: 15+i*1.6, a: Math.random()*6.28 });
}

/* ================= animation ================= */
const clock = new THREE.Clock();
const dummy = new THREE.Object3D();
let t = 0;

function animate(){
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  t += dt;

  /* waves */
  for(let i=0;i<waterCells.length;i++){
    const p = waterCells[i];
    dummy.position.set(
      p.x,
      Math.sin(t*1.25 + p.x*0.5 + p.z*0.32)*0.09 +
      Math.sin(t*0.8  + p.x*0.21 - p.z*0.43)*0.07,
      p.z
    );
    dummy.updateMatrix();
    waterMesh.setMatrixAt(i, dummy.matrix);
  }
  waterMesh.instanceMatrix.needsUpdate = true;

  /* ship bobbing at her moorings */
  shipGroup.position.y = Math.sin(t*0.9)*0.07;
  shipGroup.rotation.x = Math.sin(t*0.7)*0.018;
  shipGroup.rotation.z = Math.sin(t*0.55 + 1.2)*0.014;

  /* clouds drift */
  for(const c of clouds){
    c.g.position.x += c.speed*dt;
    if(c.g.position.x > 55) c.g.position.x = -55;
  }

  /* gulls circle */
  for(const b of birds){
    b.a += dt*b.sp;
    b.g.position.set(Math.cos(b.a)*b.r, b.cy + Math.sin(t*1.7+b.ph)*0.8, 6 + Math.sin(b.a)*b.r);
    b.g.rotation.y = -b.a;
    const flap = Math.sin(t*9 + b.ph)*0.22;
    b.wl.position.y = 0.15 + flap;
    b.wr.position.y = 0.15 + flap;
  }

  controls.update();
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

**What you get:** a three-masted square-rigger moored alongside a stone quay — ropes to the bitts, a gangway, a dock crane lowering a crate toward her deck — with warehouses, a cottage, a striped lighthouse, crates and barrels, a rowboat, buoys, and waterline foam. The water ripples, the ship rolls gently at anchor, clouds drift (casting shadows), and gulls circle overhead.

**Controls:** left-drag to orbit, scroll to zoom, right-drag to pan (OrbitControls with damping).

**Notes:**
- Everything renders from ~14k voxels packed into a handful of `InstancedMesh` draw calls, so it's smooth even on modest hardware.
- The only external dependency is Three.js r160 via jsDelivr (hence the internet requirement on load); no build step, no other files.