Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome (it pulls Three.js from a CDN, so it needs internet on load). Drag to orbit, scroll to zoom — it also slowly auto-orbits until you grab it.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;padding:0;height:100%;overflow:hidden;background:#8ecae6;user-select:none;}
  canvas{display:block;}
  #hud{position:fixed;top:12px;left:12px;z-index:2;font-family:"Segoe UI",Arial,sans-serif;color:#fff;
       background:rgba(10,30,50,.55);padding:10px 14px;border-radius:10px;pointer-events:none;
       text-shadow:0 1px 2px rgba(0,0,0,.4);}
  #hud h1{margin:0 0 4px;font-size:15px;}
  #hud p{margin:0;font-size:12px;opacity:.85;}
</style>
</head>
<body>
<div id="hud">
  <h1>⚓ Voxel Harbor</h1>
  <p>A sailing ship calling at a harbor — drag to orbit · scroll to zoom</p>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
  /* CDN fallback */
  if(!window.THREE){
    document.write('<script src="https://unpkg.com/three@0.128.0/build/three.min.js"><\/script>');
  }
</script>
<script>
(function(){
if(!window.THREE){
  document.getElementById('hud').innerHTML='<h1>Could not load Three.js</h1><p>Check your internet connection and reload.</p>';
  return;
}

/* ============ renderer / scene / camera ============ */
const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setSize(window.innerWidth,window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene=new THREE.Scene();
scene.background=new THREE.Color(0x8ecae6);
scene.fog=new THREE.Fog(0x8ecae6,60,150);

const camera=new THREE.PerspectiveCamera(50,window.innerWidth/window.innerHeight,0.1,400);

scene.add(new THREE.HemisphereLight(0xcfe8ff,0x3c5a3c,0.75));
const sun=new THREE.DirectionalLight(0xfff2d9,1.0);
sun.position.set(28,42,18);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-45; sun.shadow.camera.right=45;
sun.shadow.camera.top=45;  sun.shadow.camera.bottom=-45;
sun.shadow.camera.near=5;  sun.shadow.camera.far=120;
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias=-0.0005;
scene.add(sun);

/* ============ helpers ============ */
const geoCache={};
function geo(w,h,d){const k=w+'|'+h+'|'+d;return geoCache[k]||(geoCache[k]=new THREE.BoxGeometry(w,h,d));}
const matCache={};
function M(c){return matCache[c]||(matCache[c]=new THREE.MeshLambertMaterial({color:c}));}
function glow(c,e){return new THREE.MeshLambertMaterial({color:c,emissive:e});}
function box(parent,w,h,d,c,x,y,z){
  const m=new THREE.Mesh(geo(w,h,d),M(c));
  m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;
  parent.add(m);return m;
}
let _s=987654321;
function R(){_s^=_s<<13;_s^=_s>>>17;_s^=_s<<5;return (_s>>>0)/4294967296;}

/* ============ shoreline terrain ============ */
const terrain=new THREE.Group();scene.add(terrain);
for(let x=-34;x<=34;x+=2){
  for(let z=-11;z>=-29;z-=2){
    const sand=z>=-13;
    let h=2;
    if(!sand){
      if(Math.abs(x)>24) h=2+Math.floor(R()*3);       /* hills at the flanks */
      else if(z<-17&&R()<0.2) h=3;
    }
    box(terrain,2,h,2,sand?0xe8d29b:0x6aa84f,x,h/2-1,z);
  }
}
[[-26,-11.5],[8,-11.6],[19,-11.4],[-3,-11.7]].forEach(p=>{
  const s=0.8+R()*1.2;
  box(terrain,s,s*0.7,s,0x9aa0a6,p[0],0.9,p[1]);
});

/* ============ animated voxel water ============ */
const dummy=new THREE.Object3D();
const waterGroups=[];
(function(){
  const cells=[[],[],[]];
  for(let x=-40;x<=40;x+=2)
    for(let z=-12;z<=46;z+=2)
      cells[Math.floor(R()*3)].push({x:x,z:z,ph:x*0.55+z*0.35+R()*3});
  [0x2f6db5,0x3f87cf,0x2a5fa6].forEach((c,i)=>{
    const im=new THREE.InstancedMesh(new THREE.BoxGeometry(2,1.3,2),
                                     new THREE.MeshLambertMaterial({color:c}),cells[i].length);
    im.receiveShadow=true;
    cells[i].forEach((cell,k)=>{
      dummy.position.set(cell.x,-0.6,cell.z);dummy.updateMatrix();
      im.setMatrixAt(k,dummy.matrix);
    });
    scene.add(im);
    waterGroups.push({mesh:im,cells:cells[i]});
  });
})();

/* ============ the sailing ship ============ */
const flags=[];
const ship=new THREE.Group();
(function buildShip(){
  const HULL=0x5a3a1e,HULL2=0x452b14,GOLD=0xd9a441,DECK=0xd9b877,
        MAST=0x6b4423,SAIL=0xf6f1e4,DARK=0x23272b;
  /* hull */
  box(ship,10,1,3,HULL2,0,-1.1,0);
  box(ship,14,1.2,4.2,HULL,0,-0.1,0);
  box(ship,16,1.1,5,HULL,0,0.85,0);
  box(ship,16.3,0.35,5.15,GOLD,0,1.55,0);
  box(ship,16,0.7,5,HULL,0,2.05,0);
  box(ship,14,0.3,4.3,DECK,0,2.4,0);
  box(ship,15,0.6,0.3,HULL,0,2.7,2.35);
  box(ship,15,0.6,0.3,HULL,0,2.7,-2.35);
  /* stern castle + lantern */
  box(ship,4,1.5,4.8,HULL,-6.2,3.1,0);
  box(ship,4.3,0.25,5,DECK,-6.2,3.95,0);
  [-1.2,0,1.2].forEach(z=>box(ship,0.15,0.55,0.55,DARK,-8.25,3.3,z));
  const lan=new THREE.Mesh(geo(0.4,0.5,0.4),glow(0xffe6a3,0xffc860));
  lan.position.set(-8.45,4.35,0);ship.add(lan);
  /* bowsprit + figurehead + rudder */
  const bs=box(ship,3.4,0.35,0.35,MAST,9.6,2.9,0);bs.rotation.z=-0.16;
  box(ship,0.5,0.9,0.35,GOLD,8.15,3,0);
  box(ship,0.5,2.2,0.4,HULL2,-8.35,-0.4,0);
  /* cannons */
  [-2,1,4].forEach(cx=>[2.6,-2.6].forEach(cz=>box(ship,1,0.35,0.6,DARK,cx,1.1,cz)));
  /* masts */
  function mast(x,h){box(ship,0.5,h,0.5,MAST,x,2.55+h/2,0);return 2.55+h;}
  mast(5.5,11); mast(0.5,14); mast(-3.5,9);
  /* sails + yards */
  function sail(x,y,len,h){
    box(ship,0.22,h,len-0.6,SAIL,x,y,0);
    box(ship,0.34,0.3,len,MAST,x,y+h/2+0.2,0);
  }
  sail(5.5,7.6,6.5,2.8);  sail(5.5,11.2,4.8,2.2);
  sail(0.5,6.3,8.5,3.4);  sail(0.5,10.6,6.8,2.8);  sail(0.5,14.2,4.6,2.2);
  sail(-3.5,7.2,5.2,2.6); sail(-3.5,10.4,3.4,1.8);
  box(ship,1.2,0.3,1.2,DARK,0.5,8.6,0); /* fighting top */
  /* flags */
  function flag(x,y,c){
    const g=new THREE.Group();g.position.set(x,y,0);
    box(g,0.12,0.9,0.12,DARK,0,0.1,0);
    box(g,1.2,0.65,0.08,c,0.65,0,0);
    ship.add(g);flags.push(g);
  }
  flag(5.5,13.9,0x23272b); flag(0.5,16.95,0xd62828); flag(-3.5,11.95,0xf4a028);
  /* rigging */
  function line(pts){
    const g=new THREE.BufferGeometry().setFromPoints(pts.map(p=>new THREE.Vector3(p[0],p[1],p[2])));
    ship.add(new THREE.Line(g,new THREE.LineBasicMaterial({color:0x3f342a})));
  }
  line([[11.1,3.4,0],[5.5,13.4,0]]);
  line([[5.5,13.4,0],[0.5,16.4,0]]);
  line([[0.5,16.4,0],[-3.5,11.4,0]]);
  line([[-3.5,11.4,0],[-8,3.6,0]]);
  line([[5.5,13,0],[8.2,2.5,2.3]]);  line([[5.5,13,0],[8.2,2.5,-2.3]]);
  line([[0.5,16,0],[-3,2.7,2.35]]);  line([[0.5,16,0],[-3,2.7,-2.35]]);
})();
ship.position.set(-1,0,8);
ship.rotation.y=0.02;
scene.add(ship);

/* ============ pier, crane, props ============ */
const pier=new THREE.Group();scene.add(pier);
const planks=[0x8a5a2b,0x7c4f24,0x93632f];
for(let z=-12;z<=16;z+=2) box(pier,3.6,0.5,2,planks[Math.floor(R()*3)],10.5,1.35,z);
for(let z=-11;z<=15;z+=3){
  box(pier,0.7,2.8,0.7,0x4a3218,9.2,-0.2,z);
  box(pier,0.7,2.8,0.7,0x4a3218,11.8,-0.2,z);
}
[3.5,14].forEach(z=>box(pier,0.55,0.9,0.55,0x333a40,9.35,2.05,z)); /* bollards */
/* crates */
box(pier,1.1,1.1,1.1,0xb08850,10.2,2.15,0.5);
box(pier,1.1,1.1,1.1,0xa07840,11.3,2.15,-0.6);
box(pier,1.0,1.0,1.0,0xb08850,10.7,3.2,0.0);
/* barrels */
function barrel(x,z){
  const b=new THREE.Mesh(new THREE.CylinderGeometry(0.5,0.5,1.15,8),M(0x7a4a21));
  b.position.set(x,2.18,z);b.castShadow=b.receiveShadow=true;pier.add(b);
}
barrel(11.5,2.2);barrel(11.6,3.4);barrel(11.4,12.2);
/* lamp post */
box(pier,0.22,3.1,0.22,0x2f3438,11.9,3.15,8);
const lampHead=new THREE.Mesh(geo(0.55,0.55,0.55),glow(0xffe9a3,0xffc95e));
lampHead.position.set(11.9,5.0,8);pier.add(lampHead);
const lampLight=new THREE.PointLight(0xffd27f,0.7,16);
lampLight.position.copy(lampHead.position);pier.add(lampLight);
/* crane with suspended crate */
box(pier,0.75,5,0.75,0x37474f,10.5,4.1,-3);
box(pier,1.4,0.5,1.4,0x37474f,10.5,6.85,-3);
box(pier,4,0.45,0.45,0x546e7a,12.4,6.9,-3);
box(pier,0.9,0.9,0.9,0x37474f,8.9,6.7,-3);
box(pier,1,1,1,0xb08850,14.2,2.9,-3);
(function(){
  const g=new THREE.BufferGeometry().setFromPoints(
    [new THREE.Vector3(14.2,6.7,-3),new THREE.Vector3(14.2,3.4,-3)]);
  pier.add(new THREE.Line(g,new THREE.LineBasicMaterial({color:0x222222})));
})();

/* ============ waterfront houses ============ */
function house(x,z,w,d,h,wall,roof){
  const g=new THREE.Group();g.position.set(x,1,z);scene.add(g);
  box(g,w,h,d,wall,0,h/2,0);
  let ww=w;
  for(let i=0;i<3;i++){ww*=0.68;box(g,ww+0.4,0.7,d+0.6,roof,0,h+0.35+i*0.7,0);}
  box(g,1.3,2.1,0.2,0x4e342e,w*0.25,1.05,d/2+0.05);
  function win(wx,wy){
    box(g,0.95,1.0,0.12,0xf5f5f5,wx,wy,d/2+0.03);
    box(g,0.7,0.75,0.16,0x2c5f78,wx,wy,d/2+0.06);
  }
  win(-w*0.25,1.55);
  if(h>4){win(-w*0.25,h-1.2);win(0,h-1.2);}
  box(g,0.7,1.6,0.7,0x8d8d8d,-w*0.28,h+1.5,d*0.15);
}
house(-19,-17,7,5,4.2,0xb5533c,0x37474f);
house(-7,-16.5,6,5,3.6,0x2a9d8f,0x264653);
house(5,-17,7,5,4.6,0xe9c46a,0x6d4f2e);
house(15,-16,4.5,4,3.2,0xf1faee,0xc0392b);

/* trees */
function tree(x,z){
  const g=new THREE.Group();g.position.set(x,1,z);scene.add(g);
  box(g,0.6,1.8,0.6,0x6b4423,0,0.9,0);
  box(g,2.2,1.6,2.2,0x3e7d32,0,2.4,0);
  box(g,1.4,1.2,1.4,0x4c9440,0.2,3.5,-0.1);
  box(g,1.2,1.0,1.2,0x3e7d32,-0.8,3.1,0.5);
}
tree(-27,-20);tree(-13,-22);tree(11,-22);tree(22,-19);tree(27,-24);

/* ============ breakwater + lighthouse ============ */
for(let z=-10;z<=6;z+=2.5){
  const s=2.6+R()*1.4;
  box(terrain,s,2.2,s*0.9,0x8f959c,-22+(R()-0.5)*0.8,0.1,z);
}
const lh=new THREE.Group();lh.position.set(-22,1.2,5.5);scene.add(lh);
let y=0;
[[2.7,0xffffff],[2.5,0xd64541],[2.3,0xffffff],[2.1,0xd64541],[1.9,0xffffff]]
  .forEach(s=>{box(lh,s[0],1.0,s[0],s[1],0,y+0.5,0);y+=1;});
box(lh,2.5,0.3,2.5,0x2f3438,0,y+0.15,0);y+=0.3;
const lampRoom=new THREE.Mesh(geo(1.5,1.1,1.5),glow(0xfff1b8,0xffcf5e));
lampRoom.position.set(0,y+0.55,0);lh.add(lampRoom);y+=1.1;
const lhRoof=new THREE.Mesh(new THREE.ConeGeometry(1.25,1.1,4),M(0xd64541));
lhRoof.rotation.y=Math.PI/4;lhRoof.position.set(0,y+0.55,0);lhRoof.castShadow=true;lh.add(lhRoof);
/* rotating light beams */
const beam=new THREE.Group();beam.position.set(-22,7.05,5.5);scene.add(beam);
const beamMat=new THREE.MeshBasicMaterial({color:0xfff3b0,transparent:true,opacity:0.18,depthWrite:false});
[[1,Math.PI/2],[-1,-Math.PI/2]].forEach(p=>{
  const c=new THREE.Mesh(new THREE.ConeGeometry(1.2,9,4),beamMat);
  c.rotation.z=p[1];c.position.x=4.5*p[0];beam.add(c);
});

/* ============ dinghy ============ */
const dinghy=new THREE.Group();dinghy.position.set(6.5,0,1.5);scene.add(dinghy);
box(dinghy,3,0.7,1.5,0x8a5a2b,0,0.2,0);
box(dinghy,0.35,0.12,1.3,0xc9a86b,0,0.5,0);

/* ============ mooring ropes (updated each frame) ============ */
function makeRope(){
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(33),3));
  const l=new THREE.Line(g,new THREE.LineBasicMaterial({color:0x5c4326}));
  l.frustumCulled=false;scene.add(l);return l;
}
const ropeBow=makeRope(),ropeStern=makeRope();
const bollardA=new THREE.Vector3(9.35,2.35,3.5),bollardB=new THREE.Vector3(9.35,2.35,14);
const pA=new THREE.Vector3(),pB=new THREE.Vector3();
function updateRope(l,p0,p1,sag){
  const a=l.geometry.attributes.position;
  for(let i=0;i<=10;i++){
    const s=i/10;
    a.setXYZ(i,
      p0.x+(p1.x-p0.x)*s,
      p0.y+(p1.y-p0.y)*s-Math.sin(Math.PI*s)*sag,
      p0.z+(p1.z-p0.z)*s);
  }
  a.needsUpdate=true;
}

/* ============ seagulls ============ */
const gulls=[];
function gull(cx,cy,cz,r,s,ph){
  const g=new THREE.Group();scene.add(g);
  const body=new THREE.Mesh(geo(0.35,0.3,0.85),M(0xfafafa));body.castShadow=true;g.add(body);
  const beak=new THREE.Mesh(geo(0.12,0.12,0.3),M(0xf4a028));beak.position.set(0,0,0.55);g.add(beak);
  const wl=new THREE.Group();wl.position.set(-0.15,0.08,0);g.add(wl);
  const wlm=new THREE.Mesh(geo(0.85,0.07,0.4),M(0xf0f0f0));wlm.position.x=-0.5;wlm.castShadow=true;wl.add(wlm);
  const wr=new THREE.Group();wr.position.set(0.15,0.08,0);g.add(wr);
  const wrm=new THREE.Mesh(geo(0.85,0.07,0.4),M(0xf0f0f0));wrm.position.x=0.5;wrm.castShadow=true;wr.add(wrm);
  gulls.push({g:g,wl:wl,wr:wr,cx:cx,cy:cy,cz:cz,r:r,s:s,p:ph});
}
gull(0,13,6,15,0.35,0); gull(2,15,4,20,0.26,2.1); gull(-4,11,10,11,0.45,4.2);

/* ============ clouds ============ */
const clouds=[];
function cloud(x,y,z,s){
  const g=new THREE.Group();g.position.set(x,y,z);scene.add(g);
  const m=new THREE.MeshLambertMaterial({color:0xffffff});
  [[0,0,0,3,1.2,1.6],[2,0.3,0.4,1.8,1,1.3],[-1.9,0.2,-0.3,1.6,0.9,1.2],[0.8,0.7,-0.2,1.5,0.8,1.1]]
    .forEach(b=>{const mm=new THREE.Mesh(geo(b[3],b[4],b[5]),m);mm.position.set(b[0],b[1],b[2]);g.add(mm);});
  g.scale.setScalar(s);
  clouds.push({g:g,sp:0.6+R()*1.2});
}
cloud(-20,21,-8,1.2);cloud(8,24,-16,1.6);cloud(26,19,2,1);cloud(-2,26,8,1.4);cloud(-30,22,12,1.1);

/* ============ mouse / touch orbit controls ============ */
let theta=0.9,phi=1.08,rad=46,interacted=false;
const target=new THREE.Vector3(-1,3,5);
function updateCamera(){
  phi=Math.max(0.15,Math.min(1.5,phi));
  rad=Math.max(14,Math.min(95,rad));
  camera.position.set(
    target.x+rad*Math.sin(phi)*Math.sin(theta),
    target.y+rad*Math.cos(phi),
    target.z+rad*Math.sin(phi)*Math.cos(theta));
  camera.lookAt(target);
}
updateCamera();
const dom=renderer.domElement;
let dragging=false,lx=0,ly=0;
dom.addEventListener('mousedown',e=>{dragging=true;lx=e.clientX;ly=e.clientY;interacted=true;});
window.addEventListener('mousemove',e=>{
  if(!dragging)return;
  theta-=(e.clientX-lx)*0.005;phi-=(e.clientY-ly)*0.005;
  lx=e.clientX;ly=e.clientY;updateCamera();
});
window.addEventListener('mouseup',()=>dragging=false);
dom.addEventListener('wheel',e=>{e.preventDefault();rad*=1+e.deltaY*0.001;updateCamera();},{passive:false});
let tx=0,ty=0,pinch=0;
dom.addEventListener('touchstart',e=>{
  interacted=true;
  if(e.touches.length===1){tx=e.touches[0].clientX;ty=e.touches[0].clientY;}
  else if(e.touches.length===2)
    pinch=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);
},{passive:true});
dom.addEventListener('touchmove',e=>{
  if(e.touches.length===1){
    const nx=e.touches[0].clientX,ny=e.touches[0].clientY;
    theta-=(nx-tx)*0.005;phi-=(ny-ty)*0.005;tx=nx;ty=ny;updateCamera();e.preventDefault();
  }else if(e.touches.length===2){
    const d=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);
    rad*=pinch/d;pinch=d;updateCamera();e.preventDefault();
  }
},{passive:false});

window.addEventListener('resize',()=>{
  camera.aspect=window.innerWidth/window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth,window.innerHeight);
});

/* ============ animation loop ============ */
const clock=new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime();

  /* waves */
  waterGroups.forEach(w=>{
    for(let i=0;i<w.cells.length;i++){
      const c=w.cells[i];
      dummy.position.set(c.x,-0.6+Math.sin(t*1.6+c.ph)*0.14,c.z);
      dummy.updateMatrix();
      w.mesh.setMatrixAt(i,dummy.matrix);
    }
    w.mesh.instanceMatrix.needsUpdate=true;
  });

  /* ship bobbing */
  ship.position.y=Math.sin(t*0.7)*0.12;
  ship.rotation.z=Math.sin(t*0.55)*0.025;
  ship.rotation.x=Math.sin(t*0.45+1.3)*0.02;
  flags.forEach((f,i)=>{f.rotation.y=Math.sin(t*3.5+i*1.7)*0.45;});

  /* mooring ropes follow the ship */
  ship.updateMatrixWorld(true);
  pA.set(9.4,1.9,0);ship.localToWorld(pA);updateRope(ropeBow,pA,bollardA,0.9);
  pB.set(-8.5,3.6,0);ship.localToWorld(pB);updateRope(ropeStern,pB,bollardB,2.4);

  /* seagulls */
  gulls.forEach(b=>{
    const a=t*b.s+b.p;
    const x=b.cx+Math.cos(a)*b.r,z=b.cz+Math.sin(a)*b.r,y=b.cy+Math.sin(t*1.1+b.p)*0.7;
    b.g.position.set(x,y,z);
    b.g.lookAt(b.cx+Math.cos(a+0.08)*b.r,y,b.cz+Math.sin(a+0.08)*b.r);
    const f=Math.sin(t*8+b.p*3)*0.7;
    b.wl.rotation.z=f;b.wr.rotation.z=-f;
  });

  /* clouds drift */
  clouds.forEach(c=>{
    c.g.position.x+=c.sp*0.016;
    if(c.g.position.x>48)c.g.position.x=-48;
  });

  /* lighthouse */
  beam.rotation.y=t*0.9;
  beamMat.opacity=0.14+0.08*(0.5+0.5*Math.sin(t*2.2));
  lampLight.intensity=0.7+Math.sin(t*7)*0.05;

  /* dinghy bob */
  dinghy.position.y=Math.sin(t*1.3+2)*0.08;
  dinghy.rotation.z=Math.sin(t*1.1+1)*0.04;

  /* gentle auto-orbit until the user takes over */
  if(!interacted){theta+=0.0012;updateCamera();}

  renderer.render(scene,camera);
}
animate();
})();
</script>
</body>
</html>
```

**What's in the scene:**
- A three-masted voxel sailing ship (hull with gold stripe, bowsprit, stern lantern, cannons, rigging, waving flags) moored alongside a plank pier with **ropes that sag and follow the ship as it bobs**
- Animated voxel water, sandy beach, grassy shore, four waterfront warehouses with stepped roofs, trees
- A working pier crane with a suspended crate, barrels, crates, and a glowing lamp post
- A striped lighthouse on a rock breakwater with a rotating light beam, plus circling seagulls and drifting clouds

**Controls:** drag to orbit, scroll to zoom (touch works too). The scene auto-orbits slowly until you first interact. Everything renders synchronously on load — no build step needed.