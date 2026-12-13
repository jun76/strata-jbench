Here's a single-file voxel harbor scene — everything is built out of cubes (ship, quay, warehouses, crane, lighthouse, fort, crates, people, gulls, animated waves, clouds, rotating lighthouse beam, day/golden/dusk presets). Save as an `.html` file and open in Chrome. Drag to orbit, wheel to zoom, right-drag to pan.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voxel Harbor — a sailing ship calling at a harbour</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#060b16}
  canvas{display:block}
  .hud{position:fixed;inset:0;pointer-events:none;font-family:system-ui,'Segoe UI',Roboto,sans-serif;color:#cfe3ff}
  .card{pointer-events:auto;position:fixed;top:14px;left:14px;padding:12px 16px;background:rgba(8,12,22,.62);
    border:1px solid rgba(255,255,255,.16);border-radius:12px;backdrop-filter:blur(8px);box-shadow:0 6px 24px rgba(0,0,0,.35)}
  .card h1{margin:0;font-size:17px;font-weight:700;letter-spacing:.3px}
  .card p{margin:4px 0 0;font-size:12px;color:#9fb8d8}
  .card .stat{margin-top:6px;font-size:11px;color:#7f97b8}
  .btns{pointer-events:auto;position:fixed;top:14px;right:14px;display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}
  .btn{font-size:12px;padding:7px 10px;border-radius:10px;border:1px solid rgba(255,255,255,.18);
    background:rgba(8,12,22,.55);color:#cfe3ff;cursor:pointer;backdrop-filter:blur(8px);transition:.15s}
  .btn:hover{background:rgba(255,255,255,.12)}
  .btn.on{background:rgba(255,180,90,.32);border-color:rgba(255,205,120,.55);color:#ffe0b2;font-weight:600}
  .hint{pointer-events:none;position:fixed;bottom:14px;left:14px;font-size:12px;color:#7f97b8;background:rgba(8,12,22,.5);
    padding:8px 12px;border-radius:10px;border:1px solid rgba(255,255,255,.12)}
  .cred{pointer-events:none;position:fixed;bottom:14px;right:14px;font-size:11px;color:#7f97b8}
  .vig{position:fixed;inset:0;pointer-events:none;background:radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.42) 100%)}
  .err{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;font-size:14px;color:#ffd08a;text-align:center;padding:20px}
</style>
</head>
<body>
<div class="hud">
  <div class="card">
    <h1>Calling at the Harbour</h1>
    <p>3D voxel scene — galleon riding at anchor beside the quay</p>
    <div class="stat" id="stat">building…</div>
  </div>
  <div class="btns">
    <button class="btn" id="bDay">Midday</button>
    <button class="btn on" id="bGold">Golden Hour</button>
    <button class="btn" id="bDusk">Dusk</button>
    <button class="btn" id="bOrbit">Auto-orbit: on</button>
    <button class="btn" id="bReset">Reset view</button>
  </div>
  <div class="hint">drag = orbit · wheel = zoom · right-drag / shift-drag = pan · space = auto-orbit · keys 1/2/3 = time of day</div>
  <div class="cred">cubes all the way down</div>
  <div class="vig"></div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
"use strict";
if(!window.THREE){ document.body.innerHTML='<div class="err">three.js failed to load — needs internet on first open.</div>'; return; }

/* ---------- renderer / scene ---------- */
var renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

var scene=new THREE.Scene();
scene.background=new THREE.Color(0x6b5330);
scene.fog=new THREE.FogExp2(0x6b5330,0.012);

var camera=new THREE.PerspectiveCamera(55,innerWidth/innerHeight,0.1,500);

/* ---------- lights ---------- */
var hemi=new THREE.HemisphereLight(0xffd9a0,0x505c72,0.65); scene.add(hemi);
var amb=new THREE.AmbientLight(0x233045,0.35); scene.add(amb);
var sun=new THREE.DirectionalLight(0xffb25a,1.05);
sun.castShadow=true; sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-62; sun.shadow.camera.right=62; sun.shadow.camera.top=72; sun.shadow.camera.bottom=-8;
sun.shadow.camera.near=1; sun.shadow.camera.far=300; sun.shadow.bias=-0.0006; sun.shadow.normalBias=0.5;
scene.add(sun);

var lampLight=new THREE.PointLight(0xffb25a,0,80,2); lampLight.position.set(29,17,33); scene.add(lampLight);
var quayLight=new THREE.PointLight(0xffb25a,0,45,2); quayLight.position.set(-4,5,19); scene.add(quayLight);
var whLight=new THREE.PointLight(0xffc070,0,50,2); whLight.position.set(23,6,27); scene.add(whLight);
var sternLight=new THREE.PointLight(0xffb25a,0,30,2); scene.add(sternLight);

/* ---------- voxel builder ---------- */
function Vox(){ this.items=[]; this.count=0; }
Vox.prototype.push=function(x,y,z,c,s,ry,rx,rz){
  this.items.push({x:x,y:y,z:z,c:c,s:(s==null?1:s),ry:ry||0,rx:rx||0,rz:rz||0});
};
Vox.prototype.rect=function(cx,cy,cz,w,h,d,col){
  for(var i=0;i<w;i++)for(var j=0;j<h;j++)for(var k=0;k<d;k++)
    this.push(cx+(i-(w-1)/2),cy+(j-(h-1)/2),cz+(k-(d-1)/2),col);
};
Vox.prototype.finish=function(std,cast,recv){
  var geo=new THREE.BoxGeometry(1,1,1);
  var mat=std!==false? new THREE.MeshStandardMaterial({color:0xffffff,roughness:0.82,metalness:0.03,flatShading:true})
                       : new THREE.MeshBasicMaterial({color:0xffffff});
  var m=new THREE.InstancedMesh(geo,mat,this.items.length);
  var mtx=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler(),col=new THREE.Color();
  for(var i=0;i<this.items.length;i++){ var it=this.items[i];
    e.set(it.ry,it.rx,it.rz); q.setFromEuler(e);
    mtx.compose(new THREE.Vector3(it.x,it.y,it.z),q,new THREE.Vector3(it.s,it.s,it.s));
    m.setMatrixAt(i,mtx); col.setHex(it.c); m.setColorAt(i,col);
  }
  m.instanceMatrix.needsUpdate=true; if(m.instanceColor) m.instanceColor.needsUpdate=true;
  m.castShadow=!!cast; m.receiveShadow=!!recv; m.frustumCulled=false;
  this.count+=this.items.length; return m;
};
function rnd(i){ var s=Math.sin(i*127.1+311.7)*43758.5453; return s-Math.floor(s); }
function rnd2(i,j){ var s=Math.sin(i*127.1+j*311.7+79.3)*43758.5453; return s-Math.floor(s); }
function mix(a,b,t){ var c=new THREE.Color(a); c.lerp(new THREE.Color(b),t); return c.getHex(); }
function rope(b,a,p2,color,step,sag){
  step=step||0.6; sag=sag||0;
  var dx=p2.x-a.x,dy=p2.y-a.y,dz=p2.z-a.z, dist=Math.sqrt(dx*dx+dy*dy+dz*dz);
  var n=Math.max(2,Math.round(dist/step));
  for(var k=0;k<=n;k++){ var t=k/n;
    b.push(a.x+dx*t,a.y+dy*t-sag*Math.sin(Math.PI*t),a.z+dz*t,color,0.42);
  }
}
function sail(b,cx,y0,w,h,bulge,color){
  for(var i=0;i<w;i++){ var xi=cx+i-(w-1)/2, bul=bulge*Math.sin(Math.PI*((i+0.5)/w));
    for(var j=0;j<h;j++){ var yi=y0+j;
      b.push(xi,yi,bul,(j===0||j===h-1)?mix(color,0xa99a7c,0.32):color); }
  }
}
function mast(b,x,y0,y1,color){ var span=y1-y0;
  for(var y=y0;y<=y1;y++) b.push(x,y,0,color,0.72-0.35*(y-y0)/span);
}
function yard(b,x,y,w,color){ b.rect(x,y,0,w,1,1,color); }
function person(b,x,baseY,z,coat){
  b.push(x-0.2,baseY+0.2,z,0x3f4a5c,0.38); b.push(x+0.2,baseY+0.2,z,0x3f4a5c,0.38);
  b.push(x-0.24,baseY+0.58,z-0.1,coat,0.34); b.push(x+0.24,baseY+0.58,z+0.1,coat,0.34);
  b.push(x,baseY+1.05,z,coat,0.5); b.push(x,baseY+1.55,z,mix(coat,0x000000,0.25),0.5);
  b.push(x,baseY+2.05,z,0xe7d3b0,0.42); b.push(x,baseY+2.35,z,0x2b313c,0.5);
}
function crate(b,cx,baseY,cz,w,h,d){
  b.rect(cx,baseY+h/2,cz,w,h,d,0xa97f44);
  b.push(cx,baseY+h-0.4,cz+(d-1)/2+0.06,0x6f502f,0.24);
  b.push(cx+(w-1)/2-0.2,baseY+h/2,cz+(d-1)/2+0.06,0x6f502f,0.2);
}
function barrel(b,cx,baseY,cz){
  for(var j=0;j<3;j++) b.rect(cx,baseY+j+0.5,cz,(j===1?3:2),1,2, j===1?0x57381f:0x6b4a2f);
  b.push(cx,baseY+2.7,cz,0x2f3640,0.34);
}
function coil(b,cx,y,cz){ var col=0x4a3b26;
  for(var i=0;i<12;i++){ var a=i/12*Math.PI*2; b.push(cx+Math.cos(a),y,cz+Math.sin(a),col,0.42); }
  for(var i=0;i<7;i++){ var a=i/7*Math.PI*2; b.push(cx+Math.cos(a)*0.55,y+0.1,cz+Math.sin(a)*0.55,mix(col,0x000000,0.2),0.4); }
}

/* ---------- palette ---------- */
var P={wood:0x8b6b46,woodDark:0x5b4a33,hullDark:0x4b3a22,spare:0x6f5233,wale:0xd7d2c4,bulwark:0x7a5a33,
  sail:0xf0e6cf,cream:0xe8dfd0,roofSlate:0x44566f,roofRed:0xa83f2f,roofBrown:0x6a4a2e,brick:0x9c4f38,brickDark:0x6e3a26,
  stone:0x8d96a3,stoneDark:0x5d6672,sand:0xcfae6f,sandDark:0x9a7f52,grass:0x5f8f4e,moss:0x7fa05f,rock:0x7c7767,rockDark:0x565144,
  iron:0x2f3640,ropeC:0x4a3b26,teal:0x4a6b5f,white:0xf4efe3,gold:0xe8c15a,red:0xc23032,
  boat:0x6f5233,buoyA:0xd24b2f,buoyB:0xf4efe3};

/* ---------- static world (land / quay / buildings) ---------- */
var land=new Vox();
// ground plate 2 thick, sand base box beneath
for(var x=-33;x<=27;x++)for(var z=22;z<=35;z++)for(var j=0;j<2;j++){
  var r=rnd2(x,z+j);
  var col;
  if(z<26) col=r<0.28?P.stone:(r<0.5?P.stoneDark:P.sandDark);
  else if(r<0.35) col=P.grass; else if(r<0.55) col=mix(P.sand,P.grass,0.35); else col=P.sand;
  land.push(x,2+j,z,col);
}
land.push(0,0.7,28.5,P.sandDark,70);          // thickness under the plateau
land.push(0,-2.5,29,P.sandDark,70);           // cliff base under the sea level
// coastline coping
for(var x=-33;x<=27;x++)for(var z=21;z<=22;z++){ var r=rnd2(x,77+z); land.push(x,0.6+r*0.4,z,r<0.5?P.stoneDark:P.rock); }
// quay deck + coping + bollards
for(var x=-18;x<=12;x++)for(var z=18;z<=21;z++){ var r=rnd2(x,55+z);
  land.push(x,2,z,r<0.34?P.stone:(r<0.6?P.stoneDark:mix(P.stone,0xb8b3a4,0.4))); }
for(var x=-18;x<=12;x++){ land.push(x,1.3,17,P.stoneDark); land.push(x,1.3,18,mix(P.stoneDark,0x202832,0.25)); }
[-12,-2,8,23].forEach(function(bx){ land.push(bx,2.55,17,P.iron,0.8); land.push(bx,3.2,17,mix(P.iron,0xffffff,0.2),0.5); });
// gangway ship->quay
for(var i2=0;i2<=4;i2++){ land.push(-3,4.3-i2*0.65,15.4+i2*0.75,P.wood,0.55,0,0,-0.32); }

/* warehouses */
function warehouse(b,cx,cz,w,d,wall,roof,chim){
  var cy0=3.5, h=8;
  for(var i=0;i<w;i++)for(var j=0;j<h;j++)for(var k=0;k<d;k++){
    var edge=(k===0||k===d-1||j===h-1||i===0||i===w-1);
    var col=edge?wall:mix(wall,0x000000,0.12);
    if(!edge&&rnd2(i+j*7,k)*0.3<0.12) col=mix(wall,0xffffff,0.18);
    b.push(cx+(i-(w-1)/2),cy0+j,cz+(k-(d-1)/2),col);
  }
  for(var s=0;s<4;s++){ var rw=w-2*s, rl=d-s, ry=cy0+h+s;
    b.rect(cx,ry,cz-s*0.5,rw,1,Math.max(1,rl), mix(roof,0xffffff,0.10+s*0.07)); }
  b.rect(cx,3.5+1.5,cz-(d-1)/2+0.5,2,3,1,0x2c2320); // door
  for(var wx=cx-w+3;wx<=cx+w-3;wx+=3) b.rect(wx,cy0+5,cz-(d-1)/2+0.5,1,2,1,0x1d2b3f);
  if(chim) b.rect(cx+(w>10?-3:2),cy0+h+3,cz-1,2,3,1,0x444c58);
}
warehouse(land,-8,29,12,7,P.brick,P.roofSlate,true);
warehouse(land,5,31,9,6,P.teal,P.roofBrown,true);
warehouse(land,23,28,10,7,P.cream,P.roofRed,true);
warehouse(land,-26,29,6,5,P.wood,P.roofBrown,false);

/* crane on the quay, boom swung out over the ship */
land.rect(-7,4.5,21,2,1,3,0x7a5a33);
land.rect(-7,8,21,2,8,1,0x7a5a33);
var boomVox=new Vox();
var bt=new THREE.Vector3(-7,12,21);
var tip=new THREE.Vector3(-7,13.4,10);
{ var dx=tip.x-bt.x,dy=tip.y-bt.y,dz=tip.z-bt.z,n=13;
  for(var k=0;k<=n;k++){ var t=k/n; boomVox.push(bt.x+dx*t,bt.y+dy*t,bt.z+dz*t,P.spare,0.55); } }
scene.add(boomVox.finish(true,false,false));
land.rect(-6,5,21,2,2,1,0x2f3640); land.push(-7,9.4,23.2,P.stoneDark);
var crateVox=new Vox(); crate(crateVox,-7,5.6,13.5,2,2,2); scene.add(crateVox.finish(true,true,false));
var craneRopes=new Vox();
rope(craneRopes,new THREE.Vector3(-7,13.4,10.5),new THREE.Vector3(-7,5.2,13.5),P.ropeC,0.5,0.3);
rope(craneRopes,new THREE.Vector3(-7.3,13.2,10.6),new THREE.Vector3(-7.4,4.9,13.7),mix(P.ropeC,0x000000,0.25),0.5,0.3);
scene.add(craneRopes.finish(true,false,false));

/* quay cargo */
crate(land,-9,2.5,19,2,2,2); crate(land,-9,4.5,19,2,1,2); crate(land,-11,2.5,20,2,2,2);
crate(land,11,2.5,19,2,2,2); crate(land,13,2.5,20,2,2,2); crate(land,13,4.5,20,1,1,2);
crate(land,22,3.5,20,2,2,2); crate(land,22,5.5,20,2,2,2); crate(land,24,3.5,20,2,2,2);
for(var i=0;i<3;i++) barrel(land,-14+i*2.2,2.5,19);
for(var i=0;i<2;i++) barrel(land,17,3.5,24);
coil(land,-4,2.4,19.5); coil(land,16,3.4,22); coil(land,26,3.4,26);
land.rect(9,2.5,20,4,1,1,0x5b4531); land.rect(11,3.5,21,3,1,1,0x5b4531);
for(var i=0;i<4;i++) land.push(20+ (i%2),3.4+((i>1)?1:0),25-(i>>1),0xd8c9a6,0.85);
person(land,-7,2.5,19,0x7a5f36); person(land,12,2.5,19,0x8a3d2f);
person(land,23,3.5,21,0x4d5f8a); person(land,21,3.5,21,0x7a5f36);
land.rect(27,3.5,18,2,1,2,P.stone); land.rect(27,2.5,17,2,1,2,mix(P.stone,0,0.25));

/* fort on the left promontory */
for(var x=-32;x<=-28;x++)for(var j=0;j<3;j++) land.push(x,0.5+j,33-(x+32)*0.4,j===2?P.grass:P.rock);
var fort=new Vox();
fort.rect(-30,6,34.5,5,6,4,P.stone);
for(var i=-32;i<=-28;i++) fort.push(i,10.5,34.8,P.stoneDark,0.9);
fort.rect(-31,11.5,33.8,2,1,1,P.stoneDark); fort.rect(-29,11.5,33.8,2,1,1,P.stoneDark);
for(var k=0;k<3;k++){ fort.push(-31,11.8+k*0.45,32-k*0.7,P.iron,0.42); fort.push(-29,11.8+k*0.45,32-k*0.7,P.iron,0.42); }
fort.push(-31,12.6,30.2,P.gold,0.35); fort.push(-29,12.6,30.2,P.gold,0.35);
fort.push(-30,12.7,34,0x2b313c,0.4);
for(var y=13;y<=16;y++) fort.push(-30,y,34,0x2b313c,y>15?0.3:0.4);
for(var i=0;i<4;i++){ fort.push(-30+i*0.9,15,34,i===2?P.white:P.red,0.42); fort.push(-30+i*0.9,15,34.5,i===2?P.white:P.red,0.42); }
fort.rect(-30,16,34.6,2,2,2,0xffb35c,0.0).push(-30,16,34.6,P.gold,0.0); // noop
scene.add(fort.finish(true,true,true));

/* lighthouse rocks */
for(var x=24;x<=33;x++)for(var z=29;z<=35;z++){
  var dx=x-29,dz=z-33,dist=Math.sqrt(dx*dx+dz*dz);
  var hgt=Math.max(1,Math.round(4.6-dist*0.5+rnd2(x,z)*1.4));
  var col=hgt>3?(rnd2(x,z)>0.45?P.rock:P.moss):(dist>4.5?P.rock:P.grass);
  land.push(x,0.5+hgt-0.5,z,col);
}
for(var x=20;x<=24;x++) land.push(x,0.8,29,P.rock,1);
land.rect(25,5,33,3,2,2,P.cream); land.rect(25,7.5,33,3,1,2,P.roofRed); land.push(26,8.8,33,P.rockDark,0.5);

/* light beams (rotating) */
var beamGroup=new THREE.Group(); beamGroup.position.set(29,17.6,33); scene.add(beamGroup);
var beamMat=new THREE.MeshBasicMaterial({color:0xffd9a0,transparent:true,opacity:0.32,blending:THREE.AdditiveBlending,depthWrite:false});
var beamMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),beamMat,40);
beamMesh.frustumCulled=false; beamMesh.castShadow=false;
{ var mtx=new THREE.Matrix4();
  for(var i=0;i<40;i++){ var arm=i%2, idx=Math.floor(i/2), dir=arm? -1:1;
    mtx.compose(new THREE.Vector3(dir*(2+idx*1.3),17.6+idx*0.15,33),new THREE.Quaternion(),
      new THREE.Vector3(0.6+idx*0.14,0.5+idx*0.08,0.5+idx*0.1));
    beamMesh.setMatrixAt(i,mtx);
    var c=new THREE.Color(0xffd9a0); c.lerp(new THREE.Color(0x1c2a3c),idx/19); beamMesh.setColorAt(i,c);
  } beamMesh.instanceMatrix.needsUpdate=true; if(beamMesh.instanceColor) beamMesh.instanceColor.needsUpdate=true;
}
beamGroup.add(beamMesh);

/* lamps (always-on amber bits) */
var lamps=new Vox();
lamps.rect(29,17.5,33,2,2,2,0xffd07a);
[[-14,21],[0,21],[10,21],[26,18]].forEach(function(lp){
  lamps.push(lp[0],5.6,lp[1],0x2b313c,0.4); lamps.rect(lp[0],6.3,lp[1],1,1,1,0xffb35c);
});
var lampMesh=lamps.finish(false,false,false); scene.add(lampMesh);
lamps.push(12.7,8.2,13,0xffb35c,0.7);            // ship stern lantern (static approximation)
scene.add(lampMesh);
var sternL2=lamps.finish(false,false,false); scene.add(sternL2);

/* ship's boat, buoys */
var boatVox=new Vox();
boatVox.rect(0,0,0,7,2,2,P.boat); boatVox.rect(0,1.5,0,5,1,2,P.cream);
boatVox.push(-3,1.2,-1,P.woodDark,0.5); boatVox.push(-3,1.2,1,P.woodDark,0.5);
boatVox.push(2.5,1.4,0,P.woodDark,0.6);
var boatMesh=boatVox.finish(true,true,false); var boatPivot=new THREE.Group();
boatPivot.position.set(27,-0.2,18.5); boatPivot.add(boatMesh); scene.add(boatPivot);

var buoys=[];
[[14,0,-30,P.buoyA,3],[-18,0,-27,P.buoyB,3]].forEach(function(bu){
  var b=new Vox();
  for(var j=0;j<4;j++) b.rect(bu[0],bu[1]+j+0.5,bu[2],2,1,2,(j%2?bu[4]:(j%2===0&&bu[4]===P.buoyA?P.white:P.buoyA)));
  b.push(bu[0],bu[1]+4.4,bu[2],bu[4],0.45);
  var m=b.finish(true,true,false); var g=new THREE.Group(); g.position.set(bu[0],bu[1],bu[2]); g.add(m); scene.add(g);
  buoys.push({g:g,base:bu[1],ph:bu[0]*0.3});
});

/* far ships on the horizon */
var farShips=[];
[[-30,0,-42],[34,0,-37]].forEach(function(fs,idx){
  var b=new Vox();
  b.rect(fs[0],0.5,fs[2],10,2,3,P.hullDark); b.rect(fs[0],2,fs[2],8,1,3,P.bulwark);
  b.rect(fs[0]+2,3,fs[2],3,2,2,P.cream); mast(b,fs[0]+2,2,9,P.spare); sail(b,fs[0]+2,4,4,3,0.8,P.sail);
  b.rect(fs[0]+2,8,fs[2],4.6,1,1,P.spare); b.push(fs[0]+2,10.2,fs[2],P.white,0.4);
  var m=b.finish(true,true,false); var g=new THREE.Group(); g.position.set(fs[0],fs[1],fs[2]); g.add(m); scene.add(g);
  farShips.push({g:g,baseY:fs[1],z:fs[2],sp:(idx?-1.4:1.7),ph:idx*2.3});
});

/* ---------- the galleon ---------- */
var shipPivot=new THREE.Group(); shipPivot.position.set(0,0,13); scene.add(shipPivot);
var ship=new Vox();
function halfW(x){ if(x<=-13)return 0; if(x<=-12)return 1; if(x<=-11)return 2;
  if(x>=10) return (x>=12?1:2); return 3; }
for(var x=-13;x<=12;x++){ var hw=halfW(x);
  for(var z=-hw;z<=hw;z++){ for(var j=0;j<4;j++){
    var side=(z===-hw||z===hw), col;
    if(j<=1) col=P.hullDark; else if(j===2) col=side?P.wale:P.hullDark; else col=side?P.bulwark:P.woodDark;
    var ports=(x===-10||x===-7||x===-4||x===0||x===4||x===8||x===11);
    if(side&&j===2&&ports) col=P.brickDark;
    ship.push(x,j,z,col);
  }}
  ship.rect(x,4,0,1,1,2*Math.max(hw,0)+1,P.wood);
}
ship.rect(-9,5.2,0,4,1,5,P.wood); ship.rect(-10,6,0,2,1,2,P.white);
ship.rect(10,6,0,5,3,4,P.cream); ship.rect(10,8,0,5,1,3,P.wood);
ship.rect(12,6.5,0,1,2,3,0x1d2b3f); ship.rect(10,8.4,0,2,1,3,0xffb35c);
ship.push(-11.6,3.4,0,P.white,0.55); ship.push(-11.9,3.9,0,P.gold,0.45); ship.push(-12.2,2.6,0,P.cream,0.5);
ship.push(13,6,0,P.gold,0.4); ship.rect(11,5.5,0,2,1,2,P.cream);
ship.push(-9,4.1,0,0x5b4a33,0.6); ship.push(-4,4.1,0,0x5b4a33,0.6); ship.push(2,4.1,0,0x5b4a33,0.6);
coil(ship,-10,4.6,1); barrel(ship,-12,4.6,1); crate(ship,-3,4.5,-1,2,2,2); crate(ship,7,4.5,1,2,2,2); barrel(ship,9,4.6,-1);
person(ship,-11,5.7,0,0x3a6e9f); person(ship,10,9,0,0x3a6e9f); person(ship,1,-2,-3,0x8a3d2f);
mast(ship,-5,4,15,P.spare); mast(ship,0,4,19,P.spare); mast(ship,5,4,13,P.spare);
yard(ship,-5,12,4,P.spare); yard(ship,-5,15,3,P.spare);
yard(ship,0,14,5,P.spare); yard(ship,0,18,4,P.spare); yard(ship,0,21,2.4,P.spare);
yard(ship,5,11,4,P.spare);
sail(ship,-5,8,4,4,-0.9,P.sail); sail(ship,-5,13,3,2,-0.7,P.sail);
sail(ship,0,10,5,4,-1.3,P.sail); sail(ship,0,15,4,3,-1.1,P.sail); sail(ship,0,19,2,2,-0.8,P.sail);
sail(ship,5,7,4,4,-0.7,mix(P.sail,0xc0a87e,0.25));
for(var t2=0;t2<=7;t2++) ship.push(-13.2-t2*0.7,4.4+t2*0.15,0,P.spare,0.5);
sail(ship,-15.5,5,4,3,-0.6,P.sail);
ship.rect(0,17.2,0,2,1,2,P.spare);
mast(ship,0,19,22.5,mix(P.spare,0,0.2));
ship.rect(0,10,0,12,0.15,1,P.woodDark); ship.rect(0,10,0,12,0.3,1,P.cream);
ship.rect(0,16,0,12,0.15,1,P.woodDark); ship.rect(0,16,0,12,0.3,1,mix(P.cream,0x000000,0.2));

var shipMesh=ship.finish(true,true,true); shipPivot.add(shipMesh);

/* rigging (rides with the ship) */
var rig=new Vox();
function V(x,y,z){ return new THREE.Vector3(x,y,z); }
rope(rig,V(-5,15,0),V(-11,3,-3),P.ropeC,0.6,1); rope(rig,V(-5,15,0),V(-11,3,3),P.ropeC,0.6,1);
rope(rig,V(-5,15.5,0),V(-6.5,12,-1.8),P.ropeC,0.6,0.5); rope(rig,V(-5,15.5,0),V(-6.5,12,1.8),P.ropeC,0.6,0.5);
rope(rig,V(0,19.5,0),V(12,4,-3),P.ropeC,0.6,1.2); rope(rig,V(0,19.5,0),V(12,4,3),P.ropeC,0.6,1.2);
rope(rig,V(0,20,0),V(12,8,0),P.ropeC,0.6,0.4);
rope(rig,V(-5,15,0),V(-18,5.4,0),P.ropeC,0.6,1.4); rope(rig,V(-5,14,0),V(-13,3,0),P.ropeC,0.6,0.7);
rope(rig,V(0,19,0),V(-5,9,0),P.ropeC,0.6,0.8); rope(rig,V(0,18,0),V(-5,12,0),P.ropeC,0.6,0.7);
rope(rig,V(5,13,0),V(12,8,0),P.ropeC,0.6,0.6);
rope(rig,V(5,13,0),V(12,3,-2),P.ropeC,0.6,0.5); rope(rig,V(5,13,0),V(12,3,2),P.ropeC,0.6,0.5);
rope(rig,V(0,10,0),V(2.5,7,-2.8),P.ropeC,0.6,0.4); rope(rig,V(0,10,0),V(-2.5,7,-2.8),P.ropeC,0.6,0.4);
rope(rig,V(0,16,0),V(2,15,-2.8),P.ropeC,0.6,0.3); rope(rig,V(0,16,0),V(-2,15,-2.8),P.ropeC,0.6,0.3);
function ratline(mx,hy){
  rope(rig,V(mx,4,-2),V(mx+1.1,hy-1,-2),P.ropeC,0.7,0.3); rope(rig,V(mx,4,2),V(mx+1.1,hy-1,2),P.ropeC,0.7,0.3);
  for(var y=6;y<hy-1;y+=2){ for(var z=-2;z<=2;z++) rig.push(mx+ (y<hy*0.6?0:0.4),y,z,P.ropeC,0.34); }
}
ratline(-5,14.5); ratline(0,19);
var rigMesh=rig.finish(true,true,false); shipPivot.add(rigMesh);

/* ensign (animated flutter) */
var flagGroup=new THREE.Group(); shipPivot.add(flagGroup);
var flagItems=[];
var flagMat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:0.8,flatShading:true});
var fgeo=new THREE.BoxGeometry(1,1,1);
for(var i=0;i<8;i++){ var ix=i%4,iy=Math.floor(i/4);
  flagItems.push({x:0.5+ix*0.75,y:21.3+iy*0.7,z:ix*0.25,ph:ix*0.9+iy*0.3,
    c:(ix===2||iy===1)?P.red:P.white});
}
var flagMesh=new THREE.InstancedMesh(fgeo,flagMat,flagItems.length);
flagMesh.frustumCulled=false; flagMesh.castShadow=true;
{ var mtx=new THREE.Matrix4(),col=new THREE.Color();
  flagItems.forEach(function(f,i){ mtx.makeTranslation(f.x,f.y,f.z); flagMesh.setMatrixAt(i,mtx); col.setHex(f.c); flagMesh.setColorAt(i,col); });
  flagMesh.instanceMatrix.needsUpdate=true; if(flagMesh.instanceColor) flagMesh.instanceColor.needsUpdate=true; }
flagGroup.add(flagMesh);

/* static mooring lines to the bollards */
var moor=new Vox();
rope(moor,new THREE.Vector3(-12,5.5,15.4),new THREE.Vector3(-12,2.4,17.2),P.ropeC,0.6,0.3);
rope(moor,new THREE.Vector3(12,7.2,14.2),new THREE.Vector3(23,2.4,17.2),P.ropeC,0.6,0.6);
scene.add(moor.finish(true,false,false));

/* ---------- sea ---------- */
var WATER=0x0d527e, DEEP=0x07304e, SHALLOW=0x14567f;
var wMesh=null, wBase=[], wMeshBox=null;
{
  var wb=new Vox();
  for(var i=-34;i<=34;i++)for(var j=-34;j<=34;j++){
    var bx=i+0.5, bz=j+0.5, col;
    if(bz>22) col=mix(WATER,0x071220,0.35+rnd2(i,j)*0.25);
    else { var deepT=Math.min(1,(18-bz)/18);
      col=mix(mix(SHALLOW,WATER,0.35+deepT*0.4),DEEP,Math.max(0,deepT-0.4)*0.8);
      col=mix(col,mix(WATER,0xffffff,rnd2(i,j)*0.12),0.35); }
    wb.push(bx,-0.18,bz,col);
    wBase.push({x:bx,z:bz,y:-0.18});
  }
  wMesh=wb.finish(true,false,true); scene.add(wMesh);
  var bb=new Vox(); bb.push(0,-6,0,P.sandDark,90); wMeshBox=bb.finish(true,true,false); scene.add(wMeshBox);
}
/* foam around the hull */
var foamGroup=new THREE.Group(); scene.add(foamGroup);
var foamMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.8,depthWrite:false});
var foamItems=[], fgeo2=new THREE.BoxGeometry(1,1,1);
for(var x=-13;x<=12;x++){ var hw=halfW(x);
  if(hw>0){ [[13+hw+0.4],[13-hw-0.4]].forEach(function(zc){
    foamItems.push({x:x,y:0.42,z:zc[0],s:0.5,ph:(x+zc[0])*0.6});
  }); }
}
[[13,-0.4],[-13,-0.4]].forEach(function(p){ foamItems.push({x:p[0],y:0.4,z:p[1],s:0.5,ph:x*0.5}); });
var foamMesh=new THREE.InstancedMesh(fgeo2,foamMat,foamItems.length);
foamMesh.frustumCulled=false;
{ var mtx=new THREE.Matrix4();
  foamItems.forEach(function(f,i){ mtx.compose(new THREE.Vector3(f.x,f.y,f.z),new THREE.Quaternion(),new THREE.Vector3(f.s,f.s,f.s)); foamMesh.setMatrixAt(i,mtx); });
  foamMesh.instanceMatrix.needsUpdate=true; }
foamGroup.add(foamMesh);

/* ---------- sky: sun, halo, clouds, stars ---------- */
var sunGroup=new THREE.Group(); scene.add(sunGroup);
var sunMat=new THREE.MeshBasicMaterial({color:0xffffff}); var haloMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.16,blending:THREE.AdditiveBlending,depthWrite:false});
var sunCore=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),sunMat,4);
var halo=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),haloMat,5);
sunCore.frustumCulled=false; halo.frustumCulled=false; sunCore.castShadow=false; halo.castShadow=false;
{ var mtx=new THREE.Matrix4();
  for(var i=0;i<4;i++){ var s=1.6+i*0.55; mtx.compose(new THREE.Vector3(i*0.9-1.35,0,(i%2)*0.9-0.45),new THREE.Quaternion(),new THREE.Vector3(s,s,s)); sunCore.setMatrixAt(i,mtx); }
  for(var i=0;i<5;i++){ var s=3+i*1.8; mtx.compose(new THREE.Vector3(i*1.6-3.2,(i%3)*1.2-1.2,0.6),new THREE.Quaternion(),new THREE.Vector3(s,s,s)); halo.setMatrixAt(i,mtx); }
  sunCore.instanceMatrix.needsUpdate=true; halo.instanceMatrix.needsUpdate=true;
}
sunGroup.add(sunCore); sunGroup.add(halo);

var cloudGroup=new THREE.Group(); scene.add(cloudGroup);
var cloudMat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:1,metalness:0,flatShading:true});
var cloudItems=[], clustOff=[], clustY=[];
{ var ci=0;
  for(var c=0;c<10;c++){ var cx=rnd(c)*84-42, cy=17+rnd(c+9)*11, cz=rnd(c+21)*72-36, n=10+Math.floor(rnd(c+31)*9);
    for(var i=0;i<n;i++){ var dx=(rnd(c*100+i)*5-2.5), dy=rnd(c*100+i+40)*2-1, dz=(rnd(c*100+i+80)*5-2.5);
      var s=1.6+rnd(c*100+i+120)*2.2;
      cloudItems.push({x:cx+dx,y:cy+dy,z:cz+dz,s:s,c:0xc,ci:ci}); ci++; }
    clustOff[c]=cx; clustY[c]=0; }
}
var cloudMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),cloudMat,cloudItems.length);
cloudMesh.frustumCulled=false; cloudMesh.castShadow=false; cloudMesh.receiveShadow=false;
{ var mtx=new THREE.Matrix4(),col=new THREE.Color();
  cloudItems.forEach(function(it,i){ mtx.compose(new THREE.Vector3(it.x,it.y,it.z),new THREE.Quaternion(),new THREE.Vector3(it.s,it.s,it.s));
    cloudMesh.setMatrixAt(i,mtx); col.setHex(0xc8b18d); cloudMesh.setColorAt(i,col); });
  cloudMesh.instanceMatrix.needsUpdate=true; if(cloudMesh.instanceColor) cloudMesh.instanceColor.needsUpdate=true; }
cloudGroup.add(cloudMesh);

var stars=[]; var starMat=new THREE.MeshBasicMaterial({color:0xffffff});
{ var g=new THREE.Group(); scene.add(g); var sm=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),starMat,260);
  sm.frustumCulled=false; sm.castShadow=false;
  for(var i=0;i<260;i++){ var a=rnd(i*3)*Math.PI*2, rr=30+rnd(i*7)*45;
    stars.push({x:Math.cos(a)*rr,y:34+rnd(i*11)*30,z:Math.sin(a)*rr,r:rr,ph:rnd(i*13)}); }
  g.add(sm);
}
var starGroup=stars.length?null:null; // placeholder
var starMesh=scene.children[scene.children.length-1].children[0];
starMesh.visible=false;

/* birds */
var birds=[]; var birdMat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:0.9,flatShading:true});
var birdMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),birdMat,24);
birdMesh.frustumCulled=false; birdMesh.castShadow=false; scene.add(birdMesh);
for(var bi=0;bi<6;bi++){ var rad=7+bi*2.2, spd=0.24+bi*0.05;
  birds.push({ph:bi*1.7,rad:rad,spd:spd,y:12+bi*0.8}); }
var bMtx=new THREE.Matrix4(), bQ=new THREE.Quaternion(), bE=new THREE.Euler();
function setBird(i,k,x,y,z,s,ry,rz){ bE.set(ry,0,rz); bQ.setFromEuler(bE);
  bMtx.compose(new THREE.Vector3(x,y,z),bQ,new THREE.Vector3(s,s,s)); birdMesh.setMatrixAt(i,k); }
function updateBirds(t){
  for(var bi=0;bi<6;bi++){ var a=t*birds[bi].spd+birds[bi].ph;
    var px=Math.cos(a)*birds[bi].rad, pz=13+Math.sin(a)*birds[bi].rad, py=birds[bi].y+Math.sin(a*2+bi)*0.8;
    var flap=Math.sin(t*6+bi*1.3)*0.5;
    for(var k=0;k<4;k++){ var id=bi*4+k;
      if(k===0) setBird(id,px,py,pz,0.55,-a-1.6,0);
      else if(k===1) setBird(id,px,py+flap,pz-1.0,0.4,-a-1.6,flap*0.9);
      else if(k===2) setBird(id,px,py-flap,pz+1.0,0.4,-a-1.6,-flap*0.9);
      else setBird(id,px+0.45,py,pz-0.5,0.3,-a-1.6,0);
    }
  }
  birdMesh.instanceMatrix.needsUpdate=true;
}

/* smoke */
var emit=[{x:-11,y:15,z:28},{x:7,y:15,z:30},{x:26,y:14,z:27}];
var smokeMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.4,depthWrite:false});
var smokeMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),smokeMat,60);
smokeMesh.frustumCulled=false; smokeMesh.castShadow=false; scene.add(smokeMesh);
var parts=[]; for(var i=0;i<60;i++) parts.push({e:i%emit.length,age:rnd(i)*3.4,max:3.4+rnd(i+5)*1.6,ox:(rnd(i+9)-0.5)*1.2,oz:(rnd(i+13)-0.5)*1.2});
var sMtx=new THREE.Matrix4(), sC=new THREE.Color();
function updateSmoke(dt,t){
  for(var i=0;i<60;i++){ var p=parts[i]; p.age+=dt;
    if(p.age>p.max){ p.e=(Math.random()*3)|0; p.age=0; p.ox=(Math.random()-0.5)*1.2; p.oz=(Math.random()-0.5)*1.2; p.max=3.4+Math.random()*1.6; }
    var k=p.age/p.max, e=emit[p.e];
    var sc=Math.min(0.3+k*0.8,1.1)*(1-k*0.6)+0.05;
    sMtx.compose(new THREE.Vector3(e.x+p.ox+p.age*0.9,e.y+p.age*1.5,e.z+p.oz+p.age*0.4),new THREE.Quaternion(),new THREE.Vector3(sc,sc,sc));
    smokeMesh.setMatrixAt(i,sMtx); sC.setHex(mix(0xc9d2dc,0x070d18,k)); smokeMesh.setColorAt(i,sC);
  }
  smokeMesh.instanceMatrix.needsUpdate=true; if(smokeMesh.instanceColor) smokeMesh.instanceColor.needsUpdate=true;
}

/* ---------- time-of-day presets ---------- */
var glow=new Vox();
[[5,4,25.4],[14,5,25.4],[20,5,25.4],[5,8,25.4],[14,8,25.4],[20,8,25.4],[-26,8,25.4],[11,3,28],[11,6,28]].forEach(function(p){ glow.rect(p[0],p[1],p[2],1,2,1,0xffb35c); });
glow.rect(25,7,33,2,1,1,0xffb35c); glow.rect(12,7.5,13,2,1,1,0xffd07a); glow.rect(22,4.5,20,1,1,1,0xffb35c);
var glowMesh=glow.finish(false,false,false); scene.add(glowMesh);

var PRESETS={
  day :{bg:0x8fbde6,fog:0x8fbde6,fogD:0.006,sky:0xbfd9ff,gnd:0x6d8b74,amb:0x2a3a55,ambI:0.3,
        sunC:0xfff3d8,sunI:1.15,sunPos:[12,52,-26],water:[0x116290,0x0a4066,0x1a7fb4],
        cloud:0xe6f1fb,sunMesh:0xfff8d6,halo:0x9ec6ea,haloS:1,stars:false,glow:false,beamOp:0.12,
        lampI:0,quayI:0,whI:0,sternI:0},
  gold:{bg:0x6b5330,fog:0x776038,fogD:0.012,sky:0xffd9a0,gnd:0x505c72,amb:0x30324a,ambI:0.35,
        sunC:0xffb25a,sunI:1.05,sunPos:[-34,20,-36],water:[0x0d527e,0x07304e,0x23719b],
        cloud:0xc8b18d,sunMesh:0xffd07a,halo:0xffb25a,haloS:1.2,stars:false,glow:true,beamOp:0.3,
        lampI:0.2,quayI:0.25,whI:0.2,sternI:0.2},
  dusk:{bg:0x060b16,fog:0x101b2c,fogD:0.02,sky:0x33406b,gnd:0x141b28,amb:0x0f1622,ambI:0.5,
        sunC:0xff6b36,sunI:0.45,sunPos:[-52,10,-40],water:[0x0a3a5e,0x041322,0x0e5b77],
        cloud:0x5a6482,sunMesh:0xffb25a,halo:0xff6b36,haloS:1.9,stars:true,glow:true,beamOp:0.5,
        lampI:0.9,quayI:0.7,whI:0.6,sternI:0.5}
};
function applyPreset(name){
  var p=PRESETS[name];
  scene.background.setHex(p.bg); scene.fog.color.setHex(p.fog); scene.fog.density=p.fogD;
  hemi.color.setHex(p.sky); hemi.groundColor.setHex(p.gnd); hemi.intensity=(name==='day')?0.9:(name==='gold'?0.65:0.45);
  amb.color.setHex(p.amb); amb.intensity=p.ambI;
  sun.color.setHex(p.sunC); sun.intensity=p.sunI; sun.position.set(p.sunPos[0],p.sunPos[1],p.sunPos[2]);
  lampLight.intensity=p.lampI; quayLight.intensity=p.quayI; whLight.intensity=p.whI; sternLight.intensity=p.sternI;
  sunGroup.position.set(p.sunPos[0],p.sunPos[1],p.sunPos[2]); halo.scale.setScalar(p.haloS);
  var sc=new THREE.Color(p.sunMesh), hc=new THREE.Color(p.halo);
  for(var i=0;i<4;i++){ sunCore.setColorAt(i,sc); } for(var i=0;i<5;i++){ halo.setColorAt(i,hc); }
  sunCore.instanceColor.needsUpdate=true; halo.instanceColor.needsUpdate=true;
  starMesh.visible=p.stars; glowMesh.visible=p.glow; beamMat.opacity=p.beamOp;
  // water tint
  var c1=p.water[0],c2=p.water[1],c3=p.water[2];
  for(var i=0;i<wBase.length;i++){ var b=wBase[i], col;
    if(name==='gold'){ var wu=Math.max(0,-b.x/42)*0.55+rnd2(b.x,b.z)*0.12; col=mix(mix(c1,c3,Math.min(1,(18-b.z)/16)),0xffc27a,wu); }
    else if(name==='dusk'){ col=mix(mix(c1,c2,Math.min(1,(18-b.z)/15)),0x2f5f7e,rnd2(b.x,b.z)*0.18); }
    else { col=mix(mix(c3,c1,0.5+Math.min(1,(18-b.z)/16)*0.5),0xffffff,rnd2(b.x,b.z)*0.1); }
    if(b.z>22) col=mix(col,0x050a12,0.45);
    wMesh.setColorAt(i,new THREE.Color(col));
  }
  wMesh.instanceColor.needsUpdate=true;
  // clouds tinted per cluster
  var cc=new THREE.Color(p.cloud), sk=new THREE.Color(p.bg);
  for(var i=0;i<cloudItems.length;i++){ var ci=cloudItems[i].ci;
    var t2=rnd(ci*17+5)*0.35; var col=new THREE.Color(cc); col.lerp(sk,t2); cloudMesh.setColorAt(i,col); }
  cloudMesh.instanceColor.needsUpdate=true;
  ['bDay','bGold','bDusk'].forEach(function(id){ document.getElementById(id).classList.remove('on'); });
  document.getElementById(name==='day'?'bDay':name==='gold'?'bGold':'bDusk').classList.add('on');
}
applyPreset('gold');
sternLight.position.set(12,8,13);

/* ---------- orbit controls ---------- */
var theta=0.45, phi=1.18, radius=92, rTarget=92, autoOn=true;
var targ=new THREE.Vector3(0,10,13);
var pendTh=0, pendPh=0;
function updateCam(){
  var hor=radius*Math.sin(phi);
  camera.position.set(targ.x+hor*Math.sin(theta), targ.y+radius*Math.cos(phi), targ.z-hor*Math.cos(theta));
  camera.lookAt(targ);
}
var pointers={}, dragging=false, panning=false, pinchD=0, lastX=0, lastY=0;
var dom=renderer.domElement;
dom.addEventListener('contextmenu',function(e){ e.preventDefault(); });
dom.addEventListener('pointerdown',function(e){ pointers[e.pointerId]={x:e.clientX,y:e.clientY};
  if(Object.keys(pointers).length===1){ dragging=true; lastX=e.clientX; lastY=e.clientY; panning=(e.button===2||e.button===1||e.shiftKey); }
  else if(Object.keys(pointers).length===2){ dragging=false;
    var ps=Object.keys(pointers); pinchD=Math.hypot(pointers[ps[0]].x-pointers[ps[1]].x,pointers[ps[0]].y-pointers[ps[1]].y);
  } dom.setPointerCapture&&dom.setPointerCapture(e.pointerId);
});
window.addEventListener('pointermove',function(e){
  if(!pointers[e.pointerId]) return;
  if(Object.keys(pointers).length===2){ pointers[e.pointerId]={x:e.clientX,y:e.clientY};
    var ps=Object.keys(pointers), d=Math.hypot(pointers[ps[0]].x-pointers[ps[1]].x,pointers[ps[0]].y-pointers[ps[1]].y);
    if(pinchD){ rTarget=Math.max(30,Math.min(170,rTarget*pinchD/d)); } pinchD=d; return;
  }
  pointers[e.pointerId]={x:e.clientX,y:e.clientY};
  if(!dragging) return;
  var dx=e.clientX-lastX, dy=e.clientY-lastY; lastX=e.clientX; lastY=e.clientY;
  if(panning){ updateCam();
    var dir=new THREE.Vector3(); camera.getWorldDirection(dir);
    var right=new THREE.Vector3().crossVectors(dir,new THREE.Vector3(0,1,0)).normalize();
    var k=radius*0.0022;
    targ.addScaledVector(right,-dx*k);
    targ.addScaledVector(new THREE.Vector3(0,1,0),dy*k*1.2);
    targ.x=Math.max(-60,Math.min(60,targ.x)); targ.z=Math.max(-50,Math.min(50,targ.z));
    targ.y=Math.max(2,Math.min(45,targ.y));
  }else{
    pendTh+=dx*0.0055; pendPh+=dy*0.0045; autoOn=false; document.getElementById('bOrbit').textContent='Auto-orbit: off';
  }
});
window.addEventListener('pointerup',function(e){ delete pointers[e.pointerId];
  if(Object.keys(pointers).length===0) dragging=false;
  else if(Object.keys(pointers).length===1){ var ps=Object.keys(pointers); dragging=true; lastX=pointers[ps[0]].x; lastY=pointers[ps[0]].y; }
});
dom.addEventListener('wheel',function(e){ e.preventDefault(); rTarget*=(1+e.deltaY/520); rTarget=Math.max(30,Math.min(170,rTarget)); },{passive:false});
addEventListener('keydown',function(e){
  if(e.code==='Space'){ e.preventDefault(); autoOn=!autoOn; document.getElementById('bOrbit').textContent='Auto-orbit: '+(autoOn?'on':'off'); }
  if(e.key==='1')applyPreset('day'); if(e.key==='2')applyPreset('gold'); if(e.key==='3')applyPreset('dusk');
});
document.getElementById('bDay').onclick=function(){applyPreset('day');};
document.getElementById('bGold').onclick=function(){applyPreset('gold');};
document.getElementById('bDusk').onclick=function(){applyPreset('dusk');};
document.getElementById('bOrbit').onclick=function(){ autoOn=!autoOn; this.textContent='Auto-orbit: '+(autoOn?'on':'off'); };
document.getElementById('bReset').onclick=function(){ rTarget=92; theta=0.45; phi=1.18; targ.set(0,10,13); };

/* ---------- animation queue ---------- */
var tasks=[];
tasks.push(function(dt,t){
  var tide=Math.sin(t*0.4)*0.14;
  for(var i=0;i<wBase.length;i++){ var b=wBase[i];
    var h=Math.sin(b.x*0.22+t*1.35)*0.22+Math.sin(b.z*0.19+t*1.15)*0.18+Math.sin((b.x+b.z)*0.13+t*0.85)*0.13;
    wMesh.setMatrixAt(i,new THREE.Matrix4().makeTranslation(b.x,b.y+h*0.62+tide,b.z));
  }
  wMesh.instanceMatrix.needsUpdate=true;
});
tasks.push(function(dt,t){
  shipPivot.position.y=Math.sin(t*1.1)*0.28;
  shipPivot.rotation.z=Math.sin(t*0.9)*0.05;
  shipPivot.rotation.x=Math.sin(t*0.65)*0.028;
});
tasks.push(function(dt,t){
  for(var i=0;i<flagItems.length;i++){ var f=flagItems[i];
    var w1=Math.sin(t*4+f.ph)*0.16, w2=Math.sin(t*3.3+f.ph+0.4)*0.09;
    flagMesh.setMatrixAt(i,new THREE.Matrix4().makeTranslation(f.x+f.w2?0:0,w1?w1:f.y+w1,f.z+w2));
    flagMesh.setMatrixAt(i,new THREE.Matrix4().compose(new THREE.Vector3(f.x,f.y+w1,f.z+w2),new THREE.Quaternion(),new THREE.Vector3(0.75,0.7,0.5)));
  }
  flagMesh.instanceMatrix.needsUpdate=true;
});
tasks.push(function(dt,t){
  for(var c=0;c<10;c++){ clustOff[c]+=(0.6+ (c%3)*0.35)*dt; if(clustOff[c]>88) clustOff[c]=-42; }
  for(var i=0;i<cloudItems.length;i++){ var it=cloudItems[i];
    cloudMesh.setMatrixAt(i,new THREE.Matrix4().compose(new THREE.Vector3(it.x+clustOff[it.ci],it.y+Math.sin(t*0.3+it.ci)*0.6,it.z),
      new THREE.Quaternion(),new THREE.Vector3(it.s,it.s,it.s)));
  }
  cloudMesh.instanceMatrix.needsUpdate=true;
});
tasks.push(function(dt,t){
  if(!starMesh.visible) return;
  for(var i=0;i<260;i++){ var s=stars[i]; var k=Math.abs(Math.sin(t*0.8+s.ph))*(0.35+ (1-s.r/80)*0.4);
    starMesh.setMatrixAt(i,new THREE.Matrix4().compose(new THREE.Vector3(s.x,s.y,s.z),new THREE.Quaternion(),new THREE.Vector3(k,k,k)));
  }
  starMesh.instanceMatrix.needsUpdate=true;
});
tasks.push(function(dt,t){
  for(var i=0;i<foamItems.length;i++){ var f=foamItems[i];
    var sc=f.s*(0.55+0.45*Math.abs(Math.sin(t*2+f.ph)));
    foamMesh.setMatrixAt(i,new THREE.Matrix4().compose(new THREE.Vector3(f.x,0.42+Math.sin(t*1.7+f.ph)*0.06,f.z),
      new THREE.Quaternion(),new THREE.Vector3(sc,sc*0.6,sc)));
  }
  foamMesh.instanceMatrix.needsUpdate=true;
});
tasks.push(function(dt,t){ updateBirds(t); });
tasks.push(function(dt,t){ updateSmoke(dt,t); });
tasks.push(function(dt,t){ beamGroup.rotation.y+=dt*0.75;
  var blink=0.5+0.5*Math.sin(t*2.1);
  lampMat.color.copy(new THREE.Color(0xffb35c)).lerp(new THREE.Color(0xfff1c2),blink);
});
tasks.push(function(dt,t){
  lampLight.intensity*=(0.92+0.08*Math.sin(t*7)); quayLight.intensity*= (0.9+0.1*Math.sin(t*9+2));
  var boatY=Math.sin(t*1.2)*0.16; boatPivot.position.y=-0.2+boatY; boatPivot.rotation.z=Math.sin(t*0.8)*0.05;
  for(var i=0;i<buoys.length;i++){ var bu=buoys[i];
    bu.g.position.y=bu.base+Math.sin(t*1.3+bu.ph)*0.25; bu.g.rotation.z=Math.sin(t*0.9+bu.ph)*0.08; }
  for(var i=0;i<farShips.length;i++){ var f=farShips[i];
    f.g.position.x+=dt*f.sp; if(f.g.position.x>82) f.g.position.x=-82; if(f.g.position.x<-82) f.g.position.x=82;
    f.g.position.y=f.baseY+Math.sin(t*1.1+f.ph)*0.2; f.g.rotation.z=Math.sin(t*0.8+f.ph)*0.05; }
});

/* ---------- loop ---------- */
var clock=new THREE.Clock(), frames=0, fpsT=0, fps=0;
function loop(){
  requestAnimationFrame(loop);
  var dt=Math.min(0.05,clock.getDelta()), t=clock.elapsedTime;
  radius+=(rTarget-radius)*0.12;
  if(autoOn) theta+=dt*0.05;
  theta+=pendTh; phi+=pendPh; pendTh*=0.6; pendPh*=0.6;
  phi=Math.max(0.25,Math.min(2.15,phi));
  updateCam();
  for(var i=0;i<tasks.length;i++) tasks[i](dt,t);
  renderer.render(scene,camera);
  frames++; if(t-fpsT>0.5){ fps=frames/(t-fpsT); frames=0; fpsT=t;
    document.getElementById('stat').textContent=totalVoxels.toLocaleString()+' cubes · '+fps.toFixed(0)+' fps';
  }
}
addEventListener('resize',function(){ camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth,innerHeight); });

var totalVoxels=land.count+rig.count+ship.count+boomVox.count+crateVox.count+craneRopes.count+fort.count+
  wBase.length+cloudItems.length+foamItems.length+flagItems.length+260+24+60+9+4+5+glow.count+lamps.count+boatVox.count+buoys.length*10+farShips.length*20;

updateCam(); loop();
})();
</script>
</body>
</html>
```

What you get: a three-masted voxel galleon bobbing alongside a stone quay with brick warehouses, a crane swinging a crate over the deck, stacked cargo, barrels and rope coils, a striped lighthouse with a sweeping beam, a small fort with cannons, quay lanterns and lit windows at dusk, drifting voxel clouds, circling gulls, chimney smoke, bobbing buoys, horizon ships, animated waves, and **Midday / Golden Hour / Dusk** lighting presets that re-tint the sea, sky and clouds. Auto-orbit runs until you drag (button or Space to re-enable).