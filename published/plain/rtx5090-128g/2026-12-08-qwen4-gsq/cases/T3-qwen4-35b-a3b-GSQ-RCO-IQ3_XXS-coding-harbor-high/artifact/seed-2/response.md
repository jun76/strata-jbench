Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open in Chrome (it pulls Three.js from a CDN, so you need internet; everything else is inline). Drag with the mouse to orbit, scroll to zoom — it also slowly auto-rotates until you grab it.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ec9e8;font-family:system-ui,Segoe UI,Arial,sans-serif}
  #hud{position:fixed;top:12px;left:14px;color:#fff;background:rgba(20,40,60,.55);padding:8px 14px;
       border-radius:10px;font-size:13px;line-height:1.5;pointer-events:none;text-shadow:0 1px 2px rgba(0,0,0,.4)}
  #hud b{font-size:15px}
</style>
</head>
<body>
<div id="hud"><b>⚓ Voxel Harbor</b> — a sailing ship calling at a harbor<br>drag to orbit · scroll to zoom</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){
const hud=document.getElementById('hud');
if(!window.THREE){hud.innerHTML='<b>⚓ Could not load Three.js</b><br>An internet connection is needed for the CDN script.';return;}

/* ---------------- setup ---------------- */
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x8ec9e8);
scene.fog=new THREE.Fog(0x8ec9e8,80,200);
const camera=new THREE.PerspectiveCamera(50,innerWidth/innerHeight,0.1,500);
const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth,innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xcfe8ff,0x3d6a8f,0.85));
const sun=new THREE.DirectionalLight(0xfff1cd,1.15);
sun.position.set(40,60,20);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-50,right:50,top:50,bottom:-50,near:1,far:200});
sun.shadow.bias=-0.0004; sun.shadow.normalBias=0.02;
scene.add(sun);

/* ---------------- voxel helpers ---------------- */
const geo=new THREE.BoxGeometry(1,1,1);
const mats={},glows={};
function mat(c){return mats[c]||(mats[c]=new THREE.MeshLambertMaterial({color:c}));}
function glowMat(c,e){const k=c+'_'+e;return glows[k]||(glows[k]=new THREE.MeshLambertMaterial({color:c,emissive:e}));}
function v(x,y,z,c,sx,sy,sz,p,glow){
  const m=new THREE.Mesh(geo,(glow!==undefined?glowMat(c,glow):mat(c)));
  m.position.set(x,y,z); m.scale.set(sx||1,sy||1,sz||1);
  m.castShadow=true; m.receiveShadow=true;
  (p||scene).add(m); return m;
}
function ring(x1,x2,z1,z2,y,c,p){
  for(let x=x1;x<=x2;x++){v(x,y,z1,c,1,1,1,p);v(x,y,z2,c,1,1,1,p);}
  for(let z=z1+1;z<=z2-1;z++){v(x1,y,z,c,1,1,1,p);v(x2,y,z,c,1,1,1,p);}
}
function stay(x1,y1,x2,y2,p){
  const dx=x2-x1,dy=y2-y1;
  const m=new THREE.Mesh(geo,mat(0x2b2b2b));
  m.scale.set(Math.hypot(dx,dy),0.12,0.12);
  m.position.set((x1+x2)/2,(y1+y2)/2,0);
  m.rotation.z=Math.atan2(dy,dx);
  m.castShadow=true;(p||scene).add(m);
}

const P={hull:0x5b3a24,hullDark:0x3e2818,deck:0xc9a15f,gold:0xdca742,mast:0x6d4c2b,
  sail:0xf3ead6,sail2:0xe6dcc4,piling:0x4a3220,plank1:0x8a5a33,plank2:0x794b29,
  stone:0x9aa0a6,dark:0x2f2f35,window:0x24405c,rope:0x6b4a2b,grass:0x77a04f,dirt:0x6b4a2f};

/* sun (decorative) */
const sunBox=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({color:0xffe9a0,fog:false}));
sunBox.position.set(70,52,28); sunBox.scale.set(9,9,1); scene.add(sunBox);

/* ---------------- animated water ---------------- */
const WA=56;
const water=new THREE.InstancedMesh(geo,new THREE.MeshLambertMaterial({color:0xffffff}),WA*WA);
water.receiveShadow=true;
const dummy=new THREE.Object3D();
const cwA=new THREE.Color(0x1f6fb0),cwB=new THREE.Color(0x2e88cc),cwF=new THREE.Color(0x86cfe8);
const cells=[];let wi=0;
for(let i=0;i<WA;i++)for(let j=0;j<WA;j++){
  const x=i-WA/2+0.5,z=j-WA/2+0.5;
  const r=((((i*73856093)^(j*19349663)))>>>0)%101;
  let c=((i+j)&1)?cwA:cwB;
  if(z>-6&&z<-4.2&&r<45)c=cwF; else if(r<6)c=cwF;
  cells.push({x,z,r});
  dummy.position.set(x,-0.5,z);dummy.updateMatrix();
  water.setMatrixAt(wi,dummy.matrix);water.setColorAt(wi,c);wi++;
}
water.instanceMatrix.needsUpdate=true;
if(water.instanceColor)water.instanceColor.needsUpdate=true;
scene.add(water);

/* ---------------- shore & quayside ---------------- */
v(0,1,-15.7,P.grass,54,1,18);                 // land
v(0,0.5,-6.3,P.dirt,54,2,0.8);                // quay wall face
v(0,1.62,-7.6,0xb8b2a6,3,0.25,2.2);           // stone paths to the doors
v(-12,1.62,-7.6,0xb8b2a6,2,0.25,2.2);
v(10,1.62,-7.6,0xb8b2a6,2,0.25,2.2);

/* ---------------- the pier ---------------- */
for(let z=-6;z<=2;z++)v(0,1,z,(z&1)?P.plank1:P.plank2,33,0.8,0.96);
v(0,1,2.6,0x5f3c22,33.4,1,0.5);               // fascia board
[-16,-11,-6,-1,4,9,14].forEach(x=>{
  v(x,0.75,2.6,P.piling,0.9,4.4,0.9);         // piles
  v(x,3.1,2.6,0x33241a,1.1,0.45,1.1);         // caps
  v(x,0.12,3.3,0x86cfe8,1.4,0.25,0.7);        // foam
});
[[-5,0.6],[6.5,0.6]].forEach(q=>{             // lamp posts
  v(q[0],3,q[1],P.dark,0.3,3,0.3);
  v(q[0],4.9,q[1],0xffe3a0,0.8,0.9,0.8,undefined,0xffb45a);
  v(q[0],5.5,q[1],P.dark,1,0.25,1);
});
v(2.5,2.1,-2,0x9a6b3c,1.4,1.2,1.4);           // cargo
v(2.5,3.2,-2,0x9a6b3c,1.1,1,1.1);
v(4.2,2.05,-2.7,0x8a5d33,1.1,1.1,1.1);
v(6,2.1,-3.2,0x7a4a28,1,1.2,1);
v(6,2.1,-3.2,0x3a2a1a,1.12,0.22,1.12);        // barrel band

/* crane with a hanging crate */
v(-13,4,-1.5,P.piling,1,5,1);
v(-13,6.6,-1.5,P.dark,1.4,0.6,1.4);
const craneArm=new THREE.Mesh(geo,mat(P.piling));
craneArm.scale.set(0.5,6,0.5);
craneArm.position.set(-13,8.69,0.55);
craneArm.rotation.x=0.75;
craneArm.castShadow=true;scene.add(craneArm);
const craneRope=new THREE.Mesh(geo,mat(0x2b2b2b));
craneRope.scale.set(0.12,5.4,0.12);
craneRope.position.set(-13,8.18,2.59);scene.add(craneRope);
v(-13,5.1,2.59,0x9a6b3c,1.3,1.3,1.3);

/* ---------------- lighthouse on the pier ---------------- */
v(14,2,-0.5,P.stone,3.2,1,3.2);
let ly=2.5;
[[2.6,0xf2f2f2],[2.45,0xd0342c],[2.3,0xf2f2f2],[2.15,0xd0342c],[2.0,0xf2f2f2]]
  .forEach(s=>{v(14,ly+1,-0.5,s[1],s[0],2,s[0]);ly+=2;});
v(14,12.7,-0.5,P.dark,2.2,0.4,2.2);
v(14,13.5,-0.5,0xffe0a0,1.4,1.2,1.4,undefined,0xffc060);
v(14,14.4,-0.5,P.dark,1.7,0.5,1.7);
v(14,14.9,-0.5,P.dark,0.3,0.6,0.3);
const lhLight=new THREE.PointLight(0xffd27a,0.9,30);lhLight.position.set(14,13.5,-0.5);scene.add(lhLight);

/* ---------------- waterfront warehouses ---------------- */
v(-12,3.5,-10.75,0xe3d2ab,9,4,4.5);           // A
v(-12,6,-10.75,0x9c3b2e,10,1,6);v(-12,7,-10.75,0x9c3b2e,10,1,4);v(-12,8,-10.75,0x9c3b2e,10,1,2);
v(-12,2.6,-8.45,0x5b3a24,1.6,2.2,0.3);
v(-15,4,-8.45,P.window,1.1,1.2,0.3);v(-9,4,-8.45,P.window,1.1,1.2,0.3);
v(-9,8.2,-10.75,0x8a8a8a,1.1,3.4,1.1);        // chimney
v(0,3.25,-10.75,0xf1ead9,7,3.5,4.5);          // B
v(0,5.5,-10.75,0x6b4a2f,8,1,6);v(0,6.5,-10.75,0x6b4a2f,8,1,4);v(0,7.5,-10.75,0x6b4a2f,8,1,2);
v(0,2.5,-8.45,0x7a4a28,1.5,2,0.3);
v(-2.2,3.8,-8.45,P.window,1,1.1,0.3);v(2.2,3.8,-8.45,P.window,1,1.1,0.3);
v(10,3,-10.75,0xc9825e,8.5,3,4.5);            // C
v(10,5,-10.75,0x3f6f8f,9.5,1,6);v(10,6,-10.75,0x3f6f8f,9.5,1,4);v(10,7,-10.75,0x3f6f8f,9.5,1,2);
v(10,2.5,-8.45,0x4a3220,1.4,2,0.3);
v(7.5,3.7,-8.45,P.window,1,1.1,0.3);v(12.5,3.7,-8.45,P.window,1,1.1,0.3);

const smoke=[];
for(let i=0;i<5;i++)smoke.push(v(-9,10.3,-10.75,0xdadada,0.9,0.9,0.9));

/* trees */
function tree(x,z,s){
  v(x,3,z,0x5d4630,1.2*s,3*s,1.2*s);
  v(x,3+2.2*s,z,0x4f7d3a,3.4*s,2*s,3.4*s);
  v(x,3+3.8*s,z,0x5c8f45,2.4*s,1.6*s,2.4*s);
  v(x,3+4.9*s,z,0x4f7d3a,1.3*s,1*s,1.3*s);
}
tree(-20,-13,1);tree(21,-14,0.85);

/* ---------------- the sailing ship ---------------- */
const ship=new THREE.Group();ship.position.set(0,0,7);scene.add(ship);
ring(-8,8,-2,2,-1,P.hullDark,ship);
ring(-10,10,-3,3,0,P.hullDark,ship);
ring(-11,11,-3,3,1,P.hull,ship);
ring(-11,11,-3,3,2,P.hull,ship);
v(0,2.3,0,P.deck,21,0.4,5,ship);              // deck
v(0,1.5,3.5,P.gold,23,0.3,0.25,ship);         // painted stripes
v(0,1.5,-3.5,P.gold,23,0.3,0.25,ship);
v(12,1,0,P.hull,1,1,5,ship);                  // bow steps
v(12,2,0,P.hull,1,1,3,ship);
v(12,3,0,P.hullDark,1,1,1,ship);
[[13,4],[14,5],[15,6],[16,7],[17,8]].forEach(pt=>v(pt[0],pt[1],0,P.mast,1,1,1,ship)); // bowsprit
v(18,8.5,0,P.gold,1.2,0.5,0.5,ship);
v(-14,1.5,0,P.hullDark,5,2,6,ship);           // stern overhang
v(-13.5,4,0,0xe8dfc8,6,3,6,ship);             // stern cabin
[-12,-14.5].forEach(x=>{v(x,4.2,3.05,P.window,1,1.1,0.25,ship);v(x,4.2,-3.05,P.window,1,1.1,0.25,ship);});
v(-16.55,4.2,0,P.window,0.25,1.1,1.2,ship);
v(-13.5,5.8,0,P.piling,7,0.6,7,ship);         // cabin roof
v(-16.4,6.9,0,P.dark,0.3,1.6,0.3,ship);       // stern lantern
v(-16.4,7.9,0,0xffe0a0,0.8,0.8,0.8,ship,0xffb45a);
v(-16.4,8.45,0,P.dark,1,0.25,1,ship);
const shipLight=new THREE.PointLight(0xffc27a,0.7,16);shipLight.position.set(-16.4,7.9,0);ship.add(shipLight);
for(let x=-9;x<=9;x+=3){v(x,1,3.55,0x18263a,0.7,0.7,0.2,ship);v(x,1,-3.55,0x18263a,0.7,0.7,0.2,ship);}
v(0,0.1,3.4,0xeef7fb,23,0.3,0.9,ship);        // foam at the waterline
v(0,0.1,-3.4,0xeef7fb,23,0.3,0.9,ship);
v(4,2.75,0,P.piling,3.2,0.5,3.2,ship);        // hatch
v(4,3.05,0,0x8a6a3f,2.4,0.15,2.4,ship);
v(-4,3,0,P.piling,1,1,1,ship);                // capstan
v(-4,3.6,0,P.gold,0.7,0.3,0.7,ship);

function mast(x,top){v(x,(2.5+top)/2,0,P.mast,1,top-2.5,1,ship);}
function yard(x,y,w){v(x,y,0,P.piling,0.5,0.5,w,ship);}
function sailStack(x,top,widths){
  widths.forEach((w,i)=>v(x+0.25*(i+1),top-0.85-1.1*i,0,i%2?P.sail:P.sail2,0.45,1.1,w,ship));
}
mast(7,14);mast(0,18);mast(-7,12.5);
yard(7,12.4,6);  sailStack(7,12.4,[4.2,5.4]);
yard(7,9,9);     sailStack(7,9,[6.6,7.8,9]);
yard(0,16.6,7);  sailStack(0,16.6,[5,6.2]);
yard(0,13,10.5); sailStack(0,13,[8,9.2,10.4]);
yard(-7,10.8,6.5);sailStack(-7,10.8,[4.6,5.8]);
stay(12,3.2,7,13.7,ship);stay(17.7,8.2,7.3,13.7,ship);
stay(0,17.7,-13.5,6.2,ship);stay(-7,12.2,-13.5,6.2,ship);
const flag=new THREE.Group();flag.position.set(0,18.4,0);ship.add(flag);
v(0.8,0,0,0xc8322b,1.4,0.9,0.14,flag);
v(1.9,-0.15,0,0xc8322b,1,0.65,0.14,flag);
v(7.7,14.4,0,P.gold,1,0.5,0.12,ship);         // pennant

/* mooring ropes to the pier */
[[11.5,2.7,3.6],[12.4,2.4,3.3],[13.2,2.5,3.0],[13.9,2.9,2.75]]
  .forEach(p=>v(p[0],p[1],p[2],P.rope,0.55,0.35,0.35));
[[-10.5,2.6,3.4],[-10.8,2.3,3.15],[-11,2.4,2.9],[-11,2.7,2.7]]
  .forEach(p=>v(p[0],p[1],p[2],P.rope,0.55,0.35,0.35));

/* ---------------- seagulls & clouds ---------------- */
const gulls=[];
function makeGull(r,h,sp,ph){
  const g=new THREE.Group();
  v(0,0,0,0xf5f5f5,1,0.3,0.4,g);
  v(0.62,0.02,0,0xe8a23a,0.3,0.16,0.16,g);
  const wl=new THREE.Group(),wr=new THREE.Group();
  v(0,0,-0.55,0xf5f5f5,0.75,0.12,0.95,wl);
  v(0,0,0.55,0xf5f5f5,0.75,0.12,0.95,wr);
  g.add(wl,wr);scene.add(g);
  gulls.push({g,wl,wr,r,h,sp,ph});
}
makeGull(12,11,0.35,0);makeGull(16,13.5,-0.27,2.1);makeGull(9,9.5,0.5,4.2);

const clouds=[];
function makeCloud(x,y,z,s,sp){
  const g=new THREE.Group();g.position.set(x,y,z);
  v(0,0,0,0xffffff,6*s,1.1*s,2.8*s,g);
  v(2.2*s,0.7*s,0.5*s,0xffffff,3.2*s,1*s,1.8*s,g);
  v(-2.5*s,0.5*s,-0.6*s,0xeef5fa,2.6*s,0.9*s,1.8*s,g);
  scene.add(g);clouds.push({g,base:x,sp});
}
makeCloud(-18,20,-12,1,0.5);makeCloud(6,23,-18,1.3,0.35);
makeCloud(24,18.5,8,0.8,0.6);makeCloud(-6,21.5,16,0.9,0.45);

/* ---------------- mouse controls (orbit) ---------------- */
let theta=0.9,phi=1.05,rad=48,tT=theta,tP=phi,tR=rad;
const target=new THREE.Vector3(0,5,2);
let drag=false,px=0,py=0,interacted=false;
const el=renderer.domElement;
el.addEventListener('pointerdown',e=>{interacted=true;drag=true;px=e.clientX;py=e.clientY;});
addEventListener('pointermove',e=>{
  if(!drag)return;
  tT-=(e.clientX-px)*0.005;tP-=(e.clientY-py)*0.005;
  tP=Math.min(1.5,Math.max(0.12,tP));px=e.clientX;py=e.clientY;
});
addEventListener('pointerup',()=>drag=false);
el.addEventListener('wheel',e=>{e.preventDefault();interacted=true;
  tR=Math.min(120,Math.max(14,tR*(1+e.deltaY*0.0012)));},{passive:false});
addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});

/* ---------------- animate ---------------- */
const clock=new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime();

  if(!interacted)tT+=0.0012;                  // gentle auto-rotate until grabbed
  theta+=(tT-theta)*0.1;phi+=(tP-phi)*0.1;rad+=(tR-rad)*0.1;
  camera.position.set(
    target.x+rad*Math.sin(phi)*Math.sin(theta),
    target.y+rad*Math.cos(phi),
    target.z+rad*Math.sin(phi)*Math.cos(theta));
  camera.lookAt(target);

  for(let k=0;k<cells.length;k++){            // rolling water
    const c=cells[k];
    dummy.position.set(c.x,-0.5+0.12*Math.sin(t*1.6+c.x*0.5+c.z*0.35+c.r*0.6),c.z);
    dummy.updateMatrix();
    water.setMatrixAt(k,dummy.matrix);
  }
  water.instanceMatrix.needsUpdate=true;

  ship.rotation.z=0.015*Math.sin(t*0.8);      // ship rocking at anchor
  ship.rotation.x=0.02*Math.sin(t*0.6+1.3);
  ship.position.y=0.1*Math.sin(t*1.1+0.5);
  flag.rotation.y=Math.sin(t*5)*0.3;

  gulls.forEach(b=>{
    const a=t*b.sp+b.ph;
    b.g.position.set(-2+b.r*Math.cos(a),b.h+0.6*Math.sin(t*1.5+b.ph),2+b.r*Math.sin(a));
    b.g.rotation.y=-a-Math.PI/2;
    const f=0.55*Math.sin(t*9+b.ph);
    b.wl.rotation.x=f;b.wr.rotation.x=-f;
  });
  clouds.forEach(c=>{c.g.position.x=((c.base+t*c.sp+48)%96)-48;});
  smoke.forEach((m,i)=>{
    const p=(t*0.55+i*0.9)%4.2;
    m.position.set(-9+p*0.6,10.3+p*1.5,-10.75+p*0.25);
    const s=0.9-p*0.16;m.scale.set(s,s,s);
  });

  renderer.render(scene,camera);
}
animate();
})();
</script>
</body>
</html>
```

What you get:
- **The ship**: three-masted voxel sailing ship with a bowsprit, billowed sails, stern cabin with glowing lantern, moored by ropes to the pier, gently rocking.
- **The harbor**: plank pier with piles, crates and barrels, a working crane, a red-and-white striped lighthouse with a glowing lamp, three waterfront warehouses (one with animated chimney smoke), trees, and a rippling two-tone voxel sea with foam.
- **Extras**: circling seagulls, drifting clouds, soft shadows, and a fog-matched sky.

Controls: **drag** to orbit, **scroll** to zoom. It auto-rotates slowly until you interact.