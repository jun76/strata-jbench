Here's a complete, self-contained voxel harbor scene. It uses Three.js from a CDN (so you'll need internet on first load), builds everything from voxels via instanced meshes for performance, and includes custom mouse orbit/pan/zoom controls plus a few animations (bobbing ship, drifting clouds, flapping gulls).

Save this as `harbor.html` and open it in Chrome:

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ecff2;}
  #info{position:fixed;top:12px;left:12px;z-index:10;font-family:'Segoe UI',system-ui,sans-serif;
        background:rgba(255,255,255,.7);padding:10px 14px;border-radius:10px;color:#1c2b3a;
        font-size:13px;line-height:1.5;pointer-events:none;box-shadow:0 2px 8px rgba(0,0,0,.2);}
  #info b{font-size:15px;}
</style>
</head>
<body>
<div id="info"><b>⛵ A Sailing Ship Calling at a Harbor</b><br>
Drag — orbit &nbsp;·&nbsp; Right-drag — pan &nbsp;·&nbsp; Scroll — zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const R=(a,b)=>a+Math.random()*(b-a);
const RI=(a,b)=>Math.floor(R(a,b+1));

// ---------- renderer / scene / camera ----------
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x8ecff2);
scene.fog=new THREE.Fog(0x8ecff2,110,280);
const camera=new THREE.PerspectiveCamera(45,innerWidth/innerHeight,0.1,500);
const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth,innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

// ---------- lights ----------
scene.add(new THREE.AmbientLight(0xffffff,.25));
scene.add(new THREE.HemisphereLight(0xcfe6ff,0x2a5d8f,.5));
const sunLight=new THREE.DirectionalLight(0xfff2d0,1.05);
sunLight.position.set(40,60,-30);
sunLight.castShadow=true;
sunLight.shadow.mapSize.set(2048,2048);
Object.assign(sunLight.shadow.camera,{left:-55,right:55,top:55,bottom:-55,near:10,far:220});
sunLight.shadow.bias=-0.0004;
scene.add(sunLight);

// ---------- voxel helpers ----------
const unitGeo=new THREE.BoxGeometry(1,1,1);
const matCache={},basicCache={};
function mat(c){ if(!matCache[c]) matCache[c]=new THREE.MeshLambertMaterial({color:c}); return matCache[c]; }
function basicMat(c){ if(!basicCache[c]) basicCache[c]=new THREE.MeshBasicMaterial({color:c}); return basicCache[c]; }
function bucket(){ return new Map(); }
function V(b,x,y,z,c){ let a=b.get(c); if(!a){a=[];b.set(c,a);} a.push(x,y,z); }
function bake(b,parent){
  const d=new THREE.Object3D();
  for(const [c,arr] of b){
    const m=new THREE.InstancedMesh(unitGeo,mat(c),arr.length/3);
    for(let i=0;i<arr.length;i+=3){ d.position.set(arr[i],arr[i+1],arr[i+2]); d.updateMatrix(); m.setMatrixAt(i/3,d.matrix); }
    m.castShadow=true; m.receiveShadow=true; parent.add(m);
  }
}
function glowBox(x,y,z,c,sx,sy,sz){
  const m=new THREE.Mesh(unitGeo,basicMat(c));
  m.scale.set(sx,sy,sz); m.position.set(x,y,z); scene.add(m); return m;
}

// ---------- colors ----------
const C={HULL:0x8b5a2b,HULL_D:0x5c3a1a,DECK:0xc99a5b,MAST:0x6b4423,SAIL:0xf2ead8,SAIL2:0xe4d9c0,
FLAG:0xd94040,GLASS:0x9adcf0,ROPE:0x3a2a18,FOAM:0xbfe8ff};

// ---------- deep water base ----------
const deep=new THREE.Mesh(new THREE.BoxGeometry(63,1,63),mat(0x123f6e));
deep.position.y=-1; scene.add(deep);

// ---------- water ----------
const W=bucket();
const blues=[0x2f7bd4,0x2a6fc2,0x3b87e0];
for(let x=-31;x<=31;x++)for(let z=-31;z<=31;z++){
  if(x>=14) continue; // land goes here
  const c=Math.random()<0.05?0x86c8f2:blues[RI(0,2)];
  V(W,x,0,z,c);
}

// ---------- land (shore + docks + grass) ----------
for(let x=14;x<=31;x++)for(let z=-31;z<=31;z++){
  V(W,x,0,z,0xd9b87c); // sand layer, visible at the waterline
  const dockArea=x<=23&&z>=-10&&z<=11;
  const top=dockArea?(Math.random()<.75?0x9aa0a6:0x8b9199):(Math.random()<.8?0x79a854:0x6f9c4a);
  V(W,x,1,z,top);
}

// ---------- pier ----------
for(let x=6;x<=13;x++)for(let z=-2;z<=2;z++){
  const c=x===6?0x6e4b2a:(((x+z)&1)?0x9a6b3f:0x8a5f38);
  V(W,x,1,z,c);
}
// bollards, barrels, crates on the pier
V(W,7,2,2,0x4a3520); V(W,12,2,-2,0x4a3520);
[[9,2,-1],[10,2,-1],[10,3,-1],[9,2,0],[13,2,1]].forEach(p=>V(W,p[0],p[1],p[2],0xb07840));
[[12,2,-1],[11,2,1],[11,2,0]].forEach(p=>V(W,p[0],p[1],p[2],0x6e4b2a));
// lamp posts
[[13,-2],[13,2]].forEach(p=>{ for(let y=2;y<=4;y++)V(W,p[0],y,p[1],0x555a63); glowBox(p[0],5,p[1],0xffd75e,0.8,0.8,0.8); });

// ---------- building A (brick warehouse) ----------
function specialA(x,y,z){
  if(x===17&&(z===-6||z===-5)&&y<=3) return 0x4a2f1b;                 // door
  if(x===17&&y===4&&(z===-7||z===-4)) return C.GLASS;                 // windows
  if(z===-8&&y===4&&(x===19||x===21)) return C.GLASS;
  return null;
}
for(let x=17;x<=23;x++)for(let z=-8;z<=-3;z++)for(let y=2;y<=5;y++){
  if(!(x===17||x===23||z===-8||z===-3)) continue;
  const s=specialA(x,y,z);
  V(W,x,y,z,s!==null?s:(y===5?0x8c4630:0xa8553a));
}
for(let x=17;x<=23;x++)for(let z=-8;z<=-3;z++)V(W,x,6,z,0x5f6672);   // roof slab
V(W,20,7,-5,0x6b7078); V(W,20,8,-5,0x545b66);                        // chimney

// ---------- building B (wood warehouse, stepped roof) ----------
for(let x=18;x<=22;x++)for(let z=4;z<=9;z++)for(let y=2;y<=4;y++){
  if(!(x===18||x===22||z===4||z===9)) continue;
  let c=(x===18||x===22)&&(z===4||z===9)?0x5f4630:0x8a6a45;          // corner posts
  if(x===18&&(z===6||z===7)&&y<=3) c=0x4a2f1b;                       // door
  if(z===4&&y===3&&(x===19||x===21)) c=C.GLASS;                      // windows
  V(W,x,y,z,c);
}
for(let x=17;x<=23;x++)for(let z=3;z<=10;z++)V(W,x,5,z,0xa83232);
for(let x=19;x<=21;x++)for(let z=3;z<=10;z++)V(W,x,6,z,0xa83232);
for(let z=3;z<=10;z++)V(W,20,7,z,0xa83232);

// ---------- small cottage ----------
for(let x=25;x<=28;x++)for(let z=13;z<=16;z++)for(let y=2;y<=4;y++){
  if(!(x===25||x===28||z===13||z===16)) continue;
  let c=0xd9d2c0;
  if(x===25&&(z===14||z===15)&&y<=3) c=0x4a2f1b;
  if(z===13&&y===3&&(x===26||x===27)) c=C.GLASS;
  V(W,x,y,z,c);
}
for(let x=24;x<=29;x++)for(let z=12;z<=17;z++)V(W,x,5,z,0x7a3b2e);
for(let x=25;x<=28;x++)for(let z=13;z<=16;z++)V(W,x,6,z,0x7a3b2e);
for(let x=26;x<=27;x++)for(let z=14;z<=15;z++)V(W,x,7,z,0x7a3b2e);

// ---------- trees ----------
[[26,6],[29,-6]].forEach(t=>{
  V(W,t[0],2,t[1],C.MAST); V(W,t[0],3,t[1],C.MAST);
  for(let dx=-1;dx<=1;dx++)for(let dz=-1;dz<=1;dz++){ V(W,t[0]+dx,4,t[1]+dz,0x4e8f3a); V(W,t[0]+dx,5,t[1]+dz,0x4e8f3a); }
  V(W,t[0],6,t[1],0x5da045);
});

// ---------- rocky islet + lighthouse ----------
for(let dx=-3;dx<=3;dx++)for(let dz=-3;dz<=3;dz++){
  const r2=dx*dx+dz*dz;
  if(r2<=9) V(W,dx,1,-13+dz,Math.random()<.5?0x8d8d8d:0x7f7f7f);
  if(r2<=4) V(W,dx,2,-13+dz,0x8d8d8d);
  if(r2>9&&r2<=16&&Math.random()<.3) V(W,dx,1,-13+dz,C.FOAM);
}
const towerCells=[[0,-13],[1,-13],[0,-14],[1,-14]];
for(let y=3;y<=10;y++){
  const band=((y-3)>>1)%2===0?0xf0ece0:0xc8402e;
  towerCells.forEach(c=>V(W,c[0],y,c[1],band));
}
for(const c of towerCells) V(W,c[0],12,c[1],0xc8402e);              // cap
glowBox(0.5,11,-13.5,0xffe08a,2,1,2);                               // lamp room
const lhLight=new THREE.PointLight(0xffd070,.8,30); lhLight.position.set(0.5,11,-13.5); scene.add(lhLight);

// ---------- the sailing ship (own group, so it can bob) ----------
const shipB=bucket();
const hw=x=>{const a=Math.abs(x);return a<=5?2:a<=7?1:0;};
for(let x=-5;x<=5;x++)for(let z=-1;z<=1;z++)V(shipB,x,1,z,C.HULL_D);          // keel layer
for(let x=-8;x<=8;x++){ const h=hw(x);
  for(let z=-h;z<=h;z++){
    const per=Math.abs(z)===h||Math.abs(x)===8;
    V(shipB,x,2,z,C.HULL);
    V(shipB,x,3,z,per?C.HULL_D:(Math.random()<.2?0xb8894e:C.DECK));          // gunwale + deck
  }
}
// stern castle
for(let x=-7;x<=-5;x++)for(let z=-1;z<=1;z++){
  const per=(x===-7||x===-5||z===-1||z===1);
  if(per){ let c=C.HULL_D; if(z===0&&(x===-7||x===-5)) c=C.GLASS; V(shipB,x,4,z,c); }
  V(shipB,x,5,z,C.HULL_D);
}
V(shipB,-6,6,0,C.MAST); V(shipB,-6,7,0,C.MAST);
V(shipB,-5,7,0,C.FLAG); V(shipB,-4,7,0,C.FLAG);                              // stern pennant
// main mast + sail
for(let y=4;y<=14;y++)V(shipB,-1,y,0,C.MAST);
for(let z=-4;z<=4;z++)V(shipB,-1,13,z,C.MAST);                               // yard
for(let y=10;y<=12;y++)for(let z=-3;z<=3;z++){
  const dx=Math.abs(z)<=1?1:0;
  V(shipB,-1+dx,y,z,((y+z)&1)?C.SAIL:C.SAIL2);
}
V(shipB,0,15,0,C.FLAG); V(shipB,1,15,0,C.FLAG);                              // mast pennant
// fore mast + sail
for(let y=4;y<=11;y++)V(shipB,4,y,0,C.MAST);
for(let z=-3;z<=3;z++)V(shipB,4,10,z,C.MAST);
for(let y=8;y<=9;y++)for(let z=-2;z<=2;z++){
  const dx=Math.abs(z)<=1?1:0;
  V(shipB,4+dx,y,z,((y+z)&1)?C.SAIL:C.SAIL2);
}
// bowsprit + jib
[[9,3],[10,4],[11,5]].forEach(p=>V(shipB,p[0],p[1],0,C.MAST));
[[10,6],[9,7],[8,8],[7,9],[6,10]].forEach(p=>V(shipB,p[0],p[1],0,C.SAIL));
// deck clutter
V(shipB,5,4,0,0x6e4b2a); V(shipB,-3,4,1,0xb07840);

const shipGroup=new THREE.Group();
shipGroup.position.set(-1,0,7);
scene.add(shipGroup);
bake(shipB,shipGroup);

// ---------- foam around the hull + mooring rope ----------
const SP=shipGroup.position;
for(let x=-8;x<=8;x++){ const h=hw(x);
  for(let z=-h;z<=h;z++){
    const wx=x+SP.x, wz=z+SP.z;
    [[1,0],[-1,0],[0,1],[0,-1]].forEach(d=>{
      const nx=wx+d[0], nz=wz+d[1];
      if(nx<14&&Math.abs(nx)<=31&&Math.abs(nz)<=31&&!(nx>=6&&nx<=13&&nz>=-2&&nz<=2)&&Math.random()<.45)
        V(W,nx,1,nz,C.FOAM);
    });
  }
}
const ropeMat=mat(C.ROPE);
for(let i=0;i<5;i++){
  const u=i/4, m=new THREE.Mesh(unitGeo,ropeMat);
  m.scale.set(.22,.22,1.15);
  m.position.set(7,2.3-.5*Math.sin(Math.PI*u),2.6+i*1.0);
  scene.add(m);
}

// bake the whole world
bake(W,scene);

// ---------- sun ----------
const sunMesh=new THREE.Mesh(new THREE.BoxGeometry(5,5,2),basicMat(0xffd94a));
sunMesh.position.set(58,40,-46); sunMesh.lookAt(0,10,0); scene.add(sunMesh);

// ---------- clouds ----------
const clouds=[];
for(let i=0;i<6;i++){
  const g=new THREE.Group(), m=mat(0xffffff), n=RI(5,9);
  for(let j=0;j<n;j++){
    const b=new THREE.Mesh(unitGeo,m), s=R(1.6,3.2);
    b.scale.set(s,s*.55,s*R(.8,1.4));
    b.position.set(R(-3.5,3.5),R(-.6,.9),R(-2,2));
    b.castShadow=true; g.add(b);
  }
  g.position.set(R(-60,60),R(22,30),R(-45,25));
  g.userData.speed=R(.6,1.4);
  scene.add(g); clouds.push(g);
}

// ---------- gulls ----------
const gulls=[];
function gull(radius,height,speed,phase){
  const g=new THREE.Group(), wm=mat(0xffffff);
  const body=new THREE.Mesh(unitGeo,wm); body.scale.set(.35,.25,.8); g.add(body);
  const wl=new THREE.Group(), wr=new THREE.Group();
  const wlM=new THREE.Mesh(unitGeo,wm); wlM.scale.set(1.1,.12,.42); wlM.position.x=-.6; wl.add(wlM);
  const wrM=wlM.clone(); wrM.position.x=.6; wr.add(wrM);
  g.add(wl); g.add(wr); scene.add(g);
  gulls.push({g,wl,wr,radius,height,speed,phase});
}
gull(8,12,.5,0); gull(11,14,-.35,2); gull(6,10.5,.65,4);

// ---------- orbit controls (mouse + touch) ----------
const desired={theta:-0.85,phi:1.1,radius:60};
const cur={...desired};
const target=new THREE.Vector3(1,4,0);
let dragBtn=-1,px=0,py=0,pinchPrev=0;
const cv=renderer.domElement;
cv.addEventListener('contextmenu',e=>e.preventDefault());
cv.addEventListener('mousedown',e=>{dragBtn=e.button;px=e.clientX;py=e.clientY;});
addEventListener('mouseup',()=>dragBtn=-1);
addEventListener('mousemove',e=>{
  if(dragBtn<0)return;
  const dx=e.clientX-px,dy=e.clientY-py; px=e.clientX; py=e.clientY;
  if(dragBtn===0){
    desired.theta-=dx*.005;
    desired.phi=clamp(desired.phi-dy*.005,.15,1.5);
  }else{
    const s=cur.radius*.0016;
    const fwd=new THREE.Vector3(); camera.getWorldDirection(fwd);
    const right=new THREE.Vector3().crossVectors(fwd,camera.up).normalize();
    const up=new THREE.Vector3().crossVectors(right,fwd).normalize();
    target.addScaledVector(right,dx*s).addScaledVector(up,dy*s);
  }
});
cv.addEventListener('wheel',e=>{e.preventDefault();
  desired.radius=clamp(desired.radius*Math.exp(e.deltaY*.001),18,160);},{passive:false});
const touchDist=e=>Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);
cv.addEventListener('touchstart',e=>{
  if(e.touches.length===1){dragBtn=0;px=e.touches[0].clientX;py=e.touches[0].clientY;}
  else if(e.touches.length===2)pinchPrev=touchDist(e);
},{passive:true});
cv.addEventListener('touchmove',e=>{
  e.preventDefault();
  if(e.touches.length===1&&dragBtn===0){
    const dx=e.touches[0].clientX-px,dy=e.touches[0].clientY-py;
    px=e.touches[0].clientX;py=e.touches[0].clientY;
    desired.theta-=dx*.005; desired.phi=clamp(desired.phi-dy*.005,.15,1.5);
  }else if(e.touches.length===2){
    const d=touchDist(e); desired.radius=clamp(desired.radius*pinchPrev/d,18,160); pinchPrev=d;
  }
},{passive:false});
cv.addEventListener('touchend',()=>dragBtn=-1);

addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

// ---------- animation loop ----------
const clock=new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime();
  cur.theta+=(desired.theta-cur.theta)*.12;
  cur.phi+=(desired.phi-cur.phi)*.12;
  cur.radius+=(desired.radius-cur.radius)*.12;
  camera.position.setFromSphericalCoords(cur.radius,cur.phi,cur.theta).add(target);
  camera.lookAt(target);
  // ship bobbing
  shipGroup.position.y=Math.sin(t*.9)*.25;
  shipGroup.rotation.z=Math.sin(t*.7)*.02;
  shipGroup.rotation.x=Math.sin(t*.53+1.2)*.015;
  // clouds drift
  for(const c of clouds){ c.position.x+=c.userData.speed*.016; if(c.position.x>75)c.position.x=-75; }
  // gulls
  for(const b of gulls){
    const a=b.phase+t*b.speed;
    b.g.position.set(2+Math.cos(a)*b.radius,b.height+Math.sin(t*1.3+b.phase)*.6,-4+Math.sin(a)*b.radius);
    b.g.rotation.y=-a;
    const flap=Math.sin(t*7+b.phase)*.55;
    b.wl.rotation.z=flap; b.wr.rotation.z=-flap;
  }
  renderer.render(scene,camera);
}
animate();
})();
</script>
</body>
</html>
```

**What you'll see:** a two-masted voxel sailing ship (billowing sails, jib, pennants) moored by a rope beside a plank pier with crates, barrels, and lamp posts; brick and timber warehouses behind it; a red-and-white striped lighthouse on a rocky islet; gulls circling; clouds casting drifting shadows; and a bobbing ship with foam at the waterline.

**Controls:** left-drag to orbit, right-drag to pan, scroll wheel to zoom (touch works too). The only external dependency is the Three.js CDN script, so you need an internet connection when opening the file.