Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome — it renders instantly, auto-orbits until you grab it, and supports mouse orbit / zoom / pan. (It loads Three.js from a CDN, so it needs an internet connection.)

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>A Sailing Ship Calling at a Harbor — Voxel Scene</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#9fd7ee}
  canvas{display:block;touch-action:none}
  #hud{position:fixed;top:14px;left:16px;z-index:2;pointer-events:none;
       color:#fff;font-family:'Segoe UI',system-ui,sans-serif;
       background:rgba(8,28,44,.45);padding:12px 16px;border-radius:12px;
       text-shadow:0 1px 2px rgba(0,0,0,.4)}
  #hud h1{margin:0 0 4px;font-size:17px;font-weight:600;letter-spacing:.3px}
  #hud p{margin:0;font-size:12.5px;opacity:.85}
</style>
</head>
<body>
<div id="hud">
  <h1>⛵ A Sailing Ship Calling at a Harbor</h1>
  <p>drag to orbit &nbsp;·&nbsp; scroll to zoom &nbsp;·&nbsp; right‑drag to pan</p>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
/* ================= scene basics ================= */
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd7ee);
scene.fog = new THREE.Fog(0x9fd7ee, 75, 200);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, .1, 600);

const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xcfeaff, 0x74a050, .8));
const sun = new THREE.DirectionalLight(0xfff1d6, 1.15);
sun.position.set(48, 78, 30);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
const sc = sun.shadow.camera;
sc.left=-62; sc.right=62; sc.top=62; sc.bottom=-62; sc.near=1; sc.far=260;
sc.updateProjectionMatrix();
sun.shadow.bias = -0.0004;
scene.add(sun);
const fill = new THREE.DirectionalLight(0x9fc8e8, .3);
fill.position.set(-40, 30, -50);
scene.add(fill);

/* ================= voxel helpers ================= */
const _cache = {};
function M(color, opacity){
  const key = 'M'+color+'_'+(opacity ?? 1);
  if(!_cache[key]) _cache[key] = new THREE.MeshLambertMaterial(
    {color, transparent:(opacity ?? 1)<1, opacity:opacity ?? 1});
  return _cache[key];
}
function B(color){
  const key = 'B'+color;
  if(!_cache[key]) _cache[key] = new THREE.MeshBasicMaterial({color});
  return _cache[key];
}
const _v = (x,y,z)=>new THREE.Vector3(x,y,z);
const _qi = new THREE.Quaternion();

class Vox{
  constructor(){ this.bins = new Map(); }
  _put(mtl, m){ let bin=this.bins.get(mtl); if(!bin){bin=[];this.bins.set(mtl,bin);} bin.push(m); }
  add(mtl, x,y,z, sx=1, sy=1, sz=1){
    this._put(mtl, new THREE.Matrix4().compose(_v(x,y,z), _qi.identity(), _v(sx,sy,sz)));
  }
  beam(mtl, ax,ay,az, bx,by,bz, t){           // thin stretched box between two points
    const a=_v(ax,ay,az), b=_v(bx,by,bz), d=b.clone().sub(a), len=d.length();
    this._put(mtl, new THREE.Matrix4().compose(
      a.clone().add(b).multiplyScalar(.5),
      new THREE.Quaternion().setFromUnitVectors(_v(0,1,0), d.normalize()),
      _v(t,t,len)));
  }
}
const BOX = new THREE.BoxGeometry(1,1,1);
function build(vox, parent){
  for(const [mtl, list] of vox.bins){
    const im = new THREE.InstancedMesh(BOX, mtl, list.length);
    for(let i=0;i<list.length;i++) im.setMatrixAt(i, list[i]);
    im.instanceMatrix.needsUpdate = true;
    im.castShadow = true; im.receiveShadow = true;
    im.frustumCulled = false;
    parent.add(im);
  }
}

/* ================= palette ================= */
const C = {
  grass:0x6fae4e, grass2:0x7ab85c, dirt:0x8a6238,
  cobble:0xb9bdc2, stone:0x8f979e, stoneD:0x767e85,
  water:0x2e7cd6, water2:0x3d8ce2, seabed:0x143a55,
  wood:0xc89a5c, woodD:0x8a5f36, woodDD:0x5f4126, deck:0xd7b071,
  hull:0x5a3a22, hullRed:0x9c3327, stripe:0xf2f0e6,
  sail:0xf3ecd9, sail2:0xe6dcc2, rope:0x6f5f45,
  brick:0xb3573e, roofRed:0x6e3b2c, roofGreen:0x3f7d4e, white:0xf4f2ea,
  yellow:0xd9a441, dark:0x2b2f36, glass:0x27313d, gold:0xd9a53a,
  lhRed:0xcf3b32, flag:0xcf3b32,
  rock:0x8b8f94, rock2:0x74787d
};

/* ================= static world ================= */
const world = new Vox();

// land (top layer + quay)
for(let x=-34;x<=34;x++) for(let z=-34;z<=5;z++){
  let c = C.grass;
  if(((x*7+z*13)%11)===0) c = C.grass2;
  if(z>=3) c = ((x+z)%2===0) ? C.cobble : C.stone;
  world.add(M(c), x, 1, z);
}
// quay wall + fill strip
for(let x=-34;x<=34;x++){
  world.add(M(C.stone),  x,  0, 5);
  world.add(M(C.stoneD), x, -1, 5);
  world.add(M(C.stone),  x,  0, 6);
}
// land edge skirts
for(let x=-34;x<=34;x++){
  world.add(M(C.dirt),   x, 0, -34);
  world.add(M(C.stoneD), x,-1, -34);
}
for(let z=-33;z<=5;z++){
  world.add(M(C.dirt),  -34, 0, z); world.add(M(C.stoneD), -34,-1, z);
  world.add(M(C.dirt),   34, 0, z); world.add(M(C.stoneD),  34,-1, z);
}
// seabed
world.add(M(C.seabed), 0, -3.5, 18, 84, 1, 56);
// quay bollards
for(let x=-30;x<=30;x+=8) world.add(M(C.dark), x, 1.85, 4.5, .4,.8,.4);

/* --- warehouse A (brick, stepped roof) --- */
for(let y=2;y<=6;y++) for(let x=-24;x<=-13;x++) for(let z=-10;z<=-1;z++)
  if(x===-24||x===-13||z===-10||z===-1) world.add(M(C.brick), x,y,z);
world.add(M(C.woodDD), -18, 2.9, -0.5, 2.2, 2.6, .35);          // door
for(const wx of [-22,-18,-14]) world.add(M(C.glass), wx, 5, -0.55, 1.5, 1.4, .3);
{ let x0=-24,x1=-13,z0=-10,z1=-1,y=7;
  while(x1-x0>=1 && z1-z0>=1){
    for(let x=x0;x<=x1;x++) for(let z=z0;z<=z1;z++) world.add(M(C.roofRed), x,y,z);
    x0++;x1--;z0++;z1--;y++;
  } }
world.add(M(C.brick), -16, 10, -8, 1.15, 5.6, 1.15);            // chimney
world.add(M(C.stoneD), -16, 13.1, -8, 1.4, .45, 1.4);

/* --- customs house (white, green stepped roof) --- */
for(let y=2;y<=5;y++) for(let x=-8;x<=-2;x++) for(let z=-6;z<=0;z++)
  if(x===-8||x===-2||z===-6||z===0) world.add(M(C.white), x,y,z);
world.add(M(C.roofGreen), -5, 2.9, 0.5, 1.8, 2.6, .35);         // door
world.add(M(C.glass), -7, 4, 0.5, 1.2, 1.2, .3);
world.add(M(C.glass), -3, 4, 0.5, 1.2, 1.2, .3);
{ let x0=-8,x1=-2,z0=-6,z1=0,y=6;
  while(x1-x0>=1 && z1-z0>=1){
    for(let x=x0;x<=x1;x++) for(let z=z0;z<=z1;z++) world.add(M(C.roofGreen), x,y,z);
    x0++;x1--;z0++;z1--;y++;
  } }
world.add(M(C.stoneD), -7, 9.3, -4, .9, 3.6, .9);               // chimney
world.add(M(C.stoneD), -7, 11.3, -4, 1.2, .4, 1.2);

/* --- yellow shed by the jetty --- */
for(let y=2;y<=4;y++) for(let x=10;x<=14;x++) for(let z=0;z<=3;z++)
  if(x===10||x===14||z===0||z===3) world.add(M(C.yellow), x,y,z);
world.add(M(C.woodDD), 12, 2.9, 3.5, 1.6, 2.6, .35);
world.add(M(C.woodD), 12, 4.95, 1.5, 6.4, .9, 4.8);

/* --- jetty / pier --- */
for(let z=6;z<=17;z++) for(let x=8;x<=15;x++)
  world.add(M(((x+z)%2===0)?C.wood:C.woodD), x, 1, z);
for(const z of [7,10,13,16]) for(const x of [8,11,14])
  world.add(M(C.woodDD), x, -1.25, z, .7, 4.5, .7);             // pilings
world.add(M(C.wood), 11, 2, 15);
world.add(M(C.wood), 12, 2, 15);
world.add(M(C.wood), 11.5, 2.93, 15, .85,.85,.85);
world.add(M(C.woodD), 13.5, 2.1, 14, .9, 1.2, .9);
world.add(M(C.woodD), 14.5, 2.05, 13, .85, 1.1, .85);
world.add(M(C.wood), 9, 2, 10, .9,.9,.9);
world.add(M(C.dark), 8, 1.85, 8.8, .45,.7,.45);                 // mooring bollards
world.add(M(C.dark), 8, 1.85, 14.8, .45,.7,.45);
world.add(M(C.dark), 9, 3.5, 7, .26, 4, .26);                   // lamp post
world.add(B(0xffd257), 9, 5.85, 7, .5,.5,.5);
world.add(M(C.dark), 9, 6.25, 7, .68,.18,.68);

/* --- dock crane, lowering a crate toward the ship --- */
world.add(M(C.woodDD), 13, 5, 9, .7, 7, .7);
world.beam(M(C.woodD), 13, 8, 9, 4.6, 10.4, 12.2, .28);
world.beam(M(C.woodD), 13, 7.6, 9, 16.2, 7.0, 6.4, .22);
world.add(M(C.stoneD), 16.4, 6.7, 6.3, .95,.95,.95);
world.beam(M(C.rope), 4.6, 10.4, 12.2, 4.6, 4.9, 12.25, .05);
world.add(M(C.wood), 4.6, 4.25, 12.25, 1.1, 1.1, 1.1);
world.beam(M(C.woodD), 8.4, 2.15, 12.4, 5.0, 2.6, 12.6, .3);    // gangway plank

/* --- cargo on the quay --- */
world.add(M(C.wood), -17, 2, 0.5);
world.add(M(C.woodD), -15.4, 2.05, 0.6, .9, 1.1, .9);
world.add(M(C.woodD), -14.2, 2.0, 0.2, .85, 1, .85);

/* --- breakwater + lighthouse --- */
for(let i=0;i<=1.0001;i+=.045){
  const x = 17+12*i + Math.sin(i*37)*.9;
  const z = 7.5+12*i + Math.cos(i*53)*.9;
  const s = .9 + ((i*13)%1)*.7;
  world.add(M(((i*7)%1<.5)?C.rock:C.rock2), x, -.2+((i*29)%1)*1.0, z, s*1.3, s, s*1.2);
}
const LHX = 30.5, LHZ = 21;
world.add(M(C.rock2), LHX, 0.4, LHZ, 3.4, 1.4, 3.2);
world.add(M(C.rock), LHX+1.6, 0.5, LHZ-1.2, 1.6, 1.2, 1.5);
world.add(M(C.rock), LHX-1.7, 0.55, LHZ+1.1, 1.5, 1.3, 1.4);
const bands = [[1.6,1.9,C.white],[2.6,1.75,C.white],[3.6,1.6,C.lhRed],[4.6,1.5,C.lhRed],
               [5.6,1.4,C.white],[6.6,1.3,C.white],[7.6,1.2,C.lhRed],[8.5,1.05,C.lhRed]];
for(const [y,s,c] of bands) world.add(M(c), LHX, y, LHZ, s, 1, s);
world.add(M(C.dark), LHX, 9.15, LHZ, 1.5, .35, 1.5);            // gallery
world.add(B(0xffd24a), LHX, 9.85, LHZ, .72, .95, .72);          // lamp
world.add(M(C.dark), LHX, 10.5, LHZ, .95, .3, .95);
world.add(M(0x8c2f26), LHX, 10.95, LHZ, 1.05, .55, 1.05);
world.add(M(0x8c2f26), LHX, 11.45, LHZ, .6, .5, .6);
world.add(M(0x8c2f26), LHX, 11.85, LHZ, .25, .45, .25);

/* --- little rowboat --- */
world.add(M(C.woodD), -13, 0.2, 9.8, 4.2, .5, 3.2);
for(let x=-15;x<=-11;x++) for(let z=8;z<=11;z++)
  if(x===-15||x===-11||z===8||z===11) world.add(M(C.wood), x, .85, z);
world.beam(M(C.rope), -13, 1.0, 8.3, -13, 1.6, 5.4, .05);

/* --- people --- */
function person(px,pz,shirt){
  world.add(M(0x33383f), px, 1.8,  pz, .38, .6,  .26);
  world.add(M(shirt),    px, 2.5,  pz, .46, .8,  .3);
  world.add(M(0xe8b98a), px, 3.05, pz, .3,  .32, .3);
}
person(0.5, 3.2, 0x3a6ea5);
person(6.5, 4.2, 0xb04a3a);
person(12.5, 11.5, 0x4a7d4e);

build(world, scene);

/* ================= the sailing ship ================= */
const ship = new THREE.Group();
ship.position.set(-4, 0, 13);
scene.add(ship);
const sv = new Vox();
const hullProf = x => { const t=Math.abs(x); return t<=7 ? 3 : (t===8 ? 2 : 1); };

for(let x=-9;x<=9;x++){
  const hw = hullProf(x);
  for(let z=-(hw-1); z<=hw-1; z++) sv.add(M(C.hullRed), x, -1, z);   // under hull
  for(let z=-hw; z<=hw; z++)       sv.add(M(C.hull),    x,  0, z);   // waterline
  for(let z=-hw; z<=hw; z++)       sv.add(M(Math.abs(z)===hw?C.stripe:C.deck), x, 1, z); // deck
  for(const s of [hw,-hw])         sv.add(M(C.hull),    x,  2, s);   // bulwarks
}
for(let z=-1;z<=1;z++) sv.add(M(C.hull), -9, 2, z);                  // transom
sv.add(M(C.hull), 9, 2, 0);
sv.add(M(C.hull), 9, 3, 0);                                          // raised stem
sv.add(M(C.gold), 9.35, 3.55, 0, .5,.5,.34);                         // figurehead
for(let x=-8;x<=-6;x++) for(let z=-2;z<=2;z++) sv.add(M(C.deck), x, 2, z); // quarterdeck
for(let x=-8;x<=-6;x++){ sv.add(M(C.woodD), x, 3, 2); sv.add(M(C.woodD), x, 3, -2); }
sv.add(M(C.woodD), -9, 3, 0);
sv.add(M(C.gold), -9.35, 2.6, 0, .3, .7, 1.1);
sv.add(B(0xffd257), -9.3, 3.6, 0, .35, .4, .35);                     // stern lantern
sv.add(M(C.woodDD), -9.6, .2, 0, .35, 2.6, 1.0);                     // rudder
sv.add(M(0x3d2a18), 0, -1.45, 0, 15, .5, .55);                       // keel
sv.beam(M(C.woodDD), 8.8, 2.4, 0, 13.8, 5.2, 0, .28);                // bowsprit

// masts
sv.add(M(C.woodD), -2, 8.2, 0, .55, 14.4, .55);
sv.add(M(C.woodD), -2, 13.4, 0, 1.5, .5, 1.5);
sv.add(M(C.woodDD), -2, 13.95, 0, 1.15, .75, 1.15);
sv.add(M(C.flag), -1.3, 15.75, 0, 1.4, .75, .1);
sv.add(M(C.woodD), 3, 6.9, 0, .5, 11.8, .5);
sv.add(M(C.woodD), -7, 6.35, 0, .45, 7.7, .45);

// yards + billowing sails
function sail(x, y, len, h){
  sv.add(M(C.woodDD), x, y, 0, .26, .26, len+.7);
  sv.add(M(C.sail),  x,      y-h*.28, 0, .3, h*.5,  len-.4);
  sv.add(M(C.sail2), x-.45,  y-h*.78, 0, .3, h*.55, len-1.2);
}
sail(-2, 7.4, 8.6, 3.6);  sail(-2, 10.8, 7.0, 2.7);  sail(-2, 12.3, 4.8, 1.8);
sail(3, 6.8, 7.8, 3.2);   sail(3, 9.6, 6.2, 2.4);    sail(3, 11.7, 4.4, 1.7);
sail(-7, 6.0, 5.4, 2.4);  sail(-7, 8.5, 4.2, 1.9);

// jib
sv.beam(M(C.rope), 3, 12.4, 0, 13.2, 5.0, 0, .07);
for(const [x,y0,y1] of [[4,6.1,11.1],[6,5.8,9.6],[8,5.5,7.9],[10,5.2,6.4]])
  sv.add(M(C.sail), x, (y0+y1)/2, 0, 1.7, y1-y0, .16);

// rigging
const R = M(C.rope);
sv.beam(R, -2,13.6,.3, -4.4,1.8, 2.9); sv.beam(R, -2,13.6,.3,  .3,1.8, 2.9);
sv.beam(R, -2,13.6,-.3, -4.4,1.8,-2.9); sv.beam(R, -2,13.6,-.3, .3,1.8,-2.9);
sv.beam(R, 3,11.8,.3, 1.2,1.8, 2.9);  sv.beam(R, 3,11.8,.3, 5.4,1.8, 2.7);
sv.beam(R, 3,11.8,-.3, 1.2,1.8,-2.9); sv.beam(R, 3,11.8,-.3, 5.4,1.8,-2.7);
sv.beam(R, -7,9.6,.25, -8.6,2.2, 2.0); sv.beam(R, -7,9.6,.25, -5.6,1.8, 2.9);
sv.beam(R, -7,9.6,-.25, -8.6,2.2,-2.0); sv.beam(R, -7,9.6,-.25, -5.6,1.8,-2.9);
sv.beam(R, -2,14.4,0, 3,11.9,0);
sv.beam(R, -7,9.7,0, -2,13.6,0);
sv.beam(R, -2,14.8,0, -9,3.2,0);

// mooring lines to the pier bollards (ship-local coords)
sv.beam(R, 8.6, 2.3, 1.0, 12, 1.95, 1.8, .06);
sv.beam(R, -8.6, 3.4, .8, 12, 1.95, -4.2, .05);

build(sv, ship);

/* ================= animated water & foam ================= */
const waterA=[], waterB=[];
for(let x=-40;x<=40;x++) for(let z=7;z<=44;z++){
  const d = {m:new THREE.Matrix4().compose(_v(x,0,z), _qi.identity(), _v(1,1,1)),
             ph: x*.55 + z*.4};
  (((x+z)%2===0)?waterA:waterB).push(d);
}
const waterAll = waterA.concat(waterB);
for(const [arr, color] of [[waterA,C.water],[waterB,C.water2]]){
  const im = new THREE.InstancedMesh(BOX, M(color,.88), arr.length);
  im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  im.receiveShadow = true; im.frustumCulled = false;
  scene.add(im);
  arr.forEach((d,i)=>{ d.im=im; d.i=i; im.setMatrixAt(i, d.m); });
}
const foamList=[];
for(let x=-33;x<=33;x+=2) foamList.push({x, z:6.45, ph:x*.9});
foamList.push({x:29.5,z:19.3,ph:2},{x:31.8,z:20.2,ph:4},{x:30.2,z:18.4,ph:5.5});
const foamMesh = new THREE.InstancedMesh(BOX, M(0xffffff,.92), foamList.length);
foamMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
foamMesh.frustumCulled = false;
scene.add(foamMesh);
foamList.forEach((d,i)=>{
  d.m = new THREE.Matrix4().compose(_v(d.x,.35,d.z), _qi.identity(), _v(1.5,.26,.85));
  foamMesh.setMatrixAt(i, d.m);
});

/* ================= gulls, clouds, buoys ================= */
const gullMat = M(0xfafafa);
function makeGull(){
  const g = new THREE.Group();
  const body=new THREE.Mesh(BOX,gullMat); body.scale.set(.3,.3,.85); g.add(body);
  const head=new THREE.Mesh(BOX,gullMat); head.scale.set(.26,.24,.26); head.position.set(0,.14,.5); g.add(head);
  const beak=new THREE.Mesh(BOX,M(0xe8a13a)); beak.scale.set(.1,.08,.2); beak.position.set(0,.1,.72); g.add(beak);
  const tail=new THREE.Mesh(BOX,M(0xd8d8d8)); tail.scale.set(.2,.06,.26); tail.position.set(0,.04,-.5); g.add(tail);
  const wings=[];
  for(const s of [1,-1]){
    const p=new THREE.Group(); p.position.set(.16*s,.12,0);
    const w=new THREE.Mesh(BOX,gullMat); w.scale.set(1.0,.07,.5); w.position.x=.52*s;
    p.add(w); g.add(p); wings.push({p, s});
  }
  scene.add(g);
  return {g, wings};
}
const gulls = [];
[[10,12,0,.35],[-2,14.5,2.1,.27],[13,16.5,4.2,.21]].forEach(([r,h,ph,sp])=>{
  const b = makeGull();
  Object.assign(b, {cx:-2, cz:13.5, r, h, ph, a:ph, speed:sp});
  gulls.push(b);
});

function makeCloud(x,y,z,s){
  const g=new THREE.Group();
  for(const p of [[0,0,0,4.2,1.1,2.4],[1.9,.5,.4,2.6,1,1.9],[-2.1,.4,-.3,2.7,1,1.9],[.4,.9,-.2,2.4,.9,1.7]]){
    const b=new THREE.Mesh(BOX,M(0xffffff));
    b.scale.set(p[3]*s,p[4]*s,p[5]*s);
    b.position.set(p[0]*s,p[1]*s,p[2]*s);
    g.add(b);
  }
  g.position.set(x,y,z); scene.add(g);
  return {g, v:.3+Math.random()*.4};
}
const clouds = [makeCloud(-18,27,-12,1.2), makeCloud(6,31,-26,1.5), makeCloud(26,28,2,1)];

function makeBuoy(x,z,ph){
  const g=new THREE.Group();
  const b1=new THREE.Mesh(BOX,M(0xcf3b32)); b1.scale.set(.9,.55,.9); b1.position.y=.1; b1.castShadow=true; g.add(b1);
  const b2=new THREE.Mesh(BOX,M(0xf4f2ea)); b2.scale.set(.62,.35,.62); b2.position.y=.6; g.add(b2);
  const p=new THREE.Mesh(BOX,M(0x2b2f36)); p.scale.set(.12,.7,.12); p.position.y=1.05; g.add(p);
  g.position.set(x,.1,z); scene.add(g);
  return {g, ph};
}
const buoys = [makeBuoy(8,26,0), makeBuoy(-18,20,2.4)];

const lampLight = new THREE.PointLight(0xffd24a, .9, 16, 2);
lampLight.position.set(LHX, 9.9, LHZ);
scene.add(lampLight);

/* ================= mouse controls ================= */
const ctrl = { theta:.62, phi:1.08, r:50, tTheta:.62, tPhi:1.08, tR:50,
  target:new THREE.Vector3(-2,3,9), tTarget:new THREE.Vector3(-2,3,9), auto:true };
let downBtn=-1, px=0, py=0;
const el = renderer.domElement;
el.addEventListener('contextmenu', e=>e.preventDefault());
el.addEventListener('pointerdown', e=>{
  ctrl.auto=false; downBtn=e.button; px=e.clientX; py=e.clientY;
  el.setPointerCapture(e.pointerId);
});
window.addEventListener('pointermove', e=>{
  if(downBtn<0) return;
  const dx=e.clientX-px, dy=e.clientY-py; px=e.clientX; py=e.clientY;
  const k = ctrl.r*.0011;
  const st=Math.sin(ctrl.theta), ct=Math.cos(ctrl.theta);
  const sp=Math.sin(ctrl.phi),   cp=Math.cos(ctrl.phi);
  if(downBtn===2 || downBtn===1){                       // pan
    ctrl.tTarget.x += (-dx*ct + dy*(-sx0(sp,st)))*k;
    ctrl.tTarget.y += (dy*(-cp))*k;
    ctrl.tTarget.z += ( dx*st + dy*(-sp*ct))*k;
    ctrl.tTarget.x = THREE.MathUtils.clamp(ctrl.tTarget.x, -45, 45);
    ctrl.tTarget.z = THREE.MathUtils.clamp(ctrl.tTarget.z, -40, 55);
    ctrl.tTarget.y = THREE.MathUtils.clamp(ctrl.tTarget.y, 0, 35);
  }else{                                                 // orbit
    ctrl.tTheta -= dx*.005;
    ctrl.tPhi = THREE.MathUtils.clamp(ctrl.tPhi - dy*.0045, .18, 1.52);
  }
});
function sx0(sp,st){ return sp*st; }
window.addEventListener('pointerup', ()=>{ downBtn=-1; });
el.addEventListener('wheel', e=>{
  e.preventDefault(); ctrl.auto=false;
  ctrl.tR = THREE.MathUtils.clamp(ctrl.tR*(1+e.deltaY*.001), 14, 150);
}, {passive:false});

/* ================= animation loop ================= */
const clock = new THREE.Clock();
function tick(){
  requestAnimationFrame(tick);
  const dt = Math.min(clock.getDelta(), .05);
  const t = clock.elapsedTime;

  // waves
  for(const d of waterAll){
    d.m.elements[13] = .05 + .22*Math.sin(t*1.7 + d.ph);
    d.im.setMatrixAt(d.i, d.m);
  }
  for(const im of [waterAll[0].im, waterAll[1].im]) im.instanceMatrix.needsUpdate = true;
  foamList.forEach((d,i)=>{
    d.m.elements[13] = .32 + .1*Math.sin(t*2.2 + d.ph);
    foamMesh.setMatrixAt(i, d.m);
  });
  foamMesh.instanceMatrix.needsUpdate = true;

  // ship rides gently at moorings
  ship.position.y = .06*Math.sin(t*.9);
  ship.rotation.x = .015*Math.sin(t*.7+1);      // roll
  ship.rotation.z = .010*Math.sin(t*1.15);      // pitch

  // gulls
  for(let i=0;i<gulls.length;i++){
    const b=gulls[i];
    b.a += b.speed*dt;
    const x=b.cx+Math.cos(b.a)*b.r, z=b.cz+Math.sin(b.a)*b.r;
    const y=b.h+Math.sin(t*.7+b.ph)*.8;
    b.g.position.set(x,y,z);
    b.g.lookAt(b.cx+Math.cos(b.a+.05)*b.r, y, b.cz+Math.sin(b.a+.05)*b.r);
    const f=Math.sin(t*7+b.ph*2)*.65;
    for(const w of b.wings) w.p.rotation.z = f*w.s;
  }

  // clouds drift
  for(const c of clouds){
    c.g.position.x += c.v*dt;
    if(c.g.position.x > 70) c.g.position.x = -70;
  }

  // buoys bob
  for(const b of buoys){
    b.g.position.y = .05 + .12*Math.sin(t*1.3+b.ph);
    b.g.rotation.z = .08*Math.sin(t*1.1+b.ph);
    b.g.rotation.x = .08*Math.cos(t*.9+b.ph);
  }

  // camera (smoothed orbit)
  if(ctrl.auto) ctrl.tTheta += dt*.12;
  const f = Math.min(1, dt*8);
  ctrl.theta += (ctrl.tTheta-ctrl.theta)*f;
  ctrl.phi   += (ctrl.tPhi  -ctrl.phi)*f;
  ctrl.r     += (ctrl.tR    -ctrl.r)*f;
  ctrl.target.lerp(ctrl.tTarget, f);
  const sp=Math.sin(ctrl.phi), cp=Math.cos(ctrl.phi);
  camera.position.set(
    ctrl.target.x + ctrl.r*sp*Math.sin(ctrl.theta),
    ctrl.target.y + ctrl.r*cp,
    ctrl.target.z + ctrl.r*sp*Math.cos(ctrl.theta));
  camera.lookAt(ctrl.target);

  renderer.render(scene, camera);
}
tick();

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What you get:** a three-masted square-rigger moored alongside a timber jetty (with mooring lines, gangway, crates, barrels, and a lamp post), a dock crane lowering cargo toward her deck, brick warehouses and a white customs house with stepped voxel roofs, a stone breakwater with a striped lighthouse, a rowboat, tiny dockworkers, and animated water, foam, gulls, clouds, and buoys.

**Controls:** left-drag to orbit, scroll to zoom, right/middle-drag to pan. It gently auto-orbits until you first interact.

**Tech notes:** everything is built from instanced voxels (grouped per material, so ~10k cubes render in a few dozen draw calls), so it stays fast. If you want to tweak anything — ship size, water color, camera angle (`ctrl` object) — it's all clearly sectioned.