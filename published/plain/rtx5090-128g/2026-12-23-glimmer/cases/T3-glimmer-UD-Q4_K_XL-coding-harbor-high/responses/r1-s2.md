```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Playfair+Display:wght@700;800&display=swap" rel="stylesheet">
<style>
  *{box-sizing:border-box}
  html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#87c8ec;font-family:'Inter',system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
  #scene{position:fixed;inset:0}
  #scene canvas{display:block}
  .panel{
    background:rgba(255,255,255,.9);
    backdrop-filter:blur(14px);
    -webkit-backdrop-filter:blur(14px);
    border:1px solid rgba(255,255,255,.7);
    box-shadow:0 12px 32px rgba(10,40,70,.18);
    border-radius:18px;
    color:#14324d;
  }
  .title-card{position:fixed;top:20px;left:20px;max-width:370px;padding:20px 22px;z-index:10}
  .eyebrow{margin:0 0 8px;color:#e67e22;font-weight:800;letter-spacing:.18em;font-size:11px}
  h1{font-family:'Playfair Display',Georgia,serif;font-size:clamp(30px,4vw,44px);line-height:1.03;margin:0 0 10px}
  .sub{margin:0;color:#35536d;font-size:15px;line-height:1.55}
  .chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:14px}
  .chips span{background:#eef5fb;border:1px solid #d7e7f2;padding:6px 10px;border-radius:999px;font-size:12px;font-weight:600}
  .stats{position:fixed;top:20px;right:20px;padding:14px 16px;display:flex;flex-direction:column;gap:5px;font-size:13px;color:#23405c;z-index:10}
  .stats strong{font-size:14px}
  .controls{
    position:fixed;left:50%;bottom:20px;transform:translateX(-50%);
    display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;
    padding:10px;z-index:10;max-width:calc(100vw - 32px);
  }
  .controls button{
    border:1px solid #cfe2f0;background:#eef5fb;color:#123b5c;
    padding:10px 14px;border-radius:999px;font:600 14px 'Inter',sans-serif;
    cursor:pointer;transition:all .18s ease;white-space:nowrap;
  }
  .controls button:hover{background:#dff0ff;transform:translateY(-1px)}
  .controls button.active{background:#123b5c;color:#fff;border-color:#123b5c}
  .divider{width:1px;height:24px;background:#cbdbe8}
  .hint{
    position:fixed;left:20px;bottom:22px;color:#fff;z-index:9;
    background:rgba(10,35,60,.55);padding:9px 13px;border-radius:999px;
    font-size:13px;backdrop-filter:blur(8px);
  }
  .loader{position:fixed;inset:0;display:grid;place-items:center;background:#87c8ec;z-index:30;transition:opacity .55s ease}
  .loader.hide{opacity:0;pointer-events:none}
  .loader-box{background:rgba(255,255,255,.92);padding:20px 26px;border-radius:16px;display:flex;gap:12px;align-items:center;font-weight:700;color:#123b5c;box-shadow:0 12px 30px rgba(0,0,0,.15)}
  .loader-box span{font-size:40px;animation:bob 1s ease-in-out infinite}
  @keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
  @media(max-width:720px){
    .stats,.hint{display:none}
    .title-card{max-width:calc(100vw - 32px);padding:16px}
    .controls{bottom:12px}
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>

<div id="scene"></div>

<div class="loader" id="loader">
  <div class="loader-box"><span>⛵</span><span>Building voxel harbor…</span></div>
</div>

<header class="panel title-card">
  <p class="eyebrow">VOXEL WORLD • 3D</p>
  <h1>A Sailing Ship Calling at a Harbor</h1>
  <p class="sub">The <strong>SS Glimmer</strong> sails into Port Glimmer. Drag to orbit around her masts, sails and the lighthouse.</p>
  <div class="chips"><span>⛵ 3 masts</span><span>🗼 Lighthouse</span><span>🏠 Seaside town</span><span>🌊 Animated waves</span></div>
</header>

<aside class="panel stats">
  <strong>📍 Port Glimmer</strong>
  <span>Tide: rising &nbsp;•&nbsp; Wind: NW</span>
  <span>Ship: <b>SS Glimmer</b> — arriving</span>
</aside>

<div class="hint">🖱️ Drag to orbit &nbsp;•&nbsp; Scroll to zoom &nbsp;•&nbsp; Right-drag to pan</div>

<nav class="panel controls">
  <button data-view="harbor" class="active">🏠 Harbor</button>
  <button data-view="ship">⛵ Ship</button>
  <button data-view="lighthouse">🗼 Lighthouse</button>
  <button data-view="town">🏘️ Town</button>
  <span class="divider"></span>
  <button id="autoBtn" class="active">🔄 Auto-rotate</button>
  <button id="modeBtn">🌅 Sunset</button>
  <button id="pauseBtn">⏸ Pause</button>
</nav>

<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ---------- Renderer / Scene / Camera ---------- */
const container = document.getElementById('scene');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87c8ec);
scene.fog = new THREE.Fog(0x87c8ec, 65, 130);

const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.1, 300);
camera.position.set(26, 16, 28);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, -2);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.65;
controls.minDistance = 8;
controls.maxDistance = 85;
controls.maxPolarAngle = Math.PI * 0.49;

/* ---------- Lights ---------- */
const hemi = new THREE.HemisphereLight(0xbfdfff, 0x7aa05a, 1.05);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2d5, 2.6);
sun.position.set(28, 36, 22);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -48; sun.shadow.camera.right = 48;
sun.shadow.camera.top = 48;   sun.shadow.camera.bottom = -48;
sun.shadow.camera.near = 1;   sun.shadow.camera.far = 130;
sun.shadow.bias = -0.0005;
scene.add(sun);
scene.add(sun.target);

const lighthouseLight = new THREE.PointLight(0xffd76a, 28, 32, 2);
lighthouseLight.position.set(23, 11, -4);
scene.add(lighthouseLight);

/* ---------- Palette & Voxel Builder ---------- */
const C = {
  grass:0x5da84c, grass2:0x54a046, dirt:0x8a6a48, sand:0xe6cf8f,
  rock:0x8d949c, rock2:0x767e88,
  wood:0x7a4e2a, woodLight:0xa9713d, woodDark:0x54331a, deck:0xcfa76d,
  hull:0x6e3f22, hullDark:0x4f2b16, cream:0xf3e7c8,
  sail:0xf7efd6, sailShade:0xe8d9b8, white:0xf4f4f0,
  red:0xc33c36, redDark:0x8e2a28, blue:0x2f6fb2, teal:0x2a9d8f,
  yellow:0xffc94d, gold:0xffb703, black:0x22252a,
  green:0x3e8e4f, green2:0x55a65f, orange:0xe67e22
};

function shadeColor(hex, f){
  const r = Math.min(255, Math.round(((hex>>16)&255)*f));
  const g = Math.min(255, Math.round(((hex>>8)&255)*f));
  const b = Math.min(255, Math.round((hex&255)*f));
  return (r<<16)|(g<<8)|b;
}

class VoxelBuilder {
  constructor(){ this.items = []; }
  add(x,y,z,color){ this.items.push([x,y,z,color]); return this; }
  box(x0,y0,z0,x1,y1,z1,color,checker=false,altColor=null){
    for(let y=y0;y<=y1;y++) for(let z=z0;z<=z1;z++) for(let x=x0;x<=x1;x++){
      let c = color;
      if(checker && altColor && ((x+y+z)%2===0)) c = altColor;
      this.add(x,y,z,c);
    }
    return this;
  }
  build(material=null){
    const geo = new THREE.BoxGeometry(0.96, 0.96, 0.96);
    const mat = material || new THREE.MeshLambertMaterial({ color: 0xffffff });
    const mesh = new THREE.InstancedMesh(geo, mat, this.items.length);
    const m = new THREE.Matrix4(), col = new THREE.Color();
    this.items.forEach((it,i)=>{
      m.makeTranslation(it[0], it[1], it[2]);
      mesh.setMatrixAt(i, m);
      mesh.setColorAt(i, col.setHex(it[3]));
    });
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.instanceMatrix.needsUpdate = true;
    if(mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    return mesh;
  }
}

/* ---------- Buildings & Trees ---------- */
function buildHouse(b, cx, cz, w, d, h, wall, roof){
  const x0 = cx - Math.floor(w/2), x1 = cx + Math.floor(w/2);
  const z0 = cz - Math.floor(d/2), z1 = cz + Math.floor(d/2);
  for(let y=1; y<=h; y++){
    for(let x=x0; x<=x1; x++){
      let c = wall;
      if(y===1 && x===cx) c = C.woodDark;
      else if(y===2 && (x===x0+1 || x===x1-1)) c = C.yellow;
      else if(y===h && x===cx) c = C.yellow;
      b.add(x, y, z1, c);      // front (faces water)
      b.add(x, y, z0, wall);   // back
    }
    for(let z=z0+1; z<=z1-1; z++){
      b.add(x0, y, z, wall);
      b.add(x1, y, z, wall);
    }
  }
  for(let layer=0; layer<5; layer++){
    const rx0=x0+layer, rx1=x1-layer, rz0=z0+layer, rz1=z1-layer;
    if(rx0>rx1 || rz0>rz1) break;
    b.box(rx0, h+1+layer, rz0, rx1, h+1+layer, rz1, roof, true, shadeColor(roof, 0.82));
  }
  b.add(x0+1, h+2, z0, C.redDark);
  b.add(x0+1, h+3, z0, C.redDark);
}

function buildTree(b, x, z){
  b.add(x,1,z,C.woodDark); b.add(x,2,z,C.woodDark);
  for(let dx=-1; dx<=1; dx++) for(let dz=-1; dz<=1; dz++)
    b.add(x+dx, 3, z+dz, ((dx+dz)%2===0) ? C.green : C.green2);
  [[0,0],[1,0],[-1,0],[0,1],[0,-1]].forEach(([dx,dz]) => b.add(x+dx, 4, z+dz, C.green2));
  b.add(x,5,z,C.green);
}

/* ---------- Static World ---------- */
function buildStaticWorld(){
  const b = new VoxelBuilder();

  // Land: grass top + dirt underside
  b.box(-36, 0, -30, 36, 0, -11, C.grass, true, C.grass2);
  b.box(-36, -1, -30, 36, -1, -10, C.dirt);
  // Sandy shore
  b.box(-36, 0, -10, 36, 0, -9, C.sand, true, 0xdfc67e);
  // Shore stones (not on the pier)
  for(let x=-34; x<=34; x+=4){
    if(Math.abs(x) > 2) b.add(x, 1, -9, C.rock);
  }

  // Houses
  buildHouse(b,-30,-16,5,4,3,0xf5d0c8,C.teal);
  buildHouse(b,-22,-16,5,4,3,C.white,C.red);
  buildHouse(b,-14,-17,6,4,3,0xffd9a0,C.blue);
  buildHouse(b, -6,-16,5,5,3,0xf9e6c8,C.teal);
  buildHouse(b,  2,-17,6,4,3,C.white,C.redDark);
  buildHouse(b, 10,-16,5,4,3,0xd9e6f2,C.orange);
  buildHouse(b, 18,-17,6,5,4,0xf3e7c8,C.blue);
  buildHouse(b,-18,-23,6,4,3,0xffffff,C.teal);
  buildHouse(b, 12,-23,6,4,3,0xffd9a0,C.red);
  buildHouse(b, 26,-22,5,4,3,0xf5d0c8,C.blue);

  // Trees
  [-26,-12].forEach(p=>buildTree(b,p[0],p[1]));
  buildTree(b,-12,-12); buildTree(b,-2,-13); buildTree(b,6,-12);
  buildTree(b,14,-12); buildTree(b,26,-12); buildTree(b,-33,-23);
  buildTree(b,30,-19); buildTree(b,-8,-23); buildTree(b,4,-23);

  // Shore lamps
  [-16,-8,8,16].forEach(x=>{
    b.add(x,1,-11,C.woodDark); b.add(x,2,-11,C.woodDark);
    b.add(x,3,-11,C.yellow);   b.add(x,4,-11,C.woodDark);
  });

  // Fence along shore
  for(let x=-22; x<=22; x+=3) if(Math.abs(x)>3) b.add(x,1,-10,C.woodLight);

  // Crates near houses
  b.add(-20,1,-13,C.wood); b.add(-19,1,-13,C.woodLight);
  b.add(12,1,-13,C.woodDark); b.add(4,1,-13,C.wood);

  // Pier / dock
  b.box(-2, 1, -11, 2, 1, 9, C.woodLight, true, C.wood);
  for(let z=-10; z<=8; z+=4){ b.add(-2,0,z,C.woodDark); b.add(2,0,z,C.woodDark); }
  for(let z=-10; z<=9; z+=3){ b.add(-2,2,z,C.woodDark); b.add(2,2,z,C.woodDark); }
  b.add(-1,2,0,C.wood); b.add(1,2,0,C.woodLight); b.add(0,2,3,C.woodDark);
  b.add(-1,2,6,C.wood); b.add(1,2,6,C.woodLight);
  b.add(-2,3,-10,C.yellow); b.add(2,3,8,C.yellow);   // lanterns on posts
  b.add(0,2,9,C.woodDark); b.add(0,3,9,C.yellow);   // end lantern
  b.add(-1,2,9,C.woodDark); b.add(1,2,9,C.woodDark); // sign posts

  // Lighthouse island
  b.box(21,0,-6,25,0,-2, C.rock, true, C.rock2);
  b.add(22,1,-6,C.rock2); b.add(24,1,-2,C.rock); b.add(21,1,-3,C.rock2); b.add(25,1,-4,C.rock);
  for(let y=1; y<=2; y++) b.box(22,y,-5,24,y,-3, y%2 ? C.white : C.red);
  for(let y=3; y<=6; y++){
    const col = y%2 ? C.white : C.red;
    b.add(23,y,-4,col); b.add(22,y,-4,col); b.add(24,y,-4,col);
    b.add(23,y,-5,col); b.add(23,y,-3,col);
  }
  b.box(22,7,-5,23,7,-4,C.white);
  b.box(22,8,-5,23,8,-4,C.red);
  b.box(22,9,-5,24,9,-3,C.woodDark);
  b.box(22,10,-5,23,10,-4,C.yellow);
  b.add(23,11,-4,C.red); b.add(22,11,-4,C.red); b.add(24,11,-4,C.red);
  b.add(23,11,-5,C.red); b.add(23,11,-3,C.red);
  b.add(23,12,-4,C.redDark);
  b.add(23,1,-2,C.woodDark); b.add(22,1,-2,C.yellow);

  // Breakwaters
  for(let z=-5; z<=15; z++){
    if((z+27)%2===0) b.add(27,0,z,C.rock);
    if(z%3===0){ b.add(27,1,z,C.rock2); b.add(28,0,z,C.rock); }
    if((z+28)%2===0) b.add(-27,0,z,C.rock2);
    if(z%4===0) b.add(-28,0,z,C.rock);
  }

  // Buoys
  [[15,-6],[-12,6],[18,12]].forEach(([x,z])=>{ b.add(x,0,z,C.red); b.add(x,1,z,C.yellow); });

  return b.build();
}
scene.add(buildStaticWorld());

/* ---------- Water ---------- */
const waterMat = new THREE.MeshLambertMaterial({ color: 0x1f7fb8 });
const water = new THREE.Mesh(new THREE.PlaneGeometry(95, 65), waterMat);
water.rotation.x = -Math.PI/2;
water.position.set(0, -0.25, 6);
water.receiveShadow = true;
scene.add(water);

/* ---------- Ship ---------- */
let shipGroup, flagCloth;

function buildShip(){
  const b = new VoxelBuilder();
  const masts = [ {z:-6, top:12}, {z:0, top:14}, {z:7, top:10} ];

  // Hull
  for(let z=-9; z<=9; z++){
    let half;
    if(z<=-8) half=0;
    else if(z<=-6) half=1;
    else if(z<=6) half=2;
    else half=1;
    for(let x=-half; x<=half; x++){
      const side = (half>0 && (x===-half || x===half));
      b.add(x,0,z,C.hullDark);
      b.add(x,1,z, side ? C.cream : C.hull);
      b.add(x,2,z, side ? C.hull : C.deck);
    }
  }

  // Sails (thin voxel planes in the Y-Z plane; mast columns are skipped)
  function sail(z0,z1,y0,y1){
    for(let y=y0; y<=y1; y++){
      let a=z0, c=z1;
      if(y===y0){ a++; c--; }
      if(y===y1){ a++; c--; }
      for(let z=a; z<=c; z++){
        if(masts.some(m=>m.z===z)) continue;
        b.add(0,y,z, ((z+y)%2===0) ? C.sailShade : C.sail);
      }
    }
  }
  sail(-3,3,6,11);    // main
  sail(-8,-4,5,10);   // fore
  sail(5,8,5,9);      // mizzen
  sail(-2,2,12,13);   // main top
  sail(-7,-5,11,12);  // fore top

  // Masts + side crow's-nest platforms
  masts.forEach(m=>{
    for(let y=3; y<=m.top; y++) b.add(0,y,m.z,C.woodLight);
  });
  b.add(-1,9,0,C.woodDark); b.add(1,9,0,C.woodDark);
  b.add(-1,8,-6,C.woodDark); b.add(1,8,-6,C.woodDark);

  // Bow figurehead & stern cabin
  b.add(0,2,-10,C.hull); b.add(0,3,-10,C.gold); b.add(0,4,-10,C.gold);
  b.box(-1,3,6,1,4,9,C.cream);
  b.box(-1,5,6,1,5,9,C.redDark);
  b.add(0,3,10,C.woodDark); b.add(0,4,10,C.yellow);

  // Deck details
  b.add(-1,3,-4,C.wood); b.add(1,3,-4,C.woodLight);
  b.add(2,3,-2,C.woodDark); b.add(-2,3,3,C.woodDark);
  [-3,-1,1,3].forEach(z=>{ b.add(2,3,z,C.black); b.add(-2,3,z,C.black); });
  b.add(-2,3,-5,C.woodDark); b.add(2,3,-5,C.woodDark);
  b.add(-2,3,5,C.woodDark);  b.add(2,3,5,C.woodDark);

  const mesh = b.build();
  const group = new THREE.Group();
  group.add(mesh);

  // Rigging
  const pts = [];
  const line = (x1,y1,z1,x2,y2,z2)=>pts.push(x1,y1,z1,x2,y2,z2);
  line(0,14,0, 0,4,-10); line(0,14,0, 0,5,10);
  line(0,12,-6, 0,4,-10); line(0,12,-6, 0,3,6);
  line(0,10,7, 0,3,-6);
  masts.forEach(m=>{
    line(0,m.top,m.z, -2,3,m.z-2);
    line(0,m.top,m.z,  2,3,m.z-2);
    line(0,m.top,m.z, -2,3,m.z+2);
    line(0,m.top,m.z,  2,3,m.z+2);
  });
  const rigGeo = new THREE.BufferGeometry();
  rigGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts), 3));
  group.add(new THREE.LineSegments(rigGeo,
    new THREE.LineBasicMaterial({ color:0x25282c, transparent:true, opacity:0.65 })));

  // Waving flag
  flagCloth = new THREE.Group();
  flagCloth.position.set(0,14,0);
  const flag = new THREE.Mesh(new THREE.BoxGeometry(1.9,0.7,0.07),
    new THREE.MeshLambertMaterial({ color: C.red }));
  flag.position.set(1.0,0,0); flag.castShadow = true;
  const stripe = new THREE.Mesh(new THREE.BoxGeometry(1.9,0.22,0.09),
    new THREE.MeshLambertMaterial({ color: C.white }));
  stripe.position.copy(flag.position);
  flagCloth.add(flag); flagCloth.add(stripe);
  group.add(flagCloth);

  group.position.set(9, 0.35, 5);
  group.rotation.y = 0.5;
  return group;
}
shipGroup = buildShip();
scene.add(shipGroup);

/* ---------- Rowboat ---------- */
function buildRowboat(){
  const b = new VoxelBuilder();
  b.box(-1,0,-2,1,0,2,C.hullDark);
  b.add(-1,1,-2,C.hull); b.add(1,1,-2,C.hull);
  b.add(-1,1,2,C.hull);  b.add(1,1,2,C.hull);
  b.add(0,1,-2,C.hull);  b.add(0,1,2,C.hull);
  b.add(0,1,0,C.blue); b.add(0,2,0,0xffcc99);
  b.add(1,1,-1,C.woodLight);
  return b.build();
}
const rowboatGroup = new THREE.Group();
rowboatGroup.add(buildRowboat());
rowboatGroup.position.set(-6, 0.15, 11);
rowboatGroup.rotation.y = 0.8;
scene.add(rowboatGroup);

/* ---------- Harbor sign ---------- */
function makeSign(){
  const canvas = document.createElement('canvas');
  canvas.width = 512; canvas.height = 128;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#7a4e2a'; ctx.fillRect(0,0,512,128);
  ctx.strokeStyle = '#e8c47a'; ctx.lineWidth = 8; ctx.strokeRect(8,8,496,112);
  ctx.fillStyle = '#fff3d6'; ctx.textAlign = 'center';
  ctx.font = 'bold 52px Georgia, serif';
  ctx.fillText('⚓ PORT GLIMMER', 256, 58);
  ctx.font = 'bold 28px Georgia, serif';
  ctx.fillStyle = '#ffd27a';
  ctx.fillText('HARBOR  •  EST. 1892', 256, 100);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 0.9),
    new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide }));
  mesh.position.set(0, 2.9, 9.55);
  mesh.castShadow = true;
  return mesh;
}
scene.add(makeSign());

/* ---------- Lighthouse beam ---------- */
const beamGroup = new THREE.Group();
beamGroup.position.set(23, 10.5, -4);
const beamGeo = new THREE.ConeGeometry(2.4, 15, 20, 1, true);
beamGeo.rotateZ(Math.PI/2);
const beam = new THREE.Mesh(beamGeo, new THREE.MeshBasicMaterial({
  color: 0xffe98a, transparent:true, opacity:0.22,
  blending: THREE.AdditiveBlending, depthWrite:false, side: THREE.DoubleSide
}));
beam.position.set(7.5, 0, 0);
beamGroup.add(beam);
const glow = new THREE.Mesh(new THREE.SphereGeometry(0.6, 12, 12),
  new THREE.MeshBasicMaterial({ color: 0xffe98a }));
beamGroup.add(glow);
scene.add(beamGroup);

/* ---------- Clouds ---------- */
function makeCloud(){
  const b = new VoxelBuilder();
  b.box(-2,0,-1,2,0,1,C.white);
  b.box(-1,1,-1,1,1,0,C.white);
  b.box(0,1,1,1,1,1,C.white);
  b.add(0,2,0,C.white);
  const mesh = b.build(new THREE.MeshLambertMaterial({
    color:0xffffff, transparent:true, opacity:0.95 }));
  mesh.castShadow = false; mesh.receiveShadow = false;
  return mesh;
}
const clouds = [];
[[-20,16,-20,1],[10,18,-25,1.35],[25,15,10,1.1],[-5,19,18,1.25]].forEach(([x,y,z,s])=>{
  const c = makeCloud(); c.position.set(x,y,z); c.scale.setScalar(s);
  scene.add(c); clouds.push(c);
});

/* ---------- Seagulls ---------- */
function makeGull(){
  const g = new THREE.Group();
  const mat = new THREE.MeshLambertMaterial({ color: 0xffffff });
  g.add(new THREE.Mesh(new THREE.BoxGeometry(0.5,0.18,0.35), mat));
  const rGeo = new THREE.BoxGeometry(1.1,0.08,0.35); rGeo.translate(0.55,0,0);
  const lGeo = new THREE.BoxGeometry(1.1,0.08,0.35); lGeo.translate(-0.55,0,0);
  const rightWing = new THREE.Mesh(rGeo, mat);
  const leftWing  = new THREE.Mesh(lGeo, mat);
  g.add(rightWing); g.add(leftWing);
  return g;
}
const gulls = [];
for(let i=0;i<5;i++){
  const g = makeGull();
  g.userData = {
    rightWing:g.children[1], leftWing:g.children[2],
    cx: i%2 ? 12 : -4, cz: i%2 ? 0 : -6,
    r: 8 + i*1.6, h: 10 + i*0.8,
    speed: 0.22 + i*0.04, angle: i*1.3, phase: i*1.7
  };
  scene.add(g); gulls.push(g);
}

/* ---------- Animated waves ---------- */
const waveData = [];
const waveMesh = new THREE.InstancedMesh(
  new THREE.BoxGeometry(1, 0.18, 1),
  new THREE.MeshLambertMaterial({ color: 0xcfeeff, transparent:true, opacity:0.85 }),
  90
);
waveMesh.castShadow = false; waveMesh.receiveShadow = false;
for(let i=0;i<90;i++){
  waveData.push({
    x: -34 + Math.random()*68,
    z: -8 + Math.random()*32,
    scale: 1.1 + Math.random()*1.3,
    phase: Math.random()*Math.PI*2,
    rot: Math.random()*Math.PI
  });
}
scene.add(waveMesh);
const dummy = new THREE.Object3D();

/* ---------- UI ---------- */
let camTween = null, paused = false, isSunset = false;

function flyTo(px,py,pz, tx,ty,tz){
  camTween = {
    t0: performance.now(), dur: 1300,
    fromPos: camera.position.clone(), toPos: new THREE.Vector3(px,py,pz),
    fromTgt: controls.target.clone(), toTgt: new THREE.Vector3(tx,ty,tz)
  };
}
renderer.domElement.addEventListener('pointerdown', ()=> camTween = null);

const views = {
  harbor:     [26,16,28,  0,3,-2],
  ship:       [16,7,15,   9,6,5],
  lighthouse: [33,10,7,  23,7,-4],
  town:       [-4,9,3,   -8,4,-17]
};
document.querySelectorAll('[data-view]').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    document.querySelectorAll('[data-view]').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    flyTo(...views[btn.dataset.view]);
  });
});

const autoBtn = document.getElementById('autoBtn');
autoBtn.addEventListener('click', ()=>{
  controls.autoRotate = !controls.autoRotate;
  autoBtn.classList.toggle('active', controls.autoRotate);
});

const modeBtn = document.getElementById('modeBtn');
function setSunset(on){
  isSunset = on;
  if(on){
    scene.background.set(0xff8c4a); scene.fog.color.set(0xff8c4a);
    hemi.color.set(0xffd0a0); hemi.groundColor.set(0x6b4a3a); hemi.intensity = 0.75;
    sun.color.set(0xff7a2e); sun.intensity = 2.0; sun.position.set(-32,13,-18);
    waterMat.color.set(0x7a5f8a);
  } else {
    scene.background.set(0x87c8ec); scene.fog.color.set(0x87c8ec);
    hemi.color.set(0xbfdfff); hemi.groundColor.set(0x7aa05a); hemi.intensity = 1.05;
    sun.color.set(0xfff2d5); sun.intensity = 2.6; sun.position.set(28,36,22);
    waterMat.color.set(0x1f7fb8);
  }
  modeBtn.textContent = on ? '☀️ Day' : '🌅 Sunset';
  modeBtn.classList.toggle('active', on);
}
modeBtn.addEventListener('click', ()=> setSunset(!isSunset));

const pauseBtn = document.getElementById('pauseBtn');
pauseBtn.addEventListener('click', ()=>{
  paused = !paused;
  pauseBtn.textContent = paused ? '▶ Play' : '⏸ Pause';
  pauseBtn.classList.toggle('active', paused);
});

/* ---------- Animation ---------- */
const clock = new THREE.Clock();
const loader = document.getElementById('loader');
let loaderHidden = false;

function animate(){
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;

  if(!paused){
    // Ship bobbing
    shipGroup.position.y = 0.35 + Math.sin(t*0.9)*0.18;
    shipGroup.rotation.z = Math.sin(t*0.7)*0.022;
    shipGroup.rotation.x = Math.sin(t*0.55+1.2)*0.016;
    shipGroup.rotation.y = 0.5 + Math.sin(t*0.35)*0.012;
    flagCloth.rotation.y = Math.sin(t*4.2)*0.35;
    flagCloth.rotation.z = Math.sin(t*3.1)*0.08;

    // Rowboat
    rowboatGroup.position.y = 0.15 + Math.sin(t*1.4+1)*0.12;
    rowboatGroup.rotation.z = Math.sin(t*1.7)*0.08;
    rowboatGroup.rotation.x = Math.sin(t*1.2+0.5)*0.06;

    // Lighthouse beam
    beamGroup.rotation.y += dt * 0.9;
    lighthouseLight.intensity = 28 + Math.sin(t*3)*8;

    // Clouds drift
    clouds.forEach(c=>{ c.position.x += dt*0.7; if(c.position.x > 46) c.position.x = -46; });

    // Gulls
    gulls.forEach(g=>{
      const u = g.userData;
      u.angle += dt * u.speed;
      g.position.set(
        u.cx + Math.cos(u.angle)*u.r,
        u.h + Math.sin(t*1.3 + u.phase)*0.6,
        u.cz + Math.sin(u.angle)*u.r
      );
      g.rotation.y = -u.angle;
      const flap = Math.sin(t*8 + u.phase)*0.55;
      u.rightWing.rotation.z = flap;
      u.leftWing.rotation.z = -flap;
    });

    // Waves
    waveData.forEach((w,i)=>{
      dummy.position.set(w.x, -0.12 + Math.sin(t*1.6 + w.phase)*0.13, w.z);
      dummy.rotation.set(0, w.rot + Math.sin(t*0.5 + w.phase)*0.2, 0);
      dummy.scale.setScalar(w.scale);
      dummy.updateMatrix();
      waveMesh.setMatrixAt(i, dummy.matrix);
    });
    waveMesh.instanceMatrix.needsUpdate = true;
  }

  if(camTween){
    const k = Math.min(1, (performance.now() - camTween.t0) / camTween.dur);
    const e = k < 0.5 ? 4*k*k*k : 1 - Math.pow(-2*k + 2, 3)/2;
    camera.position.lerpVectors(camTween.fromPos, camTween.toPos, e);
    controls.target.lerpVectors(camTween.fromTgt, camTween.toTgt, e);
    if(k >= 1) camTween = null;
  }

  controls.update();
  renderer.render(scene, camera);

  if(!loaderHidden){
    loaderHidden = true;
    loader.classList.add('hide');
    setTimeout(()=>loader.remove(), 700);
  }
}
animate();

addEventListener('resize', ()=>{
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```